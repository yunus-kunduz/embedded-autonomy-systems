#!/usr/bin/env python3
"""
colregs.py — COLREGs 1972 Encounter (Python reference)
Proje 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems
Host-reference simulation only.
"""

import logging
import math

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [COLREGS] %(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)


class ColregsEncounter:
    """COLREGs encounter detection and decision (Rules 8, 13-17)."""

    def __init__(self, d_safe_m: float = 100.0, t_horizon_s: float = 300.0):
        self.d_safe = d_safe_m
        self.t_horizon = t_horizon_s

    def compute_dcpa_tcpa(self, pos_own, vel_own, pos_target, vel_target):
        """Compute DCPA and TCPA between own vessel and target.

        Args:
            pos_own: (x, y) own position (m, LOCAL_NED)
            vel_own: (vx, vy) own velocity (m/s)
            pos_target: (x, y) target position (m)
            vel_target: (vx, vy) target velocity (m/s)

        Returns:
            (dcpa, tcpa, cpa_pos) tuple
        """
        rx = pos_target[0] - pos_own[0]
        ry = pos_target[1] - pos_own[1]
        vrx = vel_target[0] - vel_own[0]
        vry = vel_target[1] - vel_own[1]

        vrel_sq = vrx**2 + vry**2
        if vrel_sq < 1e-6:
            # No relative motion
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

    def is_collision_risk(self, dcpa: float, tcpa: float) -> bool:
        """Check if collision risk exists per Rule 7."""
        return (dcpa < self.d_safe) and (0 < tcpa < self.t_horizon)

    def classify_encounter(self, own_heading_deg: float,
                           target_bearing_deg: float) -> str:
        """Classify encounter type per Rules 13-15.

        Returns: 'HEAD_ON', 'CROSSING', 'OVERTAKING', 'NONE'
        """
        # Relative bearing of target from own
        rel_bearing = (target_bearing_deg - own_heading_deg + 180) % 360 - 180

        # Rule 13: Overtaking (target within 22.5 deg abaft the beam, i.e., 135 deg sector)
        if abs(rel_bearing) > 135:
            return "OVERTAKING"

        # Rule 14: Head-on (relative bearing near 0, i.e., approaching head-on)
        if abs(rel_bearing) < 20:
            return "HEAD_ON"

        # Rule 15: Crossing
        return "CROSSING"

    def decide_action(self, encounter_type: str, own_role: str,
                      dcpa: float, tcpa: float) -> dict:
        """Decide COLREGs-compliant action per Rules 8, 16, 17.

        Args:
            encounter_type: 'HEAD_ON', 'CROSSING', 'OVERTAKING', 'NONE'
            own_role: 'GIVE_WAY' or 'STAND_ON'
            dcpa: Distance at CPA (m)
            tcpa: Time to CPA (s)

        Returns:
            dict with action details
        """
        action = {
            "action_type": "MAINTAIN",
            "course_change_deg": 0.0,
            "speed_change_percent": 0.0,
            "reason": ""
        }

        if not self.is_collision_risk(dcpa, tcpa):
            action["reason"] = "No collision risk"
            return action

        if encounter_type == "HEAD_ON":
            # Rule 14: Both alter to starboard
            action["action_type"] = "GIVE_WAY"
            action["course_change_deg"] = 15.0  # Starboard
            action["speed_change_percent"] = -10.0
            action["reason"] = "Rule 14: Head-on, alter to starboard"

        elif encounter_type == "CROSSING":
            if own_role == "GIVE_WAY":
                # Rule 15/16: Give-way vessel takes early action
                action["action_type"] = "GIVE_WAY"
                action["course_change_deg"] = -20.0  # Turn away (to port if target on starboard)
                action["speed_change_percent"] = -20.0
                action["reason"] = "Rule 15/16: Give-way, early and substantial action"
            else:
                # Rule 17: Stand-on maintains course/speed
                action["action_type"] = "STAND_ON"
                action["course_change_deg"] = 0.0
                action["speed_change_percent"] = 0.0
                action["reason"] = "Rule 17: Stand-on, maintain course and speed"

        elif encounter_type == "OVERTAKING":
            # Rule 13: Overtaking vessel gives way
            if own_role == "GIVE_WAY":
                action["action_type"] = "GIVE_WAY"
                action["course_change_deg"] = 20.0
                action["speed_change_percent"] = -10.0
                action["reason"] = "Rule 13: Overtaking, keep clear"
            else:
                action["action_type"] = "STAND_ON"
                action["reason"] = "Rule 13: Overtaken vessel, maintain course"

        else:
            action["reason"] = "Unknown encounter type"

        # Rule 8: Early and substantial action
        if action["action_type"] == "GIVE_WAY":
            action["reason"] += " (Rule 8: early and substantial)"

        logger.info("COLREGs decision: %s", action["reason"])
        return action

    def run_demo(self):
        """Run a simple COLREGs demo."""
        logger.info("Starting COLREGs demo")

        # Demo: Head-on encounter
        pos_own = (0.0, 0.0)
        vel_own = (2.0, 0.0)
        pos_target = (500.0, 0.0)
        vel_target = (-2.0, 0.0)

        dcpa, tcpa, cpa = self.compute_dcpa_tcpa(pos_own, vel_own, pos_target, vel_target)
        logger.info("Head-on: DCPA=%.1f m, TCPA=%.1f s", dcpa, tcpa)

        if self.is_collision_risk(dcpa, tcpa):
            encounter = self.classify_encounter(0.0, 180.0)
            action = self.decide_action(encounter, "GIVE_WAY", dcpa, tcpa)
            logger.info("Action: %s", action)

        logger.info("COLREGs demo complete")


if __name__ == "__main__":
    cr = ColregsEncounter()
    cr.run_demo()