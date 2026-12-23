"""The coordination brain: Project 03's crewed swarm node role.

The brain is a civil coordination node. It proposes tasks and payload
delegation, records crew decisions and never releases a payload itself: the
single payload gate on the carrying platform remains the only release path.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from swarm_core.auth import ReferenceSigner, ReferenceVerifier
from swarm_core.frames import Geofence, LocalPoint, horizontal_distance
from swarm_core.messages import SwarmMessage
from swarm_core.protocol import LinkSession, ProtocolError


@dataclass
class MemberRecord:
    member_id: str
    role: str
    link: LinkSession
    last_state: dict[str, Any] | None = None
    last_seen_s: float = 0.0
    lost_link: bool = False
    lost_link_plan: dict[str, Any] | None = None


@dataclass
class TaskRecord:
    task_id: str
    member_id: str
    task_kind: str
    target: LocalPoint
    payload_required: bool
    crew_approved: bool
    status: str = "ISSUED"
    ack_reason: str = ""


@dataclass
class ProposalRecord:
    proposal_id: str
    member_id: str
    target: LocalPoint
    payload_count: int
    site_verified: bool
    interlocks: dict[str, bool]
    decision: str = "PENDING"
    reason: str = ""


class SwarmBrain:
    """Coordination node for a civil swarm of heterogeneous members."""

    def __init__(
        self,
        *,
        brain_id: str,
        fence: Geofence,
        signer: ReferenceSigner,
        verifier: ReferenceVerifier,
        heartbeat_timeout_s: float = 5.0,
    ) -> None:
        if not brain_id:
            raise ValueError("brain_id must be non-empty")
        self.brain_id = brain_id
        self.fence = fence
        self._signer = signer
        self._verifier = verifier
        self.heartbeat_timeout_s = heartbeat_timeout_s
        self._members: dict[str, MemberRecord] = {}
        self._tasks: dict[str, TaskRecord] = {}
        self._proposals: dict[str, ProposalRecord] = {}
        self._task_sequence = 0
        self._proposal_sequence = 0
        self.audit: list[dict[str, Any]] = []

    # -- audit ------------------------------------------------------------
    def _log(self, now_s: float, event: str, detail: str) -> None:
        self.audit.append({"t": round(now_s, 3), "event": event, "detail": detail})

    # -- membership -------------------------------------------------------
    def register_member(
        self,
        member_id: str,
        role: str,
        *,
        member_signer: ReferenceSigner,
        member_verifier: ReferenceVerifier,
    ) -> MemberRecord:
        if member_id in self._members:
            raise ValueError(f"member {member_id} already registered")
        link = LinkSession(
            local_id=self.brain_id,
            remote_id=member_id,
            signer=self._signer,
            verifier=member_verifier,
        )
        record = MemberRecord(member_id=member_id, role=role, link=link)
        self._members[member_id] = record
        self._log(0.0, "MEMBER_REGISTERED", f"{member_id} role={role}")
        return record

    def members(self) -> list[MemberRecord]:
        return [self._members[key] for key in sorted(self._members)]

    def task_status(self, task_id: str) -> str:
        return self._tasks[task_id].status if task_id in self._tasks else "UNKNOWN"

    def pending_proposals(self) -> list[ProposalRecord]:
        return [
            self._proposals[key]
            for key in sorted(self._proposals)
            if self._proposals[key].decision == "PENDING"
        ]

    def proposal(self, proposal_id: str) -> ProposalRecord:
        return self._proposals[proposal_id]

    # -- tasking ----------------------------------------------------------
    def issue_task(
        self,
        member_id: str,
        task_kind: str,
        target: LocalPoint,
        *,
        now_s: float,
        payload_required: bool = False,
        crew_approved: bool = False,
        authority_mode: str = "AUTONOMOUS",
        radius_m: float = 60.0,
        ttl_s: float = 180.0,
        priority: int = 3,
    ) -> tuple[TaskRecord, str]:
        member = self._members.get(member_id)
        if member is None:
            raise ValueError(f"unknown member {member_id}")
        if not self.fence.contains(target):
            raise ValueError("task target is outside the operating geofence")
        if payload_required and not crew_approved:
            raise ValueError("payload task requires crew approval before issue")
        self._task_sequence += 1
        task_id = f"TASK-{self._task_sequence:04d}"
        body = {
            "task_id": task_id,
            "task_kind": task_kind,
            "target": target.as_dict(),
            "radius_m": radius_m,
            "payload_required": payload_required,
            "crew_approved": crew_approved,
            "authority_mode": authority_mode,
            "expires_at_s": now_s + ttl_s,
            "priority": priority,
            "notes": "Civil task issued by the crewed coordination node.",
        }
        raw = member.link.send("TASK_DIRECTIVE", body, timestamp_s=now_s)
        record = TaskRecord(
            task_id=task_id,
            member_id=member_id,
            task_kind=task_kind,
            target=target,
            payload_required=payload_required,
            crew_approved=crew_approved,
        )
        self._tasks[task_id] = record
        self._log(now_s, "TASK_ISSUED", f"{task_id} {task_kind} -> {member_id}")
        return record, raw

    # -- inbound messages -------------------------------------------------
    def receive(self, member_id: str, raw: str, *, now_s: float) -> SwarmMessage:
        member = self._members.get(member_id)
        if member is None:
            raise ValueError(f"unknown member {member_id}")
        message = member.link.receive(raw, now_s=now_s)
        member.last_seen_s = now_s
        if member.lost_link:
            member.lost_link = False
            self._log(now_s, "LINK_RESTORED", member_id)
        if message.kind == "TASK_ACK":
            task = self._tasks.get(str(message.body["task_id"]))
            if task is not None:
                task.status = "ACKED" if bool(message.body["accepted"]) else "REJECTED"
                task.ack_reason = str(message.body["reason"])
        elif message.kind == "MEMBER_STATE":
            member.last_state = dict(message.body)
        elif message.kind == "PAYLOAD_PROPOSAL":
            proposal = ProposalRecord(
                proposal_id=str(message.body["proposal_id"]),
                member_id=member_id,
                target=LocalPoint.from_dict(dict(message.body["target"])),
                payload_count=int(message.body["payload_count"]),
                site_verified=bool(message.body["site_verified"]),
                interlocks={str(k): bool(v) for k, v in dict(message.body["interlocks"]).items()},
            )
            self._proposals[proposal.proposal_id] = proposal
            self._log(now_s, "PAYLOAD_PROPOSED", f"{proposal.proposal_id} by {member_id}")
        elif message.kind == "LOST_LINK_PLAN":
            member.lost_link_plan = dict(message.body)
            self._log(now_s, "LOST_LINK_PLAN", f"{member_id} {message.body['action']}")
        else:
            raise ProtocolError("UNEXPECTED_KIND", message.kind)
        return message

    # -- payload authority ------------------------------------------------
    def decide_payload(
        self, proposal_id: str, *, approved: bool, reason: str, now_s: float
    ) -> tuple[ProposalRecord, str]:
        proposal = self._proposals.get(proposal_id)
        if proposal is None:
            raise ValueError(f"unknown proposal {proposal_id}")
        if proposal.decision != "PENDING":
            raise ValueError(f"proposal {proposal_id} already decided")
        final_approved = approved
        final_reason = reason
        if final_approved:
            failed = sorted(key for key, value in proposal.interlocks.items() if not value)
            if failed:
                final_approved = False
                final_reason = "interlock failed: " + ", ".join(failed)
            elif not proposal.site_verified:
                final_approved = False
                final_reason = "site not verified"
        proposal.decision = "APPROVED" if final_approved else "DENIED"
        proposal.reason = final_reason
        member = self._members[proposal.member_id]
        raw = member.link.send(
            "PAYLOAD_DECISION",
            {
                "proposal_id": proposal_id,
                "approved": final_approved,
                "reason": final_reason,
                "authority": "CREW",
            },
            timestamp_s=now_s,
        )
        self._log(
            now_s,
            "PAYLOAD_DECISION",
            f"{proposal_id} {'APPROVED' if final_approved else 'DENIED'}: {final_reason}",
        )
        return proposal, raw

    # -- heartbeat and health --------------------------------------------
    def broadcast_heartbeat(
        self,
        *,
        now_s: float,
        position: LocalPoint,
        heading_deg: float,
        authority_mode: str,
        swarm_mode: str,
    ) -> dict[str, str]:
        sent: dict[str, str] = {}
        for member in self._members.values():
            sent[member.member_id] = member.link.send(
                "BRAIN_HEARTBEAT",
                {
                    "position": position.as_dict(),
                    "heading_deg": heading_deg,
                    "authority_mode": authority_mode,
                    "swarm_mode": swarm_mode,
                    "members_expected": len(self._members),
                },
                timestamp_s=now_s,
            )
        return sent

    def detect_lost_links(self, now_s: float) -> list[str]:
        lost: list[str] = []
        for member in self._members.values():
            if now_s - member.last_seen_s > self.heartbeat_timeout_s and not member.lost_link:
                member.lost_link = True
                lost.append(member.member_id)
                self._log(now_s, "LINK_LOST", member.member_id)
        return lost

    def separation_check(self, min_sep_m: float = 50.0) -> list[dict[str, Any]]:
        positioned = [
            (member.member_id, LocalPoint.from_dict(dict(member.last_state["position"])))
            for member in self._members.values()
            if member.last_state is not None
        ]
        findings: list[dict[str, Any]] = []
        for index, (first_id, first_pos) in enumerate(positioned):
            for second_id, second_pos in positioned[index + 1 :]:
                distance = horizontal_distance(first_pos, second_pos)
                if distance < min_sep_m:
                    findings.append(
                        {
                            "pair": f"{first_id}/{second_id}",
                            "distance_m": round(distance, 3),
                            "limit_m": min_sep_m,
                            "status": "CONFLICT",
                        }
                    )
        return findings

    # -- reporting --------------------------------------------------------
    def summary(self) -> dict[str, Any]:
        return {
            "brain_id": self.brain_id,
            "members": len(self._members),
            "member_ids": [member.member_id for member in self.members()],
            "roles": {member.member_id: member.role for member in self.members()},
            "tasks": len(self._tasks),
            "task_status": {
                task_id: record.status for task_id, record in sorted(self._tasks.items())
            },
            "payload_proposals": len(self._proposals),
            "payload_decisions": {
                proposal_id: record.decision
                for proposal_id, record in sorted(self._proposals.items())
            },
            "lost_links": [member.member_id for member in self.members() if member.lost_link],
            "audit_events": len(self.audit),
            "release_authority": "NONE_ADVISORY_ONLY_TO_CARRYING_PLATFORM_GATE",
            "external_evidence": "NONE",
        }
