"""Project 01 swarm-link adapter checks."""

from __future__ import annotations

import pytest
from swarm_core import LocalPoint, SwarmMessage, make_message

from mission_autonomy.models import FleetPeer
from mission_autonomy.swarm_link import AUTHORITY_TO_SWARM, SWARM_TO_AUTHORITY, SwarmLinkMapping


def _heartbeat() -> SwarmMessage:
    return make_message(
        "BRAIN_HEARTBEAT",
        message_id="MSG-1",
        sequence=1,
        timestamp_s=1.0,
        sender_id="CS-01",
        recipient_id="SW-01",
        body={
            "position": LocalPoint(10.0, 20.0).as_dict(),
            "heading_deg": 90.0,
            "authority_mode": "HITL",
            "swarm_mode": "COORDINATED",
            "members_expected": 2,
        },
    )


def _state() -> SwarmMessage:
    return make_message(
        "MEMBER_STATE",
        message_id="MSG-2",
        sequence=2,
        timestamp_s=2.0,
        sender_id="SW-02",
        recipient_id="CS-01",
        body={
            "role": "UNCREWED_AIRCRAFT",
            "position": LocalPoint(30.0, 40.0).as_dict(),
            "heading_deg": 45.0,
            "speed_mps": 60.0,
            "link_quality": 0.9,
            "energy_pct": 80.0,
            "active_task_id": "TASK-0001",
            "payload_available": 3,
            "status": "NOMINAL",
        },
    )


def test_authority_mapping_round_trip() -> None:
    assert set(AUTHORITY_TO_SWARM) == set(SWARM_TO_AUTHORITY.values())
    mapping = SwarmLinkMapping(member_id="SW-01")
    for mission_mode, swarm_mode in AUTHORITY_TO_SWARM.items():
        assert mapping.to_swarm_authority(mission_mode) == swarm_mode
        assert mapping.to_mission_authority(swarm_mode) == mission_mode


def test_unknown_authority_rejected() -> None:
    mapping = SwarmLinkMapping(member_id="SW-01")
    with pytest.raises(ValueError):
        mapping.to_swarm_authority("AUTONOMOUS_FORBIDDEN")
    with pytest.raises(ValueError):
        mapping.to_mission_authority("AUTONOMOUS_FORBIDDEN")


def test_brain_heartbeat_becomes_fleet_peer() -> None:
    mapping = SwarmLinkMapping(member_id="SW-01")
    peer = mapping.brain_peer(_heartbeat())
    assert isinstance(peer, FleetPeer)
    assert peer.peer_id == "CS-01"
    assert peer.mission_kind == "CREWED_COORDINATION"
    assert peer.task_status == "COORDINATED"
    assert peer.link_valid is True


def test_member_state_becomes_fleet_peer() -> None:
    mapping = SwarmLinkMapping(member_id="SW-01")
    peer = mapping.peer_from_state(_state())
    assert peer.peer_id == "SW-02"
    assert peer.mission_kind == "UNCREWED_AIRCRAFT"
    assert peer.shared_task_id == "TASK-0001"
    assert peer.link_valid is True


def test_fleet_report_collects_peers() -> None:
    mapping = SwarmLinkMapping(member_id="SW-01")
    report = mapping.fleet_report([_heartbeat(), _state()], timestamp_s=5.0)
    assert len(report.peers) == 2
    assert report.source_valid is True
    assert report.timestamp_s == 5.0


def test_state_body_is_valid() -> None:
    mapping = SwarmLinkMapping(member_id="SW-01")
    body = mapping.state_body(
        position=LocalPoint(1.0, 2.0),
        heading_deg=370.0,
        speed_mps=50.0,
        link_quality=1.4,
        energy_pct=-3.0,
        active_task_id="TASK-0001",
        payload_available=2,
        status="NOMINAL",
    )
    assert body["heading_deg"] == 10.0
    assert body["link_quality"] == 1.0
    assert body["energy_pct"] == 0.0
