#!/usr/bin/env python3
"""
usv_link.py — Swarm-core Adapter for SURFACE_VEHICLE (Python)
Proje 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems
Host-reference simulation only.
"""

import json
import logging
import time
from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict

from swarm_core import LocalPoint

logging.basicConfig(level=logging.INFO, format="%(asctime)s [SWARM] %(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# Swarm-core schema version
SCHEMA_VERSION = "stage2.swarm.v1"

# Excluded body keys (weapon/effector/targeting structurally impossible)
EXCLUDED_BODY_KEYS = [
    "weapon",
    "effector",
    "warhead",
    "munition",
    "explosive",
    "incendiary",
    "pyrotechnic",
    "targeting",
    "engagement",
    "fire_control",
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
    "RELAY_NODE",
]


class MemberRole(Enum):
    SURFACE_VEHICLE = "SURFACE_VEHICLE"


class LinkStatus(Enum):
    ONLINE = "online"
    OFFLINE = "offline"
    DEGRADED = "degraded"


class UsvLink:
    """Swarm-core adapter for USV (SURFACE_VEHICLE role)."""

    def __init__(self, vehicle_id: str = "USV-05") -> None:
        self.vehicle_id = vehicle_id
        self.role = "SURFACE_VEHICLE"
        self.link_status = LinkStatus.ONLINE
        self.link_quality = 1.0
        self.heartbeat_interval_s = 1.0
        self.last_heartbeat_ts = time.time()
        self.link_loss_timeout_s = 30.0
        self.lost_link_action = "RETURN_HOME"  # or "HOLD"
        self.rally_point: dict[str, Any] | None = None  # (lat, lon)
        self.max_duration_s = 300.0
        self.autonomous = True

        # State
        self.position: dict[str, float] = {"lat": 0.0, "lon": 0.0}
        self.heading_deg = 0.0
        self.speed_mps = 0.0
        self.energy_pct = 100.0
        self.payload_available = 2  # cells
        self.active_task_id = None
        self.status = "IDLE"

        # Anti-replay
        self.sequence_counter = 0
        self.received_sequences: Dict[str, int] = {}

        logger.info("USV link initialized: %s (role: %s)", vehicle_id, self.role)

    def build_member_state(self) -> dict[str, Any]:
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
            "link_status": self.link_status.value,
        }

    def publish_member_state(self) -> dict[str, Any]:
        """Publish MEMBER_STATE (simulated)."""
        state = self.build_member_state()
        logger.debug("MEMBER_STATE: %s", json.dumps(state))
        return state

    def send_heartbeat(self) -> dict[str, Any]:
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

    def validate_task_directive(self, directive: dict[str, Any]) -> dict[str, Any]:
        """Validate TASK_DIRECTIVE against USV constraints."""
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

        # Check geofence, energy, draft, payload (simplified)
        result["accepted"] = True
        result["reason"] = "Validated"
        return result

    def send_payload_proposal(
        self,
        target: dict[str, Any],
        payload_count: int,
        site_verified: bool,
        interlocks: dict[str, Any],
    ) -> dict[str, Any]:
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
            "interlocks": interlocks,
        }
        logger.info("PAYLOAD_PROPOSAL sent: %s", proposal["proposal_id"])
        return proposal

    def send_lost_link_plan(
        self, action: str, rally_point: dict[str, Any], max_duration_s: float
    ) -> dict[str, Any]:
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
            "autonomous": self.autonomous,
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

    def run_loop(self, iterations: int = 10) -> None:
        """Run simulated link loop."""
        logger.info("Starting USV link loop (%d iterations)", iterations)
        for i in range(iterations):
            current_time = time.time()
            self.send_heartbeat()
            self.check_link_loss(current_time)
            time.sleep(0.1)
        logger.info("USV link loop complete")


PROJECT_ID = "stage-2/05-surface-vehicle"
MEMBER_ROLE = "SURFACE_VEHICLE"
MAX_DRAFT_M = 0.55  # draft with appendages (0.35 m hull + transducer pod)
SURFACE_Z_M = 0.0
RADIO_SPEED_MPS = 299792458.0  # speed of light; surface RF link propagation
LOST_LINK_ACTION = "RETURN_HOME"

PAYLOAD_INTERLOCKS: tuple[str, ...] = (
    "operator_approval",
    "site_surveyed",
    "draft_envelope",
    "inventory_cell",
    "mass_cg",
    "navigation_valid",
    "link_or_local_authority",
    "vehicle_health",
    "payload_door",
    "area_clear",
)


@dataclass(frozen=True)
class UsvSwarmLink:
    """Mapping helpers between the USV design and the shared swarm contract.

    The USV speaks the shared contract as ``SURFACE_VEHICLE``. Its surface
    radio latency is ``distance / c``; it never has release authority: the
    single payload gate on board is the only release path.
    """

    member_id: str = "USV-01"
    max_draft_m: float = MAX_DRAFT_M

    def draft_m(self, point: LocalPoint) -> float:
        """Draft below the surface for a LOCAL_NED point (z up)."""

        return max(0.0, SURFACE_Z_M - point.z_m)

    def radio_latency_s(self, range_m: float) -> float:
        if range_m < 0:
            raise ValueError("range must be non-negative")
        return range_m / RADIO_SPEED_MPS

    def validate_target(self, point: LocalPoint) -> str:
        if self.draft_m(point) > self.max_draft_m:
            return "EXCEEDS_DRAFT_LIMIT"
        return "OK"

    def lost_link_plan_body(self, rally: LocalPoint) -> dict[str, object]:
        return {
            "plan_id": f"LLP-{self.member_id}",
            "action": LOST_LINK_ACTION,
            "rally_point": rally.as_dict(),
            "max_duration_s": 600.0,
            "autonomous": True,
        }

    def state_body(
        self,
        *,
        position: LocalPoint,
        heading_deg: float,
        speed_mps: float,
        link_quality: float,
        energy_pct: float,
        active_task_id: str,
        payload_available: int,
        status: str,
    ) -> dict[str, object]:
        return {
            "role": MEMBER_ROLE,
            "position": position.as_dict(),
            "heading_deg": heading_deg % 360.0,
            "speed_mps": speed_mps,
            "link_quality": max(0.0, min(1.0, link_quality)),
            "energy_pct": max(0.0, min(100.0, energy_pct)),
            "active_task_id": active_task_id,
            "payload_available": payload_available,
            "status": status,
            "draft_m": round(self.draft_m(position), 3),
        }

    def payload_proposal_body(
        self,
        *,
        target: LocalPoint,
        interlocks: dict[str, bool],
        cells_available: int,
    ) -> dict[str, object]:
        if cells_available < 1:
            raise ValueError("no payload cells available")
        unknown = sorted(set(interlocks) - set(PAYLOAD_INTERLOCKS))
        if unknown:
            raise ValueError(f"unknown payload interlocks: {', '.join(unknown)}")
        full = {name: bool(interlocks.get(name, False)) for name in PAYLOAD_INTERLOCKS}
        return {
            "proposal_id": f"PROP-{self.member_id}-001",
            "target": target.as_dict(),
            "payload_count": 1,
            "site_verified": all(full.values()),
            "interlocks": full,
        }


def project_summary() -> dict[str, object]:
    return {
        "project": PROJECT_ID,
        "role": MEMBER_ROLE,
        "max_draft_m": MAX_DRAFT_M,
        "radio_speed_mps": RADIO_SPEED_MPS,
        "lost_link_action": LOST_LINK_ACTION,
        "release_authority": "NONE_LOCAL_SINGLE_GATE_ONLY",
    }


if __name__ == "__main__":
    link = UsvLink()
    link.run_loop(iterations=5)
