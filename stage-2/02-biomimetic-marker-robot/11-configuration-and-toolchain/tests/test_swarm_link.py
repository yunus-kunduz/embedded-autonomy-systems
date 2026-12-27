"""Project 02 robot swarm-link adapter checks."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import cast

import pytest

STAGE2 = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(STAGE2 / "swarm-core" / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "07-mission-comms-and-hmi" / "swarm"))

from robot_link import PLACEMENT_GATE_INTERLOCKS, MarkerRobotSwarmLink  # noqa: E402
from swarm_core import LocalPoint  # noqa: E402

GOOD = {name: True for name in PLACEMENT_GATE_INTERLOCKS}


def test_all_placement_checks_mapped() -> None:
    link = MarkerRobotSwarmLink()
    assert tuple(link.placement_interlocks(GOOD)) == PLACEMENT_GATE_INTERLOCKS
    assert link.site_verified(GOOD) is True


def test_unknown_placement_check_rejected() -> None:
    link = MarkerRobotSwarmLink()
    with pytest.raises(ValueError):
        link.placement_interlocks({"SITE_UNKNOWN": True, "MADE_UP": True})


def test_failed_slope_blocks_envelope() -> None:
    link = MarkerRobotSwarmLink()
    checks = dict(GOOD)
    checks["SLOPE"] = False
    body = link.proposal_body(target=LocalPoint(10.0, 20.0), gate_checks=checks, cells_available=2)
    assert body["site_verified"] is False
    interlocks = cast(dict[str, bool], body["interlocks"])
    assert interlocks["envelope"] is False


def test_no_cells_means_no_proposal() -> None:
    link = MarkerRobotSwarmLink()
    with pytest.raises(ValueError):
        link.proposal_body(target=LocalPoint(0.0, 0.0), gate_checks=GOOD, cells_available=0)


def test_proposal_is_single_payload() -> None:
    link = MarkerRobotSwarmLink()
    body = link.proposal_body(target=LocalPoint(10.0, 20.0), gate_checks=GOOD, cells_available=3)
    assert body["payload_count"] == 1
    assert body["site_verified"] is True
    interlocks = cast(dict[str, bool], body["interlocks"])
    assert interlocks["inventory_lock"] is True
