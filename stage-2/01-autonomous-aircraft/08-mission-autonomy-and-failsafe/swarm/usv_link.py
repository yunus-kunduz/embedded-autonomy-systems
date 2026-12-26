#!/usr/bin/env python3
"""
usv_link.py — Swarm-core Adapter for UNCREWED_AIRCRAFT (Python)
Proje 01 — Autonomous Hybrid VTOL Aircraft, Stage 2 Embedded Autonomy Systems
Host-reference simulation only.
"""

import logging
import time
import json
from enum import Enum
from typing import Dict, Optional, List

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [SWARM] %(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)

# Swarm-core schema version
SCHEMA_VERSION = "stage2.swarm.v1"

# Excluded body keys (weapon/effector/targeting structurally impossible)
EXCLUDED_BODY_KEYS = [
    "weapon", "effector", "warhead", "munition", "explosive",
    "incendiary", "pyrotechnic", "targeting", "engagement", "fire_control"
]

# Payload authorities
PAYLOAD_AUTHORITIES = {"CREW", "BRAIN_ADVISORY"}

# Member roles
MEMBER_ROLES = [
    "CREWED_BRAIN",
    "UNCREWED_AIRCRAFT",
    "GROUND_ROBOT",
    "UNDERWATER_VEHICLE",
    "SURFACE_VEHICLE",
    "RELAY_NODE"
]


class MemberRole(Enum):
    UNCREWED_AIRCRAFT = "UNCREWED_AIRCRAFT"


class LinkStatus(Enum):
    ONLINE = "online"
    OFFLINE = "offline"
    DEGRADED = "degraded"


class UavLink:
    """Swarm-core adapter for UNCREWED_AIRCRAFT."""

    def __init__(self, vehicle_id: str = "UAV-01"):
        self.vehicle_id = vehicle_id
        self.role = "UNCREWED_AIRCRAFT"
        self.link_status = LinkStatus.ONLINE
        self.link_quality = 1.0
        self.heartbeat_interval_s = 1.0
        self.last_heartbeat_ts = time.time()
        self.link_loss_timeout_s = 30.0
        self.lost_link_action = "RETURN_HOME"  # or "HOLD"
        self.rally_point = None  # (lat, lon)
        self.max_duration_s = 300.0
        self.autonomous = True

        # State
        self.position = {"lat": 0.0, "lon": 0.0}
        self.heading_deg = 0.0
        self.speed_mps = 0.0
        self.energy_pct = 100.0
        self.payload_available = 2  # cells
        self.active_task_id = None
        self.status = "IDLE"

        # Anti-replay
        self.sequence_counter = 0
        self.received_sequences: Dict[str, int] = {}

        logger.info("UAV link initialized: %s (role: %s)", vehicle_id, self.role)

    def build_member_state(self) -> dict:
        """Build MEMBER_STATE message."""
        self.sequence_counter += 1
        return {
            "schema": SCHEMA_VERSION,
            "msg_type": "MEMBER_STATE",
            "vehicle_id": self.vehicle_id,
            "role": self.role,
            "sequence": self.sequence_counter,
            "timestamp_s": time.time(),
            "position": self.position,
            "heading_deg": self.heading_deg,
            "speed_mps": self.speed_mps,
            "link_quality": self.link_quality,
            "energy_pct": self.energy_pct,
            "active_task_id": self.active_task_id,
            "payload_available": self.payload_available,
            "status": self.status,
            "link_status": self.link_status.value
        }

    def publish_member_state(self) -> dict:
        """Publish MEMBER_STATE (simulated)."""
        state = self.build_member_state()
        logger.debug("MEMBER_STATE: %s", json.dumps(state))
        return state

    def send_heartbeat(self):
        """Send heartbeat (simulated)."""
        self.last_heartbeat_ts = time.time()
        self.link_status = LinkStatus.ONLINE
        self.link_quality = 1.0
        return self.publish_member_state()

    def check_link_loss(self, current_time: float) -> bool:
        """Check if link loss timeout exceeded."""
        if (current_time - self.last_heartbeat_ts) > self.link_loss_timeout_s:
            self.link_status = LinkStatus.OFFLINE
            self.link_quality = 0.0
            logger.warning("Link loss detected! Action: %s", self.lost_link_action)
            return True
        return False

    def validate_task_directive(self, directive: dict) -> dict:
        """Validate TASK_DIRECTIVE against UAV constraints."""
        result = {"accepted": False, "reason": "", "directive_id": directive.get("directive_id")}

        # Check excluded keys
        body = directive.get("body", {})
        for key in EXCLUDED_BODY_KEYS:
            if key in body:
                result["reason"] = f"Excluded key: {key}"
                logger.warning("Directive rejected: %s", result["reason"])
                return result

        # Check crew_approved for payload tasks
        if body.get("payload_required") and not body.get("crew_approved", False):
            result["reason"] = "Payload requires crew_approved=true"
            logger.warning("Directive rejected: %s", result["reason"])
            return result

        # Check expiry
        if directive.get("expires_at_s") and directive["expires_at_s"] < time.time():
            result["reason"] = "Directive expired"
            logger.warning("Directive rejected: %s", result["reason"])
            return result

        # Check geofence, energy, draft/grounding limit, payload (simplified)
        result["accepted"] = True
        result["reason"] = "Validated"
        return result

    def send_payload_proposal(self, target: dict, payload_count: int,
                              site_verified: bool, interlocks: dict) -> dict:
        """Send PAYLOAD_PROPOSAL."""
        self.sequence_counter += 1
        proposal = {
            "schema": SCHEMA_VERSION,
            "msg_type": "PAYLOAD_PROPOSAL",
            "vehicle_id": self.vehicle_id,
            "role": self.role,
            "sequence": self.sequence_counter,
            "timestamp_s": time.time(),
            "proposal_id": f"prop_{self.sequence_counter}",
            "target": target,
            "payload_count": payload_count,
            "site_verified": site_verified,
            "interlocks": interlocks
        }
        logger.info("PAYLOAD_PROPOSAL sent: %s", proposal["proposal_id"])
        return proposal

    def send_lost_link_plan(self, action: str, rally_point: dict,
                            max_duration_s: float) -> dict:
        """Send LOST_LINK_PLAN."""
        self.sequence_counter += 1
        plan = {
            "schema": SCHEMA_VERSION,
            "msg_type": "LOST_LINK_PLAN",
            "vehicle_id": self.vehicle_id,
            "role": self.role,
            "sequence": self.sequence_counter,
            "timestamp_s": time.time(),
            "plan_id": f"plan_{self.sequence_counter}",
            "action": action,  # RETURN_HOME or HOLD
            "rally_point": rally_point,
            "max_duration_s": max_duration_s,
            "autonomous": self.autonomous
        }
        logger.info("LOST_LINK_PLAN sent: %s (%s)", plan["plan_id"], action)
        return plan

    def check_anti_replay(self, sender_id: str, sequence: int) -> bool:
        """Check anti-replay: sequence per sender."""
        last_seq = self.received_sequences.get(sender_id, 0)
        if sequence <= last_seq:
            logger.warning("Anti-replay: duplicate/replay from %s seq %d", sender_id, sequence)
            return False
        self.received_sequences[sender_id] = sequence
        return True

    def run_loop(self, iterations: int = 10):
        """Run simulated link loop."""
        logger.info("Starting UAV link loop (%d iterations)", iterations)
        for i in range(iterations):
            current_time = time.time()
            self.send_heartbeat()
            self.check_link_loss(current_time)
            time.sleep(0.1)
        logger.info("UAV link loop complete")


if __name__ == "__main__":
    link = UavLink()
    link.run_loop(iterations=5)