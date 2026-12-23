"""Allocation and delegation checks."""

from __future__ import annotations

import pytest

from swarm_core.allocator import MemberCapability, allocate_task, propose_payload_member
from swarm_core.frames import LocalPoint


def _members() -> list[MemberCapability]:
    return [
        MemberCapability("SW-01", "UNCREWED_AIRCRAFT", LocalPoint(0.0, 0.0), payload_available=4),
        MemberCapability("R-01", "GROUND_ROBOT", LocalPoint(100.0, 0.0), payload_available=1),
        MemberCapability("CS-01", "CREWED_BRAIN", LocalPoint(0.0, 100.0), payload_available=6),
    ]


def test_allocate_prefers_near_capable_member() -> None:
    allocation = allocate_task(
        _members(), "PAYLOAD_DROP", LocalPoint(120.0, 0.0), payload_required=True
    )
    assert allocation is not None
    assert allocation.member_id == "R-01"


def test_brain_never_allocated_a_release_task() -> None:
    assert allocate_task([_members()[2]], "PAYLOAD_DROP", LocalPoint(0.0, 0.0)) is None


def test_role_capability_enforced() -> None:
    robot = [_members()[1]]
    assert allocate_task(robot, "SCREEN", LocalPoint(0.0, 0.0)) is None
    assert allocate_task(robot, "INSPECT", LocalPoint(0.0, 0.0)) is None
    assert allocate_task(robot, "HANDOFF", LocalPoint(0.0, 0.0)) is not None


def test_payload_member_requires_payload() -> None:
    with pytest.raises(ValueError):
        propose_payload_member(_members(), 0)


def test_payload_delegation_uncrewed_first_then_crewed() -> None:
    assert propose_payload_member(_members(), 3) == "UNCREWED"
    assert propose_payload_member(_members(), 6) == "CREWED"


def test_low_link_member_not_eligible() -> None:
    weak = [MemberCapability("SW-01", "UNCREWED_AIRCRAFT", LocalPoint(0.0, 0.0), link_quality=0.2)]
    assert allocate_task(weak, "INSPECT", LocalPoint(0.0, 0.0)) is None
