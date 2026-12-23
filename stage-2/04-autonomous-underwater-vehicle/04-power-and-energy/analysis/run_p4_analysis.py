#!/usr/bin/env python3
"""P4 power and energy preliminary analysis for the industrial survey AUV.

Deterministic, standard-library-only reference model. It reads
``data/p4_parameters.json`` and writes ``data/p4_results.json``, the P4 CSV
tables and ``verification/p4_report.md``. The process exits non-zero when a
required check fails; the documented counter-current insufficiency is a
limitation check, not a script failure.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any

MODULE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = MODULE_DIR / "data"
VERIFICATION_DIR = MODULE_DIR / "verification"
PARAMS_PATH = DATA_DIR / "p4_parameters.json"
RESULTS_PATH = DATA_DIR / "p4_results.json"
LOAD_PROFILE_CSV = DATA_DIR / "p4_load_profile.csv"
BATTERY_MATRIX_CSV = DATA_DIR / "p4_battery_matrix.csv"
CABLE_SIZING_CSV = DATA_DIR / "p4_cable_sizing.csv"
REPORT_PATH = VERIFICATION_DIR / "p4_report.md"

# Preliminary design targets from the AUV system baseline. The script must
# reproduce these numbers; they are deliberately not read from the parameters.
DESIGN_AVERAGE_LOAD_W = 268.0
DESIGN_PEAK_LOAD_W = 2440.0
DESIGN_MISSION_ENERGY_WH = 1072.0
DESIGN_REQUIRED_ENERGY_WH = 1675.0
DESIGN_REQUIRED_CAPACITY_AH = 34.9
DESIGN_PACK_ENERGY_WH = 1924.0
DESIGN_USABLE_ENERGY_WH = 1231.36
DESIGN_PEAK_CURRENT_48V_A = 50.83
DESIGN_PEAK_CURRENT_40V_A = 61.0
DESIGN_COUNTER_CURRENT_TOTAL_W = 396.0
DESIGN_COUNTER_CURRENT_ENERGY_WH = 1584.0
DESIGN_COUNTER_CURRENT_REQUIRED_WH = 2475.0

REL_TOL = 1e-6
SAFE_THRUSTER_STATES = frozenset({"de-energized", "zero-thrust"})
REQUIRED_BMS_FUNCTIONS = (
    "cell_overvoltage",
    "cell_undervoltage",
    "pack_overcurrent",
    "cell_overtemperature",
    "cell_undertemperature",
    "isolation_fault",
    "precharge",
    "contactor_weld",
    "leak_interlock",
    "soc_estimate",
    "balancing",
    "can_status",
    "watchdog",
)


# ---------------------------------------------------------------------------
# Generic helpers
# ---------------------------------------------------------------------------


def _round(value: float, digits: int = 3) -> float:
    return round(float(value), digits)


def _close(actual: float, expected: float, rel_tol: float = REL_TOL) -> bool:
    return abs(actual - expected) <= rel_tol * max(1.0, abs(expected))


def _fmt(value: float, digits: int = 2) -> str:
    return f"{value:.{digits}f}"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _check(
    check_id: str,
    name: str,
    passes: bool,
    detail: str,
    required: bool = True,
) -> dict[str, Any]:
    return {
        "id": check_id,
        "name": name,
        "passes": bool(passes),
        "required": bool(required),
        "detail": detail,
    }


def _write_csv(path: Path, columns: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column, "") for column in columns})


def _table(headers: list[str], rows: list[list[str]]) -> list[str]:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(":---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    return lines


# ---------------------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------------------


def _load_params() -> dict[str, Any]:
    raw: object = json.loads(PARAMS_PATH.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise SystemExit(f"{PARAMS_PATH} must contain a JSON object")
    return raw


def _load_list(params: dict[str, Any]) -> list[dict[str, Any]]:
    loads: object = params["loads"]
    if not isinstance(loads, list) or not loads:
        raise SystemExit("loads must be a non-empty list")
    rows: list[dict[str, Any]] = []
    for load in loads:
        if not isinstance(load, dict):
            raise SystemExit("each load must be a JSON object")
        rows.append(load)
    return rows


def _find_load(loads: list[dict[str, Any]], load_id: str) -> dict[str, Any]:
    for load in loads:
        if str(load["id"]) == load_id:
            return load
    raise SystemExit(f"load {load_id} not found in p4_parameters.json")


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------


def _load_profile(loads: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    average_total = sum(float(load["average_w"]) for load in loads)
    peak_total = sum(float(load["peak_w"]) for load in loads)
    rows: list[dict[str, Any]] = []
    for load in loads:
        average = float(load["average_w"])
        peak = float(load["peak_w"])
        rows.append(
            {
                "id": str(load["id"]),
                "subsystem": str(load["subsystem"]),
                "average_w": _round(average),
                "peak_w": _round(peak),
                "average_share_percent": _round(100.0 * average / average_total, 2),
                "peak_share_percent": _round(100.0 * peak / peak_total, 2),
                "basis": str(load["basis"]),
            }
        )
    totals = {
        "average_w": _round(average_total),
        "peak_w": _round(peak_total),
        "peak_to_average_ratio": _round(peak_total / average_total),
        "rows": len(rows),
    }
    return rows, totals


def _mission_energy(
    average_w: float,
    duration_h: float,
    reserve_fraction: float,
    eol_fraction: float,
    bus_voltage_v: float,
) -> dict[str, Any]:
    mission_wh = average_w * duration_h
    derating = (1.0 - reserve_fraction) * eol_fraction
    required_wh = mission_wh / derating
    return {
        "average_power_w": _round(average_w),
        "duration_h": _round(duration_h),
        "mission_energy_wh": _round(mission_wh),
        "reserve_fraction": _round(reserve_fraction),
        "end_of_life_capacity_fraction": _round(eol_fraction),
        "combined_derating_factor": _round(derating),
        "required_installed_energy_wh": _round(required_wh),
        "bus_voltage_v": _round(bus_voltage_v),
        "required_capacity_ah_at_bus_voltage": _round(required_wh / bus_voltage_v),
    }


def _pack_model(
    battery: dict[str, Any],
    reserve_fraction: float,
    eol_fraction: float,
) -> dict[str, Any]:
    series = int(battery["series_cells"])
    parallel = int(battery["parallel_strings"])
    cell_v = float(battery["cell_nominal_v"])
    pack_v = float(battery["pack_nominal_v"])
    capacity = float(battery["capacity_ah"])
    min_v = float(battery["voltage_min_v"])
    max_v = float(battery["voltage_max_v"])
    pack_wh = pack_v * capacity
    usable_wh = pack_wh * (1.0 - reserve_fraction) * eol_fraction
    return {
        "chemistry": str(battery["chemistry"]),
        "series_cells": series,
        "parallel_strings": parallel,
        "cell_nominal_v": _round(cell_v),
        "series_voltage_v": _round(series * cell_v),
        "pack_nominal_v": _round(pack_v),
        "capacity_ah": _round(capacity),
        "nominal_energy_wh": _round(pack_wh),
        "voltage_min_v": _round(min_v),
        "voltage_max_v": _round(max_v),
        "min_cell_voltage_v": _round(min_v / series),
        "max_cell_voltage_v": _round(max_v / series),
        "reserve_fraction": _round(reserve_fraction),
        "reserve_energy_wh": _round(pack_wh * reserve_fraction),
        "end_of_life_capacity_fraction": _round(eol_fraction),
        "usable_energy_wh": _round(usable_wh),
        "bms_continuous_a": _round(float(battery["bms_continuous_a"])),
        "bms_peak_a": _round(float(battery["bms_peak_a"])),
        "cell_max_discharge_c_rate": _round(float(battery["cell_max_discharge_c_rate"])),
    }


def _energy_comparison(
    mission: dict[str, Any],
    pack: dict[str, Any],
    average_w: float,
    duration_h: float,
) -> dict[str, Any]:
    mission_wh = float(mission["mission_energy_wh"])
    usable = float(pack["usable_energy_wh"])
    margin = usable - mission_wh
    endurance_h = usable / average_w
    return {
        "mission_energy_wh": _round(mission_wh),
        "usable_energy_wh": _round(usable),
        "margin_wh": _round(margin),
        "margin_percent_of_mission": _round(100.0 * margin / mission_wh, 2),
        "margin_percent_of_usable": _round(100.0 * margin / usable, 2),
        "passes": margin > 0.0,
        "endurance_h_at_average": _round(endurance_h),
        "endurance_min_at_average": _round(endurance_h * 60.0, 2),
        "endurance_margin_h": _round(endurance_h - duration_h),
    }


def _counter_current(
    counter: dict[str, Any],
    average_total_w: float,
    base_propulsion_w: float,
    duration_h: float,
    reserve_fraction: float,
    eol_fraction: float,
    pack: dict[str, Any],
) -> dict[str, Any]:
    ground = float(counter["ground_speed_m_s"])
    current = float(counter["head_current_m_s"])
    propulsion = float(counter["propulsion_power_w"])
    non_propulsion = average_total_w - base_propulsion_w
    total = non_propulsion + propulsion
    energy = total * duration_h
    derating = (1.0 - reserve_fraction) * eol_fraction
    required = energy / derating
    pack_wh = float(pack["nominal_energy_wh"])
    usable = float(pack["usable_energy_wh"])
    endurance = usable / total
    return {
        "ground_speed_m_s": _round(ground),
        "head_current_m_s": _round(current),
        "through_water_speed_m_s": _round(ground + current),
        "propulsion_power_w": _round(propulsion),
        "non_propulsion_power_w": _round(non_propulsion),
        "total_power_w": _round(total),
        "mission_duration_h": _round(duration_h),
        "mission_energy_wh": _round(energy),
        "combined_derating_factor": _round(derating),
        "required_installed_energy_wh": _round(required),
        "required_capacity_ah_at_pack_voltage": _round(required / float(pack["pack_nominal_v"])),
        "pack_nominal_energy_wh": _round(pack_wh),
        "pack_usable_energy_wh": _round(usable),
        "deficit_vs_required_wh": _round(required - pack_wh),
        "deficit_vs_usable_wh": _round(energy - usable),
        "endurance_h_at_usable": _round(endurance),
        "endurance_fraction_of_mission": _round(endurance / duration_h),
        "feasible": required <= pack_wh,
        "status": "sufficient" if required <= pack_wh else "insufficient",
    }


def _peak_current(
    peak_w: float,
    bus_v: float,
    min_v: float,
    capacity_ah: float,
    bms_continuous_a: float,
    bms_peak_a: float,
    cell_max_c_rate: float,
) -> dict[str, Any]:
    at_nominal = peak_w / bus_v
    at_min = peak_w / min_v
    c_rate = at_min / capacity_ah
    return {
        "peak_power_w": _round(peak_w),
        "bus_voltage_nominal_v": _round(bus_v),
        "current_at_nominal_v_a": _round(at_nominal),
        "pack_min_voltage_v": _round(min_v),
        "current_at_min_v_a": _round(at_min),
        "c_rate_at_min_v": _round(c_rate),
        "bms_continuous_a": _round(bms_continuous_a),
        "bms_peak_a": _round(bms_peak_a),
        "continuous_margin_percent": _round(100.0 * (bms_continuous_a / at_min - 1.0), 2),
        "peak_margin_percent": _round(100.0 * (bms_peak_a / at_min - 1.0), 2),
        "cell_max_discharge_c_rate": _round(cell_max_c_rate),
        "c_rate_ok": c_rate <= cell_max_c_rate,
    }


def _cable_sizing(
    cable: dict[str, Any],
    cases: list[tuple[str, str, float, float]],
) -> dict[str, Any]:
    length = float(cable["one_way_length_m"])
    area = float(cable["conductor_area_mm2"])
    rho = float(cable["copper_resistivity_ohm_mm2_per_m"])
    r_loop = rho * 2.0 * length / area
    r_th = float(cable["thermal_resistance_k_per_w"])
    ambient = float(cable["ambient_c"])
    limit = float(cable["insulation_limit_c"])
    drop_limit = float(cable["voltage_drop_limit_fraction"])
    rows: list[dict[str, Any]] = []
    for case_id, case_name, current, bus_v in cases:
        drop = current * r_loop
        drop_fraction = drop / bus_v
        loss = current * current * r_loop
        rise = loss * r_th
        temperature = ambient + rise
        rows.append(
            {
                "id": case_id,
                "case": case_name,
                "current_a": _round(current),
                "bus_voltage_v": _round(bus_v),
                "current_density_a_per_mm2": _round(current / area),
                "loop_resistance_ohm": _round(r_loop, 6),
                "voltage_drop_v": _round(drop, 4),
                "voltage_drop_percent": _round(100.0 * drop_fraction, 4),
                "loss_w": _round(loss, 4),
                "thermal_resistance_k_per_w": _round(r_th),
                "temperature_rise_k": _round(rise, 3),
                "ambient_c": _round(ambient),
                "conductor_temp_c": _round(temperature, 3),
                "insulation_limit_c": _round(limit),
                "voltage_drop_limit_percent": _round(100.0 * drop_limit, 2),
                "voltage_drop_ok": drop_fraction < drop_limit,
                "temperature_ok": temperature < limit,
            }
        )
    return {
        "description": str(cable["description"]),
        "one_way_length_m": _round(length),
        "loop_length_m": _round(2.0 * length),
        "conductor_area_mm2": _round(area),
        "copper_resistivity_ohm_mm2_per_m": _round(rho, 4),
        "loop_resistance_ohm": _round(r_loop, 6),
        "rows": rows,
    }


def _bms_matrix(bms: dict[str, Any]) -> list[dict[str, Any]]:
    ov = float(bms["cell_overvoltage_v"])
    ov_rec = float(bms["cell_overvoltage_recovery_v"])
    ov_delay = float(bms["overvoltage_delay_s"])
    uv = float(bms["cell_undervoltage_v"])
    uv_rec = float(bms["cell_undervoltage_recovery_v"])
    uv_delay = float(bms["undervoltage_delay_s"])
    oc_d = float(bms["pack_overcurrent_discharge_a"])
    oc_d_delay = float(bms["overcurrent_discharge_delay_ms"])
    oc_c = float(bms["pack_overcurrent_charge_a"])
    oc_c_delay = float(bms["overcurrent_charge_delay_s"])
    sc = float(bms["short_circuit_a"])
    sc_delay = float(bms["short_circuit_delay_ms"])
    ot = float(bms["cell_overtemperature_c"])
    ot_delay = float(bms["overtemperature_delay_s"])
    ut_c = float(bms["cell_undertemperature_charge_c"])
    ut_d = float(bms["cell_undertemperature_discharge_c"])
    iso = float(bms["isolation_fault_kohm"])
    iso_delay = float(bms["isolation_delay_s"])
    pre_t = float(bms["precharge_timeout_s"])
    pre_f = float(bms["precharge_bus_fraction"])
    weld = float(bms["contactor_weld_voltage_v"])
    leak = float(bms["leak_alarm_delay_s"])
    can = float(bms["can_timeout_ms"])
    wd = float(bms["watchdog_timeout_ms"])
    wd_n = int(bms["watchdog_resets_in_window"])
    wd_win = float(bms["watchdog_window_s"])
    soc_warn = float(bms["soc_warning_fraction"])
    soc_res = float(bms["soc_reserve_fraction"])
    bal_v = float(bms["balance_start_v"])
    bal_dv = float(bms["balance_delta_v"])
    bal_off = float(bms["balance_disable_overtemperature_c"])
    payload = "inhibited (fail-closed)"
    return [
        {
            "id": "BMS-01",
            "function_key": "cell_overvoltage",
            "function": "Cell over-voltage",
            "class": "protective",
            "detection": "Independent hardware comparator plus AFE per-cell measurement",
            "threshold": f"any cell >= {ov:.2f} V for {ov_delay:.0f} s",
            "reaction": "Charge disabled, main contactor opened, fault latched",
            "thruster_state": "de-energized",
            "payload_release": payload,
            "recovery": f"Manual reset after all cells < {ov_rec:.2f} V",
        },
        {
            "id": "BMS-02",
            "function_key": "cell_undervoltage",
            "function": "Cell under-voltage",
            "class": "protective",
            "detection": "AFE per-cell measurement",
            "threshold": f"any cell <= {uv:.2f} V for {uv_delay:.0f} s",
            "reaction": "Main contactor opened, fault latched, emergency-ascent reserve retained",
            "thruster_state": "de-energized",
            "payload_release": payload,
            "recovery": f"Manual reset after charge to > {uv_rec:.2f} V",
        },
        {
            "id": "BMS-03",
            "function_key": "pack_overcurrent",
            "function": "Pack over-current",
            "class": "protective",
            "detection": "BMS shunt plus independent hardware comparator",
            "threshold": (
                f"discharge > {oc_d:.0f} A for {oc_d_delay:.0f} ms; "
                f"charge > {oc_c:.0f} A for {oc_c_delay:.0f} s"
            ),
            "reaction": "Main contactor opened, fault latched",
            "thruster_state": "de-energized",
            "payload_release": payload,
            "recovery": "Manual reset after current is below the trip level",
        },
        {
            "id": "BMS-04",
            "function_key": "cell_overtemperature",
            "function": "Cell over-temperature",
            "class": "protective",
            "detection": "Cell NTC sensors",
            "threshold": f"any cell >= {ot:.0f} C for {ot_delay:.0f} s",
            "reaction": "Main contactor opened, charge and discharge inhibited",
            "thruster_state": "de-energized",
            "payload_release": payload,
            "recovery": "Manual reset after all cells are below the warning level",
        },
        {
            "id": "BMS-05",
            "function_key": "cell_undertemperature",
            "function": "Cell under-temperature",
            "class": "protective",
            "detection": "Cell NTC sensors",
            "threshold": (
                f"charge prohibited at <= {ut_c:.0f} C; discharge trip at <= {ut_d:.0f} C"
            ),
            "reaction": (
                f"Charge FET off below {ut_c:.0f} C; main contactor opened below {ut_d:.0f} C"
            ),
            "thruster_state": "de-energized",
            "payload_release": payload,
            "recovery": "Automatic charge inhibit release above 0 C; manual after discharge trip",
        },
        {
            "id": "BMS-06",
            "function_key": "isolation_fault",
            "function": "Isolation fault",
            "class": "protective",
            "detection": "Isolation monitoring between pack terminals and hull",
            "threshold": f"< {iso:.0f} kOhm for {iso_delay:.0f} s",
            "reaction": "Main contactor opened, fault latched",
            "thruster_state": "de-energized",
            "payload_release": payload,
            "recovery": "Manual reset after insulation is restored and inspected",
        },
        {
            "id": "BMS-07",
            "function_key": "precharge",
            "function": "Precharge",
            "class": "protective",
            "detection": "Bus voltage sense during precharge",
            "threshold": (f"bus < {pre_f * 100.0:.0f} % of pack voltage after {pre_t:.1f} s"),
            "reaction": "Precharge FET off, main contactor close inhibited",
            "thruster_state": "de-energized",
            "payload_release": payload,
            "recovery": "Manual reset after the precharge fault is cleared",
        },
        {
            "id": "BMS-08",
            "function_key": "contactor_weld",
            "function": "Contactor weld",
            "class": "protective",
            "detection": "Bus voltage with the contactor commanded open",
            "threshold": f"bus > {weld:.1f} V after the open command",
            "reaction": "Close inhibited, fault latched, alarm to the flight controller",
            "thruster_state": "de-energized",
            "payload_release": payload,
            "recovery": "Manual after contactor replacement and inspection",
        },
        {
            "id": "BMS-09",
            "function_key": "leak_interlock",
            "function": "Leak interlock",
            "class": "protective",
            "detection": "Battery-compartment leak sensor",
            "threshold": f"wet signal for {leak:.0f} s",
            "reaction": "Main contactor opened, fault latched",
            "thruster_state": "de-energized",
            "payload_release": payload,
            "recovery": "Manual after the compartment is dried and the sensor is verified",
        },
        {
            "id": "BMS-10",
            "function_key": "soc_estimate",
            "function": "SOC estimate",
            "class": "advisory",
            "detection": "Coulomb counting with OCV correction",
            "threshold": f"warning at {soc_warn * 100.0:.0f} %; reserve limit at {soc_res * 100.0:.0f} %",
            "reaction": "Mission abort request and controlled ascent at the reserve limit; no payload action",
            "thruster_state": "zero-thrust",
            "payload_release": payload,
            "recovery": "Automatic after recharge above the warning level",
        },
        {
            "id": "BMS-11",
            "function_key": "balancing",
            "function": "Balancing",
            "class": "advisory",
            "detection": "Cell voltage delta at rest or during charge",
            "threshold": (
                f"enable > {bal_v:.2f} V and delta > {bal_dv * 1000.0:.0f} mV; "
                f"disable above {bal_off:.0f} C"
            ),
            "reaction": "Passive balancing enabled; disabled on over-voltage or over-temperature",
            "thruster_state": "unchanged",
            "payload_release": payload,
            "recovery": "Automatic",
        },
        {
            "id": "BMS-12",
            "function_key": "can_status",
            "function": "CAN status",
            "class": "protective",
            "detection": "BMS CAN frames and error counters",
            "threshold": f"no frame for {can:.0f} ms or bus-off",
            "reaction": "Flight-controller failsafe: zero thrust, mission abort, controlled ascent",
            "thruster_state": "zero-thrust",
            "payload_release": payload,
            "recovery": "Automatic on CAN recovery; manual after bus-off",
        },
        {
            "id": "BMS-13",
            "function_key": "watchdog",
            "function": "Watchdog",
            "class": "protective",
            "detection": "BMS hardware watchdog",
            "threshold": f"no kick for {wd:.0f} ms; {wd_n} resets in {wd_win:.0f} s",
            "reaction": "BMS outputs latch off (main contactor open)",
            "thruster_state": "de-energized",
            "payload_release": payload,
            "recovery": "Manual reset",
        },
        {
            "id": "BMS-14",
            "function_key": "short_circuit",
            "function": "Short circuit",
            "class": "protective",
            "detection": "Hardware over-current comparator and main fuse",
            "threshold": f"> {sc:.0f} A",
            "reaction": f"Main contactor opened within {sc_delay:.0f} ms or fuse clears",
            "thruster_state": "de-energized",
            "payload_release": payload,
            "recovery": "Manual after fuse and BMS inspection",
        },
    ]


def _emergency_ascent(emergency: dict[str, Any], reserve_fraction: float) -> dict[str, Any]:
    depth = float(emergency["depth_m"])
    speed = float(emergency["ascent_speed_m_s"])
    power = float(emergency["power_w"])
    duration_s = depth / speed
    raw_wh = power * duration_s / 3600.0
    held_wh = raw_wh / (1.0 - reserve_fraction)
    return {
        "depth_m": _round(depth),
        "ascent_speed_m_s": _round(speed),
        "ascent_duration_s": _round(duration_s, 1),
        "power_w": _round(power),
        "raw_ascent_energy_wh": _round(raw_wh, 3),
        "reserve_fraction": _round(reserve_fraction),
        "held_energy_wh": _round(held_wh, 3),
        "included_in_mission_budget": False,
    }


def _depth_hold(
    depth_hold: dict[str, Any],
    vertical_avg_w: float,
    vertical_peak_w: float,
    duration_h: float,
    mission_energy_wh: float,
) -> dict[str, Any]:
    residual = float(depth_hold["residual_buoyancy_n"])
    correction_v = float(depth_hold["correction_velocity_m_s"])
    current_v = float(depth_hold["vertical_current_m_s"])
    efficiency = float(depth_hold["thruster_efficiency"])
    burst_s = float(depth_hold["peak_burst_duration_s"])
    mission_duty = vertical_avg_w / vertical_peak_w
    hold_power = residual * correction_v / efficiency
    hold_duty = hold_power / vertical_peak_w
    current_power = residual * current_v / efficiency
    current_duty = current_power / vertical_peak_w
    allocation_wh = vertical_avg_w * duration_h
    return {
        "vertical_thruster_average_w": _round(vertical_avg_w),
        "vertical_thruster_peak_w": _round(vertical_peak_w),
        "mission_duty_cycle": _round(mission_duty, 4),
        "residual_buoyancy_n": _round(residual),
        "correction_velocity_m_s": _round(correction_v),
        "vertical_current_m_s": _round(current_v),
        "thruster_efficiency": _round(efficiency),
        "hold_power_w": _round(hold_power),
        "hold_duty_cycle": _round(hold_duty, 5),
        "hold_power_in_vertical_current_w": _round(current_power),
        "hold_duty_cycle_in_vertical_current": _round(current_duty, 5),
        "peak_burst_duration_s": _round(burst_s),
        "peak_burst_energy_wh": _round(vertical_peak_w * burst_s / 3600.0, 4),
        "allocation_4h_wh": _round(allocation_wh),
        "allocation_fraction_of_mission": _round(allocation_wh / mission_energy_wh, 4),
    }


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------


def _build_checks(
    load_totals: dict[str, Any],
    mission: dict[str, Any],
    pack: dict[str, Any],
    comparison: dict[str, Any],
    counter: dict[str, Any],
    peak: dict[str, Any],
    cable: dict[str, Any],
    bms_rows: list[dict[str, Any]],
    bms_safety: dict[str, Any],
    emergency: dict[str, Any],
    depth_hold: dict[str, Any],
    duration_h: float,
) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []
    average = float(load_totals["average_w"])
    peak_w = float(load_totals["peak_w"])
    checks.append(
        _check(
            "CHK-01",
            "Load profile average matches the 268 W design budget",
            _close(average, DESIGN_AVERAGE_LOAD_W),
            f"computed {_fmt(average)} W vs design {_fmt(DESIGN_AVERAGE_LOAD_W)} W",
        )
    )
    checks.append(
        _check(
            "CHK-02",
            "Load profile peak matches the 2440 W design budget",
            _close(peak_w, DESIGN_PEAK_LOAD_W),
            f"computed {_fmt(peak_w)} W vs design {_fmt(DESIGN_PEAK_LOAD_W)} W",
        )
    )
    mission_wh = float(mission["mission_energy_wh"])
    checks.append(
        _check(
            "CHK-03",
            "Mission energy matches 268 W x 4 h = 1072 Wh",
            _close(mission_wh, DESIGN_MISSION_ENERGY_WH),
            f"computed {_fmt(mission_wh)} Wh vs design {_fmt(DESIGN_MISSION_ENERGY_WH)} Wh",
        )
    )
    required_wh = float(mission["required_installed_energy_wh"])
    required_ah = float(mission["required_capacity_ah_at_bus_voltage"])
    checks.append(
        _check(
            "CHK-04",
            "Required installed energy is 1675 Wh (34.9 Ah at 48 V)",
            _close(required_wh, DESIGN_REQUIRED_ENERGY_WH)
            and round(required_ah, 1) == DESIGN_REQUIRED_CAPACITY_AH,
            f"computed {_fmt(required_wh)} Wh = {_fmt(required_ah)} Ah at 48 V",
        )
    )
    pack_wh = float(pack["nominal_energy_wh"])
    series_v = float(pack["series_voltage_v"])
    pack_v = float(pack["pack_nominal_v"])
    checks.append(
        _check(
            "CHK-05",
            "Pack nominal energy is 1924 Wh",
            _close(pack_wh, DESIGN_PACK_ENERGY_WH) and _close(series_v, pack_v, 1e-3),
            f"{int(pack['series_cells'])}S x {_fmt(float(pack['cell_nominal_v']))} V = "
            f"{_fmt(series_v)} V; {_fmt(pack_v)} V x {_fmt(float(pack['capacity_ah']))} Ah = "
            f"{_fmt(pack_wh)} Wh",
        )
    )
    usable_wh = float(pack["usable_energy_wh"])
    checks.append(
        _check(
            "CHK-06",
            "Usable energy is 1231.36 Wh with 20 % reserve and 80 % aging",
            _close(usable_wh, DESIGN_USABLE_ENERGY_WH),
            f"computed {_fmt(usable_wh)} Wh vs design {_fmt(DESIGN_USABLE_ENERGY_WH)} Wh",
        )
    )
    checks.append(
        _check(
            "CHK-07",
            "Nominal mission fits the usable pack energy",
            bool(comparison["passes"]),
            f"mission {_fmt(mission_wh)} Wh <= usable {_fmt(usable_wh)} Wh; "
            f"margin {_fmt(float(comparison['margin_wh']))} Wh "
            f"({_fmt(float(comparison['margin_percent_of_mission']))} %)",
        )
    )
    at_nominal = float(peak["current_at_nominal_v_a"])
    at_min = float(peak["current_at_min_v_a"])
    checks.append(
        _check(
            "CHK-08",
            "Peak current is 50.83 A at 48 V and 61 A at 40 V",
            round(at_nominal, 2) == DESIGN_PEAK_CURRENT_48V_A
            and _close(at_min, DESIGN_PEAK_CURRENT_40V_A),
            f"{_fmt(at_nominal, 3)} A at 48 V; {_fmt(at_min, 3)} A at 40 V",
        )
    )
    bms_continuous = float(peak["bms_continuous_a"])
    checks.append(
        _check(
            "CHK-09",
            "Peak current stays within the BMS continuous rating",
            at_min <= bms_continuous,
            f"{_fmt(at_min)} A peak <= {_fmt(bms_continuous)} A BMS continuous "
            f"({_fmt(float(peak['continuous_margin_percent']))} % margin)",
        )
    )
    checks.append(
        _check(
            "CHK-10",
            "Peak C-rate stays within the cell-selection envelope",
            bool(peak["c_rate_ok"]),
            f"{_fmt(float(peak['c_rate_at_min_v']))} C <= "
            f"{_fmt(float(peak['cell_max_discharge_c_rate']))} C envelope",
        )
    )
    cable_rows = cable["rows"]
    max_drop = max(float(row["voltage_drop_percent"]) for row in cable_rows)
    checks.append(
        _check(
            "CHK-11",
            "Cable voltage drop stays below 3 %",
            all(bool(row["voltage_drop_ok"]) for row in cable_rows),
            f"maximum {max_drop:.4f} % < 3.0000 %",
        )
    )
    max_temp = max(float(row["conductor_temp_c"]) for row in cable_rows)
    checks.append(
        _check(
            "CHK-12",
            "Cable conductor temperature stays below the insulation limit",
            all(bool(row["temperature_ok"]) for row in cable_rows),
            f"maximum {_fmt(max_temp)} C < {_fmt(float(cable_rows[0]['insulation_limit_c']), 0)} C",
        )
    )
    held_wh = float(emergency["held_energy_wh"])
    checks.append(
        _check(
            "CHK-13",
            "Emergency ascent energy is held in reserve and excluded from the mission budget",
            (not bool(emergency["included_in_mission_budget"]))
            and held_wh <= float(pack["reserve_energy_wh"]),
            f"{_fmt(float(emergency['raw_ascent_energy_wh']), 3)} Wh raw / "
            f"{_fmt(held_wh, 3)} Wh held <= "
            f"{_fmt(float(pack['reserve_energy_wh']))} Wh reserve; not in the "
            f"{_fmt(mission_wh)} Wh mission budget",
        )
    )
    missing = [
        key for key in REQUIRED_BMS_FUNCTIONS if key not in bms_safety["required_functions_present"]
    ]
    checks.append(
        _check(
            "CHK-14",
            "BMS matrix covers all required protection functions",
            len(bms_rows) >= 12 and not missing,
            f"{len(bms_rows)} rows; missing functions: {', '.join(missing) if missing else 'none'}",
        )
    )
    checks.append(
        _check(
            "CHK-15",
            "BMS actuator effects are safe (no payload release, thrusters safe)",
            bool(bms_safety["all_payload_release_inhibited"])
            and bool(bms_safety["protective_rows_with_safe_thruster_state"]),
            f"payload release inhibited in all {len(bms_rows)} rows: "
            f"{bms_safety['all_payload_release_inhibited']}; "
            f"{bms_safety['protective_rows']} protective rows with a safe thruster state: "
            f"{bms_safety['protective_rows_with_safe_thruster_state']}",
        )
    )
    max_duty = max(
        float(depth_hold["hold_duty_cycle"]),
        float(depth_hold["hold_duty_cycle_in_vertical_current"]),
    )
    mission_duty = float(depth_hold["mission_duty_cycle"])
    checks.append(
        _check(
            "CHK-16",
            "Depth-hold duty cycle stays within the vertical-thruster allocation",
            max_duty <= mission_duty <= 1.0,
            f"mission duty {mission_duty * 100.0:.2f} %; worst-case hold duty "
            f"{max_duty * 100.0:.2f} %",
        )
    )
    endurance_h = float(comparison["endurance_h_at_average"])
    checks.append(
        _check(
            "CHK-17",
            "Usable energy supports the 4 h mission at average load",
            endurance_h >= duration_h,
            f"endurance {_fmt(endurance_h)} h >= {_fmt(duration_h)} h",
        )
    )
    insufficient = float(counter["required_installed_energy_wh"]) > float(
        counter["pack_nominal_energy_wh"]
    )
    checks.append(
        _check(
            "LIM-01",
            "Limitation: counter-current scenario is correctly detected as insufficient",
            insufficient and str(counter["status"]) == "insufficient",
            f"required {_fmt(float(counter['required_installed_energy_wh']))} Wh > pack "
            f"{_fmt(float(counter['pack_nominal_energy_wh']))} Wh; deficit "
            f"{_fmt(float(counter['deficit_vs_required_wh']))} Wh",
            required=False,
        )
    )
    return checks


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------


def _render_report(results: dict[str, Any]) -> str:
    vehicle = results["vehicle"]
    load = results["load_profile"]
    mission = results["mission_energy"]
    pack = results["battery_pack"]
    comparison = results["pack_comparison"]
    counter = results["counter_current"]
    peak = results["peak_current"]
    cable = results["cable"]
    bms = results["bms"]
    emergency = results["emergency_ascent"]
    depth_hold = results["depth_hold"]
    checks = results["checks"]
    summary = results["summary"]
    hash_value = str(results["inputs"]["parameters_sha256"])

    lines: list[str] = [
        "# P4 Power and Energy Preliminary Analysis - Industrial Survey AUV",
        "",
        f"- **Vehicle:** {vehicle['name']} ({vehicle['scope']})",
        f"- **Design point:** {_fmt(float(vehicle['operating_depth_m']), 0)} m depth, "
        f"{_fmt(float(vehicle['mission_duration_h']))} h mission, "
        f"{_fmt(float(vehicle['bus_voltage_nominal_v']), 0)} V nominal bus",
        f"- **Status:** `{summary['status']}` - preliminary analytical budget only",
        f"- **Parameters SHA-256:** `{hash_value}`",
        "",
        "## 1. Purpose",
        "",
        "Preliminary power and energy budget for a civil industrial survey AUV. The analysis "
        "sizes the battery against a 4 h mission, checks the peak currents, sizes the main "
        "cable, defines the BMS protection matrix, reserves emergency-ascent energy and "
        "estimates the depth-hold duty cycle.",
        "",
        "## 2. Inputs",
        "",
        "All inputs and assumptions are in `data/p4_parameters.json`: the 12-subsystem load "
        "profile, the 13S Li-ion pack, the 20 % reserve / 80 % end-of-life policy, the "
        "counter-current scenario, the 10 mm2 copper cable, the BMS thresholds and the "
        "emergency-ascent and depth-hold assumptions. No supplier datasheet, bench measurement "
        "or test result is used.",
        "",
        "## 3. Method",
        "",
        "The script `analysis/run_p4_analysis.py` (Python standard library) sums the load "
        "profile, applies the reserve and aging factors, compares the mission energy with the "
        "pack, evaluates the counter-current scenario, computes the peak currents, applies a "
        "lumped cable resistance and thermal model, assembles the BMS matrix, reserves the "
        "emergency-ascent energy and estimates the depth-hold duty cycle. It then runs the "
        "check list and writes the JSON and CSV tables. It exits non-zero if a required check "
        "fails; the counter-current insufficiency is a documented limitation, not a failure.",
        "",
        "## 4. Load profile",
        "",
    ]
    load_rows: list[list[str]] = [
        [
            str(row["subsystem"]),
            _fmt(float(row["average_w"])),
            _fmt(float(row["peak_w"])),
            f"{float(row['average_share_percent']):.2f} %",
            f"{float(row['peak_share_percent']):.2f} %",
        ]
        for row in load["rows"]
    ]
    load_rows.append(
        [
            "**Total**",
            f"**{_fmt(float(load['totals']['average_w']))}**",
            f"**{_fmt(float(load['totals']['peak_w']))}**",
            "**100.00 %**",
            "**100.00 %**",
        ]
    )
    lines += _table(
        ["Subsystem", "Average (W)", "Peak (W)", "Average share", "Peak share"], load_rows
    )
    lines += [
        "",
        f"Peak-to-average ratio: {_fmt(float(load['totals']['peak_to_average_ratio']))}.",
        "",
        "## 5. Mission energy",
        "",
        f"- Average load: **{_fmt(float(mission['average_power_w']))} W** for "
        f"{_fmt(float(mission['duration_h']))} h.",
        f"- Mission energy: {_fmt(float(mission['average_power_w']))} W x "
        f"{_fmt(float(mission['duration_h']))} h = "
        f"**{_fmt(float(mission['mission_energy_wh']))} Wh**.",
        f"- With {float(mission['reserve_fraction']) * 100.0:.0f} % reserve and "
        f"{float(mission['end_of_life_capacity_fraction']) * 100.0:.0f} % end-of-life capacity: "
        f"{_fmt(float(mission['mission_energy_wh']))} / "
        f"({1.0 - float(mission['reserve_fraction']):.1f} x "
        f"{float(mission['end_of_life_capacity_fraction']):.1f}) = "
        f"**{_fmt(float(mission['required_installed_energy_wh']))} Wh** = "
        f"**{_fmt(float(mission['required_capacity_ah_at_bus_voltage']), 2)} Ah** at "
        f"{_fmt(float(mission['bus_voltage_v']), 0)} V.",
        "",
        "## 6. Pack comparison",
        "",
    ]
    lines += _table(
        ["Quantity", "Value"],
        [
            [
                "Configuration",
                f"{int(pack['series_cells'])}S{int(pack['parallel_strings'])}P {pack['chemistry']}",
            ],
            [
                "Nominal voltage",
                f"{_fmt(float(pack['pack_nominal_v']))} V "
                f"({int(pack['series_cells'])} x {_fmt(float(pack['cell_nominal_v']))} V)",
            ],
            ["Capacity", f"{_fmt(float(pack['capacity_ah']))} Ah"],
            ["Nominal energy", f"{_fmt(float(pack['nominal_energy_wh']))} Wh"],
            [
                f"Reserve ({float(pack['reserve_fraction']) * 100.0:.0f} % of nominal)",
                f"{_fmt(float(pack['reserve_energy_wh']))} Wh",
            ],
            [
                "Usable (reserve x end-of-life)",
                f"{_fmt(float(pack['usable_energy_wh']))} Wh",
            ],
            ["Mission energy", f"{_fmt(float(comparison['mission_energy_wh']))} Wh"],
            [
                "Margin",
                f"+{_fmt(float(comparison['margin_wh']))} Wh "
                f"(+{_fmt(float(comparison['margin_percent_of_mission']))} % of mission, "
                f"+{_fmt(float(comparison['margin_percent_of_usable']))} % of usable)",
            ],
            [
                "Endurance at average load",
                f"{_fmt(float(comparison['endurance_h_at_average']))} h "
                f"({_fmt(float(comparison['endurance_min_at_average']), 1)} min)",
            ],
            [
                "Nominal mission",
                "**PASS**" if bool(comparison["passes"]) else "**FAIL**",
            ],
        ],
    )
    lines += [
        "",
        "## 7. Counter-current limitation",
        "",
        f"**Status: {counter['status']}.**",
        "",
        f"- Through-water speed: {_fmt(float(counter['ground_speed_m_s']), 1)} m/s ground "
        f"speed + {_fmt(float(counter['head_current_m_s']), 1)} m/s head current = "
        f"{_fmt(float(counter['through_water_speed_m_s']), 1)} m/s.",
        f"- Propulsion {_fmt(float(counter['propulsion_power_w']))} W + non-propulsion "
        f"{_fmt(float(counter['non_propulsion_power_w']))} W = "
        f"**{_fmt(float(counter['total_power_w']))} W**.",
        f"- Mission energy: {_fmt(float(counter['total_power_w']))} W x "
        f"{_fmt(float(counter['mission_duration_h']))} h = "
        f"**{_fmt(float(counter['mission_energy_wh']))} Wh**.",
        f"- Required installed with reserve and aging: "
        f"{_fmt(float(counter['mission_energy_wh']))} / "
        f"{_fmt(float(counter['combined_derating_factor']))} = "
        f"**{_fmt(float(counter['required_installed_energy_wh']))} Wh** "
        f"({_fmt(float(counter['required_capacity_ah_at_pack_voltage']))} Ah at "
        f"{_fmt(float(pack['pack_nominal_v']))} V).",
        f"- 13S 40 Ah pack: {_fmt(float(counter['pack_nominal_energy_wh']))} Wh nominal, "
        f"{_fmt(float(counter['pack_usable_energy_wh']))} Wh usable. "
        f"**Deficit {_fmt(float(counter['deficit_vs_required_wh']))} Wh vs required and "
        f"{_fmt(float(counter['deficit_vs_usable_wh']))} Wh vs usable.**",
        f"- Endurance at {_fmt(float(counter['total_power_w']))} W: "
        f"{_fmt(float(counter['endurance_h_at_usable']))} h "
        f"({_fmt(float(counter['endurance_fraction_of_mission']) * 100.0, 1)} % of the 4 h "
        "mission).",
        "",
        "The 4 h mission is **not achievable** against this current with the 40 Ah pack. "
        "Options are a shorter mission (<= the endurance above), a lower ground speed, or a "
        "larger pack (>= the required installed energy above). No margin claim is made for "
        "this scenario; it is recorded as a limitation.",
        "",
        "## 8. Peak current",
        "",
        f"- {_fmt(float(peak['peak_power_w']), 0)} W / "
        f"{_fmt(float(peak['bus_voltage_nominal_v']), 0)} V = "
        f"**{_fmt(float(peak['current_at_nominal_v_a']))} A**.",
        f"- {_fmt(float(peak['peak_power_w']), 0)} W / "
        f"{_fmt(float(peak['pack_min_voltage_v']), 0)} V minimum = "
        f"**{_fmt(float(peak['current_at_min_v_a']))} A**.",
        f"- C-rate at minimum voltage: {_fmt(float(peak['c_rate_at_min_v']))} C vs "
        f"{_fmt(float(peak['cell_max_discharge_c_rate']))} C envelope.",
        f"- BMS {_fmt(float(peak['bms_continuous_a']))} A continuous: "
        f"{_fmt(float(peak['continuous_margin_percent']))} % margin; "
        f"{_fmt(float(peak['bms_peak_a']))} A peak: "
        f"{_fmt(float(peak['peak_margin_percent']))} % margin.",
        "",
        "## 9. Cable sizing",
        "",
        f"Loop resistance = {_fmt(float(cable['copper_resistivity_ohm_mm2_per_m']), 4)} "
        f"ohm.mm2/m x {_fmt(float(cable['loop_length_m']), 1)} m / "
        f"{_fmt(float(cable['conductor_area_mm2']), 1)} mm2 = "
        f"**{_fmt(float(cable['loop_resistance_ohm']), 4)} ohm**. "
        f"Thermal resistance assumption: "
        f"{_fmt(float(cable['rows'][0]['thermal_resistance_k_per_w']))} K/W lumped.",
        "",
    ]
    lines += _table(
        [
            "ID",
            "Case",
            "Current (A)",
            "Bus (V)",
            "Drop (V)",
            "Drop (%)",
            "Loss (W)",
            "Rise (K)",
            "Conductor (C)",
            "Result",
        ],
        [
            [
                str(row["id"]),
                str(row["case"]),
                _fmt(float(row["current_a"])),
                _fmt(float(row["bus_voltage_v"]), 0),
                _fmt(float(row["voltage_drop_v"]), 4),
                f"{float(row['voltage_drop_percent']):.4f}",
                _fmt(float(row["loss_w"])),
                _fmt(float(row["temperature_rise_k"])),
                _fmt(float(row["conductor_temp_c"])),
                "PASS" if bool(row["voltage_drop_ok"]) and bool(row["temperature_ok"]) else "FAIL",
            ]
            for row in cable["rows"]
        ],
    )
    lines += [
        "",
        f"All cases keep the voltage drop below "
        f"{_fmt(float(cable['rows'][0]['voltage_drop_limit_percent']))} % and the conductor "
        f"below {_fmt(float(cable['rows'][0]['insulation_limit_c']), 0)} C.",
        "",
        "## 10. BMS protection matrix",
        "",
        f"{bms['safety']['rows']} rows; every row keeps the payload release inhibited and the "
        "protective rows drive the thrusters to a de-energized or zero-thrust state. "
        "The BMS never actuates the payload release.",
        "",
    ]
    lines += _table(
        ["ID", "Function", "Threshold", "Reaction", "Thruster state"],
        [
            [
                str(row["id"]),
                str(row["function"]),
                str(row["threshold"]),
                str(row["reaction"]),
                str(row["thruster_state"]),
            ]
            for row in bms["matrix"]
        ],
    )
    lines += [
        "",
        "## 11. Emergency ascent reserve",
        "",
        f"{_fmt(float(emergency['depth_m']), 0)} m / "
        f"{_fmt(float(emergency['ascent_speed_m_s']), 1)} m/s = "
        f"{_fmt(float(emergency['ascent_duration_s']), 1)} s; "
        f"{_fmt(float(emergency['power_w']), 0)} W x "
        f"{_fmt(float(emergency['ascent_duration_s']), 1)} s = "
        f"**{_fmt(float(emergency['raw_ascent_energy_wh']), 3)} Wh** "
        f"(about 2.3 Wh). With the reserve policy: "
        f"**{_fmt(float(emergency['held_energy_wh']), 3)} Wh held**. "
        "This energy is held in the pack reserve and excluded from the mission budget.",
        "",
        "## 12. Depth-hold duty cycle",
        "",
        f"- Vertical/balance allocation: "
        f"{_fmt(float(depth_hold['vertical_thruster_average_w']))} W average / "
        f"{_fmt(float(depth_hold['vertical_thruster_peak_w']))} W peak = "
        f"**{float(depth_hold['mission_duty_cycle']) * 100.0:.2f} %** mission duty.",
        f"- Hold power ({_fmt(float(depth_hold['residual_buoyancy_n']))} N residual "
        f"buoyancy, {_fmt(float(depth_hold['correction_velocity_m_s']))} m/s correction, "
        f"{float(depth_hold['thruster_efficiency']) * 100.0:.0f} % efficiency): "
        f"{_fmt(float(depth_hold['hold_power_w']))} W = "
        f"**{float(depth_hold['hold_duty_cycle']) * 100.0:.2f} %** duty.",
        f"- In a {_fmt(float(depth_hold['vertical_current_m_s']), 1)} m/s vertical current: "
        f"{_fmt(float(depth_hold['hold_power_in_vertical_current_w']))} W = "
        f"**{float(depth_hold['hold_duty_cycle_in_vertical_current']) * 100.0:.2f} %** duty.",
        f"- 10 s peak burst: {_fmt(float(depth_hold['peak_burst_energy_wh']), 2)} Wh; 4 h "
        f"allocation: {_fmt(float(depth_hold['allocation_4h_wh']))} Wh "
        f"({float(depth_hold['allocation_fraction_of_mission']) * 100.0:.2f} % of mission energy).",
        "",
        "## 13. Checks",
        "",
    ]
    lines += _table(
        ["ID", "Check", "Result", "Detail"],
        [
            [
                str(check["id"]),
                str(check["name"]),
                (
                    "PASS"
                    if bool(check["passes"]) and bool(check["required"])
                    else (
                        "PASS (limitation)"
                        if bool(check["passes"])
                        else ("FAIL" if bool(check["required"]) else "FAIL (limitation)")
                    )
                ),
                str(check["detail"]),
            ]
            for check in checks
        ],
    )
    lines += [
        "",
        f"Required checks failed: "
        f"{', '.join(str(item) for item in summary['required_checks_failed']) or 'none'}.",
        "",
        "## 14. Honesty boundary",
        "",
        "This is a **preliminary analytical power budget only**. No battery abuse test, no "
        "thermal chamber test and no EMC test was performed. No bench, HIL, sea-trial or "
        "supplier-datasheet verification was performed either. The BMS matrix is a design "
        "allocation, not validated hardware; the cable thermal model is a lumped estimate "
        "without CFD; the depth-hold and counter-current powers are preliminary design "
        "assumptions. No certification, qualification, type approval or production release is "
        "claimed. Every number is a deterministic host-side calculation from "
        "`data/p4_parameters.json`.",
        "",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> int:
    params = _load_params()
    vehicle = params["vehicle"]
    policy = params["energy_policy"]
    battery = params["battery"]
    cable_params = params["cable"]
    duration_h = float(vehicle["mission_duration_h"])
    bus_v = float(vehicle["bus_voltage_nominal_v"])
    min_v = float(battery["voltage_min_v"])
    reserve = float(policy["reserve_fraction"])
    eol = float(policy["end_of_life_capacity_fraction"])

    loads = _load_list(params)
    load_rows, load_totals = _load_profile(loads)
    average_w = float(load_totals["average_w"])
    peak_w = float(load_totals["peak_w"])

    mission = _mission_energy(average_w, duration_h, reserve, eol, bus_v)
    pack = _pack_model(battery, reserve, eol)
    comparison = _energy_comparison(mission, pack, average_w, duration_h)

    propulsion = _find_load(loads, "main-propulsion")
    counter = _counter_current(
        params["counter_current"],
        average_w,
        float(propulsion["average_w"]),
        duration_h,
        reserve,
        eol,
        pack,
    )
    peak = _peak_current(
        peak_w,
        bus_v,
        min_v,
        float(battery["capacity_ah"]),
        float(battery["bms_continuous_a"]),
        float(battery["bms_peak_a"]),
        float(battery["cell_max_discharge_c_rate"]),
    )
    cable = _cable_sizing(
        cable_params,
        [
            ("CBL-01", "Average mission load", average_w / bus_v, bus_v),
            ("CBL-02", "Peak at 48 V nominal", peak_w / bus_v, bus_v),
            (
                "CBL-03",
                "Specified 60 A sizing case",
                float(cable_params["design_current_a"]),
                bus_v,
            ),
            ("CBL-04", "Peak at 40 V pack minimum", peak_w / min_v, min_v),
        ],
    )
    bms_rows = _bms_matrix(params["bms"])
    present = [str(row["function_key"]) for row in bms_rows]
    required_present = [key for key in REQUIRED_BMS_FUNCTIONS if key in present]
    protective_rows = [row for row in bms_rows if str(row["class"]) == "protective"]
    bms_safety = {
        "rows": len(bms_rows),
        "required_functions": list(REQUIRED_BMS_FUNCTIONS),
        "required_functions_present": required_present,
        "all_required_functions_present": len(required_present) == len(REQUIRED_BMS_FUNCTIONS),
        "all_payload_release_inhibited": all(
            str(row["payload_release"]).startswith("inhibited") for row in bms_rows
        ),
        "protective_rows": len(protective_rows),
        "protective_rows_with_safe_thruster_state": all(
            str(row["thruster_state"]) in SAFE_THRUSTER_STATES for row in protective_rows
        ),
        "invariant": (
            "The BMS never commands payload release; on a protective trip propulsion and "
            "vertical thrusters are de-energized or commanded to zero thrust."
        ),
    }
    emergency = _emergency_ascent(params["emergency_ascent"], reserve)
    vertical = _find_load(loads, "vertical-balance-thrusters")
    depth_hold = _depth_hold(
        params["depth_hold"],
        float(vertical["average_w"]),
        float(vertical["peak_w"]),
        duration_h,
        float(mission["mission_energy_wh"]),
    )

    checks = _build_checks(
        load_totals,
        mission,
        pack,
        comparison,
        counter,
        peak,
        cable,
        bms_rows,
        bms_safety,
        emergency,
        depth_hold,
        duration_h,
    )
    required_checks = [check for check in checks if bool(check["required"])]
    failed = [str(check["id"]) for check in required_checks if not bool(check["passes"])]
    overall_pass = not failed
    if overall_pass and str(counter["status"]) == "insufficient":
        status = "PASS_WITH_LIMITATION"
    elif overall_pass:
        status = "PASS"
    else:
        status = "FAIL"

    summary: dict[str, Any] = {
        "status": status,
        "average_load_w": average_w,
        "peak_load_w": peak_w,
        "mission_energy_wh": float(mission["mission_energy_wh"]),
        "required_installed_energy_wh": float(mission["required_installed_energy_wh"]),
        "pack_nominal_energy_wh": float(pack["nominal_energy_wh"]),
        "pack_usable_energy_wh": float(pack["usable_energy_wh"]),
        "nominal_margin_wh": float(comparison["margin_wh"]),
        "nominal_margin_percent": float(comparison["margin_percent_of_mission"]),
        "peak_current_48v_a": float(peak["current_at_nominal_v_a"]),
        "peak_current_40v_a": float(peak["current_at_min_v_a"]),
        "cable_max_drop_percent": max(float(row["voltage_drop_percent"]) for row in cable["rows"]),
        "cable_max_conductor_temp_c": max(float(row["conductor_temp_c"]) for row in cable["rows"]),
        "counter_current_total_w": float(counter["total_power_w"]),
        "counter_current_required_wh": float(counter["required_installed_energy_wh"]),
        "counter_current_status": str(counter["status"]),
        "emergency_ascent_held_wh": float(emergency["held_energy_wh"]),
        "depth_hold_mission_duty_cycle": float(depth_hold["mission_duty_cycle"]),
        "checks_total": len(checks),
        "checks_passed": sum(1 for check in checks if bool(check["passes"])),
        "required_checks_failed": failed,
        "overall_pass": overall_pass,
    }

    results: dict[str, Any] = {
        "schema": "p4-auv-power-results/1.0",
        "module": str(params["module"]),
        "vehicle": {
            "name": str(vehicle["name"]),
            "scope": str(vehicle["scope"]),
            "operating_depth_m": _round(float(vehicle["operating_depth_m"])),
            "mission_duration_h": _round(duration_h),
            "bus_voltage_nominal_v": _round(bus_v),
        },
        "status": status,
        "inputs": {"parameters_sha256": _sha256(PARAMS_PATH)},
        "load_profile": {"rows": load_rows, "totals": load_totals},
        "mission_energy": mission,
        "battery_pack": pack,
        "pack_comparison": comparison,
        "counter_current": counter,
        "peak_current": peak,
        "cable": cable,
        "bms": {"matrix": bms_rows, "safety": bms_safety},
        "emergency_ascent": emergency,
        "depth_hold": depth_hold,
        "checks": checks,
        "summary": summary,
        "limitations": [
            (
                "The counter-current scenario (1.5 m/s ground speed against 0.5 m/s head "
                f"current) needs {_fmt(float(counter['required_installed_energy_wh']))} Wh "
                f"installed against a {_fmt(float(counter['pack_nominal_energy_wh']))} Wh "
                "pack; the 4 h mission is not achievable in that condition without a larger "
                "pack or a shorter mission."
            )
        ],
    }

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    _write_csv(
        LOAD_PROFILE_CSV,
        [
            "id",
            "subsystem",
            "average_w",
            "peak_w",
            "average_share_percent",
            "peak_share_percent",
        ],
        load_rows,
    )
    _write_csv(
        BATTERY_MATRIX_CSV,
        [
            "id",
            "function_key",
            "function",
            "class",
            "detection",
            "threshold",
            "reaction",
            "thruster_state",
            "payload_release",
            "recovery",
        ],
        bms_rows,
    )
    _write_csv(
        CABLE_SIZING_CSV,
        [
            "id",
            "case",
            "current_a",
            "bus_voltage_v",
            "current_density_a_per_mm2",
            "loop_resistance_ohm",
            "voltage_drop_v",
            "voltage_drop_percent",
            "loss_w",
            "thermal_resistance_k_per_w",
            "temperature_rise_k",
            "ambient_c",
            "conductor_temp_c",
            "insulation_limit_c",
            "voltage_drop_limit_percent",
            "voltage_drop_ok",
            "temperature_ok",
        ],
        cable["rows"],
    )
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(_render_report(results), encoding="utf-8")

    print(f"P4 AUV power analysis: {status}")
    print(f"  load: {_fmt(average_w)} W average / {_fmt(peak_w)} W peak")
    print(
        f"  mission: {_fmt(float(mission['mission_energy_wh']))} Wh, required "
        f"{_fmt(float(mission['required_installed_energy_wh']))} Wh "
        f"({_fmt(float(mission['required_capacity_ah_at_bus_voltage']))} Ah @ 48 V)"
    )
    print(
        f"  pack: {_fmt(float(pack['nominal_energy_wh']))} Wh, usable "
        f"{_fmt(float(pack['usable_energy_wh']))} Wh, margin "
        f"{_fmt(float(comparison['margin_wh']))} Wh"
    )
    print(
        f"  counter-current: {_fmt(float(counter['required_installed_energy_wh']))} Wh "
        f"required > {_fmt(float(counter['pack_nominal_energy_wh']))} Wh pack "
        f"({counter['status']})"
    )
    print(
        f"  peak current: {_fmt(float(peak['current_at_nominal_v_a']))} A @ 48 V / "
        f"{_fmt(float(peak['current_at_min_v_a']))} A @ 40 V"
    )
    print(
        f"  cable: max drop {max(float(row['voltage_drop_percent']) for row in cable['rows']):.4f} %, "
        f"max conductor {max(float(row['conductor_temp_c']) for row in cable['rows']):.2f} C"
    )
    print(f"  checks: {summary['checks_passed']}/{summary['checks_total']} passed")
    return 0 if overall_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
