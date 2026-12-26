#!/usr/bin/env python3
"""
colregs_equivalent.py — Flight Rules / Right-of-Way (Python reference)
Proje 01 — Autonomous Hybrid VTOL Aircraft, Stage 2 Embedded Autonomy Systems
Host-reference simulation only.

Adapted from COLREGs 1972 for aviation (right-of-way rules for aircraft).
"""

import logging
import math

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [FLIGHT_RULES] %(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)


class FlightRules:
    """Right-of-way rules for aircraft (analogous to COLREGs)."""

    def __init__(self, min_separation_m: float = 500.0, horizon_s: float = 300.0):
        self.min_separation = min_separation_m
        self.horizon = horizon_s

    def compute_cpa_tcpa(self, pos_own, vel_own, pos_target, vel_target):
        """Compute DCPA and TCPA between own aircraft and target."""
        rx = pos_target[0] - pos_own[0]
        ry = pos_target[1] - pos_own[1]
        vrx = vel_target[0] - vel_own[0]
        vry = vel_target[1] - vel_own[1]

        vrel_sq = vrx**2 + vry**2
        if vrel_sq < 1e-6:
            dcpa = math.sqrt(rx**2 + ry**2)
            tcpa = float('inf')
            cpa_pos = (rx, ry)
        else:
            tcpa = -(rx * vrx + ry * vry) / vrel_sq
            cpa_x = rx + vrx * tcpa
            cpa_y = ry + vry * tcpa
            dcpa = math.sqrt(cpa_x**2 + cpa_y**2)
            cpa_pos = (cpa_x, cpa_y)

        return dcpa, tcpa, cpa_pos

    def is_conflict_risk(self, dcpa: float, tcpa: float) -> bool:
        """Check if conflict risk exists."""
        return (dcpa < self.min_separation) and (0 < tcpa < self.horizon)

    def classify_encounter(self, own_heading_deg: float,
                           target_bearing_deg: float) -> str:
        """Classify encounter type."""
        rel_bearing = (target_bearing_deg - own_heading_deg + 180) % 360 - 180

        # Head-on (relative bearing near 0)
        if abs(rel_bearing) < 20:
            return "HEAD_ON"

        # Overtaking (target within sector behind)
        if abs(rel_bearing) > 135:
            return "OVERTAKING"

        # Crossing
        return "CROSSING"

    def decide_action(self, encounter_type: str, own_role: str,
                      dcpa: float, tcpa: float) -> dict:
        """Decide right-of-way action."""
        action = {
            "action_type": "MAINTAIN",
            "course_change_deg": 0.0,
            "altitude_change_m": 0.0,
            "speed_change_percent": 0.0,
            "reason": ""
        }

        if not self.is_conflict_risk(dcpa, tcpa):
            action["reason"] = "No conflict risk"
            return action

        if encounter_type == "HEAD_ON":
            # Both alter to right
            action["action_type"] = "GIVE_WAY"
            action["course_change_deg"] = 15.0
            action["altitude_change_m"] = -50.0
            action["reason"] = "Head-on: both alter to right"

        elif encounter_type == "CROSSING":
            if own_role == "GIVE_WAY":
                action["action_type"] = "GIVE_WAY"
                action["course_change_deg"] = -20.0
                action["altitude_change_m"] = -100.0
                action["speed_change_percent"] = -20.0
                action["reason"] = "Crossing: give-way aircraft alters course"
            else:
                action["action_type"] = "MAINTAIN"
                action["reason"] = "Crossing: maintain course and altitude"

        elif encounter_type == "OVERTAKING":
            if own_role == "GIVE_WAY":
                action["action_type"] = "GIVE_WAY"
                action["course_change_deg"] = 20.0
                action["reason"] = "Overtaking aircraft gives way"
            else:
                action["action_type"] = "MAINTAIN"
                action["reason"] = "Overtaken aircraft maintains course"

        return action

    def run_demo(self):
        """Run a simple demo."""
        logger.info("Starting flight rules demo")

        # Demo: Head-on encounter
        pos_own = (0.0, 0.0)
        vel_own = (15.0, 0.0)
        pos_target = (1000.0, 0.0)
        vel_target = (-15.0, 0.0)

        dcpa, tcpa, cpa = self.compute_cpa_tcpa(pos_own, vel_own, pos_target, vel_target)
        logger.info("Head-on: DCPA=%.1f m, TCPA=%.1f s", dcpa, tcpa)

        if self.is_conflict_risk(dcpa, tcpa):
            encounter = self.classify_encounter(0.0, 180.0)
            action = self.decide_action(encounter, "GIVE_WAY", dcpa, tcpa)
            logger.info("Action: %s", action)

        logger.info("Flight rules demo complete")


if __name__ == "__main__":
    fr = FlightRules()
    fr.run_demo()