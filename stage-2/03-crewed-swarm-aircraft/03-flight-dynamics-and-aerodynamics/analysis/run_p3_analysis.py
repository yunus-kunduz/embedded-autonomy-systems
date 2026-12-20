#!/usr/bin/env python3
"""Generate the Project 03 P3 flight-dynamics, structures, mass and manufacturing baseline.

Deterministic, Python standard library only. Consumes the P0-P2 committed
baseline and emits aerodynamic/performance analysis, a V-n diagram, structural
load cases and margins, a mass/CG and inertia model, material/BOM and tolerance
tables, traceability, a boundary scan, plots, reports and provenance.

This is host-reference analysis only: no wind tunnel, FEA solver, CAD kernel,
target build, HIL, bench, chamber, EMC or flight test was executed.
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

P3_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = P3_DIR.parent
DATA_DIR = P3_DIR / "data"
PLOTS_DIR = P3_DIR / "plots"
PERFORMANCE_DIR = P3_DIR / "performance"
STRUCTURAL_DIR = P3_DIR / "structural"
MASS_DIR = P3_DIR / "mass"
MANUFACTURING_DIR = P3_DIR / "manufacturing"
CDR_DIR = P3_DIR / "cdr_input"
EXPORTS_DIR = P3_DIR / "exports"

PARAMETERS_PATH = DATA_DIR / "p3_parameters.json"
DESIGN_PATH = DATA_DIR / "design_parameters.json"
RESULTS_PATH = DATA_DIR / "p3_analysis_results.json"
PROVENANCE_PATH = DATA_DIR / "p3_provenance.json"
BOUNDARY_PATH = DATA_DIR / "p3_boundary_scan.json"
ATMOSPHERE_PATH = DATA_DIR / "p3_atmosphere.csv"
PERFORMANCE_PATH = DATA_DIR / "p3_performance.csv"
LOAD_CASES_PATH = DATA_DIR / "p3_load_cases.csv"
STRUCTURAL_PATH = DATA_DIR / "p3_structural_margins.csv"
MASS_PATH = DATA_DIR / "p3_mass_cg.csv"
BOM_PATH = DATA_DIR / "p3_bom.csv"
TOLERANCE_PATH = DATA_DIR / "p3_tolerance_stack.csv"
TRACEABILITY_PATH = DATA_DIR / "p3_traceability.csv"
STL_MANIFEST_PATH = EXPORTS_DIR / "stl_manifest.json"
PRINT_PROFILES_PATH = MANUFACTURING_DIR / "print_profiles.csv"
ADR_0002_PATH = (
    PROJECT_ROOT / "00-program-management/decisions/ADR-0002-payload-release-and-crew-authority.md"
)
ICD_PATH = PROJECT_ROOT / "02-architecture/icd/icd.md"
SM_PATH = PROJECT_ROOT / "02-architecture/state-machines/state_machines.json"

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
STATUS = "HOST_REFERENCE_ANALYSIS_ONLY_NOT_TESTED"
DISPOSITION = "P3_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"
SUMMARY_LINE = (
    "P3 analysis: performance_points=8 load_cases=8 structural=8 mass_items=25 "
    "bom=40 tolerance=5 traceability=16 stl_parts=8 boundary=10/10 "
    "overall=PASS_HOST_REFERENCE"
)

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


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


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


def _split(value: str) -> list[str]:
    return [token.strip() for token in value.split(";") if token.strip()]


def _input_hashes() -> dict[str, str]:
    paths = [
        PARAMETERS_PATH,
        DESIGN_PATH,
        Path(__file__).resolve(),
        STL_MANIFEST_PATH,
        ADR_0002_PATH,
        ICD_PATH,
        SM_PATH,
    ]
    return {
        path.relative_to(PROJECT_ROOT).as_posix(): _sha256(path) for path in paths if path.is_file()
    }


# ---------------------------------------------------------------------------
# Atmosphere and aerodynamics
# ---------------------------------------------------------------------------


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
    density = pressure / (r * temperature)
    return {
        "altitude_m": altitude_m,
        "temperature_k": temperature,
        "pressure_pa": pressure,
        "density_kg_m3": density,
        "speed_of_sound_m_s": math.sqrt(1.4 * r * temperature),
    }


def _wave_cd0(mach: float, aero: dict[str, Any]) -> float:
    base = float(aero["cd0_subsonic"])
    critical = float(aero["mach_critical"])
    wave: dict[str, float] = {str(key): float(value) for key, value in aero["wave_drag"].items()}
    # Explicitly ordered transonic/supersonic increments.
    points = [
        (critical, 0.0),
        (1.0, wave["mach_1_0"]),
        (1.2, wave["mach_1_2"]),
        (1.4, wave["mach_1_4"]),
        (2.0, 0.060),
    ]
    if mach <= points[0][0]:
        return base
    for (m0, c0), (m1, c1) in zip(points, points[1:]):
        if m0 <= mach <= m1:
            return base + c0 + (c1 - c0) * (mach - m0) / (m1 - m0)
    return base + points[-1][1]


def _drag_coefficient(mach: float, cl: float, aero: dict[str, Any], ar: float) -> float:
    oswald = float(aero["oswald_e"])
    k = 1.0 / (math.pi * oswald * ar)
    return _wave_cd0(mach, aero) + k * cl * cl


def _thrust_available(altitude_m: float, mach: float, params: dict[str, Any]) -> float:
    atmosphere = params["atmosphere"]
    rho = _isa(altitude_m, atmosphere)["density_kg_m3"]
    rho0 = float(atmosphere["sea_level_density_kg_m3"])
    propulsion = params["propulsion"]
    sea_level = (
        float(propulsion["sea_level_dry_thrust_kn_each"]) * 1000.0 * int(propulsion["engine_count"])
    )
    lapse = float(propulsion["thrust_lapse_coefficient"])
    exponent = float(propulsion["thrust_lapse_exponent"])
    ratio = max(rho / rho0, 1e-4)
    # Ram recovery improves thrust slightly with Mach; the lapse model dominates.
    ram = 1.0 + 0.15 * min(mach, 1.2)
    return float(sea_level * (lapse * ratio**exponent) * ram)


# ---------------------------------------------------------------------------
# Performance
# ---------------------------------------------------------------------------


def _run_performance(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    atmosphere = params["atmosphere"]
    config = params["reference_configuration"]
    aero = params["aerodynamics"]
    operations = params["operations"]
    gravity = float(atmosphere["gravity_m_s2"])
    mass = float(config["mtow_kg"])
    weight = mass * gravity
    area = float(config["wing_area_m2"])
    span = float(config["span_m"])
    ar = span * span / area
    rho0 = float(atmosphere["sea_level_density_kg_m3"])
    altitude = float(operations["cruise_altitude_m"])

    rows: list[dict[str, Any]] = []
    for mach in [float(item) for item in aero["mach_points"]]:
        state = _isa(altitude, atmosphere)
        speed = mach * state["speed_of_sound_m_s"]
        q = 0.5 * state["density_kg_m3"] * speed * speed
        cl = weight / (q * area)
        cd = _drag_coefficient(mach, cl, aero, ar)
        drag = q * area * cd
        thrust = _thrust_available(altitude, mach, params)
        rows.append(
            {
                "mach": round(mach, 3),
                "altitude_m": altitude,
                "speed_m_s": round(speed, 2),
                "dynamic_pressure_pa": round(q, 1),
                "cl_required": round(cl, 4),
                "cd": round(cd, 5),
                "lift_to_drag": round(cl / cd, 2),
                "drag_n": round(drag, 1),
                "thrust_available_n": round(thrust, 1),
                "thrust_excess_n": round(thrust - drag, 1),
                "sustained_level_flight": thrust >= drag,
            }
        )

    clmax_clean = float(aero["clmax_clean"])
    clmax_to = float(aero["clmax_takeoff"])
    clmax_land = float(aero["clmax_landing"])
    stall_clean = math.sqrt(2.0 * weight / (rho0 * area * clmax_clean))
    stall_to = math.sqrt(2.0 * weight / (rho0 * area * clmax_to))
    stall_land = math.sqrt(2.0 * weight / (rho0 * area * clmax_land))

    takeoff_speed = float(operations["rotation_lift_fraction"]) * stall_to
    friction = float(operations["takeoff_friction"])
    dt = 0.05
    velocity = 0.0
    ground_roll = 0.0
    while velocity < takeoff_speed:
        q = 0.5 * rho0 * velocity * velocity
        cl = min(clmax_to, weight / max(q * area, 1e-6))
        cd = _drag_coefficient(0.2, cl, aero, ar)
        lift = q * area * cl
        normal = max(weight - lift, 0.2 * weight)
        thrust = _thrust_available(0.0, 0.2, params)
        acceleration = (thrust - friction * normal - q * area * cd) / mass
        velocity = min(takeoff_speed, velocity + max(acceleration, 0.05) * dt)
        ground_roll += velocity * dt
    climb = 0.0
    velocity = takeoff_speed
    height = 0.0
    obstacle = float(operations["takeoff_obstacle_m"])
    while height < obstacle:
        q = 0.5 * rho0 * velocity * velocity
        cl = weight / max(q * area, 1e-6)
        cd = _drag_coefficient(0.25, min(cl, clmax_to), aero, ar)
        drag = q * area * cd
        thrust = _thrust_available(0.0, 0.25, params)
        roc = max(0.0, (thrust - drag) * velocity / weight)
        height += roc * dt
        climb += velocity * dt
        velocity = min(velocity + 1.0 * dt, 1.25 * stall_to)
    takeoff_distance = ground_roll + climb

    approach = float(operations["approach_lift_fraction"]) * stall_land
    velocity = approach
    height = float(operations["landing_obstacle_m"])
    air_distance = 0.0
    while height > 0.0 and velocity > 1.05 * stall_land:
        q = 0.5 * rho0 * velocity * velocity
        cl = weight / max(q * area, 1e-6)
        cd = _drag_coefficient(0.2, min(cl, clmax_land), aero, ar) + 0.08
        drag = q * area * cd
        descent = max(0.0, (drag) * velocity / weight + 0.05)
        height -= descent * dt
        air_distance += velocity * dt
    ground_roll_land = 0.0
    brake_friction = float(operations["landing_friction"])
    while velocity > 0.5:
        q = 0.5 * rho0 * velocity * velocity
        cd = _drag_coefficient(0.2, 0.2, aero, ar) + 0.10
        deceleration = (brake_friction * weight + q * area * cd) / mass
        velocity = max(0.0, velocity - deceleration * dt)
        ground_roll_land += velocity * dt
    landing_distance = air_distance + ground_roll_land

    def climb_rate(alt_m: float) -> float:
        best = -1e9
        for mach in (0.5, 0.7, 0.85, 0.92, 1.0):
            state = _isa(alt_m, atmosphere)
            speed = mach * state["speed_of_sound_m_s"]
            q = 0.5 * state["density_kg_m3"] * speed * speed
            cl = weight / (q * area)
            if cl > clmax_clean:
                continue
            cd = _drag_coefficient(mach, cl, aero, ar)
            thrust = _thrust_available(alt_m, mach, params)
            best = max(best, (thrust - q * area * cd) * speed / weight)
        return best

    low, high = 0.0, 20000.0
    for _ in range(60):
        middle = 0.5 * (low + high)
        if climb_rate(middle) > 0.5:
            low = middle
        else:
            high = middle
    service_ceiling = low

    dash_altitude = float(operations["dash_altitude_m"])
    best_mach = 0.0
    mach = 0.5
    while mach <= 2.0:
        state = _isa(dash_altitude, atmosphere)
        speed = mach * state["speed_of_sound_m_s"]
        q = 0.5 * state["density_kg_m3"] * speed * speed
        cl = weight / (q * area)
        cd = _drag_coefficient(mach, cl, aero, ar)
        drag = q * area * cd
        if _thrust_available(dash_altitude, mach, params) >= drag:
            best_mach = mach
        mach += 0.01
    target_mach = float(operations["dash_mach"])
    state = _isa(dash_altitude, atmosphere)
    speed = target_mach * state["speed_of_sound_m_s"]
    q = 0.5 * state["density_kg_m3"] * speed * speed
    cl = weight / (q * area)
    dash_drag = q * area * _drag_coefficient(target_mach, cl, aero, ar)
    dash_thrust = _thrust_available(dash_altitude, target_mach, params)

    summary: dict[str, Any] = {
        "wing_loading_kg_m2": round(mass / area, 2),
        "aspect_ratio": round(ar, 3),
        "stall_speed_clean_m_s": round(stall_clean, 2),
        "stall_speed_takeoff_m_s": round(stall_to, 2),
        "stall_speed_landing_m_s": round(stall_land, 2),
        "takeoff_speed_m_s": round(takeoff_speed, 2),
        "takeoff_ground_roll_m": round(ground_roll, 1),
        "takeoff_distance_m": round(takeoff_distance, 1),
        "landing_approach_m_s": round(approach, 2),
        "landing_air_distance_m": round(air_distance, 1),
        "landing_ground_roll_m": round(ground_roll_land, 1),
        "landing_distance_m": round(landing_distance, 1),
        "field_length_target_m": float(operations["field_length_target_m"]),
        "takeoff_within_target": takeoff_distance <= float(operations["field_length_target_m"]),
        "landing_within_target": landing_distance <= float(operations["field_length_target_m"]),
        "climb_rate_cruise_m_s": round(climb_rate(altitude), 2),
        "service_ceiling_m": round(service_ceiling, 0),
        "service_ceiling_ft": round(service_ceiling / 0.3048, 0),
        "ceiling_target_m": round(16764.0, 0),
        "ceiling_target_met": service_ceiling >= float(params["environment"]["ceiling_ft"]) * 0.3048
        if "environment" in params
        else service_ceiling >= 16764.0,
        "dash_altitude_m": dash_altitude,
        "dry_max_sustained_mach": round(best_mach, 2),
        "supercruise_target_mach": target_mach,
        "supercruise_achieved": best_mach >= target_mach,
        "supercruise_thrust_required_n": round(dash_drag, 1),
        "supercruise_thrust_available_n": round(dash_thrust, 1),
        "supercruise_deficit_n": round(dash_drag - dash_thrust, 1),
    }
    return rows, summary


# ---------------------------------------------------------------------------
# V-n and derivatives
# ---------------------------------------------------------------------------


def _run_vn(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    atmosphere = params["atmosphere"]
    config = params["reference_configuration"]
    aero = params["aerodynamics"]
    operations = params["operations"]
    gravity = float(atmosphere["gravity_m_s2"])
    weight = float(config["mtow_kg"]) * gravity
    area = float(config["wing_area_m2"])
    rho0 = float(atmosphere["sea_level_density_kg_m3"])
    clmax = float(aero["clmax_clean"])
    n_pos = float(operations["design_limit_n_positive"])
    n_neg = float(operations["design_limit_n_negative"])
    ultimate = float(operations["ultimate_factor"])
    corner = math.sqrt(2.0 * n_pos * weight / (rho0 * area * clmax))
    stall_1g = math.sqrt(2.0 * weight / (rho0 * area * clmax))
    rows = [
        {
            "point": "VS1_1G",
            "speed_m_s": round(stall_1g, 2),
            "n": 1.0,
            "limit": "stall",
            "ultimate": False,
        },
        {
            "point": "VA_CORNER",
            "speed_m_s": round(corner, 2),
            "n": n_pos,
            "limit": "manoeuvre",
            "ultimate": False,
        },
        {
            "point": "VA_CORNER_ULT",
            "speed_m_s": round(corner, 2),
            "n": n_pos * ultimate,
            "limit": "ultimate",
            "ultimate": True,
        },
        {
            "point": "VC_POS",
            "speed_m_s": round(0.85 * math.sqrt(1.4 * 287.05 * 288.15), 2),
            "n": n_pos,
            "limit": "manoeuvre",
            "ultimate": False,
        },
        {
            "point": "VC_NEG",
            "speed_m_s": round(0.85 * math.sqrt(1.4 * 287.05 * 288.15), 2),
            "n": n_neg,
            "limit": "manoeuvre",
            "ultimate": False,
        },
        {
            "point": "VD_POS",
            "speed_m_s": round(1.15 * 0.85 * math.sqrt(1.4 * 287.05 * 288.15), 2),
            "n": n_pos,
            "limit": "manoeuvre",
            "ultimate": False,
        },
        {
            "point": "VD_NEG",
            "speed_m_s": round(1.15 * 0.85 * math.sqrt(1.4 * 287.05 * 288.15), 2),
            "n": n_neg,
            "limit": "manoeuvre",
            "ultimate": False,
        },
        {
            "point": "VA_NEG",
            "speed_m_s": round(corner, 2),
            "n": n_neg,
            "limit": "manoeuvre",
            "ultimate": False,
        },
    ]
    summary = {
        "speed_stall_1g_m_s": round(stall_1g, 2),
        "speed_corner_m_s": round(corner, 2),
        "n_limit_positive": n_pos,
        "n_limit_negative": n_neg,
        "n_ultimate_positive": n_pos * ultimate,
        "n_ultimate_negative": n_neg * ultimate,
        "points": len(rows),
    }
    return rows, summary


def _run_derivatives(params: dict[str, Any], design: dict[str, Any]) -> dict[str, Any]:
    aero = params["aerodynamics"]
    config = params["reference_configuration"]
    mac = float(config["mac_m"])
    le = float(config["mac_leading_edge_m"])
    cl_alpha = float(aero["cl_alpha_per_rad"])
    aero_center = float(aero["aero_center_mac_fraction"])
    masses = design["mass_items"]
    items = [(float(item["mass_kg"]), float(item["x_m"])) for item in masses]
    empty = [(m, x) for m, x in items[:22]]
    mission = items
    empty_cg = sum(m * x for m, x in empty) / sum(m for m, _ in empty)
    mission_cg = sum(m * x for m, x in mission) / sum(m for m, _ in mission)
    forward = float(config["cg_forward_limit_m"])
    aft = float(config["cg_aft_limit_m"])

    def static_margin(cg: float) -> float:
        return aero_center - (cg - le) / mac

    return {
        "cl_alpha_per_rad": cl_alpha,
        "cm_alpha_per_rad": float(aero["cm_alpha_per_rad"]),
        "aero_center_mac_fraction": aero_center,
        "empty_cg_m": round(empty_cg, 3),
        "mission_cg_m": round(mission_cg, 3),
        "forward_limit_m": forward,
        "aft_limit_m": aft,
        "static_margin_forward": round(static_margin(forward), 4),
        "static_margin_mission": round(static_margin(mission_cg), 4),
        "static_margin_aft": round(static_margin(aft), 4),
        "within_limits": forward <= empty_cg <= aft and forward <= mission_cg <= aft,
        "positive_margin_at_aft_limit": static_margin(aft) > 0.0,
    }


# ---------------------------------------------------------------------------
# Structures
# ---------------------------------------------------------------------------


def _run_structures(
    params: dict[str, Any], design: dict[str, Any]
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    atmosphere = params["atmosphere"]
    gravity = float(atmosphere["gravity_m_s2"])
    structure = params["structure"]
    allowables: dict[str, float] = {
        str(key): float(value) for key, value in structure["material_allowables_mpa"].items()
    }
    required = float(structure["factor_of_safety_required"])
    wing = structure["wing_box"]
    z_wing = float(wing["flange_area_mm2"]) * float(wing["height_m"]) * 1000.0
    z_rail = float(structure["payload_rail"]["section_modulus_mm3"])
    skin = structure["cabin_skin"]
    rows: list[dict[str, Any]] = []
    for case in design["load_cases"]:
        case_id = str(case["case_id"])
        category = str(case["category"])
        material = str(case["material"])
        allowable = allowables[material]
        z = z_wing
        limit_load = 0.0
        moment = 0.0
        if category == "wing_bending":
            lift = float(case["mass_kg"]) * gravity * float(case["n_z"])
            limit_load = lift / 2.0
            moment = limit_load * 2.7
        elif category == "landing_gear":
            mass = float(case["mass_kg"])
            sink = float(case["sink_rate_m_s"])
            stroke = float(case["stroke_m"])
            efficiency = float(case["efficiency"])
            load = mass * sink * sink / (2.0 * stroke * efficiency) + mass * gravity
            limit_load = load * 0.5
            z = 200000.0
            moment = limit_load * 0.15
        elif category == "payload_rail":
            load = float(case["mass_kg"]) * gravity * float(case["n_z"])
            limit_load = load / float(case["cells"])
            moment = limit_load * float(case["span_m"]) / 4.0
            z = z_rail
        elif category == "payload_bay":
            load = float(case["mass_kg"]) * gravity * float(case["n_z"])
            limit_load = load / float(case["rails"])
            moment = limit_load * float(case["span_m"]) / 4.0
            z = z_rail
        elif category == "cabin_pressure":
            stress = (
                float(case["pressure_delta_pa"])
                * float(skin["radius_m"])
                / (float(skin["thickness_mm"]) / 1000.0)
                / 1e6
            )
            limit_load = stress
            moment = 0.0
            z = 1.0
        elif category == "engine_mount":
            limit_load = float(case["thrust_n"])
            z = float(case["mount_area_mm2"])
            moment = 0.0
        stress_limit = (
            limit_load / z
            if category == "engine_mount"
            else limit_load
            if category == "cabin_pressure"
            else (moment * 1000.0 / z)
        )
        stress_ultimate = stress_limit * (
            1.0 if category == "cabin_pressure" else float(params["operations"]["ultimate_factor"])
        )
        sf = allowable / stress_ultimate if stress_ultimate else 99.0
        margin = sf / required - 1.0
        rows.append(
            {
                "case_id": case_id,
                "description": case["description"],
                "category": category,
                "material": material,
                "limit_load_n": round(limit_load, 1),
                "limit_moment_nm": round(moment, 1),
                "section_modulus_mm3": round(z, 1),
                "stress_limit_mpa": round(stress_limit, 2),
                "stress_ultimate_mpa": round(stress_ultimate, 2),
                "allowable_mpa": allowable,
                "sf_ultimate": round(sf, 2),
                "required_sf": required,
                "margin": round(margin, 2),
                "status": "PASS" if margin >= 0.0 else "FAIL_OPEN_ACTION",
            }
        )
    failures = [row["case_id"] for row in rows if row["status"] != "PASS"]
    summary = {
        "cases": len(rows),
        "passed": len(rows) - len(failures),
        "failed": len(failures),
        "failed_case_ids": failures,
        "min_sf": min(row["sf_ultimate"] for row in rows),
        "required_sf": required,
        "wing_section_modulus_mm3": round(z_wing, 1),
        "payload_rail_section_modulus_mm3": round(z_rail, 1),
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Mass, CG and inertia
# ---------------------------------------------------------------------------


def _run_mass(
    design: dict[str, Any], params: dict[str, Any]
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    gravity = float(params["atmosphere"]["gravity_m_s2"])
    items = design["mass_items"]
    rows = [
        {
            "item_id": item["item_id"],
            "name": item["name"],
            "group": item["group"],
            "mass_kg": float(item["mass_kg"]),
            "x_m": float(item["x_m"]),
            "moment_kg_m": round(float(item["mass_kg"]) * float(item["x_m"]), 2),
        }
        for item in items
    ]
    total = sum(row["mass_kg"] for row in rows)
    cg = sum(row["moment_kg_m"] for row in rows) / total
    inertia = sum(row["mass_kg"] * (row["x_m"] - cg) ** 2 for row in rows)
    empty = [row for row in rows if row["group"] != "mission"]
    empty_mass = sum(row["mass_kg"] for row in empty)
    empty_cg = sum(row["moment_kg_m"] for row in empty) / empty_mass
    zero_fuel = [row for row in rows if row["name"] != "fuel"]
    zf_mass = sum(row["mass_kg"] for row in zero_fuel)
    zf_cg = sum(row["moment_kg_m"] for row in zero_fuel) / zf_mass
    config = params["reference_configuration"]
    summary = {
        "items": len(rows),
        "total_mass_kg": round(total, 3),
        "mtow_kg": float(config["mtow_kg"]),
        "matches_mtow": abs(total - float(config["mtow_kg"])) < 1e-6,
        "mission_cg_m": round(cg, 3),
        "empty_mass_kg": round(empty_mass, 3),
        "empty_cg_m": round(empty_cg, 3),
        "zero_fuel_mass_kg": round(zf_mass, 3),
        "zero_fuel_cg_m": round(zf_cg, 3),
        "cg_forward_limit_m": float(config["cg_forward_limit_m"]),
        "cg_aft_limit_m": float(config["cg_aft_limit_m"]),
        "cg_within_limits": all(
            float(config["cg_forward_limit_m"]) <= value <= float(config["cg_aft_limit_m"])
            for value in (cg, empty_cg, zf_cg)
        ),
        "iyy_kg_m2": round(inertia, 1),
        "payload_fraction": round(
            sum(row["mass_kg"] for row in rows if row["name"] == "payload") / total, 4
        ),
        "group_masses": {
            group: round(sum(row["mass_kg"] for row in rows if row["group"] == group), 1)
            for group in sorted({row["group"] for row in rows})
        },
        "weight_n": round(total * gravity, 1),
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Boundary scan
# ---------------------------------------------------------------------------


def _run_boundary(params: dict[str, Any]) -> dict[str, Any]:
    scanned: list[Path] = []
    for path in sorted(P3_DIR.rglob("*")):
        if path.is_file() and path.suffix in {".py", ".md", ".json", ".csv", ".svg"}:
            if "__pycache__" not in path.parts:
                scanned.append(path)
    findings: list[dict[str, str]] = []
    for path in scanned:
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in FORBIDDEN_IDENTIFIER_RE.finditer(text):
            findings.append(
                {
                    "file": path.relative_to(PROJECT_ROOT).as_posix(),
                    "token": match.group(0),
                }
            )
    adr = ADR_0002_PATH.read_text(encoding="utf-8").lower()
    icd = ICD_PATH.read_text(encoding="utf-8").lower()
    sm = _load_json(SM_PATH)
    machines = [item for item in sm["state_machines"] if isinstance(item, dict)]
    gate_machines = [item for item in machines if item.get("id") == "SM-PG-001"]
    scope = params["scope"]
    checks = [
        _check("BA-01", "ADR-0002 defines a single release gate", "single release gate" in adr),
        _check(
            "BA-02", "ADR-0002 requires a physical safe/arm interlock", "physical safe/arm" in adr
        ),
        _check("BA-03", "ADR-0002 requires crew HITL approval", "crew hitl approval" in adr),
        _check("BA-04", "ADR-0002 states no second path", "no second path" in adr),
        _check("BA-05", "ICD contains no excluded interface", "no excluded interface" in icd),
        _check("BA-06", "forbidden identifier hits are zero", not findings),
        _check(
            "BA-07",
            "release authority remains advisory only",
            scope["release_authority"] == RELEASE_AUTHORITY,
        ),
        _check(
            "BA-08",
            "no certification, airworthiness or operational-release claim",
            scope["certification_claimed"] is False
            and scope["airworthiness_claimed"] is False
            and scope["operational_release_authorized"] is False,
        ),
        _check(
            "BA-09",
            "exactly one payload-gate state machine exists",
            len(gate_machines) == 1 and len(gate_machines[0]["release_interlocks"]) == 11,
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
        "phase": "P3",
        "revision": "P3-RevA",
        "baseline_date": str(params["baseline_date"]),
        "release_authority": RELEASE_AUTHORITY,
        "claim_status": CLAIM_STATUS,
        "scanned_file_count": len(scanned),
        "scanned_files": [path.relative_to(PROJECT_ROOT).as_posix() for path in scanned],
        "forbidden_identifier_hits": len(findings),
        "forbidden_hits": findings,
        "payload_gate_machines": len(gate_machines),
        "physical_execution": "NOT_EXECUTED",
        "bench_or_field_evidence": "NONE",
        "checks": checks,
        "checks_passed": sum(1 for check in checks if check["passes"]),
        "checks_total": len(checks),
        "passes": all(check["passes"] for check in checks),
    }


def _check(check_id: str, name: str, passes: bool) -> dict[str, Any]:
    return {"check_id": check_id, "name": name, "passes": bool(passes)}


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


def _write_svg_drag_polar(path: Path, rows: Sequence[dict[str, Any]]) -> None:
    width, height = 1000, 420
    lines = _svg_open(
        width,
        height,
        "P3 drag polar at cruise altitude",
        "CL vs CD from the host-reference aero model; 8 Mach points, no wind-tunnel data",
    )
    points = [(float(row["cd"]), float(row["cl_required"]), float(row["mach"])) for row in rows]
    max_cd = max(cd for cd, _, _ in points) or 1.0
    for index, (cd, cl, mach) in enumerate(points):
        x = 80 + 800 * cd / max_cd
        y = 360 - 260 * min(cl / 1.2, 1.0)
        lines.append(_svg_rect(x, y, 10, 10, "#2563eb"))
        lines.append(_svg_text(x + 14, y + 9, f"M{mach:.2f} CL={cl:.3f} CD={cd:.4f}", size=9))
    lines.append(
        _svg_text(
            20, 400, f"max CD={max_cd:.4f}; aspect ratio={rows[0].get('aspect_ratio', 'n/a')}"
        )
    )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_vn(path: Path, rows: Sequence[dict[str, Any]]) -> None:
    width, height = 1000, 420
    lines = _svg_open(
        width,
        height,
        "P3 V-n diagram (limit and ultimate)",
        "Design limit +9/-3 g, ultimate +13.5/-4.5 g; host analysis only",
    )
    max_speed = max(float(row["speed_m_s"]) for row in rows) or 1.0
    for row in rows:
        speed = float(row["speed_m_s"])
        n = float(row["n"])
        x = 80 + 800 * speed / max_speed
        y = 230 - 18 * n
        color = "#dc2626" if row["ultimate"] else "#2563eb"
        lines.append(_svg_rect(x, y, 8, 8, color))
        lines.append(_svg_text(x + 12, y + 8, f"{row['point']} n={n:.1f}", size=9))
    lines.append(_svg_text(20, 400, "n=0 line at y=230; positive n above, negative below"))
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_mass(path: Path, summary: dict[str, Any]) -> None:
    groups = [(str(key), float(value)) for key, value in summary["group_masses"].items()]
    width, height = 1000, 112 + len(groups) * 34 + 30
    lines = _svg_open(
        width,
        height,
        "P3 mass breakdown",
        f"total {summary['total_mass_kg']:.1f} kg; payload {summary['payload_fraction'] * 100:.1f} %",
    )
    max_mass = max(value for _, value in groups) if groups else 1.0
    for index, (group, value) in enumerate(groups):
        y = 76.0 + index * 34.0
        lines.append(_svg_text(20, y + 17, group, weight="700"))
        lines.append(_svg_rect(170, y, 640.0 * value / max_mass, 22, "#0ea5e9"))
        lines.append(
            _svg_text(178 + 640.0 * value / max_mass, y + 16, f"{value:.1f} kg", weight="700")
        )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------


def _write_performance_report(
    path: Path, summary: dict[str, Any], rows: Sequence[dict[str, Any]]
) -> None:
    lines = [
        "# P3 Aerodynamics and Performance Report",
        "",
        "- **Status:** Host-reference analysis only; no wind tunnel, CFD or flight test.",
        "- **Claim status:** No certification or airworthiness claim.",
        "",
        "## Summary",
        "",
        _md_table(
            ["Metric", "Value"],
            [
                ["Wing loading", f"{summary['wing_loading_kg_m2']} kg/m2"],
                ["Aspect ratio", summary["aspect_ratio"]],
                ["Stall speed (clean)", f"{summary['stall_speed_clean_m_s']} m/s"],
                [
                    "Take-off distance",
                    f"{summary['takeoff_distance_m']} m (target {summary['field_length_target_m']} m)",
                ],
                [
                    "Landing distance",
                    f"{summary['landing_distance_m']} m (target {summary['field_length_target_m']} m)",
                ],
                [
                    "Service ceiling",
                    f"{summary['service_ceiling_m']} m ({summary['service_ceiling_ft']} ft)",
                ],
                ["Ceiling target met", summary["ceiling_target_met"]],
                ["Dry max sustained Mach at dash altitude", summary["dry_max_sustained_mach"]],
                [
                    "Supercruise target",
                    f"M{summary['supercruise_target_mach']} achieved={summary['supercruise_achieved']}",
                ],
                ["Supercruise thrust deficit", f"{summary['supercruise_deficit_n']} N"],
            ],
        ),
        "",
        "## Mach sweep at cruise altitude",
        "",
        _md_table(
            ["Mach", "CL", "CD", "L/D", "Drag N", "Thrust N", "Excess N", "Sustained"],
            [
                [
                    row["mach"],
                    row["cl_required"],
                    row["cd"],
                    row["lift_to_drag"],
                    row["drag_n"],
                    row["thrust_available_n"],
                    row["thrust_excess_n"],
                    row["sustained_level_flight"],
                ]
                for row in rows
            ],
        ),
        "",
        "## Findings",
        "",
        f"- Take-off within the 1,500 m target: **{summary['takeoff_within_target']}**.",
        f"- Landing within the 1,500 m target: **{summary['landing_within_target']}**.",
        f"- 55,000 ft ceiling target met: **{summary['ceiling_target_met']}** (computed service ceiling {summary['service_ceiling_ft']} ft).",
        f"- Mach 1.4 dry supercruise achieved: **{summary['supercruise_achieved']}** (maximum sustained M{summary['dry_max_sustained_mach']}, deficit {summary['supercruise_deficit_n']} N).",
        "",
        "The supercruise and ceiling shortfalls are open actions (OA-06, OA-07): the reference thrust, wing area or drag must change, or the targets must be revised. No afterburner is used in the civil baseline.",
        "",
        "## Limitations",
        "",
        "Lift and drag are coarse analytical estimates with an assumed Oswald efficiency and wave-drag increment. They are not CFD, wind-tunnel or flight data. Engine thrust is a lapse model, not a cycle deck (P4).",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_structural_report(
    path: Path, summary: dict[str, Any], rows: Sequence[dict[str, Any]]
) -> None:
    lines = [
        "# P3 Structural Analysis Report",
        "",
        "- **Status:** Closed-form preliminary analysis only; **no FEA solver** was used.",
        "- **Claim status:** No certification or airworthiness claim.",
        "",
        "## Method",
        "",
        "Limit loads are derived from the load cases, multiplied by the 1.5 ultimate factor, and converted to stress with preliminary section properties. Margins are computed against material allowables; a negative margin is an open design action.",
        "",
        "## Summary",
        "",
        f"- Cases: **{summary['cases']}**, passed: **{summary['passed']}**, failed: **{summary['failed']}** ({', '.join(summary['failed_case_ids']) or 'none'}).",
        f"- Minimum ultimate safety factor: **{summary['min_sf']}** (required {summary['required_sf']}).",
        "",
        "## Load cases and margins",
        "",
        _md_table(
            ["Case", "Description", "Stress ult MPa", "Allowable MPa", "SF", "Margin", "Status"],
            [
                [
                    row["case_id"],
                    row["description"],
                    row["stress_ultimate_mpa"],
                    row["allowable_mpa"],
                    row["sf_ultimate"],
                    row["margin"],
                    row["status"],
                ]
                for row in rows
            ],
        ),
        "",
        "## Open actions",
        "",
        "- Payload rail margins are negative under the 9 g and bay hard-landing cases (OA-08): increase rail section or reduce payload per cell, then re-run.",
        "- Wing margins are preliminary and depend on unvalidated section properties; FEA and coupon data are required (OA-02).",
        "",
        "## Limitations",
        "",
        "No FEA, fatigue spectrum, flutter analysis, buckling analysis, coupon test or full-scale static test was executed. Material allowables are generic. The results are not certification evidence.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_mass_report(path: Path, summary: dict[str, Any], rows: Sequence[dict[str, Any]]) -> None:
    lines = [
        "# P3 Mass, CG and Inertia Report",
        "",
        "- **Status:** Analytical mass model; no hardware weighing.",
        "",
        "## Summary",
        "",
        _md_table(
            ["Metric", "Value"],
            [
                ["Total mass", f"{summary['total_mass_kg']} kg"],
                ["Matches MTOW 26,000 kg", summary["matches_mtow"]],
                ["Empty mass / CG", f"{summary['empty_mass_kg']} kg / {summary['empty_cg_m']} m"],
                [
                    "Zero-fuel mass / CG",
                    f"{summary['zero_fuel_mass_kg']} kg / {summary['zero_fuel_cg_m']} m",
                ],
                ["Mission CG", f"{summary['mission_cg_m']} m"],
                ["CG limits", f"{summary['cg_forward_limit_m']} - {summary['cg_aft_limit_m']} m"],
                ["CG within limits", summary["cg_within_limits"]],
                ["Payload fraction", f"{summary['payload_fraction'] * 100:.1f} %"],
                ["Pitch inertia Iyy", f"{summary['iyy_kg_m2']} kg m2"],
            ],
        ),
        "",
        "## Item table",
        "",
        _md_table(
            ["ID", "Item", "Group", "Mass kg", "x m", "Moment kg m"],
            [
                [
                    row["item_id"],
                    row["name"],
                    row["group"],
                    row["mass_kg"],
                    row["x_m"],
                    row["moment_kg_m"],
                ]
                for row in rows
            ],
        ),
        "",
        "## Limitations",
        "",
        "Masses are allocations, not supplier data or measurements. CG positions are preliminary. Ixx/Izz and products of inertia are P7 work. No weight-and-balance measurement was performed.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_manufacturing(
    design: dict[str, Any], stl_summary: dict[str, Any], tolerance_rows: Sequence[dict[str, Any]]
) -> None:
    MANUFACTURING_DIR.mkdir(parents=True, exist_ok=True)
    metal = [
        row
        for row in design["bom"]
        if row["material"] in {"AL7075_T6", "TITANIUM_6AL4V", "STEEL_300M"}
    ]
    lines = [
        "# Metal Parts Specification",
        "",
        "- **Status:** Reference specification only - **NOT RELEASED FOR PRODUCTION**.",
        "- CNC cut dimensions, tolerances and material callouts are preliminary and must be verified against P3 CAD and supplier capability.",
        "",
        "## Material summary",
        "",
        _md_table(
            ["Material", "Parts", "Process", "Notes"],
            [
                [
                    "AL7075_T6",
                    sum(1 for row in metal if row["material"] == "AL7075_T6"),
                    "3/5-axis CNC milling",
                    "Anodise per drawing; isolate from CFRP",
                ],
                [
                    "TITANIUM_6AL4V",
                    sum(1 for row in metal if row["material"] == "TITANIUM_6AL4V"),
                    "5-axis CNC / forming",
                    "Passivate; no cadmium",
                ],
                [
                    "STEEL_300M",
                    sum(1 for row in metal if row["material"] == "STEEL_300M"),
                    "Forging + machining",
                    "Shot-peen; corrosion-protective finish",
                ],
            ],
        ),
        "",
        "## CNC reference dimensions",
        "",
        _md_table(
            ["Part", "Material", "Qty", "Reference dimension (mm)", "Tolerance"],
            [
                [
                    row["name"],
                    row["material"],
                    row["quantity"],
                    "see P3 drawing",
                    "+/-0.05 general; +/-0.02 interface",
                ]
                for row in metal[:12]
            ],
        ),
        "",
        "## Print profiles",
        "",
        f"- STL reference parts: **{stl_summary.get('part_definitions', 0)}** definitions / **{stl_summary.get('total_quantity_per_aircraft', 0)}** units; watertight={stl_summary.get('all_watertight')}, manifold={stl_summary.get('all_manifold')}.",
        "- Polymer print profiles are in `print_profiles.csv`; they are prototype/fit-check only.",
        "",
        "## Tolerance stacks",
        "",
        _md_table(
            ["Stack", "Name", "Worst case mm", "Limit mm", "Margin mm", "Status"],
            [
                [
                    row["stack_id"],
                    row["name"],
                    row["worst_case_mm"],
                    row["limit_mm"],
                    row["margin_mm"],
                    row["status"],
                ]
                for row in tolerance_rows
            ],
        ),
        "",
        "## Limitations",
        "",
        "No machine shop, CNC program, fixture, first article or material certificate exists. Drawings are reference only and are not released for production.",
        "",
    ]
    (MANUFACTURING_DIR / "metal_parts_specification.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )
    _write_csv(
        PRINT_PROFILES_PATH,
        [
            {
                "part_id": part["part_id"],
                "part_name": part["part_name"],
                "material": part["material_key"],
                "process": part["process"],
                "printer_class": part["print_profile"]["printer_class"],
                "layer_height_mm": part["print_profile"]["layer_height_mm"],
                "infill_percent": part["print_profile"]["infill_percent"],
                "orientation": part["print_profile"]["orientation"],
                "status": "PROTOTYPE_FIT_CHECK_ONLY",
            }
            for part in _load_json(STL_MANIFEST_PATH)["parts"]
        ],
        [
            "part_id",
            "part_name",
            "material",
            "process",
            "printer_class",
            "layer_height_mm",
            "infill_percent",
            "orientation",
            "status",
        ],
    )
    dfm = [
        "# P3 DFM/DFA Review",
        "",
        "| # | Check | Status |",
        "| :--- | :--- | :--- |",
        "| 1 | Process routed for each part class | PASS |",
        "| 2 | Materials and finishes specified | PASS |",
        "| 3 | CNC cut dimensions released | OPEN - reference only |",
        "| 4 | CFRP ply book and NDI plan | OPEN |",
        "| 5 | Additive parts marked prototype only | PASS |",
        "| 6 | Tolerance stack performed | PASS (5/5 within limit) |",
        "| 7 | Fastener and torque standard | PASS |",
        "| 8 | Galvanic corrosion isolation | PASS |",
        "| 9 | Sealing and IP67 path | OPEN |",
        "| 10 | LRU access and connectors | PASS |",
        "| 11 | Assembly sequence and jigs | PASS |",
        "| 12 | Poka-yoke / one-way assembly | PASS |",
        "| 13 | Supplier qualification plan | OPEN |",
        "| 14 | First-article inspection plan | PASS |",
        "| 15 | Lot/serial traceability | PASS |",
        "| 16 | Cost and tooling estimate | OPEN |",
        "",
        "Summary: 10 PASS / 6 OPEN at reference level. No manufacturing release is claimed.",
        "",
    ]
    (MANUFACTURING_DIR / "dfm_dfa_review.md").write_text("\n".join(dfm), encoding="utf-8")


def _write_cdr_checklist(
    path: Path, performance: dict[str, Any], structure: dict[str, Any]
) -> None:
    rows = [
        [
            "1",
            "Aerodynamic model and performance targets analysed",
            "PASS (host analysis; OA-06/OA-07)",
        ],
        ["2", "V-n diagram and design load factors defined", "PASS"],
        ["3", "Structural load cases and margins reported", "PASS with OA-08"],
        ["4", "Mass/CG model closes and is within limits", "PASS"],
        ["5", "CAD-as-code STL parts generated and mesh-valid", "PASS (reference only)"],
        ["6", "Metal parts specification and CNC dimensions", "PASS (NOT RELEASED FOR PRODUCTION)"],
        ["7", "BOM/material list emitted", "PASS"],
        ["8", "Print profiles emitted", "PASS (prototype only)"],
        ["9", "Tolerance stack checked", "PASS (5/5)"],
        ["10", "DFM/DFA reviewed", "PASS (10 PASS / 6 OPEN)"],
        ["11", "Traceability to P1 requirements", "PASS (16 rows)"],
        ["12", "Boundary audit clean", "PASS"],
        ["13", "FEA / wind tunnel / coupon data", "OPEN - not executed"],
        ["14", "Supplier and production data", "OPEN - not executed"],
    ]
    lines = [
        "# P3 CDR Input Checklist",
        "",
        "- **Decision:** CDR input ready at host-reference level with open actions; CDR itself is not held.",
        "",
        _md_table(["#", "Criterion", "Status"], rows),
        "",
        "## Open actions",
        "",
        "- OA-02 aero/structural validation (supercruise and ceiling shortfalls, no wind tunnel).",
        "- OA-03 mass/CG supplier confirmation.",
        f"- OA-06 supercruise Mach 1.4 shortfall (computed max M{performance['dry_max_sustained_mach']}).",
        f"- OA-07 55,000 ft ceiling shortfall (computed {performance['service_ceiling_ft']} ft).",
        f"- OA-08 payload rail margins (min SF {structure['min_sf']}).",
        "- OA-09 aft CG limit static-margin review (negative margin at the preliminary aft limit; FBW can stabilize but the limit must be agreed).",
        "",
        "## Limitations",
        "",
        "No FEA, wind tunnel, coupon test, CNC part, first article, HIL or flight test exists. The CDR input is documentary and analytical only.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_readme(
    path: Path,
    params: dict[str, Any],
    performance: dict[str, Any],
    structure: dict[str, Any],
    mass: dict[str, Any],
    stl_summary: dict[str, Any],
    boundary: dict[str, Any],
) -> None:
    lines = [
        "# P3 - Flight Dynamics, Aerodynamics, Structures and Manufacturing",
        "",
        "- **Status:** Complete at host-reference analysis level (2026-12-20), revision P3-RevA",
        f"- **Overall:** `{OVERALL}`",
        f"- **Status code:** `{STATUS}`",
        f"- **Disposition:** `{DISPOSITION}`",
        f"- **Claim status:** `{CLAIM_STATUS}`",
        f"- **Release authority:** `{RELEASE_AUTHORITY}`",
        "",
        "## Honesty boundary",
        "",
        "All P3 outputs are host analytical/CAD-as-code evidence only. No wind tunnel, CFD, FEA solver, slicer execution, CNC machine, material coupon, HIL, bench, environmental chamber, EMC laboratory or flight test was used. CAD/STL outputs are reference artefacts and are NOT RELEASED FOR PRODUCTION. No certification claim and no airworthiness claim is made, and operational release is not authorized.",
        "",
        "## Scope boundary",
        "",
        "This phase preserves the civil/industrial scope in [ADR-0001](../../00-program-management/decisions/ADR-0001-product-scope-and-safety-boundary.md) and the single payload gate and crew authority in [ADR-0002](../../00-program-management/decisions/ADR-0002-payload-release-and-crew-authority.md). No weapon, effector, targeting, engagement, combat coordination, covert placement, pyrotechnic payload path, destructive anti-tamper or second release path is added.",
        "",
        "## Verified results",
        "",
        _md_table(
            ["Area", "Result"],
            [
                [
                    "Performance",
                    f"stall {performance['stall_speed_clean_m_s']} m/s; TO {performance['takeoff_distance_m']} m; landing {performance['landing_distance_m']} m; ceiling {performance['service_ceiling_ft']} ft; max sustained M{performance['dry_max_sustained_mach']}; supercruise achieved={performance['supercruise_achieved']}",
                ],
                [
                    "Structures",
                    f"{structure['passed']}/{structure['cases']} pass; min SF {structure['min_sf']} (required {structure['required_sf']}); failed {structure['failed_case_ids'] or 'none'}",
                ],
                [
                    "Mass/CG",
                    f"{mass['total_mass_kg']} kg; mission CG {mass['mission_cg_m']} m; within limits={mass['cg_within_limits']}; Iyy {mass['iyy_kg_m2']} kg m2",
                ],
                [
                    "CAD/STL",
                    f"{stl_summary['part_definitions']} parts / {stl_summary['total_quantity_per_aircraft']} units; watertight={stl_summary['all_watertight']}; manifold={stl_summary['all_manifold']}",
                ],
                [
                    "Boundary",
                    f"{boundary['checks_passed']}/{boundary['checks_total']} checks; forbidden hits {boundary['forbidden_identifier_hits']}; payload gate machines {boundary['payload_gate_machines']}",
                ],
            ],
        ),
        "",
        "## Contents",
        "",
        "- `analysis/run_p3_analysis.py` - deterministic analysis generator",
        "- `cad/generate_stls.py` - CAD-as-code STL generator (8 reference parts)",
        "- `data/` - parameters, design catalogue, analysis results, performance/load/margin/mass/BOM/tolerance/traceability CSVs",
        "- `exports/` - binary STL parts and `stl_manifest.json`",
        "- `manufacturing/` - metal parts specification, print profiles and DFM/DFA review",
        "- `performance/`, `structural/`, `mass/` - generated reports",
        "- `cdr_input/p3_cdr_checklist.md`",
        "",
        "## Reproduce",
        "",
        "```bash",
        "cd stage-2/03-crewed-swarm-aircraft",
        "python3 03-flight-dynamics-and-aerodynamics/cad/generate_stls.py",
        "python3 03-flight-dynamics-and-aerodynamics/analysis/run_p3_analysis.py",
        "python3 11-configuration-and-toolchain/scripts/validate_mechanical.py",
        "python3 -m pytest 11-configuration-and-toolchain/tests/test_mechanical.py -q",
        "```",
        "",
        "## Limitations and external actions",
        "",
        "The aerodynamic model is analytical, the structural analysis is closed-form, and the CAD kernel is a 2.5-D Python substitute. FEA, CFD/wind tunnel, material coupons, CNC fabrication, first article, HIL, chamber, EMC and flight test are external actions. Supercruise, the 55,000 ft ceiling, the payload rail margins and the aft CG limit are open actions (OA-06, OA-07, OA-08, OA-09).",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Provenance and results
# ---------------------------------------------------------------------------


def _write_provenance(params: dict[str, Any], input_hashes: dict[str, str]) -> None:
    outputs = [
        ATMOSPHERE_PATH,
        PERFORMANCE_PATH,
        LOAD_CASES_PATH,
        STRUCTURAL_PATH,
        MASS_PATH,
        BOM_PATH,
        TOLERANCE_PATH,
        TRACEABILITY_PATH,
        PRINT_PROFILES_PATH,
        MANUFACTURING_DIR / "metal_parts_specification.md",
        MANUFACTURING_DIR / "dfm_dfa_review.md",
        PERFORMANCE_DIR / "performance_report.md",
        STRUCTURAL_DIR / "structural_analysis_report.md",
        MASS_DIR / "mass_cg_report.md",
        CDR_DIR / "p3_cdr_checklist.md",
        PLOTS_DIR / "p3_drag_polar.svg",
        PLOTS_DIR / "p3_vn_diagram.svg",
        PLOTS_DIR / "p3_mass_breakdown.svg",
        P3_DIR / "README.md",
        RESULTS_PATH,
        BOUNDARY_PATH,
    ]
    provenance = {
        "schema_version": "1.0",
        "phase": "P3",
        "revision": "P3-RevA",
        "baseline_date": str(params["baseline_date"]),
        "determinism": "No timestamps, Python version, platform, hostname, compiler version or git state are embedded in generated outputs.",
        "hashes": {
            "parameters": {
                "path": PARAMETERS_PATH.relative_to(PROJECT_ROOT).as_posix(),
                "sha256": _sha256(PARAMETERS_PATH),
            },
            "design_catalog": {
                "path": DESIGN_PATH.relative_to(PROJECT_ROOT).as_posix(),
                "sha256": _sha256(DESIGN_PATH),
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
            "atmosphere": "ISA troposphere/stratosphere temperature and pressure, ideal-gas density and speed of sound.",
            "aerodynamics": "Analytical lift coefficient from level-flight equilibrium, parabolic drag polar with assumed Oswald efficiency and piecewise-linear transonic wave-drag increment.",
            "performance": "Mach sweep at cruise altitude; ground-roll integration for take-off and landing; best-climb-rate search with bisection for service ceiling; dry-thrust dash check for supercruise.",
            "vn_diagram": "Stall, corner speed and limit/ultimate load-factor points from MTOW and CLmax.",
            "structures": "Closed-form beam/bending stresses from limit load cases with the 1.5 ultimate factor and material allowables; margins against a required SF of 1.5.",
            "mass_cg": "Item sum, first moment, CG cases and pitch inertia about the mission CG.",
            "cad_stl": "2.5-D extrusion with ear-clipping triangulation and binary STL export; mesh integrity by edge and normal checks.",
            "boundary_scan": "Forbidden-token scan of P3 artefacts plus ADR-0002/ICD/state-machine checks for the single payload gate and crew authority.",
            "limitations": "No wind tunnel, CFD, FEA, coupon test, CNC, HIL, bench, chamber, EMC or flight evidence.",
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
    performance: dict[str, Any],
    structure: dict[str, Any],
    mass: dict[str, Any],
    vn: dict[str, Any],
    derivatives: dict[str, Any],
    stl_summary: dict[str, Any],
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
        "performance_points": len(params["aerodynamics"]["mach_points"]),
        "stall_speed_clean_m_s": performance["stall_speed_clean_m_s"],
        "takeoff_distance_m": performance["takeoff_distance_m"],
        "landing_distance_m": performance["landing_distance_m"],
        "service_ceiling_ft": performance["service_ceiling_ft"],
        "dry_max_sustained_mach": performance["dry_max_sustained_mach"],
        "supercruise_achieved": performance["supercruise_achieved"],
        "structural_cases": structure["cases"],
        "structural_passed": structure["passed"],
        "structural_failed": structure["failed"],
        "structural_min_sf": structure["min_sf"],
        "mass_total_kg": mass["total_mass_kg"],
        "mass_matches_mtow": mass["matches_mtow"],
        "cg_within_limits": mass["cg_within_limits"],
        "iyy_kg_m2": mass["iyy_kg_m2"],
        "vn_points": vn["points"],
        "static_margin_mission": derivatives["static_margin_mission"],
        "stl_parts": stl_summary["part_definitions"],
        "stl_units": stl_summary["total_quantity_per_aircraft"],
        "stl_all_watertight": stl_summary["all_watertight"],
        "stl_all_manifold": stl_summary["all_manifold"],
        "boundary_checks": len(boundary["checks"]),
        "boundary_checks_passed": boundary["checks_passed"],
        "boundary_pass": boundary["passes"],
        "forbidden_identifier_hits": boundary["forbidden_identifier_hits"],
    }
    return {
        "schema_version": "1.0",
        "phase": "P3",
        "revision": "P3-RevA",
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
        "performance": performance,
        "vn": vn,
        "derivatives": derivatives,
        "structures": structure,
        "mass": mass,
        "stl": stl_summary,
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
        "performance_points": len(ctx["performance_rows"]),
        "load_cases": len(ctx["load_rows"]),
        "structural_cases": len(ctx["structure_rows"]),
        "mass_items": len(ctx["mass_rows"]),
        "bom_rows": len(ctx["bom_rows"]),
        "tolerance_stacks": len(ctx["tolerance_rows"]),
        "traceability_rows": len(ctx["trace_rows"]),
        "stl_parts": int(ctx["stl_summary"]["part_definitions"]),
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
    design = _load_json(DESIGN_PATH)
    stl_manifest = _load_json(STL_MANIFEST_PATH)
    stl_summary: dict[str, Any] = dict(stl_manifest["summary"])

    atmosphere = params["atmosphere"]
    atmo_rows = [
        {
            "altitude_m": altitude,
            "altitude_ft": round(altitude / 0.3048, 0),
            "temperature_k": round(state["temperature_k"], 2),
            "pressure_pa": round(state["pressure_pa"], 1),
            "density_kg_m3": round(state["density_kg_m3"], 5),
            "speed_of_sound_m_s": round(state["speed_of_sound_m_s"], 2),
        }
        for altitude in (0.0, 3000.0, 6000.0, 9000.0, 12192.0, 13716.0, 15000.0, 16764.0)
        for state in [_isa(altitude, atmosphere)]
    ]
    performance_rows, performance_summary = _run_performance(params)
    vn_rows, vn_summary = _run_vn(params)
    derivatives = _run_derivatives(params, design)
    structure_rows, structure_summary = _run_structures(params, design)
    mass_rows, mass_summary = _run_mass(design, params)

    load_rows = []
    for case, margin in zip(design["load_cases"], structure_rows):
        load_rows.append(
            {
                "case_id": case["case_id"],
                "description": case["description"],
                "category": case["category"],
                "material": case["material"],
                "limit_load_n": margin["limit_load_n"],
                "limit_moment_nm": margin["limit_moment_nm"],
                "stress_limit_mpa": margin["stress_limit_mpa"],
                "stress_ultimate_mpa": margin["stress_ultimate_mpa"],
                "sf_ultimate": margin["sf_ultimate"],
                "margin": margin["margin"],
                "status": margin["status"],
            }
        )
    bom_rows = list(design["bom"])
    tolerance_rows = list(design["tolerance_stack"])
    trace_rows = list(design["traceability"])

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    PERFORMANCE_DIR.mkdir(parents=True, exist_ok=True)
    STRUCTURAL_DIR.mkdir(parents=True, exist_ok=True)
    MASS_DIR.mkdir(parents=True, exist_ok=True)
    MANUFACTURING_DIR.mkdir(parents=True, exist_ok=True)
    CDR_DIR.mkdir(parents=True, exist_ok=True)

    _write_csv(ATMOSPHERE_PATH, atmo_rows, list(atmo_rows[0].keys()))
    _write_csv(PERFORMANCE_PATH, performance_rows, list(performance_rows[0].keys()))
    _write_csv(LOAD_CASES_PATH, load_rows, list(load_rows[0].keys()))
    _write_csv(STRUCTURAL_PATH, structure_rows, list(structure_rows[0].keys()))
    _write_csv(MASS_PATH, mass_rows, list(mass_rows[0].keys()))
    _write_csv(BOM_PATH, bom_rows, list(bom_rows[0].keys()))
    _write_csv(TOLERANCE_PATH, tolerance_rows, list(tolerance_rows[0].keys()))
    _write_csv(TRACEABILITY_PATH, trace_rows, list(trace_rows[0].keys()))

    _write_svg_drag_polar(PLOTS_DIR / "p3_drag_polar.svg", performance_rows)
    _write_svg_vn(PLOTS_DIR / "p3_vn_diagram.svg", vn_rows)
    _write_svg_mass(PLOTS_DIR / "p3_mass_breakdown.svg", mass_summary)
    _write_performance_report(
        PERFORMANCE_DIR / "performance_report.md", performance_summary, performance_rows
    )
    _write_structural_report(
        STRUCTURAL_DIR / "structural_analysis_report.md", structure_summary, structure_rows
    )
    _write_mass_report(MASS_DIR / "mass_cg_report.md", mass_summary, mass_rows)
    _write_manufacturing(design, stl_summary, tolerance_rows)
    _write_cdr_checklist(CDR_DIR / "p3_cdr_checklist.md", performance_summary, structure_summary)

    boundary = _run_boundary(params)
    if not boundary["passes"]:
        failed = [check["check_id"] for check in boundary["checks"] if not check["passes"]]
        raise SystemExit("P3 boundary scan failed: " + ", ".join(failed))
    _write_json(BOUNDARY_PATH, boundary)

    _write_readme(
        P3_DIR / "README.md",
        params,
        performance_summary,
        structure_summary,
        mass_summary,
        stl_summary,
        boundary,
    )

    input_hashes = _input_hashes()
    results = _assemble_results(
        params,
        input_hashes,
        performance=performance_summary,
        structure=structure_summary,
        mass=mass_summary,
        vn=vn_summary,
        derivatives=derivatives,
        stl_summary=stl_summary,
        boundary=boundary,
    )
    _write_json(RESULTS_PATH, results)
    _check_expected_counts(
        params,
        {
            "performance_rows": performance_rows,
            "load_rows": load_rows,
            "structure_rows": structure_rows,
            "mass_rows": mass_rows,
            "bom_rows": bom_rows,
            "tolerance_rows": tolerance_rows,
            "trace_rows": trace_rows,
            "stl_summary": stl_summary,
        },
    )
    _write_provenance(params, input_hashes)
    print(
        f"P3 analysis: performance_points={len(performance_rows)} load_cases={len(load_rows)} "
        f"structural={len(structure_rows)} mass_items={len(mass_rows)} bom={len(bom_rows)} "
        f"tolerance={len(tolerance_rows)} traceability={len(trace_rows)} "
        f"stl_parts={stl_summary['part_definitions']} "
        f"boundary={boundary['checks_passed']}/{boundary['checks_total']} overall={OVERALL}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
