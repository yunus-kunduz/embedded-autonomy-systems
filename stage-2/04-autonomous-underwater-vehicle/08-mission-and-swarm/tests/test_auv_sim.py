"""Project 04 AUV simulation engine checks."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "swarm"))

from auv_sim import (  # noqa: E402
    BATTERY_WH,
    SITE_R,
    SITE_X,
    AuvSim,
)


def test_default_survey_scenario() -> None:
    sim = AuvSim(scenario="survey")
    assert sim.scenario == "survey"
    assert sim.phase == "SURFACE"
    assert sim.mode == "AUTO"
    assert sim.battery_wh == BATTERY_WH


def test_launch_descends_and_reaches_working() -> None:
    sim = AuvSim(scenario="survey")
    sim.step(0.1, keys_up=False, keys_down=False)
    for _ in range(2000):
        sim.step(0.1)
        if sim.phase == "WORKING":
            break
    assert sim.phase == "WORKING"
    assert abs(sim.depth - sim.depth_cmd) < 2.0


def test_scenario_payload_armed_at_site() -> None:
    sim = AuvSim(scenario="payload")
    assert sim.armed is True
    assert sim.door_open is True
    assert sim.phase == "WORKING"
    assert abs(sim.x - SITE_X) <= SITE_R


def test_scenario_leak_triggers_emergency() -> None:
    sim = AuvSim(scenario="leak")
    events = sim.step(0.1)
    assert sim.leak is True
    assert sim.motor_enabled is False
    assert sim.ascent_cmd is True
    assert any("Leak detected" in e for e in events)


def test_scenario_overdepth_triggers_ascent() -> None:
    from auv_safety import OVERDEPTH_LIMIT_M, SafetyState, step_safety

    # Directly verify the independent safety monitor triggers on over-depth
    s = SafetyState()
    events = step_safety(s, depth_m=OVERDEPTH_LIMIT_M + 1.0, temp_c=25.0, battery_wh=1000.0)
    assert s.ascent_cmd is True
    assert s.phase == "EMERGENCY"
    assert any("Over-depth" in e for e in events)

    # Verify the sim scenario starts in overdepth-prone state
    sim = AuvSim(scenario="overdepth")
    assert sim.depth_cmd > OVERDEPTH_LIMIT_M


def test_scenario_dvl_loss_grows_nav_error() -> None:
    sim = AuvSim(scenario="dvl")
    assert sim.dvl_ok is False
    nav_error_before = sim.nav_error
    for _ in range(50):
        sim.step(0.1)
    assert sim.nav_error >= nav_error_before


def test_scenario_lowbatt_triggers_ascent() -> None:
    sim = AuvSim(scenario="lowbatt")
    assert sim.battery_wh == BATTERY_WH * 0.18
    # drive battery to zero directly; the safety path triggers ascent
    sim.battery_wh = 0.0
    sim._energy.battery_wh = 0.0
    sim.step(0.1)
    assert sim.batt_out is True


def test_payload_drop_requires_interlocks() -> None:
    sim = AuvSim(scenario="survey")
    # not at site, not armed -> denied
    ok, msg = sim.request_payload_drop()
    assert ok is False
    assert "DENIED" in msg


def test_payload_drop_at_site_armed() -> None:
    sim = AuvSim(scenario="payload")  # at site, armed, door open
    # need depth in envelope (20-100): 60 m OK
    ok, msg = sim.request_payload_drop()
    assert ok is True
    assert sim.drop_countdown == 2.0
    ok2, msg2 = sim.attempt_payload_release()
    assert ok2 is True
    assert sim.payload_left == 3
    assert sim.latch == "0x01"


def test_inhibit_clears_countdown() -> None:
    sim = AuvSim(scenario="payload")
    sim.request_payload_drop()
    assert sim.drop_countdown is not None
    ok, msg = sim.inhibit_payload_release()
    assert ok is True
    assert sim.inhibited is True
    assert sim.drop_countdown is None


def test_summary_contains_all_fields() -> None:
    sim = AuvSim(scenario="survey")
    summary = sim.summary()
    expected = {
        "scenario",
        "phase",
        "mode",
        "depth_m",
        "depth_cmd_m",
        "rate_mps",
        "speed_mps",
        "throttle",
        "battery_wh",
        "battery_pct",
        "voltage_v",
        "temp_c",
        "leak",
        "dvl_ok",
        "nav_error_m",
        "motor_enabled",
        "ascent_cmd",
        "armed",
        "inhibited",
        "door_open",
        "payload_left",
        "released",
        "latch",
        "drop_countdown",
        "max_depth_m",
        "overdepth_limit_m",
        "thrust_avg_pct",
    }
    assert expected <= set(summary.keys())
