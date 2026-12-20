"""External-validation readiness checks for Project 03 P12."""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = (
    PROJECT_ROOT / "11-configuration-and-toolchain" / "scripts" / "validate_external_validation.py"
)
P12 = Path("14-external-validation-readiness")
DATA = P12 / "data"


def _run_validator(project_root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--project-root", str(project_root)],
        capture_output=True,
        text=True,
        check=False,
    )


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def _load_json(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def test_external_validation_passes() -> None:
    completed = _run_validator(PROJECT_ROOT)
    assert completed.returncode == 0, completed.stderr
    assert "External-validation readiness validation passed." in completed.stdout


def test_campaigns_match_p9_physical_cards() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p12_campaign_plan.csv")
    cards = _read_csv(PROJECT_ROOT / "09-verification-and-validation/data/p9_test_cards.csv")
    physical = {row["card_id"] for row in cards if row["status"] == "NOT_EXECUTED"}
    assert len(rows) == 22
    assert {row["card_id"] for row in rows} == physical
    assert all(row["status"] == "PLANNED_NOT_EXECUTED" for row in rows)
    assert all(row["execution_claim"] == "False" for row in rows)


def test_security_roadmap_covers_all_threats() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p12_security_roadmap.csv")
    threats = _read_csv(PROJECT_ROOT / "10-safety-and-security/data/p10_threat_model.csv")
    known = {row["threat_id"] for row in threats}
    high = {row["threat_id"] for row in threats if row["residual_band"] == "HIGH"}
    covered = {threat for row in rows for threat in row["threat_ids"].split("; ") if threat}
    assert len(rows) == 6
    assert covered == known
    assert high <= covered


def test_regulatory_tracker_covers_all_compliance_items() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p12_regulatory_actions.csv")
    items = _read_csv(PROJECT_ROOT / "10-safety-and-security/data/p10_compliance_roadmap.csv")
    known = {row["item_id"] for row in items}
    covered = [item for row in rows for item in row["compliance_item_ids"].split("; ") if item]
    assert len(rows) == 15
    assert set(covered) == known
    assert all(covered.count(item) == 1 for item in known)
    assert any(row["action_id"] == "EXA-11" for row in rows)


def test_readiness_gates_and_no_claims() -> None:
    gates = _read_csv(PROJECT_ROOT / DATA / "p12_readiness_gates.csv")
    evaluation = _load_json(PROJECT_ROOT / DATA / "p12_readiness_evaluation.json")
    assert [row["gate_id"] for row in gates] == [f"P12-G{i}" for i in range(1, 9)]
    assert evaluation["gate_counts"] == {
        "BLOCKED_EXTERNAL": 2,
        "PASS_REFERENCE": 1,
        "PLANNING_COMPLETE_EXECUTION_BLOCKED": 5,
    }
    assert evaluation["checks_passed"] == evaluation["checks_total"] == 10
    for key in (
        "external_validation_executed",
        "operational_release_authorized",
        "certification_claimed",
        "airworthiness_claimed",
    ):
        assert evaluation[key] is False


def test_tampered_campaign_is_rejected(tmp_path: Path) -> None:
    project = tmp_path / "project"
    shutil.copytree(
        PROJECT_ROOT,
        project,
        ignore=shutil.ignore_patterns(
            ".mypy_cache", ".pytest_cache", "__pycache__", ".ruff_cache", "build"
        ),
    )
    path = project / DATA / "p12_campaign_plan.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
        fields = list(rows[0].keys())
    rows[0]["status"] = "EXECUTED"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "campaign is not planned/blocked" in completed.stderr
