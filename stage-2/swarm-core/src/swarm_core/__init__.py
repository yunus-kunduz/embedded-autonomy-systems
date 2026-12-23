"""Shared civil swarm interoperability core for the Stage 2 projects.

The package defines one versioned message contract, one local navigation frame,
a reference authenticated link, a deterministic task allocator, and a brain/
member pair that Project 03 (crew coordination node), Project 01 (uncrewed
aircraft) and Project 02 (ground marker robot) can all speak.

Honesty boundary: host-reference software only. The link authentication is a
reference HMAC-SHA256 stand-in, not validated cryptography. No hardware, HIL,
bench, flight or certification evidence is claimed.
"""

from __future__ import annotations

from swarm_core.allocator import Allocation, allocate_task, propose_payload_member
from swarm_core.auth import ReferenceSigner, ReferenceVerifier
from swarm_core.brain import SwarmBrain
from swarm_core.frames import Geofence, GeoOrigin, GeoPoint, LocalPoint, geo_to_local, local_to_geo
from swarm_core.member import SwarmMember
from swarm_core.messages import (
    AUTHORITY_MODES,
    LOST_LINK_ACTIONS,
    MEMBER_ROLES,
    MESSAGE_KINDS,
    PROTOCOL_SCHEMA,
    TASK_KINDS,
    SwarmMessage,
    make_message,
)
from swarm_core.protocol import (
    LinkSession,
    ProtocolError,
    decode_message,
    encode_message,
)

__all__ = [
    "AUTHORITY_MODES",
    "LOST_LINK_ACTIONS",
    "MEMBER_ROLES",
    "MESSAGE_KINDS",
    "PROTOCOL_SCHEMA",
    "TASK_KINDS",
    "Allocation",
    "GeoOrigin",
    "GeoPoint",
    "Geofence",
    "LinkSession",
    "LocalPoint",
    "ProtocolError",
    "ReferenceSigner",
    "ReferenceVerifier",
    "SwarmBrain",
    "SwarmMember",
    "SwarmMessage",
    "allocate_task",
    "decode_message",
    "encode_message",
    "geo_to_local",
    "local_to_geo",
    "make_message",
    "propose_payload_member",
]
