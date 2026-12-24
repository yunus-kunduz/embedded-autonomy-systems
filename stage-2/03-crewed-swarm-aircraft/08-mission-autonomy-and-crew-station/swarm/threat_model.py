"""Project 03 defensive threat model.

Mirrors the host-reference simulator missile logic in
docs/simulator/aircraft/index.html:

- Inbound missile track launched from 2300 m toward brain or a drone.
- Proximity fuse / terminal evaluation: miss distance from evasion and
  drone screening; insufficient miss distance -> impact.
- Impact ends the track at range < 22 m or closeTime > 1.5 s
  (no endless pursuit orbit).
- Defensive interceptor launch from drones or brain (last resort);
  interceptor defeats threat at < 45 m.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Final

MISSILE_SPEED_NORMAL: Final[float] = 250.0
MISSILE_SPEED_EVADE: Final[float] = 215.0
SPAWN_DISTANCE_M: Final[float] = 2300.0
TERMINAL_RANGE_M: Final[float] = 150.0
IMPACT_RANGE_M: Final[float] = 22.0
CLOSE_TIME_S: Final[float] = 1.5
DECOY_ENVELOPE_M: Final[float] = 380.0
SCREEN_RANGE_M: Final[float] = 500.0
INTERCEPT_RANGE_M: Final[float] = 45.0
INTERCEPTOR_SPEED: Final[float] = 380.0
INTERCEPT_DELAY_S: Final[float] = 1.0


@dataclass
class MissileState:
    active: bool = False
    x: float = 0.0
    y: float = 0.0
    hdg: float = 0.0
    speed: float = MISSILE_SPEED_NORMAL
    target: str = "BRAIN"  # "BRAIN" or "DRONE"
    target_id: str = ""
    range: float = 0.0
    tti: float = 0.0
    decoyed: bool = False
    defeated_at: float | None = None
    terminal_evaluated: bool = False
    miss_distance: float = 0.0
    missed: bool = False
    close_time: float = 0.0


@dataclass
class InterceptorState:
    active: bool = False
    x: float = 0.0
    y: float = 0.0
    hdg: float = 0.0
    speed: float = INTERCEPTOR_SPEED
    launcher: str = ""
    size: float = 9.5
    defeated_at: float | None = None


@dataclass
class ThreatModel:
    missile: MissileState = field(default_factory=MissileState)
    interceptor: InterceptorState = field(default_factory=InterceptorState)
    auto_intercept: bool = True
    intercept_at: float = 0.0
    brain_interceptors: int = 2
    evade_timer: float = 0.0
    hit: bool = False
    defence_polled: bool = False
    cockpit_ejected: bool = False


def _wrap_angle(a: float) -> float:
    while a > math.pi:
        a -= 2.0 * math.pi
    while a < -math.pi:
        a += 2.0 * math.pi
    return a


def _dist(a_x: float, a_y: float, b_x: float, b_y: float) -> float:
    return math.hypot(a_x - b_x, a_y - b_y)


def spawn_missile(
    model: ThreatModel,
    brain_x: float,
    brain_y: float,
    drones: list[dict],
    *,
    now_s: float,
    missile_count: int,
) -> int:
    """Spawn an inbound missile track targeting brain or a drone.

    Returns the updated missile_count.
    """
    if model.missile.active:
        return missile_count
    candidates = [d for d in drones if d.get("status") != "DOWN"]
    slots = len(candidates) + 1
    slot = (missile_count) % slots
    initial_target = "BRAIN" if slot == 0 else candidates[slot - 1]
    target_id = "" if initial_target == "BRAIN" else str(initial_target["id"])
    target_pos = (brain_x, brain_y) if initial_target == "BRAIN" else (
        float(initial_target["x"]),
        float(initial_target["y"]),
    )
    model.defence_polled = False
    bearing = math.atan2(target_pos[1] - brain_y, target_pos[0] - brain_x) + math.pi
    start_x = max(120.0, min(4000.0 - 120.0, target_pos[0] + math.cos(bearing) * SPAWN_DISTANCE_M))
    start_y = max(120.0, min(2600.0 - 120.0, target_pos[1] + math.sin(bearing) * SPAWN_DISTANCE_M))
    start_range = _dist(start_x, start_y, target_pos[0], target_pos[1])
    model.missile = MissileState(
        active=True,
        x=start_x,
        y=start_y,
        hdg=math.atan2(target_pos[1] - start_y, target_pos[0] - start_x),
        speed=MISSILE_SPEED_NORMAL,
        target="DRONE" if target_id else "BRAIN",
        target_id=target_id,
        range=start_range,
        tti=start_range / MISSILE_SPEED_NORMAL,
        decoyed=False,
        defeated_at=None,
        terminal_evaluated=False,
        miss_distance=0.0,
        missed=False,
        close_time=0.0,
    )
    model.intercept_at = now_s + INTERCEPT_DELAY_S
    return missile_count + 1


def step_missile(
    model: ThreatModel,
    brain_x: float,
    brain_y: float,
    drones: list[dict],
    *,
    dt: float,
    now_s: float,
    ac_speed: float = 0.0,
) -> list[str]:
    """Advance the missile track one simulation step.

    Returns log event strings.
    """
    events: list[str] = []
    m = model.missile
    if not m.active:
        return events

    m.speed = MISSILE_SPEED_EVADE if model.evade_timer > 0 else MISSILE_SPEED_NORMAL

    # Decoy diversion: nearest active decoy within envelope diverts the missile.
    if not m.decoyed:
        candidates = sorted(
            (d for d in drones if d.get("decoy") and d.get("status") == "ACTIVE"),
            key=lambda d: _dist(d["x"], d["y"], m.x, m.y),
        )
        if candidates:
            escort = candidates[0]
            if _dist(escort["x"], escort["y"], m.x, m.y) < DECOY_ENVELOPE_M:
                m.decoyed = True
                m.target = "DRONE"
                m.target_id = str(escort["id"])
                events.append(
                    f"THREAT: {escort['id']} AI: threat within decoy envelope. "
                    "Autonomously repositioning to divert it from the brain."
                )

    live_target = (
        (brain_x, brain_y)
        if m.target == "BRAIN"
        else next(
            (
                (float(d["x"]), float(d["y"]))
                for d in drones
                if str(d["id"]) == m.target_id
            ),
            (brain_x, brain_y),
        )
    )
    desired = math.atan2(live_target[1] - m.y, live_target[0] - m.x)
    m.hdg = _wrap_angle(m.hdg + _wrap_angle(desired - m.hdg) * 2.2 * dt)
    m.x += math.cos(m.hdg) * m.speed * dt
    m.y += math.sin(m.hdg) * m.speed * dt
    m.range = _dist(m.x, m.y, live_target[0], live_target[1])
    m.tti = m.range / m.speed

    if m.range < 130.0:
        m.close_time += dt
    else:
        m.close_time = 0.0

    # Terminal evaluation at < 150 m: proximity fuse decides miss vs impact.
    if m.target == "BRAIN" and m.range < TERMINAL_RANGE_M and not m.terminal_evaluated:
        m.terminal_evaluated = True
        screened = any(
            d.get("decoy") and _dist(d["x"], d["y"], m.x, m.y) < SCREEN_RANGE_M
            for d in drones
        )
        evading = model.evade_timer > 0
        m.miss_distance = (
            (45.0 if evading else 0.0)
            + (45.0 if screened else 0.0)
            + (10.0 if ac_speed > 70.0 else 0.0)
        )
        if m.miss_distance >= 60.0:
            m.missed = True
            events.append(
                f"THREAT: Terminal threat defeated (modelled): miss distance "
                f"{m.miss_distance:.0f} m from evasion and drone screening."
            )
        else:
            events.append(
                f"THREAT: Terminal threat: modelled miss distance "
                f"{m.miss_distance:.0f} m is insufficient."
            )

    # Impact: proximity fuse ends the track — no endless pursuit orbit.
    if m.range < IMPACT_RANGE_M or m.close_time > CLOSE_TIME_S:
        m.active = False
        m.defeated_at = now_s
        if m.target == "BRAIN":
            if m.missed:
                events.append(
                    "THREAT: Missile missed after terminal evasion. Brain aircraft survived."
                )
            else:
                model.hit = True
                events.append("THREAT: Simulated impact on the brain aircraft.")
        else:
            drone = next((d for d in drones if str(d["id"]) == m.target_id), None)
            if drone is not None:
                drone["decoy"] = False
                events.append(
                    f"THREAT: Simulated impact on drone {drone['id']}."
                )
    return events


def launch_interceptor(
    model: ThreatModel,
    drones: list[dict],
    *,
    brain_x: float,
    brain_y: float,
    automatic: bool = False,
    now_s: float = 0.0,
) -> bool:
    """Launch a defensive interceptor from the nearest drone or brain."""
    m = model.missile
    if not m.active:
        return False
    if model.interceptor.active:
        return False

    carriers = sorted(
        (d for d in drones if d.get("interceptors", 0) > 0),
        key=lambda d: _dist(d["x"], d["y"], m.x, m.y),
    )
    origin: tuple[float, float] | None = None
    launcher_id = ""
    if carriers:
        carriers[0]["interceptors"] = int(carriers[0]["interceptors"]) - 1
        origin = (float(carriers[0]["x"]), float(carriers[0]["y"]))
        launcher_id = str(carriers[0]["id"])
    elif model.brain_interceptors > 0:
        model.brain_interceptors -= 1
        origin = (brain_x, brain_y)
        launcher_id = "CS-01 (last resort)"
    else:
        return False

    if origin is None:
        return False

    model.interceptor = InterceptorState(
        active=True,
        x=origin[0],
        y=origin[1],
        hdg=math.atan2(m.y - origin[1], m.x - origin[0]),
        speed=INTERCEPTOR_SPEED,
        launcher=launcher_id,
        size=6.5 if launcher_id.startswith("SW") else 9.5,
        defeated_at=None,
    )
    # The caller logs; return True to indicate launch occurred.
    return True


def step_interceptor(model: ThreatModel, *, dt: float, now_s: float) -> list[str]:
    """Advance the interceptor one step; defeat missile at < 45 m."""
    events: list[str] = []
    m = model.missile
    it = model.interceptor
    if not it.active:
        return events
    if not m.active:
        it.active = False
        return events
    desired = math.atan2(m.y - it.y, m.x - it.x)
    it.hdg = _wrap_angle(it.hdg + _wrap_angle(desired - it.hdg) * 3.0 * dt)
    it.x += math.cos(it.hdg) * it.speed * dt
    it.y += math.sin(it.hdg) * it.speed * dt
    if _dist(it.x, it.y, m.x, m.y) < INTERCEPT_RANGE_M:
        it.active = False
        it.defeated_at = now_s
        m.active = False
        m.defeated_at = now_s
        m.missed = True
        events.append(
            "THREAT: Defensive interceptor defeated the inbound threat. Brain aircraft survived."
        )
    return events


def total_interceptors(drones: list[dict], brain_interceptors: int) -> int:
    return sum(int(d.get("interceptors", 0)) for d in drones) + brain_interceptors
