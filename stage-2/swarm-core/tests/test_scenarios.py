"""Cross-project integration scenarios: brain, aircraft and robot together."""

from __future__ import annotations

import json
from pathlib import Path

from swarm_core.scenarios import (
    ScenarioResult,
    run_all,
    scenario_joint_navigation,
    scenario_lost_link,
    scenario_payload_delegation,
    scenario_underwater_member,
)

EVIDENCE = Path(__file__).resolve().parents[1] / "evidence" / "swarm_scenarios.json"


def _by_name(results: list[ScenarioResult], name: str) -> ScenarioResult:
    return next(result for result in results if result.name == name)


def test_all_scenarios_pass() -> None:
    results = run_all()
    assert len(results) == 7
    for result in results:
        failed = [check for check in result.checks if not check[1]]
        assert result.passes, f"{result.name} failed: {failed}"


def test_joint_navigation_is_a_three_project_system() -> None:
    result = scenario_joint_navigation()
    assert result.passes
    metrics = result.metrics
    assert metrics["brain"]["members"] == 2
    assert set(metrics["brain"]["member_ids"]) == {"R-01", "SW-01"}
    assert metrics["robot"]["released"] == 1
    assert metrics["robot"]["payload_remaining"] == 1
    assert metrics["aircraft"]["active_task"]


def test_payload_delegation_is_uncrewed_first() -> None:
    result = scenario_payload_delegation()
    assert result.passes
    assert result.metrics["proposal_3"] == "UNCREWED"


def test_underwater_member_surfaces_on_lost_link() -> None:
    result = scenario_underwater_member()
    assert result.passes
    assert result.metrics["auv"]["lost_link_plan"]["action"] == "SURFACE"


def test_lost_link_is_independent() -> None:
    result = scenario_lost_link()
    assert result.passes
    assert sorted(result.metrics["detected"]) == ["R-01", "SW-01"]


def test_evidence_file_is_deterministic() -> None:
    run_all()
    first = EVIDENCE.read_bytes()
    run_all()
    second = EVIDENCE.read_bytes()
    assert first == second
    payload = json.loads(first)
    assert payload["status"] == "PASS_HOST_REFERENCE"
    assert payload["honesty"]
