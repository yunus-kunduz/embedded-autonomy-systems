"""Project 03 flight phase machine.

Mirrors the host-reference simulator flight logic in
docs/simulator/aircraft/index.html:

Phases: GROUND -> TAKEOFF_ROLL -> AIRBORNE -> (LANDED | FORCED_LANDING | CRASHED)
RTB (return to base) commands, fuel burn, geofence breach, stall warning,
and damage-driven descent/forced landing.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Final

from damage_model import DamageState

MAX_ACCEL: Final[float] = 3.6  # m/s^2 at full throttle
DRAG_K: Final[float] = 2.55e-4
MAX_SPEED: Final[float] = 128.0
STALL_WARN_SPEED: Final[float] = 50.0
FUEL_WARN_KG: Final[float] = 800.0
FUEL_BURN_BASE: Final[float] = 0.02
FUEL_BURN_SPEED: Final[float] = 0.00025
FUEL_BURN_DT_SCALE: Final[float] = 4.0

PHASE_GROUND: Final[str] = "GROUND"
PHASE_TAKEOFF_ROLL: Final[str] = "TAKEOFF_ROLL"
PHASE_AIRBORNE: Final[str] = "AIRBORNE"
PHASE_LANDED: Final[str] = "LANDED"
PHASE_FORCED_LANDING: Final[str] = "FORCED_LANDING"
PHASE_CRASHED: Final[str] = "CRASHED"

BASE_AIRPORT: Final[dict[str, Any]] = {
    "x": 470.0,
    "y": 2240.0,
    "hdg": -0.12,
    "label": "AIRPORT",
    "runway": 950.0,
    "width": 46.0,
    "vr": 50.0,
}
BASE_CARRIER: Final[dict[str, Any]] = {
    "x": 420.0,
    "y": 2200.0,
    "hdg": 0.22,
    "label": "CARRIER",
    "runway": 640.0,
    "width": 78.0,
    "vr": 60.0,
}


def _wrap_angle(a: float) -> float:
    while a > math.pi:
        a -= 2.0 * math.pi
    while a < -math.pi:
        a += 2.0 * math.pi
    return a


def _dist(a_x: float, a_y: float, b_x: float, b_y: float) -> float:
    return math.hypot(a_x - b_x, a_y - b_y)


@dataclass
class FlightModel:
    phase: str = PHASE_GROUND
    mode: str = "AUTONOMOUS"
    rtb: bool = False
    forced_down: bool = False
    engine_fault: bool = False
    fuel_out: bool = False
    fuel_warned: bool = False
    geofence_warned: bool = False
    stall_announced: bool = False
    evade_timer: float = 0.0
    gust_timer: float = 0.0
    link_loss_timer: float = 0.0
    link_announced: bool = False
    swarm_detached: bool = False
    link: float = 0.98
    health: float = 1.0
    gnss_error: float = 3.0
    gnss_quality: float = 1.0
    conflict: bool = False
    conflict_timer: float = 0.0
    conflict_announced: bool = False
    scenario: str = "patrol"
    scenario_clock: float = 0.0
    t: float = 0.0
    tick: int = 0
    wp_index: int = 0
    waypoints: list[dict[str, Any]] = field(default_factory=list)
    trail: list[dict[str, Any]] = field(default_factory=list)
    ac_x: float = 470.0
    ac_y: float = 2240.0
    ac_hdg: float = -0.12
    ac_speed: float = 0.0
    ac_alt: float = 0.0
    ac_vs: float = 0.0
    ac_bank: float = 0.0
    ac_pitch: float = 0.0
    ac_g_load: float = 1.0
    ac_fuel: float = 4900.0
    ac_mass: float = 26000.0
    ac_cg: float = 10.44
    ac_health: float = 1.0
    throttle: float = 0.0
    throttle_cmd: float = 0.0
    damage: DamageState = field(default_factory=DamageState)
    base_type: str = "AIRPORT"


def base_for(base_type: str) -> dict[str, Any]:
    return BASE_CARRIER if base_type == "CARRIER" else BASE_AIRPORT


def reset_state(
    model: FlightModel, scenario: str, route: list[dict[str, Any]], home: tuple[float, float]
) -> None:
    model.scenario = scenario
    model.t = 0.0
    model.tick = 0
    model.mode = "AUTONOMOUS"
    model.phase = PHASE_GROUND
    model.rtb = False
    model.forced_down = False
    model.fuel_out = False
    model.fuel_warned = False
    model.geofence_warned = False
    model.stall_announced = False
    model.evade_timer = 0.0
    model.gust_timer = 0.0
    model.link_loss_timer = 0.0
    model.link_announced = False
    model.swarm_detached = False
    model.link = 0.98
    model.health = 1.0
    model.gnss_error = 3.0
    model.gnss_quality = 1.0
    model.conflict = False
    model.conflict_timer = 0.0
    model.conflict_announced = False
    model.scenario_clock = 0.0
    model.wp_index = 0
    model.waypoints = [dict(w) for w in route]
    model.trail = []
    model.damage = DamageState()
    b = base_for(model.base_type)
    model.ac_x = b["x"]
    model.ac_y = b["y"]
    model.ac_hdg = b["hdg"]
    model.ac_speed = 0.0
    model.ac_alt = 0.0
    model.ac_vs = 0.0
    model.ac_bank = 0.0
    model.ac_pitch = 0.0
    model.ac_g_load = 1.0
    model.ac_fuel = 4900.0
    model.ac_mass = 26000.0
    model.ac_cg = 10.44
    model.ac_health = 1.0
    model.throttle = 0.0
    model.throttle_cmd = 0.0

    if scenario == "interlock":
        model.ac_x = home[0] + 40.0
        model.ac_y = home[1] + 30.0
        model.ac_hdg = 1.2
        model.phase = PHASE_AIRBORNE
        model.ac_alt = 900.0
        model.ac_speed = 70.0
        model.throttle = 0.6
        model.link = 0.2
        model.health = 0.4
    elif scenario == "sar":
        model.ac_x = home[0] - 500.0
        model.ac_y = home[1] + 250.0
        model.ac_hdg = math.atan2(home[1] - model.ac_y, home[0] - model.ac_x)
        model.phase = PHASE_AIRBORNE
        model.ac_alt = 900.0
        model.ac_speed = 68.0
        model.throttle = 0.55
    elif scenario == "lost_link":
        model.ac_x = 1500.0
        model.ac_y = 1400.0
        model.phase = PHASE_AIRBORNE
        model.ac_alt = 1100.0
        model.ac_speed = 72.0
        model.throttle = 0.55
    elif scenario == "spoof":
        model.ac_x = home[0] - 420.0
        model.ac_y = home[1] + 180.0
        model.ac_hdg = math.atan2(home[1] - model.ac_y, home[0] - model.ac_x)
        model.phase = PHASE_AIRBORNE
        model.ac_alt = 1000.0
        model.ac_speed = 70.0
        model.throttle = 0.55
    elif scenario == "takeover":
        model.mode = "HOTL"
        model.phase = PHASE_AIRBORNE
        model.ac_alt = 1100.0
        model.ac_speed = 70.0
        model.throttle = 0.55
    elif scenario == "missile":
        model.phase = PHASE_AIRBORNE
        model.ac_alt = 1100.0
        model.ac_speed = 70.0
        model.throttle = 0.55
        model.ac_x = 1800.0
        model.ac_y = 1300.0


def step_flight(
    model: FlightModel,
    *,
    dt: float,
    keys: dict[str, bool],
    site: dict[str, Any],
    home: tuple[float, float],
) -> list[str]:
    """Advance flight model one step. Returns log event strings."""
    events: list[str] = []
    ac = model
    manual = ac.mode == "MANUAL"
    b = base_for(ac.base_type)

    if ac.phase in (PHASE_FORCED_LANDING, PHASE_CRASHED):
        return events
    if ac.phase in (PHASE_GROUND, PHASE_LANDED):
        ac.ac_speed = max(0.0, ac.ac_speed - 30.0 * dt)
        ac.throttle = max(0.0, min(1.0, ac.throttle + (ac.throttle_cmd - ac.throttle) * dt))
        ac.ac_g_load = 1.0
        return events

    if manual:
        ac.throttle_cmd = max(
            0.0,
            min(
                1.0,
                ac.throttle_cmd + ((keys.get("up", False) - keys.get("down", False)) * 0.55 * dt),
            ),
        )
    elif ac.rtb or ac.mode == "CONTINGENCY":
        d_base = _dist(ac.ac_x, ac.ac_y, b["x"], b["y"])
        ac.throttle_cmd = (
            max(
                0.0,
                min(
                    1.0,
                    (DRAG_K * ac.ac_speed * ac.ac_speed + (55.0 - ac.ac_speed) * 0.4) / MAX_ACCEL,
                ),
            )
            if d_base < 1400.0
            else 0.72
        )
    else:
        near_site = _dist(ac.ac_x, ac.ac_y, site["x"], site["y"]) < 700.0
        site_mission = (
            ac.scenario in ("sar", "spoof") and ac.wp_index < len(ac.waypoints) and not ac.rtb
        )
        if (
            site_mission
            and _dist(ac.ac_x, ac.ac_y, site["x"], site["y"]) < site.get("r", 280) * 0.9
        ):
            target_speed = 90.0 if ac.phase == PHASE_TAKEOFF_ROLL else (58.0 if near_site else 68.0)
        else:
            target_speed = 90.0 if ac.phase == PHASE_TAKEOFF_ROLL else 68.0
        ac.throttle_cmd = max(
            0.0,
            min(
                1.0,
                (DRAG_K * ac.ac_speed * ac.ac_speed + (target_speed - ac.ac_speed) * 0.2)
                / MAX_ACCEL,
            ),
        )

    ac.throttle = max(0.0, min(1.0, ac.throttle + (ac.throttle_cmd - ac.throttle) * 1.5 * dt))
    fuel_scale = 1.0 if ac.ac_fuel > 0 else 0.0
    engine_scale = 0.45 if ac.engine_fault else 1.0
    accel = (
        ac.throttle * MAX_ACCEL * fuel_scale * engine_scale * ac.damage.thrust_scale
        - DRAG_K * ac.ac_speed * ac.ac_speed
        - (0.0 if ac.phase == PHASE_TAKEOFF_ROLL else 0.15)
    )
    ac.ac_speed = max(0.0, min(MAX_SPEED, ac.ac_speed + accel * dt))

    if ac.rtb or ac.mode == "CONTINGENCY":
        desired = math.atan2(b["y"] - ac.ac_y, b["x"] - ac.ac_x)
    elif ac.phase == PHASE_TAKEOFF_ROLL:
        desired = b["hdg"]
    else:
        site_mission = (
            ac.scenario in ("sar", "spoof") and ac.wp_index < len(ac.waypoints) and not ac.rtb
        )
        if (
            site_mission
            and _dist(ac.ac_x, ac.ac_y, site["x"], site["y"]) < site.get("r", 280) * 0.9
        ):
            desired = ac.ac_hdg
        elif site_mission:
            desired = math.atan2(site["y"] - ac.ac_y, site["x"] - ac.ac_x)
        else:
            tp = ac.waypoints[ac.wp_index] if ac.wp_index < len(ac.waypoints) else b
            desired = math.atan2(tp["y"] - ac.ac_y, tp["x"] - ac.ac_x)

    if manual:
        bank_target = (keys.get("right", False) - keys.get("left", False)) * 0.62
        ac.ac_bank = ac.ac_bank + (bank_target - ac.ac_bank) * (1.0 - math.exp(-2.4 * dt))
    else:
        err = _wrap_angle(desired - ac.ac_hdg)
        bank_target = 0.0 if abs(err) < 0.03 else max(-0.85, min(0.85, err * 0.9))
        ac.ac_bank = ac.ac_bank + (bank_target - ac.ac_bank) * (1.0 - math.exp(-2.2 * dt))

    if ac.evade_timer > 0:
        ac.ac_bank = ac.ac_bank + (0.72 - ac.ac_bank) * (1.0 - math.exp(-3.2 * dt))

    if ac.gust_timer > 0:
        ac.gust_timer = max(0.0, ac.gust_timer - dt)
        ac.ac_hdg = _wrap_angle(ac.ac_hdg + math.sin(ac.t * 6.3) * 0.12 * dt)
        ac.ac_speed = max(0.0, min(MAX_SPEED, ac.ac_speed + math.sin(ac.t * 4.1) * 2.5 * dt))

    if ac.rtb or ac.mode == "CONTINGENCY":
        err = _wrap_angle(math.atan2(b["y"] - ac.ac_y, b["x"] - ac.ac_x) - ac.ac_hdg)
        turn_rate = max(-0.4, min(0.4, err * 1.2))
    else:
        turn_rate = max(
            -0.55,
            min(0.55, 9.81 * math.tan(ac.ac_bank) / max(ac.ac_speed, 30.0)),
        )
    ac.ac_hdg = _wrap_angle(ac.ac_hdg + turn_rate * ac.damage.turn_scale * dt)
    ac.ac_g_load = 1.0 / max(0.35, math.cos(ac.ac_bank))

    ac.ac_x += math.cos(ac.ac_hdg) * ac.ac_speed * dt
    ac.ac_y += math.sin(ac.ac_hdg) * ac.ac_speed * dt
    ac.ac_x = max(30.0, min(4000.0 - 30.0, ac.ac_x))
    ac.ac_y = max(30.0, min(2600.0 - 30.0, ac.ac_y))

    if ac.phase == PHASE_TAKEOFF_ROLL:
        if ac.ac_speed >= b["vr"]:
            ac.phase = PHASE_AIRBORNE
            ac.ac_alt = 40.0
            events.append(
                f"FLIGHT: Rotation at {ac.ac_speed:.0f} m/s from {b['label']}. Climb established."
            )

    if ac.phase == PHASE_AIRBORNE:
        if ac.damage.level != "NONE":
            ac.ac_vs = ac.damage.descent
            ac.ac_alt = max(0.0, ac.ac_alt + ac.ac_vs * dt)
            ac.ac_pitch = max(-0.3, min(0.25, ac.ac_vs / max(ac.ac_speed, 30.0)))
            if ac.ac_alt <= 0:
                ac.forced_down = True
                ac.phase = PHASE_FORCED_LANDING
                ac.ac_speed = 0.0
                ac.ac_alt = 0.0
                ac.rtb = False
                events.append(
                    "DAMAGE: Aircraft forced down in empty terrain: loss of altitude after damage. "
                    "Recovery beacon active."
                )
        else:
            target_alt = 1200.0
            ac.ac_vs = max(-6.0, min(6.0, (target_alt - ac.ac_alt) * 0.6))
            ac.ac_alt = max(20.0, min(3000.0, ac.ac_alt + ac.ac_vs * dt))
            ac.ac_pitch = max(-0.25, min(0.25, ac.ac_vs / max(ac.ac_speed, 30.0)))

    if (
        not ac.rtb
        and ac.phase == PHASE_AIRBORNE
        and ac.waypoints
        and ac.wp_index < len(ac.waypoints)
    ):
        tp = ac.waypoints[ac.wp_index]
        d_wp = _dist(ac.ac_x, ac.ac_y, tp["x"], tp["y"])
        bearing_to_wp = math.atan2(tp["y"] - ac.ac_y, tp["x"] - ac.ac_x)
        passed = abs(_wrap_angle(bearing_to_wp - ac.ac_hdg)) > math.pi / 2
        if d_wp < 480.0 and (d_wp < 170.0 or passed):
            ac.wp_index = (ac.wp_index + 1) % len(ac.waypoints)

    if (
        (ac.rtb or ac.mode == "CONTINGENCY")
        and ac.phase == PHASE_AIRBORNE
        and _dist(ac.ac_x, ac.ac_y, b["x"], b["y"]) < 350.0
        and ac.ac_speed < 85.0
    ):
        ac.phase = PHASE_LANDED
        ac.rtb = False
        ac.ac_speed = 0.0
        ac.ac_alt = 0.0
        ac.ac_vs = 0.0
        ac.ac_pitch = 0.0
        ac.ac_bank = 0.0
        ac.throttle_cmd = 0.0
        events.append(
            f"FLIGHT: Landed at {b['label']}. Mission summary: releases, {len(ac.waypoints)} stops remaining."
        )

    ac.ac_fuel = max(
        0.0,
        ac.ac_fuel
        - (FUEL_BURN_BASE + FUEL_BURN_SPEED * ac.ac_speed * ac.ac_speed) * dt * FUEL_BURN_DT_SCALE
        - ac.damage.fuel_leak * dt * FUEL_BURN_DT_SCALE,
    )
    if ac.ac_fuel < FUEL_WARN_KG and not ac.fuel_warned:
        ac.fuel_warned = True
        events.append("FUEL: Fuel below 800 kg: reserve warning, return to base advised.")
    if ac.ac_fuel <= 0 and not ac.fuel_out:
        ac.fuel_out = True
        events.append("FUEL: Fuel exhausted: thrust unavailable, glide and land.")

    geofence = {"x0": 220.0, "y0": 220.0, "x1": 3780.0, "y1": 2380.0}
    outside = (
        ac.ac_x < geofence["x0"]
        or ac.ac_x > geofence["x1"]
        or ac.ac_y < geofence["y0"]
        or ac.ac_y > geofence["y1"]
    )
    if outside and not ac.geofence_warned:
        ac.geofence_warned = True
        ac.rtb = True
        events.append(
            "GEOFENCE: Geofence breach: containment over mission. Return to base commanded."
        )
    if not outside:
        ac.geofence_warned = False

    if ac.ac_speed < STALL_WARN_SPEED and ac.phase == PHASE_AIRBORNE and not ac.stall_announced:
        ac.stall_announced = True
        events.append(
            f"STALL: Airspeed {ac.ac_speed:.0f} m/s below the low-speed warning: increase throttle."
        )
    if ac.ac_speed > 55.0:
        ac.stall_announced = False

    return events
