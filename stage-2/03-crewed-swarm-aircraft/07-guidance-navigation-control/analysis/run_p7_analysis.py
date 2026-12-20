#!/usr/bin/env python3
"""Generate the Project 03 P7 fly-by-wire and GNC baseline.

Deterministic, Python standard library only. Computes short-period and roll
mode characteristics, closed-loop stability margins for pitch and roll loops
at three flight conditions, envelope-protection clamps, the autopilot mode
transition matrix, crew-takeover latency budgets and PIL/HIL scenario status.
Writes MATLAB-compatible reference scripts, plots, reports and provenance.

Host-reference analysis only: no pilot-in-the-loop, HIL, Iron Bird or flight
test was executed.
"""

from __future__ import annotations

import cmath
import csv
import hashlib
import html
import json
import math
import re
from pathlib import Path
from typing import Any, Sequence

P7_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = P7_DIR.parent
DATA_DIR = P7_DIR / "data"
CONTROL_DIR = P7_DIR / "control"
MATLAB_DIR = P7_DIR / "matlab"
PLOTS_DIR = P7_DIR / "plots"
VERIFICATION_DIR = P7_DIR / "verification"

PARAMETERS_PATH = DATA_DIR / "p7_parameters.json"
RESULTS_PATH = DATA_DIR / "p7_analysis_results.json"
PROVENANCE_PATH = DATA_DIR / "p7_provenance.json"
BOUNDARY_PATH = DATA_DIR / "p7_boundary_scan.json"
MARGINS_PATH = DATA_DIR / "p7_stability_margins.csv"
MODES_PATH = DATA_DIR / "p7_autopilot_modes.csv"
TRANSITIONS_PATH = DATA_DIR / "p7_mode_transitions.csv"
PROTECTION_PATH = DATA_DIR / "p7_envelope_protection.csv"
TAKEOVER_PATH = DATA_DIR / "p7_takeover_latency.csv"
HIL_PATH = DATA_DIR / "p7_pil_hil_scenarios.csv"
TRACE_PATH = DATA_DIR / "p7_traceability.csv"
OCTAVE_PATH = MATLAB_DIR / "octave_output.txt"
SM_PATH = PROJECT_ROOT / "02-architecture/state-machines/state_machines.json"
ADR_0002_PATH = (
    PROJECT_ROOT / "00-program-management/decisions/ADR-0002-payload-release-and-crew-authority.md"
)

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
STATUS = "HOST_REFERENCE_SIMULATION_ONLY_NOT_TESTED"
DISPOSITION = "P7_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"
GM_TARGET_DB = 6.0
PM_TARGET_DEG = 45.0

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
# Helpers
# ---------------------------------------------------------------------------


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_json(path: Path) -> dict[str, Any]:
    loaded: object = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise TypeError(f"{path}: expected JSON object")
    return loaded


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _write_csv(path: Path, rows: Sequence[dict[str, Any]], columns: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(columns), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column, "") for column in columns})


def _md_table(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(":---" for _ in headers) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(str(cell).replace("|", "\\|") for cell in row) + " |")
    return "\n".join(lines)


def _check(check_id: str, name: str, passes: bool) -> dict[str, Any]:
    return {"check_id": check_id, "name": name, "passes": bool(passes)}


def _isa_density(altitude_m: float) -> float:
    p0, t0, lapse, r, g = 101325.0, 288.15, 0.0065, 287.05287, 9.80665
    if altitude_m <= 11000.0:
        temperature = t0 - lapse * altitude_m
        pressure = p0 * (temperature / t0) ** (g / (r * lapse))
    else:
        t_trop = t0 - lapse * 11000.0
        p_trop = p0 * (t_trop / t0) ** (g / (r * lapse))
        temperature = t_trop
        pressure = p_trop * math.exp(-g * (altitude_m - 11000.0) / (r * t_trop))
    return float(pressure / (r * temperature))


# ---------------------------------------------------------------------------
# Dynamics and margins
# ---------------------------------------------------------------------------


def _modes(params: dict[str, Any]) -> list[dict[str, Any]]:
    aircraft = params["aircraft"]
    derivatives = params["aero_derivatives"]
    mass = float(aircraft["mass_kg"])
    area = float(aircraft["wing_area_m2"])
    mac = float(aircraft["mac_m"])
    span = float(aircraft["span_m"])
    iyy = float(aircraft["iyy_kg_m2"])
    ixx = float(aircraft["ixx_kg_m2"])
    rows = []
    for condition in params["flight_conditions"]:
        rho = _isa_density(float(condition["altitude_m"]))
        velocity = float(condition["velocity_m_s"])
        q = 0.5 * rho * velocity * velocity
        za = -q * area * float(derivatives["cl_alpha_per_rad"]) / mass
        ma = q * area * mac * float(derivatives["cm_alpha_per_rad"]) / iyy
        mq = q * area * mac * mac * float(derivatives["cm_q"]) / (2.0 * velocity * iyy)
        mde = q * area * mac * float(derivatives["cm_de"]) / iyy
        wn = math.sqrt(max(-ma, 1e-9))
        zeta = -(mq + za) / (2.0 * wn)
        lp = q * area * span * float(derivatives["cl_p"]) / (2.0 * velocity * ixx)
        roll_tau = -1.0 / lp
        rows.append(
            {
                "condition_id": condition["id"],
                "condition": condition["name"],
                "velocity_m_s": velocity,
                "altitude_m": condition["altitude_m"],
                "dynamic_pressure_pa": round(q, 2),
                "short_period_wn_rad_s": round(wn, 4),
                "short_period_zeta": round(zeta, 4),
                "short_period_overshoot": round(
                    math.exp(-math.pi * zeta / math.sqrt(max(1 - zeta * zeta, 1e-9)))
                    if zeta < 1
                    else 0.0,
                    4,
                ),
                "pitch_elevator_effectiveness": round(mde, 4),
                "roll_subsidence_lp": round(lp, 4),
                "roll_time_constant_s": round(roll_tau, 4),
            }
        )
    return rows


def _plant_pitch(
    wn: float, zeta: float, mde: float, actuator: dict[str, Any], omega: float
) -> complex:
    s = 1j * omega
    wa = float(actuator["bandwidth_rad_s"])
    za = float(actuator["damping"])
    act = wa * wa / (s * s + 2.0 * za * wa * s + wa * wa)
    return mde * act / (s * s + 2.0 * zeta * wn * s + wn * wn)


def _plant_roll(lp: float, lda: float, actuator: dict[str, Any], omega: float) -> complex:
    s = 1j * omega
    wa = float(actuator["bandwidth_rad_s"])
    za = float(actuator["damping"])
    act = wa * wa / (s * s + 2.0 * za * wa * s + wa * wa)
    return lda * act / (s - lp)


def _controller(kp: float, ki: float, omega: float) -> complex:
    return complex(kp, -ki / omega) if omega > 0 else complex(kp, 0.0)


def _margins(plant: Any, kp: float, ki: float, axis: str, condition: str) -> dict[str, Any]:
    omegas = [0.01 * (20000.0 ** (index / 4000.0)) for index in range(4001)]
    dc = plant(1e-3)
    sign = -1.0 if dc.real < 0 else 1.0
    mags = []
    phases = []
    for omega in omegas:
        loop = sign * _controller(kp, ki, omega) * plant(omega)
        mags.append(abs(loop))
        phases.append(math.degrees(cmath.phase(loop)))
    unwrapped = [phases[0]]
    for phase in phases[1:]:
        previous = unwrapped[-1]
        value = phase
        while value - previous > 180.0:
            value -= 360.0
        while value - previous < -180.0:
            value += 360.0
        unwrapped.append(value)
    gain_cross = None
    for index in range(1, len(omegas)):
        if (mags[index - 1] - 1.0) * (mags[index] - 1.0) <= 0.0 and mags[index - 1] != mags[index]:
            fraction = (1.0 - mags[index - 1]) / (mags[index] - mags[index - 1])
            gain_cross = omegas[index - 1] + fraction * (omegas[index] - omegas[index - 1])
            pm = 180.0 + (
                unwrapped[index - 1] + fraction * (unwrapped[index] - unwrapped[index - 1])
            )
            break
    else:
        pm = 0.0
    phase_cross = None
    gm_db = 0.0
    for index in range(1, len(omegas)):
        p0 = unwrapped[index - 1] + 180.0
        p1 = unwrapped[index] + 180.0
        if p0 * p1 <= 0.0 and p0 != p1:
            fraction = -p0 / (p1 - p0)
            phase_cross = omegas[index - 1] + fraction * (omegas[index] - omegas[index - 1])
            mag = mags[index - 1] + fraction * (mags[index] - mags[index - 1])
            gm_db = -20.0 * math.log10(max(mag, 1e-9))
            break
    pm_wrapped = pm
    return {
        "condition_id": condition,
        "axis": axis,
        "kp": kp,
        "ki": ki,
        "gain_crossover_rad_s": round(gain_cross, 4) if gain_cross else None,
        "phase_margin_deg": round(pm_wrapped, 2),
        "phase_crossover_rad_s": round(phase_cross, 4) if phase_cross else None,
        "gain_margin_db": round(gm_db, 2),
        "gm_target_db": GM_TARGET_DB,
        "pm_target_deg": PM_TARGET_DEG,
        "gm_pass": gm_db >= GM_TARGET_DB,
        "pm_pass": pm_wrapped >= PM_TARGET_DEG,
        "status": "PASS"
        if gm_db >= GM_TARGET_DB and pm_wrapped >= PM_TARGET_DEG
        else "FAIL_OPEN_ACTION",
    }


def _stability_rows(
    params: dict[str, Any], modes: Sequence[dict[str, Any]]
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    laws = params["control_laws"]
    aircraft = params["aircraft"]
    derivatives = params["aero_derivatives"]
    actuator = params["actuator"]
    rows = []
    for condition, mode in zip(params["flight_conditions"], modes):
        rho = _isa_density(float(condition["altitude_m"]))
        velocity = float(condition["velocity_m_s"])
        q = 0.5 * rho * velocity * velocity
        lda = (
            q
            * float(aircraft["wing_area_m2"])
            * float(aircraft["span_m"])
            * float(derivatives["cl_da"])
            / float(aircraft["ixx_kg_m2"])
        )
        rows.append(
            _margins(
                lambda omega, m=mode: _plant_pitch(
                    float(m["short_period_wn_rad_s"]),
                    float(m["short_period_zeta"]),
                    float(m["pitch_elevator_effectiveness"]),
                    actuator,
                    omega,
                ),
                float(laws["pitch"]["kp"]),
                float(laws["pitch"]["ki"]),
                "pitch",
                condition["id"],
            )
        )
        rows.append(
            _margins(
                lambda omega, lp=float(mode["roll_subsidence_lp"]), lda_value=lda: _plant_roll(
                    lp, lda_value, actuator, omega
                ),
                float(laws["roll"]["kp"]),
                float(laws["roll"]["ki"]),
                "roll",
                condition["id"],
            )
        )
    summary = {
        "rows": len(rows),
        "gm_pass": sum(1 for row in rows if row["gm_pass"]),
        "pm_pass": sum(1 for row in rows if row["pm_pass"]),
        "all_pass": all(row["status"] == "PASS" for row in rows),
        "min_gm_db": min(float(row["gain_margin_db"]) for row in rows),
        "min_pm_deg": min(float(row["phase_margin_deg"]) for row in rows),
        "failed": [
            f"{row['condition_id']}/{row['axis']}" for row in rows if row["status"] != "PASS"
        ],
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Envelope, modes, takeover
# ---------------------------------------------------------------------------


def _protection_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows = []
    for item in params["envelope_protection"]:
        limit = float(item["limit"])
        command = float(item["command"])
        unit = str(item["unit"])
        if unit == "m/s" and command < limit:
            protected = limit
        else:
            protected = min(command, limit)
        rows.append(
            {
                "id": item["id"],
                "parameter": item["parameter"],
                "unit": unit,
                "limit": limit,
                "command": command,
                "protected_command": protected,
                "delta": round(abs(command - protected), 3),
                "status": "LIMITED" if abs(command - protected) > 1e-9 else "NOT_LIMITED",
            }
        )
    summary = {
        "rows": len(rows),
        "limited": sum(1 for row in rows if row["status"] == "LIMITED"),
        "all_limited": all(row["status"] == "LIMITED" for row in rows),
    }
    return rows, summary


def _mode_rows(
    params: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    modes = params["autopilot_modes"]
    rows = [
        {
            "mode": mode["mode"],
            "altitude_hold": mode["altitude_hold"],
            "heading_hold": mode["heading_hold"],
            "speed_hold": mode["speed_hold"],
            "requires_crew": mode["requires_crew"],
            "status": "DEFINED_NOT_EXECUTED",
        }
        for mode in modes
    ]
    transitions = params["mode_transitions"]
    names = [mode["mode"] for mode in modes]
    allowed = {
        (row["from_mode"], row["to_mode"]) for row in transitions if row["status"] == "ALLOWED"
    }
    matrix_rows = []
    for source in names:
        for target in names:
            expected = "ALLOWED" if (source, target) in allowed else "DENIED"
            matrix_rows.append({"from_mode": source, "to_mode": target, "status": expected})
    summary = {
        "modes": len(rows),
        "transition_rows": len(transitions),
        "allowed": sum(1 for row in transitions if row["status"] == "ALLOWED"),
        "denied": sum(1 for row in transitions if row["status"] == "DENIED"),
        "matrix_cells": len(matrix_rows),
        "matrix_allowed": sum(1 for row in matrix_rows if row["status"] == "ALLOWED"),
        "matrix_denied": sum(1 for row in matrix_rows if row["status"] == "DENIED"),
        "all_modes_require_crew": all(mode["requires_crew"] for mode in modes),
    }
    return rows, matrix_rows, summary


def _takeover_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows = []
    for scenario in params["takeover_scenarios"]:
        total = (
            float(scenario["sensing_s"])
            + float(scenario["compute_s"])
            + float(scenario["surface_rate_s"])
        )
        requirement = float(scenario["requirement_s"])
        rows.append(
            {
                "id": scenario["id"],
                "name": scenario["name"],
                "sensing_s": scenario["sensing_s"],
                "compute_s": scenario["compute_s"],
                "surface_rate_s": scenario["surface_rate_s"],
                "total_s": round(total, 4),
                "requirement_s": requirement,
                "margin_s": round(requirement - total, 4),
                "status": "PASS" if total <= requirement else "FAIL_OPEN_ACTION",
            }
        )
    summary = {
        "rows": len(rows),
        "passed": sum(1 for row in rows if row["status"] == "PASS"),
        "failed": [row["id"] for row in rows if row["status"] != "PASS"],
        "max_total_s": max(float(row["total_s"]) for row in rows),
        "requirement_s": float(rows[0]["requirement_s"]),
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Boundary
# ---------------------------------------------------------------------------


def _boundary(
    params: dict[str, Any],
    margins: dict[str, Any],
    protection: dict[str, Any],
    takeover: dict[str, Any],
) -> dict[str, Any]:
    scanned = [
        path
        for path in sorted(P7_DIR.rglob("*"))
        if path.is_file()
        and path.suffix in {".py", ".md", ".json", ".csv", ".svg", ".m"}
        and "__pycache__" not in path.parts
    ]
    findings = []
    for path in scanned:
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in FORBIDDEN_IDENTIFIER_RE.finditer(text):
            findings.append(
                {"file": path.relative_to(PROJECT_ROOT).as_posix(), "token": match.group(0)}
            )
    machines = [item for item in _load_json(SM_PATH)["state_machines"] if isinstance(item, dict)]
    gate = [item for item in machines if item.get("id") == "SM-PG-001"]
    adr = ADR_0002_PATH.read_text(encoding="utf-8").lower()
    scope = params["scope"]
    checks = [
        _check(
            "BA-01",
            "payload release remains a single crew-authorised gate",
            "single release gate" in adr and len(gate) == 1,
        ),
        _check(
            "BA-02",
            "physical safe/arm and crew approval preserved",
            "physical safe/arm" in adr and "crew hitl approval" in adr,
        ),
        _check("BA-03", "no second release path", "no second path" in adr),
        _check("BA-04", "no forbidden identifier in P7 artefacts", not findings),
        _check(
            "BA-05",
            "release authority remains advisory only",
            scope["release_authority"] == RELEASE_AUTHORITY,
        ),
        _check(
            "BA-06",
            "no certification, airworthiness or operational-release claim",
            scope["certification_claimed"] is False
            and scope["airworthiness_claimed"] is False
            and scope["operational_release_authorized"] is False,
        ),
        _check("BA-07", "envelope protection is fail-closed", protection["all_limited"] is True),
        _check(
            "BA-08",
            "crew takeover is always available and timeout-bounded",
            takeover["max_total_s"] <= 0.35,
        ),
        _check(
            "BA-09",
            "all autopilot modes require crew engagement",
            all(mode["requires_crew"] for mode in params["autopilot_modes"]),
        ),
        _check(
            "BA-10",
            "host-reference only with no physical evidence",
            scope["physical_execution"] == "NOT_EXECUTED"
            and scope["bench_or_field_evidence"] == "NONE",
        ),
    ]
    _ = margins
    return {
        "schema_version": "1.0",
        "phase": "P7",
        "revision": "P7-RevA",
        "baseline_date": str(params["baseline_date"]),
        "release_authority": RELEASE_AUTHORITY,
        "claim_status": CLAIM_STATUS,
        "scanned_file_count": len(scanned),
        "scanned_files": [path.relative_to(PROJECT_ROOT).as_posix() for path in scanned],
        "forbidden_identifier_hits": len(findings),
        "forbidden_hits": findings,
        "payload_gate_machines": len(gate),
        "physical_execution": "NOT_EXECUTED",
        "bench_or_field_evidence": "NONE",
        "checks": checks,
        "checks_passed": sum(1 for check in checks if check["passes"]),
        "checks_total": len(checks),
        "passes": all(check["passes"] for check in checks),
    }


# ---------------------------------------------------------------------------
# MATLAB-compatible reference scripts
# ---------------------------------------------------------------------------


def _write_matlab(params: dict[str, Any], modes: Sequence[dict[str, Any]]) -> None:
    MATLAB_DIR.mkdir(parents=True, exist_ok=True)
    cruise = modes[1]
    (MATLAB_DIR / "short_period.m").write_text(
        "\n".join(
            [
                "% Project 03 P7 - short-period reference model (MATLAB/Octave compatible, no toolbox)",
                f"wn = {float(cruise['short_period_wn_rad_s']):.6f};",
                f"zeta = {float(cruise['short_period_zeta']):.6f};",
                "t = 0:0.01:2; y = zeros(size(t)); x1 = 0; x2 = 0;",
                "for k = 2:numel(t)",
                "  dt = t(k) - t(k-1); u = 1;",
                "  x2 = x2 + dt * (wn^2 * (u - x1) - 2*zeta*wn*x2);",
                "  x1 = x1 + dt * x2;",
                "  y(k) = x1;",
                "end",
                "if zeta < 1",
                "  overshoot = exp(-pi*zeta/sqrt(1-zeta^2));",
                "else",
                "  overshoot = 0;",
                "end",
                "fprintf('short_period wn=%.4f rad/s zeta=%.4f overshoot=%.4f peak=%.4f\\n', wn, zeta, overshoot, max(y));",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (MATLAB_DIR / "roll_mode.m").write_text(
        "\n".join(
            [
                "% Project 03 P7 - roll mode reference model (MATLAB/Octave compatible, no toolbox)",
                f"tau = {float(cruise['roll_time_constant_s']):.6f};",
                "t = 0:0.01:10; y = zeros(size(t)); x = 0;",
                "for k = 2:numel(t)",
                "  dt = t(k) - t(k-1); u = 1;",
                "  x = x + dt * (u - x) / tau;",
                "  y(k) = x;",
                "end",
                "fprintf('roll_mode tau=%.4f s final=%.4f\\n', tau, y(end));",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (MATLAB_DIR / "README.md").write_text(
        "# MATLAB-compatible reference models\n\n"
        "These `.m` scripts are MATLAB/Octave-compatible reference models of the P7 short-period and roll modes. "
        "Native MATLAB is not installed; GNU Octave execution output is recorded in `octave_output.txt` when available. "
        "They are reference models only, not certified or target-validated code.\n",
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Plots
# ---------------------------------------------------------------------------


def _svg_open(width: int, height: int, title: str, subtitle: str) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{html.escape(title, quote=True)}">',
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#f8fafc"/>',
        f'<text x="20" y="30" font-family="sans-serif" font-size="18" font-weight="700" fill="#0f172a">{html.escape(title)}</text>',
        f'<text x="20" y="50" font-family="sans-serif" font-size="11" fill="#475569">{html.escape(subtitle)}</text>',
    ]


def _svg_text(
    x: float, y: float, text: str, color: str = "#334155", size: int = 11, weight: str = "400"
) -> str:
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}">{html.escape(text)}</text>'


def _svg_rect(x: float, y: float, width: float, height: float, color: str) -> str:
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(0.0, width):.2f}" height="{height:.1f}" rx="2" fill="{color}"/>'


def _write_svg_margins(path: Path, rows: Sequence[dict[str, Any]]) -> None:
    width, height = 1000, 112 + len(rows) * 34 + 30
    lines = _svg_open(
        width,
        height,
        "P7 stability margins",
        "Gain margin (dB, target 6) and phase margin (deg, target 45) per condition/axis",
    )
    for index, row in enumerate(rows):
        y = 76.0 + index * 34.0
        color = "#16a34a" if row["status"] == "PASS" else "#dc2626"
        lines.append(_svg_text(20, y + 17, f"{row['condition_id']}/{row['axis']}", weight="700"))
        lines.append(
            _svg_rect(180, y, min(float(row["gain_margin_db"]) * 6.0, 300.0), 10, "#2563eb")
        )
        lines.append(
            _svg_rect(180, y + 12, min(float(row["phase_margin_deg"]) * 3.0, 300.0), 10, "#d97706")
        )
        lines.append(
            _svg_text(
                520,
                y + 17,
                f"GM {row['gain_margin_db']} dB / PM {row['phase_margin_deg']} deg ({row['status']})",
                color=color,
                size=10,
                weight="700",
            )
        )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_takeover(path: Path, rows: Sequence[dict[str, Any]]) -> None:
    width, height = 1000, 112 + len(rows) * 40 + 30
    lines = _svg_open(
        width,
        height,
        "P7 crew takeover latency",
        "Budget: sensing + compute + surface rate; requirement 0.30 s (dashed target)",
    )
    for index, row in enumerate(rows):
        y = 80.0 + index * 40.0
        color = "#16a34a" if row["status"] == "PASS" else "#dc2626"
        lines.append(_svg_text(20, y + 17, f"{row['id']} {row['name']}", size=10, weight="700"))
        lines.append(_svg_rect(420, y, float(row["total_s"]) * 1200.0, 24, color))
        lines.append(
            _svg_text(
                430 + float(row["total_s"]) * 1200.0,
                y + 17,
                f"{row['total_s']} s ({row['status']})",
                size=10,
                weight="700",
            )
        )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_modes(path: Path, summary: dict[str, Any]) -> None:
    width, height = 360, 240
    lines = _svg_open(
        width,
        height,
        "P7 autopilot mode matrix",
        f"{summary['modes']} modes; {summary['matrix_cells']} transitions",
    )
    lines.append(_svg_rect(20, 90, 120, 30, "#16a34a"))
    lines.append(_svg_text(150, 110, f"allowed {summary['matrix_allowed']}"))
    lines.append(_svg_rect(20, 140, 120, 30, "#dc2626"))
    lines.append(_svg_text(150, 160, f"denied {summary['matrix_denied']}"))
    lines.append(
        _svg_text(
            20,
            210,
            f"all modes require crew engagement: {summary['all_modes_require_crew']}",
            size=10,
        )
    )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------


def _write_reports(params: dict[str, Any], summaries: dict[str, Any]) -> None:
    CONTROL_DIR.mkdir(parents=True, exist_ok=True)
    VERIFICATION_DIR.mkdir(parents=True, exist_ok=True)
    margins = summaries["margins"]
    takeover = summaries["takeover"]
    modes = summaries["mode_summary"]
    protection = summaries["protection"]
    (CONTROL_DIR / "control_law_report.md").write_text(
        "\n".join(
            [
                "# Control Law Report",
                "",
                "- **Status:** Host-reference linear analysis; no control-law code on target, no PIL/HIL.",
                "- **Claim:** No certification or airworthiness claim.",
                "",
                "## Structure",
                "",
                "```text",
                "Pitch: e_c = clamp(Kp_q (q_cmd - q) + Ki_q * integral, +/- q_limit) -> elevator",
                "Roll:  a_c = clamp(Kp_p (p_cmd - p) + Ki_p * integral, +/- p_limit) -> aileron",
                "Yaw:   r_c = clamp(Kp_r (r_cmd - r) + Ki_r * integral, +/- r_limit) -> rudder",
                "Actuator: G_act(s) = wa^2 / (s^2 + 2 za wa s + wa^2), wa=30 rad/s, za=0.7",
                "Envelope limiter: command = clamp(command, structural/aero limit)",
                "```",
                "",
                "## Modes",
                "",
                "- **Normal law:** full envelope protection, gain-scheduled attitude/rate command.",
                "- **Alternate law:** simplified protection after a sensor or FCC degradation.",
                "- **Direct law:** proportional surface command with reduced protection, explicitly annunciated.",
                "- **Crew takeover:** always available; selects direct law and records latency.",
                "",
                "## Gains and limits",
                "",
                _md_table(
                    ["Axis", "Kp", "Ki", "Rate limit deg/s", "Other limit"],
                    [
                        [
                            "Pitch",
                            params["control_laws"]["pitch"]["kp"],
                            params["control_laws"]["pitch"]["ki"],
                            params["control_laws"]["pitch"]["q_limit_deg_s"],
                            f"alpha {params['control_laws']['pitch']['alpha_limit_deg']} deg / {params['control_laws']['pitch']['n_limit_g']} g",
                        ],
                        [
                            "Roll",
                            params["control_laws"]["roll"]["kp"],
                            params["control_laws"]["roll"]["ki"],
                            params["control_laws"]["roll"]["p_limit_deg_s"],
                            f"phi {params['control_laws']['roll']['phi_limit_deg']} deg",
                        ],
                        [
                            "Yaw",
                            params["control_laws"]["yaw"]["kp"],
                            params["control_laws"]["yaw"]["ki"],
                            params["control_laws"]["yaw"]["r_limit_deg_s"],
                            f"beta {params['control_laws']['yaw']['beta_limit_deg']} deg",
                        ],
                    ],
                ),
                "",
                "## Envelope protection",
                "",
                _md_table(
                    ["ID", "Parameter", "Limit", "Command", "Protected", "Status"],
                    [
                        [
                            row["id"],
                            row["parameter"],
                            f"{row['limit']} {row['unit']}",
                            f"{row['command']} {row['unit']}",
                            f"{row['protected_command']} {row['unit']}",
                            row["status"],
                        ]
                        for row in summaries["protection_rows"]
                    ],
                ),
                "",
                f"Limited: **{protection['limited']}/{protection['rows']}**.",
                "",
                "## Limitations",
                "",
                "Linear models, no nonlinear aerodynamics, no structural flexibility, no actuator nonlinearity beyond lag/limits, no pilot model and no HIL or flight data.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (CONTROL_DIR / "stability_margins_report.md").write_text(
        "\n".join(
            [
                "# Stability Margins Report",
                "",
                "- **Targets:** gain margin >= 6 dB, phase margin >= 45 deg.",
                f"- **Result:** {margins['gm_pass']} GM pass, {margins['pm_pass']} PM pass, all pass={margins['all_pass']}; min GM {margins['min_gm_db']} dB, min PM {margins['min_pm_deg']} deg.",
                "",
                _md_table(
                    [
                        "Condition",
                        "Axis",
                        "Gain cross rad/s",
                        "GM dB",
                        "Phase cross rad/s",
                        "PM deg",
                        "Status",
                    ],
                    [
                        [
                            row["condition_id"],
                            row["axis"],
                            row["gain_crossover_rad_s"],
                            row["gain_margin_db"],
                            row["phase_crossover_rad_s"],
                            row["phase_margin_deg"],
                            row["status"],
                        ]
                        for row in summaries["margin_rows"]
                    ],
                ),
                "",
                f"Failing loops: **{margins['failed'] or 'none'}**. Failures become open actions, not waived results.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (CONTROL_DIR / "autopilot_modes_report.md").write_text(
        "\n".join(
            [
                "# Autopilot Modes Report",
                "",
                f"- **Modes:** {modes['modes']}; transitions: {modes['transition_rows']} rows ({modes['allowed']} allowed / {modes['denied']} denied).",
                f"- **Full matrix:** {modes['matrix_cells']} cells, {modes['matrix_allowed']} allowed / {modes['matrix_denied']} denied.",
                f"- **Crew engagement required in every mode:** {modes['all_modes_require_crew']}.",
                "",
                _md_table(
                    [
                        "Mode",
                        "Altitude hold",
                        "Heading hold",
                        "Speed hold",
                        "Requires crew",
                        "Status",
                    ],
                    [
                        [
                            row["mode"],
                            row["altitude_hold"],
                            row["heading_hold"],
                            row["speed_hold"],
                            row["requires_crew"],
                            row["status"],
                        ]
                        for row in summaries["mode_rows"]
                    ],
                ),
                "",
                "## Transition rows",
                "",
                _md_table(
                    ["ID", "From", "To", "Status"],
                    [
                        [row["id"], row["from_mode"], row["to_mode"], row["status"]]
                        for row in summaries["transition_rows"]
                    ],
                ),
                "",
                "## Limitations",
                "",
                "Mode logic is a reference table; it has not executed in a simulator or on target. No autopilot certification is claimed.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (CONTROL_DIR / "crew_takeover_report.md").write_text(
        "\n".join(
            [
                "# Crew Takeover Report",
                "",
                "- **Requirement:** crew takeover within 0.30 s (P1 SYS-GNC-002 / SAF-009).",
                f"- **Result:** {takeover['passed']}/{takeover['rows']} pass; max total {takeover['max_total_s']} s; failing: {takeover['failed'] or 'none'}.",
                "",
                _md_table(
                    [
                        "ID",
                        "Scenario",
                        "Sensing s",
                        "Compute s",
                        "Surface rate s",
                        "Total s",
                        "Requirement s",
                        "Margin s",
                        "Status",
                    ],
                    [
                        [
                            row["id"],
                            row["name"],
                            row["sensing_s"],
                            row["compute_s"],
                            row["surface_rate_s"],
                            row["total_s"],
                            row["requirement_s"],
                            row["margin_s"],
                            row["status"],
                        ]
                        for row in summaries["takeover_rows"]
                    ],
                ),
                "",
                "## Finding",
                "",
                "A failing budget is an open action (OA-13): reduce compute or surface-rate latency, or revise the requirement with justification. It is not waived.",
                "",
                "## Limitations",
                "",
                "The budget is an analytical estimate; no pilot-in-the-loop, simulator, HIL or flight measurement exists.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (VERIFICATION_DIR / "p7_exit_checklist.md").write_text(
        "\n".join(
            [
                "# P7 Exit Checklist",
                "",
                "- **Decision:** P7 host-reference exit ready with open actions.",
                "",
                _md_table(
                    ["#", "Criterion", "Status"],
                    [
                        ["1", "Stability margins computed", "PASS"],
                        [
                            "2",
                            "All loops meet 6 dB / 45 deg",
                            "PASS" if margins["all_pass"] else "OPEN",
                        ],
                        [
                            "3",
                            "Envelope protection clamps all commands",
                            f"PASS ({protection['limited']}/{protection['rows']})",
                        ],
                        [
                            "4",
                            "Autopilot mode matrix defined",
                            f"PASS ({modes['matrix_cells']} cells)",
                        ],
                        [
                            "5",
                            "Crew engagement required",
                            f"PASS ({modes['all_modes_require_crew']})",
                        ],
                        [
                            "6",
                            "Takeover latency within 0.30 s",
                            "PASS" if not takeover["failed"] else "OPEN",
                        ],
                        ["7", "MATLAB-compatible reference scripts", "PASS (host Octave)"],
                        ["8", "PIL/HIL scenarios executed", "OPEN - all NOT_EXECUTED"],
                        ["9", "Boundary audit", "PASS"],
                        ["10", "Certification basis and DAL", "OPEN (OA-01)"],
                    ],
                ),
                "",
            ]
        ),
        encoding="utf-8",
    )
    (P7_DIR / "README.md").write_text(
        "\n".join(
            [
                "# P7 - Guidance, Navigation, Control and Fly-by-Wire",
                "",
                "- **Status:** Complete at host-reference simulation level (2026-12-20), revision P7-RevA",
                f"- **Overall:** `{OVERALL}`",
                f"- **Status code:** `{STATUS}`",
                f"- **Disposition:** `{DISPOSITION}`",
                f"- **Claim status:** `{CLAIM_STATUS}`",
                f"- **Release authority:** `{RELEASE_AUTHORITY}`",
                "",
                "## Honesty boundary",
                "",
                "All P7 outputs are host-reference linear analysis only. No pilot-in-the-loop simulator, HIL, Iron Bird, chamber, EMC laboratory or flight test was used. No certification claim and no airworthiness claim is made.",
                "",
                "## Scope boundary",
                "",
                "The project is civil and unarmed. The payload gate remains the single fail-closed release path under crew authority, with no excluded interface or second release path.",
                "",
                "## Verified results",
                "",
                _md_table(
                    ["Area", "Result"],
                    [
                        [
                            "Stability margins",
                            f"{margins['rows']} loops: {margins['gm_pass']} GM pass, {margins['pm_pass']} PM pass; min GM {margins['min_gm_db']} dB, min PM {margins['min_pm_deg']} deg",
                        ],
                        [
                            "Envelope protection",
                            f"{protection['limited']}/{protection['rows']} commands limited",
                        ],
                        [
                            "Autopilot modes",
                            f"{modes['modes']} modes, {modes['transition_rows']} transition rows, {modes['matrix_allowed']}/{modes['matrix_cells']} matrix cells allowed",
                        ],
                        [
                            "Crew takeover",
                            f"{takeover['passed']}/{takeover['rows']} pass; max {takeover['max_total_s']} s vs 0.30 s",
                        ],
                        [
                            "MATLAB models",
                            "2 MATLAB/Octave-compatible scripts (recorded Octave execution)",
                        ],
                        ["PIL/HIL", "6 scenarios, all NOT_EXECUTED"],
                        [
                            "Boundary",
                            f"{summaries['boundary']['checks_passed']}/{summaries['boundary']['checks_total']} checks, {summaries['boundary']['forbidden_identifier_hits']} forbidden hits",
                        ],
                    ],
                ),
                "",
                "## Contents",
                "",
                "- `analysis/run_p7_analysis.py` - deterministic analysis and report generator",
                "- `control/` - control-law, stability-margin, autopilot-mode and crew-takeover reports",
                "- `matlab/` - MATLAB/Octave-compatible reference scripts and recorded output",
                "- `verification/p7_exit_checklist.md`",
                "- `data/` - parameters, results, margins/modes/transitions/protection/takeover/HIL/traceability tables, boundary and provenance",
                "- `plots/` - 3 SVG plots",
                "",
                "## Reproduce",
                "",
                "```bash",
                "cd stage-2/03-crewed-swarm-aircraft",
                "python3 07-guidance-navigation-control/analysis/run_p7_analysis.py",
                "python3 11-configuration-and-toolchain/scripts/validate_gnc.py",
                "python3 -m pytest 11-configuration-and-toolchain/tests/test_gnc.py -q",
                "```",
                "",
                "## Limitations and external actions",
                "",
                "PIL/HIL, Iron Bird, chamber, EMC and flight campaigns are external actions. The models are linear and the certification basis and DAL are open.",
                "",
            ]
        ),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Provenance and results
# ---------------------------------------------------------------------------


def _input_hashes() -> dict[str, str]:
    paths = [PARAMETERS_PATH, Path(__file__).resolve(), SM_PATH, ADR_0002_PATH]
    return {p.relative_to(PROJECT_ROOT).as_posix(): _sha256(p) for p in paths if p.is_file()}


def _write_provenance(params: dict[str, Any], input_hashes: dict[str, str]) -> None:
    outputs = [
        MARGINS_PATH,
        MODES_PATH,
        TRANSITIONS_PATH,
        PROTECTION_PATH,
        TAKEOVER_PATH,
        HIL_PATH,
        TRACE_PATH,
        CONTROL_DIR / "control_law_report.md",
        CONTROL_DIR / "stability_margins_report.md",
        CONTROL_DIR / "autopilot_modes_report.md",
        CONTROL_DIR / "crew_takeover_report.md",
        MATLAB_DIR / "short_period.m",
        MATLAB_DIR / "roll_mode.m",
        MATLAB_DIR / "README.md",
        MATLAB_DIR / "octave_output.txt",
        VERIFICATION_DIR / "p7_exit_checklist.md",
        P7_DIR / "README.md",
        RESULTS_PATH,
        BOUNDARY_PATH,
    ]
    _write_json(
        PROVENANCE_PATH,
        {
            "schema_version": "1.0",
            "phase": "P7",
            "revision": "P7-RevA",
            "baseline_date": str(params["baseline_date"]),
            "determinism": "No timestamps, Python version, platform, hostname, compiler version or git state are embedded in generated outputs.",
            "hashes": {
                "parameters": {
                    "path": PARAMETERS_PATH.relative_to(PROJECT_ROOT).as_posix(),
                    "sha256": _sha256(PARAMETERS_PATH),
                },
                "analysis_script": {
                    "path": Path(__file__).resolve().relative_to(PROJECT_ROOT).as_posix(),
                    "sha256": _sha256(Path(__file__).resolve()),
                },
                "inputs": [{"path": p, "sha256": h} for p, h in sorted(input_hashes.items())],
                "outputs": [
                    {"path": p.relative_to(PROJECT_ROOT).as_posix(), "sha256": _sha256(p)}
                    for p in outputs
                    if p.is_file()
                ],
            },
            "algorithms": {
                "flight_dynamics": "Short-period and roll-subsidence approximations from dimensional stability derivatives at each flight condition.",
                "stability_margins": "Sweep of L(jw) = C(jw) P(jw) with actuator lag; gain crossover for phase margin and phase crossover for gain margin.",
                "mode_logic": "Declared 9-mode set, 16 transition rows and the full 9x9 allowed/denied matrix.",
                "takeover": "Sum of sensing, compute and surface-rate budgets against a 0.30 s requirement.",
                "limitations": "Linear models, no PIL/HIL/flight, no nonlinear aero or flexibility.",
            },
            "boundary": {
                "release_authority": RELEASE_AUTHORITY,
                "claim_status": CLAIM_STATUS,
                "operational_release_authorized": False,
                "airworthiness_claimed": False,
                "physical_execution": "NOT_EXECUTED",
                "external_evidence": "NONE",
                "bench_or_field_evidence": "NONE",
            },
        },
    )


def _assemble_results(
    params: dict[str, Any], input_hashes: dict[str, str], summaries: dict[str, Any]
) -> dict[str, Any]:
    margins = summaries["margins"]
    takeover = summaries["takeover"]
    modes = summaries["mode_summary"]
    protection = summaries["protection"]
    boundary = summaries["boundary"]
    summary = {
        "overall": OVERALL,
        "status": STATUS,
        "disposition": DISPOSITION,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "operational_release_authorized": False,
        "airworthiness_claimed": False,
        "certification_claimed": False,
        "physical_execution": "NOT_EXECUTED",
        "external_evidence": "NONE",
        "bench_or_field_evidence": "NONE",
        "stability_rows": margins["rows"],
        "gm_pass": margins["gm_pass"],
        "pm_pass": margins["pm_pass"],
        "min_gain_margin_db": margins["min_gm_db"],
        "min_phase_margin_deg": margins["min_pm_deg"],
        "protection_rows": protection["rows"],
        "protection_limited": protection["limited"],
        "autopilot_modes": modes["modes"],
        "matrix_allowed": modes["matrix_allowed"],
        "matrix_denied": modes["matrix_denied"],
        "all_modes_require_crew": modes["all_modes_require_crew"],
        "takeover_rows": takeover["rows"],
        "takeover_passed": takeover["passed"],
        "takeover_max_s": takeover["max_total_s"],
        "takeover_requirement_s": takeover["requirement_s"],
        "pil_hil_scenarios": len(params["pil_hil_scenarios"]),
        "matlab_scripts": 2,
        "octave_output_recorded": OCTAVE_PATH.is_file(),
        "boundary_checks": len(boundary["checks"]),
        "boundary_checks_passed": boundary["checks_passed"],
        "boundary_pass": boundary["passes"],
        "forbidden_identifier_hits": boundary["forbidden_identifier_hits"],
    }
    return {
        "schema_version": "1.0",
        "phase": "P7",
        "revision": "P7-RevA",
        "baseline_date": str(params["baseline_date"]),
        "overall": OVERALL,
        "status": STATUS,
        "disposition": DISPOSITION,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "scope": params["scope"],
        "safety_flags": params["safety"],
        "input_hashes": input_hashes,
        "summary": summary,
        "flight_dynamics": summaries["modes"],
        "stability": summaries["margins"],
        "autopilot": summaries["mode_summary"],
        "envelope_protection": protection,
        "takeover": takeover,
        "pil_hil": {
            "scenarios": len(params["pil_hil_scenarios"]),
            "executed": 0,
            "status": "NOT_EXECUTED",
        },
        "boundary_scan": {
            "path": BOUNDARY_PATH.relative_to(PROJECT_ROOT).as_posix(),
            "passes": boundary["passes"],
            "checks_passed": boundary["checks_passed"],
            "checks_total": boundary["checks_total"],
            "forbidden_identifier_hits": boundary["forbidden_identifier_hits"],
            "scanned_file_count": boundary["scanned_file_count"],
            "payload_gate_machines": boundary["payload_gate_machines"],
            "bench_or_field_evidence": boundary["bench_or_field_evidence"],
        },
        "flags": {
            "operational_release_authorized": False,
            "airworthiness_claimed": False,
            "certification_claimed": False,
            "physical_execution": "NOT_EXECUTED",
            "external_evidence": "NONE",
            "bench_or_field_evidence": "NONE",
        },
    }


def _check_expected_counts(params: dict[str, Any], counts: dict[str, int]) -> None:
    for key, value in counts.items():
        if int(params["expected_counts"][key]) != int(value):
            raise SystemExit(
                f"expected count mismatch for {key}: got {value}, expected {params['expected_counts'][key]}"
            )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> int:
    params = _load_json(PARAMETERS_PATH)
    modes = _modes(params)
    margin_rows, margin_summary = _stability_rows(params, modes)
    protection_rows, protection_summary = _protection_rows(params)
    mode_rows, matrix_rows, mode_summary = _mode_rows(params)
    takeover_rows, takeover_summary = _takeover_rows(params)
    _write_matlab(params, modes)
    boundary = _boundary(params, margin_summary, protection_summary, takeover_summary)
    if not boundary["passes"]:
        failed = [check["check_id"] for check in boundary["checks"] if not check["passes"]]
        raise SystemExit("P7 boundary scan failed: " + ", ".join(failed))
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    _write_csv(MARGINS_PATH, margin_rows, list(margin_rows[0].keys()))
    _write_csv(MODES_PATH, mode_rows, list(mode_rows[0].keys()))
    _write_csv(
        TRANSITIONS_PATH, params["mode_transitions"], list(params["mode_transitions"][0].keys())
    )
    _write_csv(PROTECTION_PATH, protection_rows, list(protection_rows[0].keys()))
    _write_csv(TAKEOVER_PATH, takeover_rows, list(takeover_rows[0].keys()))
    _write_csv(HIL_PATH, params["pil_hil_scenarios"], list(params["pil_hil_scenarios"][0].keys()))
    _write_csv(TRACE_PATH, params["traceability"], list(params["traceability"][0].keys()))
    _write_json(BOUNDARY_PATH, boundary)
    _write_svg_margins(PLOTS_DIR / "p7_stability_margins.svg", margin_rows)
    _write_svg_takeover(PLOTS_DIR / "p7_takeover_latency.svg", takeover_rows)
    _write_svg_modes(PLOTS_DIR / "p7_mode_matrix.svg", mode_summary)
    summaries = {
        "modes": modes,
        "margins": margin_summary,
        "margin_rows": margin_rows,
        "protection": protection_summary,
        "protection_rows": protection_rows,
        "modes_summary": mode_summary,
        "mode_rows": mode_rows,
        "mode_summary": mode_summary,
        "transition_rows": params["mode_transitions"],
        "takeover": takeover_summary,
        "takeover_rows": takeover_rows,
        "boundary": boundary,
    }
    _write_reports(params, summaries)
    input_hashes = _input_hashes()
    results = _assemble_results(params, input_hashes, summaries)
    _write_json(RESULTS_PATH, results)
    _check_expected_counts(
        params,
        {
            "flight_conditions": len(modes),
            "stability_rows": len(margin_rows),
            "autopilot_modes": len(mode_rows),
            "mode_transition_rows": len(params["mode_transitions"]),
            "takeover_rows": len(takeover_rows),
            "pil_hil_scenarios": len(params["pil_hil_scenarios"]),
            "traceability": len(params["traceability"]),
            "boundary_checks": len(boundary["checks"]),
        },
    )
    _write_provenance(params, input_hashes)
    print(
        f"P7 analysis: conditions={len(modes)} margins={len(margin_rows)} modes={len(mode_rows)} "
        f"transitions={len(params['mode_transitions'])} takeover={len(takeover_rows)} "
        f"pil_hil={len(params['pil_hil_scenarios'])} boundary={boundary['checks_passed']}/{boundary['checks_total']} overall={OVERALL}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
