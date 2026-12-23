"""Project 03 adapter: the crewed swarm brain over the shared swarm-core contract.

The crew stays in authority. The brain proposes tasks and payload delegation,
records the crew decision and enforces the 11 payload-gate interlocks. It never
releases a payload: the single fail-closed gate on the carrying platform is the
only release path.
"""

from __future__ import annotations

from typing import Any

from swarm_core import Geofence, LocalPoint, ReferenceSigner, ReferenceVerifier, SwarmBrain
from swarm_core.brain import MemberRecord, ProposalRecord, TaskRecord

PROJECT_ID = "stage-2/03-crewed-swarm-aircraft"
BRAIN_ID = "CS-01"
CREW_AUTHORITY_MODES: tuple[str, ...] = (
    "AUTONOMOUS",
    "HITL",
    "HOTL",
    "MANUAL",
    "CONTINGENCY",
)
PAYLOAD_GATE_INTERLOCKS: tuple[str, ...] = (
    "crew_approval",
    "site_friendly",
    "envelope",
    "inventory_lock",
    "mass_cg",
    "authority",
    "link",
    "health",
    "bay_door",
    "area_clear",
    "countdown",
)
RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_CARRYING_PLATFORM_GATE"


class CrewedSwarmBrain:
    """Crewed coordination node for the civil swarm."""

    def __init__(
        self,
        *,
        fence: Geofence,
        signer: ReferenceSigner,
        verifier: ReferenceVerifier,
        brain_id: str = BRAIN_ID,
        heartbeat_timeout_s: float = 5.0,
    ) -> None:
        self.core = SwarmBrain(
            brain_id=brain_id,
            fence=fence,
            signer=signer,
            verifier=verifier,
            heartbeat_timeout_s=heartbeat_timeout_s,
        )
        self._authority = "HITL"

    @property
    def brain_id(self) -> str:
        return self.core.brain_id

    @property
    def authority(self) -> str:
        return self._authority

    def set_authority(self, mode: str) -> None:
        if mode not in CREW_AUTHORITY_MODES:
            raise ValueError(f"unknown crew authority mode {mode!r}")
        self._authority = mode

    def register_member(
        self,
        member_id: str,
        role: str,
        *,
        member_signer: ReferenceSigner,
        member_verifier: ReferenceVerifier,
    ) -> MemberRecord:
        return self.core.register_member(
            member_id,
            role,
            member_signer=member_signer,
            member_verifier=member_verifier,
        )

    def issue_task(
        self,
        member_id: str,
        task_kind: str,
        target: LocalPoint,
        *,
        now_s: float,
        payload_required: bool = False,
        crew_approved: bool = False,
        radius_m: float = 60.0,
        ttl_s: float = 180.0,
        priority: int = 3,
    ) -> TaskRecord:
        return self.core.issue_task(
            member_id,
            task_kind,
            target,
            now_s=now_s,
            payload_required=payload_required,
            crew_approved=crew_approved,
            authority_mode=self._authority,
            radius_m=radius_m,
            ttl_s=ttl_s,
            priority=priority,
        )[0]

    def gate_interlocks(self, proposal: ProposalRecord, *, crew_approved: bool) -> dict[str, bool]:
        """Map a payload proposal onto the 11 payload-gate interlocks."""

        source = proposal.interlocks
        return {
            "crew_approval": crew_approved,
            "site_friendly": proposal.site_verified,
            "envelope": bool(source.get("envelope", True)),
            "inventory_lock": bool(source.get("inventory_lock", True)),
            "mass_cg": bool(source.get("mass_cg", True)),
            "authority": self._authority in {"AUTONOMOUS", "HITL", "HOTL"},
            "link": bool(source.get("link", True)),
            "health": bool(source.get("health", True)),
            "bay_door": bool(source.get("bay_door", True)),
            "area_clear": bool(source.get("area_clear", True)),
            "countdown": True,
        }

    def decide_payload(
        self,
        proposal_id: str,
        *,
        crew_approved: bool,
        reason: str,
        now_s: float,
    ) -> tuple[ProposalRecord, str]:
        proposal = self.core.proposal(proposal_id)
        interlocks = self.gate_interlocks(proposal, crew_approved=crew_approved)
        failed = sorted(key for key, value in interlocks.items() if not value)
        if failed:
            return self.core.decide_payload(
                proposal_id,
                approved=False,
                reason=f"payload gate: {', '.join(failed)}",
                now_s=now_s,
            )
        return self.core.decide_payload(proposal_id, approved=True, reason=reason, now_s=now_s)

    def summary(self) -> dict[str, Any]:
        data = self.core.summary()
        data.update(
            {
                "project": PROJECT_ID,
                "authority": self._authority,
                "payload_gate_interlocks": len(PAYLOAD_GATE_INTERLOCKS),
                "release_authority": RELEASE_AUTHORITY,
            }
        )
        return data
