"""Verification and validation checks for Project 03 P9."""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "11-configuration-and-toolchain" / "scripts" / "validate_verification.py"
P9 = Path("09-verification-and-validation")
DATA = P9 / "data"


def _run_validator(project_root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--project-root", str(project_root)],
        capture_output=True,
        text=True,
        check=False,
    )


def _copy_project(tmp_path: Path) -> Path:
    project = tmp_path / "project"
    shutil.copytree(
        PROJECT_ROOT,
        project,
        ignore=shutil.ignore_patterns(
            ".mypy_cache", ".pytest_cache", "__pycache__", ".ruff_cache", "build"
        ),
    )
    return project


def _load_json(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def test_verification_validation_passes() -> None:
    completed = _run_validator(PROJECT_ROOT)
    assert completed.returncode == 0, completed.stderr
    assert "Verification and validation passed." in completed.stdout


def test_mil_wrappers() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p9_mil_results.csv")
    assert len(rows) == 48
    assert len({row["mil_id"] for row in rows}) == 48
    assert all(row["executed"] == "True" for row in rows)
    assert all(row["evidence_level"] == "HOST_REFERENCE_ONLY" for row in rows)


def test_sil_checks() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p9_sil_results.csv")
    assert len(rows) == 8
    assert all(row["passes"] == "True" for row in rows)
    host = _load_json(
        PROJECT_ROOT / "05-sensors-and-embedded-software/firmware/reports/host_verification.json"
    )
    assert host["coverage"]["line_percent"] >= 90.0
    assert host["coverage"]["branch_taken_percent"] >= 70.0


def test_digital_twin() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p9_digital_twin_results.csv")
    assert len(rows) == 5
    assert [int(row["seed"]) for row in rows] == [901, 902, 903, 904, 905]
    for row in rows:
        assert (row["status"] == "PASS_HOST_REFERENCE") == (row["policy_compliant"] == "True")


def test_monte_carlo() -> None:
    trials = _read_csv(PROJECT_ROOT / DATA / "p9_monte_carlo_trials.csv")
    summary = _read_csv(PROJECT_ROOT / DATA / "p9_monte_carlo_summary.csv")
    assert len(trials) == 1000
    assert len(summary) == 5
    assert sum(int(row["trials"]) for row in summary) == 1000
    assert sum(1 for row in trials if row["unsafe"] == "True") == 0
    results = _load_json(PROJECT_ROOT / DATA / "p9_analysis_results.json")
    assert results["monte_carlo"]["reduced_order_screening_not_reliability_proof"] is True


def test_requirement_coverage_and_cards() -> None:
    coverage = _read_csv(PROJECT_ROOT / DATA / "p9_requirement_coverage.csv")
    cards = _read_csv(PROJECT_ROOT / DATA / "p9_test_cards.csv")
    assert len(coverage) == 92
    assert len(cards) == 92
    physical = [card for card in cards if card["category"] != "HOST_REFERENCE"]
    host = [card for card in cards if card["category"] == "HOST_REFERENCE"]
    assert len(host) == 70
    assert len(physical) == 22
    assert all(card["status"] == "NOT_EXECUTED" for card in physical)
    assert all(not card["executed_date"] and not card["operator"] for card in physical)
    assert all(
        card["pass_criteria"] and card["abort_criteria"] and int(card["steps_count"]) >= 3
        for card in cards
    )
    assert all(row["verification_closure"] == "OPEN" for row in coverage)


def test_boundary_and_provenance() -> None:
    boundary = _load_json(PROJECT_ROOT / DATA / "p9_boundary_scan.json")
    assert boundary["passes"] is True
    assert boundary["forbidden_identifier_hits"] == 0
    assert boundary["payload_gate_machines"] == 1
    assert boundary["bench_or_field_evidence"] == "NONE"
    assert boundary["checks_passed"] == boundary["checks_total"] == 8
    provenance = _load_json(PROJECT_ROOT / DATA / "p9_provenance.json")
    assert provenance["hashes"]["outputs"]


def test_tampered_monte_carlo_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    path = project / DATA / "p9_monte_carlo_trials.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
        fields = list(rows[0].keys())
    rows = rows[:-1]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "expected 1000" in completed.stderr
