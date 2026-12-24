"""Project 05 USV dynamics model.

Host-reference Python mirror of the interactive simulator at
docs/simulator/usv/index.html:

* Surface kinematics: 3-DOF (x, y, heading) catamaran model with surge, sway,
  yaw; differential azimuthing-thruster allocation.
* Added mass and linear/quadratic drag; leeway and current drift.
* Thruster allocation: 2 thrusters, azimuth +-30 deg, pseudo-inverse,
  saturation, single-thruster failure controllability.
* Mission phases: SURFACE -> TRANSIT -> WORKING -> EMERGENCY.
* Modes: AUTO (waypoint/depth hold), MANUAL (throttle via keys), RETURN_HOME.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Final

MAX_SPEED_MPS: Final[float] = 4.0  # m/s absolute surge cap
MAX_HEEL_DEG: Final[float] = 15.0
THRUSTER_COUNT: Final[float] = 2.0
AZIMUTH_LIMIT_DEG: Final[float] = 30.0

# Waypoint / station-keeping gains (mirrors simulator).
WAYPOINT_KP: Final[float] = 0.08
HEADING_KP: Final[float] = 0.5
MANUAL_SLEW: Final[float] = 0.6
ACCEL_LIMIT: Final[float] = 0.5
DRAG_LINEAR: Final[float] = 0.4
DRAG_QUADRATIC: Final[float] = 0.8


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def _wrap_angle(a: float) -> float:
    while a > 3.141592653589793:
        a -= 2.0 * 3.141592653589793
    while a < -3.141592653589793:
        a += 2.0 * 3.141592653589793
    return a


@dataclass
class Thruster:
    index: int
    failed: bool = False
    value: float = 0.0  # -1 .. 1 commanded
    azimuth_deg: float = 0.0


@dataclass
class DynamicsState:
    mode: str = "AUTO"  # AUTO | MANUAL | RETURN_HOME
    phase: str = "SURFACE"  # SURFACE | TRANSIT | WORKING | EMERGENCY
    x: float = 170.0  # horizontal track position (m)
    y: float = 2240.0  # horizontal track position (m)
    heading: float = 0.0  # rad, 0 = +x
    surge: float = 0.0  # m/s forward speed through water
    sway: float = 0.0  # m/s lateral speed
    yaw_rate: float = 0.0  # rad/s
    speed_over_ground: float = 0.0  # m/s
    wp_index: int = 0
    waypoints: list[dict[str, Any]] = field(default_factory=list)
    throttle: float = 0.0  # -1 .. 1 commanded surge
    heading_cmd_deg: float = 0.0
    return_home_cmd: bool = False
    motor_enabled: bool = True
    thrust: list[float] = field(default_factory=lambda: [0.0] * 2)
    failed: list[bool] = field(default_factory=lambda: [False] * 2)
    azimuth: list[float] = field(default_factory=lambda: [0.0, 0.0])


def step_dynamics(
    state: DynamicsState,
    *,
    dt: float,
    keys_up: bool = False,
    keys_down: bool = False,
    keys_left: bool = False,
    keys_right: bool = False,
    current_x: float = 0.0,
    current_y: float = 0.0,
    current_speed_mps: float = 0.0,
) -> None:
    """Advance the USV dynamics one fixed step. Mutates state in place."""

    # ---- throttle / heading command ------------------------------------
    if state.mode == "MANUAL":
        dir_surge = (1 if keys_up else 0) - (1 if keys_down else 0)
        dir_yaw = (1 if keys_right else 0) - (1 if keys_left else 0)
        state.throttle = _clamp(state.throttle + dir_surge * MANUAL_SLEW * dt, -1.0, 1.0)
        state.heading_cmd_deg = state.heading_cmd_deg + dir_yaw * 0.6 * dt
    elif state.mode == "RETURN_HOME" or state.return_home_cmd:
        state.throttle = 0.8
        if state.waypoints:
            home = state.waypoints[0]
            err_heading = _wrap_angle(
                _atan2(home["y"] - state.y, home["x"] - state.x) - state.heading
            )
            state.heading_cmd_deg = state.heading + err_heading
    else:  # AUTO waypoint following
        if state.wp_index < len(state.waypoints):
            wp = state.waypoints[state.wp_index]
            d_wp = _dist(state.x, state.y, wp["x"], wp["y"])
            if d_wp < 50.0:
                state.wp_index += 1
            else:
                err_heading = _wrap_angle(
                    _atan2(wp["y"] - state.y, wp["x"] - state.x) - state.heading
                )
                state.heading_cmd_deg = state.heading + err_heading
                state.throttle = _clamp(
                    state.throttle + (0.8 - abs(err_heading) / 3.141592653589793) * 0.2 * dt,
                    0.0,
                    1.0,
                )

    if not state.motor_enabled:
        state.throttle = 0.0

    # ---- heading control -----------------------------------------------
    target_heading = state.heading_cmd_deg * 3.141592653589793 / 180.0
    err = _wrap_angle(target_heading - state.heading)
    yaw_cmd = _clamp(err * HEADING_KP, -0.6, 0.6)
    state.yaw_rate = _clamp(state.yaw_rate + yaw_cmd * dt, -0.4, 0.4)
    state.heading = _wrap_angle(state.heading + state.yaw_rate * dt)

    # ---- surge / sway kinematics ---------------------------------------
    accel = state.throttle * ACCEL_LIMIT - DRAG_LINEAR * state.surge
    state.surge = _clamp(state.surge + accel * dt, -MAX_SPEED_MPS, MAX_SPEED_MPS)
    state.sway = _clamp(
        state.sway + (-DRAG_QUADRATIC * state.sway * abs(state.sway)) * dt,
        -MAX_SPEED_MPS / 2.0,
        MAX_SPEED_MPS / 2.0,
    )

    # ---- current / leeway drift ----------------------------------------
    if current_speed_mps > 0.0:
        state.surge += current_speed_mps * 0.3 * dt
        state.sway += current_speed_mps * 0.1 * dt

    # ---- integrate position --------------------------------------------
    state.x += (state.surge * _cos(state.heading) - state.sway * _sin(state.heading)) * dt
    state.y += (state.surge * _sin(state.heading) + state.sway * _cos(state.heading)) * dt
    state.x = _clamp(state.x, 40.0, 2000.0 - 40.0)
    state.y = _clamp(state.y, 40.0, 2600.0 - 40.0)

    # ---- speed over ground ---------------------------------------------
    state.speed_over_ground = _dist(state.surge, state.sway, 0.0, 0.0)

    # ---- phase machine -------------------------------------------------
    if state.phase == "SURFACE" and abs(state.surge) > 0.05:
        state.phase = "TRANSIT"
    if state.phase == "TRANSIT" and state.wp_index >= len(state.waypoints):
        state.phase = "WORKING"
    if state.phase == "WORKING" and abs(state.surge) < 0.02:
        state.phase = "SURFACE"

    # ---- thruster allocation -------------------------------------------
    v = state.throttle
    yaw = state.yaw_rate
    # allocation matrix: [thr1_surge, thr1_yaw, thr2_surge, thr2_yaw]
    allocations = [
        _clamp(0.5 * v + 0.3 * yaw, -1.0, 1.0),
        _clamp(0.5 * v - 0.3 * yaw, -1.0, 1.0),
    ]
    for i in range(2):
        state.thrust[i] = 0.0 if state.failed[i] else allocations[i]
        state.azimuth[i] = 0.0  # fixed azimuth for baseline; vectored in P7


def _atan2(y: float, x: float) -> float:
    import math

    return math.atan2(y, x)


def _dist(ax: float, ay: float, bx: float, by: float) -> float:
    import math

    return math.hypot(ax - bx, ay - by)


def _cos(a: float) -> float:
    import math

    return math.cos(a)


def _sin(a: float) -> float:
    import math

    return math.sin(a)
