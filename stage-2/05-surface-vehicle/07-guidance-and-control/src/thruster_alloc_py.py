#!/usr/bin/env python3
"""
thruster_alloc_py.py — Thruster Allocation (Python reference)
Proje 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems
Host-reference simulation only.
"""

import numpy as np
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [ALLOC] %(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)


class ThrusterAllocator:
    """Differential azimuthing thruster allocation (Python reference)."""

    def __init__(self):
        self.thruster_count = 2
        self.allocation_rank = 2
        self.azimuth_min_deg = -30.0
        self.azimuth_max_deg = 30.0
        self.max_thrust_n = 100.0

        # Thruster geometry (body frame, metres)
        self.thruster_x = np.array([0.5, 0.5])    # forward positive
        self.thruster_y = np.array([0.4, -0.4])   # starboard positive

        # Allocation matrix B (3 x 2)
        self.B = np.zeros((3, self.thruster_count))
        self._compute_allocation_matrix(0.0)  # default azimuth = 0

        # Pseudo-inverse
        self.B_pinv = np.linalg.pinv(self.B)

    def _compute_allocation_matrix(self, azimuth_deg: float):
        """Compute allocation matrix B for given azimuth angle."""
        az = np.radians(azimuth_deg)
        cos_az = np.cos(az)
        sin_az = np.sin(az)

        for i in range(self.thruster_count):
            self.B[0, i] = cos_az       # surge
            self.B[1, i] = sin_az       # sway
            self.B[2, i] = (-self.thruster_y[i] * sin_az +
                            self.thruster_x[i] * cos_az)  # yaw moment

    def allocate(self, surge_N: float, sway_N: float, yaw_Nm: float) -> dict:
        """Allocate thrust for desired generalized force."""
        tau = np.array([surge_N, sway_N, yaw_Nm])

        # Check feasibility (underactuated: sway cannot be independent)
        if abs(sway_N) > 1.0:
            logger.warning("Underactuated: sway demand %.2f N exceeds capability", sway_N)
            sway_N = 0.0  # Clamp sway to zero (underactuated)
            tau[1] = 0.0

        # Compute thruster commands: u = B_pinv * tau
        u = self.B_pinv @ tau

        # Saturate
        u = np.clip(u, -self.max_thrust_n, self.max_thrust_n)

        # Convert to commands
        cmds = []
        for i in range(self.thruster_count):
            cmds.append({
                "thruster_id": i + 1,
                "thrust_percent": float(u[i] / self.max_thrust_n),
                "azimuth_deg": 0.0,
                "enabled": True
            })

        return {
            "surge_N": surge_N,
            "sway_N": sway_N,
            "yaw_Nm": yaw_Nm,
            "thrusters": cmds,
            "allocation_rank": self.allocation_rank,
            "feasible": abs(sway_N) <= 1.0
        }

    def run_demo(self):
        """Run a simple allocation demo."""
        logger.info("Starting thruster allocation demo")

        # Demo 1: Forward surge only
        result = self.allocate(surge_N=50.0, sway_N=0.0, yaw_Nm=0.0)
        logger.info("Surge only: %s", result)

        # Demo 2: Surge + yaw
        result = self.allocate(surge_N=30.0, sway_N=0.0, yaw_Nm=10.0)
        logger.info("Surge + yaw: %s", result)

        # Demo 3: Sway demand (underactuated)
        result = self.allocate(surge_N=0.0, sway_N=10.0, yaw_Nm=0.0)
        logger.info("Sway only: %s", result)

        logger.info("Thruster allocation demo complete")


if __name__ == "__main__":
    allocator = ThrusterAllocator()
    allocator.run_demo()