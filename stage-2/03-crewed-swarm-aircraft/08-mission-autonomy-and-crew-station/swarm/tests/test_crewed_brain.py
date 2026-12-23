"""Project 03 crewed-brain adapter checks."""

from __future__ import annotations

import pytest
from crewed_brain import PAYLOAD_GATE_INTERLOCKS, RELEASE_AUTHORITY, CrewedSwarmBrain
from swarm_core import Geofence, LocalPoint, ReferenceSigner, ReferenceVerifier
from swarm_core.brain import ProposalRecord

BRAIN_SECRET = b"brain-reference"
MEMBER_SECRET = b"member-reference"


def _brain() -> CrewedSwarmBrain:
    brain = CrewedSwarmBrain(
        fence=Geofence(center=LocalPoint(0.0, 0.0), radius_m=2000.0),
        signer=ReferenceSigner("brain-key", BRAIN_SECRET),
        verifier=ReferenceVerifier({"member-key": MEMBER_SECRET}),
    )
    brain.register_member(
        "SW-01",
        "UNCREWED_AIRCRAFT",
        member_signer=ReferenceSigner("member-key", MEMBER_SECRET),
        member_verifier=ReferenceVerifier({"brain-key": BRAIN_SECRET}),
    )
    return brain


def _proposal(
    site_verified: bool = True, interlocks: dict[str, bool] | None = None
) -> ProposalRecord:
    return ProposalRecord(
        proposal_id="PROP-001",
        member_id="SW-01",
        target=LocalPoint(100.0, 100.0),
        payload_count=1,
        site_verified=site_verified,
        interlocks=interlocks
        if interlocks is not None
        else {
            "envelope": True,
            "inventory_lock": True,
            "mass_cg": True,
            "link": True,
            "health": True,
            "bay_door": True,
            "area_clear": True,
        },
    )


def test_gate_maps_all_11_interlocks() -> None:
    brain = _brain()
    status = brain.gate_interlocks(_proposal(), crew_approved=True)
    assert tuple(status) == PAYLOAD_GATE_INTERLOCKS
    assert len(status) == 11
    assert all(status.values())


def test_crew_approval_is_required() -> None:
    brain = _brain()
    status = brain.gate_interlocks(_proposal(), crew_approved=False)
    assert status["crew_approval"] is False


def test_unverified_site_blocks_release() -> None:
    brain = _brain()
    status = brain.gate_interlocks(_proposal(site_verified=False), crew_approved=True)
    assert status["site_friendly"] is False


def test_manual_authority_blocks_release() -> None:
    brain = _brain()
    brain.set_authority("MANUAL")
    status = brain.gate_interlocks(_proposal(), crew_approved=True)
    assert status["authority"] is False


def test_member_interlock_failure_propagates() -> None:
    brain = _brain()
    status = brain.gate_interlocks(
        _proposal(interlocks={"area_clear": False, "link": True}), crew_approved=True
    )
    assert status["area_clear"] is False


def test_payload_task_requires_crew_approval() -> None:
    brain = _brain()
    with pytest.raises(ValueError):
        brain.issue_task(
            "SW-01",
            "PAYLOAD_DROP",
            LocalPoint(100.0, 100.0),
            now_s=0.0,
            payload_required=True,
        )


def test_brain_has_no_release_authority() -> None:
    brain = _brain()
    summary = brain.summary()
    assert summary["release_authority"] == RELEASE_AUTHORITY
    assert summary["authority"] == "HITL"
    assert summary["payload_gate_interlocks"] == 11
