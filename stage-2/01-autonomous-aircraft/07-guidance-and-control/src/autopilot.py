#!/usr/bin/env python3
"""
autopilot.py — Speed/Heading Autopilot (Python reference)
Proje 01 — Autonomous Hybrid VTOL Aircraft, Stage 2 Embedded Autonomy Systems
Host-reference simulation only.
"""

import logging
import time

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [AUTOPILOT] %(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)


class Autopilot:
    """Speed/heading autopilot (PID control, host-reference)."""

    def __init__(self):
        # Heading PID
        self.heading_kp = 0.1
        self.heading_ki = 0.01
        self.heading_kd = 0.05
        self.heading_integral = 0.0
        self.heading_prev_error = 0.0

        # Speed PID
        self.speed_kp = 0.2
        self.speed_ki = 0.02
        self.speed_kd = 0.1
        self.speed_integral = 0.0
        self.speed_prev_error = 0.0

        # Altitude PID
        self.altitude_kp = 0.15
        self.altitude_ki = 0.015
        self.altitude_kd = 0.075
        self.altitude_integral = 0.0
        self.altitude_prev_error = 0.0

        # Limits
        self.heading_limit_deg = 30.0
        self.speed_limit_mps = 1.0
        self.altitude_limit_mps = 1.0
        self.dt = 0.1  # 10 Hz

    def heading_control(self, desired_heading: float, current_heading: float) -> float:
        """Compute heading adjustment (degrees)."""
        error = desired_heading - current_heading
        # Normalize to [-180, 180]
        while error > 180:
            error -= 360
        while error < -180:
            error += 360

        self.heading_integral += error * self.dt
        derivative = (error - self.heading_prev_error) / self.dt
        output = (self.heading_kp * error +
                  self.heading_ki * self.heading_integral +
                  self.heading_kd * derivative)
        self.heading_prev_error = error

        # Limit
        output = max(-self.heading_limit_deg, min(self.heading_limit_deg, output))
        return output

    def speed_control(self, desired_speed: float, current_speed: float) -> float:
        """Compute speed adjustment (thrust percent)."""
        error = desired_speed - current_speed
        self.speed_integral += error * self.dt
        derivative = (error - self.speed_prev_error) / self.dt
        output = (self.speed_kp * error +
                  self.speed_ki * self.speed_integral +
                  self.speed_kd * derivative)
        self.speed_prev_error = error

        # Limit to [-1, 1]
        output = max(-1.0, min(1.0, output))
        return output

    def altitude_control(self, desired_altitude: float, current_altitude: float) -> float:
        """Compute altitude adjustment (thrust percent)."""
        error = desired_altitude - current_altitude
        self.altitude_integral += error * self.dt
        derivative = (error - self.altitude_prev_error) / self.dt
        output = (self.altitude_kp * error +
                  self.altitude_ki * self.altitude_integral +
                  self.altitude_kd * derivative)
        self.altitude_prev_error = error

        # Limit to [-1, 1]
        output = max(-1.0, min(1.0, output))
        return output

    def run_demo(self):
        """Run a simple demo."""
        logger.info("Starting autopilot demo")
        current_heading = 0.0
        current_speed = 0.0
        current_altitude = 0.0
        desired_heading = 90.0
        desired_speed = 15.0
        desired_altitude = 50.0

        for i in range(50):
            heading_adj = self.heading_control(desired_heading, current_heading)
            speed_adj = self.speed_control(desired_speed, current_speed)
            altitude_adj = self.altitude_control(desired_altitude, current_altitude)

            # Simulate vehicle response
            current_heading += heading_adj * 0.1
            current_speed += speed_adj * 0.05
            current_altitude += altitude_adj * 0.05

            if i % 10 == 0:
                logger.info("Heading: %.1f (target: %.1f) | Speed: %.2f (target: %.2f) | Altitude: %.2f (target: %.2f)",
                            current_heading, desired_heading, current_speed, desired_speed,
                            current_altitude, desired_altitude)

        logger.info("Autopilot demo complete")


if __name__ == "__main__":
    ap = Autopilot()
    ap.run_demo()