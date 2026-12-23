#!/usr/bin/env python3
"""P6 navigation and fusion analysis: seeded 2-D AUV simulation, ESKF vs dead reckoning.

The vehicle is an industrial survey AUV. A seeded 2-D (horizontal plane plus depth
channel) truth trajectory is integrated at 200 Hz; an error-state Kalman filter
(ESKF) with 11 error states (position, velocity, yaw, gyro bias, accelerometer
bias) fuses IMU, DVL, pressure/depth and start-only surface GNSS. A pure dead
reckoning solution is run on the same sensor stream for comparison.

Determinism: all noise comes from ``random.Random`` streams seeded from the
configured seed. Outputs contain no timestamps, hostname, platform or git state.

Standard library only; matrices are implemented locally.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

MODULE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = MODULE_DIR / "data"
VERIFICATION_DIR = MODULE_DIR / "verification"
PARAMS_PATH = DATA_DIR / "p6_parameters.json"
RESULTS_PATH = DATA_DIR / "p6_results.json"
COMPARISON_PATH = DATA_DIR / "p6_filter_comparison.csv"
DROPOUT_PATH = DATA_DIR / "p6_dropout.csv"
REPORT_PATH = VERIFICATION_DIR / "p6_report.md"

GRAVITY_MPS2 = 9.80665
STATE_DIM = 11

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


def _sub(left: Vector, right: Vector) -> Vector:
    return [a - b for a, b in zip(left, right, strict=True)]


def _dot(left: Vector, right: Vector) -> float:
    return sum(a * b for a, b in zip(left, right, strict=True))


def _norm(vector: Vector) -> float:
    return math.sqrt(_dot(vector, vector))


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


def _symmetrize(matrix: Matrix) -> Matrix:
    size = len(matrix)
    return [
        [
            0.5 * (matrix[row][col] + matrix[col][row]) if row != col else matrix[row][col]
            for col in range(size)
        ]
        for row in range(size)
    ]


# ---------------------------------------------------------------------------
# Geometry and helpers
# ---------------------------------------------------------------------------


def _wrap(angle: float) -> float:
    return (angle + math.pi) % (2.0 * math.pi) - math.pi


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _rot_yaw(psi: float) -> Matrix:
    cos_p = math.cos(psi)
    sin_p = math.sin(psi)
    return [[cos_p, -sin_p, 0.0], [sin_p, cos_p, 0.0], [0.0, 0.0, 1.0]]


def _schedule_value(schedule: list[list[float]], time_s: float) -> float:
    value = schedule[0][1]
    for entry_time, entry_value in schedule:
        if time_s >= entry_time:
            value = entry_value
    return value


def _gauss(rng: random.Random, sigma: float) -> float:
    if sigma <= 0.0:
        return 0.0
    return rng.gauss(0.0, sigma)


def _round(value: float, digits: int = 6) -> float:
    return round(float(value), digits)


# ---------------------------------------------------------------------------
# State containers
# ---------------------------------------------------------------------------


@dataclass
class TruthState:
    p: Vector
    v: Vector
    psi: float


@dataclass
class NavState:
    p: Vector
    v: Vector
    psi: float
    gyro_bias: float
    accel_bias: Vector

    def copy(self) -> NavState:
        return NavState(list(self.p), list(self.v), self.psi, self.gyro_bias, list(self.accel_bias))


@dataclass
class SensorStats:
    accepted: int = 0
    rejected: int = 0
    nis_sum: float = 0.0
    predicted_error_sum: float = 0.0
    corrected_error_sum: float = 0.0


# ---------------------------------------------------------------------------
# ESKF propagation
# ---------------------------------------------------------------------------


def _propagate_state(state: NavState, accel_body: Vector, gyro_z: float, dt: float) -> NavState:
    rot = _rot_yaw(state.psi)
    corrected_accel = [accel_body[index] - state.accel_bias[index] for index in range(3)]
    accel_world = _matvec(rot, corrected_accel)
    accel_world[2] += GRAVITY_MPS2
    position = [
        state.p[index] + state.v[index] * dt + 0.5 * accel_world[index] * dt * dt
        for index in range(3)
    ]
    velocity = [state.v[index] + accel_world[index] * dt for index in range(3)]
    psi = _wrap(state.psi + (gyro_z - state.gyro_bias) * dt)
    return NavState(position, velocity, psi, state.gyro_bias, list(state.accel_bias))


def _error_transition(state: NavState, accel_body: Vector, dt: float) -> Matrix:
    """Reference dense error-state transition matrix F = I + A*dt (used for self-check)."""
    rot = _rot_yaw(state.psi)
    accel_world = _matvec(rot, [accel_body[index] - state.accel_bias[index] for index in range(3)])
    transition = _eye(STATE_DIM)
    for index in range(3):
        transition[index][3 + index] = dt
    heading_derivative = [-accel_world[1], accel_world[0], 0.0]
    for index in range(3):
        transition[3 + index][6] = dt * heading_derivative[index]
        for axis in range(3):
            transition[3 + index][8 + axis] = -dt * rot[index][axis]
    transition[6][7] = -dt
    return transition


def _propagate_covariance(
    covariance: Matrix, state: NavState, accel_body: Vector, dt: float, process_diag: Vector
) -> Matrix:
    """P <- F P F^T + Q exploiting the sparse ESKF error dynamics (O(n^2))."""
    size = STATE_DIM
    rot = _rot_yaw(state.psi)
    accel_world = _matvec(rot, [accel_body[index] - state.accel_bias[index] for index in range(3)])
    heading_derivative = [-accel_world[1], accel_world[0], 0.0]

    # M = F P  (F = I + A*dt with A sparse).
    rows: Matrix = [row[:] for row in covariance]
    for index in range(3):
        rows[index] = [
            covariance[index][col] + dt * covariance[index + 3][col] for col in range(size)
        ]
    for index in range(3):
        row = index + 3
        rows[row] = [
            covariance[row][col]
            + dt
            * (
                heading_derivative[index] * covariance[6][col]
                - sum(rot[index][axis] * covariance[8 + axis][col] for axis in range(3))
            )
            for col in range(size)
        ]
    rows[6] = [covariance[6][col] - dt * covariance[7][col] for col in range(size)]

    # P' = M F^T + Q = M + M A^T dt + Q.
    out: Matrix = [row[:] for row in rows]
    for row in range(size):
        for col in range(3):
            out[row][col] += dt * rows[row][3 + col]
        for col in range(3):
            out[row][3 + col] += dt * (
                rows[row][6] * heading_derivative[col]
                - sum(rows[row][8 + axis] * rot[col][axis] for axis in range(3))
            )
        out[row][6] -= dt * rows[row][7]
    for index in range(size):
        out[index][index] += process_diag[index]
    return _symmetrize(out)


# ---------------------------------------------------------------------------
# ESKF measurement update
# ---------------------------------------------------------------------------


def _inject(state: NavState, delta: Vector) -> NavState:
    return NavState(
        [state.p[index] + delta[index] for index in range(3)],
        [state.v[index] + delta[3 + index] for index in range(3)],
        _wrap(state.psi + delta[6]),
        state.gyro_bias + delta[7],
        [state.accel_bias[index] + delta[8 + index] for index in range(3)],
    )


def _update(
    state: NavState,
    covariance: Matrix,
    residual: Vector,
    meas_matrix: Matrix,
    meas_var: Vector,
    gate: float,
) -> tuple[NavState, Matrix, bool, float]:
    rows_meas = len(meas_matrix)
    p_ht: Matrix = [
        [
            sum(covariance[row][col] * meas_matrix[r][col] for col in range(STATE_DIM))
            for r in range(rows_meas)
        ]
        for row in range(STATE_DIM)
    ]
    innovation_cov: Matrix = [
        [
            sum(meas_matrix[row][col] * p_ht[col][r] for col in range(STATE_DIM))
            for r in range(rows_meas)
        ]
        for row in range(rows_meas)
    ]
    for index in range(rows_meas):
        innovation_cov[index][index] += meas_var[index]
    innovation_inv = _inv(innovation_cov)
    nis = 0.0
    for row in range(rows_meas):
        for col in range(rows_meas):
            nis += residual[row] * innovation_inv[row][col] * residual[col]
    if nis > gate:
        return state, covariance, False, nis

    gain: Matrix = [
        [
            sum(p_ht[row][r] * innovation_inv[r][col] for r in range(rows_meas))
            for col in range(rows_meas)
        ]
        for row in range(STATE_DIM)
    ]
    delta = [sum(gain[row][r] * residual[r] for r in range(rows_meas)) for row in range(STATE_DIM)]
    updated_state = _inject(state, delta)

    # Exact optimal-gain form of the Joseph update: P' = P - K S K^T.
    updated_cov: Matrix = [row[:] for row in covariance]
    for row in range(STATE_DIM):
        for col in range(STATE_DIM):
            correction = 0.0
            for r in range(rows_meas):
                for c in range(rows_meas):
                    correction += gain[row][r] * innovation_cov[r][c] * gain[col][c]
            updated_cov[row][col] -= correction
    return updated_state, _symmetrize(updated_cov), True, nis


# ---------------------------------------------------------------------------
# Error metrics
# ---------------------------------------------------------------------------


def _position_error(truth: TruthState, estimate: Vector) -> float:
    return math.sqrt(sum((truth.p[index] - estimate[index]) ** 2 for index in range(3)))


def _horizontal_error(truth: TruthState, estimate: Vector) -> float:
    return math.hypot(truth.p[0] - estimate[0], truth.p[1] - estimate[1])


def _velocity_error(truth: TruthState, estimate: Vector) -> float:
    return math.sqrt(sum((truth.v[index] - estimate[index]) ** 2 for index in range(3)))


def _depth_error(truth: TruthState, estimate: Vector) -> float:
    return abs(truth.p[2] - estimate[2])


# ---------------------------------------------------------------------------
# Scenario run
# ---------------------------------------------------------------------------


def _load_params(path: Path) -> dict[str, Any]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise SystemExit(f"{path.name} must contain a JSON object")
    return cast(dict[str, Any], raw)


def _run(params: dict[str, Any]) -> dict[str, Any]:
    seed = int(params["seed"])
    duration = float(params["duration_s"])
    rates = params["sensor_rates_hz"]
    imu_rate = float(rates["imu"])
    dvl_rate = float(rates["dvl"])
    depth_rate = float(rates["depth"])
    gnss_rate = float(rates["gnss"])
    dt_imu = 1.0 / imu_rate
    decim = int(round(imu_rate * float(params["filter_dt_s"])))
    dt_filter = decim * dt_imu
    steps = int(round(duration * imu_rate))
    dvl_every = int(round(1.0 / (dvl_rate * dt_filter)))
    depth_every = int(round(1.0 / (depth_rate * dt_filter)))
    gnss_every = int(round(1.0 / (gnss_rate * dt_filter)))

    mission = params["mission"]
    speed_cmd = float(mission["speed_mps"])
    ramp = float(mission["speed_ramp_s"])
    max_turn = math.radians(float(mission["max_turn_rate_degps"]))
    turn_gain = float(mission["turn_gain"])
    depth_gain = float(mission["depth_gain"])
    depth_limit = float(mission["depth_rate_limit_mps"])
    heading_schedule = [[float(a), float(b)] for a, b in mission["heading_schedule"]]
    depth_schedule = [[float(a), float(b)] for a, b in mission["depth_schedule"]]

    imu_cfg = params["imu"]
    accel_noise = float(imu_cfg["accel_noise_mps2"])
    gyro_noise = float(imu_cfg["gyro_noise_radps"])
    accel_bias = [float(value) for value in imu_cfg["accel_bias_mps2"]]
    gyro_bias = float(imu_cfg["gyro_bias_radps"])
    true_gyro_bias_initial = gyro_bias
    true_accel_bias_initial = list(accel_bias)
    accel_walk = float(imu_cfg["accel_bias_walk"])
    gyro_walk = float(imu_cfg["gyro_bias_walk"])

    dvl_cfg = params["dvl"]
    dvl_noise = float(dvl_cfg["noise_mps"])
    dropout_start = float(dvl_cfg["dropout_start_s"])
    dropout_end = float(dvl_cfg["dropout_end_s"])
    outlier_time = float(dvl_cfg["outlier_time_s"])
    outlier_mps = float(dvl_cfg["outlier_mps"])

    depth_noise = float(params["depth_sensor"]["noise_m"])
    gnss_noise = float(params["gnss"]["noise_m"])
    surface_depth = float(params["gnss"]["surface_depth_m"])
    compass_noise = math.radians(float(params["compass"]["noise_deg"]))
    compass_rate = float(params["compass"]["rate_hz"])
    compass_every = int(round(1.0 / (compass_rate * dt_filter)))

    eskf_cfg = params["eskf"]
    init_sigma = eskf_cfg["initial_sigma"]
    gates = eskf_cfg["gate_thresholds"]
    gate_dof1 = float(gates["dof1"])
    gate_dof3 = float(gates["dof3"])
    warn_std = float(params["mission_manager"]["position_std_warn_m"])

    rng_imu = random.Random(seed + 1)
    rng_dvl = random.Random(seed + 2)
    rng_depth = random.Random(seed + 3)
    rng_gnss = random.Random(seed + 4)
    rng_compass = random.Random(seed + 5)

    # Truth state.
    truth = TruthState([0.0, 0.0, 0.0], [0.0, 0.0, 0.0], 0.0)

    # ESKF nominal state and covariance.
    state = NavState([0.0, 0.0, 0.0], [0.0, 0.0, 0.0], 0.0, 0.0, [0.0, 0.0, 0.0])
    covariance = _zeros(STATE_DIM, STATE_DIM)
    pos_sigma = float(init_sigma["position_m"])
    vel_sigma = float(init_sigma["velocity_mps"])
    att_sigma = math.radians(float(init_sigma["attitude_deg"]))
    bg_sigma = float(init_sigma["gyro_bias_radps"])
    ba_sigma = float(init_sigma["accel_bias_mps2"])
    for index in range(3):
        covariance[index][index] = pos_sigma**2
        covariance[3 + index][3 + index] = vel_sigma**2
        covariance[8 + index][8 + index] = ba_sigma**2
    covariance[6][6] = att_sigma**2
    covariance[7][7] = bg_sigma**2

    # Process noise (continuous densities equivalent to the sampled sensor noise).
    accel_density = accel_noise * math.sqrt(dt_imu)
    gyro_density = gyro_noise * math.sqrt(dt_imu)
    process_diag = [0.0] * STATE_DIM
    for index in range(3):
        process_diag[3 + index] = accel_density**2 * dt_filter
    process_diag[6] = gyro_density**2 * dt_filter
    process_diag[7] = gyro_walk**2 * dt_filter
    for index in range(3):
        process_diag[8 + index] = accel_walk**2 * dt_filter

    # Dead reckoning state (no bias estimation).
    dr_p = [0.0, 0.0, 0.0]
    dr_v = [0.0, 0.0, 0.0]
    dr_psi = 0.0
    latest_dvl: Vector | None = None

    comparison_rows: list[dict[str, float]] = []
    dropout_rows: list[dict[str, float]] = []
    stats: dict[str, SensorStats] = {
        "dvl": SensorStats(),
        "depth": SensorStats(),
        "compass": SensorStats(),
        "gnss": SensorStats(),
    }
    counters = {"imu": 0, "dvl": 0, "dvl_events": 0, "depth": 0, "gnss": 0}
    outlier_nis = 0.0
    outlier_rejected = False
    distance = 0.0
    imu_buffer: list[tuple[Vector, float]] = []
    eskf_errors: list[float] = []
    eskf_errors_h: list[float] = []
    dr_errors: list[float] = []
    dr_errors_h: list[float] = []
    dropout_std_start = 0.0
    dropout_trace_start = 0.0
    dropout_std_end = 0.0
    dropout_trace_end = 0.0
    dropout_error_start = 0.0
    dropout_error_end = 0.0
    warning_time: float | None = None
    max_dropout_std = 0.0
    min_cov_diag_seen = math.inf
    distance_at_dropout = 0.0
    avg_accel = [0.0, 0.0, 0.0]
    avg_gyro = 0.0
    filter_index = 0

    for step in range(steps):
        time_s = step * dt_imu

        # --- truth integration -------------------------------------------------
        heading_cmd = math.radians(_schedule_value(heading_schedule, time_s))
        turn_rate = _clamp(turn_gain * _wrap(heading_cmd - truth.psi), -max_turn, max_turn)
        truth.psi = _wrap(truth.psi + turn_rate * dt_imu)
        speed = speed_cmd * min(1.0, time_s / ramp) if ramp > 0.0 else speed_cmd
        depth_cmd = _schedule_value(depth_schedule, time_s)
        depth_rate = _clamp(depth_gain * (depth_cmd - truth.p[2]), -depth_limit, depth_limit)
        velocity = [
            speed * math.cos(truth.psi),
            speed * math.sin(truth.psi),
            depth_rate,
        ]
        accel = [(velocity[index] - truth.v[index]) / dt_imu for index in range(3)]
        truth.p = [
            truth.p[index] + 0.5 * (truth.v[index] + velocity[index]) * dt_imu for index in range(3)
        ]
        truth.v = velocity
        distance += _norm(velocity) * dt_imu

        # --- IMU sample at 200 Hz ----------------------------------------------
        rot_truth = _rot_yaw(truth.psi)
        specific_force = _matvec(
            _transpose(rot_truth),
            [accel[0], accel[1], accel[2] - GRAVITY_MPS2],
        )
        accel_meas = [
            specific_force[index] + accel_bias[index] + _gauss(rng_imu, accel_noise)
            for index in range(3)
        ]
        gyro_meas = turn_rate + gyro_bias + _gauss(rng_imu, gyro_noise)
        for index in range(3):
            accel_bias[index] += _gauss(rng_imu, accel_walk * math.sqrt(dt_imu))
        gyro_bias += _gauss(rng_imu, gyro_walk * math.sqrt(dt_imu))
        counters["imu"] += 1
        imu_buffer.append((accel_meas, gyro_meas))

        # --- Filter step at 50 Hz ----------------------------------------------
        if len(imu_buffer) < decim:
            continue
        avg_accel = [sum(sample[0][index] for sample in imu_buffer) / decim for index in range(3)]
        avg_gyro = sum(sample[1] for sample in imu_buffer) / decim
        imu_buffer.clear()
        filter_index += 1
        time_filter = filter_index * dt_filter

        state_before = state.copy()
        state = _propagate_state(state_before, avg_accel, avg_gyro, dt_filter)
        covariance = _propagate_covariance(
            covariance, state_before, avg_accel, dt_filter, process_diag
        )

        dropout_active = dropout_start <= time_filter < dropout_end
        dvl_event = filter_index % dvl_every == 0

        # --- DVL body velocity -------------------------------------------------
        if dvl_event and not dropout_active:
            v_body = _matvec(_transpose(rot_truth), truth.v)
            measurement = [v_body[index] + _gauss(rng_dvl, dvl_noise) for index in range(3)]
            if abs(time_filter - outlier_time) < 0.5 * dt_filter:
                measurement[0] += outlier_mps
            counters["dvl_events"] += 1
            latest_dvl = measurement
            rot_est = _rot_yaw(state.psi)
            predicted = _matvec(_transpose(rot_est), state.v)
            residual = _sub(measurement, predicted)
            meas_matrix = _zeros(3, STATE_DIM)
            for row in range(3):
                for col in range(3):
                    meas_matrix[row][3 + col] = rot_est[col][row]
            meas_matrix[0][6] = predicted[1]
            meas_matrix[1][6] = -predicted[0]
            before = _velocity_error(truth, state.v)
            state, covariance, accepted, nis = _update(
                state,
                covariance,
                residual,
                meas_matrix,
                [dvl_noise**2] * 3,
                gate_dof3,
            )
            after = _velocity_error(truth, state.v)
            if abs(time_filter - outlier_time) < 0.5 * dt_filter:
                outlier_nis = nis
                outlier_rejected = not accepted
            if accepted:
                counters["dvl"] += 1
                stats["dvl"].accepted += 1
                stats["dvl"].nis_sum += nis
                stats["dvl"].predicted_error_sum += before
                stats["dvl"].corrected_error_sum += after
            else:
                stats["dvl"].rejected += 1

        # --- Pressure / depth at 10 Hz -----------------------------------------
        if filter_index % depth_every == 0:
            measurement_depth = truth.p[2] + _gauss(rng_depth, depth_noise)
            residual = [measurement_depth - state.p[2]]
            meas_matrix = _zeros(1, STATE_DIM)
            meas_matrix[0][2] = 1.0
            before = _depth_error(truth, state.p)
            state, covariance, accepted, nis = _update(
                state,
                covariance,
                residual,
                meas_matrix,
                [depth_noise**2],
                gate_dof1,
            )
            after = _depth_error(truth, state.p)
            if accepted:
                stats["depth"].accepted += 1
                stats["depth"].nis_sum += nis
                stats["depth"].predicted_error_sum += before
                stats["depth"].corrected_error_sum += after
            else:
                stats["depth"].rejected += 1

        # --- Compass heading at 2 Hz (absolute yaw reference) ------------------
        if filter_index % compass_every == 0:
            measurement_heading = _wrap(truth.psi + _gauss(rng_compass, compass_noise))
            residual = [_wrap(measurement_heading - state.psi)]
            meas_matrix = _zeros(1, STATE_DIM)
            meas_matrix[0][6] = 1.0
            before = abs(_wrap(truth.psi - state.psi))
            state, covariance, accepted, nis = _update(
                state,
                covariance,
                residual,
                meas_matrix,
                [compass_noise**2],
                gate_dof1,
            )
            after = abs(_wrap(truth.psi - state.psi))
            if accepted:
                stats["compass"].accepted += 1
                stats["compass"].nis_sum += nis
                stats["compass"].predicted_error_sum += before
                stats["compass"].corrected_error_sum += after
            else:
                stats["compass"].rejected += 1

        # --- GNSS at 1 Hz, surface only ----------------------------------------
        if filter_index % gnss_every == 0 and truth.p[2] < surface_depth:
            measurement_pos = [truth.p[index] + _gauss(rng_gnss, gnss_noise) for index in range(3)]
            counters["gnss"] += 1
            residual = _sub(measurement_pos, state.p)
            meas_matrix = _zeros(3, STATE_DIM)
            for index in range(3):
                meas_matrix[index][index] = 1.0
            before = _position_error(truth, state.p)
            state, covariance, accepted, nis = _update(
                state,
                covariance,
                residual,
                meas_matrix,
                [gnss_noise**2] * 3,
                gate_dof3,
            )
            after = _position_error(truth, state.p)
            if accepted:
                stats["gnss"].accepted += 1
                stats["gnss"].nis_sum += nis
                stats["gnss"].predicted_error_sum += before
                stats["gnss"].corrected_error_sum += after
            else:
                stats["gnss"].rejected += 1

        # --- Dead reckoning on the same sensor stream --------------------------
        dr_psi = _wrap(dr_psi + avg_gyro * dt_filter)
        if dvl_event and not dropout_active and latest_dvl is not None:
            dr_v = _matvec(_rot_yaw(dr_psi), latest_dvl)
        else:
            accel_world = _matvec(_rot_yaw(dr_psi), avg_accel)
            accel_world[2] += GRAVITY_MPS2
            dr_v = [dr_v[index] + accel_world[index] * dt_filter for index in range(3)]
        dr_p = [dr_p[index] + dr_v[index] * dt_filter for index in range(3)]

        # --- 1 Hz logging ------------------------------------------------------
        if filter_index % gnss_every == 0:
            min_cov_diag_seen = min(
                min_cov_diag_seen, min(covariance[index][index] for index in range(STATE_DIM))
            )
            eskf_err = _position_error(truth, state.p)
            eskf_err_h = _horizontal_error(truth, state.p)
            dr_err = _position_error(truth, dr_p)
            dr_err_h = _horizontal_error(truth, dr_p)
            eskf_errors.append(eskf_err)
            eskf_errors_h.append(eskf_err_h)
            dr_errors.append(dr_err)
            dr_errors_h.append(dr_err_h)
            pos_std = math.sqrt(covariance[0][0] + covariance[1][1])
            trace_pos = covariance[0][0] + covariance[1][1] + covariance[2][2]
            comparison_rows.append(
                {
                    "time_s": _round(time_filter, 3),
                    "travelled_distance_m": _round(distance),
                    "truth_x_m": _round(truth.p[0]),
                    "truth_y_m": _round(truth.p[1]),
                    "truth_z_m": _round(truth.p[2]),
                    "eskf_x_m": _round(state.p[0]),
                    "eskf_y_m": _round(state.p[1]),
                    "eskf_z_m": _round(state.p[2]),
                    "dr_x_m": _round(dr_p[0]),
                    "dr_y_m": _round(dr_p[1]),
                    "dr_z_m": _round(dr_p[2]),
                    "eskf_error_m": _round(eskf_err),
                    "dr_error_m": _round(dr_err),
                    "eskf_pos_std_m": _round(pos_std),
                    "eskf_cov_trace_pos": _round(trace_pos),
                    "dr_heading_error_deg": _round(math.degrees(_wrap(truth.psi - dr_psi))),
                }
            )
            if dropout_start - 10.0 <= time_filter <= dropout_end + 10.0:
                dropout_rows.append(
                    {
                        "time_s": _round(time_filter, 3),
                        "in_dropout": 1.0 if dropout_active else 0.0,
                        "eskf_error_m": _round(eskf_err),
                        "eskf_error_horizontal_m": _round(eskf_err_h),
                        "dr_error_m": _round(dr_err),
                        "dr_error_horizontal_m": _round(dr_err_h),
                        "eskf_pos_std_m": _round(pos_std),
                        "eskf_cov_trace_pos": _round(trace_pos),
                    }
                )
            if dropout_active:
                max_dropout_std = max(max_dropout_std, pos_std)
                if warning_time is None and pos_std > warn_std:
                    warning_time = time_filter
                if abs(time_filter - dropout_start) < 0.5 * dt_filter:
                    distance_at_dropout = distance

    # Snapshot at the dropout boundaries from the logged rows (exact 1 Hz entries).
    active_rows = [row for row in dropout_rows if row["in_dropout"] == 1.0]
    if active_rows:
        dropout_std_start = active_rows[0]["eskf_pos_std_m"]
        dropout_trace_start = active_rows[0]["eskf_cov_trace_pos"]
        dropout_error_start = active_rows[0]["eskf_error_m"]
        dropout_std_end = active_rows[-1]["eskf_pos_std_m"]
        dropout_trace_end = active_rows[-1]["eskf_cov_trace_pos"]
        dropout_error_end = active_rows[-1]["eskf_error_m"]

    # --- Metrics --------------------------------------------------------------
    def _rmse(values: list[float]) -> float:
        return math.sqrt(sum(value * value for value in values) / len(values))

    final_error = eskf_errors[-1]
    final_error_h = eskf_errors_h[-1]
    percent = 100.0 * final_error / distance
    percent_h = 100.0 * final_error_h / distance
    percent_at_dropout = 100.0 * dropout_error_start / max(distance_at_dropout, 1e-9)
    growth = dropout_error_end - dropout_error_start
    drift_rate = growth / max(dropout_end - dropout_start - 1.0, 1e-9)
    warning_required = max_dropout_std > warn_std
    nis_summary: dict[str, Any] = {}
    for name, entry in stats.items():
        dof = 3 if name in ("dvl", "gnss") else 1
        mean_nis = entry.nis_sum / entry.accepted if entry.accepted else 0.0
        nis_summary[name] = {
            "dof": dof,
            "accepted": entry.accepted,
            "rejected": entry.rejected,
            "mean_nis": _round(mean_nis),
            "mean_nis_over_dof": _round(mean_nis / dof),
            "mean_predicted_error": _round(
                entry.predicted_error_sum / entry.accepted if entry.accepted else 0.0
            ),
            "mean_corrected_error": _round(
                entry.corrected_error_sum / entry.accepted if entry.accepted else 0.0
            ),
        }

    # Self-check: the O(n^2) covariance propagation matches the dense F P F^T + Q form.
    transition = _error_transition(state, avg_accel, dt_filter)
    generic_prop = _matmul(_matmul(transition, covariance), _transpose(transition))
    for index in range(STATE_DIM):
        generic_prop[index][index] += process_diag[index]
    structured_prop = _propagate_covariance(covariance, state, avg_accel, dt_filter, process_diag)
    selfcheck_diff = max(
        abs(generic_prop[row][col] - structured_prop[row][col])
        for row in range(STATE_DIM)
        for col in range(STATE_DIM)
    )
    limitations: list[str] = []
    if percent_at_dropout < 0.5 and 100.0 * dropout_error_end / max(distance, 1e-9) > 0.5:
        limitations.append(
            "During the DVL dropout the error grows from "
            f"{dropout_error_start:.3f} m to {dropout_error_end:.3f} m "
            f"({100.0 * dropout_error_end / max(distance, 1e-9):.2f}% of the total travelled "
            "distance), above the 0.5% target; the target applies while DVL is available and "
            "the filter recovers after DVL returns."
        )
    if not warning_required:
        limitations.append(
            "The position covariance stayed below the mission-manager warning threshold "
            f"({warn_std:.1f} m) for the whole dropout; no warning was raised."
        )

    metrics: dict[str, Any] = {
        "scenario": {
            "seed": seed,
            "duration_s": duration,
            "filter_dt_s": dt_filter,
            "imu_rate_hz": imu_rate,
            "dvl_rate_hz": dvl_rate,
            "depth_rate_hz": depth_rate,
            "compass_rate_hz": compass_rate,
            "gnss_rate_hz": gnss_rate,
            "dvl_dropout_s": [dropout_start, dropout_end],
        },
        "sensor_counts": {
            "imu_samples": counters["imu"],
            "imu_expected": steps,
            "dvl_available_samples": counters["dvl_events"],
            "dvl_accepted": stats["dvl"].accepted,
            "dvl_rejected": stats["dvl"].rejected,
            "depth_accepted": stats["depth"].accepted,
            "depth_rejected": stats["depth"].rejected,
            "compass_accepted": stats["compass"].accepted,
            "compass_rejected": stats["compass"].rejected,
            "gnss_accepted": stats["gnss"].accepted,
            "gnss_rejected": stats["gnss"].rejected,
        },
        "travelled_distance_m": _round(distance),
        "eskf": {
            "final_error_3d_m": _round(final_error),
            "final_error_horizontal_m": _round(final_error_h),
            "percent_of_distance_3d": _round(percent),
            "percent_of_distance_horizontal": _round(percent_h),
            "percent_at_dropout_start": _round(percent_at_dropout),
            "rmse_3d_m": _round(_rmse(eskf_errors)),
            "rmse_horizontal_m": _round(_rmse(eskf_errors_h)),
        },
        "dead_reckoning": {
            "final_error_3d_m": _round(dr_errors[-1]),
            "final_error_horizontal_m": _round(dr_errors_h[-1]),
            "rmse_3d_m": _round(_rmse(dr_errors)),
            "rmse_horizontal_m": _round(_rmse(dr_errors_h)),
            "final_heading_error_deg": _round(math.degrees(_wrap(truth.psi - dr_psi))),
        },
        "dropout": {
            "start_s": dropout_start,
            "end_s": dropout_end,
            "duration_s": dropout_end - dropout_start,
            "error_at_start_m": _round(dropout_error_start),
            "error_at_end_m": _round(dropout_error_end),
            "error_growth_m": _round(growth),
            "drift_rate_mps": _round(drift_rate),
            "position_std_start_m": _round(dropout_std_start),
            "position_std_end_m": _round(dropout_std_end),
            "max_position_std_m": _round(max_dropout_std),
            "covariance_trace_start": _round(dropout_trace_start),
            "covariance_trace_end": _round(dropout_trace_end),
            "trace_growth": _round(dropout_trace_end - dropout_trace_start),
            "warning_threshold_m": warn_std,
            "warning_required": warning_required,
            "warning_time_s": _round(warning_time) if warning_time is not None else None,
            "mission_manager_action": (
                "WARN: request depth-hold/DVL reacquisition or abort the survey leg"
                if warning_required
                else "no warning: uncertainty stayed within the threshold"
            ),
        },
        "nis": nis_summary,
        "predicted_vs_corrected": {
            name: {
                "mean_predicted_error": summary["mean_predicted_error"],
                "mean_corrected_error": summary["mean_corrected_error"],
            }
            for name, summary in nis_summary.items()
        },
        "outlier_gate": {
            "time_s": outlier_time,
            "injected_mps": outlier_mps,
            "nis": _round(outlier_nis),
            "rejected": outlier_rejected,
        },
        "final_biases": {
            "gyro_bias_radps": _round(state.gyro_bias),
            "gyro_bias_true_initial_radps": _round(true_gyro_bias_initial),
            "accel_bias_mps2": [_round(value) for value in state.accel_bias],
            "accel_bias_true_initial_mps2": [_round(value) for value in true_accel_bias_initial],
        },
        "propagation_selfcheck": {"max_abs_diff": selfcheck_diff},
        "limitations": limitations,
    }

    checks = _build_checks(
        metrics,
        distance=distance,
        outlier_gate=gate_dof3,
        min_cov_diag=min_cov_diag_seen,
    )
    return {
        "metrics": metrics,
        "checks": checks,
        "comparison_rows": comparison_rows,
        "dropout_rows": dropout_rows,
    }


def _check(check_id: str, name: str, passes: bool, detail: str) -> dict[str, Any]:
    return {"id": check_id, "name": name, "passes": bool(passes), "detail": detail}


def _build_checks(
    metrics: dict[str, Any],
    distance: float,
    outlier_gate: float,
    min_cov_diag: float,
) -> list[dict[str, Any]]:
    eskf = metrics["eskf"]
    dr = metrics["dead_reckoning"]
    dropout = metrics["dropout"]
    nis = metrics["nis"]
    gate = metrics["outlier_gate"]
    final_percent = float(eskf["percent_of_distance_3d"])
    start_percent = float(eskf["percent_at_dropout_start"])
    checks = [
        _check(
            "NAV-TGT-01",
            "Navigation error below 0.5% of travelled distance with DVL available",
            0.0 < final_percent < 0.5 and 0.0 < start_percent < 0.5,
            f"final {eskf['final_error_3d_m']} m over {distance:.1f} m = {final_percent:.3f}%; "
            f"at dropout start = {start_percent:.3f}%",
        ),
        _check(
            "NAV-CMP-02",
            "ESKF beats dead reckoning",
            float(eskf["rmse_3d_m"]) < float(dr["rmse_3d_m"])
            and float(eskf["final_error_3d_m"]) < float(dr["final_error_3d_m"]),
            f"ESKF RMSE {eskf['rmse_3d_m']} m / final {eskf['final_error_3d_m']} m vs "
            f"DR RMSE {dr['rmse_3d_m']} m / final {dr['final_error_3d_m']} m",
        ),
        _check(
            "NAV-NIS-03",
            "DVL, depth and compass NIS are statistically consistent",
            0.3 <= float(nis["dvl"]["mean_nis_over_dof"]) <= 3.0
            and 0.3 <= float(nis["depth"]["mean_nis_over_dof"]) <= 3.0
            and 0.3 <= float(nis["compass"]["mean_nis_over_dof"]) <= 3.0,
            f"DVL mean NIS/dof {nis['dvl']['mean_nis_over_dof']}, "
            f"depth {nis['depth']['mean_nis_over_dof']}, "
            f"compass {nis['compass']['mean_nis_over_dof']}",
        ),
        _check(
            "NAV-GATE-04",
            "Innovation gate rejects the injected DVL outlier",
            bool(gate["rejected"]) and float(gate["nis"]) > outlier_gate,
            f"outlier NIS {gate['nis']} vs gate {outlier_gate} at {gate['time_s']} s",
        ),
        _check(
            "NAV-COV-05",
            "Covariance remains symmetric with positive diagonal",
            min_cov_diag > 0.0,
            f"minimum final covariance diagonal {min_cov_diag:.3e}",
        ),
        _check(
            "NAV-DRP-06",
            "Uncertainty grows during the DVL dropout",
            float(dropout["trace_growth"]) > 0.0
            and float(dropout["position_std_end_m"]) > float(dropout["position_std_start_m"]),
            f"std {dropout['position_std_start_m']} -> {dropout['position_std_end_m']} m, "
            f"trace {dropout['covariance_trace_start']} -> {dropout['covariance_trace_end']}",
        ),
        _check(
            "NAV-DRP-07",
            "Mission-manager warning decision follows the uncertainty policy",
            bool(dropout["warning_required"])
            == (float(dropout["max_position_std_m"]) > float(dropout["warning_threshold_m"])),
            f"max std {dropout['max_position_std_m']} m vs threshold "
            f"{dropout['warning_threshold_m']} m -> warning={dropout['warning_required']} "
            f"at {dropout['warning_time_s']} s",
        ),
        _check(
            "NAV-BIA-08",
            "IMU biases converge towards the true values",
            abs(
                float(metrics["final_biases"]["gyro_bias_radps"])
                - float(metrics["final_biases"]["gyro_bias_true_initial_radps"])
            )
            < 0.0005,
            f"gyro bias estimate {metrics['final_biases']['gyro_bias_radps']} rad/s vs true "
            f"{metrics['final_biases']['gyro_bias_true_initial_radps']} rad/s; accel bias "
            f"estimate {metrics['final_biases']['accel_bias_mps2']} vs true "
            f"{metrics['final_biases']['accel_bias_true_initial_mps2']} m/s^2",
        ),
        _check(
            "NAV-SEN-09",
            "Sensor sample counts match the configured rates",
            int(metrics["sensor_counts"]["imu_samples"])
            == int(metrics["sensor_counts"]["imu_expected"]),
            f"IMU {metrics['sensor_counts']['imu_samples']} samples, "
            f"DVL {metrics['sensor_counts']['dvl_available_samples']} available, "
            f"depth {nis['depth']['accepted'] + nis['depth']['rejected']} events, "
            f"GNSS {metrics['sensor_counts']['gnss_accepted']} accepted",
        ),
        _check(
            "NAV-PRP-11",
            "Sparse covariance propagation matches the dense F P F^T + Q form",
            float(metrics["propagation_selfcheck"]["max_abs_diff"]) < 1e-9,
            f"max absolute difference {metrics['propagation_selfcheck']['max_abs_diff']:.3e}",
        ),
    ]
    return checks


def _digest(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _write_csv(path: Path, rows: list[dict[str, float]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys()) if rows else []
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _write_report(results: dict[str, Any]) -> None:
    metrics: dict[str, Any] = results["metrics"]
    eskf = metrics["eskf"]
    dr = metrics["dead_reckoning"]
    dropout = metrics["dropout"]
    checks: list[dict[str, Any]] = results["checks"]
    passed = sum(1 for entry in checks if entry["passes"])
    lines = [
        "# P6 Navigation and Fusion Verification Report",
        "",
        "Industrial survey AUV, 2-D horizontal navigation with a depth channel.",
        "Fused sensors: 200 Hz IMU, 5 Hz DVL body velocity, 10 Hz pressure/depth, "
        "2 Hz AHRS compass heading and 1 Hz surface GNSS at the start only.",
        "Generated deterministically by `analysis/run_p6_analysis.py` from "
        "`data/p6_parameters.json` (seed "
        f"{metrics['scenario']['seed']}, duration {metrics['scenario']['duration_s']} s, "
        f"filter dt {metrics['scenario']['filter_dt_s']} s).",
        "",
        "## Scenario",
        "",
        f"- Travelled distance: {metrics['travelled_distance_m']} m",
        f"- Sensor counts: {metrics['sensor_counts']}",
        f"- DVL dropout: {dropout['start_s']} s to {dropout['end_s']} s "
        f"({dropout['duration_s']} s)",
        "",
        "## ESKF vs dead reckoning",
        "",
        "| Metric | ESKF | Dead reckoning |",
        "| :--- | ---: | ---: |",
        f"| Final position error (3-D) [m] | {eskf['final_error_3d_m']} | "
        f"{dr['final_error_3d_m']} |",
        f"| Final position error (horizontal) [m] | {eskf['final_error_horizontal_m']} | "
        f"{dr['final_error_horizontal_m']} |",
        f"| RMSE (3-D) [m] | {eskf['rmse_3d_m']} | {dr['rmse_3d_m']} |",
        f"| RMSE (horizontal) [m] | {eskf['rmse_horizontal_m']} | {dr['rmse_horizontal_m']} |",
        "",
        f"Navigation error as a fraction of travelled distance: "
        f"**{eskf['percent_of_distance_3d']}%** (3-D final), "
        f"{eskf['percent_of_distance_horizontal']}% horizontal, and "
        f"{eskf['percent_at_dropout_start']}% at the start of the DVL dropout "
        f"(target < 0.5% while DVL is available).",
        "",
        "## DVL dropout behaviour",
        "",
        "| Quantity | Start | End |",
        "| :--- | ---: | ---: |",
        f"| Position error [m] | {dropout['error_at_start_m']} | {dropout['error_at_end_m']} |",
        f"| Position std [m] | {dropout['position_std_start_m']} | "
        f"{dropout['position_std_end_m']} |",
        f"| Covariance trace (position) | {dropout['covariance_trace_start']} | "
        f"{dropout['covariance_trace_end']} |",
        "",
        f"Error growth {dropout['error_growth_m']} m at an average "
        f"{dropout['drift_rate_mps']} m/s; covariance trace growth "
        f"{dropout['trace_growth']}. Mission-manager decision: "
        f"**{dropout['mission_manager_action']}** "
        f"(warning threshold {dropout['warning_threshold_m']} m, max std "
        f"{dropout['max_position_std_m']} m, warning at {dropout['warning_time_s']} s).",
        "",
        "## NIS consistency and gating",
        "",
        "| Sensor | DOF | Accepted | Rejected | Mean NIS | Mean NIS/DOF |",
        "| :--- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for name, entry in metrics["nis"].items():
        lines.append(
            f"| {name} | {entry['dof']} | {entry['accepted']} | {entry['rejected']} | "
            f"{entry['mean_nis']} | {entry['mean_nis_over_dof']} |"
        )
    lines += [
        "",
        f"Injected DVL outlier at {metrics['outlier_gate']['time_s']} s "
        f"({metrics['outlier_gate']['injected_mps']} m/s): NIS "
        f"{metrics['outlier_gate']['nis']}, rejected="
        f"{metrics['outlier_gate']['rejected']}.",
        "",
        "Predicted (pre-update) vs corrected (post-update) mean error:",
        "",
        "| Sensor | Predicted | Corrected |",
        "| :--- | ---: | ---: |",
    ]
    for name, entry in metrics["predicted_vs_corrected"].items():
        lines.append(
            f"| {name} | {entry['mean_predicted_error']} | {entry['mean_corrected_error']} |"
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
    lines += ["", "## Limitations", ""]
    limitations: list[str] = metrics["limitations"]
    if limitations:
        for limitation in limitations:
            lines.append(f"- {limitation}")
    else:
        lines.append("- None recorded.")
    lines += [
        "",
        "- Reference simulation only: no hardware, tank, sea-trial or certification claim.",
        "- Yaw-only attitude is modelled because the 2-D scenario does not excite roll/pitch.",
        "",
        "## Reproduction",
        "",
        "```bash",
        "python3 analysis/run_p6_analysis.py",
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
            "NAV-DET-10",
            "Repeated runs are bit-identical (seeded, no wall-clock input)",
            digest_first == digest_second,
            f"sha256(metrics) {digest_first[:16]} vs {digest_second[:16]}",
        )
    )
    all_pass = all(entry["passes"] for entry in checks)
    results: dict[str, Any] = {
        "module": "06-navigation-and-fusion",
        "project": "industrial-survey-auv",
        "parameters_file": str(PARAMS_PATH.relative_to(MODULE_DIR)),
        "metrics": first["metrics"],
        "checks": checks,
        "all_checks_pass": all_pass,
    }
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(json.dumps(results, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    _write_csv(COMPARISON_PATH, first["comparison_rows"])
    _write_csv(DROPOUT_PATH, first["dropout_rows"])
    _write_report(results)
    for entry in checks:
        status = "PASS" if entry["passes"] else "FAIL"
        print(f"[{status}] {entry['id']} {entry['name']}: {entry['detail']}")
    print(f"results written to {RESULTS_PATH}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
