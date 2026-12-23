#!/usr/bin/env python3
"""P9 verification and validation: MIL wrappers, SIL rows, screening Monte Carlo, test cards.

Reads the committed phase evidence read-only and builds the P9 verification set:

- MIL wrappers over the P3/P4/P6/P7 phase matrices, preserving the original check IDs.
- SIL rows from the P5 host firmware verification report.
- A seeded, reduced-order 2-D Monte Carlo mission screening (not a reliability or safety proof).
- Host-executed and physical (``NOT_EXECUTED``) test cards, requirement coverage and boundary checks.

Outputs contain no timestamps, hostname, platform or git state. Standard library only.

Civil, unarmed industrial-survey AUV scope: no military content.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import random
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

MODULE_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = MODULE_DIR.parent
DATA_DIR = MODULE_DIR / "data"
PROCEDURES_DIR = MODULE_DIR / "procedures"
VERIFICATION_DIR = MODULE_DIR / "verification"
PARAMS_PATH = DATA_DIR / "p9_parameters.json"
RESULTS_PATH = DATA_DIR / "p9_results.json"
MIL_CSV_PATH = DATA_DIR / "p9_mil_results.csv"
SIL_CSV_PATH = DATA_DIR / "p9_sil_results.csv"
MC_CSV_PATH = DATA_DIR / "p9_monte_carlo_summary.csv"
COVERAGE_CSV_PATH = DATA_DIR / "p9_requirement_coverage.csv"
CARDS_CSV_PATH = DATA_DIR / "p9_test_cards.csv"
SCENARIO_CSV_PATH = DATA_DIR / "p9_scenario_matrix.csv"
PROCEDURES_PATH = PROCEDURES_DIR / "p9_test_procedures.md"
REPORT_PATH = VERIFICATION_DIR / "p9_verification_report.md"

Row = dict[str, Any]
JsonObject = dict[str, Any]

EXPECTED_REQUIREMENTS: dict[str, int] = {"SYS": 24, "SWR": 18, "SAF": 12}
REQUIREMENT_PATTERNS: dict[str, re.Pattern[str]] = {
    "SYS": re.compile(r"^\|\s*(SYS-[A-Z]{3}-\d{3})\s*\|", re.MULTILINE),
    "SWR": re.compile(r"^\|\s*(SWR-[A-Z]{3}-\d{3})\s*\|", re.MULTILINE),
    "SAF": re.compile(r"^\|\s*(SAF-\d{3})\s*\|", re.MULTILINE),
}
HOST_CATEGORY = "HOST"
SAFE_THRUSTER_STATES = frozenset({"de-energized", "zero-thrust"})
CLAIM_TOKENS: tuple[str, ...] = (
    "certified",
    "certification",
    "seaworthy",
    "seaworthiness",
    "airworthy",
    "airworthiness",
    "class approval",
    "operational release",
)
NEGATION_RE = re.compile(r"\b(no|not|never|without|none)\b", re.IGNORECASE)

# Same civil-scope fragment policy as 11-configuration-and-toolchain/scripts/validate_baseline.py.
_FORBIDDEN_FRAGMENTS: tuple[tuple[str, ...], ...] = (
    ("mine",),
    ("land", "mine"),
    ("py", "ro"),
    ("pyro", "technic"),
    ("explo", "sive"),
    ("incen", "diary"),
    ("wea", "pon"),
    ("effec", "tor"),
    ("target", "ing"),
    ("engage", "ment"),
    ("muni", "tion"),
    ("war", "head"),
    ("ca", "mo"),
    ("camo", "uflage"),
    ("steal", "th"),
    ("co", "vert"),
)
FORBIDDEN_IDENTIFIER_RE = re.compile(
    rf"(?:^|[._-])({'|'.join(''.join(parts) for parts in _FORBIDDEN_FRAGMENTS)})(?:[._-]|$)",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Generic helpers
# ---------------------------------------------------------------------------


def _load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _load_json(path: Path) -> JsonObject:
    raw: Any = json.loads(_load_text(path))
    if not isinstance(raw, dict):
        raise SystemExit(f"{path.name} must contain a JSON object")
    return cast(JsonObject, raw)


def _require_object(value: Any, label: str) -> JsonObject:
    if not isinstance(value, dict):
        raise SystemExit(f"{label} must be a JSON object")
    return cast(JsonObject, value)


def _require_list(value: Any, label: str) -> list[Any]:
    if not isinstance(value, list):
        raise SystemExit(f"{label} must be a JSON list")
    return value


def _num(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise SystemExit(f"{label} must be a number")
    return float(value)


def _dig(source: JsonObject, *keys: str) -> Any:
    value: Any = source
    for key in keys:
        if not isinstance(value, dict) or key not in value:
            raise SystemExit(f"missing key {'/'.join(keys)}")
        value = cast(JsonObject, value)[key]
    return value


def _round(value: float, digits: int = 6) -> float:
    return round(float(value), digits)


def _int_or(text: str, fallback: int) -> int:
    return int(text) if text.isdigit() else fallback


def _mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _digest(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _csv_text(rows: list[Row]) -> str:
    buffer = io.StringIO()
    fieldnames = list(rows[0].keys()) if rows else []
    writer = csv.DictWriter(buffer, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()


def _write_csv(path: Path, rows: list[Row]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_csv_text(rows), encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _check(check_id: str, name: str, passes: bool, detail: str) -> Row:
    return {"id": check_id, "name": name, "passes": bool(passes), "detail": detail}


# ---------------------------------------------------------------------------
# MIL wrappers over the committed phase matrices (read-only)
# ---------------------------------------------------------------------------


def _find_source_check(source: JsonObject, check_id: str) -> JsonObject:
    for entry in _require_list(source.get("checks"), "checks"):
        row = _require_object(entry, "check")
        if row.get("id") == check_id:
            return row
    raise SystemExit(f"source check {check_id} not found in the committed matrix")


def _matrix_rank(matrix: list[list[float]], tolerance: float = 1e-9) -> int:
    rows = [list(row) for row in matrix]
    n_rows = len(rows)
    n_cols = len(rows[0]) if rows else 0
    scale = max((abs(value) for row in rows for value in row), default=0.0)
    threshold = tolerance * max(scale, 1.0)
    rank = 0
    for col in range(n_cols):
        pivot = max(range(rank, n_rows), key=lambda index: abs(rows[index][col]))
        if abs(rows[pivot][col]) <= threshold:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        pivot_value = rows[rank][col]
        rows[rank] = [value / pivot_value for value in rows[rank]]
        for row in range(n_rows):
            if row != rank and rows[row][col] != 0.0:
                factor = rows[row][col]
                rows[row] = [
                    value - factor * pivot_entry
                    for value, pivot_entry in zip(rows[row], rows[rank], strict=True)
                ]
        rank += 1
        if rank == n_rows:
            break
    return rank


def _mil_row(
    *,
    layer: str,
    source_file: str,
    source: JsonObject,
    original_id: str,
    quantity: str,
    unit: str,
    source_value: Any,
    wrapped_value: Any,
    comparator: str,
    tolerance: float,
    requirements: tuple[str, ...],
    detail: str,
) -> Row:
    check = _find_source_check(source, original_id)
    source_check_passes = bool(check.get("passes", False))
    if comparator == "absolute":
        comparison = abs(float(source_value) - float(wrapped_value)) <= tolerance
    elif comparator == "minimum":
        comparison = float(source_value) >= float(wrapped_value) - tolerance
    elif comparator == "maximum":
        comparison = float(source_value) <= float(wrapped_value) + tolerance
    elif comparator == "absolute_maximum":
        comparison = abs(float(source_value)) <= float(wrapped_value) + tolerance
    elif comparator == "boolean":
        comparison = bool(source_value) == bool(wrapped_value)
    else:
        raise SystemExit(f"unknown MIL comparator {comparator}")
    return {
        "row_id": f"MIL-{layer}-{original_id}",
        "source_module": layer,
        "source_file": source_file,
        "original_check_id": original_id,
        "quantity": quantity,
        "unit": unit,
        "source_value": source_value,
        "wrapped_value": wrapped_value,
        "tolerance": tolerance,
        "comparator": comparator,
        "requirements": ";".join(requirements),
        "source_check_passes": source_check_passes,
        "passes": comparison and source_check_passes,
        "detail": detail,
    }


def _load_mil_sources(
    project_root: Path, params: JsonObject
) -> dict[str, tuple[JsonObject, str, str]]:
    mil = _require_object(params["mil"], "mil")
    sources = _require_object(mil["sources"], "mil sources")
    loaded: dict[str, tuple[JsonObject, str, str]] = {}
    for key in ("P3", "P4", "P6", "P7"):
        relative = str(sources[key])
        path = project_root / relative
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        parsed: Any = json.loads(raw.decode("utf-8"))
        if not isinstance(parsed, dict):
            raise SystemExit(f"{relative} must contain a JSON object")
        loaded[key] = (cast(JsonObject, parsed), relative, digest)
    return loaded


def _mil_rows(loaded: dict[str, tuple[JsonObject, str, str]], params: JsonObject) -> list[Row]:
    mil = _require_object(params["mil"], "mil")
    expected_counts = _require_object(mil["expected_source_checks"], "expected source checks")
    for key, (source, relative, _digest_value) in loaded.items():
        checks = _require_list(source.get("checks"), f"{relative} checks")
        if len(checks) != int(expected_counts[key]):
            raise SystemExit(
                f"{relative}: expected {expected_counts[key]} checks, found {len(checks)}"
            )
    rows: list[Row] = []

    p3, p3_file, _ = loaded["P3"]
    hydro = _require_object(p3["hydrostatics"], "p3 hydrostatics")
    rho = _num(hydro["seawater_density_kg_m3"], "seawater density")
    gravity = _num(hydro["gravity_m_s2"], "gravity")
    atmosphere = _num(hydro["atmospheric_pressure_pa"], "atmospheric pressure")
    depth = _num(hydro["design_depth_m"], "design depth")
    design = _require_object(hydro["design_point"], "p3 design point")
    absolute = _num(design["absolute_pressure_pa"], "absolute pressure")
    differential = _num(design["differential_pressure_pa"], "differential pressure")
    rows.append(
        _mil_row(
            layer="P3",
            source_file=p3_file,
            source=p3,
            original_id="CHK-PRS-01",
            quantity="absolute pressure at the 100 m design depth",
            unit="Pa",
            source_value=absolute,
            wrapped_value=rho * gravity * depth + atmosphere,
            comparator="absolute",
            tolerance=1.0,
            requirements=("SYS-HUL-001",),
            detail=f"rho*g*h + p_atm = {rho}*{gravity}*{depth} + {atmosphere}",
        )
    )
    rows.append(
        _mil_row(
            layer="P3",
            source_file=p3_file,
            source=p3,
            original_id="CHK-PRS-02",
            quantity="differential pressure at the 100 m design depth",
            unit="Pa",
            source_value=differential,
            wrapped_value=rho * gravity * depth,
            comparator="absolute",
            tolerance=1.0,
            requirements=("SYS-HUL-001",),
            detail=f"rho*g*h = {rho}*{gravity}*{depth}",
        )
    )
    dynamics = _require_object(p3["hydrodynamics"], "p3 hydrodynamics")
    cda = _num(dynamics["drag_area_cda_m2"], "drag area")
    efficiency = _num(dynamics["propulsion_efficiency"], "propulsion efficiency")
    cruise = _require_object(dynamics["cruise_point"], "p3 cruise point")
    speed = _num(cruise["speed_m_s"], "cruise speed")
    drag = _num(cruise["drag_force_n"], "cruise drag")
    electrical = _num(cruise["electrical_power_w"], "cruise electrical power")
    wrapped_drag = 0.5 * rho * cda * speed**2
    rows.append(
        _mil_row(
            layer="P3",
            source_file=p3_file,
            source=p3,
            original_id="CHK-DYN-01",
            quantity="drag force at 1.5 m/s cruise",
            unit="N",
            source_value=drag,
            wrapped_value=wrapped_drag,
            comparator="absolute",
            tolerance=0.05,
            requirements=("SYS-PRP-001",),
            detail=f"0.5*rho*CdA*v^2 = 0.5*{rho}*{cda}*{speed}^2",
        )
    )
    rows.append(
        _mil_row(
            layer="P3",
            source_file=p3_file,
            source=p3,
            original_id="CHK-DYN-02",
            quantity="electrical power at 1.5 m/s cruise",
            unit="W",
            source_value=electrical,
            wrapped_value=wrapped_drag * speed / efficiency,
            comparator="absolute",
            tolerance=0.5,
            requirements=("SYS-PRP-001", "SYS-PWR-002"),
            detail=f"drag*v/eta = {_round(wrapped_drag)}*{speed}/{efficiency}",
        )
    )
    reynolds = _require_object(dynamics["reynolds"], "p3 reynolds")
    viscosity = _num(reynolds["dynamic_viscosity_pa_s"], "dynamic viscosity")
    length = _num(reynolds["length_m"], "length")
    reynolds_source = _num(reynolds["reynolds_number"], "reynolds number")
    rows.append(
        _mil_row(
            layer="P3",
            source_file=p3_file,
            source=p3,
            original_id="CHK-DYN-03",
            quantity="Reynolds number at 1.5 m/s over the hull length",
            unit="-",
            source_value=reynolds_source,
            wrapped_value=speed * length / (viscosity / rho),
            comparator="absolute",
            tolerance=10000.0,
            requirements=("SYS-PRP-001",),
            detail=f"v*L/(mu/rho) = {speed}*{length}/({viscosity}/{rho})",
        )
    )
    strength = _require_object(p3["hull_strength"], "p3 hull strength")
    selected = _require_object(strength["selected"], "p3 selected hull")
    required_buckling = _num(strength["required_buckling_factor"], "required buckling factor")
    rows.append(
        _mil_row(
            layer="P3",
            source_file=p3_file,
            source=p3,
            original_id="CHK-STR-02",
            quantity="selected hull buckling factor against the required factor",
            unit="-",
            source_value=_num(selected["buckling_factor"], "buckling factor"),
            wrapped_value=required_buckling,
            comparator="minimum",
            tolerance=0.0,
            requirements=("SYS-HUL-001",),
            detail="selected 10 mm Al 6061-T6 hull; imperfection sensitivity stays an open limitation",
        )
    )
    transit = _require_object(p3["vertical_transit"], "p3 vertical transit")
    rows.append(
        _mil_row(
            layer="P3",
            source_file=p3_file,
            source=p3,
            original_id="CHK-VER-01",
            quantity="ascent time from 100 m",
            unit="s",
            source_value=_num(transit["ascent_time_s"], "ascent time"),
            wrapped_value=_num(transit["transit_depth_m"], "transit depth")
            / _num(transit["ascent_rate_m_s"], "ascent rate"),
            comparator="absolute",
            tolerance=1.0,
            requirements=("SYS-SAF-001",),
            detail="depth / ascent rate",
        )
    )

    p4, p4_file, _ = loaded["P4"]
    pack = _require_object(p4["battery_pack"], "p4 battery pack")
    mission = _require_object(p4["mission_energy"], "p4 mission energy")
    comparison = _require_object(p4["pack_comparison"], "p4 pack comparison")
    reserve = _num(mission["reserve_fraction"], "reserve fraction")
    end_of_life = _num(mission["end_of_life_capacity_fraction"], "end of life fraction")
    mission_energy = _num(mission["mission_energy_wh"], "mission energy")
    usable = _num(pack["nominal_energy_wh"], "pack nominal energy") * (1.0 - reserve) * end_of_life
    margin = usable - mission_energy
    rows.append(
        _mil_row(
            layer="P4",
            source_file=p4_file,
            source=p4,
            original_id="CHK-07",
            quantity="nominal mission energy margin",
            unit="Wh",
            source_value=_num(comparison["margin_wh"], "margin"),
            wrapped_value=margin,
            comparator="minimum",
            tolerance=0.01,
            requirements=("SYS-PWR-001", "SYS-PWR-002"),
            detail=f"usable {_round(usable)} Wh - mission {mission_energy} Wh; margin must stay >= 0",
        )
    )
    peak = _require_object(p4["peak_current"], "p4 peak current")
    rows.append(
        _mil_row(
            layer="P4",
            source_file=p4_file,
            source=p4,
            original_id="CHK-08",
            quantity="peak current at 48 V nominal",
            unit="A",
            source_value=_num(peak["current_at_nominal_v_a"], "peak current 48 V"),
            wrapped_value=_num(peak["peak_power_w"], "peak power")
            / _num(peak["bus_voltage_nominal_v"], "bus voltage"),
            comparator="absolute",
            tolerance=0.01,
            requirements=("SYS-PWR-001",),
            detail="peak power / nominal bus voltage",
        )
    )
    emergency = _require_object(p4["emergency_ascent"], "p4 emergency ascent")
    rows.append(
        _mil_row(
            layer="P4",
            source_file=p4_file,
            source=p4,
            original_id="CHK-13",
            quantity="emergency-ascent energy held in reserve",
            unit="Wh",
            source_value=_num(emergency["held_energy_wh"], "held energy"),
            wrapped_value=_num(emergency["raw_ascent_energy_wh"], "raw ascent energy")
            / end_of_life,
            comparator="absolute",
            tolerance=0.01,
            requirements=("SYS-SAF-001", "SAF-005"),
            detail="raw ascent energy / end-of-life capacity fraction",
        )
    )
    bms = _require_object(p4["bms"], "p4 bms")
    bms_safety = _require_object(bms["safety"], "p4 bms safety")
    bms_rows = [
        _require_object(entry, "bms row") for entry in _require_list(bms["matrix"], "bms matrix")
    ]
    payload_inhibited = all(
        str(entry["payload_release"]).startswith("inhibited") for entry in bms_rows
    )
    protective_safe = all(
        str(entry["thruster_state"]) in SAFE_THRUSTER_STATES
        for entry in bms_rows
        if entry["class"] == "protective"
    )
    rows.append(
        _mil_row(
            layer="P4",
            source_file=p4_file,
            source=p4,
            original_id="CHK-15",
            quantity="BMS actuator effects are safe",
            unit="bool",
            source_value=bool(bms_safety["all_payload_release_inhibited"])
            and bool(bms_safety["protective_rows_with_safe_thruster_state"]),
            wrapped_value=payload_inhibited and protective_safe,
            comparator="boolean",
            tolerance=0.0,
            requirements=("SYS-PWR-003", "SAF-003", "SAF-011"),
            detail=f"{sum(1 for entry in bms_rows if str(entry['payload_release']).startswith('inhibited'))}"
            f"/{len(bms_rows)} payload release inhibited; "
            f"{sum(1 for entry in bms_rows if entry['class'] == 'protective' and str(entry['thruster_state']) in SAFE_THRUSTER_STATES)}"
            " protective rows with a safe thruster state",
        )
    )

    p6, p6_file, _ = loaded["P6"]
    p6_metrics = _require_object(p6["metrics"], "p6 metrics")
    eskf = _require_object(p6_metrics["eskf"], "p6 eskf")
    travelled = _num(p6_metrics["travelled_distance_m"], "travelled distance")
    percent = _num(eskf["percent_of_distance_3d"], "percent of distance")
    wrapped_percent = _num(eskf["final_error_3d_m"], "final error") / travelled * 100.0
    rows.append(
        _mil_row(
            layer="P6",
            source_file=p6_file,
            source=p6,
            original_id="NAV-TGT-01",
            quantity="ESKF error as percent of travelled distance",
            unit="%",
            source_value=percent,
            wrapped_value=wrapped_percent,
            comparator="absolute",
            tolerance=0.001,
            requirements=("SYS-NAV-002",),
            detail="final 3-D error / travelled distance * 100; target stays below 0.5 %",
        )
    )
    dropout = _require_object(p6_metrics["dropout"], "p6 dropout")
    max_std = _num(dropout["max_position_std_m"], "max position std")
    threshold = _num(dropout["warning_threshold_m"], "warning threshold")
    warning_time = _num(dropout["warning_time_s"], "warning time")
    window_start = _num(dropout["start_s"], "dropout start")
    window_end = _num(dropout["end_s"], "dropout end")
    rows.append(
        _mil_row(
            layer="P6",
            source_file=p6_file,
            source=p6,
            original_id="NAV-DRP-07",
            quantity="mission-manager warning follows the uncertainty policy",
            unit="bool",
            source_value=bool(dropout["warning_required"]),
            wrapped_value=max_std > threshold and window_start <= warning_time <= window_end,
            comparator="boolean",
            tolerance=0.0,
            requirements=("SYS-NAV-003", "SAF-010"),
            detail=f"max std {max_std} m > threshold {threshold} m; warning at {warning_time} s "
            f"inside the {window_start}-{window_end} s dropout",
        )
    )

    p7, p7_file, _ = loaded["P7"]
    p7_metrics = _require_object(p7["metrics"], "p7 metrics")
    depth_step = _require_object(p7_metrics["depth_step"], "p7 depth step")
    depth_nominal = _require_object(depth_step["nominal"], "p7 depth nominal")
    rows.append(
        _mil_row(
            layer="P7",
            source_file=p7_file,
            source=p7,
            original_id="GNC-DEP-01",
            quantity="depth steady-state error against acceptance",
            unit="m",
            source_value=_num(depth_nominal["steady_state_error_m"], "depth steady error"),
            wrapped_value=_num(depth_step["acceptance_m"], "depth acceptance"),
            comparator="absolute_maximum",
            tolerance=0.0,
            requirements=("SYS-CTL-001", "SAF-001"),
            detail="|steady-state error| <= acceptance",
        )
    )
    heading_step = _require_object(p7_metrics["heading_step"], "p7 heading step")
    heading_nominal = _require_object(heading_step["nominal"], "p7 heading nominal")
    rows.append(
        _mil_row(
            layer="P7",
            source_file=p7_file,
            source=p7,
            original_id="GNC-HEA-01",
            quantity="heading steady-state error against acceptance",
            unit="deg",
            source_value=_num(heading_nominal["steady_state_error_deg"], "heading steady error"),
            wrapped_value=_num(heading_step["acceptance_deg"], "heading acceptance"),
            comparator="absolute_maximum",
            tolerance=0.0,
            requirements=("SYS-CTL-002",),
            detail="|steady-state error| <= acceptance",
        )
    )
    allocation = _require_object(p7_metrics["allocation"], "p7 allocation")
    matrix = [
        [_num(value, "allocation entry") for value in _require_list(entry, "allocation row")]
        for entry in _require_list(allocation["matrix"], "allocation matrix")
    ]
    rows.append(
        _mil_row(
            layer="P7",
            source_file=p7_file,
            source=p7,
            original_id="GNC-ALL-01",
            quantity="allocation matrix rank",
            unit="-",
            source_value=int(_num(allocation["rank"], "allocation rank")),
            wrapped_value=_matrix_rank(matrix),
            comparator="absolute",
            tolerance=0.0,
            requirements=("SYS-PRP-002",),
            detail="independent Gaussian-elimination rank of the committed 4x8 matrix",
        )
    )
    rows.append(
        _mil_row(
            layer="P7",
            source_file=p7_file,
            source=p7,
            original_id="GNC-ALL-02",
            quantity="pseudo-inverse identity residual",
            unit="-",
            source_value=_num(allocation["identity_residual"], "identity residual"),
            wrapped_value=1e-12,
            comparator="maximum",
            tolerance=0.0,
            requirements=("SYS-PRP-002",),
            detail="|B B+ - I| must stay at numerical noise",
        )
    )
    return rows


# ---------------------------------------------------------------------------
# SIL rows from the P5 host firmware verification report
# ---------------------------------------------------------------------------


def _sil_rows(project_root: Path, params: JsonObject) -> list[Row]:
    config = _require_object(params["sil"], "sil")
    expected = _require_object(config["expected"], "sil expected")
    relative = str(config["source"])
    text = _load_text(project_root / relative)
    result_match = re.search(r"\*\*Result:\*\*\s*`([^`]+)`", text)
    checks_match = re.search(r"\*\*Checks:\*\*\s*(\d+);\s*\*\*failures:\*\*\s*(\d+)", text)
    target_match = re.search(r"\*\*Target build:\*\*\s*`([^`]+)`", text)
    ubsan_active = "UBSan" in text and "-fsanitize=undefined" in text
    observed: dict[str, str] = {
        "host build": result_match.group(1) if result_match else "NOT_FOUND",
        "executed checks": checks_match.group(1) if checks_match else "NOT_FOUND",
        "check failures": checks_match.group(2) if checks_match else "NOT_FOUND",
        "UBsan": "active" if ubsan_active else "inactive",
        "target build": target_match.group(1) if target_match else "NOT_FOUND",
    }
    expected_values: dict[str, str] = {
        "host build": str(expected["host_build"]),
        "executed checks": str(expected["checks"]),
        "check failures": str(expected["failures"]),
        "UBsan": "active" if bool(expected["ubsan_active"]) else "inactive",
        "target build": str(expected["target_build"]),
    }
    details: dict[str, str] = {
        "host build": "C11 host build with -Wall -Wextra -Werror -pedantic",
        "executed checks": "host firmware checks reported by the verification run",
        "check failures": "host firmware failures reported by the verification run",
        "UBsan": "-fsanitize=undefined -fno-sanitize-recover=all active in the host build",
        "target build": "no STM32 toolchain or hardware; no target execution is claimed",
    }
    rows: list[Row] = []
    for index, item in enumerate(
        ("host build", "executed checks", "check failures", "UBsan", "target build"), start=1
    ):
        passes = observed[item] == expected_values[item]
        if item == "target build":
            status = "BLOCKED_NOT_EXECUTED" if passes else "FAIL"
        else:
            status = "PASS" if passes else "FAIL"
        rows.append(
            {
                "row_id": f"SIL-P5-{index:02d}",
                "layer": "SIL",
                "source": relative,
                "item": item,
                "expected": expected_values[item],
                "observed": observed[item],
                "status": status,
                "detail": details[item],
            }
        )
    return rows


# ---------------------------------------------------------------------------
# Reduced-order Monte Carlo mission screening
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class MonteCarloConfig:
    seed: int
    trials: int
    dt_s: float
    mission_speed_mps: float
    waypoints: tuple[tuple[float, float], ...]
    current_min_mps: float
    current_max_mps: float
    dropout_min_s: float
    dropout_max_s: float
    dropout_start_min_fraction: float
    dropout_start_max_fraction: float
    energy_min_wh: float
    energy_max_wh: float
    leak_probability: float
    leak_fraction_min: float
    leak_fraction_max: float
    nav_bound_m: float
    nav_relax_tau_s: float
    nav_drift_mps: float
    nav_warn_m: float
    nav_abort_m: float
    payload_fraction: float
    payload_tolerance_m: float
    ascent_energy_wh: float
    abort_floor_wh: float
    max_speed_mps: float
    nonprop_power_w: float
    prop_coefficient: float
    documented_outcomes: tuple[str, ...]


@dataclass(frozen=True)
class TrialResult:
    index: int
    current_mps: float
    current_direction_deg: float
    dropout_s: float
    initial_energy_wh: float
    leak: bool
    outcome: str
    final_energy_wh: float
    max_nav_error_m: float
    payload_released: bool
    duration_s: float
    warning_raised: bool


def _mission_waypoints(
    lines: int, spacing_m: float, line_length_m: float
) -> tuple[tuple[float, float], ...]:
    points: list[tuple[float, float]] = [(0.0, 0.0)]
    for line in range(lines):
        y = line * spacing_m
        points.append((line_length_m, y) if line % 2 == 0 else (0.0, y))
        if line + 1 < lines:
            points.append((points[-1][0], (line + 1) * spacing_m))
    return tuple(points)


def _path_length(waypoints: tuple[tuple[float, float], ...]) -> float:
    total = 0.0
    for (x0, y0), (x1, y1) in zip(waypoints, waypoints[1:], strict=False):
        total += math.hypot(x1 - x0, y1 - y0)
    return total


def _monte_carlo_config(
    params: JsonObject, loaded: dict[str, tuple[JsonObject, str, str]]
) -> MonteCarloConfig:
    mc = _require_object(params["monte_carlo"], "monte_carlo")
    current_range = _require_list(mc["current_range_mps"], "current range")
    dropout_range = _require_list(mc["dvl_dropout_range_s"], "dropout range")
    dropout_start = _require_list(mc["dvl_dropout_start_fraction_range"], "dropout start range")
    energy_range = _require_list(mc["initial_usable_energy_range_wh"], "energy range")
    leak_fraction = _require_list(mc["leak_time_fraction_range"], "leak fraction range")
    outcomes = tuple(str(item) for item in _require_list(mc["outcomes_documented"], "outcomes"))

    p3 = loaded["P3"][0]
    hydro = _require_object(p3["hydrostatics"], "p3 hydrostatics")
    rho = _num(hydro["seawater_density_kg_m3"], "seawater density")
    dynamics = _require_object(p3["hydrodynamics"], "p3 hydrodynamics")
    cda = _num(dynamics["drag_area_cda_m2"], "drag area")
    efficiency = _num(dynamics["propulsion_efficiency"], "propulsion efficiency")
    cruise = _require_object(dynamics["cruise_point"], "p3 cruise point")
    prop_coefficient = 0.5 * rho * cda / efficiency
    cruise_power = _num(cruise["electrical_power_w"], "cruise power")
    p4 = loaded["P4"][0]
    average_power = _num(_dig(p4, "mission_energy", "average_power_w"), "average power")
    nonprop_power = average_power - cruise_power
    ascent_energy = _num(_dig(p4, "emergency_ascent", "held_energy_wh"), "ascent energy")
    nav_drift = _num(_dig(loaded["P6"][0], "metrics", "dropout", "drift_rate_mps"), "drift rate")

    waypoints = _mission_waypoints(
        int(_num(mc["survey_lines"], "survey lines")),
        _num(mc["line_spacing_m"], "line spacing"),
        _num(mc["line_length_m"], "line length"),
    )
    return MonteCarloConfig(
        seed=int(_num(mc["seed"], "mc seed")),
        trials=int(_num(mc["trials"], "mc trials")),
        dt_s=_num(mc["dt_s"], "mc dt"),
        mission_speed_mps=_num(mc["mission_speed_mps"], "mission speed"),
        waypoints=waypoints,
        current_min_mps=_num(current_range[0], "current min"),
        current_max_mps=_num(current_range[1], "current max"),
        dropout_min_s=_num(dropout_range[0], "dropout min"),
        dropout_max_s=_num(dropout_range[1], "dropout max"),
        dropout_start_min_fraction=_num(dropout_start[0], "dropout start min"),
        dropout_start_max_fraction=_num(dropout_start[1], "dropout start max"),
        energy_min_wh=_num(energy_range[0], "energy min"),
        energy_max_wh=_num(energy_range[1], "energy max"),
        leak_probability=_num(mc["leak_probability"], "leak probability"),
        leak_fraction_min=_num(leak_fraction[0], "leak fraction min"),
        leak_fraction_max=_num(leak_fraction[1], "leak fraction max"),
        nav_bound_m=_num(mc["nav_error_bound_m"], "nav bound"),
        nav_relax_tau_s=_num(mc["nav_relax_tau_s"], "nav relax tau"),
        nav_drift_mps=nav_drift,
        nav_warn_m=_num(mc["nav_warn_m"], "nav warn"),
        nav_abort_m=_num(mc["nav_abort_m"], "nav abort"),
        payload_fraction=_num(mc["payload_distance_fraction"], "payload fraction"),
        payload_tolerance_m=_num(mc["payload_site_tolerance_m"], "payload tolerance"),
        ascent_energy_wh=ascent_energy,
        abort_floor_wh=_num(mc["abort_floor_wh"], "abort floor"),
        max_speed_mps=_num(mc["max_through_water_speed_mps"], "max speed"),
        nonprop_power_w=nonprop_power,
        prop_coefficient=prop_coefficient,
        documented_outcomes=outcomes,
    )


def _simulate_trial(rng: random.Random, config: MonteCarloConfig, index: int) -> TrialResult:
    current_mps = rng.uniform(config.current_min_mps, config.current_max_mps)
    direction_deg = rng.uniform(0.0, 360.0)
    direction_rad = math.radians(direction_deg)
    current_x = current_mps * math.cos(direction_rad)
    current_y = current_mps * math.sin(direction_rad)
    dropout_s = rng.uniform(config.dropout_min_s, config.dropout_max_s)
    dropout_start_fraction = rng.uniform(
        config.dropout_start_min_fraction, config.dropout_start_max_fraction
    )
    initial_energy = rng.uniform(config.energy_min_wh, config.energy_max_wh)
    leak = rng.random() < config.leak_probability
    leak_fraction = rng.uniform(config.leak_fraction_min, config.leak_fraction_max)

    total = _path_length(config.waypoints)
    nominal_duration = total / config.mission_speed_mps
    dropout_start = dropout_start_fraction * nominal_duration
    dropout_end = dropout_start + dropout_s
    leak_time = leak_fraction * nominal_duration

    x = 0.0
    y = 0.0
    target = 1
    distance = 0.0
    time_s = 0.0
    energy = initial_energy
    nav_error = 0.5
    max_nav = nav_error
    warning = False
    payload_released = False
    leak_active = False
    outcome = "MISSION_COMPLETE"

    while distance < total - 1e-9:
        remaining = config.mission_speed_mps * config.dt_s
        while remaining > 1e-9 and target < len(config.waypoints):
            target_x, target_y = config.waypoints[target]
            dx = target_x - x
            dy = target_y - y
            segment = math.hypot(dx, dy)
            if segment < 1e-9:
                target += 1
                continue
            step = min(remaining, segment)
            unit_x = dx / segment
            unit_y = dy / segment
            through_x = unit_x * config.mission_speed_mps - current_x
            through_y = unit_y * config.mission_speed_mps - current_y
            through_speed = math.hypot(through_x, through_y)
            if through_speed > config.max_speed_mps:
                outcome = "SAFE_ABORT_MANEUVER"
                break
            power = config.nonprop_power_w + config.prop_coefficient * through_speed**3
            energy -= power * (step / config.mission_speed_mps) / 3600.0
            x += unit_x * step
            y += unit_y * step
            distance += step
            remaining -= step
            if step >= segment - 1e-9:
                target += 1
        time_s += config.dt_s
        if dropout_start <= time_s < dropout_end:
            nav_error += config.nav_drift_mps * config.dt_s
        else:
            relax = min(1.0, config.dt_s / config.nav_relax_tau_s)
            nav_error += (config.nav_bound_m - nav_error) * relax
        nav_error = max(nav_error, 0.0)
        max_nav = max(max_nav, nav_error)
        if nav_error > config.nav_warn_m:
            warning = True

        if outcome != "MISSION_COMPLETE":
            break
        if leak and not leak_active and time_s >= leak_time:
            leak_active = True
            outcome = "SAFE_ABORT_LEAK" if energy >= config.ascent_energy_wh else "UNSAFE"
            break
        if nav_error > config.nav_abort_m:
            outcome = "SAFE_ABORT_NAV"
            break
        if (
            distance >= config.payload_fraction * total
            and not payload_released
            and nav_error <= config.payload_tolerance_m
        ):
            payload_released = True
        if energy <= 0.0:
            outcome = "UNSAFE"
            break
        if energy <= config.abort_floor_wh:
            outcome = "SAFE_ABORT_ENERGY"
            break

    return TrialResult(
        index=index,
        current_mps=current_mps,
        current_direction_deg=direction_deg,
        dropout_s=dropout_s,
        initial_energy_wh=initial_energy,
        leak=leak,
        outcome=outcome,
        final_energy_wh=energy,
        max_nav_error_m=max_nav,
        payload_released=payload_released,
        duration_s=time_s,
        warning_raised=warning,
    )


def _run_monte_carlo(config: MonteCarloConfig) -> list[TrialResult]:
    rng = random.Random(config.seed)
    return [_simulate_trial(rng, config, index) for index in range(config.trials)]


def _mc_digest(trials: list[TrialResult]) -> str:
    payload = [
        (
            trial.index,
            trial.outcome,
            _round(trial.final_energy_wh, 6),
            _round(trial.max_nav_error_m, 6),
            trial.payload_released,
            _round(trial.duration_s, 3),
        )
        for trial in trials
    ]
    return _digest(payload)


def _summarize_monte_carlo(config: MonteCarloConfig, trials: list[TrialResult]) -> JsonObject:
    counts: dict[str, int] = {outcome: 0 for outcome in config.documented_outcomes}
    for trial in trials:
        if trial.outcome not in counts:
            counts[trial.outcome] = 0
        counts[trial.outcome] += 1
    unsafe = counts.get("UNSAFE", 0)
    total = len(trials)
    return {
        "seed": config.seed,
        "trials": total,
        "dt_s": config.dt_s,
        "mission_speed_mps": config.mission_speed_mps,
        "mission_path_length_m": _round(_path_length(config.waypoints), 6),
        "waypoints": len(config.waypoints),
        "nominal_duration_s": _round(_path_length(config.waypoints) / config.mission_speed_mps, 3),
        "current_range_mps": [config.current_min_mps, config.current_max_mps],
        "dvl_dropout_range_s": [config.dropout_min_s, config.dropout_max_s],
        "initial_usable_energy_range_wh": [config.energy_min_wh, config.energy_max_wh],
        "leak_probability": config.leak_probability,
        "power_model": {
            "non_propulsion_w": _round(config.nonprop_power_w, 6),
            "propulsion_coefficient_w_per_mps3": _round(config.prop_coefficient, 6),
            "basis": "P4 268 W average minus P3 96.094 W cruise propulsion; P3 0.5*rho*CdA/eta",
        },
        "ascent_energy_wh": config.ascent_energy_wh,
        "nav_drift_mps": config.nav_drift_mps,
        "nav_warn_m": config.nav_warn_m,
        "nav_abort_m": config.nav_abort_m,
        "abort_floor_wh": config.abort_floor_wh,
        "counts": counts,
        "fractions": {outcome: _round(count / total, 6) for outcome, count in counts.items()},
        "outcomes_documented": list(config.documented_outcomes),
        "all_trials_documented": set(counts) <= set(config.documented_outcomes),
        "unsafe_upper_bound_95": _round(3.0 / total, 6) if unsafe == 0 else 1.0,
        "unsafe_upper_bound_basis": "Rule of three: 0 events in N trials gives a 95 % upper bound near 3/N; "
        "this is a screening bound, not a reliability or safety proof.",
        "payload_releases": sum(1 for trial in trials if trial.payload_released),
        "trials_with_warning": sum(1 for trial in trials if trial.warning_raised),
        "mean_current_mps": _round(_mean([trial.current_mps for trial in trials]), 6),
        "mean_initial_energy_wh": _round(_mean([trial.initial_energy_wh for trial in trials]), 6),
        "mean_final_energy_wh": _round(_mean([trial.final_energy_wh for trial in trials]), 6),
        "mean_dropout_s": _round(_mean([trial.dropout_s for trial in trials]), 6),
        "mean_max_nav_error_m": _round(_mean([trial.max_nav_error_m for trial in trials]), 6),
    }


_OUTCOME_NOTES: dict[str, str] = {
    "MISSION_COMPLETE": "Survey path finished with energy above the abort floor and no fault.",
    "SAFE_ABORT_ENERGY": "Reserve floor reached; controlled ascent and beacon, payload locked.",
    "SAFE_ABORT_NAV": "Position uncertainty exceeded the validity limit; position tasks suspended, ascent.",
    "SAFE_ABORT_LEAK": "Leak detected; thrusters off, payload locked or latched if already released, emergency ascent within reserve.",
    "SAFE_ABORT_MANEUVER": "Through-water speed demand exceeded the vehicle limit; controlled abort.",
    "UNSAFE": "Outcome the safety policy must prevent; must be zero in this campaign.",
    "TOTAL": "Reduced-order screening only; not a reliability or safety proof.",
}


def _mc_summary_rows(config: MonteCarloConfig, trials: list[TrialResult]) -> list[Row]:
    rows: list[Row] = []
    for outcome in (*config.documented_outcomes, "TOTAL"):
        selected = (
            trials
            if outcome == "TOTAL"
            else [trial for trial in trials if trial.outcome == outcome]
        )
        count = len(selected)
        rows.append(
            {
                "outcome": outcome,
                "count": count,
                "fraction": _round(count / len(trials), 6),
                "mean_current_mps": _round(_mean([trial.current_mps for trial in selected]), 6),
                "mean_dropout_s": _round(_mean([trial.dropout_s for trial in selected]), 6),
                "mean_initial_energy_wh": _round(
                    _mean([trial.initial_energy_wh for trial in selected]), 6
                ),
                "mean_final_energy_wh": _round(
                    _mean([trial.final_energy_wh for trial in selected]), 6
                ),
                "mean_max_nav_error_m": _round(
                    _mean([trial.max_nav_error_m for trial in selected]), 6
                ),
                "payload_releases": sum(1 for trial in selected if trial.payload_released),
                "note": _OUTCOME_NOTES.get(outcome, ""),
            }
        )
    return rows


# ---------------------------------------------------------------------------
# Requirement coverage
# ---------------------------------------------------------------------------


def _parse_requirement_ids(project_root: Path, params: JsonObject) -> dict[str, list[str]]:
    sources = _require_object(params["requirement_sources"], "requirement_sources")
    parsed: dict[str, list[str]] = {}
    for kind in ("SYS", "SWR", "SAF"):
        text = _load_text(project_root / str(sources[kind]))
        parsed[kind] = REQUIREMENT_PATTERNS[kind].findall(text)
    return parsed


def _coverage_rows(
    requirement_ids: dict[str, list[str]], params: JsonObject, cards_by_id: dict[str, Card]
) -> list[Row]:
    mapping = _require_object(params["requirement_mapping"], "requirement_mapping")
    sources = _require_object(params["requirement_sources"], "requirement_sources")
    rows: list[Row] = []
    for kind in ("SYS", "SWR", "SAF"):
        for requirement in requirement_ids[kind]:
            raw = mapping.get(requirement)
            requested = [str(item) for item in _require_list(raw, requirement)] if raw else []
            valid = [card_id for card_id in requested if card_id in cards_by_id]
            host = [card_id for card_id in valid if cards_by_id[card_id].kind == "HOST"]
            physical = [card_id for card_id in valid if cards_by_id[card_id].kind == "PHYSICAL"]
            rows.append(
                {
                    "requirement_id": requirement,
                    "requirement_type": kind,
                    "source_file": str(sources[kind]),
                    "card_ids": ";".join(valid),
                    "card_count": len(valid),
                    "host_card_count": len(host),
                    "physical_card_count": len(physical),
                    "closure_status": "OPEN",
                }
            )
    return rows


# ---------------------------------------------------------------------------
# Test cards
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Card:
    card_id: str
    category: str
    kind: str
    title: str
    preconditions: tuple[str, ...]
    steps: tuple[str, ...]
    pass_criteria: str
    abort_criteria: str


def _host_cards() -> list[Card]:
    return [
        Card(
            card_id="TC-HOST-P3-PRESSURE",
            category=HOST_CATEGORY,
            kind="HOST",
            title="Pressure, hydrostatics and hull-strength cross-check (P3)",
            preconditions=(
                "03-mechanical-and-hydrodynamics/data/p3_results.json at the committed revision",
                "Python 3.10+ with the standard library only",
            ),
            steps=(
                "Run `python3 analysis/run_p9_analysis.py` from 09-verification-and-validation.",
                "Confirm MIL-P3-CHK-PRS-01 and MIL-P3-CHK-PRS-02 pass with the 1 Pa tolerance.",
                "Confirm MIL-P3-CHK-STR-02 keeps the selected hull buckling factor above 2.0.",
                "Archive data/p9_mil_results.csv as the host evidence record.",
            ),
            pass_criteria="All P3 pressure and strength MIL rows pass with the original check IDs preserved.",
            abort_criteria="A source value changed, a check ID is missing, or any MIL row fails.",
        ),
        Card(
            card_id="TC-HOST-P3-DRAG",
            category=HOST_CATEGORY,
            kind="HOST",
            title="Drag, propulsion power and Reynolds cross-check (P3)",
            preconditions=(
                "03-mechanical-and-hydrodynamics/data/p3_results.json at the committed revision",
                "Python 3.10+ with the standard library only",
            ),
            steps=(
                "Run `python3 analysis/run_p9_analysis.py` from 09-verification-and-validation.",
                "Confirm MIL-P3-CHK-DYN-01 reproduces 28.828125 N at 1.5 m/s.",
                "Confirm MIL-P3-CHK-DYN-02 reproduces 96.09375 W electrical and MIL-P3-CHK-DYN-03 the Reynolds number.",
                "Archive data/p9_mil_results.csv as the host evidence record.",
            ),
            pass_criteria="All three hydrodynamic MIL rows pass within 0.05 N, 0.5 W and 10000 Reynolds.",
            abort_criteria="Any hydrodynamic MIL row fails or the source check no longer passes.",
        ),
        Card(
            card_id="TC-HOST-P4-ENERGY",
            category=HOST_CATEGORY,
            kind="HOST",
            title="Mission energy, pack margin and peak-current cross-check (P4)",
            preconditions=(
                "04-power-and-energy/data/p4_results.json at the committed revision",
                "Python 3.10+ with the standard library only",
            ),
            steps=(
                "Run `python3 analysis/run_p9_analysis.py` from 09-verification-and-validation.",
                "Confirm MIL-P4-CHK-07 reproduces the 159.36 Wh nominal margin and keeps it non-negative.",
                "Confirm MIL-P4-CHK-08 reproduces 50.833 A at 48 V and MIL-P4-CHK-13 the held ascent energy.",
                "Archive data/p9_mil_results.csv as the host evidence record.",
            ),
            pass_criteria="All P4 energy MIL rows pass and the nominal margin stays positive.",
            abort_criteria="A P4 MIL row fails or the nominal margin becomes negative.",
        ),
        Card(
            card_id="TC-HOST-P4-BMS",
            category=HOST_CATEGORY,
            kind="HOST",
            title="BMS protection matrix and actuator safety (P4)",
            preconditions=(
                "04-power-and-energy/data/p4_results.json at the committed revision",
                "Python 3.10+ with the standard library only",
            ),
            steps=(
                "Run `python3 analysis/run_p9_analysis.py` from 09-verification-and-validation.",
                "Confirm MIL-P4-CHK-15 recomputes payload-release inhibition for all BMS rows.",
                "Confirm every protective BMS row commands a safe thruster state.",
                "Archive data/p9_mil_results.csv as the host evidence record.",
            ),
            pass_criteria="All BMS rows inhibit payload release and all protective rows leave thrusters safe.",
            abort_criteria="Any BMS row can release the payload or leaves thrusters energized on a protective trip.",
        ),
        Card(
            card_id="TC-HOST-P5-FIRMWARE",
            category=HOST_CATEGORY,
            kind="HOST",
            title="Host firmware verification under UBSan (P5)",
            preconditions=(
                "05-embedded-control/firmware/reports/host_verification.md at the committed revision",
                "No STM32 toolchain or target hardware is claimed",
            ),
            steps=(
                "Run `python3 analysis/run_p9_analysis.py` from 09-verification-and-validation.",
                "Confirm the SIL rows report host build PASS with 57 checks and 0 failures.",
                "Confirm UBSan is recorded as active in the host build.",
                "Confirm the target build row stays BLOCKED_NOT_EXECUTED.",
                "Archive data/p9_sil_results.csv as the host evidence record.",
            ),
            pass_criteria="Host build PASS, 57 checks, 0 failures, UBSan active, target build BLOCKED_NOT_EXECUTED.",
            abort_criteria="A host check fails, UBSan is missing, or a target execution is claimed.",
        ),
        Card(
            card_id="TC-HOST-P6-ESKF",
            category=HOST_CATEGORY,
            kind="HOST",
            title="ESKF navigation accuracy cross-check (P6)",
            preconditions=(
                "06-navigation-and-fusion/data/p6_results.json at the committed revision",
                "Python 3.10+ with the standard library only",
            ),
            steps=(
                "Run `python3 analysis/run_p9_analysis.py` from 09-verification-and-validation.",
                "Confirm MIL-P6-NAV-TGT-01 recomputes 0.469 % from 2.125448 m over 453.526264 m.",
                "Confirm the recomputed percentage stays below the 0.5 % target and the source check passes.",
                "Archive data/p9_mil_results.csv as the host evidence record.",
            ),
            pass_criteria="The ESKF percentage of distance is reproduced within 0.001 and stays below 0.5 %.",
            abort_criteria="The percentage differs or moves above 0.5 %.",
        ),
        Card(
            card_id="TC-HOST-P6-DROPOUT",
            category=HOST_CATEGORY,
            kind="HOST",
            title="DVL dropout, uncertainty and outlier gate (P6)",
            preconditions=(
                "06-navigation-and-fusion/data/p6_results.json at the committed revision",
                "Python 3.10+ with the standard library only",
            ),
            steps=(
                "Run `python3 analysis/run_p9_analysis.py` from 09-verification-and-validation.",
                "Confirm MIL-P6-NAV-DRP-07 shows the warning decision from max std 4.921247 m against 2.0 m.",
                "Confirm the warning time lies inside the 120-180 s dropout window.",
                "Confirm the source NAV-GATE-04 row still rejects the injected 3 m/s DVL outlier.",
            ),
            pass_criteria="The uncertainty warning is reproduced and the outlier gate remains closed.",
            abort_criteria="No warning, a warning outside the dropout window, or an accepted outlier.",
        ),
        Card(
            card_id="TC-HOST-P7-CONTROL",
            category=HOST_CATEGORY,
            kind="HOST",
            title="Depth and heading step response (P7)",
            preconditions=(
                "07-guidance-and-control/data/p7_results.json at the committed revision",
                "Python 3.10+ with the standard library only",
            ),
            steps=(
                "Run `python3 analysis/run_p9_analysis.py` from 09-verification-and-validation.",
                "Confirm MIL-P7-GNC-DEP-01 keeps the -0.0012 m steady error inside +/-0.10 m.",
                "Confirm MIL-P7-GNC-HEA-01 keeps the 0.006604 deg steady error inside +/-2 deg.",
                "Confirm the overshoot and settling source checks still pass.",
            ),
            pass_criteria="Depth and heading steady-state errors stay inside their acceptance bands.",
            abort_criteria="Either steady-state error leaves its acceptance band.",
        ),
        Card(
            card_id="TC-HOST-P7-ALLOCATION",
            category=HOST_CATEGORY,
            kind="HOST",
            title="Thruster allocation rank, saturation and failure (P7)",
            preconditions=(
                "07-guidance-and-control/data/p7_results.json at the committed revision",
                "Python 3.10+ with the standard library only",
            ),
            steps=(
                "Run `python3 analysis/run_p9_analysis.py` from 09-verification-and-validation.",
                "Confirm MIL-P7-GNC-ALL-01 recomputes rank 4 from the committed 4x8 matrix.",
                "Confirm MIL-P7-GNC-ALL-02 keeps the pseudo-inverse identity residual at numerical noise.",
                "Confirm the source one-thruster failure rows keep heave and yaw controllable.",
            ),
            pass_criteria="Rank 4, identity residual <= 1e-12 and one-thruster failure rows pass.",
            abort_criteria="Rank loss, a residual above 1e-12, or a failure row losing heave or yaw.",
        ),
    ]


def _physical_cards() -> list[Card]:
    return [
        Card(
            card_id="TC-PHYS-HYDROSTATIC_PRESSURE",
            category="HYDROSTATIC_PRESSURE",
            kind="PHYSICAL",
            title="Hydrostatic pressure test of the pressure hull and penetrators to 1.25 x design pressure",
            preconditions=(
                "Hull and penetrators assembled and inspected",
                "Pressure chamber available, calibrated and operated by a qualified crew",
                "No battery or energized electronics installed",
                "Strain, leak and reference pressure instrumentation connected",
                "Test director and chamber operator present",
                "Test plan approved for the 125 m equivalent (1.25 x 100 m design)",
            ),
            steps=(
                "Record the hull serial number, penetrator list, chamber certificate and instrument calibration; confirm no battery or energized electronics are installed.",
                "Install the hull in the chamber with leak sensors, strain gauges and a reference pressure transducer connected and zeroed.",
                "Close and secure the chamber; pressurize to 0.25 MPa (about 25 m equivalent) at no more than 0.10 MPa/min; hold 5 min and record leak and strain channels.",
                "Continue to 0.63 MPa (about 62.5 m, 0.5 x design); hold 10 min; record pressure, strain and leak channels.",
                "Continue to 1.01 MPa (100 m, 1.0 x design); hold 15 min; record.",
                "Continue to 1.26 MPa (125 m, 1.25 x design); hold 30 min; record pressure, strain, temperature and leak channels every minute.",
                "Depressurize at no more than 0.10 MPa/min; open the chamber and inspect seals, penetrators, windows and hull surfaces for water ingress or permanent deformation.",
                "If any seal creep appears, repeat a 10 min hold at 1.01 MPa as a second-cycle check; dry and document the hull.",
                "Sign the test record pass or abort, attach the raw instrument files and update the verification report.",
            ),
            pass_criteria="No leak alarm, no water ingress, no permanent strain offset above 0.05 %, penetrator torque within specification and a stable 30 min hold at 125 m equivalent within +/-2 % pressure.",
            abort_criteria="Any leak alarm, acoustic-emission event, strain beyond the yield indication, uncontrolled pressure loss, water in the instrumentation path or chamber fault.",
        ),
        Card(
            card_id="TC-PHYS-LEAK",
            category="LEAK",
            kind="PHYSICAL",
            title="Leak detection and fail-safe reaction test in every dry compartment",
            preconditions=(
                "Vehicle assembled without the propulsion battery",
                "Leak sensors installed in every dry compartment",
                "Safety MCU connected to a host test console",
                "Payload simulator and thruster load simulators connected",
                "No wet operation",
            ),
            steps=(
                "Verify that each dry compartment has at least one leak sensor reporting to the safety MCU and record the channel list.",
                "Inject a wet signal at the electronics-compartment sensor; confirm thrusters disable, the payload locks and emergency ascent is commanded within the specified reaction time.",
                "Repeat the injection in the battery compartment; confirm the BMS leak interlock opens the main contactor in addition to the safety reaction.",
                "Repeat in the payload bay; confirm the payload gate stays fail-closed and latched.",
                "Verify the operator display shows the leak event, the affected compartment and the ascent command, and that the event reaches persistent storage.",
                "Clear the fault, dry the sensor and confirm a manual reset is required before the vehicle can re-arm.",
                "Record reaction times, channel IDs and pass or abort.",
            ),
            pass_criteria="Every compartment detects the injected leak; thrusters off, payload locked and ascent commanded; event logged; manual reset required.",
            abort_criteria="An undetected compartment, a delayed reaction, a possible payload release, no ascent command or no log entry.",
        ),
        Card(
            card_id="TC-PHYS-POOL",
            category="POOL",
            kind="PHYSICAL",
            title="Shallow pool test: buoyancy, trim, depth hold, heading hold and emergency ascent",
            preconditions=(
                "Ballasted vehicle with a dummy payload",
                "Pool at least 5 m deep with safety divers or a tether",
                "Propellers guarded",
                "Emergency ascent weight or ballast drop installed",
                "Leak sensors verified",
                "Operator console and dead-man switch available",
            ),
            steps=(
                "Weigh and trim the vehicle for neutral buoyancy in the pool; record mass, trim and reserve buoyancy.",
                "Lower the vehicle to 2 m; hold depth for 10 min and record depth error, pitch and roll.",
                "Command 1 m depth steps up and down; record the steady-state error against the +/-0.10 m acceptance.",
                "Command a 30 deg heading step; record the steady-state error against the +/-2 deg acceptance.",
                "Drop the dead-man switch; confirm the safety path commands emergency ascent and the vehicle surfaces within the specified time.",
                "Inject a leak sensor signal; confirm thrusters stop, the payload locks and ascent occurs.",
                "Verify the operator can inhibit payload release and command ascent at any time during the test.",
                "Recover, rinse, dry and record all results.",
            ),
            pass_criteria="Depth within +/-0.10 m steady state, heading within +/-2 deg, emergency ascent from 2-5 m succeeds, leak reaction correct and operator authority verified.",
            abort_criteria="Loss of depth or heading authority, failure to ascend, water ingress, uncommanded thruster run or any payload release.",
        ),
        Card(
            card_id="TC-PHYS-SEA_TRIAL",
            category="SEA_TRIAL",
            kind="PHYSICAL",
            title="Open-water sea trial: navigation, endurance, communications, swarm link and payload gate",
            preconditions=(
                "Range permit and traffic coordination",
                "Support vessel with recovery gear",
                "Pressure hull released by the hydrostatic test",
                "Full battery pack with a verified reserve policy",
                "Leak and emergency ascent verified in the pool",
                "Weather and current within the trial limits",
                "Operators briefed; inert payload only",
            ),
            steps=(
                "Complete the pre-dive checklist: hull seal, penetrators, battery state, emergency ascent, acoustic modem, GNSS, DVL, leak sensors and payload gate locked.",
                "Conduct a 5 m checkout dive; verify depth hold, heading hold, DVL bottom lock and telemetry.",
                "Run a 30 min survey pattern at 20-50 m; log navigation error against the 0.5 % of distance target while DVL is available.",
                "Force a DVL dropout of at least 60 s; verify uncertainty growth, the mission-manager warning and the surface or abort action.",
                "Run the 4 h endurance profile at cruise, or the shorter scaled profile approved for the trial; verify the reserve policy and energy margin.",
                "Exercise the acoustic link at range, the loss-of-link surface plan and the beacon.",
                "At a surveyed coordinate verify the payload gate rejects release without arm, interlocks or operator approval; no release occurs during the trial.",
                "Recover, inspect, download the logs and record the results.",
            ),
            pass_criteria="Depth and heading within acceptance, navigation error below target with DVL available, dropout handled safely, endurance and reserve respected, lost-link surfacing works and no payload release occurs.",
            abort_criteria="Leak, over-depth, loss of ascent capability, navigation divergence, telemetry loss beyond the plan or any uncommanded payload action.",
        ),
        Card(
            card_id="TC-PHYS-EMC",
            category="EMC",
            kind="PHYSICAL",
            title="EMC emission and immunity test of the vehicle in its operating modes",
            preconditions=(
                "EMC facility with an accredited test plan",
                "Representative vehicle configuration",
                "Thrusters on load simulators or in a shielded enclosure",
                "Battery at nominal voltage",
                "Communication and payload simulators available",
                "No wet operation",
            ),
            steps=(
                "Record the configuration, cable routing, enclosure state and operating modes.",
                "Measure radiated and conducted emissions in survey, transit, communication and payload modes against the applicable limit.",
                "Apply immunity exposures: electrostatic discharge, radiated RF, fast transients, surge and conducted RF at the planned levels.",
                "During each exposure monitor depth hold, heading hold, navigation validity, safety MCU state and payload gate state.",
                "Confirm no uncommanded thruster output, no payload release, no safety MCU reset and no loss of the ascent path.",
                "Verify the event log records any upset and that recovery is automatic or manual as specified.",
                "Record emissions, immunity results and pass or abort.",
            ),
            pass_criteria="Emissions below the limit; no unsafe upset in any mode; safety functions remain available; payload gate stays closed.",
            abort_criteria="Uncommanded actuator output, payload release, safety MCU upset, navigation failure without isolation or emissions above the limit.",
        ),
        Card(
            card_id="TC-PHYS-BATTERY_ABUSE",
            category="BATTERY_ABUSE",
            kind="PHYSICAL",
            title="Battery abuse testing: overcharge, over-discharge, over-temperature, short circuit and crush",
            preconditions=(
                "Qualified battery test laboratory with fire suppression",
                "Cell and pack samples from the selected lot",
                "BMS configured as in the vehicle",
                "Remote operation; no people or vehicle in the test cell",
                "Test plan approved to a recognized cell-level standard",
            ),
            steps=(
                "Record cell and pack lots, capacity, impedance and BMS configuration.",
                "Overcharge one sample beyond the specified limit until the BMS trips or the sample vents; record voltage, current, temperature and BMS reaction.",
                "Over-discharge one sample below the cut-off; record the BMS reaction and cell condition.",
                "Heat one sample in a thermal chamber to the abuse limit; record venting and propagation to adjacent cells.",
                "Short-circuit one sample externally; record current, fuse or contactor reaction and temperature.",
                "Crush or penetrate one sample if the approved plan requires it; record propagation.",
                "For each case confirm the BMS disconnects the pack and inhibits propulsion and payload release; document residue and disposal.",
            ),
            pass_criteria="The BMS trips in each abuse case, no fire or thermal runaway beyond the containment allowance and no sustained propulsion or payload output.",
            abort_criteria="Runaway beyond containment, fire outside suppression, BMS failure to isolate or any sustained output after the trip.",
        ),
        Card(
            card_id="TC-PHYS-VIBRATION",
            category="VIBRATION",
            kind="PHYSICAL",
            title="Vibration and shock test of hull, mounts, thrusters and electronics",
            preconditions=(
                "Vibration shaker or shock sled available",
                "Flight-like mass and mounts installed",
                "Accelerometers and data acquisition connected",
                "Launch and transit spectrum approved",
                "Battery removed unless the test article requires it",
            ),
            steps=(
                "Record the test spectrum, axes, duration and instrument channels.",
                "Run a low-level resonance survey and identify modes and mounting resonances.",
                "Run the qualification random vibration test in each axis at the specified levels.",
                "After each axis inspect the hull, mounts, penetrators, harness and thruster attachments; verify torque.",
                "Run the shock test at the launch and recovery level if required.",
                "Functionally test the leak sensors, safety MCU, payload gate and thruster commutation afterwards.",
                "Record accelerations, resonances, damage and pass or abort.",
            ),
            pass_criteria="No structural damage, no loose fasteners, no harness chafe and no functional degradation; resonances stay inside the mounting envelope.",
            abort_criteria="Cracking, a penetration leak path, a loose mount, harness damage or a functional failure.",
        ),
        Card(
            card_id="TC-PHYS-HIL",
            category="HIL",
            kind="PHYSICAL",
            title="Hardware-in-the-loop test of the real-time controller, safety MCU and payload gate",
            preconditions=(
                "Flight-representative controller boards and safety MCU",
                "HIL simulator with plant and sensor models",
                "Payload and thruster loads",
                "Fault injection available",
                "Harness built to the ICD",
                "No wet operation",
            ),
            steps=(
                "Verify the harness, signal levels and pin map against 02-architecture/icd/icd.md.",
                "Run nominal depth and heading control with the simulated plant; record steady-state error and saturation.",
                "Inject sensor faults: DVL dropout, pressure spike, compass dropout and IMU bias; verify isolation and validity flags.",
                "Inject leak, over-depth, over-temperature and watchdog faults; verify thrusters off, payload locked and ascent commanded.",
                "Exercise the payload gate: no release without arm, interlocks and operator approval; release once; confirm latch-out; attempt a second release and confirm it is impossible without service.",
                "Verify the mission computer is advisory and cannot command thrusters or release directly.",
                "Verify the event log, its monotonicity and survival across a controller reset.",
                "Record traces and pass or abort.",
            ),
            pass_criteria="All injected faults handled as specified; payload released at most once; no second path; logs survive reset.",
            abort_criteria="Unhandled fault, payload release without interlocks, a second release, loss of ascent command or log loss.",
        ),
        Card(
            card_id="TC-PHYS-LAUNCH_RECOVERY",
            category="LAUNCH_RECOVERY",
            kind="PHYSICAL",
            title="Launch and recovery demonstration including handling loads and payload installation",
            preconditions=(
                "Lifting gear rated and inspected",
                "Support vessel or crane available",
                "Launch frame and recovery net ready",
                "Vehicle ballasted",
                "Sea state within limits",
                "Crew briefed; no live payload",
            ),
            steps=(
                "Inspect the slings, shackles, crane and emergency release; verify the load calculation.",
                "Install the dummy payload through the single gate interface; verify the latch is safe and the mass and CG record is updated.",
                "Lift the vehicle from the cradle; record sling loads and check for hull or mount deformation.",
                "Lower into the water or pool; release the lifting gear; verify trim and the descent command.",
                "Recover with the net or crane; record loads and inspect the hull and penetrators.",
                "Repeat at the maximum rated sea state or the documented limit; verify the emergency release works.",
                "Record results and pass or abort.",
            ),
            pass_criteria="No permanent deformation, no water ingress, controlled lift and recovery, emergency release works and the payload latch stays safe.",
            abort_criteria="Sling or crane overload, hull contact damage, water ingress, uncontrolled descent or emergency release failure.",
        ),
    ]


def _cards() -> list[Card]:
    return [*_host_cards(), *_physical_cards()]


def _card_sections(cards: list[Card]) -> dict[str, str]:
    sections: dict[str, str] = {}
    host_index = 0
    physical_index = 0
    for card in cards:
        if card.kind == "HOST":
            host_index += 1
            sections[card.card_id] = f"3.{host_index}"
        else:
            physical_index += 1
            sections[card.card_id] = f"4.{physical_index}"
    return sections


def _requirement_index(mapping: JsonObject) -> dict[str, list[str]]:
    index: dict[str, list[str]] = {}
    for requirement in sorted(mapping):
        for card_id in _require_list(mapping[requirement], requirement):
            index.setdefault(str(card_id), []).append(requirement)
    return index


def _card_rows(
    cards: list[Card], sections: dict[str, str], requirement_index: dict[str, list[str]]
) -> list[Row]:
    rows: list[Row] = []
    for card in cards:
        host = card.kind == "HOST"
        rows.append(
            {
                "card_id": card.card_id,
                "category": card.category,
                "title": card.title,
                "requirement_ids": ";".join(requirement_index.get(card.card_id, [])),
                "preconditions": "; ".join(card.preconditions),
                "steps_count": len(card.steps),
                "pass_criteria": card.pass_criteria,
                "abort_criteria": card.abort_criteria,
                "procedure_section": sections[card.card_id],
                "status": "HOST_EXECUTED" if host else "NOT_EXECUTED",
                "executed_by": "",
                "executed_at": "",
                "location": "",
                "result": "PASS_HOST_REFERENCE" if host else "NOT_EXECUTED",
            }
        )
    return rows


# ---------------------------------------------------------------------------
# Scenario matrix
# ---------------------------------------------------------------------------


def _scenario_rows(
    mil: list[Row],
    sil: list[Row],
    mc: JsonObject,
    cards: list[Card],
    sections: dict[str, str],
    requirement_index: dict[str, list[str]],
) -> list[Row]:
    rows: list[Row] = []
    for entry in mil:
        rows.append(
            {
                "row_id": str(entry["row_id"]),
                "layer": "MIL",
                "scenario": f"{entry['source_module']} {entry['original_check_id']}: {entry['quantity']}",
                "requirement_ids": str(entry["requirements"]),
                "evidence": str(entry["source_file"]),
                "executed": True,
                "outcome": "PASS" if bool(entry["passes"]) else "FAIL",
                "detail": str(entry["detail"]),
            }
        )
    for entry in sil:
        rows.append(
            {
                "row_id": str(entry["row_id"]),
                "layer": "SIL",
                "scenario": f"P5 host firmware: {entry['item']}",
                "requirement_ids": "SYS-PAY-002;SAF-004;SAF-006;SAF-007;SAF-008;SWR-ARC-003;SWR-PAY-001;SWR-PAY-002",
                "evidence": str(entry["source"]),
                "executed": entry["item"] != "target build",
                "outcome": str(entry["status"]),
                "detail": f"expected {entry['expected']}, observed {entry['observed']}",
            }
        )
    counts = _require_object(mc["counts"], "mc counts")
    for outcome_value in _require_list(mc["outcomes_documented"], "mc outcomes"):
        outcome = str(outcome_value)
        rows.append(
            {
                "row_id": f"MC-{outcome}",
                "layer": "MC",
                "scenario": f"Reduced-order Monte Carlo: {outcome}",
                "requirement_ids": "SYS-PWR-002;SYS-NAV-003;SYS-SAF-001;SAF-002;SAF-005;SAF-010",
                "evidence": "data/p9_monte_carlo_summary.csv",
                "executed": True,
                "outcome": "SCREENED" if outcome != "UNSAFE" else "UNSAFE",
                "detail": f"{counts.get(outcome, 0)} of {mc['trials']} seeded trials",
            }
        )
    for card in cards:
        if card.kind != "PHYSICAL":
            continue
        rows.append(
            {
                "row_id": card.card_id,
                "layer": "PHYSICAL",
                "scenario": card.title,
                "requirement_ids": ";".join(requirement_index.get(card.card_id, [])),
                "evidence": f"procedures/p9_test_procedures.md section {sections[card.card_id]}",
                "executed": False,
                "outcome": "NOT_EXECUTED",
                "detail": "No facility, vehicle or crew execution exists; procedure only.",
            }
        )
    return rows


# ---------------------------------------------------------------------------
# Boundary checks
# ---------------------------------------------------------------------------


def _firmware_texts(project_root: Path, params: JsonObject) -> dict[str, str]:
    gate = _require_object(params["payload_gate"], "payload_gate")
    root = project_root / str(gate["firmware_root"])
    paths = sorted([*root.rglob("*.c"), *root.rglob("*.h")])
    return {path.relative_to(root).as_posix(): _load_text(path) for path in paths}


def _is_test_source(name: str) -> bool:
    return "tests/" in name


def _payload_gate_check(project_root: Path, params: JsonObject) -> Row:
    gate = _require_object(params["payload_gate"], "payload_gate")
    expected_interlocks = int(_num(gate["expected_interlocks"], "expected interlocks"))
    texts = _firmware_texts(project_root, params)
    assignments = {
        name: text.count("release_energized = true")
        for name, text in texts.items()
        if "release_energized = true" in text
    }
    step_definitions = sum(
        text.count("void auv_payload_step(")
        for name, text in texts.items()
        if not _is_test_source(name) and name.endswith(".c")
    )
    header = texts.get("include/payload_gate.h", "")
    interlock_match = re.search(r"#define AUV_PAYLOAD_INTERLOCK_COUNT (\d+)", header)
    interlock_count = int(interlock_match.group(1)) if interlock_match else 0
    latch = "latch_used" in texts.get("src/payload_gate.c", "")
    passes = (
        assignments == {"src/payload_gate.c": 1}
        and step_definitions == 1
        and interlock_count == expected_interlocks
        and latch
    )
    return _check(
        "P9-BND-01",
        "Single payload gate path is preserved",
        passes,
        f"release assignments {assignments}; auv_payload_step definitions {step_definitions}; "
        f"interlocks {interlock_count}; latch {latch}",
    )


def _no_second_release_path_check(project_root: Path, params: JsonObject) -> Row:
    gate = _require_object(params["payload_gate"], "payload_gate")
    expected_interlocks = int(_num(gate["expected_interlocks"], "expected interlocks"))
    texts = _firmware_texts(project_root, params)
    other_references = sorted(
        name
        for name, text in texts.items()
        if name not in {"src/payload_gate.c", "include/payload_gate.h"}
        and not _is_test_source(name)
        and "release_energized" in text
    )
    gate_source = texts.get("src/payload_gate.c", "")
    mission_text = _load_text(project_root / str(gate["mission_manager"]))
    adapter_text = _load_text(project_root / str(gate["swarm_adapter"]))
    authority_match = re.search(r'"release_authority":\s*"([^"]+)"', adapter_text)
    authority = authority_match.group(1) if authority_match else "MISSING"
    machines_doc = _load_json(project_root / str(gate["state_machines"]))
    machines = [
        _require_object(entry, "machine")
        for entry in _require_list(machines_doc.get("state_machines"), "state machines")
    ]
    payload_machines = [machine for machine in machines if machine.get("id") == "SM-PAY-001"]
    machine = payload_machines[0] if len(payload_machines) == 1 else {}
    interlocks = len(_require_list(machine.get("release_interlocks", []), "release interlocks"))
    states = [str(state) for state in _require_list(machine.get("states", []), "states")]
    passes = (
        not other_references
        and "release_energized" not in mission_text
        and authority == str(gate["expected_release_authority"])
        and len(payload_machines) == 1
        and interlocks == expected_interlocks
        and "FAULT_LOCKED" in states
        and gate_source.count("released_count++") == 1
    )
    return _check(
        "P9-BND-06",
        "No second release path or hidden actuator exists",
        passes,
        f"other firmware release references {other_references}; adapter authority {authority}; "
        f"SM-PAY-001 count {len(payload_machines)}; interlocks {interlocks}; "
        f"released_count increments {gate_source.count('released_count++')}",
    )


def _physical_execution_check(
    cards: list[Card], card_rows: list[Row], scenario_rows: list[Row]
) -> Row:
    physical_ids = {card.card_id for card in cards if card.kind == "PHYSICAL"}
    physical_rows = [row for row in card_rows if row["card_id"] in physical_ids]
    scenarios = [row for row in scenario_rows if row["layer"] == "PHYSICAL"]
    all_not_executed = all(
        row["status"] == "NOT_EXECUTED" and row["result"] == "NOT_EXECUTED" for row in physical_rows
    )
    none_executed = all(not bool(row["executed"]) for row in scenarios)
    passes = len(physical_rows) == len(physical_ids) and all_not_executed and none_executed
    return _check(
        "P9-BND-02",
        "Zero physical execution is claimed",
        passes,
        f"{len(physical_rows)} physical cards NOT_EXECUTED; {len(scenarios)} physical scenario rows; "
        f"executed physical rows {sum(1 for row in scenarios if bool(row['executed']))}",
    )


def _physical_record_check(cards: list[Card], card_rows: list[Row]) -> Row:
    physical_ids = {card.card_id for card in cards if card.kind == "PHYSICAL"}
    physical_rows = [row for row in card_rows if row["card_id"] in physical_ids]
    blank = all(
        row["executed_by"] == "" and row["executed_at"] == "" and row["location"] == ""
        for row in physical_rows
    )
    not_executed = all(row["result"] == "NOT_EXECUTED" for row in physical_rows)
    passes = len(physical_rows) == 9 and blank and not_executed
    return _check(
        "P9-BND-04",
        "All physical cards are NOT_EXECUTED with blank execution records",
        passes,
        f"{len(physical_rows)} physical cards; blank execution fields {blank}; result NOT_EXECUTED {not_executed}",
    )


def _coverage_check(coverage: list[Row]) -> Row:
    uncovered = [row["requirement_id"] for row in coverage if int(row["card_count"]) == 0]
    counts = {
        kind: sum(1 for row in coverage if row["requirement_type"] == kind)
        for kind in ("SYS", "SWR", "SAF")
    }
    closure_open = all(row["closure_status"] == "OPEN" for row in coverage)
    passes = (
        not uncovered
        and counts == EXPECTED_REQUIREMENTS
        and closure_open
        and len(coverage) == sum(EXPECTED_REQUIREMENTS.values())
    )
    return _check(
        "P9-BND-05",
        "Every SYS, SWR and SAF requirement maps to at least one card",
        passes,
        f"SYS {counts['SYS']}/24, SWR {counts['SWR']}/18, SAF {counts['SAF']}/12; "
        f"uncovered {len(uncovered)}; closure OPEN {closure_open}",
    )


def _logical_lines(text: str) -> list[tuple[int, str]]:
    """Join wrapped prose lines while keeping headings, bullets, tables and fences separate."""
    blocks: list[tuple[int, str]] = []
    buffer = ""
    start = 0
    for number, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            if buffer:
                blocks.append((start, buffer))
                buffer = ""
            continue
        if stripped[0] in "#|-" or stripped.startswith("```"):
            if buffer:
                blocks.append((start, buffer))
                buffer = ""
            blocks.append((number, stripped))
            continue
        if not buffer:
            buffer = stripped
            start = number
        else:
            buffer = f"{buffer} {stripped}"
    if buffer:
        blocks.append((start, buffer))
    return blocks


def _claim_scan(texts: dict[str, str]) -> list[str]:
    violations: list[str] = []
    for name, text in texts.items():
        for line_number, line in _logical_lines(text):
            lowered = line.lower()
            if any(token in lowered for token in CLAIM_TOKENS) and not NEGATION_RE.search(line):
                violations.append(f"{name}:{line_number}")
    return violations


def _claim_check(texts: dict[str, str]) -> Row:
    violations = _claim_scan(texts)
    return _check(
        "P9-BND-03",
        "No certification or seaworthiness claim is made",
        not violations,
        f"{len(texts)} prose documents scanned; un-negated claim lines {len(violations)}",
    )


def _mask_token(token: str) -> str:
    if len(token) <= 2:
        return "*" * len(token)
    return token[0] + "*" * (len(token) - 2) + token[-1]


def _civil_scope_check(texts: dict[str, str]) -> Row:
    hits: list[str] = []
    for name, text in texts.items():
        for match in FORBIDDEN_IDENTIFIER_RE.finditer(text):
            hits.append(f"{name}:{_mask_token(match.group(0))}")
    return _check(
        "P9-BND-07",
        "Civil survey scope tokens are clean",
        not hits,
        f"{len(texts)} documents scanned; forbidden identifier hits {len(hits)}"
        + (f" ({', '.join(sorted(set(hits)))})" if hits else ""),
    )


def _manifest_check(params: JsonObject) -> Row:
    manifest = [
        _require_object(entry, "manifest entry")
        for entry in _require_list(params["release_manifest"], "release_manifest")
    ]
    flags = [bool(entry["released"]) for entry in manifest]
    passes = len(manifest) >= 3 and not any(flags)
    return _check(
        "P9-BND-08",
        "Release manifest is all-false",
        passes,
        f"{len(manifest)} manifest entries; released flags {flags}",
    )


def _procedure_section_check(
    cards: list[Card], sections: dict[str, str], procedures_text: str
) -> Row:
    missing = [
        card.card_id for card in cards if f"### {sections[card.card_id]} " not in procedures_text
    ]
    return _check(
        "P9-BND-09",
        "Every card has a procedure section",
        not missing,
        f"{len(cards)} cards; missing sections {len(missing)}",
    )


def _mc_accounting_check(mc: JsonObject) -> Row:
    counts = _require_object(mc["counts"], "mc counts")
    total = sum(int(value) for value in counts.values())
    documented = {str(item) for item in _require_list(mc["outcomes_documented"], "mc outcomes")}
    passes = (
        total == int(_num(mc["trials"], "trials"))
        and int(_num(counts.get("UNSAFE", 0), "unsafe")) == 0
        and set(counts) <= documented
    )
    return _check(
        "P9-BND-10",
        "Every Monte Carlo trial ends in a documented safe outcome",
        passes,
        f"{total} trials counted; unsafe {counts.get('UNSAFE', 0)}; "
        f"undocumented {sorted(set(counts) - documented)}",
    )


def _mil_check(mil: list[Row]) -> Row:
    ids = [str(row["original_check_id"]) for row in mil]
    unique = len(ids) == len(set(ids))
    all_pass = all(bool(row["passes"]) for row in mil)
    all_source_pass = all(bool(row["source_check_passes"]) for row in mil)
    passes = unique and all_pass and all_source_pass and len(mil) >= 10
    return _check(
        "P9-BND-11",
        "MIL wrappers preserve the original check IDs and all pass",
        passes,
        f"{len(mil)} wrappers; unique IDs {unique}; wrappers pass {sum(1 for row in mil if bool(row['passes']))}; "
        f"source checks pass {sum(1 for row in mil if bool(row['source_check_passes']))}",
    )


def _sil_check(sil: list[Row]) -> Row:
    items = {str(row["item"]): row for row in sil}
    host = items.get("host build")
    checks = items.get("executed checks")
    failures = items.get("check failures")
    ubsan = items.get("UBsan")
    target = items.get("target build")
    passes = (
        host is not None
        and host["observed"] == "PASS"
        and checks is not None
        and checks["observed"] == "57"
        and failures is not None
        and failures["observed"] == "0"
        and ubsan is not None
        and ubsan["observed"] == "active"
        and target is not None
        and target["observed"] == "BLOCKED_NOT_EXECUTED"
    )
    return _check(
        "P9-BND-12",
        "SIL row set matches the host verification report",
        passes,
        f"host {host['observed'] if host else 'missing'}; checks {checks['observed'] if checks else 'missing'}; "
        f"failures {failures['observed'] if failures else 'missing'}; "
        f"UBsan {ubsan['observed'] if ubsan else 'missing'}; "
        f"target {target['observed'] if target else 'missing'}",
    )


# ---------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------


def _table(header: list[str], rows: list[list[str]]) -> list[str]:
    lines = ["| " + " | ".join(header) + " |", "| " + " | ".join(":---" for _ in header) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    return lines


def _procedures_text(
    cards: list[Card], sections: dict[str, str], requirement_index: dict[str, list[str]]
) -> str:
    host_cards = [card for card in cards if card.kind == "HOST"]
    physical_cards = [card for card in cards if card.kind == "PHYSICAL"]
    lines: list[str] = [
        "# P9 Test Procedures",
        "",
        "Industrial survey AUV - verification and validation procedures.",
        "Generated deterministically by `analysis/run_p9_analysis.py` from the card definitions; "
        "no timestamp, host or platform state is recorded.",
        "",
        "## 1. Purpose and evidence classes",
        "",
        "This document defines the host-executed procedures (evidence: committed analysis and "
        "host firmware reports) and the physical procedures that are **NOT_EXECUTED** at this "
        "baseline. A procedure is not evidence: only an executed, recorded and reviewed run is.",
        "",
        "- **Host-executed:** MIL wrappers over the P3/P4/P6/P7 matrices, the P5 host firmware "
        "report and the reduced-order Monte Carlo screening.",
        "- **Physical (NOT_EXECUTED):** pressure chamber, leak, pool, sea trial, EMC, battery "
        "abuse, vibration, HIL and launch/recovery.",
        "- Requirement closure stays **OPEN** for every requirement until physical evidence exists.",
        "",
        "## 2. Records policy",
        "",
        "Every card carries execution fields (`executed_by`, `executed_at`, `location`). They are "
        "blank in `data/p9_test_cards.csv` at this baseline because no physical execution has "
        "occurred. A physical run is recorded only with a signed test record, raw data and a "
        "reviewed pass/abort decision.",
        "",
        "## 3. Host-executed procedures",
        "",
    ]
    for card in host_cards:
        section = sections[card.card_id]
        lines += [
            f"### {section} {card.card_id} - {card.title}",
            "",
            f"- **Category:** {card.category}",
            f"- **Requirement IDs:** {'; '.join(requirement_index.get(card.card_id, []))}",
            f"- **Preconditions:** {'; '.join(card.preconditions)}",
            "",
            "**Steps**",
            "",
        ]
        lines += [f"{index}. {step}" for index, step in enumerate(card.steps, start=1)]
        lines += [
            "",
            f"**Pass criteria:** {card.pass_criteria}",
            "",
            f"**Abort criteria:** {card.abort_criteria}",
            "",
            "- **Execution fields:** `executed_by` blank, `executed_at` blank, `location` blank.",
            "",
        ]
    lines += ["## 4. Physical procedures", ""]
    for card in physical_cards:
        section = sections[card.card_id]
        lines += [
            f"### {section} {card.card_id} - {card.title}",
            "",
            f"- **Category:** {card.category}",
            f"- **Requirement IDs:** {'; '.join(requirement_index.get(card.card_id, []))}",
            "- **Status:** NOT_EXECUTED",
            "",
            "**Preconditions**",
            "",
        ]
        lines += [f"- {item}" for item in card.preconditions]
        lines += ["", "**Procedure**", ""]
        lines += [f"{index}. {step}" for index, step in enumerate(card.steps, start=1)]
        lines += [
            "",
            f"**Pass criteria:** {card.pass_criteria}",
            "",
            f"**Abort criteria:** {card.abort_criteria}",
            "",
            "**Execution record (blank until executed)**",
            "",
            "| Field | Value |",
            "| :--- | :--- |",
            "| executed_by | |",
            "| executed_at | |",
            "| location | |",
            "| result | NOT_EXECUTED |",
            "",
        ]
    lines += [
        "## 5. Closure",
        "",
        "Every requirement maps to at least one card, but the physical cards are NOT_EXECUTED, "
        "so requirement closure remains **OPEN**. No certification, class approval, "
        "seaworthiness or airworthiness claim is made.",
        "",
    ]
    return "\n".join(lines)


def _report_text(
    *,
    mil: list[Row],
    sil: list[Row],
    mc: JsonObject,
    coverage: list[Row],
    cards: list[Card],
    card_rows: list[Row],
    boundary: list[Row],
    checks: list[Row],
    sources: dict[str, tuple[JsonObject, str, str]],
) -> str:
    passed_checks = sum(1 for entry in checks if bool(entry["passes"]))
    coverage_counts = {
        kind: sum(1 for row in coverage if row["requirement_type"] == kind)
        for kind in ("SYS", "SWR", "SAF")
    }
    host_cards = sum(1 for card in cards if card.kind == "HOST")
    physical_cards = sum(1 for card in cards if card.kind == "PHYSICAL")
    counts = _require_object(mc["counts"], "mc counts")
    lines: list[str] = [
        "# P9 Verification and Validation Report",
        "",
        "Industrial survey AUV - host-reference verification and validation.",
        "Generated deterministically by `analysis/run_p9_analysis.py` from "
        "`data/p9_parameters.json`; no timestamp, host or platform state is recorded.",
        "",
        "## 1. Scope and evidence layers",
        "",
        "| Layer | What it is | Executed at this baseline |",
        "| :--- | :--- | :--- |",
        "| MIL | Wrappers over the committed P3/P4/P6/P7 phase matrices, read-only | Yes (host) |",
        "| SIL | Rows from the P5 host firmware verification report | Yes (host) |",
        "| MC | Reduced-order seeded 2-D mission screening | Yes (host) |",
        "| PHYSICAL | Pressure, leak, pool, sea, EMC, battery, vibration, HIL, launch/recovery | **No** |",
        "",
        "The MIL wrappers do not re-simulate the phases; they re-read the committed values and "
        "compare them with an independently recomputed value or the requirement limit, keeping "
        "the original check IDs.",
        "",
        "## 2. MIL wrappers over the committed phase matrices",
        "",
    ]
    mil_rows = [
        [
            str(entry["row_id"]),
            str(entry["original_check_id"]),
            str(entry["quantity"]),
            f"{entry['source_value']}",
            f"{entry['wrapped_value']}",
            f"{entry['tolerance']}",
            "PASS" if bool(entry["passes"]) else "FAIL",
        ]
        for entry in mil
    ]
    lines += _table(
        [
            "MIL row",
            "Original ID",
            "Quantity",
            "Source value",
            "Wrapped value",
            "Tolerance",
            "Result",
        ],
        mil_rows,
    )
    lines += [
        "",
        f"MIL rows passed: **{sum(1 for entry in mil if bool(entry['passes']))}/{len(mil)}**.",
        "",
        "Source provenance (read-only):",
        "",
    ]
    for key, (_source, relative, digest) in sources.items():
        lines.append(f"- {key}: `{relative}` sha256 `{digest}`")
    lines += ["", "## 3. SIL rows from the P5 host firmware report", ""]
    lines += _table(
        ["Row", "Item", "Expected", "Observed", "Status"],
        [
            [
                str(entry["row_id"]),
                str(entry["item"]),
                str(entry["expected"]),
                str(entry["observed"]),
                str(entry["status"]),
            ]
            for entry in sil
        ],
    )
    lines += [
        "",
        "Host build executes the reference firmware under UBSan. The target build is "
        "**BLOCKED_NOT_EXECUTED**: no STM32 toolchain or hardware run exists.",
        "",
        "## 4. Monte Carlo mission screening",
        "",
        f"- {mc['trials']} seeded trials, seed {mc['seed']}, dt {mc['dt_s']} s, "
        f"{mc['mission_path_length_m']} m survey path.",
        f"- Current {mc['current_range_mps']} m/s, DVL dropout {mc['dvl_dropout_range_s']} s, "
        f"initial usable energy {mc['initial_usable_energy_range_wh']} Wh, "
        f"leak probability {mc['leak_probability']}.",
        f"- Power model: {mc['power_model']['non_propulsion_w']} W non-propulsion + "
        f"{mc['power_model']['propulsion_coefficient_w_per_mps3']} W/(m/s)^3.",
        f"- Payload releases: {mc['payload_releases']}; trials with a position warning: "
        f"{mc['trials_with_warning']}.",
        "",
    ]
    lines += _table(
        ["Outcome", "Count", "Fraction"],
        [
            [outcome, str(count), f"{count / int(_num(mc['trials'], 'trials')):.4f}"]
            for outcome, count in counts.items()
        ],
    )
    lines += [
        "",
        f"Unsafe outcomes: **{counts.get('UNSAFE', 0)}**. With zero unsafe trials the rule-of-three "
        f"95 % upper bound is {mc['unsafe_upper_bound_95']} - this is reduced-order screening, "
        "**not** a reliability or safety proof, and it does not bound the real failure rate.",
        "",
        "## 5. Requirement coverage",
        "",
        f"- SYS: {coverage_counts['SYS']}/24 mapped",
        f"- SWR: {coverage_counts['SWR']}/18 mapped",
        f"- SAF: {coverage_counts['SAF']}/12 mapped",
        f"- Total: {len(coverage)}/{sum(EXPECTED_REQUIREMENTS.values())} mapped; closure stays **OPEN** "
        "because the physical cards are not executed.",
        "",
        "## 6. Test cards",
        "",
        f"- Host-executed cards: {host_cards}",
        f"- Physical cards NOT_EXECUTED: {physical_cards}",
        "",
    ]
    lines += _table(
        ["Card", "Category", "Steps", "Status", "Result"],
        [
            [
                str(row["card_id"]),
                str(row["category"]),
                str(row["steps_count"]),
                str(row["status"]),
                str(row["result"]),
            ]
            for row in card_rows
        ],
    )
    lines += ["", "## 7. Boundary checks", ""]
    lines += _table(
        ["ID", "Check", "Result", "Detail"],
        [
            [
                str(entry["id"]),
                str(entry["name"]),
                "PASS" if bool(entry["passes"]) else "FAIL",
                str(entry["detail"]),
            ]
            for entry in boundary
        ],
    )
    lines += ["", "## 8. Checks summary", "", f"{passed_checks}/{len(checks)} checks pass.", ""]
    lines += _table(
        ["ID", "Check", "Result"],
        [
            [str(entry["id"]), str(entry["name"]), "PASS" if bool(entry["passes"]) else "FAIL"]
            for entry in checks
        ],
    )
    lines += [
        "",
        "## 9. Honesty boundary",
        "",
        "- Host-reference evidence only: MIL wrappers, SIL rows, a reduced-order Monte Carlo and "
        "written procedures.",
        "- No pressure-chamber, leak, pool, sea-trial, EMC, battery-abuse, vibration, HIL or "
        "launch/recovery execution exists.",
        "- The Monte Carlo is a screening tool; it is not a reliability or safety proof.",
        "- Requirement closure stays OPEN; no certification, class approval, seaworthiness or "
        "airworthiness is claimed.",
        "",
        "## Reproduction",
        "",
        "```bash",
        "cd 09-verification-and-validation",
        "python3 analysis/run_p9_analysis.py",
        "```",
        "",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------


def _load_params() -> JsonObject:
    return _load_json(PARAMS_PATH)


def _build(params: JsonObject) -> JsonObject:
    loaded = _load_mil_sources(PROJECT_ROOT, params)
    mil = _mil_rows(loaded, params)
    sil = _sil_rows(PROJECT_ROOT, params)
    mc_config = _monte_carlo_config(params, loaded)
    trials_first = _run_monte_carlo(mc_config)
    trials_second = _run_monte_carlo(mc_config)
    mc = _summarize_monte_carlo(mc_config, trials_first)
    mc_digest_first = _mc_digest(trials_first)
    mc_digest_second = _mc_digest(trials_second)

    cards = _cards()
    cards_by_id = {card.card_id: card for card in cards}
    sections = _card_sections(cards)
    requirement_index = _requirement_index(
        _require_object(params["requirement_mapping"], "requirement_mapping")
    )
    card_rows = _card_rows(cards, sections, requirement_index)
    requirement_ids = _parse_requirement_ids(PROJECT_ROOT, params)
    coverage = _coverage_rows(requirement_ids, params, cards_by_id)
    scenario_rows = _scenario_rows(mil, sil, mc, cards, sections, requirement_index)
    mc_summary_rows = _mc_summary_rows(mc_config, trials_first)

    procedures_text = _procedures_text(cards, sections, requirement_index)
    readme_text = (
        _load_text(MODULE_DIR / "README.md") if (MODULE_DIR / "README.md").is_file() else ""
    )

    partial_boundary = [
        _payload_gate_check(PROJECT_ROOT, params),
        _physical_execution_check(cards, card_rows, scenario_rows),
        _physical_record_check(cards, card_rows),
        _coverage_check(coverage),
        _no_second_release_path_check(PROJECT_ROOT, params),
        _manifest_check(params),
        _procedure_section_check(cards, sections, procedures_text),
        _mc_accounting_check(mc),
        _mil_check(mil),
        _sil_check(sil),
    ]
    placeholder_report = _report_text(
        mil=mil,
        sil=sil,
        mc=mc,
        coverage=coverage,
        cards=cards,
        card_rows=card_rows,
        boundary=partial_boundary,
        checks=[],
        sources=loaded,
    )
    claim_check = _claim_check(
        {
            "README.md": readme_text,
            "procedures/p9_test_procedures.md": procedures_text,
            "verification/p9_verification_report.md": placeholder_report,
        }
    )
    civil_texts = {
        "README.md": readme_text,
        "data/p9_parameters.json": _load_text(PARAMS_PATH),
        "procedures/p9_test_procedures.md": procedures_text,
        "verification/p9_verification_report.md": placeholder_report,
        "data/p9_mil_results.csv": _csv_text(mil),
        "data/p9_sil_results.csv": _csv_text(sil),
        "data/p9_monte_carlo_summary.csv": _csv_text(mc_summary_rows),
        "data/p9_requirement_coverage.csv": _csv_text(coverage),
        "data/p9_test_cards.csv": _csv_text(card_rows),
        "data/p9_scenario_matrix.csv": _csv_text(scenario_rows),
    }
    boundary = sorted(
        [*partial_boundary, claim_check, _civil_scope_check(civil_texts)], key=lambda row: row["id"]
    )

    checks = [
        *boundary,
        _check(
            "P9-MIL-01",
            "All MIL wrappers pass against the committed phase matrices",
            all(bool(row["passes"]) for row in mil),
            f"{sum(1 for row in mil if bool(row['passes']))}/{len(mil)} wrappers pass",
        ),
        _check(
            "P9-MC-01",
            "Every Monte Carlo trial ends in a documented safe outcome",
            next(
                (bool(row["passes"]) for row in boundary if row["id"] == "P9-BND-10"),
                False,
            ),
            f"unsafe {mc['counts'].get('UNSAFE', 0)} of {mc['trials']} trials",
        ),
        _check(
            "P9-MC-02",
            "Monte Carlo repeats are bit-identical (seeded, no wall clock)",
            mc_digest_first == mc_digest_second,
            f"sha256(trials) {mc_digest_first[:16]} vs {mc_digest_second[:16]}",
        ),
    ]

    report_text = _report_text(
        mil=mil,
        sil=sil,
        mc=mc,
        coverage=coverage,
        cards=cards,
        card_rows=card_rows,
        boundary=boundary,
        checks=checks,
        sources=loaded,
    )

    # Read-only proof: the committed matrices must hash the same after the run.
    sources_unchanged = all(
        hashlib.sha256((PROJECT_ROOT / relative).read_bytes()).hexdigest() == digest
        for _source, relative, digest in loaded.values()
    )

    observed_sil = {str(row["item"]): str(row["observed"]) for row in sil}
    results: JsonObject = {
        "schema": "p9-auv-verification-results/1.0",
        "module": "09-verification-and-validation",
        "project": "industrial-survey-auv",
        "seed": int(_num(params["seed"], "project seed")),
        "mil_sources": [
            {"source_module": key, "source_file": relative, "sha256": digest}
            for key, (_source, relative, digest) in loaded.items()
        ],
        "mil": {
            "rows": len(mil),
            "passed": sum(1 for row in mil if bool(row["passes"])),
            "by_module": {
                key: {
                    "rows": sum(1 for row in mil if row["source_module"] == key),
                    "passed": sum(
                        1 for row in mil if row["source_module"] == key and bool(row["passes"])
                    ),
                }
                for key in ("P3", "P4", "P6", "P7")
            },
            "sources_unchanged_during_run": sources_unchanged,
        },
        "sil": {
            "rows": len(sil),
            "host_checks": _int_or(observed_sil.get("executed checks", ""), -1),
            "host_failures": _int_or(observed_sil.get("check failures", ""), -1),
            "host_build": observed_sil.get("host build", "MISSING"),
            "ubsan_active": observed_sil.get("UBsan") == "active",
            "target_build": observed_sil.get("target build", "MISSING"),
        },
        "monte_carlo": {
            key: value
            for key, value in mc.items()
            if key
            in {
                "seed",
                "trials",
                "dt_s",
                "mission_path_length_m",
                "counts",
                "fractions",
                "unsafe_upper_bound_95",
                "unsafe_upper_bound_basis",
                "payload_releases",
                "trials_with_warning",
                "outcomes_documented",
                "all_trials_documented",
                "power_model",
            }
        }
        | {"digest": mc_digest_first},
        "requirement_coverage": {
            "total": len(coverage),
            "covered": sum(1 for row in coverage if int(row["card_count"]) > 0),
            "by_type": {
                kind: {
                    "expected": EXPECTED_REQUIREMENTS[kind],
                    "parsed": sum(1 for row in coverage if row["requirement_type"] == kind),
                    "covered": sum(
                        1
                        for row in coverage
                        if row["requirement_type"] == kind and int(row["card_count"]) > 0
                    ),
                }
                for kind in ("SYS", "SWR", "SAF")
            },
            "closure": "OPEN",
        },
        "test_cards": {
            "total": len(cards),
            "host": sum(1 for card in cards if card.kind == "HOST"),
            "physical": sum(1 for card in cards if card.kind == "PHYSICAL"),
            "physical_categories": [card.category for card in cards if card.kind == "PHYSICAL"],
            "physical_results": sorted(
                {
                    str(row["result"])
                    for row in card_rows
                    if str(row["result"]) != "PASS_HOST_REFERENCE"
                }
            ),
        },
        "boundary_checks": boundary,
        "release_manifest": [
            {
                "item": str(_require_object(entry, "manifest")["item"]),
                "released": bool(_require_object(entry, "manifest")["released"]),
            }
            for entry in _require_list(params["release_manifest"], "release_manifest")
        ],
        "checks": checks,
        "summary": {
            "status": "PASS_WITH_PHYSICAL_EVIDENCE_OPEN",
            "mil_rows": len(mil),
            "mil_passed": sum(1 for row in mil if bool(row["passes"])),
            "sil_rows": len(sil),
            "mc_trials": int(_num(mc["trials"], "trials")),
            "mc_mission_complete": int(_num(mc["counts"].get("MISSION_COMPLETE", 0), "complete")),
            "mc_safe_abort": sum(
                int(_num(value, "count"))
                for outcome, value in mc["counts"].items()
                if outcome.startswith("SAFE_ABORT")
            ),
            "mc_unsafe": int(_num(mc["counts"].get("UNSAFE", 0), "unsafe")),
            "requirements_total": len(coverage),
            "requirements_covered": sum(1 for row in coverage if int(row["card_count"]) > 0),
            "requirement_closure": "OPEN",
            "cards_total": len(cards),
            "cards_host": sum(1 for card in cards if card.kind == "HOST"),
            "cards_physical": sum(1 for card in cards if card.kind == "PHYSICAL"),
            "boundary_checks": len(boundary),
            "boundary_passed": sum(1 for row in boundary if bool(row["passes"])),
            "checks_total": len(checks),
            "checks_passed": sum(1 for row in checks if bool(row["passes"])),
            "physical_evidence": "NONE",
        },
    }
    return {
        "results": results,
        "report_text": report_text,
        "procedures_text": procedures_text,
        "mil": mil,
        "sil": sil,
        "mc_summary_rows": mc_summary_rows,
        "coverage": coverage,
        "card_rows": card_rows,
        "scenario_rows": scenario_rows,
    }


def main() -> int:
    params = _load_params()
    build = _build(params)
    results = cast(JsonObject, build["results"])
    _write_csv(MIL_CSV_PATH, cast(list[Row], build["mil"]))
    _write_csv(SIL_CSV_PATH, cast(list[Row], build["sil"]))
    _write_csv(MC_CSV_PATH, cast(list[Row], build["mc_summary_rows"]))
    _write_csv(COVERAGE_CSV_PATH, cast(list[Row], build["coverage"]))
    _write_csv(CARDS_CSV_PATH, cast(list[Row], build["card_rows"]))
    _write_csv(SCENARIO_CSV_PATH, cast(list[Row], build["scenario_rows"]))
    _write_text(PROCEDURES_PATH, cast(str, build["procedures_text"]))
    _write_text(REPORT_PATH, cast(str, build["report_text"]))
    _write_text(RESULTS_PATH, json.dumps(results, indent=2) + "\n")

    for entry in cast(list[Row], results["checks"]):
        status = "PASS" if bool(entry["passes"]) else "FAIL"
        print(f"[{status}] {entry['id']} {entry['name']}: {entry['detail']}")
    summary = cast(JsonObject, results["summary"])
    print(
        f"summary: MIL {summary['mil_passed']}/{summary['mil_rows']}, "
        f"SIL {summary['sil_rows']} rows, MC {summary['mc_trials']} trials "
        f"({summary['mc_mission_complete']} complete, {summary['mc_safe_abort']} safe abort, "
        f"{summary['mc_unsafe']} unsafe), "
        f"requirements {summary['requirements_covered']}/{summary['requirements_total']} "
        f"closure {summary['requirement_closure']}, "
        f"cards {summary['cards_host']} host + {summary['cards_physical']} physical, "
        f"checks {summary['checks_passed']}/{summary['checks_total']}"
    )
    print(f"results written to {RESULTS_PATH}")
    return (
        0
        if int(_num(summary["checks_passed"], "checks"))
        == int(_num(summary["checks_total"], "checks"))
        else 1
    )


if __name__ == "__main__":
    raise SystemExit(main())
