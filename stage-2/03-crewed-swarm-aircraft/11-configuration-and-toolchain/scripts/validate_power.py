#!/usr/bin/env python3
"""Validate the Project 03 P4 propulsion, power, thermal and environment baseline."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Sequence

PROJECT_ROOT = Path(__file__).resolve().parents[2]
P4 = Path("04-propulsion-power-and-environment")
DATA = P4 / "data"
PLOTS = P4 / "plots"
PROPULSION = P4 / "propulsion"
POWER = P4 / "power"
THERMAL = P4 / "thermal"
ENVIRONMENT = P4 / "environment"
CDR = P4 / "cdr_input"

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"

REQUIRED_FILES: tuple[str, ...] = (
    f"{P4}/README.md",
    f"{P4}/analysis/run_p4_analysis.py",
    f"{DATA}/p4_parameters.json",
    f"{DATA}/p4_analysis_results.json",
    f"{DATA}/p4_provenance.json",
    f"{DATA}/p4_boundary_scan.json",
    f"{DATA}/p4_engine_stations.csv",
    f"{DATA}/p4_cycle_sweep.csv",
    f"{DATA}/p4_power_budget.csv",
    f"{DATA}/p4_thermal_nodes.csv",
    f"{DATA}/p4_fuel_balance.csv",
    f"{DATA}/p4_bus_protection.csv",
    f"{DATA}/p4_traceability.csv",
    f"{PROPULSION}/engine_design_and_operation.md",
    f"{POWER}/electrical_power_report.md",
    f"{THERMAL}/thermal_analysis_report.md",
    f"{ENVIRONMENT}/environmental_envelope.md",
    f"{CDR}/p4_cdr_checklist.md",
    f"{PLOTS}/p4_thrust_sfc.svg",
    f"{PLOTS}/p4_power_budget.svg",
    f"{PLOTS}/p4_thermal_nodes.svg",
    f"{PLOTS}/p4_bus_hysteresis.svg",
)

REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    f"{P4}/README.md": (
        "## Honesty boundary",
        "## Scope boundary",
        "## Verified results",
        "## Open actions",
        "## Reproduce",
    ),
    f"{PROPULSION}/engine_design_and_operation.md": (
        "## Working principle",
        "## Computed results",
        "## Station table (cruise design point)",
        "## OPR sweep",
        "## Open actions",
        "## Limitations",
    ),
    f"{POWER}/electrical_power_report.md": (
        "## Power budget",
        "## Converters, amplifiers and inverters",
        "## Bus protection hysteresis",
        "## Limitations",
    ),
    f"{THERMAL}/thermal_analysis_report.md": (
        "## Nodes",
        "## Limitations",
    ),
}

REQUIRED_PHRASES: dict[str, tuple[str, ...]] = {
    f"{P4}/README.md": (
        "no certification",
        "no airworthiness",
        "single payload gate",
        "dry (no afterburner)",
        "oa-10",
        "not_executed",
    ),
    f"{PROPULSION}/engine_design_and_operation.md": (
        "no engine test cell",
        "brayton",
        "no afterburner",
        "not a validated engine model",
    ),
    f"{POWER}/electrical_power_report.md": (
        "270 v dc",
        "28 v dc",
        "hysteresis",
        "no generator",
    ),
    f"{THERMAL}/thermal_analysis_report.md": (
        "lumped",
        "no thermal chamber",
    ),
    f"{ENVIRONMENT}/environmental_envelope.md": (
        "not_executed",
        "no environmental qualification is claimed",
    ),
}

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
BACKTICK_RE = re.compile(r"(?<!`)`([^`\n]+)`(?!`)")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _expect(errors: list[str], condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def _load_json_object(path: Path, label: str, errors: list[str]) -> dict[str, Any] | None:
    if not path.is_file():
        errors.append(f"missing {label}")
        return None
    loaded: object = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        errors.append(f"{label}: expected JSON object")
        return None
    return loaded


def _read_csv_rows(path: Path, label: str, errors: list[str]) -> list[dict[str, str]] | None:
    if not path.is_file():
        errors.append(f"missing {label}")
        return None
    with path.open(encoding="utf-8", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def _tree_files(root: Path) -> list[Path]:
    return [
        path.relative_to(root)
        for path in sorted(root.rglob("*"))
        if path.is_file() and "__pycache__" not in path.parts
    ]


# ---------------------------------------------------------------------------
# Documents and parameters
# ---------------------------------------------------------------------------


def _validate_docs(project_root: Path, errors: list[str]) -> None:
    for relative in REQUIRED_FILES:
        if not (project_root / relative).is_file():
            errors.append(f"missing required P4 file: {relative}")
    for relative, headings in REQUIRED_HEADINGS.items():
        path = project_root / relative
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for heading in headings:
            if heading not in text:
                errors.append(f"{relative}: missing heading '{heading}'")
    for relative, phrases in REQUIRED_PHRASES.items():
        path = project_root / relative
        if not path.is_file():
            continue
        lowered = path.read_text(encoding="utf-8", errors="replace").lower()
        for phrase in phrases:
            if phrase.lower() not in lowered:
                errors.append(f"{relative}: missing required phrase '{phrase}'")
    for path in sorted((project_root / P4).rglob("*.md")):
        relative = path.relative_to(project_root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        for token in BACKTICK_RE.findall(text):
            if FORBIDDEN_IDENTIFIER_RE.search(token):
                errors.append(f"{relative}: forbidden identifier token in `{token}`")


def _validate_parameters(params: dict[str, Any], errors: list[str]) -> None:
    _expect(
        errors,
        params.get("schema_version") == "1.0"
        and params.get("phase") == "P4"
        and params.get("revision") == "P4-RevA"
        and params.get("baseline_date") == "2026-12-20",
        "p4_parameters.json: unexpected schema, phase, revision or date",
    )
    _expect(
        errors,
        params.get("status") == "HOST_REFERENCE_ANALYSIS_ONLY_NOT_TESTED"
        and params.get("disposition") == "P4_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS",
        "p4_parameters.json: unexpected status or disposition",
    )
    scope = params.get("scope")
    _expect(
        errors,
        isinstance(scope, dict)
        and scope.get("release_authority") == RELEASE_AUTHORITY
        and scope.get("certification_claimed") is False
        and scope.get("airworthiness_claimed") is False
        and scope.get("operational_release_authorized") is False
        and scope.get("physical_execution") == "NOT_EXECUTED"
        and scope.get("bench_or_field_evidence") == "NONE",
        "p4_parameters.json: scope honesty fields are wrong",
    )
    safety = params.get("safety")
    _expect(
        errors,
        isinstance(safety, dict)
        and len(safety) == 14
        and all(value is True for value in safety.values()),
        "p4_parameters.json: expected 14 true safety flags",
    )
    engine = params.get("engine")
    _expect(
        errors,
        isinstance(engine, dict)
        and "dry" in str(engine.get("model", "")).lower()
        and engine.get("design_points")
        == [
            {"id": "SLS", "mach": 0.0, "altitude_m": 0.0},
            {"id": "CRZ", "mach": 0.85, "altitude_m": 12192.0},
        ],
        "p4_parameters.json: engine design points are wrong",
    )


# ---------------------------------------------------------------------------
# Workstream tables
# ---------------------------------------------------------------------------


def _validate_engine(project_root: Path, results: dict[str, Any], errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p4_engine_stations.csv", "p4_engine_stations.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 22, "p4_engine_stations.csv: expected 22 rows")
    points = {row["point_id"] for row in rows}
    _expect(errors, points == {"SLS", "CRZ"}, "engine stations: expected SLS and CRZ points")
    expected_stations = ["0", "1", "2", "2.5", "3", "4", "4.5", "5", "6", "8", "9"]
    for point in points:
        stations = [row["station"] for row in rows if row["point_id"] == point]
        _expect(
            errors,
            stations == expected_stations,
            f"engine stations: {point} station list is wrong",
        )
    for row in rows:
        _expect(errors, float(row["t_total_k"]) > 0, "engine stations: non-positive temperature")
        _expect(errors, float(row["p_total_pa"]) > 0, "engine stations: non-positive pressure")
        _expect(errors, float(row["mass_flow_kg_s"]) > 0, "engine stations: non-positive mass flow")
    summary = results.get("engine")
    if isinstance(summary, dict):
        _expect(
            errors,
            float(summary["sea_level_static_thrust_kn_total"]) > 0
            and float(summary["cruise_thrust_kn_total"]) > 0,
            "engine: non-positive thrust",
        )
        _expect(
            errors,
            float(summary["cruise_tsfc_kg_kgf_h"]) > 0.3,
            "engine: implausible TSFC",
        )
        _expect(
            errors,
            summary["cruise_lpt_power_limited"] is False,
            "engine: LPT is power limited",
        )


def _validate_sweep(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(project_root / DATA / "p4_cycle_sweep.csv", "p4_cycle_sweep.csv", errors)
    if rows is None:
        return
    _expect(errors, len(rows) == 9, "p4_cycle_sweep.csv: expected 9 rows")
    oprs = [float(row["opr"]) for row in rows]
    _expect(errors, oprs == sorted(oprs), "p4_cycle_sweep.csv: OPR not ascending")
    for row in rows:
        _expect(errors, float(row["net_thrust_n"]) > 0, "cycle sweep: non-positive thrust")
        _expect(errors, float(row["tsfc_kg_kgf_h"]) > 0, "cycle sweep: non-positive TSFC")
        _expect(
            errors,
            0.0 < float(row["thermal_efficiency"]) < 1.0,
            "cycle sweep: thermal efficiency outside (0,1)",
        )


def _validate_power(project_root: Path, results: dict[str, Any], errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p4_power_budget.csv", "p4_power_budget.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 10, "p4_power_budget.csv: expected 10 rows")
    loads = [row for row in rows if row["kind"] == "load"]
    sources = [row for row in rows if row["kind"] == "source"]
    _expect(errors, len(loads) == 8, "p4_power_budget.csv: expected 8 loads")
    _expect(errors, len(sources) == 2, "p4_power_budget.csv: expected 2 sources")
    summary = results.get("power")
    if not isinstance(summary, dict):
        errors.append("p4_analysis_results.json: missing power summary")
        return
    continuous = sum(float(row["continuous_kw"]) for row in loads)
    peak = sum(float(row["peak_kw"]) for row in loads)
    _expect(errors, continuous == 143.0, "power: continuous load is not 143 kW")
    _expect(errors, peak == 199.0, "power: peak load is not 199 kW")
    _expect(
        errors, float(summary["continuous_load_kw"]) == continuous, "power: continuous mismatch"
    )
    _expect(errors, float(summary["peak_load_kw"]) == peak, "power: peak mismatch")
    _expect(
        errors,
        float(summary["generation_kw"]) == 180.0
        and float(summary["continuous_margin_kw"]) == 37.0
        and float(summary["peak_deficit_kw"]) == 19.0,
        "power: generation or margins are wrong",
    )
    _expect(
        errors,
        float(summary["converter_losses_kw"]) == 14.38,
        "power: converter losses are wrong",
    )
    _expect(
        errors,
        summary["shed_plan"] == [{"load_id": "LD-AESA", "shed_kw": 65.0}]
        and float(summary["peak_after_shed_kw"]) == 134.0,
        "power: shed plan is wrong",
    )
    _expect(
        errors,
        abs(float(summary["emergency_endurance_min"]) - 25.5) < 1e-6,
        "power: emergency endurance is wrong",
    )


def _validate_thermal(project_root: Path, results: dict[str, Any], errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p4_thermal_nodes.csv", "p4_thermal_nodes.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 8, "p4_thermal_nodes.csv: expected 8 nodes")
    failures = [row["node_id"] for row in rows if row["status"] != "PASS"]
    _expect(errors, failures == ["TM-06"], f"thermal: unexpected failures {failures}")
    for row in rows:
        expected = float(row["limit_c"]) - float(row["outlet_temp_c"])
        _expect(
            errors,
            abs(float(row["margin_k"]) - expected) < 0.01,
            f"{row['node_id']}: margin mismatch",
        )
    summary = results.get("thermal")
    if isinstance(summary, dict):
        _expect(errors, summary.get("passed") == 7, "thermal: expected 7 pass")
        _expect(errors, summary.get("failed") == 1, "thermal: expected 1 fail")
        _expect(
            errors,
            float(summary["min_margin_k"]) < 0,
            "thermal: the fuel heat-sink failure should stay visible",
        )


def _validate_fuel(project_root: Path, results: dict[str, Any], errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p4_fuel_balance.csv", "p4_fuel_balance.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 4, "p4_fuel_balance.csv: expected 4 tanks")
    _expect(
        errors,
        [row["tank_id"] for row in rows] == ["TANK-03", "TANK-01", "TANK-02", "TANK-04"],
        "p4_fuel_balance.csv: unexpected burn order",
    )
    summary = results.get("fuel")
    if isinstance(summary, dict):
        _expect(errors, summary.get("cg_within_limits") is True, "fuel: CG outside limits")
        _expect(errors, summary.get("imbalance_within_limit") is True, "fuel: imbalance over limit")
        _expect(
            errors,
            abs(float(summary["cg_shift_m"]) + 0.245) < 1e-6,
            "fuel: CG shift is wrong",
        )


def _validate_bus(project_root: Path, results: dict[str, Any], errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p4_bus_protection.csv", "p4_bus_protection.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 6, "p4_bus_protection.csv: expected 6 rows")
    by_id = {row["item_id"]: row for row in rows}
    for row in rows:
        _expect(
            errors,
            float(row["hysteresis"]) == abs(float(row["trip"]) - float(row["reset"])),
            f"{row['item_id']}: hysteresis mismatch",
        )
        _expect(errors, float(row["hysteresis"]) > 0, f"{row['item_id']}: zero hysteresis")
    _expect(errors, float(by_id["BP-01"]["hysteresis"]) == 10.0, "BP-01 hysteresis changed")
    _expect(errors, float(by_id["BP-03"]["hysteresis"]) == 100.0, "BP-03 hysteresis changed")


def _validate_traceability(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p4_traceability.csv", "p4_traceability.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 12, "p4_traceability.csv: expected 12 rows")
    for row in rows:
        _expect(
            errors,
            (project_root / row["source_path"]).is_file(),
            f"traceability: missing source {row['source_path']}",
        )
        _expect(
            errors,
            bool(row["sys_ids"]) and bool(row["saf_ids"]),
            f"traceability: {row['trace_id']} missing SYS/SAF link",
        )


# ---------------------------------------------------------------------------
# Boundary and provenance
# ---------------------------------------------------------------------------


def _validate_boundary(project_root: Path, errors: list[str]) -> None:
    boundary = _load_json_object(
        project_root / DATA / "p4_boundary_scan.json", "p4_boundary_scan.json", errors
    )
    if boundary is None:
        return
    _expect(errors, boundary.get("phase") == "P4", "p4_boundary_scan.json: wrong phase")
    _expect(errors, boundary.get("passes") is True, "p4_boundary_scan.json: did not pass")
    _expect(
        errors,
        boundary.get("forbidden_identifier_hits") == 0,
        "p4_boundary_scan.json: forbidden identifier hits are not zero",
    )
    _expect(
        errors,
        boundary.get("payload_gate_machines") == 1,
        "p4_boundary_scan.json: expected exactly one payload gate state machine",
    )
    _expect(
        errors,
        boundary.get("afterburner_modelled") is False,
        "p4_boundary_scan.json: afterburner must not be modelled",
    )
    _expect(
        errors,
        boundary.get("bench_or_field_evidence") == "NONE"
        and boundary.get("physical_execution") == "NOT_EXECUTED",
        "p4_boundary_scan.json: honesty fields are wrong",
    )
    checks = boundary.get("checks")
    _expect(
        errors,
        isinstance(checks, list)
        and len(checks) == 10
        and all(check.get("passes") is True for check in checks),
        "p4_boundary_scan.json: expected 10 passing checks",
    )


def _validate_provenance(project_root: Path, errors: list[str]) -> None:
    provenance = _load_json_object(
        project_root / DATA / "p4_provenance.json", "p4_provenance.json", errors
    )
    if provenance is None:
        return
    hashes = provenance.get("hashes")
    if not isinstance(hashes, dict):
        errors.append("p4_provenance.json: missing hashes")
        return
    for key, relative in (
        ("parameters", DATA / "p4_parameters.json"),
        ("analysis_script", P4 / "analysis/run_p4_analysis.py"),
    ):
        entry = hashes.get(key)
        path = project_root / relative
        _expect(
            errors,
            isinstance(entry, dict)
            and entry.get("sha256") == _sha256(path)
            and entry.get("path") == relative.as_posix(),
            f"p4_provenance.json: {key} hash is not current",
        )
    for group in ("inputs", "outputs"):
        entries = hashes.get(group)
        _expect(
            errors,
            isinstance(entries, list) and bool(entries),
            f"p4_provenance.json: missing {group}",
        )
        if not isinstance(entries, list):
            continue
        for entry in entries:
            path = project_root / str(entry["path"])
            _expect(
                errors,
                path.is_file() and entry.get("sha256") == _sha256(path),
                f"p4_provenance.json: {group} hash is not current for {entry.get('path')}",
            )


# ---------------------------------------------------------------------------
# Deterministic regeneration
# ---------------------------------------------------------------------------


def _validate_regeneration(project_root: Path, errors: list[str]) -> None:
    generator_rel = P4 / "analysis/run_p4_analysis.py"
    generator = project_root / generator_rel
    if not generator.is_file():
        errors.append("cannot regenerate: P4 analysis generator is missing")
        return
    with tempfile.TemporaryDirectory(prefix="p4_validate_") as tmp:
        tmp_project = Path(tmp) / "project"
        try:
            shutil.copytree(
                project_root,
                tmp_project,
                ignore=shutil.ignore_patterns(
                    "__pycache__", ".git", ".mypy_cache", ".pytest_cache", ".ruff_cache", "build"
                ),
            )
        except OSError as exc:
            errors.append(f"cannot copy project for regeneration ({exc})")
            return
        try:
            proc = subprocess.run(
                [sys.executable, str(tmp_project / generator_rel)],
                cwd=tmp_project,
                capture_output=True,
                text=True,
                timeout=300,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            errors.append(f"regeneration execution failed ({exc})")
            return
        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout).strip().splitlines()
            errors.append(
                "deterministic regeneration failed: " + (detail[-1] if detail else "no output")
            )
            return
        committed_root = project_root / P4
        generated_root = tmp_project / P4
        for relative in sorted(set(_tree_files(committed_root)) & set(_tree_files(generated_root))):
            if relative.suffix == ".pyc":
                continue
            if (committed_root / relative).read_bytes() != (generated_root / relative).read_bytes():
                errors.append(f"deterministic regeneration mismatch: {P4}/{relative.as_posix()}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def validate(project_root: Path) -> list[str]:
    errors: list[str] = []
    _validate_docs(project_root, errors)
    params = _load_json_object(
        project_root / DATA / "p4_parameters.json", "p4_parameters.json", errors
    )
    results = _load_json_object(
        project_root / DATA / "p4_analysis_results.json", "p4_analysis_results.json", errors
    )
    if params is None:
        _validate_regeneration(project_root, errors)
        return errors
    _validate_parameters(params, errors)
    if results is None:
        _validate_regeneration(project_root, errors)
        return errors
    _expect(
        errors,
        results.get("phase") == "P4"
        and results.get("revision") == "P4-RevA"
        and results.get("overall") == OVERALL
        and results.get("claim_status") == CLAIM_STATUS
        and results.get("release_authority") == RELEASE_AUTHORITY,
        "p4_analysis_results.json: unexpected metadata",
    )
    _validate_engine(project_root, results, errors)
    _validate_sweep(project_root, errors)
    _validate_power(project_root, results, errors)
    _validate_thermal(project_root, results, errors)
    _validate_fuel(project_root, results, errors)
    _validate_bus(project_root, results, errors)
    _validate_traceability(project_root, errors)
    _validate_boundary(project_root, errors)
    _validate_provenance(project_root, errors)
    _validate_regeneration(project_root, errors)
    return errors


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project-root",
        type=Path,
        default=PROJECT_ROOT,
        help="Project 03 root directory (defaults to the path derived from this script).",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    errors = validate(args.project_root)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("Power, propulsion and thermal validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
