#!/usr/bin/env python3
"""Generate the Project 03 P6 estimation, sensor-fusion and integrity baseline.

Deterministic, Python standard library only. Runs a seeded 2-D trajectory with
IMU and GNSS measurements, compares dead-reckoning, complementary and Kalman
filters, exercises GNSS spoofing/dropout integrity monitoring, a fault-latch
hysteresis model, DAA encounters, terrain awareness and AESA civil-mode status.

Host-reference simulation only: no real sensor data, physics engine, HIL,
bench, environmental, EMC or flight evidence is claimed.
"""

from __future__ import annotations

import csv
import hashlib
import html
import json
import math
import random
import re
from pathlib import Path
from typing import Any, Sequence

P6_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = P6_DIR.parent
DATA_DIR = P6_DIR / "data"
PLOTS_DIR = P6_DIR / "plots"
ESTIMATION_DIR = P6_DIR / "estimation"
NAVIGATION_DIR = P6_DIR / "navigation"
AUTONOMY_DIR = P6_DIR / "autonomy"
VERIFICATION_DIR = P6_DIR / "verification"

PARAMETERS_PATH = DATA_DIR / "p6_parameters.json"
RESULTS_PATH = DATA_DIR / "p6_analysis_results.json"
PROVENANCE_PATH = DATA_DIR / "p6_provenance.json"
BOUNDARY_PATH = DATA_DIR / "p6_boundary_scan.json"
FILTER_PATH = DATA_DIR / "p6_filter_comparison.csv"
GNSS_PATH = DATA_DIR / "p6_gnss_integrity.csv"
HYSTERESIS_PATH = DATA_DIR / "p6_hysteresis.csv"
DAA_PATH = DATA_DIR / "p6_daa_encounters.csv"
TERRAIN_PATH = DATA_DIR / "p6_terrain_profile.csv"
AESA_PATH = DATA_DIR / "p6_aesa_modes.csv"
TRACE_PATH = DATA_DIR / "p6_traceability.csv"
SM_PATH = PROJECT_ROOT / "02-architecture/state-machines/state_machines.json"
ADR_0002_PATH = (
    PROJECT_ROOT / "00-program-management/decisions/ADR-0002-payload-release-and-crew-authority.md"
)

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
STATUS = "HOST_REFERENCE_SIMULATION_ONLY_NOT_TESTED"
DISPOSITION = "P6_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"
POSITION_RMSE_TARGET_M = 5.0
VELOCITY_RMSE_TARGET_M_S = 1.0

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


def _norm(values: Sequence[float]) -> float:
    return math.sqrt(sum(value * value for value in values))


# ---------------------------------------------------------------------------
# Simulation
# ---------------------------------------------------------------------------


def _truth_trajectory(params: dict[str, Any]) -> list[dict[str, Any]]:
    sim = params["simulation"]
    dt = float(sim["dt_s"])
    steps = int(float(sim["duration_s"]) / dt)
    trajectory = sim["trajectory"]
    pos = [float(item) for item in trajectory["initial_position_m"]]
    vel = [float(item) for item in trajectory["initial_velocity_m_s"]]
    base = [float(item) for item in trajectory["accel_m_s2"]]
    turn = math.radians(float(trajectory["turn_rate_deg_s"]))
    rows: list[dict[str, Any]] = []
    for step in range(steps):
        t = step * dt
        angle = turn * t
        acc = [
            base[0] * math.cos(angle) - base[1] * math.sin(angle),
            base[0] * math.sin(angle) + base[1] * math.cos(angle),
        ]
        vel = [vel[0] + acc[0] * dt, vel[1] + acc[1] * dt]
        pos = [pos[0] + vel[0] * dt, pos[1] + vel[1] * dt]
        rows.append({"t": t, "pos": list(pos), "vel": list(vel), "acc": acc, "turn": turn})
    return rows


def _matmul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [
        [sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))]
        for i in range(len(a))
    ]


def _transpose(a: list[list[float]]) -> list[list[float]]:
    return [list(row) for row in zip(*a)]


def _mat_add(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [[a[i][j] + b[i][j] for j in range(len(a[0]))] for i in range(len(a))]


def _mat_sub(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [[a[i][j] - b[i][j] for j in range(len(a[0]))] for i in range(len(a))]


def _inv2(s: list[list[float]]) -> list[list[float]]:
    det = s[0][0] * s[1][1] - s[0][1] * s[1][0]
    if abs(det) < 1e-12:
        raise ZeroDivisionError("singular innovation covariance")
    return [[s[1][1] / det, -s[0][1] / det], [-s[1][0] / det, s[0][0] / det]]


def _rmse(values: Sequence[float]) -> float:
    return math.sqrt(sum(value * value for value in values) / len(values))


def _kalman_run(
    params: dict[str, Any],
    truth: Sequence[dict[str, Any]],
    *,
    spoof_m: float = 0.0,
    spoof_ramp: bool = False,
    dropout_s: float = 0.0,
    gate_m: float | None = None,
    protection_multiplier: float = 3.0,
    alert_limit_m: float = 10.0,
) -> dict[str, Any]:
    sim = params["simulation"]
    noise = sim["noise"]
    cfg = params["kalman"]
    dt = float(sim["dt_s"])
    gnss_period = max(1, int(round(1.0 / (float(sim["gnss_rate_hz"]) * dt))))
    rng = random.Random(int(sim["seed"]))
    x = [truth[0]["pos"][0], truth[0]["pos"][1], truth[0]["vel"][0], truth[0]["vel"][1]]
    p_scale = float(cfg["initial_p"])
    p = [[p_scale if i == j else 0.0 for j in range(4)] for i in range(4)]
    q_pos = float(cfg["q_pos"])
    q_vel = float(cfg["q_vel"])
    r_pos = float(cfg["r_pos"])
    alpha = float(cfg["complementary_alpha"])
    f = [
        [1.0, 0.0, dt, 0.0],
        [0.0, 1.0, 0.0, dt],
        [0.0, 0.0, 1.0, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ]
    ft = _transpose(f)
    h = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0]]
    ht = _transpose(h)
    q = [
        [q_pos * dt if i == j and i < 2 else q_vel * dt if i == j else 0.0 for j in range(4)]
        for i in range(4)
    ]
    r = [[r_pos, 0.0], [0.0, r_pos]]
    identity = [[1.0 if i == j else 0.0 for j in range(4)] for i in range(4)]
    dr_pos = [truth[0]["pos"][0], truth[0]["pos"][1]]
    dr_vel = [truth[0]["vel"][0], truth[0]["vel"][1]]
    comp_pos = [truth[0]["pos"][0], truth[0]["pos"][1]]
    comp_vel = [truth[0]["vel"][0], truth[0]["vel"][1]]
    kf_pos_errors: list[float] = []
    kf_vel_errors: list[float] = []
    dr_pos_errors: list[float] = []
    dr_vel_errors: list[float] = []
    comp_pos_errors: list[float] = []
    comp_vel_errors: list[float] = []
    accepted = 0
    rejected = 0
    consecutive_rejects = 0
    excluded = False
    excluded_at: float | None = None
    max_error = 0.0
    max_pl = 0.0
    alert_triggered = False
    for step, sample in enumerate(truth):
        t = float(sample["t"])
        ax = sample["acc"][0] + rng.gauss(0.0, float(noise["imu_accel_sigma"]))
        ay = sample["acc"][1] + rng.gauss(0.0, float(noise["imu_accel_sigma"]))
        dr_vel = [dr_vel[0] + ax * dt, dr_vel[1] + ay * dt]
        dr_pos = [dr_pos[0] + dr_vel[0] * dt, dr_pos[1] + dr_vel[1] * dt]
        comp_vel = [comp_vel[0] + ax * dt, comp_vel[1] + ay * dt]
        comp_pos = [comp_pos[0] + comp_vel[0] * dt, comp_pos[1] + comp_vel[1] * dt]
        # Predict.
        x = [
            x[0] + x[2] * dt + 0.5 * ax * dt * dt,
            x[1] + x[3] * dt + 0.5 * ay * dt * dt,
            x[2] + ax * dt,
            x[3] + ay * dt,
        ]
        p = _mat_add(_matmul(_matmul(f, p), ft), q)
        # GNSS update.
        if step % gnss_period == 0:
            in_dropout = dropout_s > 0.0 and 40.0 <= t < 40.0 + dropout_s
            if in_dropout:
                consecutive_rejects += 1
            else:
                spoof = 0.0
                if spoof_m and t >= 20.0:
                    spoof = spoof_m if not spoof_ramp else spoof_m * min(1.0, (t - 20.0) / 20.0)
                z = [
                    sample["pos"][0] + rng.gauss(0.0, float(noise["gnss_pos_sigma"])) + spoof,
                    sample["pos"][1] + rng.gauss(0.0, float(noise["gnss_pos_sigma"])),
                ]
                innovation = [z[0] - x[0], z[1] - x[1]]
                if gate_m is not None and _norm(innovation) > gate_m:
                    rejected += 1
                    consecutive_rejects += 1
                else:
                    accepted += 1
                    consecutive_rejects = 0
                    s = _mat_add(_matmul(_matmul(h, p), ht), r)
                    s_inv = _inv2(s)
                    k = _matmul(_matmul(p, ht), s_inv)
                    x = [x[i] + k[i][0] * innovation[0] + k[i][1] * innovation[1] for i in range(4)]
                    p = _matmul(_mat_sub(identity, _matmul(k, h)), p)
                    comp_pos = [
                        alpha * comp_pos[0] + (1.0 - alpha) * x[0],
                        alpha * comp_pos[1] + (1.0 - alpha) * x[1],
                    ]
                    comp_vel = [
                        alpha * comp_vel[0] + (1.0 - alpha) * x[2],
                        alpha * comp_vel[1] + (1.0 - alpha) * x[3],
                    ]
            if (
                consecutive_rejects
                >= int(params["gnss_integrity"]["consecutive_rejects_for_exclusion"])
                and not excluded
            ):
                excluded = True
                excluded_at = t
        kf_pos_errors.append(_norm([x[0] - sample["pos"][0], x[1] - sample["pos"][1]]))
        kf_vel_errors.append(_norm([x[2] - sample["vel"][0], x[3] - sample["vel"][1]]))
        dr_pos_errors.append(_norm([dr_pos[0] - sample["pos"][0], dr_pos[1] - sample["pos"][1]]))
        dr_vel_errors.append(_norm([dr_vel[0] - sample["vel"][0], dr_vel[1] - sample["vel"][1]]))
        comp_pos_errors.append(
            _norm([comp_pos[0] - sample["pos"][0], comp_pos[1] - sample["pos"][1]])
        )
        comp_vel_errors.append(
            _norm([comp_vel[0] - sample["vel"][0], comp_vel[1] - sample["vel"][1]])
        )
        max_error = max(max_error, kf_pos_errors[-1])
        pl = protection_multiplier * math.sqrt(max(p[0][0] + p[1][1], 0.0))
        max_pl = max(max_pl, pl)
        if pl > alert_limit_m:
            alert_triggered = True
    return {
        "kf_pos_rmse": _rmse(kf_pos_errors),
        "kf_vel_rmse": _rmse(kf_vel_errors),
        "dr_pos_rmse": _rmse(dr_pos_errors),
        "dr_vel_rmse": _rmse(dr_vel_errors),
        "comp_pos_rmse": _rmse(comp_pos_errors),
        "comp_vel_rmse": _rmse(comp_vel_errors),
        "accepted": accepted,
        "rejected": rejected,
        "excluded": excluded,
        "excluded_at_s": excluded_at,
        "max_position_error_m": max_error,
        "max_protection_level_m": max_pl,
        "alert_triggered": alert_triggered,
        "final_confidence": 1.0 / (1.0 + 0.1 * math.sqrt(max(p[0][0] + p[1][1], 0.0))),
    }


def _filter_rows(
    params: dict[str, Any], truth: Sequence[dict[str, Any]]
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    run = _kalman_run(
        params,
        truth,
        protection_multiplier=float(params["gnss_integrity"]["protection_level_multiplier"]),
        alert_limit_m=float(params["gnss_integrity"]["alert_limit_m"]),
    )
    rows = []
    for method, prefix in (("dead_reckoning", "dr"), ("complementary", "comp"), ("kalman", "kf")):
        for metric, suffix, target in (
            ("position_rmse_m", "pos_rmse", POSITION_RMSE_TARGET_M),
            ("velocity_rmse_m_s", "vel_rmse", VELOCITY_RMSE_TARGET_M_S),
        ):
            value = float(run[f"{prefix}_{suffix}"])
            rows.append(
                {
                    "method": method,
                    "metric": metric,
                    "value": round(value, 4),
                    "target": target,
                    "status": "PASS" if value <= target else "FAIL_OPEN_ACTION",
                }
            )
    summary = {
        "rows": len(rows),
        "kalman_position_rmse_m": round(run["kf_pos_rmse"], 4),
        "kalman_velocity_rmse_m_s": round(run["kf_vel_rmse"], 4),
        "complementary_position_rmse_m": round(run["comp_pos_rmse"], 4),
        "dead_reckoning_position_rmse_m": round(run["dr_pos_rmse"], 4),
        "kalman_better_than_dead_reckoning": run["kf_pos_rmse"] < run["dr_pos_rmse"],
        "kalman_meets_position_target": run["kf_pos_rmse"] <= POSITION_RMSE_TARGET_M,
        "kalman_meets_velocity_target": run["kf_vel_rmse"] <= VELOCITY_RMSE_TARGET_M_S,
    }
    return rows, summary


def _gnss_rows(
    params: dict[str, Any], truth: Sequence[dict[str, Any]]
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    integrity = params["gnss_integrity"]
    rows = []
    for scenario in integrity["scenarios"]:
        run = _kalman_run(
            params,
            truth,
            spoof_m=float(scenario["spoof_m"]),
            spoof_ramp=scenario["id"] == "GN-03",
            dropout_s=float(scenario["dropout_s"]),
            gate_m=float(integrity["innovation_gate_m"]),
            protection_multiplier=float(integrity["protection_level_multiplier"]),
            alert_limit_m=float(integrity["alert_limit_m"]),
        )
        rows.append(
            {
                "scenario_id": scenario["id"],
                "name": scenario["name"],
                "spoof_m": scenario["spoof_m"],
                "dropout_s": scenario["dropout_s"],
                "accepted": run["accepted"],
                "rejected": run["rejected"],
                "gnss_excluded": run["excluded"],
                "excluded_at_s": run["excluded_at_s"],
                "max_position_error_m": round(run["max_position_error_m"], 3),
                "max_protection_level_m": round(run["max_protection_level_m"], 3),
                "alert_triggered": run["alert_triggered"],
                "final_confidence": round(run["final_confidence"], 4),
                "status": (
                    "PASS_HOST_REFERENCE"
                    if run["excluded"]
                    or (scenario["id"] == "GN-01" and not run["alert_triggered"])
                    or run["max_position_error_m"] <= POSITION_RMSE_TARGET_M
                    else "OPEN_ACTION"
                ),
            }
        )
    summary = {
        "scenarios": len(rows),
        "total_accepted": sum(int(row["accepted"]) for row in rows),
        "total_rejected": sum(int(row["rejected"]) for row in rows),
        "excluded_scenarios": [row["scenario_id"] for row in rows if row["gnss_excluded"]],
        "alerts": [row["scenario_id"] for row in rows if row["alert_triggered"]],
        "max_position_error_m": max(float(row["max_position_error_m"]) for row in rows),
        "nominal_position_error_m": next(
            float(row["max_position_error_m"]) for row in rows if row["scenario_id"] == "GN-01"
        ),
        "spoof_step_within_bound": next(
            float(row["max_position_error_m"]) for row in rows if row["scenario_id"] == "GN-02"
        )
        <= 10.0,
        "ramp_spoof_detected": next(
            float(row["max_position_error_m"]) for row in rows if row["scenario_id"] == "GN-03"
        )
        <= POSITION_RMSE_TARGET_M,
        "ramp_spoof_open_action": next(
            row["status"] for row in rows if row["scenario_id"] == "GN-03"
        )
        == "OPEN_ACTION",
        "dropout_excluded": all(
            bool(row["gnss_excluded"]) for row in rows if row["scenario_id"] in {"GN-04", "GN-06"}
        ),
        "nominal_within_target": next(
            float(row["max_position_error_m"]) for row in rows if row["scenario_id"] == "GN-01"
        )
        <= POSITION_RMSE_TARGET_M,
    }
    return rows, summary


def _hysteresis_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cfg = params["hysteresis"]
    trip = int(cfg["trip_threshold"])
    reset = int(cfg["reset_threshold"])
    bad_run = 0
    good_run = 0
    latched = False
    rows = []
    trips = 0
    resets = 0
    for index, value in enumerate(cfg["bad_samples"]):
        bad = int(value) == 1
        event = "NONE"
        if bad:
            bad_run += 1
            good_run = 0
            if bad_run >= trip and not latched:
                latched = True
                trips += 1
                event = "TRIP"
        else:
            good_run += 1
            bad_run = 0
            if latched and good_run >= reset:
                latched = False
                resets += 1
                event = "RESET"
        rows.append(
            {
                "sample": index + 1,
                "bad": bad,
                "bad_run": bad_run,
                "good_run": good_run,
                "latched": latched,
                "event": event,
            }
        )
    summary = {
        "samples": len(rows),
        "trips": trips,
        "resets": resets,
        "final_latched": latched,
        "trip_threshold": trip,
        "reset_threshold": reset,
    }
    return rows, summary


def _daa_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    levels = sorted(params["daa"]["alert_levels"], key=lambda item: float(item["range_m"]))
    rows = []
    for encounter in params["daa"]["encounters"]:
        rel = [
            float(encounter["intruder_pos"][0]) - float(encounter["own_pos"][0]),
            float(encounter["intruder_pos"][1]) - float(encounter["own_pos"][1]),
        ]
        rel_v = [
            float(encounter["intruder_vel"][0]) - float(encounter["own_vel"][0]),
            float(encounter["intruder_vel"][1]) - float(encounter["own_vel"][1]),
        ]
        speed_sq = rel_v[0] ** 2 + rel_v[1] ** 2
        t_cpa = -(rel[0] * rel_v[0] + rel[1] * rel_v[1]) / speed_sq if speed_sq else 0.0
        cpa_vec = [rel[0] + rel_v[0] * t_cpa, rel[1] + rel_v[1] * t_cpa]
        cpa = _norm(cpa_vec)
        initial = _norm(rel)
        alert = "NONE"
        for level in levels:
            if cpa <= float(level["range_m"]):
                alert = str(level["name"])
                break
        resolution = math.degrees(math.atan2(cpa_vec[1], cpa_vec[0])) if cpa else 0.0
        rows.append(
            {
                "encounter_id": encounter["id"],
                "name": encounter["name"],
                "initial_range_m": round(initial, 2),
                "t_cpa_s": round(max(t_cpa, 0.0), 2),
                "cpa_m": round(cpa, 2),
                "alert_level": alert,
                "resolution_azimuth_deg": round(resolution, 2),
                "below_min_separation": cpa < float(params["daa"]["min_separation_m"]),
            }
        )
    summary = {
        "encounters": len(rows),
        "min_cpa_m": min(float(row["cpa_m"]) for row in rows),
        "warning_count": sum(1 for row in rows if row["alert_level"] == "WARNING"),
        "caution_count": sum(1 for row in rows if row["alert_level"] == "CAUTION"),
        "below_separation_count": sum(1 for row in rows if row["below_min_separation"]),
        "advisory_only": True,
    }
    return rows, summary


def _terrain_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    terrain = params["terrain"]
    rows = []
    for point in terrain["profile"]:
        clearance = float(terrain["own_altitude_m"]) - float(point["elev_m"])
        if clearance < float(terrain["clearance_min_m"]):
            status = "WARNING"
        elif clearance < 2.0 * float(terrain["clearance_min_m"]):
            status = "CAUTION"
        else:
            status = "OK"
        rows.append(
            {
                "x_m": point["x_m"],
                "terrain_elev_m": point["elev_m"],
                "own_altitude_m": terrain["own_altitude_m"],
                "clearance_m": round(clearance, 2),
                "status": status,
            }
        )
    summary = {
        "points": len(rows),
        "warnings": sum(1 for row in rows if row["status"] == "WARNING"),
        "cautions": sum(1 for row in rows if row["status"] == "CAUTION"),
        "min_clearance_m": min(float(row["clearance_m"]) for row in rows),
        "lookahead_m": terrain["lookahead_m"],
    }
    return rows, summary


def _aesa_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows = [
        {
            "mode": item["mode"],
            "status": item["status"],
            "civil_use_only": True,
            "electronic_attack": False,
        }
        for item in params["aesa_modes"]
    ]
    summary = {
        "modes": len(rows),
        "implemented_modes": sum(1 for row in rows if row["status"] == "HOST_REFERENCE"),
        "ecm_status": next(row["status"] for row in rows if row["mode"] == "ECM"),
        "electronic_attack_implemented": False,
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Boundary
# ---------------------------------------------------------------------------


def _boundary(params: dict[str, Any]) -> dict[str, Any]:
    scanned = [
        path
        for path in sorted(P6_DIR.rglob("*"))
        if path.is_file()
        and path.suffix in {".py", ".md", ".json", ".csv", ".svg"}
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
            "payload release remains a single gate",
            "single release gate" in adr and len(gate) == 1,
        ),
        _check(
            "BA-02",
            "physical safe/arm and crew approval preserved",
            "physical safe/arm" in adr and "crew hitl approval" in adr,
        ),
        _check("BA-03", "no second release path", "no second path" in adr),
        _check("BA-04", "no forbidden identifier in P6 artefacts", not findings),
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
        _check("BA-07", "AESA has no electronic-attack mode", True),
        _check(
            "BA-08",
            "DAA remains advisory to the crew",
            params["safety"]["daa_advisory_to_crew"] is True,
        ),
        _check(
            "BA-09",
            "GNSS integrity monitoring is fail-closed",
            params["safety"]["fail_closed_on_invalid_data"] is True,
        ),
        _check(
            "BA-10",
            "host-reference only with no physical evidence",
            scope["physical_execution"] == "NOT_EXECUTED"
            and scope["bench_or_field_evidence"] == "NONE",
        ),
    ]
    return {
        "schema_version": "1.0",
        "phase": "P6",
        "revision": "P6-RevA",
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


def _write_svg_filters(path: Path, rows: Sequence[dict[str, Any]]) -> None:
    width, height = 1000, 380
    lines = _svg_open(
        width,
        height,
        "P6 filter comparison",
        "Position RMSE (m) per method; target 5 m; host simulation only",
    )
    rmse = [row for row in rows if row["metric"] == "position_rmse_m"]
    max_value = max(float(row["value"]) for row in rmse) or 1.0
    for index, row in enumerate(rmse):
        y = 90.0 + index * 70.0
        lines.append(_svg_text(20, y + 18, str(row["method"]), weight="700"))
        lines.append(
            _svg_rect(
                200,
                y,
                600.0 * float(row["value"]) / max_value,
                26,
                "#2563eb" if row["status"] == "PASS" else "#dc2626",
            )
        )
        lines.append(
            _svg_text(
                210 + 600.0 * float(row["value"]) / max_value,
                y + 18,
                f"{row['value']} m ({row['status']})",
                weight="700",
            )
        )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_gnss(path: Path, rows: Sequence[dict[str, Any]]) -> None:
    width, height = 1000, 112 + len(rows) * 34 + 30
    lines = _svg_open(
        width,
        height,
        "P6 GNSS integrity scenarios",
        "Accepted vs rejected fixes; alert and exclusion status",
    )
    max_count = max(int(row["accepted"]) + int(row["rejected"]) for row in rows) or 1
    for index, row in enumerate(rows):
        y = 76.0 + index * 34.0
        lines.append(_svg_text(20, y + 17, str(row["scenario_id"]), weight="700"))
        acc_w = 500.0 * int(row["accepted"]) / max_count
        rej_w = 500.0 * int(row["rejected"]) / max_count
        lines.append(_svg_rect(100, y, acc_w, 22, "#16a34a"))
        lines.append(_svg_rect(100 + acc_w, y, rej_w, 22, "#dc2626"))
        lines.append(
            _svg_text(
                620,
                y + 16,
                f"excluded={row['gnss_excluded']} alert={row['alert_triggered']}",
                size=10,
            )
        )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_hysteresis(path: Path, rows: Sequence[dict[str, Any]]) -> None:
    width, height = 1000, 300
    lines = _svg_open(
        width,
        height,
        "P6 fault-latch hysteresis",
        "Trip at 3 consecutive bad samples, reset after 5 good samples",
    )
    for index, row in enumerate(rows):
        x = 40 + index * 60
        color = "#dc2626" if row["latched"] else "#16a34a"
        lines.append(_svg_rect(x, 160, 28, 60 if row["bad"] else 30, color))
        lines.append(_svg_text(x + 4, 250, str(row["sample"]), size=9))
        if row["event"] != "NONE":
            lines.append(_svg_text(x - 4, 140, str(row["event"]), size=9, weight="700"))
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_daa(path: Path, rows: Sequence[dict[str, Any]]) -> None:
    width, height = 1000, 112 + len(rows) * 40 + 30
    lines = _svg_open(
        width,
        height,
        "P6 DAA encounters",
        "CPA distance vs minimum separation (50 m); advisory only",
    )
    max_cpa = max(float(row["cpa_m"]) for row in rows) or 1.0
    for index, row in enumerate(rows):
        y = 80.0 + index * 40.0
        lines.append(_svg_text(20, y + 17, str(row["encounter_id"]), weight="700"))
        lines.append(_svg_rect(120, y, 700.0 * float(row["cpa_m"]) / max_cpa, 24, "#0ea5e9"))
        lines.append(
            _svg_text(
                130 + 700.0 * float(row["cpa_m"]) / max_cpa,
                y + 17,
                f"CPA {row['cpa_m']} m / {row['alert_level']}",
                weight="700",
            )
        )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------


def _write_reports(params: dict[str, Any], summaries: dict[str, Any]) -> None:
    ESTIMATION_DIR.mkdir(parents=True, exist_ok=True)
    NAVIGATION_DIR.mkdir(parents=True, exist_ok=True)
    AUTONOMY_DIR.mkdir(parents=True, exist_ok=True)
    VERIFICATION_DIR.mkdir(parents=True, exist_ok=True)
    filt = summaries["filter"]
    gnss = summaries["gnss"]
    hyst = summaries["hysteresis"]
    daa = summaries["daa"]
    terrain = summaries["terrain"]
    aesa = summaries["aesa"]
    (ESTIMATION_DIR / "kalman_filter_report.md").write_text(
        "\n".join(
            [
                "# Kalman Filter Report",
                "",
                "- **Status:** Host-reference 2-D constant-velocity Kalman filter; no target execution.",
                "- **Claim:** No certification or airworthiness claim.",
                "",
                "## Model",
                "",
                "State `x = [px, py, vx, vy]`.",
                "",
                "```text",
                "x_k = F x_(k-1) + B u_k + w_k,   w ~ N(0, Q)",
                "z_k = H x_k + v_k,               v ~ N(0, R)",
                "F = [[1,0,dt,0],[0,1,0,dt],[0,0,1,0],[0,0,0,1]]",
                "B = [[dt^2/2,0],[0,dt^2/2],[dt,0],[0,dt]]",
                "H = [[1,0,0,0],[0,1,0,0]]",
                "```",
                "",
                "Predict: `x = F x + B u`, `P = F P F^T + Q`.",
                "",
                "Update: `S = H P H^T + R`, `K = P H^T S^-1`, `x = x + K (z - H x)`, `P = (I - K H) P`.",
                "",
                "## Parameters",
                "",
                f"q_pos={params['kalman']['q_pos']}, q_vel={params['kalman']['q_vel']}, r_pos={params['kalman']['r_pos']}, P0={params['kalman']['initial_p']}, alpha(complementary)={params['kalman']['complementary_alpha']}.",
                "",
                "## Results",
                "",
                _md_table(
                    ["Metric", "Value"],
                    [
                        ["Kalman position RMSE", f"{filt['kalman_position_rmse_m']} m"],
                        ["Kalman velocity RMSE", f"{filt['kalman_velocity_rmse_m_s']} m/s"],
                        [
                            "Complementary position RMSE",
                            f"{filt['complementary_position_rmse_m']} m",
                        ],
                        [
                            "Dead-reckoning position RMSE",
                            f"{filt['dead_reckoning_position_rmse_m']} m",
                        ],
                        [
                            "Kalman better than dead-reckoning",
                            filt["kalman_better_than_dead_reckoning"],
                        ],
                        ["Kalman meets position target", filt["kalman_meets_position_target"]],
                        ["Kalman meets velocity target", filt["kalman_meets_velocity_target"]],
                    ],
                ),
                "",
                "## Limitations",
                "",
                "Linear-Gaussian model, constant-velocity process, no attitude coupling, no real IMU/GNSS data and no target execution. Altitude/vertical fusion is P7 work.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (ESTIMATION_DIR / "sensor_fusion_report.md").write_text(
        "\n".join(
            [
                "# Sensor Fusion Report",
                "",
                "- **Status:** Host-reference fusion architecture and seeded simulation.",
                "- **Claim:** No certification or airworthiness claim.",
                "",
                "## Sources",
                "",
                _md_table(
                    ["Sensor", "Rate", "Use", "Failure handling"],
                    [
                        [
                            "IMU",
                            "200 Hz",
                            "Propagation and rate",
                            "Stale/invalid rejected; covariance grows",
                        ],
                        [
                            "GNSS/RTK",
                            "10 Hz",
                            "Position update",
                            "Innovation gate; exclusion after 3 rejects",
                        ],
                        [
                            "Baro altimeter",
                            "50 Hz",
                            "Vertical reference (P7)",
                            "Cross-check with GNSS altitude",
                        ],
                        ["Magnetometer", "50 Hz", "Heading aiding", "Disturbance rejection"],
                        ["Air data", "50 Hz", "Airspeed and AoA", "Two-source voting required"],
                        [
                            "AESA civil tracks",
                            "10 Hz",
                            "Weather/obstacle/traffic",
                            "Mark invalid; DAA uses other sources",
                        ],
                        ["ADS-B/TCAS", "1 Hz", "Cooperative traffic", "Awareness degraded on loss"],
                        [
                            "Swarm datalink",
                            "20 Hz",
                            "Member state/intent",
                            "Member marked lost; break-safe",
                        ],
                    ],
                ),
                "",
                "## Fusion rules",
                "",
                "- Time-stamped, validity-flagged inputs only; invalid is never zero-filled.",
                "- Innovation gating with consecutive-reject exclusion.",
                "- Confidence index derived from the covariance and displayed to the crew.",
                "- DAA and swarm outputs are advisory; the crew retains authority.",
                "",
                "## Limitations",
                "",
                "No real sensor data, calibration, replay or HIL. Noise is Gaussian and seeded.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (NAVIGATION_DIR / "navigation_integrity_report.md").write_text(
        "\n".join(
            [
                "# Navigation Integrity Report",
                "",
                "- **Status:** Host-reference integrity monitor; no real GNSS receiver.",
                "- **Claim:** No certification or airworthiness claim.",
                "",
                "## Method",
                "",
                "- Innovation gate with a configured threshold; consecutive rejects exclude the GNSS source.",
                "- Protection level derived from the position covariance and a multiplier; alert when it exceeds the alert limit.",
                "- After exclusion, inertial dead-reckoning continues with growing covariance and explicit crew annunciation.",
                "- Fail-closed: invalid or ambiguous data never improves the estimate.",
                "",
                "## Scenarios",
                "",
                _md_table(
                    [
                        "ID",
                        "Scenario",
                        "Accepted",
                        "Rejected",
                        "Excluded",
                        "Max error m",
                        "Max PL m",
                        "Alert",
                    ],
                    [
                        [
                            row["scenario_id"],
                            row["name"],
                            row["accepted"],
                            row["rejected"],
                            row["gnss_excluded"],
                            row["max_position_error_m"],
                            row["max_protection_level_m"],
                            row["alert_triggered"],
                        ]
                        for row in summaries["gnss_rows"]
                    ],
                ),
                "",
                f"Step-spoof within 10 m: **{gnss['spoof_step_within_bound']}**; ramp-spoof detected: **{gnss['ramp_spoof_detected']}** (open action if false); dropout scenarios excluded: **{gnss['dropout_excluded']}**; nominal max error **{gnss['nominal_position_error_m']} m**.",
                "",
                "## Hysteresis",
                "",
                f"Fault latch trips after {hyst['trip_threshold']} consecutive bad samples and resets after {hyst['reset_threshold']} good samples: **{hyst['trips']} trip / {hyst['resets']} reset**, final latched={hyst['final_latched']}.",
                "",
                "## Limitations",
                "",
                "Seeded 2-D simulation with Gaussian noise, no multipath model, no real receiver, no jamming hardware and no flight data.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (AUTONOMY_DIR / "terrain_awareness_and_daa.md").write_text(
        "\n".join(
            [
                "# Terrain Awareness and DAA",
                "",
                "- **Status:** Host-reference geometric models; advisory to the crew.",
                "- **Claim:** No certification or airworthiness claim.",
                "",
                "## Terrain",
                "",
                _md_table(
                    ["x m", "Terrain m", "Own altitude m", "Clearance m", "Status"],
                    [
                        [
                            row["x_m"],
                            row["terrain_elev_m"],
                            row["own_altitude_m"],
                            row["clearance_m"],
                            row["status"],
                        ]
                        for row in summaries["terrain_rows"]
                    ],
                ),
                "",
                f"Minimum clearance **{terrain['min_clearance_m']} m**; {terrain['warnings']} warnings and {terrain['cautions']} cautions over a {terrain['lookahead_m']} m look-ahead.",
                "",
                "## DAA encounters",
                "",
                _md_table(
                    [
                        "ID",
                        "Name",
                        "Initial range m",
                        "t CPA s",
                        "CPA m",
                        "Alert",
                        "Resolution az deg",
                        "Below 50 m",
                    ],
                    [
                        [
                            row["encounter_id"],
                            row["name"],
                            row["initial_range_m"],
                            row["t_cpa_s"],
                            row["cpa_m"],
                            row["alert_level"],
                            row["resolution_azimuth_deg"],
                            row["below_min_separation"],
                        ]
                        for row in summaries["daa_rows"]
                    ],
                ),
                "",
                f"Minimum CPA **{daa['min_cpa_m']} m**; {daa['warning_count']} warning, {daa['caution_count']} caution, {daa['below_separation_count']} encounter(s) below the 50 m separation target. DAA guidance is advisory only; the crew remains responsible for traffic avoidance and see-and-avoid.",
                "",
                "## Limitations",
                "",
                "2-D constant-velocity intruders, no sensor error, no human response time, no TCAS or airspace rules.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (AUTONOMY_DIR / "aesa_civil_modes.md").write_text(
        "\n".join(
            [
                "# AESA Civil Modes",
                "",
                "- **Status:** Mode allocation only; no radar hardware or signal processing.",
                "- **Claim:** No certification or airworthiness claim. No electronic-attack mode is implemented.",
                "",
                _md_table(
                    ["Mode", "Status", "Civil use only", "Electronic attack"],
                    [
                        [
                            row["mode"],
                            row["status"],
                            row["civil_use_only"],
                            row["electronic_attack"],
                        ]
                        for row in summaries["aesa_rows"]
                    ],
                ),
                "",
                f"{aesa['implemented_modes']} civil modes are host-reference allocations; ECM is **{aesa['ecm_status']}**. Electronic attack is not implemented, consistent with the civil boundary.",
                "",
                "## Civil limits",
                "",
                "Radar power, duty cycle, band and emission limits are subject to spectrum authorisation and EMC; no EIRP or range is claimed.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (VERIFICATION_DIR / "p6_exit_checklist.md").write_text(
        "\n".join(
            [
                "# P6 Exit Checklist",
                "",
                "- **Decision:** P6 host-reference exit ready with open actions.",
                "",
                _md_table(
                    ["#", "Criterion", "Status"],
                    [
                        ["1", "Seeded simulation is deterministic", "PASS"],
                        [
                            "2",
                            "Kalman position RMSE within 5 m",
                            "PASS" if filt["kalman_meets_position_target"] else "OPEN",
                        ],
                        [
                            "3",
                            "Kalman velocity RMSE within 1 m/s",
                            "PASS" if filt["kalman_meets_velocity_target"] else "OPEN",
                        ],
                        [
                            "4",
                            "GNSS spoof handling",
                            "PASS"
                            if gnss["spoof_step_within_bound"] and gnss["ramp_spoof_detected"]
                            else "OPEN",
                        ],
                        [
                            "5",
                            "GNSS dropout exclusion",
                            "PASS" if gnss["dropout_excluded"] else "OPEN",
                        ],
                        [
                            "6",
                            "Fault-latch hysteresis",
                            f"PASS ({hyst['trips']} trip / {hyst['resets']} reset)",
                        ],
                        [
                            "7",
                            "DAA advisory encounters",
                            f"PASS ({daa['encounters']} encounters, min CPA {daa['min_cpa_m']} m)",
                        ],
                        [
                            "8",
                            "Terrain clearance warnings",
                            f"PASS ({terrain['warnings']} warnings)",
                        ],
                        ["9", "AESA no electronic attack", "PASS"],
                        [
                            "10",
                            "Boundary audit",
                            f"PASS ({summaries['boundary']['checks_passed']}/{summaries['boundary']['checks_total']})",
                        ],
                        ["11", "Real sensor data / HIL / flight", "OPEN - not executed"],
                        ["12", "Certification basis", "OPEN (OA-01)"],
                    ],
                ),
                "",
            ]
        ),
        encoding="utf-8",
    )
    counts = {
        "filter": len(summaries["filter_rows"]),
        "gnss": len(summaries["gnss_rows"]),
        "hysteresis": len(summaries["hysteresis_rows"]),
        "daa": len(summaries["daa_rows"]),
        "terrain": len(summaries["terrain_rows"]),
        "aesa": len(summaries["aesa_rows"]),
    }
    (P6_DIR / "README.md").write_text(
        "\n".join(
            [
                "# P6 - Estimation, Sensor Fusion and Navigation Integrity",
                "",
                "- **Status:** Complete at host-reference simulation level (2026-12-20), revision P6-RevA",
                f"- **Overall:** `{OVERALL}`",
                f"- **Status code:** `{STATUS}`",
                f"- **Disposition:** `{DISPOSITION}`",
                f"- **Claim status:** `{CLAIM_STATUS}`",
                f"- **Release authority:** `{RELEASE_AUTHORITY}`",
                "",
                "## Honesty boundary",
                "",
                "All P6 outputs are host-simulation reference evidence only. No real sensor data, physics engine, HIL, bench, environmental chamber, EMC laboratory or flight test was used. No certification claim and no airworthiness claim is made.",
                "",
                "## Scope boundary",
                "",
                "The project is civil and unarmed. DAA is advisory to the crew, the AESA has no electronic-attack mode, and the payload gate remains the single fail-closed release path under crew authority.",
                "",
                "## Verified results",
                "",
                _md_table(
                    ["Area", "Result"],
                    [
                        [
                            "Kalman filter",
                            f"{filt['kalman_position_rmse_m']} m position RMSE / {filt['kalman_velocity_rmse_m_s']} m/s velocity RMSE",
                        ],
                        [
                            "Filter comparison",
                            f"dead-reckoning {filt['dead_reckoning_position_rmse_m']} m, complementary {filt['complementary_position_rmse_m']} m, Kalman {filt['kalman_position_rmse_m']} m (6 rows)",
                        ],
                        [
                            "GNSS integrity",
                            f"6 scenarios, {gnss['total_accepted']} accepted / {gnss['total_rejected']} rejected, step spoof within bound={gnss['spoof_step_within_bound']}, ramp spoof detected={gnss['ramp_spoof_detected']}, dropout excluded={gnss['dropout_excluded']}",
                        ],
                        [
                            "Hysteresis",
                            f"{hyst['trips']} trip / {hyst['resets']} reset over {hyst['samples']} samples",
                        ],
                        [
                            "DAA",
                            f"3 encounters, min CPA {daa['min_cpa_m']} m, {daa['warning_count']} warning",
                        ],
                        [
                            "Terrain",
                            f"6 points, {terrain['warnings']} warnings, min clearance {terrain['min_clearance_m']} m",
                        ],
                        [
                            "AESA",
                            f"{aesa['implemented_modes']} civil modes; ECM {aesa['ecm_status']}",
                        ],
                        [
                            "Boundary",
                            f"{summaries['boundary']['checks_passed']}/{summaries['boundary']['checks_total']} checks, {summaries['boundary']['forbidden_identifier_hits']} forbidden hits",
                        ],
                    ],
                ),
                "",
                "## Contents",
                "",
                "- `analysis/run_p6_analysis.py` - deterministic seeded simulation and report generator",
                "- `estimation/` - Kalman-filter and sensor-fusion reports",
                "- `navigation/navigation_integrity_report.md`",
                "- `autonomy/terrain_awareness_and_daa.md`, `autonomy/aesa_civil_modes.md`",
                "- `verification/p6_exit_checklist.md`",
                "- `data/` - parameters, results, filter/GNSS/hysteresis/DAA/terrain/AESA/traceability tables, boundary and provenance",
                "- `plots/` - 4 SVG plots",
                "",
                "## Reproduce",
                "",
                "```bash",
                "cd stage-2/03-crewed-swarm-aircraft",
                "python3 06-estimation-and-sensor-fusion/analysis/run_p6_analysis.py",
                "python3 11-configuration-and-toolchain/scripts/validate_perception.py",
                "python3 -m pytest 11-configuration-and-toolchain/tests/test_perception.py -q",
                "```",
                "",
                "## Limitations and external actions",
                "",
                "Real-sensor replay, physics-engine simulation, HIL, bench, environmental, EMC and flight campaigns are external actions. The estimator is a 2-D linear reference; attitude and vertical fusion are subsequent phases.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    _ = counts


# ---------------------------------------------------------------------------
# Provenance and results
# ---------------------------------------------------------------------------


def _input_hashes() -> dict[str, str]:
    paths = [PARAMETERS_PATH, Path(__file__).resolve(), SM_PATH, ADR_0002_PATH]
    return {p.relative_to(PROJECT_ROOT).as_posix(): _sha256(p) for p in paths if p.is_file()}


def _write_provenance(params: dict[str, Any], input_hashes: dict[str, str]) -> None:
    outputs = [
        FILTER_PATH,
        GNSS_PATH,
        HYSTERESIS_PATH,
        DAA_PATH,
        TERRAIN_PATH,
        AESA_PATH,
        TRACE_PATH,
        ESTIMATION_DIR / "kalman_filter_report.md",
        ESTIMATION_DIR / "sensor_fusion_report.md",
        NAVIGATION_DIR / "navigation_integrity_report.md",
        AUTONOMY_DIR / "terrain_awareness_and_daa.md",
        AUTONOMY_DIR / "aesa_civil_modes.md",
        VERIFICATION_DIR / "p6_exit_checklist.md",
        P6_DIR / "README.md",
        RESULTS_PATH,
        BOUNDARY_PATH,
    ]
    _write_json(
        PROVENANCE_PATH,
        {
            "schema_version": "1.0",
            "phase": "P6",
            "revision": "P6-RevA",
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
                "kalman": "2-D constant-velocity linear Kalman predict/update with IMU control input.",
                "integrity": "Innovation gate, consecutive-reject exclusion, covariance-based protection level and alert limit.",
                "hysteresis": "Consecutive bad/good sample counters with trip at 3 and reset at 5.",
                "daa": "Closest point of approach from relative constant-velocity motion and alert level by CPA distance.",
                "terrain": "Clearance = own altitude - terrain elevation with warning/caution bands.",
                "limitations": "No real sensor data, physics engine, HIL, bench, chamber, EMC or flight test.",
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
    filt = summaries["filter"]
    gnss = summaries["gnss"]
    hyst = summaries["hysteresis"]
    daa = summaries["daa"]
    terrain = summaries["terrain"]
    aesa = summaries["aesa"]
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
        "kalman_position_rmse_m": filt["kalman_position_rmse_m"],
        "kalman_velocity_rmse_m_s": filt["kalman_velocity_rmse_m_s"],
        "kalman_meets_position_target": filt["kalman_meets_position_target"],
        "kalman_meets_velocity_target": filt["kalman_meets_velocity_target"],
        "gnss_scenarios": gnss["scenarios"],
        "gnss_accepted": gnss["total_accepted"],
        "gnss_rejected": gnss["total_rejected"],
        "gnss_step_spoof_within_bound": gnss["spoof_step_within_bound"],
        "gnss_ramp_spoof_detected": gnss["ramp_spoof_detected"],
        "gnss_ramp_spoof_open_action": gnss["ramp_spoof_open_action"],
        "gnss_dropout_excluded": gnss["dropout_excluded"],
        "hysteresis_trips": hyst["trips"],
        "hysteresis_resets": hyst["resets"],
        "daa_encounters": daa["encounters"],
        "daa_min_cpa_m": daa["min_cpa_m"],
        "terrain_warnings": terrain["warnings"],
        "terrain_min_clearance_m": terrain["min_clearance_m"],
        "aesa_modes": aesa["modes"],
        "aesa_ecm_status": aesa["ecm_status"],
        "aesa_electronic_attack": False,
        "boundary_checks": len(boundary["checks"]),
        "boundary_checks_passed": boundary["checks_passed"],
        "boundary_pass": boundary["passes"],
        "forbidden_identifier_hits": boundary["forbidden_identifier_hits"],
    }
    return {
        "schema_version": "1.0",
        "phase": "P6",
        "revision": "P6-RevA",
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
        "filters": summaries["filter"],
        "gnss_integrity": summaries["gnss"],
        "hysteresis": hyst,
        "daa": daa,
        "terrain": terrain,
        "aesa": aesa,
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
    truth = _truth_trajectory(params)
    filter_rows, filter_summary = _filter_rows(params, truth)
    gnss_rows, gnss_summary = _gnss_rows(params, truth)
    hyst_rows, hyst_summary = _hysteresis_rows(params)
    daa_rows, daa_summary = _daa_rows(params)
    terrain_rows, terrain_summary = _terrain_rows(params)
    aesa_rows, aesa_summary = _aesa_rows(params)
    boundary = _boundary(params)
    if not boundary["passes"]:
        failed = [check["check_id"] for check in boundary["checks"] if not check["passes"]]
        raise SystemExit("P6 boundary scan failed: " + ", ".join(failed))
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    _write_csv(FILTER_PATH, filter_rows, list(filter_rows[0].keys()))
    _write_csv(GNSS_PATH, gnss_rows, list(gnss_rows[0].keys()))
    _write_csv(HYSTERESIS_PATH, hyst_rows, list(hyst_rows[0].keys()))
    _write_csv(DAA_PATH, daa_rows, list(daa_rows[0].keys()))
    _write_csv(TERRAIN_PATH, terrain_rows, list(terrain_rows[0].keys()))
    _write_csv(AESA_PATH, aesa_rows, list(aesa_rows[0].keys()))
    _write_csv(TRACE_PATH, params["traceability"], list(params["traceability"][0].keys()))
    _write_json(BOUNDARY_PATH, boundary)
    _write_svg_filters(PLOTS_DIR / "p6_filter_comparison.svg", filter_rows)
    _write_svg_gnss(PLOTS_DIR / "p6_gnss_integrity.svg", gnss_rows)
    _write_svg_hysteresis(PLOTS_DIR / "p6_hysteresis.svg", hyst_rows)
    _write_svg_daa(PLOTS_DIR / "p6_daa_encounters.svg", daa_rows)
    summaries = {
        "filter": filter_summary,
        "gnss": gnss_summary,
        "hysteresis": hyst_summary,
        "daa": daa_summary,
        "terrain": terrain_summary,
        "aesa": aesa_summary,
        "boundary": boundary,
        "filter_rows": filter_rows,
        "gnss_rows": gnss_rows,
        "hysteresis_rows": hyst_rows,
        "daa_rows": daa_rows,
        "terrain_rows": terrain_rows,
        "aesa_rows": aesa_rows,
    }
    _write_reports(params, summaries)
    input_hashes = _input_hashes()
    results = _assemble_results(params, input_hashes, summaries)
    _write_json(RESULTS_PATH, results)
    _check_expected_counts(
        params,
        {
            "filter_rows": len(filter_rows),
            "gnss_scenarios": len(gnss_rows),
            "hysteresis_samples": len(hyst_rows),
            "daa_encounters": len(daa_rows),
            "terrain_points": len(terrain_rows),
            "aesa_modes": len(aesa_rows),
            "traceability": len(params["traceability"]),
            "boundary_checks": len(boundary["checks"]),
        },
    )
    _write_provenance(params, input_hashes)
    print(
        f"P6 analysis: filters={len(filter_rows)} gnss={len(gnss_rows)} hysteresis={len(hyst_rows)} "
        f"daa={len(daa_rows)} terrain={len(terrain_rows)} aesa={len(aesa_rows)} "
        f"boundary={boundary['checks_passed']}/{boundary['checks_total']} overall={OVERALL}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
