"""Project 04 AUV energy model.

Host-reference Python mirror of the simulator energy panel at
docs/simulator/auv/index.html:

* Battery Wh consumption from vertical + horizontal power.
* Pack voltage from state of charge.
* Temperature rise under load with passive cooling.
* Endurance estimate (hours) at current load.
* Low-battery warning (20 %) and exhaustion path.
"""

from __future__ import annotations

from dataclasses import dataclass

BATTERY_WH: float = 1924.0
NOMINAL_VOLTAGE_V: float = 48.1
VOLTAGE_MIN_V: float = 36.0
VOLTAGE_MAX_V: float = 54.0
BASE_LOAD_W: float = 120.0
VERTICAL_LOAD_PER_THROTTLE_W: float = 880.0
HORIZONTAL_LOAD_PER_MPS_W: float = 60.0
THERMAL_RISE_COEF: float = 6.0 / 2440.0
THERMAL_COOL_COEF: float = 0.04
AMBIENT_TEMP_C: float = 25.0
LOW_BATT_FRAC: float = 0.20


@dataclass
class EnergyState:
    battery_wh: float = BATTERY_WH
    temp_c: float = AMBIENT_TEMP_C
    voltage_v: float = NOMINAL_VOLTAGE_V
    low_batt_warned: bool = False
    batt_out: bool = False
    load_w: float = 0.0
    current_a: float = 0.0
    endurance_h: float = 0.0


def step_energy(
    energy: EnergyState,
    *,
    dt: float,
    throttle_abs: float,
    speed_mps: float,
    battery_wh_cap: float = BATTERY_WH,
) -> None:
    """Advance the energy model one fixed step. Mutates state in place."""

    power = (
        BASE_LOAD_W
        + abs(throttle_abs) * VERTICAL_LOAD_PER_THROTTLE_W
        + speed_mps * HORIZONTAL_LOAD_PER_MPS_W
    )
    energy.load_w = power
    energy.current_a = power / NOMINAL_VOLTAGE_V

    if energy.battery_wh > 0.0:
        energy.battery_wh = max(0.0, energy.battery_wh - (power * dt) / 3600.0)

    energy.temp_c = max(
        AMBIENT_TEMP_C,
        min(
            90.0,
            energy.temp_c
            + (power * THERMAL_RISE_COEF - (energy.temp_c - AMBIENT_TEMP_C) * THERMAL_COOL_COEF)
            * dt,
        ),
    )

    energy.voltage_v = max(
        VOLTAGE_MIN_V, min(VOLTAGE_MAX_V, 44.0 + (energy.battery_wh / battery_wh_cap) * 6.0)
    )

    frac = energy.battery_wh / battery_wh_cap
    energy.endurance_h = energy.battery_wh / power if power > 0.0 else 0.0

    if frac < LOW_BATT_FRAC and not energy.low_batt_warned:
        energy.low_batt_warned = True
    if energy.battery_wh <= 0.0:
        energy.batt_out = True
