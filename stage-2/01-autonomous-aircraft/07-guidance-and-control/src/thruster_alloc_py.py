#!/usr/bin/env python3
"""
thruster_alloc_py.py — Thruster Allocation (Python reference)
Proje 01 — Autonomous Hybrid VTOL Aircraft, Stage 2 Embedded Autonomy Systems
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
    """Differential azimuthing thruster allocation (6 thrusters, Python reference)."""

    def __init__(self):
        self.thruster_count = 6
        self.allocation_rank = 6
        self.azimuth_min_deg = -30.0
        self.azimuth_max_deg = 30.0
        self.max_thrust_n = [100.0, 100.0, 100.0, 100.0, 150.0, 150.0]  # VTOL x4, Forward x2

        # Thruster geometry (body frame, metres)
        self.thruster_x = np.array([0.4, -0.4, 0.4, -0.4, 0.0, 0.0])    # x position (forward positive)
        self.thruster_y = np.array([0.3, -0.3, -0.3, 0.3, 0.0, 0.0])  # y position (starboard positive)

        # Allocation matrix B (6 x 6)
        self.B = np.zeros((6, self.thruster_count))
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
            self.B[2, i] = sin_az       # heave
            # Roll moment: -y*sin(azimuth) + x*cos(azimuth)
            B[3][i] = -self.thruster_y[i] * sin_az + self.thruster_x[i] * cos_az
            # Pitch moment: x*sin(azimuth) + y*cos(azimuth)
            B[5][i] = self.thruster_x[i] * sin_az + self.thruster_y[i] * cos_az
            # Yaw moment: x*sin(azimuth) - y*cos(azimuth)
            B[5][i] = self.thruster_x[i] * sin_az - self.thruster_y[i] * cos_az

    def allocate(self, fx_N: float, fy_N: float, fz_N: float,
                 mx_Nm: float, my_Nm: float, mz_Nm: float) -> dict:
        """Allocate thrust for desired generalized force."""
        tau = np.array([fx_N, fy_N, fz_N, mx_Nm, my_Nm, mz_Nm])

        # Check feasibility
        if not self.check_feasibility(fx_N, fy_N, fz_N):
            logger.warning("Underactuated or near limits")
            fy_N = 0.0  # Clamp sway
            tau[1] = 0.0

        # Compute thruster commands: u = B_pinv * tau
        u = self.B_pinv @ tau

        # Saturate
        u = np.clip(u, -np.array(self.max_thrust_n), np.array(self.max_thrust_n))

        # Convert to commands
        cmds = []
        for i in range(self.thruster_count):
            cmds.append({
                "thruster_id": i + 1,
                "thrust_percent": float(u[i] / self.max_thrust_n[i]),
                "azimuth_deg": 0.0,
                "enabled": True
            })

        return {
            "fx_N": fx_N,
            "fy_N": fy_N,
            "fz_N": fz_N,
            "mx_Nm": mx_Nm,
            "my_Nm": my_Nm,
            "mz_Nm": mz_Nm,
            "thrusters": cmds,
            "allocation_rank": self.allocation_rank,
            "feasible": abs(fy_N) <= 1.0
        }

    def check_feasibility(self, fx_N: float, fy_N: float, fz_N: float) -> bool:
        """Check if allocation is feasible."""
        total_thrust = abs(fx_N) + abs(fy_N) + abs(fz_N)
        max_total = sum(self.max_thrust_n) * 0.8
        if total_thrust > max_total:
            return False
        return True

    def get_rank(self) -> int:
        """Get allocation rank."""
        return self.allocation_rank

    def run_demo(self):
        """Run a simple allocation demo."""
        logger.info("Starting thruster allocation demo")

        # Demo 1: Forward surge only
        result = self.allocate(fx_N=50.0, fy_N=0.0, fz_N=0.0,
                               mx_Nm=0.0, my_Nm=0.0, mz_Nm=0.0)
        logger.info("Surge only: %s", result)

        # Demo 2: Surge + yaw
        result = self.allocate(fx_N=30.0, fy_N=0.0, fz_N=0.0,
                               mx_Nm=0.0, my_Nm=10.0, mz_Nm=5.0)
        logger.info("Surge + yaw: %s", result)

        # Demo 3: Vertical lift only
        result = self.allocate(fx_N=0.0, fy_N=0.0, fz_N=50.0,
                               mx_Nm=0.0, my_Nm=0.0, mz_Nm=0.0)
        logger.info("Vertical lift: %s", result)

        logger.info("Thruster allocation demo complete")


if __name__ == "__main__":
    allocator = ThrusterAllocator()
    allocator.run_demo()