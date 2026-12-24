"""Project 05 USV dynamics checks."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "swarm"))

from usv_dynamics import (  # noqa: E402
    MAX_SPEED_MPS,
    DynamicsState,
    step_dynamics,
)


def _state(mode: str = "AUTO") -> DynamicsState:
    return DynamicsState(mode=mode)


def test_auto_transit_phase() -> None:
    s = _state()
    s.waypoints = [{"x": 500.0, "y": 2240.0, "name": "WP-1"}]
    for _ in range(200):
        step_dynamics(s, dt=0.1)
        if s.phase == "TRANSIT":
            break
    assert s.phase == "TRANSIT"


def test_auto_reaches_working() -> None:
    s = _state()
    s.waypoints = [{"x": 500.0, "y": 2240.0, "name": "WP-1"}]
    for _ in range(5000):
        step_dynamics(s, dt=0.1)
        if s.phase == "WORKING":
            break
    assert s.phase == "WORKING"


def test_manual_throttle_slew() -> None:
    s = _state(mode="MANUAL")
    for _ in range(20):
        step_dynamics(s, dt=0.1, keys_up=True, keys_down=False, keys_left=False, keys_right=False)
    assert s.throttle > 0.0
    for _ in range(20):
        step_dynamics(s, dt=0.1, keys_up=False, keys_down=True, keys_left=False, keys_right=False)
    assert s.throttle <= 0.0


def test_return_home_mode() -> None:
    s = _state(mode="RETURN_HOME")
    s.waypoints = [{"x": 170.0, "y": 2240.0, "name": "HOME"}]
    s.x = 500.0
    s.y = 1500.0
    step_dynamics(s, dt=0.1)
    assert s.throttle == 0.8


def test_thrust_allocation_length() -> None:
    s = _state()
    step_dynamics(s, dt=0.1)
    assert len(s.thrust) == 2
    assert all(-1.0 <= v <= 1.0 for v in s.thrust)


def test_max_speed_cap() -> None:
    assert MAX_SPEED_MPS == 4.0
