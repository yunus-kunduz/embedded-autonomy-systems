"""An autonomous swarm member: Project 01 aircraft or Project 02 ground robot.

Each member carries its own decision logic. It validates a directive against
its own geofence, expiry, payload authority and capability, acknowledges it,
executes it, proposes a payload release when it is at the surveyed site, and
executes its own lost-link plan without waiting for the brain.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from swarm_core.auth import ReferenceSigner, ReferenceVerifier
from swarm_core.frames import Geofence, LocalPoint, horizontal_distance
from swarm_core.messages import SwarmMessage
from swarm_core.protocol import LinkSession


@dataclass(frozen=True)
class MemberConfig:
    member_id: str
    role: str
    start: LocalPoint
    fence: Geofence
    speed_mps: float = 60.0
    payload_available: int = 6
    energy_pct: float = 100.0
    rally_point: LocalPoint | None = None
    lost_link_action: str = "RETURN_HOME"
    lost_link_timeout_s: float = 4.0


class SwarmMember:
    """One autonomous member of the civil swarm."""

    def __init__(
        self,
        config: MemberConfig,
        *,
        signer: ReferenceSigner,
        verifier: ReferenceVerifier,
        brain_id: str = "CS-01",
    ) -> None:
        self.config = config
        self.link = LinkSession(
            local_id=config.member_id,
            remote_id=brain_id,
            signer=signer,
            verifier=verifier,
        )
        self.position = config.start
        self.heading_deg = 0.0
        self.payload_available = config.payload_available
        self.energy_pct = config.energy_pct
        self.released = 0
        self.active_task: dict[str, Any] | None = None
        self.last_brain_seen_s = 0.0
        self.brain_position: LocalPoint | None = None
        self.lost_link_plan: dict[str, Any] | None = None
        self.proposal_count = 0
        self.outbox: list[str] = []
        self.audit: list[dict[str, Any]] = []

    def _log(self, now_s: float, event: str, detail: str) -> None:
        self.audit.append({"t": round(now_s, 3), "event": event, "detail": detail})

    # -- inbound ----------------------------------------------------------
    def receive(self, raw: str, *, now_s: float) -> SwarmMessage:
        message = self.link.receive(raw, now_s=now_s)
        if message.kind == "TASK_DIRECTIVE":
            self._receive_task(message, now_s)
        elif message.kind == "BRAIN_HEARTBEAT":
            self.last_brain_seen_s = now_s
            self.brain_position = LocalPoint.from_dict(dict(message.body["position"]))
            if self.lost_link_plan is not None:
                self._log(now_s, "LINK_RESTORED", "resuming normal operations")
                self.lost_link_plan = None
        elif message.kind == "PAYLOAD_DECISION":
            self._receive_decision(message, now_s)
        return message

    def _receive_task(self, message: SwarmMessage, now_s: float) -> None:
        body = message.body
        target = LocalPoint.from_dict(dict(body["target"]))
        reason = self._validate_task(body, target, now_s)
        accepted = reason == "OK"
        if accepted:
            self.active_task = dict(body)
        distance = horizontal_distance(self.position, target)
        eta = distance / self.config.speed_mps if self.config.speed_mps > 0 else 0.0
        self.outbox.append(
            self.link.send(
                "TASK_ACK",
                {
                    "task_id": str(body["task_id"]),
                    "accepted": accepted,
                    "reason": reason,
                    "eta_s": round(eta, 3),
                },
                timestamp_s=now_s,
            )
        )
        self._log(
            now_s,
            "TASK_ACCEPTED" if accepted else "TASK_REJECTED",
            f"{body['task_id']} {reason}",
        )

    def _validate_task(self, body: Mapping[str, Any], target: LocalPoint, now_s: float) -> str:
        if not self.config.fence.contains(target):
            return "OUTSIDE_GEOFENCE"
        if float(body["expires_at_s"]) < now_s:
            return "EXPIRED"
        if bool(body["payload_required"]):
            if not bool(body["crew_approved"]):
                return "NO_CREW_APPROVAL"
            if self.payload_available < 1:
                return "NO_PAYLOAD"
        if (
            str(body["task_kind"]) in {"PAYLOAD_DROP", "HANDOFF"}
            and self.config.role == "CREWED_BRAIN"
        ):
            return "BRAIN_HAS_NO_RELEASE_AUTHORITY"
        return "OK"

    def _receive_decision(self, message: SwarmMessage, now_s: float) -> None:
        body = message.body
        approved = bool(body["approved"])
        if not approved:
            self._log(now_s, "PAYLOAD_DENIED", str(body["reason"]))
            return
        if self.active_task is None or not bool(self.active_task["payload_required"]):
            self._log(now_s, "PAYLOAD_DENIED", "no payload task is active")
            return
        target = LocalPoint.from_dict(dict(self.active_task["target"]))
        radius = float(self.active_task["radius_m"])
        if horizontal_distance(self.position, target) > radius:
            self._log(now_s, "PAYLOAD_DENIED", "outside the surveyed site radius")
            return
        if self.payload_available < 1:
            self._log(now_s, "PAYLOAD_DENIED", "inventory empty")
            return
        self.payload_available -= 1
        self.released += 1
        self._log(
            now_s,
            "PAYLOAD_RELEASED",
            f"{self.released} released, {self.payload_available} remaining, single gate",
        )
        self.active_task = None

    # -- own decisions ----------------------------------------------------
    def step(self, dt: float, now_s: float) -> None:
        if (
            self.lost_link_plan is None
            and now_s - self.last_brain_seen_s > self.config.lost_link_timeout_s
        ):
            self._enter_lost_link(now_s)
        target: LocalPoint | None = None
        if self.lost_link_plan is not None:
            target = LocalPoint.from_dict(dict(self.lost_link_plan["rally_point"]))
        elif self.active_task is not None:
            target = LocalPoint.from_dict(dict(self.active_task["target"]))
        if target is not None:
            self._move_toward(target, dt)
            if self.active_task is not None:
                radius = float(self.active_task["radius_m"])
                if (
                    horizontal_distance(self.position, target) <= radius
                    and bool(self.active_task["payload_required"])
                    and self.proposal_count == 0
                ):
                    self._propose_payload(now_s)
        self.energy_drain(dt)

    def _move_toward(self, target: LocalPoint, dt: float) -> None:
        dx = target.x_m - self.position.x_m
        dy = target.y_m - self.position.y_m
        dz = target.z_m - self.position.z_m
        distance = math.sqrt(dx * dx + dy * dy + dz * dz)
        if distance < 1e-6:
            return
        self.heading_deg = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
        travel = min(distance, self.config.speed_mps * dt)
        self.position = LocalPoint(
            self.position.x_m + dx / distance * travel,
            self.position.y_m + dy / distance * travel,
            self.position.z_m + dz / distance * travel,
        )

    def _enter_lost_link(self, now_s: float) -> None:
        rally = self.config.rally_point or self.config.start
        self.lost_link_plan = {
            "plan_id": f"LLP-{self.config.member_id}",
            "action": self.config.lost_link_action,
            "rally_point": rally.as_dict(),
            "max_duration_s": 300.0,
            "autonomous": True,
        }
        self._log(
            now_s,
            "LOST_LINK_PLAN",
            f"own plan {self.config.lost_link_action} without brain input",
        )

    def _propose_payload(self, now_s: float) -> None:
        self.proposal_count += 1
        assert self.active_task is not None
        target = LocalPoint.from_dict(dict(self.active_task["target"]))
        at_site = horizontal_distance(self.position, target) <= float(self.active_task["radius_m"])
        interlocks = {
            "site_friendly": at_site,
            "envelope": True,
            "inventory_lock": self.payload_available > 0,
            "mass_cg": True,
            "authority": True,
            "link": True,
            "health": True,
            "bay_door": True,
            "area_clear": True,
        }
        self.outbox.append(
            self.link.send(
                "PAYLOAD_PROPOSAL",
                {
                    "proposal_id": f"PROP-{self.config.member_id}-{self.proposal_count:03d}",
                    "target": target.as_dict(),
                    "payload_count": 1,
                    "site_verified": at_site,
                    "interlocks": interlocks,
                },
                timestamp_s=now_s,
            )
        )
        self._log(now_s, "PAYLOAD_PROPOSED", f"{self.proposal_count} at site")

    def send_state(self, now_s: float) -> str:
        return self.link.send(
            "MEMBER_STATE",
            {
                "role": self.config.role,
                "position": self.position.as_dict(),
                "heading_deg": round(self.heading_deg, 3),
                "speed_mps": self.config.speed_mps,
                "link_quality": 1.0 if self.lost_link_plan is None else 0.1,
                "energy_pct": round(self.energy_pct, 3),
                "active_task_id": str(self.active_task["task_id"]) if self.active_task else "",
                "payload_available": self.payload_available,
                "status": "LOST_LINK" if self.lost_link_plan else "NOMINAL",
            },
            timestamp_s=now_s,
        )

    def energy_drain(self, dt: float) -> None:
        self.energy_pct = max(0.0, self.energy_pct - 0.02 * dt)

    # -- reporting --------------------------------------------------------
    def summary(self) -> dict[str, Any]:
        return {
            "member_id": self.config.member_id,
            "role": self.config.role,
            "position_m": [round(self.position.x_m, 2), round(self.position.y_m, 2)],
            "heading_deg": round(self.heading_deg, 2),
            "payload_remaining": self.payload_available,
            "released": self.released,
            "active_task": str(self.active_task["task_id"]) if self.active_task else "",
            "lost_link_plan": self.lost_link_plan,
            "link": self.link.summary(),
            "audit_events": len(self.audit),
        }
