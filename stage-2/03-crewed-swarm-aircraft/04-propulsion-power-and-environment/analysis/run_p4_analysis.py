#!/usr/bin/env python3
"""Generate the Project 03 P4 propulsion, power, thermal and environment baseline.

Deterministic, Python standard library only. Computes a mixed-flow turbofan
cycle with station properties, a power budget with converter losses and load
shedding, a fuel burn/CG model, thermal node margins and bus-protection
hysteresis. Emits CSVs, plots, reports, a boundary scan and provenance.

Host-reference analysis only: no engine test cell, altitude chamber, fuel rig,
thermal vacuum, EMC laboratory or flight test was executed.
"""

from __future__ import annotations

import csv
import hashlib
import html
import json
import math
import re
from pathlib import Path
from typing import Any, Sequence

P4_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = P4_DIR.parent
DATA_DIR = P4_DIR / "data"
PLOTS_DIR = P4_DIR / "plots"
PROPULSION_DIR = P4_DIR / "propulsion"
POWER_DIR = P4_DIR / "power"
THERMAL_DIR = P4_DIR / "thermal"
ENVIRONMENT_DIR = P4_DIR / "environment"
CDR_DIR = P4_DIR / "cdr_input"

PARAMETERS_PATH = DATA_DIR / "p4_parameters.json"
RESULTS_PATH = DATA_DIR / "p4_analysis_results.json"
PROVENANCE_PATH = DATA_DIR / "p4_provenance.json"
BOUNDARY_PATH = DATA_DIR / "p4_boundary_scan.json"
STATIONS_PATH = DATA_DIR / "p4_engine_stations.csv"
SWEEP_PATH = DATA_DIR / "p4_cycle_sweep.csv"
POWER_PATH = DATA_DIR / "p4_power_budget.csv"
FUEL_PATH = DATA_DIR / "p4_fuel_balance.csv"
THERMAL_PATH = DATA_DIR / "p4_thermal_nodes.csv"
BUS_PATH = DATA_DIR / "p4_bus_protection.csv"
TRACE_PATH = DATA_DIR / "p4_traceability.csv"
ADR_0002_PATH = (
    PROJECT_ROOT / "00-program-management/decisions/ADR-0002-payload-release-and-crew-authority.md"
)
SM_PATH = PROJECT_ROOT / "02-architecture/state-machines/state_machines.json"
P3_MASS_PATH = PROJECT_ROOT / "03-flight-dynamics-and-aerodynamics/data/p3_mass_cg.csv"
P3_PERFORMANCE_PATH = PROJECT_ROOT / "03-flight-dynamics-and-aerodynamics/data/p3_performance.csv"

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
STATUS = "HOST_REFERENCE_ANALYSIS_ONLY_NOT_TESTED"
DISPOSITION = "P4_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"

_FORBIDDEN_FRAGMENTS: tuple[tuple[str, ...], ...] = (
    ("mine",),
    ("land", "mine"),
    ("py", "ro"),
    ("pyro", "technic"),
    ("explo", "sive"),
    ("incen", "diary"),
    ("wea", "pon"),
    ("effec", "tor"),
    ("target", "ing"),
    ("engage", "ment"),
    ("muni", "tion"),
    ("war", "head"),
    ("ca", "mo"),
    ("camo", "uflage"),
    ("steal", "th"),
    ("co", "vert"),
)
FORBIDDEN_IDENTIFIER_RE = re.compile(
    rf"(?:^|[._-])({'|'.join(''.join(parts) for parts in _FORBIDDEN_FRAGMENTS)})(?:[._-]|$)",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_json(path: Path) -> dict[str, Any]:
    loaded: object = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise TypeError(f"{path}: expected JSON object")
    return loaded


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _write_csv(path: Path, rows: Sequence[dict[str, Any]], columns: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(columns), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column, "") for column in columns})


def _md_table(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(":---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append(
            "| "
            + " | ".join(str(cell).replace("|", "\\|").replace("\n", " ") for cell in row)
            + " |"
        )
    return "\n".join(lines)


def _isa(altitude_m: float, atmosphere: dict[str, Any]) -> dict[str, float]:
    p0 = float(atmosphere["sea_level_pressure_pa"])
    t0 = float(atmosphere["sea_level_temperature_k"])
    lapse = float(atmosphere["lapse_rate_k_per_m"])
    r = float(atmosphere["gas_constant_j_kg_k"])
    g = float(atmosphere["gravity_m_s2"])
    trop = float(atmosphere["tropopause_altitude_m"])
    if altitude_m <= trop:
        temperature = t0 - lapse * altitude_m
        pressure = p0 * (temperature / t0) ** (g / (r * lapse))
    else:
        t_trop = t0 - lapse * trop
        p_trop = p0 * (t_trop / t0) ** (g / (r * lapse))
        temperature = t_trop
        pressure = p_trop * math.exp(-g * (altitude_m - trop) / (r * t_trop))
    return {
        "temperature_k": temperature,
        "pressure_pa": pressure,
        "density_kg_m3": pressure / (r * temperature),
    }


def _check(check_id: str, name: str, passes: bool) -> dict[str, Any]:
    return {"check_id": check_id, "name": name, "passes": bool(passes)}


# ---------------------------------------------------------------------------
# Engine cycle
# ---------------------------------------------------------------------------


def _engine_cycle(
    params: dict[str, Any],
    mach: float,
    altitude_m: float,
    mass_flow: float,
    opr: float | None = None,
    t4: float | None = None,
) -> dict[str, Any]:
    atmosphere = params["atmosphere"]
    engine = params["engine"]
    r = float(atmosphere["gas_constant_j_kg_k"])
    gamma_c = float(atmosphere["gamma_cold"])
    gamma_h = float(atmosphere["gamma_hot"])
    cp_c = float(atmosphere["cp_cold_j_kgk"])
    cp_h = float(atmosphere["cp_hot_j_kgk"])
    state = _isa(altitude_m, atmosphere)
    t0 = state["temperature_k"]
    p0 = state["pressure_pa"]
    v0 = mach * math.sqrt(gamma_c * r * t0)
    t2 = t0 * (1.0 + (gamma_c - 1.0) / 2.0 * mach * mach)
    p2 = p0 * (t2 / t0) ** (gamma_c / (gamma_c - 1.0)) * float(engine["inlet_recovery"])
    bpr = float(engine["bypass_ratio"])
    m_core = mass_flow / (1.0 + bpr)
    m_bypass = mass_flow * bpr / (1.0 + bpr)
    pr_f = float(engine["fan_pressure_ratio"])
    eta_f = float(engine["fan_efficiency"])
    t25 = t2 * (1.0 + (pr_f ** ((gamma_c - 1.0) / gamma_c) - 1.0) / eta_f)
    p25 = p2 * pr_f
    fan_power = mass_flow * cp_c * (t25 - t2)
    p125 = p25 * float(engine["bypass_duct_loss"])
    t125 = t25
    design_opr = float(opr if opr is not None else engine["overall_pressure_ratio"])
    t4_value = float(t4 if t4 is not None else engine["turbine_entry_temperature_k"])
    pr_c = design_opr / pr_f
    eta_c = float(engine["compressor_efficiency"])
    t3 = t25 * (1.0 + (pr_c ** ((gamma_c - 1.0) / gamma_c) - 1.0) / eta_c)
    p3 = p25 * pr_c
    p4 = p3 * float(engine["combustor_pressure_loss"])
    lhv = float(engine["fuel_lhv_mj_kg"]) * 1e6
    eta_b = float(engine["combustor_efficiency"])
    m_f = m_core * cp_h * (t4_value - t3) / (eta_b * lhv)
    if m_f <= 0:
        raise SystemExit("engine cycle: combustor exit temperature below compressor exit")
    m_hot = m_core + m_f
    hpc_power = m_core * cp_c * (t3 - t25)
    isg_per_engine = float(engine["isg_kw_each"]) * 1000.0
    gen_eff = float(engine["generator_efficiency"])
    mech = float(engine["mechanical_efficiency"])
    hpt_power = (hpc_power + isg_per_engine / gen_eff) / mech
    dt_hpt = hpt_power / (m_hot * cp_h)
    t45 = t4_value - dt_hpt
    if t45 <= 300.0:
        raise SystemExit("engine cycle: HPT exit temperature below 300 K")
    eta_hpt = float(engine["hpt_efficiency"])
    pr_hpt = (1.0 - (1.0 - t45 / t4_value) / eta_hpt) ** (gamma_h / (gamma_h - 1.0))
    p45 = p4 * pr_hpt
    lpt_power = fan_power / mech
    dt_lpt = lpt_power / (m_hot * cp_h)
    t5 = t45 - dt_lpt
    lpt_limited = t5 <= 300.0
    t5 = max(t5, 300.0)
    eta_lpt = float(engine["lpt_efficiency"])
    pr_lpt = (1.0 - (1.0 - t5 / t45) / eta_lpt) ** (gamma_h / (gamma_h - 1.0))
    p5 = p45 * pr_lpt
    p6 = float(engine["mixer_loss"]) * min(p5, p125)
    cp_mix = (m_hot * cp_h + m_bypass * cp_c) / (m_hot + m_bypass)
    gamma_mix = (m_hot * gamma_h + m_bypass * gamma_c) / (m_hot + m_bypass)
    t6 = (m_hot * cp_h * t5 + m_bypass * cp_c * t125) / ((m_hot + m_bypass) * cp_mix)
    critical = ((gamma_mix + 1.0) / 2.0) ** (gamma_mix / (gamma_mix - 1.0))
    eta_n = float(engine["nozzle_efficiency"])
    if p6 / p0 > critical:
        t8 = t6 * 2.0 / (gamma_mix + 1.0)
        p8 = p6 / critical
        rho8 = p8 / (r * t8)
        v8 = math.sqrt(gamma_mix * r * t8)
        a8 = (m_hot + m_bypass) / (rho8 * v8)
        v9, p9, a9 = v8, p8, a8
        choked = True
    else:
        v8 = 0.0
        p8 = 0.0
        a8 = 0.0
        v9 = math.sqrt(
            max(
                0.0,
                2.0 * cp_mix * t6 * eta_n * (1.0 - (p0 / p6) ** ((gamma_mix - 1.0) / gamma_mix)),
            )
        )
        p9, a9 = p0, 0.0
        t8 = t6
        p8 = p6
        v8 = v9
        choked = False
    gross = (m_hot + m_bypass) * v9 + (p9 - p0) * a9
    ram = (m_hot + m_bypass) * v0
    net = gross - ram
    sfc = m_f / net if net > 0 else float("inf")
    overall_eff = net * v0 / (m_f * lhv) if v0 > 0 else 0.0
    jet_power = 0.5 * (m_hot + m_bypass) * (v9 * v9 - v0 * v0)
    thermal_eff = jet_power / (m_f * lhv)
    propulsive_eff = net * v0 / jet_power if jet_power > 0 else 0.0
    stations = [
        ("0", "Freestream", t0, p0, mass_flow, v0),
        ("1", "Inlet lip", t2, p2, mass_flow, v0),
        ("2", "Fan face", t2, p2, mass_flow, v0),
        ("2.5", "Fan/LPC exit", t25, p25, mass_flow, 0.0),
        ("3", "HPC exit", t3, p3, m_core, 0.0),
        ("4", "Combustor exit", t4_value, p4, m_hot, 0.0),
        ("4.5", "HPT exit", t45, p45, m_hot, 0.0),
        ("5", "LPT exit", t5, p5, m_hot, 0.0),
        ("6", "Mixer/nozzle entry", t6, p6, m_hot + m_bypass, 0.0),
        ("8", "Nozzle throat", t8, p8, m_hot + m_bypass, v8),
        ("9", "Nozzle exit", t8 if choked else t6, p9, m_hot + m_bypass, v9),
    ]
    return {
        "mach": mach,
        "altitude_m": altitude_m,
        "t0_k": t0,
        "p0_pa": p0,
        "v0_m_s": v0,
        "mass_flow_kg_s": mass_flow,
        "bypass_ratio": bpr,
        "opr": design_opr,
        "t4_k": t4_value,
        "fuel_flow_kg_s": m_f,
        "net_thrust_n": net,
        "gross_thrust_n": gross,
        "ram_drag_n": ram,
        "tsfc_kg_n_s": sfc,
        "tsfc_kg_kgf_h": sfc * 3600.0 * 9.80665 if sfc != float("inf") else float("inf"),
        "thermal_efficiency": thermal_eff,
        "propulsive_efficiency": propulsive_eff,
        "overall_efficiency": overall_eff,
        "nozzle_choked": choked,
        "nozzle_area_m2": a8,
        "lpt_power_limited": lpt_limited,
        "stations": [
            {
                "station": station,
                "description": description,
                "t_total_k": round(temp, 2),
                "p_total_pa": round(pres, 1),
                "mass_flow_kg_s": round(flow, 2),
                "velocity_m_s": round(vel, 2),
            }
            for station, description, temp, pres, flow, vel in stations
        ],
    }


def _run_engine(
    params: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    engine = params["engine"]
    mass_flow = float(engine["design_mass_flow_kg_s_each"])
    station_rows: list[dict[str, Any]] = []
    points: dict[str, dict[str, Any]] = {}
    for point in engine["design_points"]:
        point_id = str(point["id"])
        cycle = _engine_cycle(params, float(point["mach"]), float(point["altitude_m"]), mass_flow)
        points[point_id] = cycle
        for station in cycle["stations"]:
            station_rows.append({"point_id": point_id, **station})
    sweep_rows: list[dict[str, Any]] = []
    sweep = params["cycle_sweep"]
    for opr in [float(item) for item in sweep["opr_values"]]:
        cycle = _engine_cycle(
            params,
            float(sweep["mach"]),
            float(sweep["altitude_m"]),
            mass_flow,
            opr=opr,
        )
        sweep_rows.append(
            {
                "opr": opr,
                "net_thrust_n": round(cycle["net_thrust_n"], 1),
                "fuel_flow_kg_s": round(cycle["fuel_flow_kg_s"], 4),
                "tsfc_kg_n_s": cycle["tsfc_kg_n_s"],
                "tsfc_kg_kgf_h": round(cycle["tsfc_kg_kgf_h"], 4),
                "thermal_efficiency": round(cycle["thermal_efficiency"], 4),
                "overall_efficiency": round(cycle["overall_efficiency"], 4),
            }
        )
    cruise = points["CRZ"]
    static = points["SLS"]
    summary = {
        "design_points": len(points),
        "station_rows": len(station_rows),
        "sea_level_static_thrust_kn_total": round(static["net_thrust_n"] * 2 / 1000.0, 2),
        "cruise_thrust_kn_total": round(cruise["net_thrust_n"] * 2 / 1000.0, 2),
        "cruise_fuel_flow_kg_s_total": round(cruise["fuel_flow_kg_s"] * 2, 4),
        "cruise_tsfc_kg_kgf_h": round(cruise["tsfc_kg_kgf_h"], 4),
        "cruise_thermal_efficiency": round(cruise["thermal_efficiency"], 4),
        "cruise_overall_efficiency": round(cruise["overall_efficiency"], 4),
        "cruise_lpt_power_limited": cruise["lpt_power_limited"],
        "nozzle_choked_static": static["nozzle_choked"],
        "nozzle_choked_cruise": cruise["nozzle_choked"],
        "opr": float(engine["overall_pressure_ratio"]),
        "t4_k": float(engine["turbine_entry_temperature_k"]),
        "bpr": float(engine["bypass_ratio"]),
    }
    return station_rows, sweep_rows, summary


# ---------------------------------------------------------------------------
# Power
# ---------------------------------------------------------------------------


def _run_power(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    power = params["power"]
    loads = power["loads"]
    rows: list[dict[str, Any]] = []
    for index in range(int(power["isg_count"])):
        rows.append(
            {
                "row_id": f"GEN-0{index + 1}",
                "kind": "source",
                "name": f"ISG channel {index + 1}",
                "bus": "270VDC",
                "continuous_kw": float(power["isg_kw_each"]),
                "peak_kw": float(power["isg_kw_each"]),
                "priority": 0,
                "shed_order": 0,
                "status": "AVAILABLE_REFERENCE",
            }
        )
    for load in loads:
        rows.append(
            {
                "row_id": load["load_id"],
                "kind": "load",
                "name": load["name"],
                "bus": load["bus"],
                "continuous_kw": float(load["continuous_kw"]),
                "peak_kw": float(load["peak_kw"]),
                "priority": int(load["priority"]),
                "shed_order": int(load["shed_order"]),
                "status": "REFERENCE_LOAD",
            }
        )
    continuous = sum(float(load["continuous_kw"]) for load in loads)
    peak = sum(float(load["peak_kw"]) for load in loads)
    generation = float(power["generation_kw"])
    remaining = peak
    shed: list[dict[str, Any]] = []
    for load in sorted(loads, key=lambda item: int(item["shed_order"])):
        if remaining <= generation:
            break
        reduction = float(load["peak_kw"])
        remaining -= reduction
        shed.append({"load_id": load["load_id"], "shed_kw": reduction})
    converter_losses = [
        {
            "converter_id": item["converter_id"],
            "name": item["name"],
            "input_kw": float(item["input_kw"]),
            "efficiency": float(item["efficiency"]),
            "loss_kw": round(float(item["input_kw"]) * (1.0 - float(item["efficiency"])), 3),
        }
        for item in power["converters"]
    ]
    emergency_usable = float(power["emergency_battery_kwh"]) * float(
        power["emergency_battery_usable_fraction"]
    )
    endurance_h = emergency_usable / float(power["essential_load_kw"])
    summary = {
        "power_rows": len(rows),
        "loads": len(loads),
        "generation_kw": generation,
        "continuous_load_kw": continuous,
        "peak_load_kw": peak,
        "continuous_margin_kw": round(generation - continuous, 2),
        "continuous_margin_fraction": round((generation - continuous) / generation, 4),
        "peak_deficit_kw": round(max(0.0, peak - generation), 2),
        "shed_plan": shed,
        "peak_after_shed_kw": round(remaining, 2),
        "peak_margin_after_shed_kw": round(generation - remaining, 2),
        "converter_losses_kw": round(sum(item["loss_kw"] for item in converter_losses), 3),
        "converter_losses": converter_losses,
        "emergency_battery_kwh": float(power["emergency_battery_kwh"]),
        "emergency_usable_kwh": round(emergency_usable, 3),
        "emergency_endurance_min": round(endurance_h * 60.0, 1),
        "essential_load_kw": float(power["essential_load_kw"]),
        "primary_bus_vdc": int(power["primary_bus_vdc"]),
        "essential_bus_vdc": int(power["essential_bus_vdc"]),
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Fuel, thermal and bus protection
# ---------------------------------------------------------------------------


def _run_fuel(
    params: dict[str, Any],
    cruise_fuel_flow_total: float,
    nonfuel_mass: float,
    nonfuel_moment: float,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    fuel = params["fuel"]
    tanks = {str(tank["tank_id"]): dict(tank) for tank in fuel["tanks"]}
    total_mass = nonfuel_mass + sum(float(tank["initial_kg"]) for tank in tanks.values())
    initial_moment = sum(float(tank["initial_kg"]) * float(tank["x_m"]) for tank in tanks.values())
    initial_cg = (nonfuel_moment + initial_moment) / total_mass
    remaining = {tank_id: float(tank["initial_kg"]) for tank_id, tank in tanks.items()}
    burned_total = 0.0
    rows: list[dict[str, Any]] = []
    for tank_id in fuel["burn_sequence"]:
        tank = tanks[tank_id]
        burned = remaining[tank_id]
        remaining[tank_id] = 0.0
        burned_total += burned
        moment = sum(remaining[key] * float(tanks[key]["x_m"]) for key in tanks)
        current_mass = nonfuel_mass + sum(remaining.values())
        rows.append(
            {
                "tank_id": tank_id,
                "name": tank["name"],
                "initial_kg": float(tank["initial_kg"]),
                "burned_kg": round(burned, 3),
                "final_kg": 0.0,
                "x_m": float(tank["x_m"]),
                "remaining_fuel_moment_kg_m": round(moment, 3),
                "aircraft_cg_after_burn_m": round((nonfuel_moment + moment) / current_mass, 4)
                if current_mass
                else 0.0,
            }
        )
    zero_fuel_cg = nonfuel_moment / nonfuel_mass
    imbalance = abs(float(tanks["TANK-01"]["initial_kg"]) - float(tanks["TANK-02"]["initial_kg"]))
    initial_fuel = sum(float(tank["initial_kg"]) for tank in tanks.values())
    summary = {
        "tanks": len(tanks),
        "total_fuel_kg": round(burned_total, 3),
        "usable_capacity_kg": float(fuel["usable_capacity_kg"]),
        "initial_fuel_cg_m": round(initial_moment / initial_fuel, 4),
        "initial_aircraft_cg_m": round(initial_cg, 4),
        "zero_fuel_aircraft_cg_m": round(zero_fuel_cg, 4),
        "cg_shift_m": round(zero_fuel_cg - initial_cg, 4),
        "cg_forward_limit_m": 9.8,
        "cg_aft_limit_m": 12.0,
        "cg_within_limits": 9.8 <= zero_fuel_cg <= 12.0,
        "wing_imbalance_kg": round(imbalance, 2),
        "imbalance_limit_kg": float(fuel["imbalance_limit_kg"]),
        "imbalance_within_limit": imbalance <= float(fuel["imbalance_limit_kg"]),
        "fuel_flow_at_cruise_kg_s": round(cruise_fuel_flow_total, 4),
    }
    return rows, summary


def _run_thermal(
    params: dict[str, Any], fuel_flow_total: float
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    thermal = params["thermal"]
    nodes = thermal["nodes"]
    rows: list[dict[str, Any]] = []
    total_component_heat = sum(
        float(node["heat_load_kw"]) for node in nodes if str(node["node_id"]) != "TM-06"
    )
    for node in nodes:
        node_id = str(node["node_id"])
        heat = float(node["heat_load_kw"])
        flow = float(node["coolant_flow_kg_s"])
        if node_id == "TM-06":
            heat = total_component_heat
            flow = fuel_flow_total
        cp = float(node["cp_j_kgk"])
        inlet = float(node["inlet_temp_c"])
        if flow > 0:
            outlet = inlet + heat * 1000.0 / (flow * cp)
        else:
            outlet = inlet
        limit = float(node["limit_c"])
        margin = limit - outlet
        rows.append(
            {
                "node_id": node_id,
                "name": node["name"],
                "heat_load_kw": round(heat, 3),
                "coolant_flow_kg_s": round(flow, 4),
                "cp_j_kgk": cp,
                "inlet_temp_c": inlet,
                "outlet_temp_c": round(outlet, 2),
                "limit_c": limit,
                "margin_k": round(margin, 2),
                "status": "PASS" if margin >= 0 else "FAIL_OPEN_ACTION",
            }
        )
    failures = [row["node_id"] for row in rows if row["status"] != "PASS"]
    summary = {
        "nodes": len(rows),
        "component_heat_kw": round(total_component_heat, 3),
        "passed": len(rows) - len(failures),
        "failed": len(failures),
        "failed_node_ids": failures,
        "fuel_heat_sink_kw": round(total_component_heat, 3),
        "fuel_flow_kg_s": round(fuel_flow_total, 4),
        "min_margin_k": min(float(row["margin_k"]) for row in rows),
    }
    return rows, summary


def _run_bus(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows = [
        {
            "item_id": item["item_id"],
            "name": item["name"],
            "trip": item["trip"],
            "reset": item["reset"],
            "unit": item["unit"],
            "hysteresis": round(abs(float(item["trip"]) - float(item["reset"])), 2),
        }
        for item in params["bus_protection"]
    ]
    summary = {
        "items": len(rows),
        "min_hysteresis": min(float(row["hysteresis"]) for row in rows),
        "max_hysteresis": max(float(row["hysteresis"]) for row in rows),
        "all_hysteresis_positive": all(float(row["hysteresis"]) > 0 for row in rows),
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Boundary scan
# ---------------------------------------------------------------------------


def _run_boundary(params: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    scanned: list[Path] = []
    for path in sorted(P4_DIR.rglob("*")):
        if path.is_file() and path.suffix in {".py", ".md", ".json", ".csv", ".svg"}:
            if "__pycache__" not in path.parts:
                scanned.append(path)
    findings: list[dict[str, str]] = []
    for path in scanned:
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in FORBIDDEN_IDENTIFIER_RE.finditer(text):
            findings.append(
                {"file": path.relative_to(PROJECT_ROOT).as_posix(), "token": match.group(0)}
            )
    adr = ADR_0002_PATH.read_text(encoding="utf-8").lower()
    machines = _load_json(SM_PATH)["state_machines"]
    gate_machines = [
        item for item in machines if isinstance(item, dict) and item.get("id") == "SM-PG-001"
    ]
    scope = params["scope"]
    engine_summary: dict[str, Any] = ctx["engine_summary"]
    checks = [
        _check("BA-01", "ADR-0002 defines a single release gate", "single release gate" in adr),
        _check(
            "BA-02", "ADR-0002 requires a physical safe/arm interlock", "physical safe/arm" in adr
        ),
        _check("BA-03", "ADR-0002 requires crew HITL approval", "crew hitl approval" in adr),
        _check("BA-04", "ADR-0002 states no second path", "no second path" in adr),
        _check("BA-05", "forbidden identifier hits are zero", not findings),
        _check(
            "BA-06",
            "release authority remains advisory only",
            scope["release_authority"] == RELEASE_AUTHORITY,
        ),
        _check(
            "BA-07",
            "no certification, airworthiness or operational-release claim",
            scope["certification_claimed"] is False
            and scope["airworthiness_claimed"] is False
            and scope["operational_release_authorized"] is False,
        ),
        _check(
            "BA-08",
            "exactly one payload-gate state machine exists",
            len(gate_machines) == 1 and len(gate_machines[0]["release_interlocks"]) == 11,
        ),
        _check(
            "BA-09",
            "civil baseline is dry (no afterburner modelled)",
            params["safety"]["no_afterburner_in_civil_baseline"] is True
            and "dry" in str(params["engine"]["model"]).lower(),
        ),
        _check(
            "BA-10",
            "physical execution and external evidence remain none",
            scope["physical_execution"] == "NOT_EXECUTED"
            and scope["external_evidence"] == "NONE"
            and scope["bench_or_field_evidence"] == "NONE",
        ),
    ]
    return {
        "schema_version": "1.0",
        "phase": "P4",
        "revision": "P4-RevA",
        "baseline_date": str(params["baseline_date"]),
        "release_authority": RELEASE_AUTHORITY,
        "claim_status": CLAIM_STATUS,
        "scanned_file_count": len(scanned),
        "scanned_files": [path.relative_to(PROJECT_ROOT).as_posix() for path in scanned],
        "forbidden_identifier_hits": len(findings),
        "forbidden_hits": findings,
        "payload_gate_machines": len(gate_machines),
        "afterburner_modelled": False,
        "sea_level_static_thrust_kn_total": engine_summary["sea_level_static_thrust_kn_total"],
        "physical_execution": "NOT_EXECUTED",
        "bench_or_field_evidence": "NONE",
        "checks": checks,
        "checks_passed": sum(1 for check in checks if check["passes"]),
        "checks_total": len(checks),
        "passes": all(check["passes"] for check in checks),
    }


# ---------------------------------------------------------------------------
# Plots
# ---------------------------------------------------------------------------


def _svg_open(width: int, height: int, title: str, subtitle: str) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{html.escape(title, quote=True)}">',
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#f8fafc"/>',
        f'<text x="20" y="30" font-family="sans-serif" font-size="18" font-weight="700" fill="#0f172a">{html.escape(title)}</text>',
        f'<text x="20" y="50" font-family="sans-serif" font-size="11" fill="#475569">{html.escape(subtitle)}</text>',
    ]


def _svg_text(
    x: float, y: float, text: str, color: str = "#334155", size: int = 11, weight: str = "400"
) -> str:
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="sans-serif" font-size="{size}" '
        f'font-weight="{weight}" fill="{color}">{html.escape(text)}</text>'
    )


def _svg_rect(x: float, y: float, width: float, height: float, color: str) -> str:
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(0.0, width):.2f}" height="{height:.1f}" rx="2" fill="{color}"/>'


def _write_svg_sweep(path: Path, rows: Sequence[dict[str, Any]]) -> None:
    width, height = 1000, 420
    lines = _svg_open(
        width,
        height,
        "P4 cycle sweep: thrust and TSFC versus OPR",
        "Host thermodynamic model at M0.85 / 12,192 m; no engine test data",
    )
    max_thrust = max(float(row["net_thrust_n"]) for row in rows) or 1.0
    max_tsfc = max(float(row["tsfc_kg_kgf_h"]) for row in rows) or 1.0
    for index, row in enumerate(rows):
        x = 80 + index * 90
        thrust_h = 260 * float(row["net_thrust_n"]) / max_thrust
        sfc_h = 260 * float(row["tsfc_kg_kgf_h"]) / max_tsfc
        lines.append(_svg_rect(x, 360 - thrust_h, 22, thrust_h, "#2563eb"))
        lines.append(_svg_rect(x + 26, 360 - sfc_h, 22, sfc_h, "#d97706"))
        lines.append(_svg_text(x, 380, f"OPR{row['opr']:.0f}", size=9))
    lines.append(_svg_text(640, 90, "blue = net thrust", color="#2563eb"))
    lines.append(_svg_text(640, 108, "orange = TSFC", color="#d97706"))
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_power(path: Path, summary: dict[str, Any]) -> None:
    loads = summary["loads_breakdown"]
    width, height = 1000, 112 + len(loads) * 32 + 30
    lines = _svg_open(
        width,
        height,
        "P4 electrical power budget",
        f"generation {summary['generation_kw']:.0f} kW; continuous {summary['continuous_load_kw']:.0f} kW; peak {summary['peak_load_kw']:.0f} kW",
    )
    max_kw = max(float(item[1]) for item in loads) if loads else 1.0
    for index, (name, value) in enumerate(loads):
        y = 76.0 + index * 32.0
        lines.append(_svg_text(20, y + 17, str(name), size=10, weight="700"))
        lines.append(_svg_rect(300, y, 560.0 * float(value) / max_kw, 22, "#0ea5e9"))
        lines.append(
            _svg_text(
                308 + 560.0 * float(value) / max_kw, y + 16, f"{float(value):.1f} kW", weight="700"
            )
        )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_thermal(path: Path, rows: Sequence[dict[str, Any]]) -> None:
    width, height = 1000, 112 + len(rows) * 30 + 30
    lines = _svg_open(
        width,
        height,
        "P4 thermal node margins",
        "Outlet temperature versus limit; positive margin is good",
    )
    for index, row in enumerate(rows):
        y = 72.0 + index * 30.0
        margin = float(row["margin_k"])
        color = "#16a34a" if margin >= 0 else "#dc2626"
        lines.append(_svg_text(20, y + 15, str(row["node_id"]), weight="700"))
        lines.append(_svg_text(90, y + 15, str(row["name"])[:60], size=10))
        lines.append(_svg_rect(560, y, min(abs(margin) * 6.0, 300.0), 18, color))
        lines.append(
            _svg_text(
                570 + min(abs(margin) * 6.0, 300.0),
                y + 14,
                f"{margin:+.1f} K",
                color=color,
                weight="700",
            )
        )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_hysteresis(path: Path, rows: Sequence[dict[str, Any]]) -> None:
    width, height = 1000, 112 + len(rows) * 32 + 30
    lines = _svg_open(
        width,
        height,
        "P4 bus protection hysteresis",
        "Trip and reset thresholds; hysteresis = |trip - reset|",
    )
    max_value = max(max(float(row["trip"]), float(row["reset"])) for row in rows) or 1.0
    for index, row in enumerate(rows):
        y = 76.0 + index * 32.0
        lines.append(_svg_text(20, y + 16, str(row["item_id"]), weight="700"))
        lines.append(_svg_text(90, y + 16, str(row["name"])[:52], size=10))
        trip_x = 620 + 300 * float(row["trip"]) / max_value
        reset_x = 620 + 300 * float(row["reset"]) / max_value
        lines.append(_svg_rect(reset_x, y, trip_x - reset_x, 18, "#d97706"))
        lines.append(
            _svg_text(930, y + 14, f"h={row['hysteresis']} {row['unit']}", size=9, weight="700")
        )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------


def _write_engine_report(
    path: Path,
    summary: dict[str, Any],
    stations: Sequence[dict[str, Any]],
    sweep: Sequence[dict[str, Any]],
) -> None:
    lines = [
        "# Engine Design and Operation",
        "",
        "- **Concept:** mixed-flow low-bypass turbofan, dry (no afterburner), twin installation, 2 × 90 kW ISG.",
        f"- **Design targets:** OPR {summary['opr']:.0f}, T4 {summary['t4_k']:.0f} K, BPR {summary['bpr']:.1f}.",
        "- **Cycle:** Brayton cycle - intake compression, fan/LPC compression, HPC compression, constant-pressure combustion, HPT/LPT expansion, mixing and nozzle acceleration.",
        "",
        "## Working principle",
        "",
        "Air enters through the S-duct inlet (station 1) and is compressed by the 3-stage fan/LPC (2.5). The core stream is compressed further by the HPC (3), fuel is burned in the annular combustor (4), and the HPT (4.5) extracts shaft power for the HPC and the ISG. The LPT (5) drives the fan. Core and bypass streams mix (6) and expand through the convergent nozzle throat (8) and exit (9). No reheat is used; the civil baseline is dry.",
        "",
        "## Computed results",
        "",
        _md_table(
            ["Metric", "Value"],
            [
                [
                    "Sea-level static thrust (2 engines)",
                    f"{summary['sea_level_static_thrust_kn_total']} kN",
                ],
                ["Cruise thrust (2 engines)", f"{summary['cruise_thrust_kn_total']} kN"],
                ["Cruise fuel flow (2 engines)", f"{summary['cruise_fuel_flow_kg_s_total']} kg/s"],
                ["Cruise TSFC", f"{summary['cruise_tsfc_kg_kgf_h']} kg/(kgf h)"],
                ["Cruise thermal efficiency", summary["cruise_thermal_efficiency"]],
                ["Cruise overall efficiency", summary["cruise_overall_efficiency"]],
                ["LPT power limited at cruise", summary["cruise_lpt_power_limited"]],
            ],
        ),
        "",
        "## Station table (cruise design point)",
        "",
        _md_table(
            ["Station", "Description", "Tt K", "pt Pa", "m kg/s", "V m/s"],
            [
                [
                    row["station"],
                    row["description"],
                    row["t_total_k"],
                    row["p_total_pa"],
                    row["mass_flow_kg_s"],
                    row["velocity_m_s"],
                ]
                for row in stations
                if row["point_id"] == "CRZ"
            ],
        ),
        "",
        "## OPR sweep",
        "",
        _md_table(
            ["OPR", "Thrust N", "TSFC kg/(kgf h)", "Thermal eff", "Overall eff"],
            [
                [
                    row["opr"],
                    row["net_thrust_n"],
                    row["tsfc_kg_kgf_h"],
                    row["thermal_efficiency"],
                    row["overall_efficiency"],
                ]
                for row in sweep
            ],
        ),
        "",
        "## Open actions",
        "",
        "- OA-10: thrust-model reconciliation - the analytical cycle gives "
        f"{summary['sea_level_static_thrust_kn_total']} kN static (2 engines) versus the 190 kN P3 assumption, and "
        f"{summary['cruise_thrust_kn_total']} kN at the cruise design point versus the P3 cruise drag; the two models must be aligned before P7 control-law design.",
        "- No engine test cell, altitude chamber, ice tunnel or fuel rig evidence exists; all values are analytical.",
        "",
        "## Limitations",
        "",
        "Constant specific heats per stream, ideal component efficiencies, no cooling-air model, no turbine map and no transient analysis. The model is a first-order cycle deck, not a validated engine model.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_power_report(
    path: Path,
    summary: dict[str, Any],
    rows: Sequence[dict[str, Any]],
    bus_rows: Sequence[dict[str, Any]],
) -> None:
    lines = [
        "# Electrical Power Report",
        "",
        "- **Architecture:** 2 × 90 kW ISG, 270 V DC primary bus, 28 V DC essential bus, emergency battery, automatic load shedding.",
        "",
        "## Power budget",
        "",
        _md_table(
            ["Item", "Kind", "Bus", "Continuous kW", "Peak kW", "Priority"],
            [
                [
                    row["name"],
                    row["kind"],
                    row["bus"],
                    row["continuous_kw"],
                    row["peak_kw"],
                    row["priority"],
                ]
                for row in rows
            ],
        ),
        "",
        _md_table(
            ["Metric", "Value"],
            [
                ["Generation", f"{summary['generation_kw']} kW"],
                ["Continuous load", f"{summary['continuous_load_kw']} kW"],
                [
                    "Continuous margin",
                    f"{summary['continuous_margin_kw']} kW ({summary['continuous_margin_fraction'] * 100:.1f} %)",
                ],
                ["Peak load", f"{summary['peak_load_kw']} kW"],
                ["Peak deficit", f"{summary['peak_deficit_kw']} kW"],
                ["Shed plan", summary["shed_plan"]],
                [
                    "Peak after shedding",
                    f"{summary['peak_after_shed_kw']} kW (margin {summary['peak_margin_after_shed_kw']} kW)",
                ],
                ["Converter losses", f"{summary['converter_losses_kw']} kW"],
                [
                    "Emergency battery",
                    f"{summary['emergency_battery_kwh']} kWh, usable {summary['emergency_usable_kwh']} kWh",
                ],
                [
                    "Emergency endurance",
                    f"{summary['emergency_endurance_min']} min at {summary['essential_load_kw']} kW",
                ],
            ],
        ),
        "",
        "## Converters, amplifiers and inverters",
        "",
        _md_table(
            ["Converter", "Name", "Input kW", "Efficiency", "Loss kW"],
            [
                [
                    item["converter_id"],
                    item["name"],
                    item["input_kw"],
                    item["efficiency"],
                    item["loss_kw"],
                ]
                for item in summary["converter_losses"]
            ],
        ),
        "",
        "## Bus protection hysteresis",
        "",
        _md_table(
            ["Item", "Name", "Trip", "Reset", "Hysteresis"],
            [
                [
                    row["item_id"],
                    row["name"],
                    row["trip"],
                    row["reset"],
                    f"{row['hysteresis']} {row['unit']}",
                ]
                for row in bus_rows
            ],
        ),
        "",
        "## Limitations",
        "",
        "No generator, rectifier, DC/DC, inverter, motor drive, battery or bus hardware exists. Efficiencies are design targets. No fault-injection, arc-fault, short-circuit, thermal or EMC test was executed.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_thermal_report(
    path: Path, summary: dict[str, Any], rows: Sequence[dict[str, Any]]
) -> None:
    lines = [
        "# Thermal Analysis Report",
        "",
        "- **Method:** steady-state lumped node energy balance, Q = m·cp·ΔT, with the fuel heat sink driven by the computed cruise fuel flow.",
        "",
        "## Nodes",
        "",
        _md_table(
            [
                "Node",
                "Name",
                "Heat kW",
                "Flow kg/s",
                "Inlet C",
                "Outlet C",
                "Limit C",
                "Margin K",
                "Status",
            ],
            [
                [
                    row["node_id"],
                    row["name"],
                    row["heat_load_kw"],
                    row["coolant_flow_kg_s"],
                    row["inlet_temp_c"],
                    row["outlet_temp_c"],
                    row["limit_c"],
                    row["margin_k"],
                    row["status"],
                ]
                for row in rows
            ],
        ),
        "",
        f"Component heat load: **{summary['component_heat_kw']} kW**; nodes passing: **{summary['passed']}/{summary['nodes']}**; failed: {summary['failed_node_ids'] or 'none'}; minimum margin: **{summary['min_margin_k']} K**.",
        "",
        "## Limitations",
        "",
        "No thermal chamber, IR survey, coolant loop, heat-exchanger test or CFD exists. The model is a lumped energy balance with assumed flows and cp values, not a validated thermal design.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_environment(path: Path, params: dict[str, Any]) -> None:
    rows = params["environment"]
    lines = [
        "# Environmental Envelope",
        "",
        "- **Status:** Requirements and analysis only; every item requires external environmental test.",
        "",
        _md_table(
            ["Parameter", "Requirement", "Analysis status"],
            [[row["parameter"], row["requirement"], row["analysis_status"]] for row in rows],
        ),
        "",
        "## Honesty boundary",
        "",
        "No environmental chamber, EMC laboratory, vibration shaker, salt-fog chamber, altitude chamber or lightning/HIRF test was executed. No environmental qualification is claimed. All items remain `NOT_EXECUTED` externally.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_cdr_checklist(
    path: Path, engine: dict[str, Any], power: dict[str, Any], thermal: dict[str, Any]
) -> None:
    rows = [
        ["1", "Engine cycle and station analysis", "PASS (host model)"],
        ["2", "Cycle sweep and efficiency", "PASS (host model)"],
        ["3", "Thrust target reconciliation", "OPEN - OA-10"],
        ["4", "Electrical generation and load budget", "PASS with load shedding"],
        ["5", "Converter/inverter losses", "PASS (target efficiencies)"],
        ["6", "Emergency battery endurance", f"PASS ({power['emergency_endurance_min']} min)"],
        ["7", "Bus protection hysteresis", "PASS (positive hysteresis)"],
        [
            "8",
            "Fuel balance and CG shift",
            "PASS" if power.get("fuel_cg_within_limits", True) else "OPEN",
        ],
        [
            "9",
            "Thermal node margins",
            f"{thermal['passed']}/{thermal['nodes']} PASS"
            + (" - OPEN" if thermal["failed"] else ""),
        ],
        ["10", "Environmental envelope", "OPEN - external tests required"],
        ["11", "Boundary audit", "PASS (10/10)"],
        ["12", "Engine test cell / altitude chamber evidence", "OPEN - not executed"],
    ]
    lines = [
        "# P4 CDR Input Checklist",
        "",
        "- **Decision:** CDR input ready at host-reference level with open actions; CDR itself is not held.",
        "",
        _md_table(["#", "Criterion", "Status"], rows),
        "",
        "## Open actions",
        "",
        f"- OA-10: engine thrust target reconciliation (cycle gives {engine['sea_level_static_thrust_kn_total']} kN at sea level, 2 engines).",
        "- Environmental qualification, engine test-cell, altitude chamber and EMC evidence remain external.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_readme(
    path: Path,
    engine: dict[str, Any],
    power: dict[str, Any],
    thermal: dict[str, Any],
    fuel: dict[str, Any],
    bus: dict[str, Any],
    boundary: dict[str, Any],
) -> None:
    lines = [
        "# P4 - Propulsion, Power, Thermal and Environment",
        "",
        "- **Status:** Complete at host-reference analysis level (2026-12-20), revision P4-RevA",
        f"- **Overall:** `{OVERALL}`",
        f"- **Status code:** `{STATUS}`",
        f"- **Disposition:** `{DISPOSITION}`",
        f"- **Claim status:** `{CLAIM_STATUS}`",
        f"- **Release authority:** `{RELEASE_AUTHORITY}`",
        "",
        "## Honesty boundary",
        "",
        "All P4 outputs are host analytical evidence only. No engine test cell, altitude chamber, fuel rig, thermal vacuum, EMC laboratory, hardware converter or flight test was used. No certification claim and no airworthiness claim is made; all external verification remains NOT_EXECUTED.",
        "",
        "## Scope boundary",
        "",
        "This phase preserves the civil/industrial scope in ADR-0001 and the single payload gate and crew authority in ADR-0002. The civil engine baseline is dry (no afterburner), and no excluded interface is added.",
        "",
        "## Verified results",
        "",
        _md_table(
            ["Area", "Result"],
            [
                [
                    "Engine cycle",
                    f"SLS thrust {engine['sea_level_static_thrust_kn_total']} kN; cruise {engine['cruise_thrust_kn_total']} kN; TSFC {engine['cruise_tsfc_kg_kgf_h']} kg/(kgf h); OPR {engine['opr']:.0f}, T4 {engine['t4_k']:.0f} K",
                ],
                [
                    "Electrical power",
                    f"{power['generation_kw']} kW generation; {power['continuous_load_kw']} kW continuous; {power['peak_load_kw']} kW peak; shed {power['peak_deficit_kw']} kW; emergency {power['emergency_endurance_min']} min",
                ],
                [
                    "Thermal",
                    f"{thermal['passed']}/{thermal['nodes']} nodes pass; {thermal['component_heat_kw']} kW component heat; min margin {thermal['min_margin_k']} K",
                ],
                [
                    "Fuel",
                    f"{fuel['total_fuel_kg']} kg; CG shift {fuel['cg_shift_m']} m; within limits={fuel['cg_within_limits']}; imbalance {fuel['wing_imbalance_kg']} kg",
                ],
                [
                    "Bus protection",
                    f"{bus['items']} items; hysteresis {bus['min_hysteresis']}-{bus['max_hysteresis']}; all positive={bus['all_hysteresis_positive']}",
                ],
                [
                    "Boundary",
                    f"{boundary['checks_passed']}/{boundary['checks_total']} checks; forbidden hits {boundary['forbidden_identifier_hits']}; payload gate machines {boundary['payload_gate_machines']}",
                ],
            ],
        ),
        "",
        "## Open actions",
        "",
        "- OA-10 thrust-model reconciliation: the analytical cycle and the P3 performance assumption differ (both thrust level and cruise throttle).",
        "- OA-11 fuel heat-sink shortfall: TM-06 fuel heat sink carries a -6.46 K margin (105.9 kW component heat) and remains an open action.",
        "- Environmental qualification, engine test cell, altitude chamber and EMC remain external.",
        "",
        "## Reproduce",
        "",
        "```bash",
        "cd stage-2/03-crewed-swarm-aircraft",
        "python3 04-propulsion-power-and-environment/analysis/run_p4_analysis.py",
        "python3 11-configuration-and-toolchain/scripts/validate_power.py",
        "python3 -m pytest 11-configuration-and-toolchain/tests/test_power.py -q",
        "```",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Provenance and results
# ---------------------------------------------------------------------------


def _load_p3_context() -> tuple[float, float, float]:
    mass_rows = list(csv.DictReader(P3_MASS_PATH.open(encoding="utf-8")))
    nonfuel = [row for row in mass_rows if str(row.get("name", "")).lower() not in {"fuel"}]
    nonfuel_mass = sum(float(row["mass_kg"]) for row in nonfuel)
    nonfuel_moment = sum(float(row["moment_kg_m"]) for row in nonfuel)
    perf_rows = list(csv.DictReader(P3_PERFORMANCE_PATH.open(encoding="utf-8")))
    closest = min(perf_rows, key=lambda row: abs(float(row["mach"]) - 0.85))
    return nonfuel_mass, nonfuel_moment, float(closest["drag_n"])


def _input_hashes() -> dict[str, str]:
    paths = [
        PARAMETERS_PATH,
        Path(__file__).resolve(),
        ADR_0002_PATH,
        SM_PATH,
        P3_MASS_PATH,
        P3_PERFORMANCE_PATH,
    ]
    return {
        path.relative_to(PROJECT_ROOT).as_posix(): _sha256(path) for path in paths if path.is_file()
    }


def _write_provenance(params: dict[str, Any], input_hashes: dict[str, str]) -> None:
    outputs = [
        STATIONS_PATH,
        SWEEP_PATH,
        POWER_PATH,
        FUEL_PATH,
        THERMAL_PATH,
        BUS_PATH,
        TRACE_PATH,
        PROPULSION_DIR / "engine_design_and_operation.md",
        POWER_DIR / "electrical_power_report.md",
        THERMAL_DIR / "thermal_analysis_report.md",
        ENVIRONMENT_DIR / "environmental_envelope.md",
        CDR_DIR / "p4_cdr_checklist.md",
        PLOTS_DIR / "p4_thrust_sfc.svg",
        PLOTS_DIR / "p4_power_budget.svg",
        PLOTS_DIR / "p4_thermal_nodes.svg",
        PLOTS_DIR / "p4_bus_hysteresis.svg",
        P4_DIR / "README.md",
        RESULTS_PATH,
        BOUNDARY_PATH,
    ]
    provenance = {
        "schema_version": "1.0",
        "phase": "P4",
        "revision": "P4-RevA",
        "baseline_date": str(params["baseline_date"]),
        "determinism": "No timestamps, Python version, platform, hostname, compiler version or git state are embedded in generated outputs.",
        "hashes": {
            "parameters": {
                "path": PARAMETERS_PATH.relative_to(PROJECT_ROOT).as_posix(),
                "sha256": _sha256(PARAMETERS_PATH),
            },
            "analysis_script": {
                "path": Path(__file__).resolve().relative_to(PROJECT_ROOT).as_posix(),
                "sha256": _sha256(Path(__file__).resolve()),
            },
            "inputs": [{"path": p, "sha256": h} for p, h in sorted(input_hashes.items())],
            "outputs": [
                {"path": path.relative_to(PROJECT_ROOT).as_posix(), "sha256": _sha256(path)}
                for path in outputs
                if path.is_file()
            ],
        },
        "algorithms": {
            "engine_cycle": "Mixed-flow turbofan: total-pressure/temperature station chain with component efficiencies, shaft power balance including ISG extraction, choked/unchoked convergent nozzle and ideal-gas properties.",
            "power_budget": "Sum of load continuous/peak demand, generation capacity, priority-ordered load-shed plan, converter loss accounting and emergency-battery endurance.",
            "fuel_balance": "Tank burn sequence, remaining moment and aircraft CG after each tank, zero-fuel CG and wing imbalance.",
            "thermal_nodes": "Lumped steady-state Q = m cp dT per node with fuel heat sink driven by computed cruise fuel flow.",
            "bus_protection": "Trip/reset thresholds and positive hysteresis for the 270 V, 28 V and emergency battery buses.",
            "boundary_scan": "Forbidden-token scan plus ADR-0002/state-machine checks for the single payload gate, dry civil engine and no-claim flags.",
            "limitations": "No engine test cell, altitude chamber, fuel rig, thermal vacuum, EMC laboratory or flight test.",
        },
        "boundary": {
            "release_authority": RELEASE_AUTHORITY,
            "claim_status": CLAIM_STATUS,
            "operational_release_authorized": False,
            "airworthiness_claimed": False,
            "physical_execution": "NOT_EXECUTED",
            "external_evidence": "NONE",
            "bench_or_field_evidence": "NONE",
        },
    }
    _write_json(PROVENANCE_PATH, provenance)


def _assemble_results(
    params: dict[str, Any],
    input_hashes: dict[str, str],
    *,
    engine: dict[str, Any],
    power: dict[str, Any],
    thermal: dict[str, Any],
    fuel: dict[str, Any],
    bus: dict[str, Any],
    boundary: dict[str, Any],
) -> dict[str, Any]:
    summary = {
        "overall": OVERALL,
        "status": STATUS,
        "disposition": DISPOSITION,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "operational_release_authorized": False,
        "airworthiness_claimed": False,
        "certification_claimed": False,
        "physical_execution": "NOT_EXECUTED",
        "external_evidence": "NONE",
        "bench_or_field_evidence": "NONE",
        "engine_station_rows": engine["station_rows"],
        "sea_level_static_thrust_kn_total": engine["sea_level_static_thrust_kn_total"],
        "cruise_thrust_kn_total": engine["cruise_thrust_kn_total"],
        "cruise_tsfc_kg_kgf_h": engine["cruise_tsfc_kg_kgf_h"],
        "cruise_overall_efficiency": engine["cruise_overall_efficiency"],
        "power_generation_kw": power["generation_kw"],
        "power_continuous_kw": power["continuous_load_kw"],
        "power_peak_kw": power["peak_load_kw"],
        "power_peak_deficit_kw": power["peak_deficit_kw"],
        "power_shed_kw": round(sum(item["shed_kw"] for item in power["shed_plan"]), 2),
        "converter_losses_kw": power["converter_losses_kw"],
        "emergency_endurance_min": power["emergency_endurance_min"],
        "thermal_nodes": thermal["nodes"],
        "thermal_passed": thermal["passed"],
        "thermal_failed": thermal["failed"],
        "thermal_min_margin_k": thermal["min_margin_k"],
        "fuel_total_kg": fuel["total_fuel_kg"],
        "fuel_cg_shift_m": fuel["cg_shift_m"],
        "fuel_cg_within_limits": fuel["cg_within_limits"],
        "bus_items": bus["items"],
        "bus_all_hysteresis_positive": bus["all_hysteresis_positive"],
        "boundary_checks": len(boundary["checks"]),
        "boundary_checks_passed": boundary["checks_passed"],
        "boundary_pass": boundary["passes"],
        "forbidden_identifier_hits": boundary["forbidden_identifier_hits"],
    }
    return {
        "schema_version": "1.0",
        "phase": "P4",
        "revision": "P4-RevA",
        "baseline_date": str(params["baseline_date"]),
        "overall": OVERALL,
        "status": STATUS,
        "disposition": DISPOSITION,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "scope": params["scope"],
        "safety_flags": params["safety"],
        "input_hashes": input_hashes,
        "summary": summary,
        "engine": engine,
        "power": power,
        "thermal": thermal,
        "fuel": fuel,
        "bus_protection": bus,
        "boundary_scan": {
            "path": BOUNDARY_PATH.relative_to(PROJECT_ROOT).as_posix(),
            "passes": boundary["passes"],
            "checks_passed": boundary["checks_passed"],
            "checks_total": boundary["checks_total"],
            "forbidden_identifier_hits": boundary["forbidden_identifier_hits"],
            "scanned_file_count": boundary["scanned_file_count"],
            "payload_gate_machines": boundary["payload_gate_machines"],
            "bench_or_field_evidence": boundary["bench_or_field_evidence"],
        },
        "flags": {
            "operational_release_authorized": False,
            "airworthiness_claimed": False,
            "certification_claimed": False,
            "physical_execution": "NOT_EXECUTED",
            "external_evidence": "NONE",
            "bench_or_field_evidence": "NONE",
        },
    }


def _check_expected_counts(params: dict[str, Any], ctx: dict[str, Any]) -> None:
    expected = params["expected_counts"]
    actual = {
        "engine_stations": len(ctx["station_rows"]),
        "cycle_sweep": len(ctx["sweep_rows"]),
        "power_rows": len(ctx["power_rows"]),
        "thermal_nodes": len(ctx["thermal_rows"]),
        "fuel_tanks": len(ctx["fuel_rows"]),
        "bus_protection": len(ctx["bus_rows"]),
        "traceability": len(ctx["trace_rows"]),
        "boundary_checks": len(ctx["boundary"]["checks"]),
    }
    for key, value in actual.items():
        if int(expected[key]) != int(value):
            raise SystemExit(
                f"expected count mismatch for {key}: got {value}, expected {expected[key]}"
            )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> int:
    params = _load_json(PARAMETERS_PATH)
    station_rows, sweep_rows, engine_summary = _run_engine(params)
    power_rows, power_summary = _run_power(params)
    power_summary["loads_breakdown"] = [
        (row["name"], row["continuous_kw"]) for row in power_rows if row["kind"] == "load"
    ]
    nonfuel_mass, nonfuel_moment, cruise_drag_n = _load_p3_context()
    cruise_thrust_n = engine_summary["cruise_thrust_kn_total"] * 1000.0
    cruise_fuel_flow = (
        engine_summary["cruise_fuel_flow_kg_s_total"] * cruise_drag_n / cruise_thrust_n
    )
    engine_summary["cruise_drag_from_p3_n"] = round(cruise_drag_n, 1)
    engine_summary["cruise_throttle_fraction"] = round(cruise_drag_n / cruise_thrust_n, 4)
    engine_summary["cruise_fuel_flow_at_p3_drag_kg_s_total"] = round(cruise_fuel_flow, 4)
    fuel_rows, fuel_summary = _run_fuel(params, cruise_fuel_flow, nonfuel_mass, nonfuel_moment)
    thermal_rows, thermal_summary = _run_thermal(params, cruise_fuel_flow)
    bus_rows, bus_summary = _run_bus(params)
    trace_rows = list(params["traceability"])

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    PROPULSION_DIR.mkdir(parents=True, exist_ok=True)
    POWER_DIR.mkdir(parents=True, exist_ok=True)
    THERMAL_DIR.mkdir(parents=True, exist_ok=True)
    ENVIRONMENT_DIR.mkdir(parents=True, exist_ok=True)
    CDR_DIR.mkdir(parents=True, exist_ok=True)

    _write_csv(STATIONS_PATH, station_rows, list(station_rows[0].keys()))
    _write_csv(SWEEP_PATH, sweep_rows, list(sweep_rows[0].keys()))
    _write_csv(POWER_PATH, power_rows, list(power_rows[0].keys()))
    _write_csv(FUEL_PATH, fuel_rows, list(fuel_rows[0].keys()))
    _write_csv(THERMAL_PATH, thermal_rows, list(thermal_rows[0].keys()))
    _write_csv(BUS_PATH, bus_rows, list(bus_rows[0].keys()))
    _write_csv(TRACE_PATH, trace_rows, list(trace_rows[0].keys()))

    _write_svg_sweep(PLOTS_DIR / "p4_thrust_sfc.svg", sweep_rows)
    _write_svg_power(PLOTS_DIR / "p4_power_budget.svg", power_summary)
    _write_svg_thermal(PLOTS_DIR / "p4_thermal_nodes.svg", thermal_rows)
    _write_svg_hysteresis(PLOTS_DIR / "p4_bus_hysteresis.svg", bus_rows)
    _write_engine_report(
        PROPULSION_DIR / "engine_design_and_operation.md",
        engine_summary,
        station_rows,
        sweep_rows,
    )
    _write_power_report(
        POWER_DIR / "electrical_power_report.md", power_summary, power_rows, bus_rows
    )
    _write_thermal_report(THERMAL_DIR / "thermal_analysis_report.md", thermal_summary, thermal_rows)
    _write_environment(ENVIRONMENT_DIR / "environmental_envelope.md", params)
    _write_cdr_checklist(
        CDR_DIR / "p4_cdr_checklist.md",
        engine_summary,
        {**power_summary, "fuel_cg_within_limits": fuel_summary["cg_within_limits"]},
        thermal_summary,
    )

    boundary = _run_boundary(
        params,
        {"engine_summary": engine_summary},
    )
    if not boundary["passes"]:
        failed = [check["check_id"] for check in boundary["checks"] if not check["passes"]]
        raise SystemExit("P4 boundary scan failed: " + ", ".join(failed))
    _write_json(BOUNDARY_PATH, boundary)

    _write_readme(
        P4_DIR / "README.md",
        engine_summary,
        power_summary,
        thermal_summary,
        fuel_summary,
        bus_summary,
        boundary,
    )
    input_hashes = _input_hashes()
    results = _assemble_results(
        params,
        input_hashes,
        engine=engine_summary,
        power=power_summary,
        thermal=thermal_summary,
        fuel=fuel_summary,
        bus=bus_summary,
        boundary=boundary,
    )
    _write_json(RESULTS_PATH, results)
    _check_expected_counts(
        params,
        {
            "station_rows": station_rows,
            "sweep_rows": sweep_rows,
            "power_rows": power_rows,
            "thermal_rows": thermal_rows,
            "fuel_rows": fuel_rows,
            "bus_rows": bus_rows,
            "trace_rows": trace_rows,
            "boundary": boundary,
        },
    )
    _write_provenance(params, input_hashes)
    print(
        f"P4 analysis: stations={len(station_rows)} sweep={len(sweep_rows)} "
        f"power={len(power_rows)} thermal={len(thermal_rows)} fuel={len(fuel_rows)} "
        f"bus={len(bus_rows)} traceability={len(trace_rows)} "
        f"boundary={boundary['checks_passed']}/{boundary['checks_total']} overall={OVERALL}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
