"""Versioned swarm message contract shared by Projects 01, 02 and 03."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from swarm_core.frames import LocalPoint

PROTOCOL_SCHEMA = "stage2.swarm.v1"

MESSAGE_KINDS: tuple[str, ...] = (
    "TASK_DIRECTIVE",
    "TASK_ACK",
    "MEMBER_STATE",
    "PAYLOAD_PROPOSAL",
    "PAYLOAD_DECISION",
    "LOST_LINK_PLAN",
    "BRAIN_HEARTBEAT",
)
MEMBER_ROLES: tuple[str, ...] = (
    "CREWED_BRAIN",
    "UNCREWED_AIRCRAFT",
    "GROUND_ROBOT",
    "UNDERWATER_VEHICLE",
    "SURFACE_VEHICLE",
    "RELAY_NODE",
)
TASK_KINDS: tuple[str, ...] = (
    "INSPECT",
    "MAP",
    "RELAY",
    "PAYLOAD_DROP",
    "HANDOFF",
    "RETURN_HOME",
    "SCREEN",
)
AUTHORITY_MODES: tuple[str, ...] = (
    "AUTONOMOUS",
    "HITL",
    "HOTL",
    "MANUAL",
    "CONTINGENCY",
)
LOST_LINK_ACTIONS: tuple[str, ...] = ("RETURN_HOME", "HOLD", "LAND", "SURFACE")
PAYLOAD_AUTHORITIES: tuple[str, ...] = ("CREW", "BRAIN_ADVISORY")

# The civil scope is enforced structurally: these keys may never appear in a
# swarm message body.
EXCLUDED_BODY_KEYS: tuple[str, ...] = (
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
)


def _finite(value: float, label: str) -> float:
    if not math.isfinite(value):
        raise ValueError(f"{label} must be finite")
    return float(value)


def _require(body: Mapping[str, Any], keys: tuple[str, ...], kind: str) -> None:
    missing = [key for key in keys if key not in body]
    if missing:
        raise ValueError(f"{kind} body missing keys: {', '.join(missing)}")


def _check_scope(body: Mapping[str, Any]) -> None:
    hits = sorted(set(body) & set(EXCLUDED_BODY_KEYS))
    if hits:
        raise ValueError(f"excluded civil-scope keys present: {', '.join(hits)}")


def _check_target(value: object) -> LocalPoint:
    if not isinstance(value, Mapping):
        raise TypeError("target must be a mapping")
    return LocalPoint.from_dict(dict(value))


def validate_body(kind: str, body: Mapping[str, Any]) -> None:
    """Validate a message body against the contract for its kind."""

    _check_scope(body)
    if kind == "TASK_DIRECTIVE":
        _require(
            body,
            (
                "task_id",
                "task_kind",
                "target",
                "radius_m",
                "payload_required",
                "crew_approved",
                "authority_mode",
                "expires_at_s",
                "priority",
            ),
            kind,
        )
        _check_target(body["target"])
        if body["task_kind"] not in TASK_KINDS:
            raise ValueError(f"unknown task kind {body['task_kind']!r}")
        if body["authority_mode"] not in AUTHORITY_MODES:
            raise ValueError(f"unknown authority mode {body['authority_mode']!r}")
        if float(body["radius_m"]) <= 0:
            raise ValueError("task radius must be positive")
        _finite(float(body["expires_at_s"]), "expires_at_s")
        if int(body["priority"]) < 1 or int(body["priority"]) > 5:
            raise ValueError("priority must be 1..5")
        if bool(body["payload_required"]) and not bool(body["crew_approved"]):
            raise ValueError("payload task requires crew approval before issue")
    elif kind == "TASK_ACK":
        _require(body, ("task_id", "accepted", "reason", "eta_s"), kind)
        _finite(float(body["eta_s"]), "eta_s")
    elif kind == "MEMBER_STATE":
        _require(
            body,
            (
                "role",
                "position",
                "heading_deg",
                "speed_mps",
                "link_quality",
                "energy_pct",
                "active_task_id",
                "payload_available",
                "status",
            ),
            kind,
        )
        _check_target(body["position"])
        if body["role"] not in MEMBER_ROLES:
            raise ValueError(f"unknown member role {body['role']!r}")
        if not 0.0 <= float(body["link_quality"]) <= 1.0:
            raise ValueError("link_quality must be 0..1")
        if not 0.0 <= float(body["energy_pct"]) <= 100.0:
            raise ValueError("energy_pct must be 0..100")
        if not 0.0 <= float(body["heading_deg"]) < 360.0:
            raise ValueError("heading_deg must be 0..360")
        if float(body["speed_mps"]) < 0:
            raise ValueError("speed must be non-negative")
        if int(body["payload_available"]) < 0:
            raise ValueError("payload count must be non-negative")
    elif kind == "PAYLOAD_PROPOSAL":
        _require(
            body, ("proposal_id", "target", "payload_count", "site_verified", "interlocks"), kind
        )
        _check_target(body["target"])
        if int(body["payload_count"]) < 1:
            raise ValueError("payload_count must be >= 1")
        if not isinstance(body["interlocks"], Mapping):
            raise ValueError("interlocks must be a mapping")
    elif kind == "PAYLOAD_DECISION":
        _require(body, ("proposal_id", "approved", "reason", "authority"), kind)
        if body["authority"] not in PAYLOAD_AUTHORITIES:
            raise ValueError(f"unknown payload authority {body['authority']!r}")
    elif kind == "LOST_LINK_PLAN":
        _require(body, ("plan_id", "action", "rally_point", "max_duration_s", "autonomous"), kind)
        if body["action"] not in LOST_LINK_ACTIONS:
            raise ValueError(f"unknown lost-link action {body['action']!r}")
        _check_target(body["rally_point"])
        _finite(float(body["max_duration_s"]), "max_duration_s")
    elif kind == "BRAIN_HEARTBEAT":
        _require(
            body,
            ("position", "heading_deg", "authority_mode", "swarm_mode", "members_expected"),
            kind,
        )
        _check_target(body["position"])
        if body["authority_mode"] not in AUTHORITY_MODES:
            raise ValueError(f"unknown authority mode {body['authority_mode']!r}")
        if int(body["members_expected"]) < 0:
            raise ValueError("members_expected must be non-negative")
    else:
        raise ValueError(f"unknown message kind {kind!r}")


@dataclass(frozen=True)
class SwarmMessage:
    """One immutable protocol message."""

    kind: str
    message_id: str
    sequence: int
    timestamp_s: float
    sender_id: str
    recipient_id: str
    body: Mapping[str, Any] = field(default_factory=dict)
    schema: str = PROTOCOL_SCHEMA

    def __post_init__(self) -> None:
        if self.schema != PROTOCOL_SCHEMA:
            raise ValueError(f"unsupported schema {self.schema!r}")
        if self.kind not in MESSAGE_KINDS:
            raise ValueError(f"unknown message kind {self.kind!r}")
        for label, value in (
            ("message_id", self.message_id),
            ("sender_id", self.sender_id),
            ("recipient_id", self.recipient_id),
        ):
            if not value:
                raise ValueError(f"{label} must be non-empty")
        if self.sequence < 0:
            raise ValueError("sequence must be non-negative")
        _finite(self.timestamp_s, "timestamp_s")
        if self.timestamp_s < 0:
            raise ValueError("timestamp_s must be non-negative")
        validate_body(self.kind, self.body)

    def as_dict(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "kind": self.kind,
            "message_id": self.message_id,
            "sequence": self.sequence,
            "timestamp_s": self.timestamp_s,
            "sender_id": self.sender_id,
            "recipient_id": self.recipient_id,
            "body": dict(self.body),
        }

    def summary(self) -> str:
        return f"{self.kind} {self.message_id} seq={self.sequence} {self.sender_id}->{self.recipient_id}"


def make_message(
    kind: str,
    *,
    message_id: str,
    sequence: int,
    timestamp_s: float,
    sender_id: str,
    recipient_id: str,
    body: Mapping[str, Any],
) -> SwarmMessage:
    """Create and validate a message in one call."""

    return SwarmMessage(
        kind=kind,
        message_id=message_id,
        sequence=sequence,
        timestamp_s=timestamp_s,
        sender_id=sender_id,
        recipient_id=recipient_id,
        body=body,
    )


def target_dict(point: LocalPoint) -> dict[str, float | str]:
    return point.as_dict()
