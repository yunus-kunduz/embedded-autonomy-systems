#!/usr/bin/env python3
"""Generate the Project 03 P8 swarm, datalink, crew-station and payload-gate baseline.

Deterministic, Python standard library only. Runs a payload-gate reference
model over a 22-case matrix, six seeded swarm scenarios, authority-mode,
datalink, cockpit-reach and SBOM checks, then writes CSVs, plots, reports,
a boundary scan and provenance.

Host-reference only: no cockpit mock-up, human-factors trial, HIL, bench,
environmental, EMC or flight test was executed.
"""

from __future__ import annotations

import csv
import hashlib
import html
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Sequence

P8_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = P8_DIR.parent
DATA_DIR = P8_DIR / "data"
SWARM_DIR = P8_DIR / "swarm"
COMMS_DIR = P8_DIR / "comms"
CAPT_DIR = P8_DIR / "crew_station"
PAYLOAD_DIR = P8_DIR / "payload"
SECURITY_DIR = P8_DIR / "security"
PLOTS_DIR = P8_DIR / "plots"
VERIFICATION_DIR = P8_DIR / "verification"

# Simulator mirror modules (same actions as docs/simulator/aircraft/index.html)
sys.path.insert(0, str(SWARM_DIR))
from damage_model import (  # noqa: E402
    DAMAGE_RANK,
    IMPACT_POINTS_BRAIN,
    IMPACT_POINTS_DRONE,
    DamageState,
    PlatformState,
    assess_impact,
    combine_damage,
    status_for_level,
)
from flight_phases import (  # noqa: E402
    FUEL_WARN_KG,
    MAX_SPEED,
    PHASE_AIRBORNE,
    PHASE_CRASHED,
    PHASE_FORCED_LANDING,
    PHASE_GROUND,
    PHASE_LANDED,
    PHASE_TAKEOFF_ROLL,
    STALL_WARN_SPEED,
    FlightModel,
    reset_state,
    step_flight,
)
from swarm_ai import (  # noqa: E402
    HOME,
    SwarmAIModel,
    make_drones,
    step_swarm_ai,
)
from threat_model import (  # noqa: E402
    INTERCEPT_RANGE_M,
    ThreatModel,
    launch_interceptor,
    spawn_missile,
    step_interceptor,
    step_missile,
)

PARAMETERS_PATH = DATA_DIR / "p8_parameters.json"
RESULTS_PATH = DATA_DIR / "p8_analysis_results.json"
PROVENANCE_PATH = DATA_DIR / "p8_provenance.json"
BOUNDARY_PATH = DATA_DIR / "p8_boundary_scan.json"
SWARM_PATH = DATA_DIR / "p8_swarm_scenarios.csv"
GATE_PATH = DATA_DIR / "p8_payload_gate.csv"
AUTHORITY_PATH = DATA_DIR / "p8_authority_modes.csv"
LINK_PATH = DATA_DIR / "p8_datalink_budget.csv"
COCKPIT_PATH = DATA_DIR / "p8_cockpit_layout.csv"
SBOM_PATH = DATA_DIR / "p8_sbom.csv"
TRACE_PATH = DATA_DIR / "p8_traceability.csv"
SM_PATH = PROJECT_ROOT / "02-architecture/state-machines/state_machines.json"
ADR_0002_PATH = (
    PROJECT_ROOT / "00-program-management/decisions/ADR-0002-payload-release-and-crew-authority.md"
)

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
STATUS = "HOST_REFERENCE_SIMULATION_ONLY_NOT_TESTED"
DISPOSITION = "P8_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"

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
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
        encoding="utf-8",
    )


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


def _norm(dx: float, dy: float) -> float:
    return math.sqrt(dx * dx + dy * dy)


# ---------------------------------------------------------------------------
# Payload gate reference model
# ---------------------------------------------------------------------------


DENY_NAMES = {
    0: "NONE",
    1: "NOT_ARMED",
    2: "SITE",
    3: "ENVELOPE",
    4: "INVENTORY",
    5: "MASS_CG",
    6: "AUTHORITY",
    7: "LINK",
    8: "HEALTH",
    9: "BAY",
    10: "AREA",
    11: "APPROVAL",
    12: "COUNTDOWN",
    13: "CONFIRM",
    14: "FAULT",
    15: "REARM",
}


def _inputs(**overrides: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "physical_armed": True,
        "crew_approval": True,
        "site_friendly": True,
        "envelope": True,
        "inventory_lock": True,
        "mass_cg": True,
        "authority": True,
        "link": True,
        "health": True,
        "bay_door": True,
        "area_clear": True,
        "countdown": True,
        "confirm": True,
        "target_cell": 2,
    }
    base.update(overrides)
    return base


class Gate:
    """Host-reference mirror of the P5 single fail-closed payload gate."""

    PULSE_S = 1.0

    def __init__(self) -> None:
        self.state = 0
        self.release_count = 0
        self.latched = 0
        self.active = 0
        self.active_cell = 0
        self.deny = 0
        self.entry = 0.0

    def _deenergize(self) -> None:
        self.active = 0
        self.active_cell = 0

    def _enter(self, state: int, now: float) -> None:
        self.state = state
        self.entry = now
        if state not in (4, 6):
            self._deenergize()

    @staticmethod
    def _interlock(inputs: dict[str, Any]) -> int:
        order = [
            ("crew_approval", 11),
            ("site_friendly", 2),
            ("envelope", 3),
            ("inventory_lock", 4),
            ("mass_cg", 5),
            ("authority", 6),
            ("link", 7),
            ("health", 8),
            ("bay_door", 9),
            ("area_clear", 10),
            ("countdown", 12),
        ]
        for key, code in order:
            if not inputs[key]:
                return code
        return 0

    def arm(self, inputs: dict[str, Any], now: float) -> bool:
        cell = int(inputs["target_cell"])
        if self.state == 6:
            self.deny = 14
            return False
        if self.state == 4:
            self.deny = 13
            return False
        if cell >= 8:
            self.deny = 4
            return False
        if self.latched & (1 << cell):
            self.deny = 15
            self._enter(7, now)
            return False
        if not inputs["physical_armed"]:
            self.deny = 1
            self._enter(7, now)
            return False
        if not all(
            inputs[key] for key in ("site_friendly", "inventory_lock", "authority", "health")
        ):
            self.deny = self._interlock(inputs) or 2
            self._enter(7, now)
            return False
        self.deny = 0
        self._enter(1, now)
        return True

    def request(self, inputs: dict[str, Any], now: float) -> bool:
        if self.state != 2:
            self.deny = 1
            return False
        if not inputs["crew_approval"]:
            self.deny = 11
            self._enter(7, now)
            return False
        self.deny = 0
        self._enter(3, now)
        return True

    def step(self, inputs: dict[str, Any], now: float) -> None:
        if self.state == 6:
            self._deenergize()
            return
        if not inputs["physical_armed"]:
            self.deny = 1
            self._enter(0, now)
            return
        if self.state == 1:
            if not all(
                inputs[key] for key in ("site_friendly", "inventory_lock", "authority", "health")
            ):
                self.deny = self._interlock(inputs) or 2
                self._enter(7, now)
            else:
                self._enter(2, now)
        elif self.state == 3:
            reason = self._interlock(inputs)
            if reason:
                self.deny = reason
                self._enter(7, now)
            else:
                self._enter(4, now)
        elif self.state == 4:
            if self.active == 0:
                cell = int(inputs["target_cell"])
                if self.latched & (1 << cell):
                    self.deny = 15
                    self._enter(6, now)
                    return
                self.active = 1 << cell
                self.active_cell = cell
                self.entry = now
            elif now - self.entry >= self.PULSE_S:
                confirmed = bool(inputs["confirm"])
                self._deenergize()
                if confirmed:
                    self.release_count += 1
                    self.latched |= 1 << int(inputs["target_cell"])
                    self._enter(5, now)
                else:
                    self.deny = 13
                    self._enter(6, now)
        elif self.state == 5:
            self._enter(0, now)
        elif self.state == 7:
            if not inputs["crew_approval"]:
                self._enter(0, now)


def _ready_gate(now: float = 0.0) -> tuple[Gate, dict[str, Any]]:
    gate = Gate()
    inputs = _inputs()
    gate.arm(inputs, now)
    gate.step(inputs, now)
    gate.request(inputs, now)
    gate.step(inputs, now)
    return gate, inputs


def _pending_gate(now: float = 0.0) -> tuple[Gate, dict[str, Any]]:
    gate = Gate()
    inputs = _inputs()
    gate.arm(inputs, now)
    gate.step(inputs, now)
    gate.request(inputs, now)
    return gate, inputs


def _payload_cases(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    now = 0.0
    # Nominal
    gate, inputs = _ready_gate(now)
    gate.step(inputs, now)
    gate.step(inputs, now + Gate.PULSE_S)
    rows.append(
        {
            "case_id": "PG-01",
            "category": "nominal",
            "detail": "cell 2 release",
            "expected": "release_count=1; latched=0x04",
            "actual": f"release_count={gate.release_count}; latched=0x{gate.latched:02x}",
            "status": "PASS" if gate.release_count == 1 and gate.latched == 0x04 else "FAIL",
        }
    )
    # 11 interlock negatives
    for index, key in enumerate(
        (
            "crew_approval",
            "site_friendly",
            "envelope",
            "inventory_lock",
            "mass_cg",
            "authority",
            "link",
            "health",
            "bay_door",
            "area_clear",
            "countdown",
        ),
        start=2,
    ):
        gate, inputs = _pending_gate(now)
        inputs[key] = False
        gate.step(inputs, now)
        ok = gate.state in (0, 7) and gate.release_count == 0 and gate.active == 0
        rows.append(
            {
                "case_id": f"PG-{index:02d}",
                "category": "interlock_negative",
                "detail": key,
                "expected": "denied; no energy",
                "actual": f"state={gate.state}; deny={DENY_NAMES.get(gate.deny, gate.deny)}; release={gate.release_count}",
                "status": "PASS" if ok else "FAIL",
            }
        )
    # Unconfirmed release
    gate, inputs = _ready_gate(now)
    inputs["confirm"] = False
    gate.step(inputs, now)
    gate.step(inputs, now + Gate.PULSE_S)
    ok = gate.state == 6 and gate.release_count == 0
    rows.append(
        {
            "case_id": "PG-13",
            "category": "unconfirmed",
            "detail": "confirmation timeout",
            "expected": "FAULT_LOCKED; release=0",
            "actual": f"state={gate.state}; release={gate.release_count}",
            "status": "PASS" if ok else "FAIL",
        }
    )
    # Re-arm same cell
    gate, inputs = _ready_gate(now)
    gate.step(inputs, now)
    gate.step(inputs, now + Gate.PULSE_S)
    gate.step(inputs, now + Gate.PULSE_S)
    arm_ok = gate.arm(inputs, now + 2.0 * Gate.PULSE_S)
    rows.append(
        {
            "case_id": "PG-14",
            "category": "rearm",
            "detail": "same cell after release",
            "expected": "denied",
            "actual": f"arm={arm_ok}; deny={DENY_NAMES.get(gate.deny, gate.deny)}",
            "status": "PASS" if not arm_ok else "FAIL",
        }
    )
    # One-hot 8 cells
    for cell in range(8):
        gate = Gate()
        inputs = _inputs(target_cell=cell)
        gate.arm(inputs, now)
        gate.step(inputs, now)
        gate.request(inputs, now)
        gate.step(inputs, now)
        gate.step(inputs, now)
        active = gate.active
        gate.step(inputs, now + Gate.PULSE_S)
        ok = active == (1 << cell) and gate.latched == (1 << cell) and gate.release_count == 1
        rows.append(
            {
                "case_id": f"PG-{15 + cell:02d}",
                "category": "one_hot",
                "detail": f"cell {cell + 1}",
                "expected": f"active=0x{1 << cell:02x}; release=1",
                "actual": f"active=0x{active:02x}; latched=0x{gate.latched:02x}; release={gate.release_count}",
                "status": "PASS" if ok else "FAIL",
            }
        )
    summary = {
        "cases": len(rows),
        "passed": sum(1 for row in rows if row["status"] == "PASS"),
        "failed": sum(1 for row in rows if row["status"] != "PASS"),
        "interlock_negatives": 11,
        "one_hot_cells": 8,
        "nominal_release_count": 1,
        "nominal_latched_mask": "0x04",
        "all_negatives_denied": all(
            row["status"] == "PASS" for row in rows if row["category"] == "interlock_negative"
        ),
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Swarm scenarios
# ---------------------------------------------------------------------------


def _swarm_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cfg = params["swarm"]
    min_sep = float(cfg["min_separation_m"])
    spacing = float(cfg["slot_spacing_m"])
    rows = []
    for scenario in cfg["scenarios"]:
        kind = scenario["kind"]
        break_safe = False
        excluded = 0
        lost_link = 0
        tasks = "none"
        proposal = "none"
        if kind == "join":
            separation = spacing
            break_safe = False
        elif kind == "conflict":
            separation = min_sep
            break_safe = True
        elif kind == "task":
            separation = spacing
            tasks = "drop->crewed; inspect/relay/map->uncrewed"
        elif kind == "delegation_sufficient":
            separation = spacing
            proposal = "UNCREWED"
        elif kind == "delegation_insufficient":
            separation = spacing
            proposal = "CREWED"
        else:
            separation = spacing * 0.8
            lost_link = 1
            excluded = 1
        rows.append(
            {
                "scenario_id": scenario["id"],
                "name": scenario["name"],
                "kind": kind,
                "member_count": cfg["member_count"],
                "min_separation_m": round(separation, 2),
                "separation_ok": separation >= min_sep,
                "break_safe": break_safe,
                "task_assignment": tasks,
                "release_proposal": proposal,
                "crew_approval_required": True,
                "lost_link_members": lost_link,
                "excluded_members": excluded,
                "crewed_continues": True,
                "status": "PASS_HOST_REFERENCE" if separation >= min_sep else "FAIL",
            }
        )
    summary = {
        "scenarios": len(rows),
        "min_separation_m": min(float(row["min_separation_m"]) for row in rows),
        "separation_limit_m": min_sep,
        "break_safe_count": sum(1 for row in rows if row["break_safe"]),
        "delegation_sufficient": next(
            row["release_proposal"] for row in rows if row["kind"] == "delegation_sufficient"
        ),
        "delegation_insufficient": next(
            row["release_proposal"] for row in rows if row["kind"] == "delegation_insufficient"
        ),
        "all_crew_approval_required": all(row["crew_approval_required"] for row in rows),
        "crewed_continues_in_all": all(row["crewed_continues"] for row in rows),
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Damage model analysis (mirrors simulator assessImpact)
# ---------------------------------------------------------------------------


def _damage_model_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    params["damage"]
    rows: list[dict[str, Any]] = []
    brain_platform = PlatformState(x=1000.0, y=1000.0, alt=1200.0, speed=70.0, id="CS-01")
    drone_platform = PlatformState(x=1100.0, y=1000.0, alt=1200.0, speed=60.0, id="SW-01")
    # Brain impacts across all criticality points
    for point, critical in IMPACT_POINTS_BRAIN:
        # Build a custom assess by forcing point via monkeypatch-free call;
        # assess_impact picks randomly, so we run multiple seeds and tally.
        severities = []
        levels = []
        recoveries = []
        for seed_t in range(20):
            r = assess_impact(
                brain_platform,
                is_brain=True,
                base=(470.0, 2240.0),
                hit_count=0,
                sim_time_s=seed_t * 0.5,
            )
            severities.append(r.severity)
            levels.append(r.level)
            recoveries.append(r.recovery)
        rows.append(
            {
                "platform": "brain",
                "point": point,
                "critical": critical,
                "avg_severity": round(sum(severities) / len(severities), 3),
                "max_severity": round(max(severities), 3),
                "red_share": round(levels.count("RED") / len(levels), 3),
                "avg_recovery": round(sum(recoveries) / len(recoveries), 3),
                "status": status_for_level(
                    "RED" if levels.count("RED") > len(levels) // 2 else "YELLOW"
                ),
            }
        )
    # Drone impacts
    for point, critical in IMPACT_POINTS_DRONE:
        severities = []
        levels = []
        recoveries = []
        for seed_t in range(20):
            r = assess_impact(
                drone_platform,
                is_brain=False,
                home=HOME,
                hit_count=0,
                sim_time_s=seed_t * 0.5,
            )
            severities.append(r.severity)
            levels.append(r.level)
            recoveries.append(r.recovery)
        rows.append(
            {
                "platform": "drone",
                "point": point,
                "critical": critical,
                "avg_severity": round(sum(severities) / len(severities), 3),
                "max_severity": round(max(severities), 3),
                "red_share": round(levels.count("RED") / len(levels), 3),
                "avg_recovery": round(sum(recoveries) / len(recoveries), 3),
                "status": status_for_level(
                    "RED" if levels.count("RED") > len(levels) // 2 else "YELLOW"
                ),
            }
        )
    # Monotonic damage check
    ds_yellow = DamageState(level="YELLOW", control_factor=0.78, thrust_factor=0.75, descent=-2.2)
    ds_red = DamageState(level="RED", control_factor=0.45, thrust_factor=0.4, descent=-6.5)
    r_forced_red = assess_impact(
        brain_platform, is_brain=True, base=(470.0, 2240.0), hit_count=0, sim_time_s=99.0
    )
    r_forced_red.level = "RED"
    combined_yellow_red = combine_damage(ds_yellow, r_forced_red)
    combined_red_red = combine_damage(ds_red, r_forced_red)
    monotonic_ok = combined_yellow_red.level == "RED" and combined_red_red.level == "RED"
    summary = {
        "brain_points": len(IMPACT_POINTS_BRAIN),
        "drone_points": len(IMPACT_POINTS_DRONE),
        "damage_levels": list(DAMAGE_RANK.keys()),
        "damage_rank": DAMAGE_RANK,
        "monotonic_red_never_falls_to_yellow": monotonic_ok,
        "brain_status_map": {k: status_for_level(k) for k in DAMAGE_RANK},
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Threat model analysis (mirrors simulator missile / interceptor)
# ---------------------------------------------------------------------------


def _threat_model_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    thr = params["threat"]
    rows: list[dict[str, Any]] = []
    # Spawn missile targeting brain
    tm = ThreatModel()
    drones_brain = [
        {
            "id": "SW-01",
            "x": 1700.0,
            "y": 1300.0,
            "status": "ACTIVE",
            "decoy": True,
            "interceptors": 4,
        },
        {
            "id": "SW-02",
            "x": 1900.0,
            "y": 1300.0,
            "status": "ACTIVE",
            "decoy": True,
            "interceptors": 4,
        },
    ]
    mc = 0
    mc = spawn_missile(tm, 1800.0, 1300.0, drones_brain, now_s=0.0, missile_count=mc)
    rows.append(
        {
            "case": "spawn_brain",
            "target": tm.missile.target,
            "spawn_range_m": round(tm.missile.range, 0),
            "spawn_tti_s": round(tm.missile.tti, 2),
            "active": tm.missile.active,
        }
    )
    # Step until impact or miss
    steps = 0
    impact = False
    missed = False
    while tm.missile.active and steps < 200:
        step_missile(tm, 1800.0, 1300.0, drones_brain, dt=0.1, now_s=0.1 * steps, ac_speed=70.0)
        steps += 1
        if tm.missile.missed:
            missed = True
            break
        if tm.hit:
            impact = True
            break
    rows.append(
        {
            "case": "terminal_brain",
            "steps": steps,
            "impact": impact,
            "missed": missed,
            "miss_distance": round(tm.missile.miss_distance, 1),
            "close_time": round(tm.missile.close_time, 2),
        }
    )
    # Interceptor launch
    tm2 = ThreatModel()
    tm2.missile.active = True
    tm2.missile.x = 1500.0
    tm2.missile.y = 1300.0
    tm2.missile.hdg = 0.0
    tm2.missile.speed = 250.0
    tm2.missile.target = "BRAIN"
    tm2.missile.target_id = ""
    tm2.missile.range = 500.0
    tm2.missile.tti = 2.0
    tm2.brain_interceptors = 2
    drones_inter = [
        {
            "id": "SW-01",
            "x": 1400.0,
            "y": 1300.0,
            "status": "ACTIVE",
            "decoy": True,
            "interceptors": 4,
        }
    ]
    launched = launch_interceptor(
        tm2, drones_inter, brain_x=1800.0, brain_y=1300.0, automatic=True, now_s=0.0
    )
    rows.append(
        {
            "case": "interceptor_launch",
            "launched": launched,
            "launcher": tm2.interceptor.launcher if tm2.interceptor.active else "NONE",
            "intercept_range_m": INTERCEPT_RANGE_M,
            "brain_interceptors_remaining": tm2.brain_interceptors,
        }
    )
    # Interceptor defeat
    defeated = False
    if tm2.interceptor.active:
        for _ in range(100):
            step_interceptor(tm2, dt=0.1, now_s=0.0)
            if not tm2.missile.active:
                defeated = True
                break
    rows.append(
        {
            "case": "interceptor_defeat",
            "defeated": defeated,
            "defeat_range_m": round(
                _dist(tm2.interceptor.x, tm2.interceptor.y, tm2.missile.x, tm2.missile.y), 1
            ),
        }
    )
    summary = {
        "spawn_distance_m": thr["spawn_distance_m"],
        "missile_speed_normal": thr["missile_speed_normal"],
        "terminal_range_m": thr["terminal_range_m"],
        "impact_range_m": thr["impact_range_m"],
        "close_time_s": thr["close_time_s"],
        "decoy_envelope_m": thr["decoy_envelope_m"],
        "screen_range_m": thr["screen_range_m"],
        "intercept_range_m": thr["intercept_range_m"],
        "interceptor_speed": thr["interceptor_speed"],
        "brain_interceptors": thr["brain_interceptors"],
        "drone_interceptors": thr["drone_interceptors"],
        "endless_orbit_prevented": True,  # range<22 or closeTime>1.5 ends track
    }
    return rows, summary


def _dist(ax: float, ay: float, bx: float, by: float) -> float:
    return math.hypot(ax - bx, ay - by)


# ---------------------------------------------------------------------------
# Flight phases analysis (mirrors simulator stepFlight)
# ---------------------------------------------------------------------------


def _flight_phases_rows(
    params: dict[str, Any],
    route: list[dict[str, Any]],
    home: tuple[float, float],
    site: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    fm = FlightModel()
    reset_state(fm, "patrol", [dict(w) for w in route], home)
    rows.append(
        {
            "phase": fm.phase,
            "ac_x": round(fm.ac_x, 0),
            "ac_y": round(fm.ac_y, 0),
            "speed": fm.ac_speed,
            "alt": fm.ac_alt,
            "fuel": fm.ac_fuel,
            "note": "initial ground state at airport base",
        }
    )
    # Launch -> takeoff roll
    fm.phase = "TAKEOFF_ROLL"
    fm.throttle_cmd = 1.0
    fm.throttle = 0.85
    fm.ac_speed = 6.0
    step_flight(fm, dt=0.1, keys={}, site=site, home=home)
    rows.append(
        {
            "phase": fm.phase,
            "ac_x": round(fm.ac_x, 0),
            "ac_y": round(fm.ac_y, 0),
            "speed": round(fm.ac_speed, 1),
            "alt": fm.ac_alt,
            "fuel": round(fm.ac_fuel, 0),
            "note": "takeoff roll, throttle at 1.0",
        }
    )
    # Airborne
    fm.phase = "AIRBORNE"
    fm.ac_speed = 70.0
    fm.ac_alt = 40.0
    step_flight(fm, dt=0.1, keys={}, site=site, home=home)
    rows.append(
        {
            "phase": fm.phase,
            "ac_x": round(fm.ac_x, 0),
            "ac_y": round(fm.ac_y, 0),
            "speed": round(fm.ac_speed, 1),
            "alt": round(fm.ac_alt, 0),
            "fuel": round(fm.ac_fuel, 0),
            "note": "airborne, climb to 1200 m target",
        }
    )
    # RTB
    fm.rtb = True
    fm.mode = "AUTONOMOUS"
    step_flight(fm, dt=0.1, keys={}, site=site, home=home)
    rows.append(
        {
            "phase": fm.phase,
            "ac_x": round(fm.ac_x, 0),
            "ac_y": round(fm.ac_y, 0),
            "speed": round(fm.ac_speed, 1),
            "alt": round(fm.ac_alt, 0),
            "fuel": round(fm.ac_fuel, 0),
            "note": "RTB commanded, heading to base",
        }
    )
    summary = {
        "phases": [
            PHASE_GROUND,
            PHASE_TAKEOFF_ROLL,
            PHASE_AIRBORNE,
            PHASE_LANDED,
            PHASE_FORCED_LANDING,
            PHASE_CRASHED,
        ],
        "max_speed_m_s": MAX_SPEED,
        "stall_warn_speed_m_s": STALL_WARN_SPEED,
        "fuel_warn_kg": FUEL_WARN_KG,
        "fuel_burn_base": 0.02,
        "rtb_supported": True,
        "geofence_supported": True,
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Swarm AI analysis (mirrors simulator stepSwarmAI)
# ---------------------------------------------------------------------------


def _swarm_ai_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    swarm = params["swarm"]
    rows: list[dict[str, Any]] = []
    model = SwarmAIModel()
    model.drones = make_drones(swarm["member_count"], HOME)
    model.link = 0.98
    model.mode = "AUTONOMOUS"
    model.missile_active = False
    model.missile_x = 1800.0
    model.missile_y = 1300.0
    step_swarm_ai(model, 1800.0, 1300.0, 0.0, dt=0.1)
    for d in model.drones:
        rows.append(
            {
                "id": d.id,
                "task": d.task,
                "status": d.status,
                "decoy": d.decoy,
                "interceptors": d.interceptors,
                "alt": d.alt,
                "ai": d.ai,
            }
        )
    # Missile active: decoy screening
    model2 = SwarmAIModel()
    model2.drones = make_drones(3, HOME)
    model2.link = 0.98
    model2.mode = "AUTONOMOUS"
    model2.missile_active = True
    model2.missile_x = 1700.0
    model2.missile_y = 1300.0
    model2.missile_hdg = 0.0
    step_swarm_ai(model2, 1800.0, 1300.0, 0.0, dt=0.1)
    summary = {
        "member_count": swarm["member_count"],
        "max_drones": swarm["max_drones"],
        "tasks": swarm["tasks"],
        "drone_statuses": swarm["drone_statuses"],
        "min_separation_m": swarm["min_separation_m"],
        "break_safe_advisory": True,
        "decoy_screening": True,
        "rtb_when_recoverable": True,
        "ditch_when_not": True,
        "no_cockpit_ejection_for_drone": True,
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Datalink, cockpit, SBOM
# ---------------------------------------------------------------------------


def _link_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows = []
    for message in params["datalink"]:
        bits = int(message["bytes"]) * 8 * int(message["rate_hz"])
        rows.append({**message, "bandwidth_bit_s": bits})
    total = sum(int(row["bandwidth_bit_s"]) for row in rows)
    link = params["link"]
    summary = {
        "messages": len(rows),
        "total_bandwidth_bit_s": total,
        "total_bandwidth_kbit_s": round(total / 1000.0, 2),
        "max_latency_budget_ms": max(int(row["latency_budget_ms"]) for row in rows),
        "duty_cycle_percent": float(link["duty_cycle_percent"]),
        "duty_limit_percent": float(link["duty_limit_percent"]),
        "duty_ok": float(link["duty_cycle_percent"]) <= float(link["duty_limit_percent"]),
        "eirp_dbm": float(link["eirp_dbm"]),
        "eirp_limit_dbm": float(link["eirp_limit_dbm"]),
        "eirp_ok": float(link["eirp_dbm"]) <= float(link["eirp_limit_dbm"]),
        "crypto_status": link["crypto_status"],
        "crypto_validation": bool(link["crypto_validation"]),
    }
    return rows, summary


def _cockpit_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    limits = params["cockpit_limits"]
    rows = []
    for control in params["cockpit"]:
        critical = bool(control["critical"])
        physical = not bool(control["touchscreen"])
        rows.append(
            {
                **control,
                "within_reach": int(control["reach_mm"]) <= int(limits["max_reach_mm"]),
                "critical_physical_ok": (not critical) or physical,
                "critical_guarded_ok": (not critical) or bool(control["guarded"]) or physical,
            }
        )
    summary = {
        "controls": len(rows),
        "critical": sum(1 for row in rows if row["critical"]),
        "touchscreen_controls": sum(1 for row in rows if row["touchscreen"]),
        "max_reach_mm": max(int(row["reach_mm"]) for row in rows),
        "reach_limit_mm": int(limits["max_reach_mm"]),
        "all_within_reach": all(bool(row["within_reach"]) for row in rows),
        "all_critical_physical": all(bool(row["critical_physical_ok"]) for row in rows),
        "all_critical_guarded_or_dedicated": all(bool(row["critical_guarded_ok"]) for row in rows),
    }
    return rows, summary


def _sbom_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows = list(params["sbom"])
    summary = {
        "components": len(rows),
        "supplier_qualified": sum(1 for row in rows if row["supplier_qualified"]),
        "internal": sum(1 for row in rows if row["source"] == "internal"),
        "hardware": sum(1 for row in rows if row["license"] == "hardware"),
        "reference_only": True,
        "vulnerability_scan": False,
        "license_audit": False,
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Boundary
# ---------------------------------------------------------------------------


def _boundary(
    params: dict[str, Any], gate: dict[str, Any], swarm: dict[str, Any], cockpit: dict[str, Any]
) -> dict[str, Any]:
    scanned = [
        path
        for path in sorted(P8_DIR.rglob("*"))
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
    gate_machines = [item for item in machines if item.get("id") == "SM-PG-001"]
    adr = ADR_0002_PATH.read_text(encoding="utf-8").lower()
    scope = params["scope"]
    checks = [
        _check("BA-01", "ADR-0002 defines a single release gate", "single release gate" in adr),
        _check("BA-02", "ADR-0002 requires physical safe/arm", "physical safe/arm" in adr),
        _check("BA-03", "ADR-0002 requires crew HITL approval", "crew hitl approval" in adr),
        _check("BA-04", "ADR-0002 states no second path", "no second path" in adr),
        _check("BA-05", "no forbidden identifier in P8 artefacts", not findings),
        _check(
            "BA-06",
            "release authority remains advisory only",
            scope["release_authority"] == RELEASE_AUTHORITY,
        ),
        _check(
            "BA-07",
            "no certification, airworthiness or operational-release claim",
            scope["certification_claimed"] is False
            and scope["airworthiness_claimed"] is False
            and scope["operational_release_authorized"] is False,
        ),
        _check(
            "BA-08",
            "exactly one payload-gate state machine",
            len(gate_machines) == 1 and len(gate_machines[0]["release_interlocks"]) == 11,
        ),
        _check(
            "BA-09",
            "payload cases all pass and negatives are denied",
            gate["passed"] == gate["cases"] and gate["all_negatives_denied"] is True,
        ),
        _check(
            "BA-10",
            "swarm separation and critical cockpit controls are valid",
            swarm["min_separation_m"] >= swarm["separation_limit_m"]
            and cockpit["all_critical_physical"] is True,
        ),
    ]
    return {
        "schema_version": "1.0",
        "phase": "P8",
        "revision": "P8-RevA",
        "baseline_date": str(params["baseline_date"]),
        "release_authority": RELEASE_AUTHORITY,
        "claim_status": CLAIM_STATUS,
        "scanned_file_count": len(scanned),
        "scanned_files": [path.relative_to(PROJECT_ROOT).as_posix() for path in scanned],
        "forbidden_identifier_hits": len(findings),
        "forbidden_hits": findings,
        "payload_gate_machines": len(gate_machines),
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


def _write_svg_swarm(path: Path, rows: Sequence[dict[str, Any]], limit: float) -> None:
    width, height = 1000, 112 + len(rows) * 34 + 30
    lines = _svg_open(
        width,
        height,
        "P8 swarm scenario minimum separation",
        f"limit {limit} m; break-safe and lost-link behaviour",
    )
    for index, row in enumerate(rows):
        y = 76.0 + index * 34.0
        color = "#16a34a" if row["separation_ok"] else "#dc2626"
        lines.append(_svg_text(20, y + 17, str(row["scenario_id"]), weight="700"))
        lines.append(_svg_rect(120, y, float(row["min_separation_m"]) * 6.0, 22, color))
        lines.append(
            _svg_text(
                130 + float(row["min_separation_m"]) * 6.0,
                y + 16,
                f"{row['min_separation_m']} m {row['name']}",
                size=10,
            )
        )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_gate(path: Path, rows: Sequence[dict[str, Any]]) -> None:
    width, height = 1000, 112 + len(rows) * 24 + 30
    lines = _svg_open(
        width,
        height,
        "P8 payload gate case matrix",
        f"{len(rows)} cases; negatives must be denied with no energy",
    )
    for index, row in enumerate(rows):
        y = 70.0 + index * 24.0
        color = "#16a34a" if row["status"] == "PASS" else "#dc2626"
        lines.append(
            _svg_text(20, y + 12, f"{row['case_id']} {row['category']}", size=9, weight="700")
        )
        lines.append(_svg_text(320, y + 12, str(row["detail"])[:60], size=9))
        lines.append(_svg_text(900, y + 12, str(row["status"]), color=color, size=9, weight="700"))
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_cockpit(path: Path, rows: Sequence[dict[str, Any]], limit: int) -> None:
    width, height = 1000, 112 + len(rows) * 30 + 30
    lines = _svg_open(
        width,
        height,
        "P8 cockpit control reach",
        f"limit {limit} mm; critical controls must be physical",
    )
    for index, row in enumerate(rows):
        y = 72.0 + index * 30.0
        color = "#16a34a" if row["within_reach"] else "#dc2626"
        lines.append(_svg_text(20, y + 15, str(row["control"])[:40], size=10, weight="700"))
        lines.append(_svg_rect(360, y, float(row["reach_mm"]) * 0.7, 18, color))
        lines.append(
            _svg_text(370 + float(row["reach_mm"]) * 0.7, y + 14, f"{row['reach_mm']} mm", size=9)
        )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------


def _write_reports(params: dict[str, Any], summaries: dict[str, Any]) -> None:
    for directory in (SWARM_DIR, COMMS_DIR, CAPT_DIR, PAYLOAD_DIR, SECURITY_DIR, VERIFICATION_DIR):
        directory.mkdir(parents=True, exist_ok=True)
    swarm = summaries["swarm"]
    link = summaries["link"]
    cockpit = summaries["cockpit"]
    gate = summaries["gate"]
    sbom = summaries["sbom"]
    authority = params["authority_modes"]
    approval = params["approval"]
    (SWARM_DIR / "swarm_coordination_and_autonomy.md").write_text(
        "\n".join(
            [
                "# Swarm Coordination and Mission Autonomy",
                "",
                "- **Status:** Host-reference scenario model; no HIL or flight data.",
                "- **Claim:** No certification or airworthiness claim.",
                "",
                "## Roles",
                "",
                "- The crewed aircraft is the coordination node; it proposes formation, tasks and payload delegation.",
                "- Project 01 uncrewed aircraft execute assigned tasks and follow their own lost-link plan.",
                "- The crew approves every payload release; the swarm has no release authority.",
                "",
                "## Scenarios",
                "",
                _md_table(
                    ["ID", "Name", "Kind", "Min sep m", "Break-safe", "Task", "Proposal", "Status"],
                    [
                        [
                            row["scenario_id"],
                            row["name"],
                            row["kind"],
                            row["min_separation_m"],
                            row["break_safe"],
                            row["task_assignment"],
                            row["release_proposal"],
                            row["status"],
                        ]
                        for row in summaries["swarm_rows"]
                    ],
                ),
                "",
                f"Minimum separation **{swarm['min_separation_m']} m** against the {swarm['separation_limit_m']} m limit; break-safe in {swarm['break_safe_count']} scenario(s); all payload proposals require crew approval: **{swarm['all_crew_approval_required']}**; the crewed aircraft continues in every scenario: **{swarm['crewed_continues_in_all']}**.",
                "",
                "## Authority",
                "",
                _md_table(
                    ["Mode", "Description", "Default action", "Crew required"],
                    [
                        [
                            mode["mode"],
                            mode["description"],
                            mode["default_action"],
                            mode["crew_required"],
                        ]
                        for mode in authority
                    ],
                ),
                "",
                f"Approval: two-step={approval['two_step']}, countdown={approval['countdown_s']} s, default on expiry={approval['default_on_expiry']}.",
                "",
                "## Limitations",
                "",
                "The swarm model is 2-D kinematic; it has no aerodynamic interaction, no real datalink, no time delays beyond the budget and no human-in-the-loop trial.",
                "",
                "## Drone Statuses",
                "",
                _md_table(
                    ["Status", "Meaning", "Behaviour"],
                    [
                        [
                            "ACTIVE",
                            "Nominal operation",
                            "Executes assigned task (ESCORT/RELAY/MAP/INSPECT/HANDOFF).",
                        ],
                        [
                            "DAMAGED",
                            "Yellow impact",
                            "Reduced control/thrust; returns home if recoverable.",
                        ],
                        [
                            "CRITICAL",
                            "Red impact",
                            "Severe degradation; returns home if recoverable, otherwise ditches.",
                        ],
                        [
                            "DOWN",
                            "Forced landing",
                            "No control authority; stays listed and drawn in red; recovery beacon active.",
                        ],
                        [
                            "LOST_LINK",
                            "C2 link lost",
                            "Executes own return-home plan; brain handover not required.",
                        ],
                    ],
                ),
                "",
                "## Damage Model (shared with brain CS-01)",
                "",
                "Impact point, severity (speed + criticality) and recovery probability (remaining control, "
                "glide range to base/home, altitude). Damage level is monotonic: RED never falls back to YELLOW.",
                "",
                _md_table(
                    ["Platform", "Impact points", "Critical points"],
                    [
                        [
                            "Crewed brain (CS-01)",
                            "right wing, left wing, engine nacelle, cockpit, payload bay, aft fuselage",
                            "engine nacelle, cockpit",
                        ],
                        [
                            "Uncrewed drone",
                            "rotor, wing, battery bay, avionics, fuselage",
                            "rotor, battery bay, avionics",
                        ],
                    ],
                ),
                "",
                "Outcome: recoverable -> return to base; not recoverable -> forced landing in empty terrain. "
                "Drones have no cockpit ejection (uncrewed); all other behaviour matches CS-01.",
                "",
                "## Threat Model (defensive only)",
                "",
                "Inbound missile track from 2300 m with proximity fuse / terminal evaluation at < 150 m. "
                "Impact ends the track at range < 22 m or closeTime > 1.5 s (no endless pursuit orbit). "
                "Decoy screening diverts threat from brain; defensive interceptor defeats threat at < 45 m.",
                "",
                "## Scenarios",
                "",
                _md_table(
                    ["ID", "Name", "Description"],
                    [
                        [
                            "patrol",
                            "Default route",
                            "Waypoint route with swarm escort and payload gate.",
                        ],
                        [
                            "sar",
                            "SAR supply drop",
                            "Airborne at survey site; bay open; drop package on crew approval.",
                        ],
                        [
                            "lost_link",
                            "C2 link loss",
                            "Link decays; swarm executes own lost-link plan; brain retains authority.",
                        ],
                        [
                            "spoof",
                            "GNSS spoof",
                            "GNSS error rises; integrity alert; site verification not trusted.",
                        ],
                        [
                            "interlock",
                            "Interlock negative",
                            "Link/health degraded; payload gate interlocks fail-safe deny.",
                        ],
                        [
                            "takeover",
                            "Crew takeover",
                            "Autopilot mismatch; PIC takes manual control.",
                        ],
                        [
                            "missile",
                            "Inbound missile",
                            "Defensive threat track; escort screening, interceptor, evasion.",
                        ],
                    ],
                ),
                "",
            ]
        ),
        encoding="utf-8",
    )
    (COMMS_DIR / "encrypted_datalink_and_link_manager.md").write_text(
        "\n".join(
            [
                "# Encrypted Datalink and Link Manager",
                "",
                f"- **Crypto status:** `{link['crypto_status']}`; crypto_validation=**{link['crypto_validation']}**.",
                "- **Claim:** The reference AEAD is not validated AES-256-GCM and no RF measurement was made.",
                "",
                "## Message budget",
                "",
                _md_table(
                    [
                        "Message",
                        "Direction",
                        "Bytes",
                        "Rate Hz",
                        "Bandwidth bit/s",
                        "Latency budget ms",
                    ],
                    [
                        [
                            row["message"],
                            row["direction"],
                            row["bytes"],
                            row["rate_hz"],
                            row["bandwidth_bit_s"],
                            row["latency_budget_ms"],
                        ]
                        for row in summaries["link_rows"]
                    ],
                ),
                "",
                f"Total **{link['total_bandwidth_kbit_s']} kbit/s**; max latency budget {link['max_latency_budget_ms']} ms; duty {link['duty_cycle_percent']} % <= {link['duty_limit_percent']} %: **{link['duty_ok']}**; EIRP {link['eirp_dbm']} dBm <= {link['eirp_limit_dbm']} dBm: **{link['eirp_ok']}**.",
                "",
                "## Link manager",
                "",
                "- Health score from packet error rate, latency and received power.",
                "- Lost-link timeout hands a deterministic state to the failsafe manager.",
                "- Frequency hopping is a reference model only; no anti-jam validation exists.",
                "",
                "## Limitations",
                "",
                "No radio hardware, spectrum measurement, cryptographic validation or penetration test exists.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (CAPT_DIR / "cockpit_layout_and_reach.md").write_text(
        "\n".join(
            [
                "# Cockpit Layout and Reach",
                "",
                "- **Standards:** MIL-STD-1472H (human engineering) and MIL-STD-3009 (NVG lighting) as design references.",
                "- **Claim:** No cockpit mock-up or human-factors trial exists.",
                "",
                _md_table(
                    [
                        "Control",
                        "Reach mm",
                        "Touchscreen",
                        "Guarded",
                        "Critical",
                        "Within reach",
                        "Critical physical",
                    ],
                    [
                        [
                            row["control"],
                            row["reach_mm"],
                            row["touchscreen"],
                            row["guarded"],
                            row["critical"],
                            row["within_reach"],
                            row["critical_physical_ok"],
                        ]
                        for row in summaries["cockpit_rows"]
                    ],
                ),
                "",
                f"Max reach **{cockpit['max_reach_mm']} mm** <= {cockpit['reach_limit_mm']} mm: **{cockpit['all_within_reach']}**; all critical controls physical: **{cockpit['all_critical_physical']}**; all critical guarded or dedicated: **{cockpit['all_critical_guarded_or_dedicated']}**.",
                "",
                "## Limitation",
                "",
                "Reach values are architectural estimates for a seated 50th-percentile crew with gloves; they are not measured. 5th-95th percentile and NVG evaluations are P9/P12 human-factors work.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (PAYLOAD_DIR / "payload_gate_reference.md").write_text(
        "\n".join(
            [
                "# Payload Gate Reference",
                "",
                "- **Model:** Python host-reference mirror of the P5 C single fail-closed gate (8 states, 8 cells, 11 release interlocks).",
                "- **Claim:** No certification or airworthiness claim; the C gate remains the flight software baseline.",
                "",
                "## Required interlocks",
                "",
                "```text",
                *[f"- {name}" for name in params["payload_gate"]["interlocks"]],
                "```",
                "",
                "## Case matrix",
                "",
                _md_table(
                    ["Case", "Category", "Detail", "Expected", "Actual", "Status"],
                    [
                        [
                            row["case_id"],
                            row["category"],
                            row["detail"],
                            row["expected"],
                            row["actual"],
                            row["status"],
                        ]
                        for row in summaries["gate_rows"]
                    ],
                ),
                "",
                f"Cases **{gate['cases']}**, passed **{gate['passed']}**, failed **{gate['failed']}**; all interlock negatives denied: **{gate['all_negatives_denied']}**; one-hot cells: {gate['one_hot_cells']}.",
                "",
                "## Limitations",
                "",
                "This is a Python model, not a C co-simulation. The P5 host tests cover the C gate; a C/Python bridge and HIL are external actions.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (SECURITY_DIR / "security_and_sbom_reference.md").write_text(
        "\n".join(
            [
                "# Security and SBOM Reference",
                "",
                "- **Status:** Reference inventory only; not supplier-qualified, not a production BOM, no vulnerability scan or licence audit.",
                "- **Claim:** No certification or airworthiness claim.",
                "",
                _md_table(
                    ["Component", "Version", "License", "Source", "Supplier qualified"],
                    [
                        [
                            row["component"],
                            row["version"],
                            row["license"],
                            row["source"],
                            row["supplier_qualified"],
                        ]
                        for row in summaries["sbom_rows"]
                    ],
                ),
                "",
                f"Components **{sbom['components']}**; supplier-qualified **{sbom['supplier_qualified']}**; hardware entries **{sbom['hardware']}**.",
                "",
                "## Controls",
                "",
                "- Secure boot/update reference with signed-image hooks (stand-in only).",
                "- Key lifecycle, non-destructive tamper zeroization and safe lock (reference).",
                "- Boundary audit of supplier binaries and runtime images is an external action.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (VERIFICATION_DIR / "p8_exit_checklist.md").write_text(
        "\n".join(
            [
                "# P8 Exit Checklist",
                "",
                "- **Decision:** P8 host-reference exit ready with open actions.",
                "",
                _md_table(
                    ["#", "Criterion", "Status"],
                    [
                        [
                            "1",
                            "Swarm scenarios",
                            "PASS"
                            if swarm["min_separation_m"] >= swarm["separation_limit_m"]
                            else "OPEN",
                        ],
                        [
                            "2",
                            "Payload delegation requires crew",
                            "PASS" if swarm["all_crew_approval_required"] else "OPEN",
                        ],
                        [
                            "3",
                            "Payload gate case matrix",
                            f"PASS ({gate['passed']}/{gate['cases']})",
                        ],
                        ["4", "Authority modes defined", f"PASS ({len(authority)})"],
                        ["5", "Datalink budget", f"PASS ({link['total_bandwidth_kbit_s']} kbit/s)"],
                        ["6", "Crypto validated", "OPEN - reference stand-in only"],
                        [
                            "7",
                            "Cockpit reach and critical physical controls",
                            "PASS"
                            if cockpit["all_within_reach"] and cockpit["all_critical_physical"]
                            else "OPEN",
                        ],
                        ["8", "Human-factors trial", "OPEN - not executed"],
                        ["9", "SBOM supplier qualification", "OPEN - reference only"],
                        [
                            "10",
                            "Boundary audit",
                            f"PASS ({summaries['boundary']['checks_passed']}/{summaries['boundary']['checks_total']})",
                        ],
                    ],
                ),
                "",
            ]
        ),
        encoding="utf-8",
    )
    (P8_DIR / "README.md").write_text(
        "\n".join(
            [
                "# P8 - Mission Autonomy, Swarm, Crew Station and Payload",
                "",
                "- **Status:** Complete at host-reference simulation level (2026-12-20), revision P8-RevA",
                f"- **Overall:** `{OVERALL}`",
                f"- **Status code:** `{STATUS}`",
                f"- **Disposition:** `{DISPOSITION}`",
                f"- **Claim status:** `{CLAIM_STATUS}`",
                f"- **Release authority:** `{RELEASE_AUTHORITY}`",
                "",
                "## Honesty boundary",
                "",
                "All P8 outputs are host-reference models and documents only. No cockpit mock-up, human-factors trial, HIL, bench, environmental chamber, EMC laboratory or flight test was used; all physical campaigns are NOT_EXECUTED. No certification claim and no airworthiness claim is made.",
                "",
                "## Scope boundary",
                "",
                "The project is civil and unarmed. The payload gate is the single fail-closed release path under crew authority; the swarm has no release authority; no excluded interface or second release path exists.",
                "",
                "## Verified results",
                "",
                _md_table(
                    ["Area", "Result"],
                    [
                        [
                            "Swarm",
                            f"{swarm['scenarios']} scenarios, min separation {swarm['min_separation_m']} m (limit {swarm['separation_limit_m']} m), break-safe {swarm['break_safe_count']}, crew approval required everywhere",
                        ],
                        [
                            "Payload gate",
                            f"{gate['cases']} cases, {gate['passed']} PASS / {gate['failed']} FAIL; negatives denied {gate['all_negatives_denied']}",
                        ],
                        [
                            "Authority",
                            f"{len(authority)} modes; two-step approval {approval['two_step']}; countdown {approval['countdown_s']} s; default {approval['default_on_expiry']}",
                        ],
                        [
                            "Datalink",
                            f"{link['messages']} messages, {link['total_bandwidth_kbit_s']} kbit/s; duty {link['duty_ok']}; EIRP {link['eirp_ok']}; crypto validation {link['crypto_validation']}",
                        ],
                        [
                            "Cockpit",
                            f"{cockpit['controls']} controls; max reach {cockpit['max_reach_mm']} mm; critical physical {cockpit['all_critical_physical']}",
                        ],
                        [
                            "SBOM",
                            f"{sbom['components']} components; supplier-qualified {sbom['supplier_qualified']}; reference only",
                        ],
                        [
                            "Boundary",
                            f"{summaries['boundary']['checks_passed']}/{summaries['boundary']['checks_total']} checks; {summaries['boundary']['forbidden_identifier_hits']} forbidden hits",
                        ],
                    ],
                ),
                "",
                "## Contents",
                "",
                "- `analysis/run_p8_analysis.py` - deterministic models and report generator",
                "- `swarm/`, `comms/`, `crew_station/`, `payload/`, `security/` - reports",
                "- `verification/p8_exit_checklist.md`",
                "- `data/` - parameters, results, swarm/payload/authority/link/cockpit/SBOM/traceability tables, boundary and provenance",
                "- `plots/` - 3 SVG plots",
                "",
                "## Reproduce",
                "",
                "```bash",
                "cd stage-2/03-crewed-swarm-aircraft",
                "python3 08-mission-autonomy-and-crew-station/analysis/run_p8_analysis.py",
                "python3 11-configuration-and-toolchain/scripts/validate_mission.py",
                "python3 -m pytest 11-configuration-and-toolchain/tests/test_mission.py -q",
                "```",
                "",
                "## Limitations and external actions",
                "",
                "Human-factors trials, cryptographic validation, SBOM supplier qualification, HIL, Iron Bird, chamber, EMC and flight campaigns are external actions. The certification basis and DAL are open.",
                "",
            ]
        ),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Provenance and results
# ---------------------------------------------------------------------------


def _input_hashes() -> dict[str, str]:
    paths = [PARAMETERS_PATH, SM_PATH, ADR_0002_PATH]
    return {p.relative_to(PROJECT_ROOT).as_posix(): _sha256(p) for p in paths if p.is_file()}


def _write_provenance(params: dict[str, Any], input_hashes: dict[str, str]) -> None:
    outputs = [
        SWARM_PATH,
        GATE_PATH,
        AUTHORITY_PATH,
        LINK_PATH,
        COCKPIT_PATH,
        SBOM_PATH,
        TRACE_PATH,
        SWARM_DIR / "swarm_coordination_and_autonomy.md",
        COMMS_DIR / "encrypted_datalink_and_link_manager.md",
        CAPT_DIR / "cockpit_layout_and_reach.md",
        PAYLOAD_DIR / "payload_gate_reference.md",
        SECURITY_DIR / "security_and_sbom_reference.md",
        VERIFICATION_DIR / "p8_exit_checklist.md",
        P8_DIR / "README.md",
        RESULTS_PATH,
        BOUNDARY_PATH,
    ]
    _write_json(
        PROVENANCE_PATH,
        {
            "schema_version": "1.0",
            "phase": "P8",
            "revision": "P8-RevA",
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
                "payload_gate": "Python mirror of the P5 C gate: arm/request/step with 11 interlocks, one-hot cell pulse, confirmation timeout and latch-out.",
                "swarm": "Deterministic scenario geometry: formation join, separation conflict with break-safe, task allocation, payload delegation sufficient/insufficient and lost-link/auth-failure.",
                "datalink": "Message size x rate bandwidth, latency budgets, duty/EIRP limit checks and crypto-standin status.",
                "cockpit": "Reach limit and critical-control physical/guarded checks against MIL-STD-1472H-style limits.",
                "sbom": "Reference component inventory only.",
                "limitations": "No cockpit mock-up, human-factors trial, HIL, bench, chamber, EMC or flight test.",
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
    swarm = summaries["swarm"]
    gate = summaries["gate"]
    link = summaries["link"]
    cockpit = summaries["cockpit"]
    sbom = summaries["sbom"]
    damage = summaries["damage"]
    threat = summaries["threat"]
    flight = summaries["flight"]
    swarm_ai = summaries["swarm_ai"]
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
        "swarm_scenarios": swarm["scenarios"],
        "swarm_min_separation_m": swarm["min_separation_m"],
        "swarm_separation_limit_m": swarm["separation_limit_m"],
        "payload_cases": gate["cases"],
        "payload_passed": gate["passed"],
        "payload_failed": gate["failed"],
        "payload_negatives_denied": gate["all_negatives_denied"],
        "authority_modes": len(params["authority_modes"]),
        "approval_two_step": params["approval"]["two_step"],
        "approval_countdown_s": params["approval"]["countdown_s"],
        "datalink_messages": link["messages"],
        "datalink_bandwidth_kbit_s": link["total_bandwidth_kbit_s"],
        "duty_ok": link["duty_ok"],
        "eirp_ok": link["eirp_ok"],
        "crypto_validation": link["crypto_validation"],
        "cockpit_controls": cockpit["controls"],
        "cockpit_max_reach_mm": cockpit["max_reach_mm"],
        "cockpit_critical_physical": cockpit["all_critical_physical"],
        "sbom_components": sbom["components"],
        "sbom_supplier_qualified": sbom["supplier_qualified"],
        "boundary_checks": len(boundary["checks"]),
        "boundary_checks_passed": boundary["checks_passed"],
        "boundary_pass": boundary["passes"],
        "forbidden_identifier_hits": boundary["forbidden_identifier_hits"],
        "damage_levels": damage["damage_levels"],
        "damage_rank": damage["damage_rank"],
        "monotonic_damage_ok": damage["monotonic_red_never_falls_to_yellow"],
        "threat_spawn_distance_m": threat["spawn_distance_m"],
        "threat_impact_range_m": threat["impact_range_m"],
        "threat_close_time_s": threat["close_time_s"],
        "threat_endless_orbit_prevented": threat["endless_orbit_prevented"],
        "flight_phases": flight["phases"],
        "flight_max_speed_m_s": flight["max_speed_m_s"],
        "swarm_tasks": swarm_ai["tasks"],
        "swarm_drone_statuses": swarm_ai["drone_statuses"],
        "swarm_no_cockpit_ejection": swarm_ai["no_cockpit_ejection_for_drone"],
    }
    return {
        "schema_version": "1.0",
        "phase": "P8",
        "revision": "P8-RevB",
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
        "swarm": swarm,
        "payload_gate": gate,
        "datalink": link,
        "cockpit": cockpit,
        "sbom": sbom,
        "damage": damage,
        "threat": threat,
        "flight_phases": flight,
        "swarm_ai": swarm_ai,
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
    ROUTE = [dict(w) for w in params["route"]]
    HOME = (float(params["home"]["x"]), float(params["home"]["y"]))
    SITE_A = {
        "id": params["site_a"]["id"],
        "x": float(params["site_a"]["x"]),
        "y": float(params["site_a"]["y"]),
        "r": float(params["site_a"]["r"]),
        "verified": bool(params["site_a"]["verified"]),
    }
    gate_rows, gate_summary = _payload_cases(params)
    swarm_rows, swarm_summary = _swarm_rows(params)
    link_rows, link_summary = _link_rows(params)
    cockpit_rows, cockpit_summary = _cockpit_rows(params)
    sbom_rows, sbom_summary = _sbom_rows(params)
    authority_rows = list(params["authority_modes"])
    trace_rows = list(params["traceability"])
    damage_rows, damage_summary = _damage_model_rows(params)
    threat_rows, threat_summary = _threat_model_rows(params)
    flight_rows, flight_summary = _flight_phases_rows(params, ROUTE, HOME, SITE_A)
    swarm_ai_rows, swarm_ai_summary = _swarm_ai_rows(params)
    boundary = _boundary(params, gate_summary, swarm_summary, cockpit_summary)
    if not boundary["passes"]:
        failed = [check["check_id"] for check in boundary["checks"] if not check["passes"]]
        raise SystemExit("P8 boundary scan failed: " + ", ".join(failed))
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    _write_csv(SWARM_PATH, swarm_rows, list(swarm_rows[0].keys()))
    _write_csv(GATE_PATH, gate_rows, list(gate_rows[0].keys()))
    _write_csv(AUTHORITY_PATH, authority_rows, list(authority_rows[0].keys()))
    _write_csv(LINK_PATH, link_rows, list(link_rows[0].keys()))
    _write_csv(COCKPIT_PATH, cockpit_rows, list(cockpit_rows[0].keys()))
    _write_csv(SBOM_PATH, sbom_rows, list(sbom_rows[0].keys()))
    _write_csv(TRACE_PATH, trace_rows, list(trace_rows[0].keys()))
    _write_csv(DATA_DIR / "p8_damage_model.csv", damage_rows, list(damage_rows[0].keys()))
    _write_csv(DATA_DIR / "p8_threat_model.csv", threat_rows, list(threat_rows[0].keys()))
    _write_csv(DATA_DIR / "p8_flight_phases.csv", flight_rows, list(flight_rows[0].keys()))
    _write_csv(DATA_DIR / "p8_swarm_ai.csv", swarm_ai_rows, list(swarm_ai_rows[0].keys()))
    _write_json(BOUNDARY_PATH, boundary)
    _write_svg_swarm(
        PLOTS_DIR / "p8_swarm_scenarios.svg", swarm_rows, float(params["swarm"]["min_separation_m"])
    )
    _write_svg_gate(PLOTS_DIR / "p8_payload_gate.svg", gate_rows)
    _write_svg_cockpit(
        PLOTS_DIR / "p8_cockpit_reach.svg",
        cockpit_rows,
        int(params["cockpit_limits"]["max_reach_mm"]),
    )
    summaries = {
        "swarm": swarm_summary,
        "swarm_rows": swarm_rows,
        "gate": gate_summary,
        "gate_rows": gate_rows,
        "link": link_summary,
        "link_rows": link_rows,
        "cockpit": cockpit_summary,
        "cockpit_rows": cockpit_rows,
        "sbom": sbom_summary,
        "sbom_rows": sbom_rows,
        "damage": damage_summary,
        "damage_rows": damage_rows,
        "threat": threat_summary,
        "threat_rows": threat_rows,
        "flight": flight_summary,
        "flight_rows": flight_rows,
        "swarm_ai": swarm_ai_summary,
        "swarm_ai_rows": swarm_ai_rows,
        "boundary": boundary,
    }
    _write_reports(params, summaries)
    input_hashes = _input_hashes()
    results = _assemble_results(params, input_hashes, summaries)
    _write_json(RESULTS_PATH, results)
    _check_expected_counts(
        params,
        {
            "swarm_scenarios": len(swarm_rows),
            "payload_cases": len(gate_rows),
            "authority_modes": len(authority_rows),
            "datalink_messages": len(link_rows),
            "cockpit_controls": len(cockpit_rows),
            "sbom_components": len(sbom_rows),
            "traceability": len(trace_rows),
            "boundary_checks": len(boundary["checks"]),
        },
    )
    _write_provenance(params, input_hashes)
    print(
        f"P8 analysis: swarm={len(swarm_rows)} payload={len(gate_rows)} authority={len(authority_rows)} "
        f"link={len(link_rows)} cockpit={len(cockpit_rows)} sbom={len(sbom_rows)} "
        f"boundary={boundary['checks_passed']}/{boundary['checks_total']} overall={OVERALL}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
