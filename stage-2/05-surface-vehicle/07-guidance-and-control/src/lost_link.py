#!/usr/bin/env python3
"""
lost_link.py — Lost-Link Fail-Safe (HOLD / RETURN_HOME) (Python reference)
Proje 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems
Host-reference simulation only.
"""

import logging
import time

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [LOST_LINK] %(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)


class LostLinkManager:
    """Lost-link fail-safe manager (autonomous HOLD or RETURN_HOME)."""

    def __init__(self, vehicle_id: str = "USV-05"):
        self.vehicle_id = vehicle_id
        self.heartbeat_timeout_s = 30.0
        self.last_heartbeat_ts = time.time()
        self.lost_link_action = "RETURN_HOME"  # "HOLD" or "RETURN_HOME"
        self.rally_point = {"lat": 0.0, "lon": 0.0}
        self.max_duration_s = 300.0
        self.autonomous = True
        self.link_status = "ONLINE"
        self.fail_safe_active = False

    def update_heartbeat(self, timestamp: float = None):
        """Update heartbeat timestamp."""
        self.last_heartbeat_ts = timestamp or time.time()
        self.link_status = "ONLINE"
        self.fail_safe_active = False
        logger.debug("Heartbeat updated at %.1f", self.last_heartbeat_ts)

    def check_link_loss(self, current_time: float = None) -> bool:
        """Check if link loss timeout exceeded."""
        ct = current_time or time.time()
        elapsed = ct - self.last_heartbeat_ts

        if elapsed > self.heartbeat_timeout_s:
            if not self.fail_safe_active:
                self.link_status = "OFFLINE"
                self.fail_safe_active = True
                logger.warning("Link loss detected! Action: %s", self.lost_link_action)
                logger.info("Rally point: %s, Max duration: %.0f s",
                            self.rally_point, self.max_duration_s)
            return True
        return False

    def get_fail_safe_action(self) -> dict:
        """Get current fail-safe action."""
        return {
            "vehicle_id": self.vehicle_id,
            "action": self.lost_link_action,
            "rally_point": self.rally_point,
            "max_duration_s": self.max_duration_s,
            "autonomous": self.autonomous,
            "link_status": self.link_status,
            "fail_safe_active": self.fail_safe_active
        }

    def set_lost_link_action(self, action: str, rally_point: dict = None,
                             max_duration_s: float = None):
        """Configure lost-link action."""
        if action not in ("HOLD", "RETURN_HOME"):
            raise ValueError("Action must be 'HOLD' or 'RETURN_HOME'")
        self.lost_link_action = action
        if rally_point:
            self.rally_point = rally_point
        if max_duration_s:
            self.max_duration_s = max_duration_s
        logger.info("Lost-link action set: %s", action)

    def execute_fail_safe(self) -> dict:
        """Execute fail-safe action and return command."""
        if not self.fail_safe_active:
            return {"action": "NONE", "reason": "No fail-safe active"}

        if self.lost_link_action == "HOLD":
            return {
                "action": "HOLD",
                "position": "current",
                "reason": "Lost-link: HOLD at current position",
                "autonomous": self.autonomous
            }
        elif self.lost_link_action == "RETURN_HOME":
            return {
                "action": "RETURN_HOME",
                "rally_point": self.rally_point,
                "max_duration_s": self.max_duration_s,
                "reason": "Lost-link: RETURN_HOME to rally point",
                "autonomous": self.autonomous
            }

        return {"action": "NONE", "reason": "Unknown action"}

    def run_demo(self):
        """Run a simple lost-link demo."""
        logger.info("Starting lost-link demo")

        # Normal operation
        self.update_heartbeat()
        action = self.execute_fail_safe()
        logger.info("Normal: %s", action)

        # Simulate link loss
        logger.info("Simulating link loss (waiting %.0f s)...", self.heartbeat_timeout_s)
        # In real demo, we'd wait; here we just fast-forward the check
        self.last_heartbeat_ts = time.time() - self.heartbeat_timeout_s - 5
        self.check_link_loss()
        action = self.execute_fail_safe()
        logger.info("Fail-safe: %s", action)

        logger.info("Lost-link demo complete")


if __name__ == "__main__":
    llm = LostLinkManager()
    llm.set_lost_link_action("RETURN_HOME",
                             rally_point={"lat": 40.0, "lon": 30.0},
                             max_duration_s=300.0)
    llm.run_demo()