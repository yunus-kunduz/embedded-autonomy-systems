"""Authenticated-link and anti-replay checks."""

from __future__ import annotations

import pytest

from swarm_core.auth import ReferenceSigner, ReferenceVerifier
from swarm_core.messages import SwarmMessage, make_message
from swarm_core.protocol import LinkSession, ProtocolError, decode_message, encode_message

SECRET = b"reference-secret"


def _message(message_id: str = "MSG-1", sequence: int = 1) -> SwarmMessage:
    return make_message(
        "BRAIN_HEARTBEAT",
        message_id=message_id,
        sequence=sequence,
        timestamp_s=5.0,
        sender_id="CS-01",
        recipient_id="SW-01",
        body={
            "position": {"frame": "LOCAL_NED", "x_m": 0.0, "y_m": 0.0, "z_m": 0.0},
            "heading_deg": 90.0,
            "authority_mode": "HITL",
            "swarm_mode": "COORDINATED",
            "members_expected": 2,
        },
    )


def test_sign_and_verify() -> None:
    signer = ReferenceSigner("key-1", SECRET)
    verifier = ReferenceVerifier({"key-1": SECRET})
    raw = encode_message(_message(), signer)
    message = decode_message(raw, verifier, now_s=5.0)
    assert message.sender_id == "CS-01"
    assert message.kind == "BRAIN_HEARTBEAT"


def test_tamper_rejected() -> None:
    signer = ReferenceSigner("key-1", SECRET)
    verifier = ReferenceVerifier({"key-1": SECRET})
    raw = encode_message(_message(), signer)
    tampered = raw.replace('"heading_deg":90.0', '"heading_deg":91.0')
    with pytest.raises(ProtocolError) as exc:
        decode_message(tampered, verifier, now_s=5.0)
    assert exc.value.reason == "AUTH_FAILED"


def test_unknown_key_rejected() -> None:
    signer = ReferenceSigner("key-1", SECRET)
    verifier = ReferenceVerifier({"key-2": SECRET})
    raw = encode_message(_message(), signer)
    with pytest.raises(ProtocolError):
        decode_message(raw, verifier, now_s=5.0)


def test_stale_rejected() -> None:
    signer = ReferenceSigner("key-1", SECRET)
    verifier = ReferenceVerifier({"key-1": SECRET})
    raw = encode_message(_message(), signer)
    with pytest.raises(ProtocolError) as exc:
        decode_message(raw, verifier, now_s=100.0)
    assert exc.value.reason == "STALE"


def test_replay_and_duplicate_rejected() -> None:
    signer = ReferenceSigner("key-1", SECRET)
    verifier = ReferenceVerifier({"key-1": SECRET})
    session = LinkSession(local_id="SW-01", remote_id="CS-01", signer=signer, verifier=verifier)
    sender = ReferenceSigner("key-1", SECRET)
    raw = encode_message(_message(), sender)  # type: ignore[arg-type]
    session.receive(raw, now_s=5.0)
    with pytest.raises(ProtocolError) as exc:
        session.receive(raw, now_s=5.0)
    assert exc.value.reason == "REPLAY"


def test_wrong_recipient_rejected() -> None:
    signer = ReferenceSigner("key-1", SECRET)
    verifier = ReferenceVerifier({"key-1": SECRET})
    session = LinkSession(local_id="SW-02", remote_id="CS-01", signer=signer, verifier=verifier)
    raw = encode_message(_message(), signer)
    with pytest.raises(ProtocolError) as exc:
        session.receive(raw, now_s=5.0)
    assert exc.value.reason == "WRONG_RECIPIENT"


def test_malformed_rejected() -> None:
    verifier = ReferenceVerifier({"key-1": SECRET})
    with pytest.raises(ProtocolError):
        decode_message("{not json", verifier, now_s=0.0)
