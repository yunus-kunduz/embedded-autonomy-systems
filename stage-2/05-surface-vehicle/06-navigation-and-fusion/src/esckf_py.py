#!/usr/bin/env python3
"""
esckf_py.py — Error-State Kalman Filter (Python reference)
Proje 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems
Host-reference simulation only.
"""

import numpy as np
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [ESKF] %(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)


class ESKF:
    """15-state Error-State Kalman Filter (Python reference)."""

    def __init__(self):
        self.state_dim = 15
        self.measure_dim = 6
        self.x = np.zeros(self.state_dim)  # Error state
        self.P = np.eye(self.state_dim) * 0.1  # Covariance
        self.position = np.zeros(3)  # x, y, z (LOCAL_NED)
        self.velocity = np.zeros(3)
        self.attitude = np.zeros(3)  # roll, pitch, yaw
        self.accel_bias = np.zeros(3)
        self.gyro_bias = np.zeros(3)
        self.initialized = False
        self.timestamp_ms = 0

        # Noise covariances
        self.Q = np.diag([
            0.01, 0.01, 0.01,      # position
            0.1, 0.1, 0.1,         # velocity
            0.01, 0.01, 0.01,      # attitude
            0.001, 0.001, 0.001,   # accel bias
            0.0001, 0.0001, 0.0001 # gyro bias
        ])
        self.R = np.diag([
            0.25, 0.25, 0.25,      # position (m^2)
            0.25, 0.25,            # velocity (m/s)^2
            0.01                   # yaw (rad^2)
        ])

    def initialize(self, lat: float, lon: float, alt: float):
        """Initialize filter with starting position."""
        self.position = np.array([lat, lon, alt])
        self.initialized = True
        logger.info("ESKF initialized at lat=%.6f, lon=%.6f, alt=%.2f", lat, lon, alt)

    def predict(self, imu_accel: np.ndarray, imu_gyro: np.ndarray, dt: float):
        """Predict step using IMU measurements."""
        if not self.initialized:
            logger.warning("ESKF not initialized")
            return

        # Remove biases
        accel = imu_accel - self.accel_bias
        gyro = imu_gyro - self.gyro_bias

        # Simple kinematic prediction
        self.position += self.velocity * dt + 0.5 * accel * dt**2
        self.velocity += accel * dt
        self.attitude += gyro * dt

        # Predict covariance (simplified)
        self.P += self.Q * dt

        self.timestamp_ms += int(dt * 1000)
        logger.debug("Predict: pos=%.2f,%.2f,%.2f vel=%.2f,%.2f,%.2f",
                     self.position[0], self.position[1], self.position[2],
                     self.velocity[0], self.velocity[1], self.velocity[2])

    def update_gnss(self, lat: float, lon: float, alt: float,
                    vx: float, vy: float, yaw: float):
        """Update with GNSS/RTK measurement."""
        if not self.initialized:
            logger.warning("ESKF not initialized")
            return

        z = np.array([lat, lon, alt, vx, vy, yaw])

        # Simplified measurement model (H = identity for position/velocity/yaw)
        H = np.zeros((self.measure_dim, self.state_dim))
        H[0, 0] = 1.0
        H[1, 1] = 1.0
        H[2, 2] = 1.0
        H[3, 3] = 1.0
        H[4, 4] = 1.0
        H[5, 6] = 1.0  # yaw

        # Innovation
        z_pred = np.array([
            self.position[0], self.position[1], self.position[2],
            self.velocity[0], self.velocity[1],
            self.attitude[2]
        ])
        y = z - z_pred

        # Innovation covariance
        S = H @ self.P @ H.T + self.R

        # Kalman gain (simplified diagonal)
        K = np.zeros((self.state_dim, self.measure_dim))
        for i in range(self.measure_dim):
            denom = S[i, i]
            if denom > 0:
                K[i, i] = self.P[i, i] / denom

        # Update error state
        self.x = K @ y

        # Fold into nominal state
        self.position += self.x[0:3]
        self.velocity += self.x[3:5]
        self.attitude[0] += self.x[6]
        self.attitude[1] += self.x[7]
        self.attitude[2] += self.x[8]
        self.accel_bias += self.x[9:12]
        self.gyro_bias += self.x[12:15]

        # Reset error state
        self.x = np.zeros(self.state_dim)

        # Update covariance (simplified)
        self.P = (np.eye(self.state_dim) - K @ H) @ self.P

        logger.info("GNSS update: pos=%.2f,%.2f,%.2f heading=%.1f",
                    self.position[0], self.position[1], self.attitude[2])

    def get_position(self) -> np.ndarray:
        return self.position.copy()

    def get_velocity(self) -> np.ndarray:
        return self.velocity.copy()

    def get_attitude(self) -> np.ndarray:
        return self.attitude.copy()


def run_demo():
    """Run a simple ESKF demo."""
    eskf = ESKF()
    eskf.initialize(40.0, 30.0, 0.0)

    # Simulate 10 seconds of IMU + GNSS
    dt = 0.1  # 10 Hz
    for i in range(100):
        imu_accel = np.array([0.1, 0.0, 9.81])
        imu_gyro = np.array([0.0, 0.0, 0.01])
        eskf.predict(imu_accel, imu_gyro, dt)

        if i % 10 == 0:  # GNSS at 1 Hz
            eskf.update_gnss(40.0 + i * 0.0001, 30.0 + i * 0.0001, 0.0,
                             0.1, 0.0, np.degrees(eskf.attitude[2]))

    logger.info("Final position: lat=%.6f, lon=%.6f", eskf.position[0], eskf.position[1])


if __name__ == "__main__":
    run_demo()