"""External-validation-readiness checks for Project 03 P12."""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "11-configuration-and-toolchain" / "scripts" / "validate_readiness.py"
P12 = Path("14-external-validation-readiness")
DATA = P12 / "data"
READINESS = P12 / "readiness"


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


def test_readiness_validation_passes() -> None:
    completed = _run_validator(PROJECT_ROOT)
    assert completed.returncode == 0, completed.stderr
    assert "External validation readiness validation passed." in completed.stdout


def test_campaign_coverage_and_no_execution() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p12_campaign_plan.csv")
    assert len(rows) == 29
    assert all(row["status"] == "PLANNED_NOT_EXECUTED" for row in rows)
    assert all(row["execution_claim"] == "False" for row in rows)
    assert all(row["result"] == "NOT_EXECUTED" for row in rows)
    cards = _read_csv(
        PROJECT_ROOT / "09-verification-and-validation" / "data" / "p9_test_cards.csv"
    )
    physical = sorted(row["card_id"] for row in cards if row["status"] == "NOT_EXECUTED")
    assert len(physical) == 22
    sources = sorted(
        row["source"] for row in rows if row["campaign_class"] == "P9_PHYSICAL_TEST_CARD"
    )
    assert sources == physical
    summary = _load_json(PROJECT_ROOT / DATA / "p12_analysis_results.json")["campaigns"]
    assert summary["executed"] == 0
    assert summary["coverage_complete"] is True


def test_security_and_regulatory_coverage() -> None:
    security = _read_csv(PROJECT_ROOT / DATA / "p12_security_roadmap.csv")
    assert len(security) == 22
    assert all(row["status"] == "OPEN" for row in security)
    threats = [row for row in security if row["source_type"] == "STRIDE_THREAT"]
    assert len({row["source"] for row in threats}) == 18
    assert sum(1 for row in threats if row["residual_band"] == "HIGH") == 5
    regulatory = _read_csv(PROJECT_ROOT / DATA / "p12_regulatory_tracker.csv")
    assert len(regulatory) == 29
    compliance = [row for row in regulatory if row["source_type"] == "P10_COMPLIANCE_ITEM"]
    assert len({row["source"] for row in compliance}) == 20
    assert {"PARTNER", "INSURANCE", "AUTHORITY", "REVIEW"} <= {
        row["category"] for row in regulatory
    }


def test_readiness_gates_fail_closed() -> None:
    gates = _read_csv(PROJECT_ROOT / DATA / "p12_readiness_gates.csv")
    assert len(gates) == 10
    assert all(row["passes"] == "False" for row in gates)
    assert all(row["status"] == "BLOCKED_EXTERNAL" for row in gates)
    evaluation = _load_json(PROJECT_ROOT / READINESS / "p12_readiness_evaluation.json")
    assert evaluation["passes"] is True
    assert evaluation["readiness"]["gates_passed"] == 0
    assert evaluation["readiness"]["gates_blocked_external"] == 10
    assert evaluation["readiness"]["readiness_percentage"] == 0.0


def test_prr_is_not_ready() -> None:
    evaluation = _load_json(PROJECT_ROOT / READINESS / "p12_readiness_evaluation.json")
    assert evaluation["prr"]["ready"] is False
    assert evaluation["prr"]["operational_release_authorized"] is False
    assert evaluation["prr"]["recommendation"] == "PRR_NOT_READY_EXTERNAL_EXECUTION_REQUIRED"
    text = (PROJECT_ROOT / READINESS / "p12_prr_input.md").read_text(encoding="utf-8")
    assert "PRR_NOT_READY_EXTERNAL_EXECUTION_REQUIRED" in text
    assert "no operational release is authorized" in text.lower()


def test_open_actions_are_covered() -> None:
    summary = _load_json(PROJECT_ROOT / DATA / "p12_analysis_results.json")["summary"]
    assert summary["open_actions"] == 12
    assert summary["open_actions_covered"] == 12
    assert summary["open_actions_uncovered"] == []


def test_tampered_gate_is_rejected(tmp_path: Path) -> None:
    project = tmp_path / "project"
    shutil.copytree(
        PROJECT_ROOT,
        project,
        ignore=shutil.ignore_patterns(
            ".mypy_cache", ".pytest_cache", "__pycache__", ".ruff_cache", "build"
        ),
    )
    path = project / DATA / "p12_readiness_gates.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
        fields = list(rows[0].keys())
    rows[0]["passes"] = "True"
    rows[0]["status"] = "PASS"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "a gate must not pass" in completed.stderr
