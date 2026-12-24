"""Project 04 AUV safety checks."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "swarm"))

from auv_safety import (  # noqa: E402
    OVERDEPTH_LIMIT_M,
    SafetyState,
    step_safety,
)


def test_overdepth_triggers_ascent() -> None:
    s = SafetyState()
    events = step_safety(s, depth_m=OVERDEPTH_LIMIT_M + 1.0, temp_c=25.0, battery_wh=1000.0)
    assert s.ascent_cmd is True
    assert s.phase == "EMERGENCY"
    assert any("Over-depth" in e for e in events)


def test_leak_disables_motor_and_commands_ascent() -> None:
    s = SafetyState(leak=True)
    events = step_safety(s, depth_m=50.0, temp_c=25.0, battery_wh=1000.0)
    assert s.motor_enabled is False
    assert s.ascent_cmd is True
    assert s.phase == "EMERGENCY"
    assert any("Leak detected" in e for e in events)


def test_emergency_ascent_reaches_surface() -> None:
    s = SafetyState(ascent_cmd=True, phase="EMERGENCY")
    events = step_safety(s, depth_m=0.5, temp_c=25.0, battery_wh=1000.0)
    assert s.phase == "SURFACE"
    assert s.ascent_cmd is False
    assert s.motor_enabled is True
    assert any("Surfaced" in e for e in events)


def test_no_safety_event_nominal() -> None:
    s = SafetyState()
    events = step_safety(s, depth_m=40.0, temp_c=25.0, battery_wh=1000.0)
    assert events == []
    assert s.phase == "SURFACE"
