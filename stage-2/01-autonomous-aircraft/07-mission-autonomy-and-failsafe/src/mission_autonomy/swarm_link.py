"""Project 01 adapter: the uncrewed hybrid-VTOL aircraft as a swarm member.

Maps the project's mission-autonomy authority modes and fleet-sharing report
onto the shared Stage 2 swarm contract. The aircraft remains an autonomous
member: it validates its own directives and keeps its own lost-link plan.
"""

from __future__ import annotations

from dataclasses import dataclass

from swarm_core import LocalPoint, SwarmMessage

from mission_autonomy.models import FleetPeer, FleetReport

PROJECT_ID = "stage-2/01-autonomous-aircraft"
MEMBER_ROLE = "UNCREWED_AIRCRAFT"

# mission_autonomy authority -> swarm authority
AUTHORITY_TO_SWARM: dict[str, str] = {
    "HITL": "HITL",
    "HOTL": "HOTL",
    "MANUAL_TAKEOVER": "MANUAL",
    "INVALID": "CONTINGENCY",
}
SWARM_TO_AUTHORITY: dict[str, str] = {
    "HITL": "HITL",
    "HOTL": "HOTL",
    "AUTONOMOUS": "HOTL",
    "MANUAL": "MANUAL_TAKEOVER",
    "CONTINGENCY": "INVALID",
}


@dataclass(frozen=True)
class SwarmLinkMapping:
    """Deterministic mapping between Project 01 models and swarm-core."""

    member_id: str
    role: str = MEMBER_ROLE

    def to_swarm_authority(self, mission_mode: str) -> str:
        if mission_mode not in AUTHORITY_TO_SWARM:
            raise ValueError(f"unknown mission authority mode {mission_mode!r}")
        return AUTHORITY_TO_SWARM[mission_mode]

    def to_mission_authority(self, swarm_mode: str) -> str:
        if swarm_mode not in SWARM_TO_AUTHORITY:
            raise ValueError(f"unknown swarm authority mode {swarm_mode!r}")
        return SWARM_TO_AUTHORITY[swarm_mode]

    def brain_peer(self, heartbeat: SwarmMessage) -> FleetPeer:
        """Convert a brain heartbeat into the project's fleet-sharing view."""

        if heartbeat.kind != "BRAIN_HEARTBEAT":
            raise ValueError(f"expected BRAIN_HEARTBEAT, got {heartbeat.kind}")
        body = heartbeat.body
        return FleetPeer(
            peer_id=heartbeat.sender_id,
            mission_kind="CREWED_COORDINATION",
            link_valid=True,
            task_status=str(body["swarm_mode"]),
            shared_task_id=str(body["authority_mode"]),
        )

    def peer_from_state(self, state_message: SwarmMessage) -> FleetPeer:
        """Convert a peer member state into the project's fleet-sharing view."""

        if state_message.kind != "MEMBER_STATE":
            raise ValueError(f"expected MEMBER_STATE, got {state_message.kind}")
        body = state_message.body
        return FleetPeer(
            peer_id=state_message.sender_id,
            mission_kind=str(body["role"]),
            link_valid=float(body["link_quality"]) >= 0.5,
            task_status=str(body["status"]),
            shared_task_id=str(body["active_task_id"]),
        )

    def fleet_report(self, messages: list[SwarmMessage], timestamp_s: float) -> FleetReport:
        peers = tuple(
            self.brain_peer(message)
            if message.kind == "BRAIN_HEARTBEAT"
            else self.peer_from_state(message)
            for message in messages
        )
        return FleetReport(peers=peers, source_valid=True, timestamp_s=timestamp_s)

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
            "role": self.role,
            "position": position.as_dict(),
            "heading_deg": heading_deg % 360.0,
            "speed_mps": speed_mps,
            "link_quality": max(0.0, min(1.0, link_quality)),
            "energy_pct": max(0.0, min(100.0, energy_pct)),
            "active_task_id": active_task_id,
            "payload_available": payload_available,
            "status": status,
        }
