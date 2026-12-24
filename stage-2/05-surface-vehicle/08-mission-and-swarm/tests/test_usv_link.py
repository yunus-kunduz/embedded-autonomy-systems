"""Project 05 USV swarm-link adapter checks."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

STAGE2 = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(STAGE2 / "swarm-core" / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "swarm"))

from swarm_core import LocalPoint  # noqa: E402
from swarm_core.messages import validate_body  # noqa: E402
from usv_link import (  # noqa: E402
    LOST_LINK_ACTION,
    MEMBER_ROLE,
    PAYLOAD_INTERLOCKS,
    UsvSwarmLink,
)

LINK = UsvSwarmLink()


def test_draft_from_local_ned() -> None:
    assert LINK.draft_m(LocalPoint(0.0, 0.0, -1.0)) == 1.0
    assert LINK.draft_m(LocalPoint(0.0, 0.0, 5.0)) == 0.0


def test_radio_latency() -> None:
    assert LINK.radio_latency_s(299792458.0) == pytest.approx(1.0)
    assert LINK.radio_latency_s(0.0) == 0.0
    with pytest.raises(ValueError):
        LINK.radio_latency_s(-1.0)


def test_draft_envelope() -> None:
    assert LINK.validate_target(LocalPoint(0.0, 0.0, -0.3)) == "OK"
    assert LINK.validate_target(LocalPoint(0.0, 0.0, -1.0)) == "EXCEEDS_DRAFT_LIMIT"


def test_lost_link_is_return_home() -> None:
    plan = LINK.lost_link_plan_body(LocalPoint(100.0, 200.0, 0.0))
    assert plan["action"] == LOST_LINK_ACTION == "RETURN_HOME"
    assert plan["autonomous"] is True
    assert plan["rally_point"] == {"frame": "LOCAL_NED", "x_m": 100.0, "y_m": 200.0, "z_m": 0.0}


def test_state_body_is_valid_protocol_body() -> None:
    body = LINK.state_body(
        position=LocalPoint(10.0, 20.0, -1.0),
        heading_deg=370.0,
        speed_mps=1.5,
        link_quality=1.4,
        energy_pct=-2.0,
        active_task_id="TASK-0001",
        payload_available=2,
        status="NOMINAL",
    )
    validate_body("MEMBER_STATE", body)
    assert body["role"] == MEMBER_ROLE
    assert body["heading_deg"] == 10.0
    assert body["link_quality"] == 1.0
    assert body["energy_pct"] == 0.0
    assert body["draft_m"] == 1.0


def test_payload_proposal_requires_every_interlock() -> None:
    good = {name: True for name in PAYLOAD_INTERLOCKS}
    body = LINK.payload_proposal_body(
        target=LocalPoint(5.0, 6.0, -1.0), interlocks=good, cells_available=2
    )
    assert body["site_verified"] is True
    bad = dict(good)
    bad["navigation_valid"] = False
    body2 = LINK.payload_proposal_body(
        target=LocalPoint(5.0, 6.0, -1.0), interlocks=bad, cells_available=2
    )
    assert body2["site_verified"] is False
    with pytest.raises(ValueError):
        LINK.payload_proposal_body(
            target=LocalPoint(0.0, 0.0, 0.0), interlocks=good, cells_available=0
        )
    with pytest.raises(ValueError):
        LINK.payload_proposal_body(
            target=LocalPoint(0.0, 0.0, 0.0), interlocks={"MADE_UP": True}, cells_available=1
        )
