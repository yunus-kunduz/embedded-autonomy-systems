"""Project 05 USV safety checks."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "swarm"))

from usv_safety import (  # noqa: E402
    GROUNDING_LIMIT_M,
    SafetyState,
    step_safety,
)


def test_grounding_triggers_return_home() -> None:
    s = SafetyState()
    events = step_safety(
        s,
        depth_m=GROUNDING_LIMIT_M + 0.1,
        draft_m=GROUNDING_LIMIT_M,
        temp_c=25.0,
        battery_wh=1000.0,
    )
    assert s.return_home_cmd is True
    assert s.phase == "EMERGENCY"
    assert any("Draft limit" in e for e in events)


def test_leak_disables_motor_and_commands_return_home() -> None:
    s = SafetyState(leak=True)
    events = step_safety(s, depth_m=2.0, draft_m=GROUNDING_LIMIT_M, temp_c=25.0, battery_wh=1000.0)
    assert s.motor_enabled is False
    assert s.return_home_cmd is True
    assert s.phase == "EMERGENCY"
    assert any("Leak / flooding detected" in e for e in events)


def test_no_safety_event_nominal() -> None:
    s = SafetyState()
    events = step_safety(s, depth_m=5.0, draft_m=GROUNDING_LIMIT_M, temp_c=25.0, battery_wh=1000.0)
    assert events == []
    assert s.phase == "SURFACE"
