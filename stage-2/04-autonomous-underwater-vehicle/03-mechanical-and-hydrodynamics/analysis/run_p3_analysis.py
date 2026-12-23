#!/usr/bin/env python3
"""Run the P3 mechanical and hydrodynamics analysis for the industrial survey AUV.

Generates (deterministic, standard library only):
  data/p3_results.json
  data/p3_pressure.csv
  data/p3_drag_power.csv
  verification/p3_report.md

All results are preliminary closed-form reference calculations. They are not
FEA solver output, CFD output, or hydrostatic chamber test data.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
from typing import Any, cast

MODULE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = MODULE_DIR / "data"
VERIFICATION_DIR = MODULE_DIR / "verification"
PARAMETERS_PATH = DATA_DIR / "p3_parameters.json"
RESULTS_PATH = DATA_DIR / "p3_results.json"
PRESSURE_CSV_PATH = DATA_DIR / "p3_pressure.csv"
DRAG_CSV_PATH = DATA_DIR / "p3_drag_power.csv"
REPORT_PATH = VERIFICATION_DIR / "p3_report.md"

PRESSURE_CSV_FIELDS = [
    "depth_m",
    "absolute_pressure_pa",
    "absolute_pressure_bar",
    "differential_pressure_pa",
    "differential_pressure_bar",
]
DRAG_CSV_FIELDS = [
    "speed_m_s",
    "dynamic_pressure_pa",
    "drag_force_n",
    "mechanical_power_w",
    "electrical_power_w",
]

# Independent reference values from the P3 requirement set, used by the checks.
REFERENCE_PRESSURE_AT_100M_PA = 1_106_850.0
REFERENCE_DIFFERENTIAL_AT_100M_PA = 1_005_525.0
REFERENCE_WEIGHT_N = 588.6
REFERENCE_DRAG_AT_1P5_N = 28.83
REFERENCE_ELECTRICAL_POWER_AT_1P5_W = 96.1
REFERENCE_REYNOLDS_AT_1P5 = 2.64e6
REFERENCE_RIGHTING_MOMENT_N_M = 3.07
REFERENCE_ASCENT_TIME_S = 166.67
REFERENCE_ASCENT_ENERGY_J = 1025.0


def _round(value: float, digits: int = 6) -> float:
    """Round a float for stable, deterministic serialisation."""
    return round(value, digits)


def _fmt(value: float, digits: int = 3) -> str:
    """Format a float with a fixed number of decimals."""
    return f"{value:.{digits}f}"


def _fmt_grouped(value: float, digits: int = 0) -> str:
    """Format a float with thousands separators."""
    return f"{value:,.{digits}f}"


def _normalise(value: object) -> object:
    """Recursively round floats so generated JSON is stable and readable."""
    if isinstance(value, float):
        return _round(value)
    if isinstance(value, dict):
        return {str(key): _normalise(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_normalise(item) for item in value]
    return value


def load_parameters(path: Path) -> dict[str, Any]:
    """Load the parameter file and require a JSON object."""
    raw: Any = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"parameter file must contain a JSON object: {path}")
    return cast("dict[str, Any]", raw)


def write_json(path: Path, payload: object) -> None:
    """Write deterministic, indented JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    """Write a deterministic CSV with pre-formatted values."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _markdown_table(headers: list[str], rows: list[list[str]]) -> str:
    """Render a GitHub-flavoured Markdown table."""
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(":---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def _cylinder_shell_volume(outer_radius: float, wall_thickness: float, length: float) -> float:
    """Material volume of a cylindrical shell."""
    inner_radius = outer_radius - wall_thickness
    return math.pi * (outer_radius * outer_radius - inner_radius * inner_radius) * length


def _hemispherical_shell_volume(outer_radius: float, wall_thickness: float) -> float:
    """Material volume of one hemispherical shell."""
    inner_radius = outer_radius - wall_thickness
    return (2.0 / 3.0) * math.pi * (outer_radius**3 - inner_radius**3)


def compute_hydrostatics(params: dict[str, Any]) -> dict[str, Any]:
    """Absolute and differential pressure versus depth."""
    environment = params["environment"]
    mission = params["mission"]
    rho = float(environment["seawater_density_kg_m3"])
    gravity = float(environment["gravity_m_s2"])
    atmospheric = float(environment["atmospheric_pressure_pa"])
    design_depth = float(mission["design_depth_m"])
    depths = [float(value) for value in mission["operating_depth_table_m"]]

    table: list[dict[str, float]] = []
    design_point: dict[str, float] | None = None
    for depth in depths:
        absolute = atmospheric + rho * gravity * depth
        differential = absolute - atmospheric
        row = {
            "depth_m": depth,
            "absolute_pressure_pa": absolute,
            "absolute_pressure_bar": absolute / 1e5,
            "differential_pressure_pa": differential,
            "differential_pressure_bar": differential / 1e5,
        }
        table.append(row)
        if depth == design_depth:
            design_point = row
    if design_point is None:
        raise ValueError("design depth must appear in the operating depth table")
    return {
        "seawater_density_kg_m3": rho,
        "gravity_m_s2": gravity,
        "atmospheric_pressure_pa": atmospheric,
        "internal_pressure_pa": atmospheric,
        "design_depth_m": design_depth,
        "table": table,
        "design_point": design_point,
    }


def compute_hull_strength(
    params: dict[str, Any], differential_pressure_pa: float
) -> dict[str, Any]:
    """Thin-wall membrane stresses, yield margins and external-pressure buckling."""
    hull = params["hull"]
    material = hull["material"]
    outside_diameter = float(hull["outside_diameter_m"])
    radius = float(hull["outside_radius_m"])
    yield_strength = float(material["yield_strength_mpa"]) * 1e6
    youngs_modulus = float(material["youngs_modulus_gpa"]) * 1e9
    poisson = float(material["poisson_ratio"])
    thicknesses = [float(value) for value in hull["candidate_wall_thickness_mm"]]
    required_yield_sf = float(hull["required_yield_safety_factor"])
    required_buckling_factor = float(hull["required_buckling_factor"])
    knockdown = float(hull["buckling_imperfection_knockdown"])

    candidates: list[dict[str, Any]] = []
    for thickness_mm in sorted(thicknesses):
        thickness = thickness_mm / 1000.0
        mean_diameter = outside_diameter - thickness
        hoop = differential_pressure_pa * radius / thickness
        axial = differential_pressure_pa * radius / (2.0 * thickness)
        von_mises = math.sqrt(hoop * hoop + axial * axial - hoop * axial)
        yield_sf = yield_strength / von_mises
        critical = (
            2.0
            * youngs_modulus
            / math.sqrt(3.0 * (1.0 - poisson * poisson))
            * (thickness / mean_diameter) ** 3
        )
        buckling_factor = critical / differential_pressure_pa
        candidates.append(
            {
                "wall_thickness_mm": thickness_mm,
                "mean_diameter_m": mean_diameter,
                "hoop_stress_mpa": hoop / 1e6,
                "axial_stress_mpa": axial / 1e6,
                "von_mises_stress_mpa": von_mises / 1e6,
                "yield_safety_factor": yield_sf,
                "yield_requirement_met": yield_sf >= required_yield_sf,
                "critical_pressure_pa": critical,
                "buckling_factor": buckling_factor,
                "knockdown_critical_pressure_pa": critical * knockdown,
                "knockdown_buckling_factor": buckling_factor * knockdown,
                "buckling_requirement_met": buckling_factor >= required_buckling_factor,
            }
        )

    yield_candidates = [item for item in candidates if item["yield_requirement_met"]]
    buckling_candidates = [item for item in candidates if item["buckling_requirement_met"]]
    if not yield_candidates or not buckling_candidates:
        raise ValueError("no candidate wall thickness meets the hull requirements")
    minimum_for_yield = float(yield_candidates[0]["wall_thickness_mm"])
    minimum_for_buckling = float(buckling_candidates[0]["wall_thickness_mm"])
    selected_thickness = max(minimum_for_yield, minimum_for_buckling)
    selected = next(
        item for item in candidates if float(item["wall_thickness_mm"]) == selected_thickness
    )
    return {
        "material": str(material["name"]),
        "outside_diameter_m": outside_diameter,
        "outside_radius_m": radius,
        "design_differential_pressure_pa": differential_pressure_pa,
        "required_yield_safety_factor": required_yield_sf,
        "required_buckling_factor": required_buckling_factor,
        "buckling_imperfection_knockdown": knockdown,
        "candidates": candidates,
        "minimum_thickness_for_yield_mm": minimum_for_yield,
        "minimum_thickness_for_buckling_mm": minimum_for_buckling,
        "selected_wall_thickness_mm": selected_thickness,
        "selected": selected,
    }


def compute_buoyancy_and_stability(params: dict[str, Any]) -> dict[str, Any]:
    """Weight, neutral displacement, reserve buoyancy and righting moment."""
    environment = params["environment"]
    mission = params["mission"]
    hull = params["hull"]
    stability = params["buoyancy_and_stability"]
    mass = float(mission["vehicle_mass_kg"])
    rho = float(environment["seawater_density_kg_m3"])
    gravity = float(environment["gravity_m_s2"])
    reserve_mass = float(stability["reserve_buoyancy_mass_equivalent_kg"])
    cb_above_cg = float(stability["cb_above_cg_m"])
    heel_deg = float(stability["heel_angle_deg"])
    heel_rad = math.radians(heel_deg)
    diameter = float(hull["outside_diameter_m"])

    weight = mass * gravity
    neutral_volume = mass / rho
    design_volume = (mass + reserve_mass) / rho
    reserve_force = reserve_mass * gravity
    righting_moment = weight * cb_above_cg * math.sin(heel_rad)
    equivalent_length = neutral_volume / (math.pi * (diameter / 2.0) ** 2)
    return {
        "vehicle_mass_kg": mass,
        "weight_n": weight,
        "reserve_buoyancy_mass_equivalent_kg": reserve_mass,
        "reserve_buoyancy_force_n": reserve_force,
        "neutral_displacement_volume_m3": neutral_volume,
        "design_displacement_volume_m3": design_volume,
        "neutral_buoyant_force_n": neutral_volume * rho * gravity,
        "equivalent_cylinder_length_neutral_m": equivalent_length,
        "cb_above_cg_m": cb_above_cg,
        "metacentric_height_m": cb_above_cg,
        "heel_angle_deg": heel_deg,
        "righting_moment_n_m": righting_moment,
    }


def compute_hull_mass(
    params: dict[str, Any], selected_wall_thickness_mm: float, seawater_density: float
) -> dict[str, Any]:
    """Pressure-hull shell mass, displacement and the 60 kg vehicle mass budget."""
    hull = params["hull"]
    mass_inputs = params["hull_mass"]
    radius = float(hull["outside_radius_m"])
    thickness = selected_wall_thickness_mm / 1000.0
    cylinder_length = float(mass_inputs["cylinder_length_m"])
    density = float(mass_inputs["material_density_kg_m3"])
    total_mass = float(mass_inputs["vehicle_total_mass_kg"])
    payload = float(mass_inputs["payload_mass_kg"])
    estimates = mass_inputs["subsystem_mass_estimates_kg"]
    battery = float(estimates["battery"])
    thrusters = float(estimates["thrusters_and_escs"])
    electronics = float(estimates["electronics_and_harness"])
    subsystems = battery + thrusters + electronics

    cylinder_volume = _cylinder_shell_volume(radius, thickness, cylinder_length)
    cap_volume = _hemispherical_shell_volume(radius, thickness)
    cylinder_mass = cylinder_volume * density
    cap_mass = cap_volume * density
    hull_mass = cylinder_mass + 2.0 * cap_mass

    external_volume = (
        math.pi * radius * radius * cylinder_length + (4.0 / 3.0) * math.pi * radius**3
    )
    displacement_mass = external_volume * seawater_density

    remaining = total_mass - hull_mass
    available = remaining - payload
    estimated_total = hull_mass + payload + subsystems
    margin = total_mass - estimated_total

    lengths = [float(value) for value in mass_inputs["architecture_cylinder_length_range_m"]]
    upper_length = max(lengths)
    mass_per_metre = cylinder_mass / cylinder_length
    upper_hull_mass = mass_per_metre * upper_length + 2.0 * cap_mass
    upper_available = total_mass - upper_hull_mass - payload
    upper_margin = upper_available - subsystems
    max_closure_length = (total_mass - payload - subsystems - 2.0 * cap_mass) / mass_per_metre

    return {
        "geometry": {
            "cylinder_length_m": cylinder_length,
            "overall_length_m": cylinder_length + 2.0 * radius,
            "outside_diameter_m": float(hull["outside_diameter_m"]),
            "wall_thickness_mm": selected_wall_thickness_mm,
            "end_caps": str(mass_inputs["end_cap_geometry"]),
            "material": str(hull["material"]["name"]),
            "material_density_kg_m3": density,
        },
        "cylinder_shell_mass_kg": cylinder_mass,
        "end_caps_shell_mass_kg": 2.0 * cap_mass,
        "hull_structural_mass_kg": hull_mass,
        "hull_mass_fraction_of_vehicle": hull_mass / total_mass,
        "hull_displacement_volume_m3": external_volume,
        "hull_displacement_mass_kg": displacement_mass,
        "hull_displacement_ratio_to_vehicle_mass": displacement_mass / total_mass,
        "mass_budget": {
            "vehicle_total_mass_kg": total_mass,
            "remaining_after_hull_kg": remaining,
            "payload_mass_kg": payload,
            "available_for_battery_thrusters_electronics_kg": available,
            "estimated_battery_kg": battery,
            "estimated_thrusters_and_escs_kg": thrusters,
            "estimated_electronics_and_harness_kg": electronics,
            "estimated_subsystems_total_kg": subsystems,
            "estimated_vehicle_mass_kg": estimated_total,
            "mass_margin_kg": margin,
            "closes": margin >= 0.0,
            "shortfall_kg": max(0.0, -margin),
        },
        "architecture_upper_length": {
            "cylinder_length_m": upper_length,
            "hull_structural_mass_kg": upper_hull_mass,
            "available_for_subsystems_after_payload_kg": upper_available,
            "mass_margin_kg": upper_margin,
            "closes": upper_margin >= 0.0,
        },
        "max_cylinder_length_for_mass_closure_m": max_closure_length,
    }


def compute_hull_alternatives(
    params: dict[str, Any], differential_pressure_pa: float, baseline_hull_mass_kg: float
) -> list[dict[str, Any]]:
    """Preliminary material/thickness comparison at the baseline hull geometry."""
    hull = params["hull"]
    cylinder_length = float(params["hull_mass"]["cylinder_length_m"])
    radius = float(hull["outside_radius_m"])
    outside_diameter = float(hull["outside_diameter_m"])
    required_buckling = float(hull["required_buckling_factor"])
    results: list[dict[str, Any]] = []
    for alternative in params["hull_alternatives"]:
        thickness = float(alternative["wall_thickness_mm"]) / 1000.0
        density = float(alternative["material_density_kg_m3"])
        modulus = float(alternative["youngs_modulus_gpa"]) * 1e9
        poisson = float(alternative["poisson_ratio"])
        strength = float(alternative["strength_mpa"]) * 1e6
        mean_diameter = outside_diameter - thickness
        shell_mass = (
            _cylinder_shell_volume(radius, thickness, cylinder_length)
            + 2.0 * _hemispherical_shell_volume(radius, thickness)
        ) * density
        ring_count = int(alternative["ring_stiffener_count"])
        ring_mass = 0.0
        if ring_count > 0:
            ring_radius = float(alternative["ring_mean_radius_m"])
            ring_height = float(alternative["ring_radial_height_mm"]) / 1000.0
            ring_width = float(alternative["ring_axial_width_mm"]) / 1000.0
            ring_mass = (
                ring_count * 2.0 * math.pi * ring_radius * ring_height * ring_width * density
            )
        total_mass = shell_mass + ring_mass
        hoop = differential_pressure_pa * radius / thickness
        axial = differential_pressure_pa * radius / (2.0 * thickness)
        von_mises = math.sqrt(hoop * hoop + axial * axial - hoop * axial)
        critical = (
            2.0
            * modulus
            / math.sqrt(3.0 * (1.0 - poisson * poisson))
            * (thickness / mean_diameter) ** 3
        )
        buckling_factor = critical / differential_pressure_pa
        results.append(
            {
                "id": str(alternative["id"]),
                "name": str(alternative["name"]),
                "preliminary": True,
                "wall_thickness_mm": float(alternative["wall_thickness_mm"]),
                "shell_mass_kg": shell_mass,
                "ring_stiffener_mass_kg": ring_mass,
                "total_hull_mass_kg": total_mass,
                "mass_delta_vs_baseline_kg": total_mass - baseline_hull_mass_kg,
                "strength_sf_indicative": strength / von_mises,
                "buckling_factor_unstiffened": buckling_factor,
                "buckling_requirement_met_unstiffened": buckling_factor >= required_buckling,
                "note": str(alternative["note"]),
                "buckling_note": str(alternative["buckling_note"]),
            }
        )
    return results


def compute_hydrodynamics(params: dict[str, Any]) -> dict[str, Any]:
    """Drag, mechanical/electrical power over the speed sweep and Reynolds number."""
    environment = params["environment"]
    mission = params["mission"]
    hydro = params["hydrodynamics"]
    rho = float(environment["seawater_density_kg_m3"])
    viscosity = float(environment["dynamic_viscosity_pa_s"])
    cda = float(hydro["drag_area_cda_m2"])
    efficiency = float(hydro["propulsion_efficiency"])
    length = float(mission["vehicle_length_m"])
    cruise = float(mission["cruise_speed_m_s"])
    max_speed = float(mission["max_speed_m_s"])
    speeds = [float(value) for value in hydro["speed_sweep_m_s"]]

    table: list[dict[str, float]] = []
    cruise_point: dict[str, float] | None = None
    max_point: dict[str, float] | None = None
    for speed in speeds:
        dynamic_pressure = 0.5 * rho * speed * speed
        drag = dynamic_pressure * cda
        mechanical = drag * speed
        electrical = mechanical / efficiency
        row = {
            "speed_m_s": speed,
            "dynamic_pressure_pa": dynamic_pressure,
            "drag_force_n": drag,
            "mechanical_power_w": mechanical,
            "electrical_power_w": electrical,
        }
        table.append(row)
        if speed == cruise:
            cruise_point = row
        if speed == max_speed:
            max_point = row
    if cruise_point is None or max_point is None:
        raise ValueError("cruise and max speed must appear in the speed sweep")
    reynolds = rho * cruise * length / viscosity
    return {
        "drag_area_cda_m2": cda,
        "propulsion_efficiency": efficiency,
        "vehicle_length_m": length,
        "cruise_speed_m_s": cruise,
        "max_speed_m_s": max_speed,
        "table": table,
        "cruise_point": cruise_point,
        "max_speed_point": max_point,
        "reynolds": {
            "speed_m_s": cruise,
            "length_m": length,
            "dynamic_viscosity_pa_s": viscosity,
            "kinematic_viscosity_m2_s": viscosity / rho,
            "reynolds_number": reynolds,
        },
    }


def compute_thrusters(params: dict[str, Any], hydrodynamics: dict[str, Any]) -> dict[str, Any]:
    """Thruster count for cruise and max speed with the sizing margin."""
    hydro = params["hydrodynamics"]
    rating = float(hydro["thruster_rating_n"])
    margin = float(hydro["thruster_sizing_margin"])
    cruise_drag = float(hydrodynamics["cruise_point"]["drag_force_n"])
    max_drag = float(hydrodynamics["max_speed_point"]["drag_force_n"])
    required_cruise = cruise_drag * margin
    required_max = max_drag * margin
    count_cruise = math.ceil(required_cruise / rating)
    count_max = math.ceil(required_max / rating)
    count_max_no_margin = math.ceil(max_drag / rating)
    installed_cruise = count_cruise * rating
    installed_max = count_max * rating
    return {
        "thruster_rating_n": rating,
        "sizing_margin": margin,
        "cruise_drag_n": cruise_drag,
        "max_speed_drag_n": max_drag,
        "required_thrust_cruise_n": required_cruise,
        "required_thrust_max_speed_n": required_max,
        "thruster_count_cruise": count_cruise,
        "thruster_count_max_speed": count_max,
        "thruster_count_max_speed_no_margin": count_max_no_margin,
        "installed_thrust_cruise_n": installed_cruise,
        "installed_thrust_max_speed_n": installed_max,
        "thruster_utilisation_max_speed": required_max / installed_max,
    }


def compute_vertical_transit(params: dict[str, Any]) -> dict[str, Any]:
    """Steady vertical drag thrust, transit time and electrical energy."""
    environment = params["environment"]
    hydro = params["hydrodynamics"]
    vertical = params["vertical_transit"]
    stability = params["buoyancy_and_stability"]
    mission = params["mission"]
    rho = float(environment["seawater_density_kg_m3"])
    gravity = float(environment["gravity_m_s2"])
    cda = float(hydro["drag_area_cda_m2"])
    efficiency = float(hydro["propulsion_efficiency"])
    descent_rate = float(vertical["descent_rate_m_s"])
    ascent_rate = float(vertical["ascent_rate_m_s"])
    transit_depth = float(vertical["transit_depth_m"])
    mass = float(mission["vehicle_mass_kg"])
    reserve_force = float(stability["reserve_buoyancy_mass_equivalent_kg"]) * gravity

    ascent_drag = 0.5 * rho * cda * ascent_rate * ascent_rate
    descent_drag = 0.5 * rho * cda * descent_rate * descent_rate
    ascent_time = transit_depth / ascent_rate
    descent_time = transit_depth / descent_rate
    ascent_mechanical = ascent_drag * ascent_rate
    descent_mechanical = descent_drag * descent_rate
    ascent_electrical = ascent_mechanical / efficiency
    descent_electrical = descent_mechanical / efficiency
    return {
        "ascent_rate_m_s": ascent_rate,
        "descent_rate_m_s": descent_rate,
        "transit_depth_m": transit_depth,
        "ascent_drag_force_n": ascent_drag,
        "descent_drag_force_n": descent_drag,
        "vertical_thrust_estimate_ascent_n": ascent_drag,
        "vertical_thrust_estimate_descent_n": descent_drag,
        "ascent_thrust_with_reserve_n": max(0.0, ascent_drag - reserve_force),
        "descent_thrust_with_reserve_n": descent_drag + reserve_force,
        "ascent_time_s": ascent_time,
        "descent_time_s": descent_time,
        "ascent_mechanical_power_w": ascent_mechanical,
        "ascent_electrical_power_w": ascent_electrical,
        "ascent_electrical_energy_j": ascent_electrical * ascent_time,
        "descent_electrical_energy_j": descent_electrical * descent_time,
        "potential_energy_100m_j": mass * gravity * transit_depth,
        "trim_assumption": "Neutral (ballasted); vertical thrust covers drag only.",
    }


def build_check(
    check_id: str,
    name: str,
    computed: float,
    expected: float,
    tolerance: float,
    unit: str,
    comparison: str = "absolute",
) -> dict[str, Any]:
    """Build one verification check record."""
    if comparison == "minimum":
        passes = computed >= expected
    else:
        passes = abs(computed - expected) <= tolerance
    return {
        "id": check_id,
        "name": name,
        "passes": passes,
        "computed": _round(computed),
        "expected": _round(expected),
        "tolerance": _round(tolerance),
        "comparison": comparison,
        "unit": unit,
    }


def build_checks(
    params: dict[str, Any],
    hydrostatics: dict[str, Any],
    hull: dict[str, Any],
    hull_mass: dict[str, Any],
    hull_alternatives: list[dict[str, Any]],
    buoyancy: dict[str, Any],
    hydrodynamics: dict[str, Any],
    thrusters: dict[str, Any],
    vertical: dict[str, Any],
) -> list[dict[str, Any]]:
    """Assemble the P3 verification check list."""
    verification = params["verification"]
    design = hydrostatics["design_point"]
    selected = hull["selected"]
    cruise = hydrodynamics["cruise_point"]
    reynolds = hydrodynamics["reynolds"]
    mass_budget = hull_mass["mass_budget"]
    composite = next(item for item in hull_alternatives if item["id"] == "ALT-03")
    titanium = next(item for item in hull_alternatives if item["id"] == "ALT-02")
    return [
        build_check(
            "CHK-PRS-01",
            "Absolute pressure at 100 m design depth",
            float(design["absolute_pressure_pa"]),
            REFERENCE_PRESSURE_AT_100M_PA,
            float(verification["pressure_abs_tolerance_pa"]),
            "Pa",
        ),
        build_check(
            "CHK-PRS-02",
            "Differential pressure at 100 m against 1 atm internal",
            float(design["differential_pressure_pa"]),
            REFERENCE_DIFFERENTIAL_AT_100M_PA,
            float(verification["pressure_differential_tolerance_pa"]),
            "Pa",
        ),
        build_check(
            "CHK-STR-01",
            "Hull yield safety factor at selected wall thickness",
            float(selected["yield_safety_factor"]),
            float(hull["required_yield_safety_factor"]),
            0.0,
            "-",
            "minimum",
        ),
        build_check(
            "CHK-STR-02",
            "Hull external-pressure buckling factor at selected wall thickness",
            float(selected["buckling_factor"]),
            float(hull["required_buckling_factor"]),
            0.0,
            "-",
            "minimum",
        ),
        build_check(
            "CHK-BUO-01",
            "Vehicle weight from 60 kg mass",
            float(buoyancy["weight_n"]),
            REFERENCE_WEIGHT_N,
            float(verification["weight_tolerance_n"]),
            "N",
        ),
        build_check(
            "CHK-BUO-02",
            "Positive reserve buoyancy",
            float(buoyancy["reserve_buoyancy_mass_equivalent_kg"]),
            1.5,
            0.001,
            "kg",
            "minimum",
        ),
        build_check(
            "CHK-BUO-03",
            "Righting moment at 10 deg heel with CB 30 mm above CG",
            float(buoyancy["righting_moment_n_m"]),
            REFERENCE_RIGHTING_MOMENT_N_M,
            float(verification["righting_moment_tolerance_n_m"]),
            "N.m",
        ),
        build_check(
            "CHK-DYN-01",
            "Drag force at 1.5 m/s cruise",
            float(cruise["drag_force_n"]),
            REFERENCE_DRAG_AT_1P5_N,
            float(verification["drag_force_tolerance_n"]),
            "N",
        ),
        build_check(
            "CHK-DYN-02",
            "Electrical power at 1.5 m/s cruise",
            float(cruise["electrical_power_w"]),
            REFERENCE_ELECTRICAL_POWER_AT_1P5_W,
            float(verification["electrical_power_tolerance_w"]),
            "W",
        ),
        build_check(
            "CHK-DYN-03",
            "Reynolds number at 1.5 m/s over 1.8 m",
            float(reynolds["reynolds_number"]),
            REFERENCE_REYNOLDS_AT_1P5,
            float(verification["reynolds_tolerance"]),
            "-",
        ),
        build_check(
            "CHK-THR-01",
            "Installed thrust at max speed covers the 1.3 sizing margin",
            float(thrusters["installed_thrust_max_speed_n"]),
            float(thrusters["required_thrust_max_speed_n"]),
            0.0,
            "N",
            "minimum",
        ),
        build_check(
            "CHK-THR-02",
            "Number of 50 N-class thrusters at max speed",
            float(thrusters["thruster_count_max_speed"]),
            3.0,
            0.0,
            "-",
            "minimum",
        ),
        build_check(
            "CHK-VER-01",
            "Ascent time from 100 m at 0.6 m/s",
            float(vertical["ascent_time_s"]),
            REFERENCE_ASCENT_TIME_S,
            float(verification["ascent_time_tolerance_s"]),
            "s",
        ),
        build_check(
            "CHK-VER-02",
            "Ascent electrical energy from 100 m",
            float(vertical["ascent_electrical_energy_j"]),
            REFERENCE_ASCENT_ENERGY_J,
            float(verification["ascent_energy_tolerance_j"]),
            "J",
        ),
        build_check(
            "CHK-MAS-01",
            "Mass remaining after the hull covers the 5 kg payload",
            float(mass_budget["remaining_after_hull_kg"]),
            5.0,
            0.0,
            "kg",
            "minimum",
        ),
        build_check(
            "CHK-ALT-01",
            "Composite alternative saves hull mass versus the 10 mm Al baseline",
            -float(composite["mass_delta_vs_baseline_kg"]),
            0.0,
            0.0,
            "kg",
            "minimum",
        ),
        build_check(
            "CHK-ALT-02",
            "Titanium alternative meets the buckling factor (unstiffened)",
            float(titanium["buckling_factor_unstiffened"]),
            float(hull["required_buckling_factor"]),
            0.0,
            "-",
            "minimum",
        ),
    ]


def pressure_csv_rows(hydrostatics: dict[str, Any]) -> list[dict[str, str]]:
    """Format the pressure table for CSV output."""
    rows: list[dict[str, str]] = []
    for entry in hydrostatics["table"]:
        rows.append(
            {
                "depth_m": _fmt(float(entry["depth_m"]), 1),
                "absolute_pressure_pa": _fmt(float(entry["absolute_pressure_pa"]), 3),
                "absolute_pressure_bar": _fmt(float(entry["absolute_pressure_bar"]), 4),
                "differential_pressure_pa": _fmt(float(entry["differential_pressure_pa"]), 3),
                "differential_pressure_bar": _fmt(float(entry["differential_pressure_bar"]), 4),
            }
        )
    return rows


def drag_csv_rows(hydrodynamics: dict[str, Any]) -> list[dict[str, str]]:
    """Format the speed sweep for CSV output."""
    rows: list[dict[str, str]] = []
    for entry in hydrodynamics["table"]:
        rows.append(
            {
                "speed_m_s": _fmt(float(entry["speed_m_s"]), 2),
                "dynamic_pressure_pa": _fmt(float(entry["dynamic_pressure_pa"]), 3),
                "drag_force_n": _fmt(float(entry["drag_force_n"]), 3),
                "mechanical_power_w": _fmt(float(entry["mechanical_power_w"]), 3),
                "electrical_power_w": _fmt(float(entry["electrical_power_w"]), 3),
            }
        )
    return rows


def render_report(result: dict[str, Any]) -> str:
    """Render the Markdown verification report from computed results."""
    hydrostatics = result["hydrostatics"]
    hull = result["hull_strength"]
    hull_mass = result["hull_mass"]
    hull_alternatives = result["hull_alternatives"]
    mass_budget = hull_mass["mass_budget"]
    buoyancy = result["buoyancy_and_stability"]
    hydrodynamics = result["hydrodynamics"]
    thrusters = result["thrusters"]
    vertical = result["vertical_transit"]
    checks = result["checks"]
    summary = result["summary"]
    selected = hull["selected"]
    cruise = hydrodynamics["cruise_point"]
    reynolds = hydrodynamics["reynolds"]
    design = hydrostatics["design_point"]

    lines: list[str] = []
    lines.append("# P3 Mechanical and Hydrodynamics Verification Report")
    lines.append("")
    lines.append(
        "Deterministic output of `analysis/run_p3_analysis.py` for the industrial survey AUV "
        f"({_fmt(float(hydrostatics['design_depth_m']), 0)} m design depth)."
    )
    lines.append("")
    lines.append("## Honesty boundary")
    lines.append("")
    lines.append(
        "Preliminary closed-form analysis only: no FEA, no CFD, no hydrostatic chamber test and "
        "no prototype data. The numbers are analytical reference values for concept sizing, not "
        "certification evidence."
    )
    lines.append("")
    lines.append("## Inputs")
    lines.append("")
    lines.append(
        f"- Parameter file: `data/p3_parameters.json` (SHA-256 `{result['parameter_sha256']}`)"
    )
    lines.append(
        f"- Seawater density {_fmt(float(hydrostatics['seawater_density_kg_m3']), 0)} kg/m3, "
        f"gravity {_fmt(float(hydrostatics['gravity_m_s2']), 2)} m/s2, "
        f"atmospheric pressure {_fmt_grouped(float(hydrostatics['atmospheric_pressure_pa']))} Pa"
    )
    lines.append(
        f"- Vehicle mass {_fmt(float(buoyancy['vehicle_mass_kg']), 0)} kg, length "
        f"{_fmt(float(hydrodynamics['vehicle_length_m']), 1)} m, cruise "
        f"{_fmt(float(hydrodynamics['cruise_speed_m_s']), 1)} m/s, max "
        f"{_fmt(float(hydrodynamics['max_speed_m_s']), 1)} m/s"
    )
    lines.append(
        f"- Hull: {hull['material']}, outside diameter "
        f"{_fmt(float(hull['outside_diameter_m']), 2)} m, candidate walls "
        + "/".join(_fmt(float(item["wall_thickness_mm"]), 0) for item in hull["candidates"])
        + " mm"
    )
    lines.append("")

    lines.append("## 1. Hydrostatics")
    lines.append("")
    lines.append(
        "`p_abs(z) = p_atm + rho g z`, `p_diff(z) = p_abs(z) - p_internal`, with "
        "`p_internal = 1 atm`."
    )
    lines.append("")
    lines.append(
        _markdown_table(
            [
                "Depth (m)",
                "Absolute (Pa)",
                "Absolute (bar)",
                "Differential (Pa)",
                "Differential (bar)",
            ],
            [
                [
                    _fmt(float(row["depth_m"]), 1),
                    _fmt_grouped(float(row["absolute_pressure_pa"])),
                    _fmt(float(row["absolute_pressure_bar"]), 4),
                    _fmt_grouped(float(row["differential_pressure_pa"])),
                    _fmt(float(row["differential_pressure_bar"]), 4),
                ]
                for row in hydrostatics["table"]
            ],
        )
    )
    lines.append("")
    lines.append(
        f"At 100 m: absolute **{_fmt_grouped(float(design['absolute_pressure_pa']))} Pa "
        f"({_fmt(float(design['absolute_pressure_bar']), 4)} bar)**, differential "
        f"**{_fmt_grouped(float(design['differential_pressure_pa']))} Pa "
        f"({_fmt(float(design['differential_pressure_bar']), 4)} bar)**."
    )
    lines.append("")

    lines.append("## 2. Hull strength and external-pressure buckling")
    lines.append("")
    lines.append(
        "Thin-wall membrane stresses with closed ends: `sigma_hoop = dP r / t`, "
        "`sigma_axial = dP r / (2 t)`, "
        "`sigma_vm = sqrt(sigma_hoop^2 + sigma_axial^2 - sigma_hoop sigma_axial)`, "
        "`SF_yield = 276 MPa / sigma_vm` against the Al 6061-T6 yield strength."
    )
    lines.append("")
    lines.append(
        "Elastic buckling of a long unstiffened thin cylinder under external pressure: "
        "`P_cr = 2 E / sqrt(3 (1 - nu^2)) * (t / D)^3`, with `D = 0.30 m - t` the mean "
        "diameter, `E = 69 GPa` and `nu = 0.33`. The requirement is `P_cr / dP >= 2.0`; a "
        "0.5 imperfection knockdown sensitivity is also listed."
    )
    lines.append("")
    lines.append(
        _markdown_table(
            [
                "t (mm)",
                "Hoop (MPa)",
                "Axial (MPa)",
                "von Mises (MPa)",
                "Yield SF",
                "P_cr (Pa)",
                "P_cr/dP",
                "0.5 P_cr/dP",
            ],
            [
                [
                    _fmt(float(item["wall_thickness_mm"]), 0),
                    _fmt(float(item["hoop_stress_mpa"]), 2),
                    _fmt(float(item["axial_stress_mpa"]), 2),
                    _fmt(float(item["von_mises_stress_mpa"]), 2),
                    _fmt(float(item["yield_safety_factor"]), 2),
                    _fmt_grouped(float(item["critical_pressure_pa"])),
                    _fmt(float(item["buckling_factor"]), 2),
                    _fmt(float(item["knockdown_buckling_factor"]), 2),
                ]
                for item in hull["candidates"]
            ],
        )
    )
    lines.append("")
    lines.append(
        f"Minimum thickness for yield SF >= "
        f"{_fmt(float(hull['required_yield_safety_factor']), 1)}: "
        f"**{_fmt(float(hull['minimum_thickness_for_yield_mm']), 0)} mm**. "
        f"Minimum for P_cr/dP >= {_fmt(float(hull['required_buckling_factor']), 1)}: "
        f"**{_fmt(float(hull['minimum_thickness_for_buckling_mm']), 0)} mm**. "
        f"Selected wall thickness: **{_fmt(float(hull['selected_wall_thickness_mm']), 0)} mm** "
        "(buckling-governed)."
    )
    lines.append("")
    lines.append(
        f"At the selected thickness: yield SF "
        f"**{_fmt(float(selected['yield_safety_factor']), 2)}**, buckling factor "
        f"**{_fmt(float(selected['buckling_factor']), 2)}**, knockdown buckling factor "
        f"{_fmt(float(selected['knockdown_buckling_factor']), 2)}."
    )
    lines.append("")

    lines.append("## 3. Hull structural mass and 60 kg mass budget")
    lines.append("")
    lines.append(
        "Geometry: 1.5 m cylindrical shell (0.30 m outside diameter, 10 mm wall) plus two "
        "hemispherical end caps (0.15 m outer radius, same wall), Al 6061-T6 at 2700 kg/m3; "
        "overall hull length 1.8 m. This is the lower bound of the 1.5-2.0 m architecture "
        "length, the most favourable case for mass."
    )
    lines.append("")
    lines.append("`m_cyl = pi (r_o^2 - r_i^2) L rho`, `m_cap = 2/3 pi (r_o^3 - r_i^3) rho`.")
    lines.append("")
    lines.append(
        _markdown_table(
            ["Item", "Mass (kg)", "Basis"],
            [
                [
                    "Cylinder shell",
                    _fmt(float(hull_mass["cylinder_shell_mass_kg"]), 3),
                    "1.5 m at 0.30 m OD, 10 mm wall",
                ],
                [
                    "Two hemispherical caps",
                    _fmt(float(hull_mass["end_caps_shell_mass_kg"]), 3),
                    "2 x 0.15 m outer radius, 10 mm wall",
                ],
                [
                    "**Hull structural mass**",
                    f"**{_fmt(float(hull_mass['hull_structural_mass_kg']), 3)}**",
                    f"{_fmt(100.0 * float(hull_mass['hull_mass_fraction_of_vehicle']), 1)}"
                    " % of 60 kg",
                ],
                ["Payload", _fmt(float(mass_budget["payload_mass_kg"]), 3), "Requirement"],
                [
                    "Battery",
                    _fmt(float(mass_budget["estimated_battery_kg"]), 3),
                    "768.8 Wh at 150 Wh/kg",
                ],
                [
                    "Thrusters and ESCs",
                    _fmt(float(mass_budget["estimated_thrusters_and_escs_kg"]), 3),
                    "3 x 50 N-class + drivers",
                ],
                [
                    "Electronics and harness",
                    _fmt(float(mass_budget["estimated_electronics_and_harness_kg"]), 3),
                    "Control, nav, sonar, comms, BMS, harness",
                ],
                [
                    "**Estimated total**",
                    f"**{_fmt(float(mass_budget['estimated_vehicle_mass_kg']), 3)}**",
                    "Hull + payload + subsystems",
                ],
                [
                    "**Margin vs 60 kg**",
                    f"**{_fmt(float(mass_budget['mass_margin_kg']), 3)}**",
                    "Does not close" if not bool(mass_budget["closes"]) else "Closes",
                ],
            ],
        )
    )
    lines.append("")
    lines.append(
        f"Remaining after the hull: "
        f"**{_fmt(float(mass_budget['remaining_after_hull_kg']), 3)} kg**; after the 5 kg "
        f"payload: "
        f"**{_fmt(float(mass_budget['available_for_battery_thrusters_electronics_kg']), 3)} kg** "
        f"for battery, thrusters and electronics, against a "
        f"{_fmt(float(mass_budget['estimated_subsystems_total_kg']), 3)} kg nominal estimate."
    )
    lines.append("")
    lines.append(
        f"Pressure-hull displacement: "
        f"{_fmt(float(hull_mass['hull_displacement_volume_m3']), 6)} m3 = "
        f"{_fmt(float(hull_mass['hull_displacement_mass_kg']), 1)} kg of seawater, "
        f"{_fmt(float(hull_mass['hull_displacement_ratio_to_vehicle_mass']), 2)}x the 60 kg "
        "vehicle mass; trim ballast needed to submerge would make the mass overrun worse."
    )
    lines.append("")
    lines.append(
        f"At the 2.0 m upper architecture length: hull "
        f"{_fmt(float(hull_mass['architecture_upper_length']['hull_structural_mass_kg']), 3)} kg, "
        f"margin {_fmt(float(hull_mass['architecture_upper_length']['mass_margin_kg']), 3)} kg. "
        f"Mass closure would need a cylinder of at most "
        f"{_fmt(float(hull_mass['max_cylinder_length_for_mass_closure_m']), 3)} m."
    )
    lines.append("")
    if not bool(mass_budget["closes"]):
        lines.append(
            "> **The mass does not close.** Open limitation `LIM-MASS-01`: the hull "
            "architecture must be revisited before CDR."
        )
        lines.append("")

    lines.append("## 4. Hull architecture alternatives (preliminary)")
    lines.append("")
    lines.append(
        "Screening only: the same 1.5 m + caps geometry and the same classical formulas are "
        "reused with each material; these are not fully analysed designs."
    )
    lines.append("")
    alternative_rows: list[list[str]] = []
    for item in hull_alternatives:
        alternative_margin = (
            float(mass_budget["vehicle_total_mass_kg"])
            - float(item["total_hull_mass_kg"])
            - float(mass_budget["payload_mass_kg"])
            - float(mass_budget["estimated_subsystems_total_kg"])
        )
        alternative_rows.append(
            [
                str(item["name"]),
                _fmt(float(item["shell_mass_kg"]), 3),
                _fmt(float(item["ring_stiffener_mass_kg"]), 3),
                _fmt(float(item["total_hull_mass_kg"]), 3),
                f"{float(item['mass_delta_vs_baseline_kg']):+.3f}",
                f"{alternative_margin:+.3f}",
                _fmt(float(item["buckling_factor_unstiffened"]), 2),
                _fmt(float(item["strength_sf_indicative"]), 2),
            ]
        )
    lines.append(
        _markdown_table(
            [
                "Alternative",
                "Shell (kg)",
                "Rings (kg)",
                "Total (kg)",
                "Delta (kg)",
                "Margin (kg)",
                "Buckling factor",
                "Strength SF",
            ],
            alternative_rows,
        )
    )
    lines.append("")
    for item in hull_alternatives:
        lines.append(f"- **{item['name']}**: {item['note']} {item['buckling_note']}")
    lines.append("")

    lines.append("## 5. Buoyancy and stability")
    lines.append("")
    lines.append(f"- Weight: **{_fmt(float(buoyancy['weight_n']), 1)} N** from 60 kg x 9.81 m/s2.")
    lines.append(
        f"- Neutral displacement volume: "
        f"**{_fmt(float(buoyancy['neutral_displacement_volume_m3']), 6)} m3**; "
        f"design displacement with 1.5 kg reserve: "
        f"{_fmt(float(buoyancy['design_displacement_volume_m3']), 6)} m3."
    )
    lines.append(
        f"- Reserve buoyancy: **1.5 kg equivalent = "
        f"{_fmt(float(buoyancy['reserve_buoyancy_force_n']), 3)} N** "
        f"({_fmt(100.0 * 1.5 / float(buoyancy['vehicle_mass_kg']), 1)} % of vehicle mass)."
    )
    lines.append(
        f"- Metacentric height (fully submerged): "
        f"**{_fmt(float(buoyancy['metacentric_height_m']) * 1000.0, 1)} mm** "
        "with CB above CG."
    )
    lines.append(
        f"- Righting moment at 10 deg: "
        f"**{_fmt(float(buoyancy['righting_moment_n_m']), 3)} N.m** "
        "(W GM sin(theta))."
    )
    lines.append(
        f"- Indicative equivalent cylinder length at 300 mm for neutral displacement: "
        f"{_fmt(float(buoyancy['equivalent_cylinder_length_neutral_m']), 3)} m."
    )
    lines.append("")

    lines.append("## 6. Hydrodynamics, power and Reynolds number")
    lines.append("")
    lines.append(
        "`F_D = 0.5 rho CdA v^2`, `P_mech = F_D v`, `P_elec = P_mech / eta`, with "
        "`CdA = 0.025 m2` and `eta = 0.45`."
    )
    lines.append("")
    lines.append(
        _markdown_table(
            ["Speed (m/s)", "Drag (N)", "Mechanical (W)", "Electrical (W)"],
            [
                [
                    _fmt(float(row["speed_m_s"]), 1),
                    _fmt(float(row["drag_force_n"]), 3),
                    _fmt(float(row["mechanical_power_w"]), 3),
                    _fmt(float(row["electrical_power_w"]), 3),
                ]
                for row in hydrodynamics["table"]
            ],
        )
    )
    lines.append("")
    lines.append(
        f"At 1.5 m/s: drag **{_fmt(float(cruise['drag_force_n']), 3)} N**, mechanical "
        f"{_fmt(float(cruise['mechanical_power_w']), 3)} W, electrical "
        f"**{_fmt(float(cruise['electrical_power_w']), 3)} W**."
    )
    lines.append("")
    lines.append(
        f"Reynolds number at 1.5 m/s: `Re = rho v L / mu = "
        f"{_fmt_grouped(float(reynolds['reynolds_number']))}` "
        f"(L = {_fmt(float(reynolds['length_m']), 1)} m, "
        f"mu = {float(reynolds['dynamic_viscosity_pa_s']):.3e} Pa.s, "
        f"nu = {float(reynolds['kinematic_viscosity_m2_s']):.3e} m2/s); turbulent flow."
    )
    lines.append("")

    lines.append("## 7. Thruster sizing")
    lines.append("")
    lines.append(
        f"50 N-class thrusters with a {_fmt(float(thrusters['sizing_margin']), 1)} sizing margin:"
    )
    lines.append("")
    lines.append(
        f"- Cruise (1.5 m/s): required {_fmt(float(thrusters['required_thrust_cruise_n']), 2)} N "
        f"-> **{int(thrusters['thruster_count_cruise'])} thruster(s)**."
    )
    lines.append(
        f"- Max speed (2.5 m/s): required "
        f"{_fmt(float(thrusters['required_thrust_max_speed_n']), 2)} N "
        f"-> **{int(thrusters['thruster_count_max_speed'])} thrusters** "
        f"({int(thrusters['thruster_count_max_speed'])} x 50 N = "
        f"{_fmt(float(thrusters['installed_thrust_max_speed_n']), 0)} N installed, "
        f"{_fmt(100.0 * float(thrusters['thruster_utilisation_max_speed']), 1)} % utilisation)."
    )
    lines.append(
        f"- Without the margin, max speed needs "
        f"{int(thrusters['thruster_count_max_speed_no_margin'])} thrusters."
    )
    lines.append("")

    lines.append("## 8. Vertical transit and energy")
    lines.append("")
    lines.append(
        "Steady state in neutral trim: `T = 0.5 rho CdA v_vert^2` (drag only). "
        "The 60 kg weight is carried by ballast/buoyancy, not by the thruster."
    )
    lines.append("")
    lines.append(
        f"- Ascent at 0.6 m/s: thrust estimate "
        f"**{_fmt(float(vertical['vertical_thrust_estimate_ascent_n']), 3)} N**, time "
        f"**{_fmt(float(vertical['ascent_time_s']), 2)} s**, electrical power "
        f"{_fmt(float(vertical['ascent_electrical_power_w']), 2)} W, energy "
        f"**{_fmt(float(vertical['ascent_electrical_energy_j']), 1)} J**."
    )
    lines.append(
        f"- Descent at 0.5 m/s: thrust estimate "
        f"{_fmt(float(vertical['vertical_thrust_estimate_descent_n']), 3)} N, time "
        f"{_fmt(float(vertical['descent_time_s']), 2)} s, electrical energy "
        f"{_fmt(float(vertical['descent_electrical_energy_j']), 1)} J."
    )
    lines.append(
        f"- With the 1.5 kg reserve (14.7 N): ascent needs "
        f"{_fmt(float(vertical['ascent_thrust_with_reserve_n']), 2)} N of thrust; "
        f"descent against the reserve needs "
        f"{_fmt(float(vertical['descent_thrust_with_reserve_n']), 2)} N."
    )
    lines.append(
        f"- For reference, hoisting 60 kg by 100 m would take "
        f"{_fmt_grouped(float(vertical['potential_energy_100m_j']))} J of potential energy; "
        "the baseline avoids that by transiting ballasted."
    )
    lines.append("")

    lines.append("## 9. Check summary")
    lines.append("")
    lines.append(
        _markdown_table(
            ["ID", "Check", "Computed", "Expected", "Result"],
            [
                [
                    str(check["id"]),
                    str(check["name"]),
                    _fmt(float(check["computed"]), 3),
                    _fmt(float(check["expected"]), 3),
                    "PASS" if check["passes"] else "FAIL",
                ]
                for check in checks
            ],
        )
    )
    lines.append("")
    lines.append(
        f"Result: **{int(summary['checks_passed'])}/{int(summary['checks_total'])} checks passed**"
        + (" - overall PASS." if bool(summary["overall_pass"]) else " - overall FAIL.")
        + f" Open design limitations: {int(summary['limitations_open'])}."
    )
    lines.append("")
    limitations = result["limitations"]
    if limitations:
        lines.append("### Open design limitations")
        lines.append("")
        lines.append(
            _markdown_table(
                ["ID", "Limitation", "Status", "Key numbers"],
                [
                    [
                        str(item["id"]),
                        str(item["name"]),
                        str(item["status"]).upper(),
                        f"margin {_fmt(float(item['mass_margin_kg']), 3)} kg; "
                        f"shortfall {_fmt(float(item['shortfall_kg']), 3)} kg; "
                        f"hull {_fmt(float(item['hull_structural_mass_kg']), 3)} kg",
                    ]
                    for item in limitations
                ],
            )
        )
        lines.append("")
        for item in limitations:
            lines.append(f"- **{item['id']} action:** {item['action']}")
        lines.append("")
    lines.append("## Analysis limitations")
    lines.append("")
    lines.append(
        "- Closed-form membrane and classical buckling estimates only; no FEA, eigenvalue "
        "buckling analysis, imperfection sensitivity study or hydrostatic chamber test."
    )
    lines.append(
        "- Constant CdA and constant propulsion efficiency; no CFD, no speed-dependent "
        "resistance, no propeller open-water map."
    )
    lines.append(
        "- Stability assumes a fully submerged, single-compartment body with no free surface "
        "and no ballast dynamics."
    )
    lines.append(
        "- Vertical transit is steady state; acceleration, currents and tether effects are not "
        "modelled."
    )
    lines.append(
        "- Hull and subsystem masses are estimates: 1.5 m baseline of a 1.5-2.0 m architecture, "
        "top-down subsystem allocations, no supplier data; the material alternatives are "
        "screening only."
    )
    lines.append("")
    lines.append("## Reproduce")
    lines.append("")
    lines.append("```bash")
    lines.append("python3 analysis/run_p3_analysis.py")
    lines.append("```")
    lines.append("")
    return "\n".join(lines)


def run() -> dict[str, Any]:
    """Compute all sections, checks and generated outputs."""
    params = load_parameters(PARAMETERS_PATH)
    parameter_sha256 = hashlib.sha256(PARAMETERS_PATH.read_bytes()).hexdigest()

    hydrostatics = compute_hydrostatics(params)
    differential_pressure = float(hydrostatics["design_point"]["differential_pressure_pa"])
    hull = compute_hull_strength(params, differential_pressure)
    hull_mass = compute_hull_mass(
        params,
        float(hull["selected_wall_thickness_mm"]),
        float(hydrostatics["seawater_density_kg_m3"]),
    )
    hull_alternatives = compute_hull_alternatives(
        params,
        differential_pressure,
        float(hull_mass["hull_structural_mass_kg"]),
    )
    buoyancy = compute_buoyancy_and_stability(params)
    hydrodynamics = compute_hydrodynamics(params)
    thrusters = compute_thrusters(params, hydrodynamics)
    vertical = compute_vertical_transit(params)
    checks = build_checks(
        params,
        hydrostatics,
        hull,
        hull_mass,
        hull_alternatives,
        buoyancy,
        hydrodynamics,
        thrusters,
        vertical,
    )

    passed = sum(1 for check in checks if bool(check["passes"]))
    failed = len(checks) - passed
    mass_budget = hull_mass["mass_budget"]
    limitations: list[dict[str, Any]] = []
    if not bool(mass_budget["closes"]):
        limitations.append(
            {
                "id": "LIM-MASS-01",
                "name": "Pressure-hull mass does not close within the 60 kg vehicle budget",
                "status": "open",
                "severity": "major",
                "hull_structural_mass_kg": hull_mass["hull_structural_mass_kg"],
                "hull_mass_fraction_of_vehicle": hull_mass["hull_mass_fraction_of_vehicle"],
                "available_after_hull_and_payload_kg": mass_budget[
                    "available_for_battery_thrusters_electronics_kg"
                ],
                "estimated_subsystems_kg": mass_budget["estimated_subsystems_total_kg"],
                "mass_margin_kg": mass_budget["mass_margin_kg"],
                "shortfall_kg": mass_budget["shortfall_kg"],
                "statement": (
                    "The 10 mm Al hull at the 1.5-2.0 m architecture length consumes most of "
                    "the 60 kg budget; the nominal battery/thruster/electronics estimate "
                    "exceeds the mass left after the 5 kg payload. The pressure hull alone "
                    "also displaces more seawater than the whole vehicle weighs, so a 60 kg "
                    "vehicle would need large trim ballast. The hull architecture must be "
                    "revisited."
                ),
                "action": (
                    "Revisit the hull architecture (shorter pressure hull, 8 mm "
                    "ring-stiffened wall or composite) and re-run P3 before CDR."
                ),
            }
        )
    result: dict[str, Any] = {
        "schema": "auv-p3-results/1.0",
        "parameter_sha256": parameter_sha256,
        "summary": {
            "checks_total": len(checks),
            "checks_passed": passed,
            "checks_failed": failed,
            "overall_pass": failed == 0,
            "limitations_open": len(limitations),
            "mass_budget_closes": bool(mass_budget["closes"]),
            "hull_structural_mass_kg": hull_mass["hull_structural_mass_kg"],
            "mass_margin_kg": mass_budget["mass_margin_kg"],
            "selected_wall_thickness_mm": hull["selected_wall_thickness_mm"],
        },
        "hydrostatics": hydrostatics,
        "hull_strength": hull,
        "hull_mass": hull_mass,
        "hull_alternatives": hull_alternatives,
        "buoyancy_and_stability": buoyancy,
        "hydrodynamics": hydrodynamics,
        "thrusters": thrusters,
        "vertical_transit": vertical,
        "checks": checks,
        "limitations": limitations,
    }

    write_json(RESULTS_PATH, _normalise(result))
    write_csv(PRESSURE_CSV_PATH, PRESSURE_CSV_FIELDS, pressure_csv_rows(hydrostatics))
    write_csv(DRAG_CSV_PATH, DRAG_CSV_FIELDS, drag_csv_rows(hydrodynamics))
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(render_report(result), encoding="utf-8")
    return result


def main() -> int:
    """Run the analysis, print a summary and return a non-zero exit on failed checks."""
    result = run()
    summary = result["summary"]
    design = result["hydrostatics"]["design_point"]
    hull = result["hull_strength"]
    selected = hull["selected"]
    cruise = result["hydrodynamics"]["cruise_point"]
    reynolds = result["hydrodynamics"]["reynolds"]
    thrusters = result["thrusters"]
    hull_mass = result["hull_mass"]
    mass_budget = hull_mass["mass_budget"]
    print("AUV P3 mechanical and hydrodynamics analysis")
    print(f"  absolute pressure at 100 m: {float(design['absolute_pressure_pa']):.1f} Pa")
    print(f"  differential pressure at 100 m: {float(design['differential_pressure_pa']):.1f} Pa")
    print(f"  selected wall thickness: {float(hull['selected_wall_thickness_mm']):.0f} mm")
    print(f"  yield safety factor: {float(selected['yield_safety_factor']):.2f}")
    print(f"  buckling factor: {float(selected['buckling_factor']):.2f}")
    print(f"  drag at 1.5 m/s: {float(cruise['drag_force_n']):.3f} N")
    print(f"  electrical power at 1.5 m/s: {float(cruise['electrical_power_w']):.3f} W")
    print(f"  Reynolds number at 1.5 m/s: {float(reynolds['reynolds_number']):.1f}")
    print(f"  thrusters at max speed: {int(thrusters['thruster_count_max_speed'])} x 50 N")
    print(f"  hull structural mass: {float(hull_mass['hull_structural_mass_kg']):.3f} kg")
    print(f"  mass margin vs 60 kg: {float(mass_budget['mass_margin_kg']):.3f} kg")
    print(f"  mass budget closes: {bool(mass_budget['closes'])}")
    print(
        f"  open design limitations: {len(result['limitations'])}"
        + (
            " (" + ", ".join(str(item["id"]) for item in result["limitations"]) + ")"
            if result["limitations"]
            else ""
        )
    )
    print(f"  checks: {int(summary['checks_passed'])}/{int(summary['checks_total'])} passed")
    failures = [check for check in result["checks"] if not bool(check["passes"])]
    for check in failures:
        print(f"  FAIL {check['id']}: {check['name']}")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
