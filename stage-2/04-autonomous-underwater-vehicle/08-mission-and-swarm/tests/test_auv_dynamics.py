"""Project 04 AUV dynamics checks."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "swarm"))

from auv_dynamics import MAX_SPEED_MPS, DynamicsState, step_dynamics  # noqa: E402


def _state(depth_cmd: float = 40.0, mode: str = "AUTO") -> DynamicsState:
    return DynamicsState(mode=mode, depth_cmd=depth_cmd)


def test_auto_phase_surface_to_diving() -> None:
    s = _state(depth_cmd=40.0)
    for _ in range(200):
        step_dynamics(s, dt=0.1, seabed_depth_at_x=95.0)
    assert s.phase == "DIVING"
    assert s.depth > 0.0


def test_auto_reaches_working_depth() -> None:
    s = _state(depth_cmd=40.0)
    for _ in range(2000):
        step_dynamics(s, dt=0.1, seabed_depth_at_x=95.0)
        if s.phase == "WORKING":
            break
    assert s.phase == "WORKING"
    assert abs(s.depth - 40.0) < 2.0


def test_manual_throttle_slew() -> None:
    s = _state(mode="MANUAL")
    for _ in range(20):
        step_dynamics(s, dt=0.1, keys_up=True, keys_down=False, seabed_depth_at_x=95.0)
    assert s.throttle > 0.0
    for _ in range(20):
        step_dynamics(s, dt=0.1, keys_up=False, keys_down=True, seabed_depth_at_x=95.0)
    assert s.throttle <= 0.0


def test_ascend_full_throttle() -> None:
    s = _state(mode="ASCEND")
    step_dynamics(s, dt=0.1, seabed_depth_at_x=95.0)
    assert s.throttle == 1.0


def test_seabed_collision_clamps_rate() -> None:
    s = _state(depth_cmd=200.0)  # below floor
    s.depth = 98.5  # at/above seabed-clear limit (floor ~101, clear ~98)
    s.rate = 1.0
    step_dynamics(s, dt=0.1, seabed_depth_at_x=101.0)  # floor 101, clear 98
    assert s.rate <= 0.0
    assert s.depth <= 98.0 + 1e-6


def test_thrust_allocation_length() -> None:
    s = _state()
    step_dynamics(s, dt=0.1, seabed_depth_at_x=95.0)
    assert len(s.thrust) == 8
    assert all(-1.0 <= v <= 1.0 for v in s.thrust)


def test_max_speed_cap() -> None:
    assert MAX_SPEED_MPS == 2.5
