"""Project 05 USV energy checks."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "swarm"))

from usv_energy import (  # noqa: E402
    BATTERY_WH,
    EnergyState,
    step_energy,
)


def test_battery_depletes_under_load() -> None:
    e = EnergyState(battery_wh=100.0)
    step_energy(e, dt=3600.0, thrust_abs_sum=0.0)
    assert e.battery_wh < 100.0
    assert e.load_w == 160.0  # 120 house + 40 sensor


def test_voltage_follows_soc() -> None:
    e_full = EnergyState(battery_wh=BATTERY_WH)
    step_energy(e_full, dt=0.0, thrust_abs_sum=0.0)
    e_empty = EnergyState(battery_wh=0.0)
    step_energy(e_empty, dt=0.0, thrust_abs_sum=0.0)
    assert e_full.voltage_v > e_empty.voltage_v


def test_low_battery_warning() -> None:
    e = EnergyState(battery_wh=BATTERY_WH * 0.25)
    step_energy(e, dt=1.0, thrust_abs_sum=0.0)
    assert e.low_batt_warned is False
    e.battery_wh = BATTERY_WH * 0.19
    step_energy(e, dt=1.0, thrust_abs_sum=0.0)
    assert e.low_batt_warned is True


def test_battery_exhaustion() -> None:
    e = EnergyState(battery_wh=0.0)
    step_energy(e, dt=1.0, thrust_abs_sum=0.0)
    assert e.batt_out is True
    assert e.battery_wh == 0.0


def test_temp_rises_under_load() -> None:
    e = EnergyState(battery_wh=1000.0, temp_c=25.0)
    step_energy(e, dt=100.0, thrust_abs_sum=1.0)
    assert e.temp_c > 25.0
