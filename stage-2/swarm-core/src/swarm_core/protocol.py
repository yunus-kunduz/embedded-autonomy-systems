"""Wire encoding, reference authentication and anti-replay for the swarm."""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from swarm_core.auth import AuthTag, ReferenceSigner, ReferenceVerifier
from swarm_core.messages import PROTOCOL_SCHEMA, SwarmMessage, make_message

DEFAULT_MAX_AGE_S = 30.0


class ProtocolError(ValueError):
    """A message was rejected by the protocol layer."""

    def __init__(self, reason: str, detail: str = "") -> None:
        super().__init__(f"{reason}: {detail}" if detail else reason)
        self.reason = reason
        self.detail = detail


def canonical_bytes(document: Mapping[str, Any]) -> bytes:
    return json.dumps(document, sort_keys=True, separators=(",", ":")).encode("utf-8")


@dataclass(frozen=True)
class Envelope:
    """Wire envelope: one message plus its reference tag."""

    message: SwarmMessage
    auth: AuthTag

    def as_dict(self) -> dict[str, Any]:
        return {"message": self.message.as_dict(), "auth": self.auth.as_dict()}


def encode_message(message: SwarmMessage, signer: ReferenceSigner) -> str:
    """Serialize and sign one message; returns a JSON string."""

    payload = canonical_bytes(message.as_dict())
    envelope = Envelope(message=message, auth=signer.sign(payload))
    return json.dumps(envelope.as_dict(), sort_keys=True, separators=(",", ":"))


def decode_message(
    raw: str,
    verifier: ReferenceVerifier,
    *,
    now_s: float,
    max_age_s: float = DEFAULT_MAX_AGE_S,
) -> SwarmMessage:
    """Verify and parse one wire message."""

    try:
        data: object = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ProtocolError("MALFORMED", str(exc)) from exc
    if not isinstance(data, dict):
        raise ProtocolError("MALFORMED", "envelope is not an object")
    message_data = data.get("message")
    auth_data = data.get("auth")
    if not isinstance(message_data, dict) or not isinstance(auth_data, dict):
        raise ProtocolError("MALFORMED", "message/auth missing")
    if message_data.get("schema") != PROTOCOL_SCHEMA:
        raise ProtocolError("SCHEMA_MISMATCH", str(message_data.get("schema")))
    try:
        message = make_message(
            str(message_data["kind"]),
            message_id=str(message_data["message_id"]),
            sequence=int(message_data["sequence"]),
            timestamp_s=float(message_data["timestamp_s"]),
            sender_id=str(message_data["sender_id"]),
            recipient_id=str(message_data["recipient_id"]),
            body=dict(message_data["body"]),
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise ProtocolError("MALFORMED", str(exc)) from exc
    tag = AuthTag.from_dict(auth_data)
    if not verifier.verify(canonical_bytes(message.as_dict()), tag):
        raise ProtocolError("AUTH_FAILED", f"key {tag.key_id}")
    age = now_s - message.timestamp_s
    if age > max_age_s:
        raise ProtocolError("STALE", f"age {age:.1f} s")
    if age < -max_age_s:
        raise ProtocolError("FUTURE", f"age {age:.1f} s")
    return message


@dataclass
class LinkSession:
    """One authenticated bidirectional link endpoint with anti-replay."""

    local_id: str
    remote_id: str
    signer: ReferenceSigner
    verifier: ReferenceVerifier
    max_age_s: float = DEFAULT_MAX_AGE_S
    _out_sequence: int = 0
    _in_sequence: dict[str, int] = field(default_factory=dict)
    _seen_ids: set[str] = field(default_factory=set)
    accepted: int = 0
    rejected: int = 0
    rejections: list[str] = field(default_factory=list)

    def send(self, kind: str, body: Mapping[str, Any], *, timestamp_s: float) -> str:
        self._out_sequence += 1
        message = make_message(
            kind,
            message_id=f"{self.local_id}-MSG-{self._out_sequence:06d}",
            sequence=self._out_sequence,
            timestamp_s=timestamp_s,
            sender_id=self.local_id,
            recipient_id=self.remote_id,
            body=body,
        )
        return encode_message(message, self.signer)

    def receive(self, raw: str, *, now_s: float) -> SwarmMessage:
        try:
            message = decode_message(raw, self.verifier, now_s=now_s, max_age_s=self.max_age_s)
        except ProtocolError as exc:
            self.rejected += 1
            self.rejections.append(exc.reason)
            raise
        if message.recipient_id != self.local_id:
            self.rejected += 1
            self.rejections.append("WRONG_RECIPIENT")
            raise ProtocolError("WRONG_RECIPIENT", message.recipient_id)
        last = self._in_sequence.get(message.sender_id, -1)
        if message.sequence <= last:
            self.rejected += 1
            self.rejections.append("REPLAY")
            raise ProtocolError("REPLAY", f"sequence {message.sequence} <= {last}")
        if message.message_id in self._seen_ids:
            self.rejected += 1
            self.rejections.append("DUPLICATE")
            raise ProtocolError("DUPLICATE", message.message_id)
        self._in_sequence[message.sender_id] = message.sequence
        self._seen_ids.add(message.message_id)
        self.accepted += 1
        return message

    def summary(self) -> dict[str, Any]:
        return {
            "local_id": self.local_id,
            "remote_id": self.remote_id,
            "sent": self._out_sequence,
            "accepted": self.accepted,
            "rejected": self.rejected,
            "rejections": sorted(set(self.rejections)),
            "crypto_validation": False,
        }
