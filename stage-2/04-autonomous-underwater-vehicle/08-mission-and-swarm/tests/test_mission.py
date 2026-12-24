"""Mission state machine checks for Project 04 (AUV simulator phases)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mission"))

from mission_manager import MissionManager  # noqa: E402


def _at(state: str) -> MissionManager:
    manager = MissionManager()
    path = {
        "DIVING": [("launch_confirmed",)],
        "WORKING": [("launch_confirmed",), ("working_depth_reached",)],
        "SURFACE": [("launch_confirmed",), ("working_depth_reached",), ("ascent_complete",)],
    }.get(state, [])
    for (event,) in path:
        manager.fire(event)
    assert manager.state == state
    return manager


def test_nominal_mission_flow() -> None:
    manager = MissionManager()
    for event in (
        "launch_confirmed",
        "working_depth_reached",
        "ascent_complete",
    ):
        manager.fire(event)
    assert manager.state == "SURFACE"
    manager.fire("operator_abort")
    assert manager.state == "TERMINATED"
    assert len(manager.history) == 4


def test_payload_only_in_working() -> None:
    assert _at("SURFACE").payload_action_allowed() is False
    assert _at("DIVING").payload_action_allowed() is False
    assert _at("WORKING").payload_action_allowed() is True


def test_safety_ascent_is_global() -> None:
    for state in ("SURFACE", "DIVING", "WORKING"):
        manager = _at(state)
        assert manager.fire("safety_ascent") == "EMERGENCY"
        assert manager.ascent_available() is True


def test_operator_abort_is_global() -> None:
    manager = _at("WORKING")
    assert manager.fire("operator_abort") == "TERMINATED"


def test_forbidden_transition_raises() -> None:
    manager = MissionManager()
    with pytest.raises(ValueError):
        manager.fire("ascent_complete")


def test_unknown_initial_state_rejected() -> None:
    with pytest.raises(ValueError):
        MissionManager(state="FLYING")
