"""Mission state machine checks for Project 04."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mission"))

from mission_manager import MissionManager  # noqa: E402


def _at(state: str) -> MissionManager:
    manager = MissionManager()
    path = {
        "DESCENT": [("launch_confirmed",)],
        "TRANSIT": [("launch_confirmed",), ("working_depth_reached",)],
        "MISSION": [("launch_confirmed",), ("working_depth_reached",), ("survey_start",)],
        "PAYLOAD_HOLD": [
            ("launch_confirmed",),
            ("working_depth_reached",),
            ("survey_start",),
            ("site_reached_and_approved",),
        ],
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
        "survey_start",
        "site_reached_and_approved",
        "payload_complete",
        "mission_complete_or_energy_limit",
        "surface_reached",
        "support_vessel_ready",
        "power_off",
    ):
        manager.fire(event)
    assert manager.state == "TERMINATED"
    assert len(manager.history) == 9


def test_payload_only_in_hold() -> None:
    assert _at("MISSION").payload_action_allowed() is False
    assert _at("PAYLOAD_HOLD").payload_action_allowed() is True


def test_safety_ascent_is_global() -> None:
    for state in ("DESCENT", "TRANSIT", "MISSION", "PAYLOAD_HOLD"):
        manager = _at(state)
        assert manager.fire("safety_ascent") == "EMERGENCY"
        assert manager.ascent_available() is True


def test_operator_abort_is_global() -> None:
    manager = _at("MISSION")
    assert manager.fire("operator_abort") == "TERMINATED"


def test_forbidden_transition_raises() -> None:
    manager = MissionManager()
    with pytest.raises(ValueError):
        manager.fire("surface_reached")


def test_unknown_initial_state_rejected() -> None:
    with pytest.raises(ValueError):
        MissionManager(state="FLYING")
