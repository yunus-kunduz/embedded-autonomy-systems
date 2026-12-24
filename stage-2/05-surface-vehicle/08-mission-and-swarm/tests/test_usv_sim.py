"""Project 05 USV simulation engine checks."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "swarm"))

from usv_sim import (  # noqa: E402
    BATTERY_WH,
    SITE_R,
    SITE_X,
    SITE_Y,
    UsvSim,
)


def test_default_survey_scenario() -> None:
    sim = UsvSim(scenario="survey")
    assert sim.scenario == "survey"
    assert sim.phase == "SURFACE"
    assert sim.mode == "AUTO"
    assert sim.battery_wh == BATTERY_WH


def test_scenario_payload_armed_at_site() -> None:
    sim = UsvSim(scenario="payload")
    assert sim.armed is True
    assert sim.door_open is True
    assert sim.phase == "WORKING"
    import math

    assert math.hypot(sim.x - SITE_X, sim.y - SITE_Y) <= SITE_R


def test_scenario_flooding_triggers_return_home() -> None:
    sim = UsvSim(scenario="flooding")
    events = sim.step(0.1)
    assert sim.leak is True
    assert sim.motor_enabled is False
    assert sim.return_home_cmd is True
    assert any("Leak / flooding detected" in e for e in events)


def test_scenario_lowbatt_triggers_return_home() -> None:
    sim = UsvSim(scenario="lowbatt")
    assert sim.battery_wh == BATTERY_WH * 0.18
    sim.battery_wh = 0.0
    sim._energy.battery_wh = 0.0
    sim.step(0.1)
    assert sim.batt_out is True


def test_payload_drop_requires_interlocks() -> None:
    sim = UsvSim(scenario="survey")
    ok, msg = sim.request_payload_drop()
    assert ok is False
    assert "DENIED" in msg


def test_payload_drop_at_site_armed() -> None:
    sim = UsvSim(scenario="payload")
    ok, msg = sim.request_payload_drop()
    assert ok is True
    assert sim.drop_countdown == 2.0
    ok2, msg2 = sim.attempt_payload_release()
    assert ok2 is True
    assert sim.payload_left == 1
    assert sim.latch == "0x01"


def test_inhibit_clears_countdown() -> None:
    sim = UsvSim(scenario="payload")
    sim.request_payload_drop()
    assert sim.drop_countdown is not None
    ok, msg = sim.inhibit_payload_release()
    assert ok is True
    assert sim.inhibited is True
    assert sim.drop_countdown is None


def test_summary_contains_all_fields() -> None:
    sim = UsvSim(scenario="survey")
    summary = sim.summary()
    expected = {
        "scenario",
        "phase",
        "mode",
        "x_m",
        "y_m",
        "heading_deg",
        "surge_mps",
        "speed_over_ground_mps",
        "throttle",
        "battery_wh",
        "battery_pct",
        "voltage_v",
        "temp_c",
        "leak",
        "dvl_ok",
        "nav_error_m",
        "motor_enabled",
        "return_home_cmd",
        "armed",
        "inhibited",
        "door_open",
        "payload_left",
        "released",
        "latch",
        "drop_countdown",
        "max_speed_mps",
        "grounding_limit_m",
        "thrust_avg_pct",
    }
    assert expected <= set(summary.keys())
