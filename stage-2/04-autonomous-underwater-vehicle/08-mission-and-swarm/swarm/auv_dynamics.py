"""Project 04 AUV dynamics model.

Host-reference Python mirror of the interactive simulator at
docs/simulator/auv/index.html:

* Depth cascade PI controller (setpoint vs measured depth).
* Vertical rate and horizontal speed kinematics with drag.
* Seabed collision (rate clamped to 0 when within 3 m of floor).
* 8-thruster allocation: 4 horizontal / 4 vertical, per-thruster fail state.
* Mission phases: SURFACE -> DIVING -> WORKING -> EMERGENCY.
* Modes: AUTO (PI depth hold), MANUAL (throttle via keys), ASCEND (full up).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Final

MAX_SPEED_MPS: Final[float] = 2.5  # m/s absolute vertical rate cap
MAX_DEPTH_M: Final[float] = 130.0
SEABED_CLEAR_M: Final[float] = 3.0
THRUSTER_COUNT: Final[float] = 8.0

# Depth cascade PI gains (mirrors simulator: throttle = err*0.09 - rate*0.9).
DEPTH_KP: Final[float] = 0.09
DEPTH_KD: Final[float] = 0.9
MANUAL_SLEW: Final[float] = 0.6
ACCEL_LIMIT: Final[float] = 0.65
DRAG_COEF: Final[float] = 0.8


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


@dataclass
class Thruster:
    index: int
    failed: bool = False
    value: float = 0.0  # -1 .. 1


@dataclass
class DynamicsState:
    mode: str = "AUTO"  # AUTO | MANUAL | ASCEND
    phase: str = "SURFACE"  # SURFACE | DIVING | WORKING | EMERGENCY
    x: float = 170.0  # horizontal track position (m)
    depth: float = 0.0  # m below surface
    rate: float = 0.0  # m/s vertical rate (positive down)
    speed: float = 0.0  # m/s horizontal forward speed
    depth_cmd: float = 40.0  # m setpoint
    throttle: float = 0.0  # -1 .. 1 commanded vertical throttle
    motor_enabled: bool = True
    ascent_cmd: bool = False
    thrust: list[float] = field(default_factory=lambda: [0.0] * 8)
    failed: list[bool] = field(default_factory=lambda: [False] * 8)


def step_dynamics(
    state: DynamicsState,
    *,
    dt: float,
    keys_up: bool = False,
    keys_down: bool = False,
    seabed_depth_at_x: float = 95.0,
) -> None:
    """Advance the AUV dynamics one fixed step. Mutates state in place."""

    # ---- throttle command -------------------------------------------
    if state.mode == "MANUAL":
        direction = (1 if keys_up else 0) - (1 if keys_down else 0)
        state.throttle = _clamp(state.throttle + direction * MANUAL_SLEW * dt, -1.0, 1.0)
    elif state.mode == "ASCEND" or state.ascent_cmd:
        state.throttle = 1.0
    else:  # AUTO depth cascade PI
        err = state.depth_cmd - state.depth
        state.throttle = _clamp(err * DEPTH_KP - state.rate * DEPTH_KD, -1.0, 1.0)

    if not state.motor_enabled:
        state.throttle = 0.0

    # ---- vertical kinematics ----------------------------------------
    accel = state.throttle * ACCEL_LIMIT - DRAG_COEF * state.rate * abs(state.rate)
    state.rate = _clamp(state.rate + accel * dt, -MAX_SPEED_MPS, MAX_SPEED_MPS)
    state.depth = _clamp(state.depth + state.rate * dt, 0.0, MAX_DEPTH_M)

    # seabed collision
    if state.depth <= 0.0 and state.rate < 0.0:
        state.rate = 0.0
    if state.depth >= seabed_depth_at_x - SEABED_CLEAR_M and state.rate > 0.0:
        state.rate = 0.0
        state.depth = seabed_depth_at_x - SEABED_CLEAR_M

    # ---- phase machine ----------------------------------------------
    if state.phase == "SURFACE" and state.depth > 1.0:
        state.phase = "DIVING"
    if state.phase == "DIVING" and abs(state.depth - state.depth_cmd) < 2.0:
        state.phase = "WORKING"
    if state.phase == "WORKING" and state.depth < 1.0:
        state.phase = "SURFACE"

    # ---- horizontal motion ------------------------------------------
    if state.mode == "MANUAL":
        target_speed = MAX_SPEED_MPS * 0.6
    elif state.phase == "WORKING":
        target_speed = 1.5
    else:
        target_speed = 0.4
    moving = state.depth > 0.0
    state.speed = _clamp(
        state.speed
        + (target_speed if moving else 0.0 - state.speed) * (1.0 - 2.718281828 ** (-0.5 * dt)),
        0.0,
        MAX_SPEED_MPS,
    )
    state.x = _clamp(state.x + state.speed * dt * 4.0, 40.0, 2000.0 - 40.0)

    # ---- thruster allocation ----------------------------------------
    v = state.throttle
    allocations = [0.5 * v, 0.5 * v, 0.4 * v, 0.4 * v, v, v, v, v]
    for i in range(8):
        state.thrust[i] = 0.0 if state.failed[i] else _clamp(allocations[i], -1.0, 1.0)
