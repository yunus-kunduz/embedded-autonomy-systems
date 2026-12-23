#!/usr/bin/env python3
"""P7 guidance and control analysis: depth cascade, heading autopilot, thruster allocation.

Deterministic host simulation of an industrial survey AUV's vertical and yaw
control loops plus the 8-thruster control allocation, including a one-thruster
failure analysis and a 0.5 m/s current-disturbance rejection test.

Outputs contain no timestamps, hostname, platform or git state. Standard library
only; the matrix algebra (including the Moore-Penrose pseudo-inverse) is local.

Civil, unarmed survey-AUV scope: no weapon, effector, targeting or military content.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

MODULE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = MODULE_DIR / "data"
VERIFICATION_DIR = MODULE_DIR / "verification"
PARAMS_PATH = DATA_DIR / "p7_parameters.json"
RESULTS_PATH = DATA_DIR / "p7_results.json"
DEPTH_CSV_PATH = DATA_DIR / "p7_depth_step.csv"
HEADING_CSV_PATH = DATA_DIR / "p7_heading_step.csv"
ALLOCATION_CSV_PATH = DATA_DIR / "p7_allocation.csv"
REPORT_PATH = VERIFICATION_DIR / "p7_report.md"

Vector = list[float]
Matrix = list[list[float]]


# ---------------------------------------------------------------------------
# Local linear algebra (standard library only)
# ---------------------------------------------------------------------------


def _zeros(rows: int, cols: int) -> Matrix:
    return [[0.0 for _ in range(cols)] for _ in range(rows)]


def _eye(size: int) -> Matrix:
    out = _zeros(size, size)
    for index in range(size):
        out[index][index] = 1.0
    return out


def _transpose(matrix: Matrix) -> Matrix:
    return [[matrix[row][col] for row in range(len(matrix))] for col in range(len(matrix[0]))]


def _matmul(left: Matrix, right: Matrix) -> Matrix:
    right_t = _transpose(right)
    return [[sum(a * b for a, b in zip(row, col, strict=True)) for col in right_t] for row in left]


def _matvec(matrix: Matrix, vector: Vector) -> Vector:
    return [sum(a * b for a, b in zip(row, vector, strict=True)) for row in matrix]


def _inv(matrix: Matrix) -> Matrix:
    """Gauss-Jordan inverse with partial pivoting."""
    size = len(matrix)
    augmented = [
        list(row) + [1.0 if row_index == col_index else 0.0 for col_index in range(size)]
        for row_index, row in enumerate(matrix)
    ]
    for col in range(size):
        pivot_row = max(range(col, size), key=lambda row_index: abs(augmented[row_index][col]))
        if abs(augmented[pivot_row][col]) < 1e-12:
            raise ValueError("matrix is singular")
        augmented[col], augmented[pivot_row] = augmented[pivot_row], augmented[col]
        pivot = augmented[col][col]
        augmented[col] = [value / pivot for value in augmented[col]]
        for row in range(size):
            if row != col:
                factor = augmented[row][col]
                if factor != 0.0:
                    augmented[row] = [
                        value - factor * pivot_value
                        for value, pivot_value in zip(augmented[row], augmented[col], strict=True)
                    ]
    return [row[size:] for row in augmented]


def _rank(matrix: Matrix, tolerance: float = 1e-9) -> int:
    """Numerical rank by Gaussian elimination with partial pivoting."""
    rows = [list(row) for row in matrix]
    n_rows = len(rows)
    n_cols = len(rows[0]) if rows else 0
    scale = max((abs(value) for row in rows for value in row), default=0.0)
    threshold = tolerance * max(scale, 1.0)
    rank = 0
    for col in range(n_cols):
        pivot = max(range(rank, n_rows), key=lambda row_index: abs(rows[row_index][col]))
        if abs(rows[pivot][col]) <= threshold:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        pivot_value = rows[rank][col]
        rows[rank] = [value / pivot_value for value in rows[rank]]
        for row in range(n_rows):
            if row != rank and rows[row][col] != 0.0:
                factor = rows[row][col]
                rows[row] = [
                    value - factor * pivot_entry
                    for value, pivot_entry in zip(rows[row], rows[rank], strict=True)
                ]
        rank += 1
        if rank == n_rows:
            break
    return rank


def _pinv_full_row_rank(matrix: Matrix) -> Matrix:
    """Moore-Penrose pseudo-inverse B+ = B^T (B B^T)^-1 for full row rank B."""
    if _rank(matrix) != len(matrix):
        raise ValueError("matrix does not have full row rank")
    gram = _matmul(matrix, _transpose(matrix))
    return _matmul(_transpose(matrix), _inv(gram))


def _damped_pinv(matrix: Matrix, damping: float = 1e-6) -> Matrix:
    """Tikhonov-regularised least-squares inverse B^T (B B^T + lambda I)^-1."""
    gram = _matmul(matrix, _transpose(matrix))
    for index in range(len(gram)):
        gram[index][index] += damping
    return _matmul(_transpose(matrix), _inv(gram))


def _wrench_achievable(matrix: Matrix, wrench: Vector) -> bool:
    """True when the wrench lies in the column space of B, i.e. some thrust vector B T realises it."""
    augmented = [matrix[row] + [wrench[row]] for row in range(len(matrix))]
    return _rank(augmented) == _rank(matrix)


def _max_abs(matrix: Matrix) -> float:
    return max((abs(value) for row in matrix for value in row), default=0.0)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _wrap(angle: float) -> float:
    return (angle + math.pi) % (2.0 * math.pi) - math.pi


def _round(value: float, digits: int = 6) -> float:
    return round(float(value), digits)


def _mean(values: list[float]) -> float:
    return sum(values) / len(values)


def _disturbance_metrics(
    time: list[float], values: list[float], start_s: float, target: float, band: float
) -> tuple[float, float]:
    """Max deviation and time to re-enter the band after a disturbance starts."""
    indices = [index for index, t in enumerate(time) if t >= start_s]
    if not indices:
        return 0.0, 0.0
    max_deviation = max(abs(values[index] - target) for index in indices)
    last_out = indices[0]
    for index in indices:
        if abs(values[index] - target) > band:
            last_out = index
    return max_deviation, time[last_out] - start_s


# ---------------------------------------------------------------------------
# Step-response metrics
# ---------------------------------------------------------------------------


@dataclass
class StepMetrics:
    rise_time_s: float
    overshoot_pct: float
    settling_time_s: float
    settling_time_acceptance_s: float
    steady_state_error: float
    peak_value: float
    final_value: float


def _step_metrics(
    time: list[float],
    values: list[float],
    step_time: float,
    start_value: float,
    target_value: float,
    settling_band: float,
    acceptance_band: float,
) -> StepMetrics:
    step_index = next(index for index, t in enumerate(time) if t >= step_time)
    span = target_value - start_value
    t10: float | None = None
    t90: float | None = None
    for index in range(step_index, len(time)):
        fraction = (values[index] - start_value) / span
        if t10 is None and fraction >= 0.1:
            t10 = time[index]
        if t90 is None and fraction >= 0.9:
            t90 = time[index]
    rise_time = (t90 - t10) if t10 is not None and t90 is not None else float("nan")
    peak = max(values[step_index:]) if span > 0 else min(values[step_index:])
    overshoot = max(0.0, (peak - target_value) / abs(span) * 100.0)
    tail = values[-max(1, len(values) // 10) :]
    final_value = _mean(tail)
    last_out = step_index
    last_out_acceptance = step_index
    for index in range(step_index, len(time)):
        if abs(values[index] - target_value) > settling_band:
            last_out = index
        if abs(values[index] - target_value) > acceptance_band:
            last_out_acceptance = index
    return StepMetrics(
        rise_time_s=rise_time,
        overshoot_pct=overshoot,
        settling_time_s=time[last_out] - step_time,
        settling_time_acceptance_s=time[last_out_acceptance] - step_time,
        steady_state_error=final_value - target_value,
        peak_value=peak,
        final_value=final_value,
    )


# ---------------------------------------------------------------------------
# Depth cascade: outer PI (depth -> velocity) and inner PI (velocity -> thrust)
# ---------------------------------------------------------------------------


def _simulate_depth(
    config: dict[str, Any], current_mps: float, current_start_s: float
) -> dict[str, Any]:
    dt = float(config["dt_s"])
    duration = float(config["duration_s"])
    step_time = float(config["step_time_s"])
    start_depth = float(config["start_depth_m"])
    target_depth = float(config["target_depth_m"])
    mass = float(config["mass_kg"])
    linear = float(config["linear_damping_ns_m"])
    quadratic = float(config["quadratic_damping_ns2_m2"])
    thrust_limit = float(config["thrust_limit_n"])
    outer_kp = float(config["outer_kp"])
    outer_ki = float(config["outer_ki"])
    velocity_limit = float(config["velocity_limit_mps"])
    inner_kp = float(config["inner_kp"])
    inner_ki = float(config["inner_ki"])
    control_period = float(config["control_period_s"])
    outer_integral_zone = float(config["outer_integral_zone_m"])
    inner_integral_zone = float(config["inner_integral_zone_mps"])
    steps = int(round(duration / dt))

    depth = start_depth
    velocity = 0.0
    outer_integral = 0.0
    inner_integral = 0.0
    velocity_command = 0.0
    thrust = 0.0
    next_control = 0.0
    time: list[float] = []
    depths: list[float] = []
    commands: list[float] = []
    velocities: list[float] = []
    velocity_commands: list[float] = []
    thrusts: list[float] = []
    rows: list[dict[str, float]] = []

    for step in range(steps):
        t = step * dt
        depth_command = target_depth if t >= step_time else start_depth
        current = current_mps if t >= current_start_s else 0.0

        if t + 1e-12 >= next_control:
            error_outer = depth_command - depth
            raw_velocity_command = outer_kp * error_outer + outer_ki * outer_integral
            velocity_command = _clamp(raw_velocity_command, -velocity_limit, velocity_limit)
            if abs(error_outer) <= outer_integral_zone and (
                abs(raw_velocity_command) <= velocity_limit
                or error_outer * raw_velocity_command < 0.0
            ):
                outer_integral += error_outer * control_period
            next_control += control_period

        error_inner = velocity_command - velocity
        raw_thrust = inner_kp * error_inner + inner_ki * inner_integral
        thrust = _clamp(raw_thrust, -thrust_limit, thrust_limit)
        if abs(error_inner) <= inner_integral_zone and (
            abs(raw_thrust) <= thrust_limit or error_inner * raw_thrust < 0.0
        ):
            inner_integral += error_inner * dt

        relative = velocity - current
        acceleration = (thrust - linear * relative - quadratic * relative * abs(relative)) / mass
        velocity += acceleration * dt
        depth += velocity * dt

        time.append(t)
        depths.append(depth)
        commands.append(depth_command)
        velocities.append(velocity)
        velocity_commands.append(velocity_command)
        thrusts.append(thrust)
        if step % 5 == 0:
            rows.append(
                {
                    "time_s": _round(t, 3),
                    "depth_m": _round(depth),
                    "depth_command_m": _round(depth_command),
                    "velocity_mps": _round(velocity),
                    "velocity_command_mps": _round(velocity_command),
                    "thrust_n": _round(thrust),
                }
            )

    metrics = _step_metrics(
        time,
        depths,
        step_time,
        start_depth,
        target_depth,
        settling_band=float(config["settling_band_m"]),
        acceptance_band=float(config["acceptance_m"]),
    )
    disturbance_max, disturbance_settling = _disturbance_metrics(
        time,
        depths,
        current_start_s,
        target_depth,
        float(config["settling_band_m"]),
    )
    return {
        "rows": rows,
        "rise_time_s": _round(metrics.rise_time_s),
        "overshoot_pct": _round(metrics.overshoot_pct),
        "settling_time_s": _round(metrics.settling_time_s),
        "settling_time_acceptance_s": _round(metrics.settling_time_acceptance_s),
        "steady_state_error_m": _round(metrics.steady_state_error),
        "peak_depth_m": _round(metrics.peak_value),
        "final_depth_m": _round(metrics.final_value),
        "max_thrust_n": _round(max(abs(value) for value in thrusts)),
        "velocity_limit_hit": max(abs(value) for value in velocity_commands)
        >= velocity_limit - 1e-9,
        "disturbance_max_deviation_m": _round(disturbance_max),
        "disturbance_settling_s": _round(disturbance_settling),
    }


# ---------------------------------------------------------------------------
# Heading autopilot: PID with yaw-rate damping on a first-order yaw plant
# ---------------------------------------------------------------------------


def _simulate_heading(
    config: dict[str, Any], disturbance_nm: float, disturbance_start_s: float
) -> dict[str, Any]:
    dt = float(config["dt_s"])
    duration = float(config["duration_s"])
    step_time = float(config["step_time_s"])
    step_rad = math.radians(float(config["step_deg"]))
    inertia = float(config["inertia_kgm2"])
    damping = float(config["damping_nms"])
    moment_limit = float(config["moment_limit_nm"])
    kp = float(config["kp"])
    ki = float(config["ki"])
    kd = float(config["kd"])
    integral_zone = math.radians(float(config["integral_zone_deg"]))
    steps = int(round(duration / dt))

    heading = 0.0
    rate = 0.0
    integral = 0.0
    time: list[float] = []
    headings: list[float] = []
    commands: list[float] = []
    rates: list[float] = []
    moments: list[float] = []
    rows: list[dict[str, float]] = []

    for step in range(steps):
        t = step * dt
        command = step_rad if t >= step_time else 0.0
        error = _wrap(command - heading)
        raw_moment = kp * error - kd * rate + ki * integral
        moment = _clamp(raw_moment, -moment_limit, moment_limit)
        if abs(error) <= integral_zone and (
            abs(raw_moment) <= moment_limit or error * raw_moment < 0.0
        ):
            integral += error * dt
        disturbance = disturbance_nm if t >= disturbance_start_s else 0.0
        rate += (moment + disturbance - damping * rate) / inertia * dt
        heading = _wrap(heading + rate * dt)

        time.append(t)
        headings.append(heading)
        commands.append(command)
        rates.append(rate)
        moments.append(moment)
        if step % 5 == 0:
            rows.append(
                {
                    "time_s": _round(t, 3),
                    "heading_deg": _round(math.degrees(heading)),
                    "heading_command_deg": _round(math.degrees(command)),
                    "yaw_rate_degps": _round(math.degrees(rate)),
                    "moment_nm": _round(moment),
                }
            )

    metrics = _step_metrics(
        time,
        headings,
        step_time,
        0.0,
        step_rad,
        settling_band=math.radians(float(config["settling_band_deg"])),
        acceptance_band=math.radians(float(config["acceptance_deg"])),
    )
    disturbance_max, disturbance_settling = _disturbance_metrics(
        time,
        headings,
        disturbance_start_s,
        step_rad,
        math.radians(float(config["settling_band_deg"])),
    )
    return {
        "rows": rows,
        "rise_time_s": _round(metrics.rise_time_s),
        "overshoot_pct": _round(metrics.overshoot_pct),
        "settling_time_s": _round(metrics.settling_time_s),
        "settling_time_acceptance_s": _round(metrics.settling_time_acceptance_s),
        "steady_state_error_deg": _round(math.degrees(metrics.steady_state_error)),
        "peak_heading_deg": _round(math.degrees(metrics.peak_value)),
        "final_heading_deg": _round(math.degrees(metrics.final_value)),
        "max_moment_nm": _round(max(abs(value) for value in moments)),
        "moment_limit_hit": max(abs(value) for value in moments) >= moment_limit - 1e-9,
        "disturbance_max_deviation_deg": _round(math.degrees(disturbance_max)),
        "disturbance_settling_s": _round(disturbance_settling),
    }


# ---------------------------------------------------------------------------
# Thruster allocation
# ---------------------------------------------------------------------------


def _build_allocation(
    params: dict[str, Any],
) -> tuple[Matrix, list[str], list[str], list[dict[str, float]]]:
    columns: list[Vector] = []
    names: list[str] = []
    kinds: list[str] = []
    geometry: list[dict[str, float]] = []
    for thruster in params["horizontal"]:
        alpha = math.radians(float(thruster["direction_deg"]))
        x = float(thruster["x_m"])
        y = float(thruster["y_m"])
        columns.append(
            [math.cos(alpha), math.sin(alpha), x * math.sin(alpha) - y * math.cos(alpha), 0.0]
        )
        names.append(str(thruster["name"]))
        kinds.append("horizontal")
        geometry.append(
            {
                "x_m": x,
                "y_m": y,
                "direction_deg": float(thruster["direction_deg"]),
            }
        )
    for thruster in params["vertical"]:
        columns.append([0.0, 0.0, 0.0, 1.0])
        names.append(str(thruster["name"]))
        kinds.append("vertical")
        geometry.append(
            {"x_m": float(thruster["x_m"]), "y_m": float(thruster["y_m"]), "direction_deg": 90.0}
        )
    matrix = [[columns[col][row] for col in range(len(columns))] for row in range(4)]
    return matrix, names, kinds, geometry


def _command_vector(command: dict[str, Any]) -> Vector:
    return [
        float(command["surge_n"]),
        float(command["sway_n"]),
        float(command["yaw_nm"]),
        float(command["heave_n"]),
    ]


def _allocate(
    matrix: Matrix, command: Vector, limit: float, damping: float = 0.0
) -> dict[str, Any]:
    if damping > 0.0 or _rank(matrix) < len(matrix):
        inverse = _damped_pinv(matrix, damping if damping > 0.0 else 1e-6)
    else:
        inverse = _pinv_full_row_rank(matrix)
    thrust = _matvec(inverse, command)
    achieved = _matvec(matrix, thrust)
    saturated = max(abs(value) for value in thrust) > limit
    clamped = [_clamp(value, -limit, limit) for value in thrust]
    achieved_clamped = _matvec(matrix, clamped)
    return {
        "thrust_n": [_round(value) for value in thrust],
        "max_abs_thrust_n": _round(max(abs(value) for value in thrust)),
        "saturated": saturated,
        "achieved_wrench": [_round(value) for value in achieved],
        "achieved_wrench_clamped": [_round(value) for value in achieved_clamped],
        "demanded_wrench": [_round(value) for value in command],
    }


def _failure_analysis(
    matrix: Matrix,
    names: list[str],
    failed: str,
    command: Vector,
    limit: float,
) -> dict[str, Any]:
    failed_index = names.index(failed)
    reduced = [
        [matrix[row][col] for col in range(len(names)) if col != failed_index]
        for row in range(len(matrix))
    ]
    rank = _rank(reduced)
    heave_controllable = _wrench_achievable(reduced, [0.0, 0.0, 0.0, 1.0])
    yaw_controllable = _wrench_achievable(reduced, [0.0, 0.0, 1.0, 0.0])
    surge_controllable = _wrench_achievable(reduced, [1.0, 0.0, 0.0, 0.0])
    sway_controllable = _wrench_achievable(reduced, [0.0, 1.0, 0.0, 0.0])
    allocation = _allocate(reduced, command, limit, damping=1e-6)
    thrust = [0.0] * len(names)
    reduced_index = 0
    for index in range(len(names)):
        if index == failed_index:
            continue
        thrust[index] = allocation["thrust_n"][reduced_index]
        reduced_index += 1
    return {
        "failed_thruster": failed,
        "rank": rank,
        "rank_horizontal": _rank(reduced[0:3]),
        "surge_controllable": surge_controllable,
        "sway_controllable": sway_controllable,
        "yaw_controllable": yaw_controllable,
        "heave_controllable": heave_controllable,
        "degraded_thrust_n": thrust,
        "max_abs_thrust_n": _round(max(abs(value) for value in thrust)),
        "saturated": max(abs(value) for value in thrust) > limit,
        "achieved_wrench": allocation["achieved_wrench"],
        "demanded_wrench": allocation["demanded_wrench"],
    }


# ---------------------------------------------------------------------------
# Analysis, checks, outputs
# ---------------------------------------------------------------------------


def _load_params(path: Path) -> dict[str, Any]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise SystemExit(f"{path.name} must contain a JSON object")
    return cast(dict[str, Any], raw)


def _check(check_id: str, name: str, passes: bool, detail: str) -> dict[str, Any]:
    return {"id": check_id, "name": name, "passes": bool(passes), "detail": detail}


def _run(params: dict[str, Any]) -> dict[str, Any]:
    depth_cfg = params["depth"]
    heading_cfg = params["heading"]
    allocation_cfg = params["allocation"]
    current_cfg = params["current"]
    limit = float(allocation_cfg["thruster_limit_n"])
    command = _command_vector(allocation_cfg["nominal_command"])
    overdemand = _command_vector(allocation_cfg["overdemand_command"])

    depth_nominal = _simulate_depth(depth_cfg, 0.0, 1e9)
    depth_current = _simulate_depth(
        depth_cfg,
        float(current_cfg["vertical_speed_mps"]),
        float(current_cfg["start_time_s"]),
    )
    heading_nominal = _simulate_heading(heading_cfg, 0.0, 1e9)
    heading_current = _simulate_heading(
        heading_cfg,
        float(current_cfg["yaw_disturbance_nm"]),
        float(current_cfg["yaw_start_time_s"]),
    )

    matrix, names, kinds, geometry = _build_allocation(allocation_cfg)
    rank = _rank(matrix)
    nominal_allocation = _allocate(matrix, command, limit)
    overdemand_allocation = _allocate(matrix, overdemand, limit)
    inverse = _pinv_full_row_rank(matrix)
    identity = _eye(len(matrix))
    pinv_left_residual = _max_abs(
        [
            [
                _matmul(_matmul(matrix, inverse), matrix)[row][col] - matrix[row][col]
                for col in range(len(matrix[0]))
            ]
            for row in range(len(matrix))
        ]
    )
    pinv_right_residual = _max_abs(
        [
            [
                _matmul(_matmul(inverse, matrix), inverse)[row][col] - inverse[row][col]
                for col in range(len(inverse[0]))
            ]
            for row in range(len(inverse))
        ]
    )
    identity_residual = _max_abs(
        [
            [
                _matmul(matrix, inverse)[row][col] - identity[row][col]
                for col in range(len(identity[0]))
            ]
            for row in range(len(identity))
        ]
    )

    failures = [
        _failure_analysis(matrix, names, str(failed), command, limit)
        for failed in allocation_cfg["failure_thrusters"]
    ]

    metrics: dict[str, Any] = {
        "scenario": {
            "seed": int(params["seed"]),
            "depth_dt_s": float(depth_cfg["dt_s"]),
            "heading_dt_s": float(heading_cfg["dt_s"]),
            "thruster_limit_n": limit,
            "current_speed_mps": float(current_cfg["vertical_speed_mps"]),
            "yaw_disturbance_nm": float(current_cfg["yaw_disturbance_nm"]),
        },
        "depth_step": {
            "start_depth_m": float(depth_cfg["start_depth_m"]),
            "target_depth_m": float(depth_cfg["target_depth_m"]),
            "acceptance_m": float(depth_cfg["acceptance_m"]),
            "nominal": {key: value for key, value in depth_nominal.items() if key != "rows"},
            "current_0p5_mps": {
                key: value for key, value in depth_current.items() if key != "rows"
            },
        },
        "heading_step": {
            "step_deg": float(heading_cfg["step_deg"]),
            "acceptance_deg": float(heading_cfg["acceptance_deg"]),
            "nominal": {key: value for key, value in heading_nominal.items() if key != "rows"},
            "current_disturbance": {
                key: value for key, value in heading_current.items() if key != "rows"
            },
        },
        "allocation": {
            "rank": rank,
            "rows": ["surge", "sway", "yaw", "heave"],
            "thruster_names": names,
            "thruster_kinds": kinds,
            "matrix": [[_round(value, 6) for value in row] for row in matrix],
            "nominal": nominal_allocation,
            "overdemand": overdemand_allocation,
            "pinv_residual_left": pinv_left_residual,
            "pinv_residual_right": pinv_right_residual,
            "identity_residual": identity_residual,
        },
        "failures": failures,
    }

    checks = [
        _check(
            "GNC-DEP-01",
            "Depth step steady-state error within acceptance",
            abs(float(depth_nominal["steady_state_error_m"])) <= float(depth_cfg["acceptance_m"]),
            f"steady-state error {depth_nominal['steady_state_error_m']} m "
            f"(acceptance +/-{depth_cfg['acceptance_m']} m)",
        ),
        _check(
            "GNC-DEP-02",
            "Depth step overshoot acceptable",
            float(depth_nominal["overshoot_pct"]) <= 5.0,
            f"overshoot {depth_nominal['overshoot_pct']}% (limit 5%)",
        ),
        _check(
            "GNC-DEP-03",
            "Depth step settling time acceptable",
            float(depth_nominal["settling_time_s"]) <= 20.0,
            f"settling {depth_nominal['settling_time_s']} s in "
            f"+/-{depth_cfg['settling_band_m']} m band "
            f"(rise {depth_nominal['rise_time_s']} s)",
        ),
        _check(
            "GNC-HEA-01",
            "Heading step steady-state error within acceptance",
            abs(float(heading_nominal["steady_state_error_deg"]))
            <= float(heading_cfg["acceptance_deg"]),
            f"steady-state error {heading_nominal['steady_state_error_deg']} deg "
            f"(acceptance +/-{heading_cfg['acceptance_deg']} deg)",
        ),
        _check(
            "GNC-HEA-02",
            "Heading step overshoot acceptable",
            float(heading_nominal["overshoot_pct"]) <= 10.0,
            f"overshoot {heading_nominal['overshoot_pct']}% (limit 10%)",
        ),
        _check(
            "GNC-HEA-03",
            "Heading step settling time acceptable",
            float(heading_nominal["settling_time_s"]) <= 8.0,
            f"settling {heading_nominal['settling_time_s']} s in "
            f"+/-{heading_cfg['settling_band_deg']} deg band "
            f"(rise {heading_nominal['rise_time_s']} s)",
        ),
        _check(
            "GNC-ALL-01",
            "Allocation matrix has full rank 4",
            rank == 4,
            f"rank {rank} of 4 (8 thrusters)",
        ),
        _check(
            "GNC-ALL-02",
            "Pseudo-inverse satisfies the Moore-Penrose identities",
            pinv_left_residual < 1e-9 and pinv_right_residual < 1e-9 and identity_residual < 1e-9,
            f"|B B+ B - B| {pinv_left_residual:.2e}, |B+ B B+ - B+| "
            f"{pinv_right_residual:.2e}, |B B+ - I| {identity_residual:.2e}",
        ),
        _check(
            "GNC-ALL-03",
            "Nominal allocation stays within thruster saturation limits",
            not bool(nominal_allocation["saturated"]),
            f"max thruster {nominal_allocation['max_abs_thrust_n']} N (limit {limit} N)",
        ),
        _check(
            "GNC-ALL-04",
            "Over-demand command is correctly flagged as saturated",
            bool(overdemand_allocation["saturated"]),
            f"max thruster {overdemand_allocation['max_abs_thrust_n']} N (limit {limit} N)",
        ),
        _check(
            "GNC-FAI-01",
            "Depth and heading remain controllable after one-thruster failure",
            all(
                bool(entry["heave_controllable"])
                and bool(entry["yaw_controllable"])
                and int(entry["rank"]) == 4
                for entry in failures
            ),
            "; ".join(
                f"{entry['failed_thruster']}: rank {entry['rank']}, "
                f"heave={entry['heave_controllable']}, yaw={entry['yaw_controllable']}"
                for entry in failures
            ),
        ),
        _check(
            "GNC-CUR-01",
            "Depth rejects a 0.5 m/s current disturbance",
            abs(float(depth_current["steady_state_error_m"])) <= float(depth_cfg["acceptance_m"]),
            f"steady-state error {depth_current['steady_state_error_m']} m under "
            f"{current_cfg['vertical_speed_mps']} m/s current",
        ),
        _check(
            "GNC-CUR-02",
            "Heading rejects a current-induced yaw disturbance",
            abs(float(heading_current["steady_state_error_deg"]))
            <= float(heading_cfg["acceptance_deg"]),
            f"steady-state error {heading_current['steady_state_error_deg']} deg under "
            f"{current_cfg['yaw_disturbance_nm']} N m disturbance",
        ),
    ]
    return {
        "metrics": metrics,
        "checks": checks,
        "depth_rows": depth_nominal["rows"],
        "depth_current_rows": depth_current["rows"],
        "heading_rows": heading_nominal["rows"],
        "heading_current_rows": heading_current["rows"],
        "geometry": geometry,
        "names": names,
        "kinds": kinds,
        "nominal_thrust": nominal_allocation["thrust_n"],
        "overdemand_thrust": overdemand_allocation["thrust_n"],
        "failure_thrust": {
            entry["failed_thruster"]: entry["degraded_thrust_n"] for entry in failures
        },
    }


def _digest(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys()) if rows else []
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _write_report(results: dict[str, Any]) -> None:
    metrics: dict[str, Any] = results["metrics"]
    checks: list[dict[str, Any]] = results["checks"]
    passed = sum(1 for entry in checks if entry["passes"])
    depth = metrics["depth_step"]
    heading = metrics["heading_step"]
    allocation = metrics["allocation"]
    lines = [
        "# P7 Guidance and Control Verification Report",
        "",
        "Industrial survey AUV: depth cascade, heading autopilot, thruster allocation.",
        "Generated deterministically by `analysis/run_p7_analysis.py` from "
        "`data/p7_parameters.json`.",
        "",
        "## Depth cascade (10 m -> 20 m step)",
        "",
        "| Metric | Nominal | 0.5 m/s current |",
        "| :--- | ---: | ---: |",
        f"| Rise time (10-90%) [s] | {depth['nominal']['rise_time_s']} | "
        f"{depth['current_0p5_mps']['rise_time_s']} |",
        f"| Overshoot [%] | {depth['nominal']['overshoot_pct']} | "
        f"{depth['current_0p5_mps']['overshoot_pct']} |",
        f"| Settling time [s] | {depth['nominal']['settling_time_s']} | "
        f"{depth['current_0p5_mps']['settling_time_s']} |",
        f"| Settling time to acceptance band [s] | "
        f"{depth['nominal']['settling_time_acceptance_s']} | "
        f"{depth['current_0p5_mps']['settling_time_acceptance_s']} |",
        f"| Steady-state error [m] | {depth['nominal']['steady_state_error_m']} | "
        f"{depth['current_0p5_mps']['steady_state_error_m']} |",
        f"| Peak depth [m] | {depth['nominal']['peak_depth_m']} | "
        f"{depth['current_0p5_mps']['peak_depth_m']} |",
        "",
        f"Acceptance: +/-{depth['acceptance_m']} m steady-state. Current case: 0.5 m/s "
        "vertical current from t = 20 s: max deviation "
        f"{depth['current_0p5_mps']['disturbance_max_deviation_m']} m, re-settled into "
        f"+/-0.2 m after {depth['current_0p5_mps']['disturbance_settling_s']} s, final error "
        f"{depth['current_0p5_mps']['steady_state_error_m']} m.",
        "",
        "## Heading autopilot (30 deg step)",
        "",
        "| Metric | Nominal | Current disturbance |",
        "| :--- | ---: | ---: |",
        f"| Rise time (10-90%) [s] | {heading['nominal']['rise_time_s']} | "
        f"{heading['current_disturbance']['rise_time_s']} |",
        f"| Overshoot [%] | {heading['nominal']['overshoot_pct']} | "
        f"{heading['current_disturbance']['overshoot_pct']} |",
        f"| Settling time [s] | {heading['nominal']['settling_time_s']} | "
        f"{heading['current_disturbance']['settling_time_s']} |",
        f"| Settling time to acceptance band [s] | "
        f"{heading['nominal']['settling_time_acceptance_s']} | "
        f"{heading['current_disturbance']['settling_time_acceptance_s']} |",
        f"| Steady-state error [deg] | {heading['nominal']['steady_state_error_deg']} | "
        f"{heading['current_disturbance']['steady_state_error_deg']} |",
        f"| Peak heading [deg] | {heading['nominal']['peak_heading_deg']} | "
        f"{heading['current_disturbance']['peak_heading_deg']} |",
        "",
        f"Acceptance: +/-{heading['acceptance_deg']} deg steady-state. Current case: "
        f"{metrics['scenario']['yaw_disturbance_nm']} N m yaw disturbance from t = 10 s: max "
        f"deviation {heading['current_disturbance']['disturbance_max_deviation_deg']} deg, "
        f"re-settled into +/-0.6 deg after "
        f"{heading['current_disturbance']['disturbance_settling_s']} s, final error "
        f"{heading['current_disturbance']['steady_state_error_deg']} deg.",
        "",
        "## Thruster allocation",
        "",
        f"- Matrix B is 4x8 (surge, sway, yaw, heave rows; {len(allocation['thruster_names'])} "
        f"thrusters) with rank **{allocation['rank']}**.",
        f"- Pseudo-inverse residuals: |B B+ B - B| = {allocation['pinv_residual_left']:.2e}, "
        f"|B+ B B+ - B+| = {allocation['pinv_residual_right']:.2e}, "
        f"|B B+ - I| = {allocation['identity_residual']:.2e}.",
        f"- Nominal command {allocation['nominal']['demanded_wrench']} -> thrusts "
        f"{allocation['nominal']['thrust_n']} N, max "
        f"{allocation['nominal']['max_abs_thrust_n']} N, "
        f"saturated={allocation['nominal']['saturated']}.",
        f"- Over-demand {allocation['overdemand']['demanded_wrench']} -> max "
        f"{allocation['overdemand']['max_abs_thrust_n']} N, "
        f"saturated={allocation['overdemand']['saturated']}, clamped wrench "
        f"{allocation['overdemand']['achieved_wrench_clamped']}.",
        "",
        "## One-thruster failure",
        "",
        "| Failed | Rank | Heave controllable | Yaw controllable | Max thrust [N] |",
        "| :--- | ---: | :--- | :--- | ---: |",
    ]
    for entry in metrics["failures"]:
        lines.append(
            f"| {entry['failed_thruster']} | {entry['rank']} | "
            f"{entry['heave_controllable']} | {entry['yaw_controllable']} | "
            f"{entry['max_abs_thrust_n']} |"
        )
    lines += [
        "",
        "Degraded allocations (failed thruster commanded to zero):",
        "",
    ]
    for entry in metrics["failures"]:
        lines.append(
            f"- {entry['failed_thruster']}: {entry['degraded_thrust_n']} N, achieved "
            f"wrench {entry['achieved_wrench']} for demand {entry['demanded_wrench']}."
        )
    lines += [
        "",
        "## Checks",
        "",
        f"{passed}/{len(checks)} checks pass.",
        "",
        "| ID | Check | Result | Detail |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for entry in checks:
        status = "PASS" if entry["passes"] else "FAIL"
        lines.append(f"| {entry['id']} | {entry['name']} | {status} | {entry['detail']} |")
    lines += [
        "",
        "## Limitations",
        "",
        "- Simplified 1-DOF heave and yaw plants; no full 6-DOF coupling, hydrodynamic "
        "coefficients from a database, or sea-trial validation.",
        "- Reference simulation only: no hardware-in-the-loop, tank or certification claim.",
        "",
        "## Reproduction",
        "",
        "```bash",
        "python3 analysis/run_p7_analysis.py",
        "```",
        "",
    ]
    VERIFICATION_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    params = _load_params(PARAMS_PATH)
    first = _run(params)
    second = _run(params)
    digest_first = _digest(first["metrics"])
    digest_second = _digest(second["metrics"])
    checks: list[dict[str, Any]] = first["checks"]
    checks.append(
        _check(
            "GNC-DET-03",
            "Repeated runs are bit-identical (no wall-clock input)",
            digest_first == digest_second,
            f"sha256(metrics) {digest_first[:16]} vs {digest_second[:16]}",
        )
    )
    all_pass = all(entry["passes"] for entry in checks)
    results: dict[str, Any] = {
        "module": "07-guidance-and-control",
        "project": "industrial-survey-auv",
        "parameters_file": str(PARAMS_PATH.relative_to(MODULE_DIR)),
        "metrics": first["metrics"],
        "checks": checks,
        "all_checks_pass": all_pass,
    }
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    depth_rows: list[dict[str, Any]] = [
        {"case": "nominal", **row} for row in first["depth_rows"]
    ] + [{"case": "current_0p5_mps", **row} for row in first["depth_current_rows"]]
    heading_rows: list[dict[str, Any]] = [
        {"case": "nominal", **row} for row in first["heading_rows"]
    ] + [{"case": "current_disturbance", **row} for row in first["heading_current_rows"]]
    _write_csv(DEPTH_CSV_PATH, depth_rows)
    _write_csv(HEADING_CSV_PATH, heading_rows)

    allocation_rows: list[dict[str, Any]] = []
    for index, name in enumerate(first["names"]):
        allocation_rows.append(
            {
                "thruster": name,
                "kind": first["kinds"][index],
                "x_m": first["geometry"][index]["x_m"],
                "y_m": first["geometry"][index]["y_m"],
                "direction_deg": first["geometry"][index]["direction_deg"],
                "b_surge": first["metrics"]["allocation"]["matrix"][0][index],
                "b_sway": first["metrics"]["allocation"]["matrix"][1][index],
                "b_yaw": first["metrics"]["allocation"]["matrix"][2][index],
                "b_heave": first["metrics"]["allocation"]["matrix"][3][index],
                "thrust_nominal_n": first["nominal_thrust"][index],
                "thrust_overdemand_n": first["overdemand_thrust"][index],
                "thrust_h2_failure_n": first["failure_thrust"]["H2"][index],
                "thrust_v5_failure_n": first["failure_thrust"]["V5"][index],
            }
        )
    _write_csv(ALLOCATION_CSV_PATH, allocation_rows)
    _write_report(results)
    for entry in checks:
        status = "PASS" if entry["passes"] else "FAIL"
        print(f"[{status}] {entry['id']} {entry['name']}: {entry['detail']}")
    print(f"results written to {RESULTS_PATH}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
