"""Safety, security and release checks for Project 03 P10."""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "11-configuration-and-toolchain" / "scripts" / "validate_safety.py"
P10 = Path("10-safety-and-security")
DATA = P10 / "data"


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


def test_safety_validation_passes() -> None:
    completed = _run_validator(PROJECT_ROOT)
    assert completed.returncode == 0, completed.stderr
    assert "Safety, security and compliance validation passed." in completed.stdout


def test_fmea_covers_all_safety_requirements() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p10_fmea.csv")
    assert len(rows) == 23
    assert len({row["saf_id"] for row in rows}) == 23
    for row in rows:
        assert int(row["rpn"]) == int(row["severity"]) * int(row["occurrence"]) * int(
            row["detection"]
        )
        assert int(row["residual_rpn"]) == int(row["severity"]) * int(
            row["residual_occurrence"]
        ) * int(row["residual_detection"])


def test_fta_is_exact_and_minimal() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p10_fta_summary.csv")
    assert len(rows) == 9
    assert all(row["minimal"] == "True" for row in rows)
    assert min(int(row["order"]) for row in rows) >= 2
    results = _load_json(PROJECT_ROOT / DATA / "p10_analysis_results.json")
    assert set(results["fta"]["top_probabilities"]) == {
        "TOP_UNINTENDED_RELEASE",
        "TOP_LOSS_OF_SAFE_STOP",
    }
    assert all(value > 0 for value in results["fta"]["top_probabilities"].values())


def test_stride_categories_and_residual_high() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p10_threat_model.csv")
    assert len(rows) == 18
    categories = {row["stride_category"] for row in rows}
    assert len(categories) == 6
    assert {row["threat_id"] for row in rows if row["residual_band"] == "HIGH"} == {
        "TH-01",
        "TH-05",
        "TH-10",
        "TH-11",
        "TH-18",
    }
    assert all(row["external_validation_required"] == "True" for row in rows)


def test_compliance_and_release_claims_are_false() -> None:
    compliance = _read_csv(PROJECT_ROOT / DATA / "p10_compliance_roadmap.csv")
    checklist = _read_csv(PROJECT_ROOT / DATA / "p10_release_checklist.csv")
    manifest = _load_json(PROJECT_ROOT / P10 / "release/p10_release_manifest.json")
    assert len(compliance) == 20
    assert all(row["certification_or_compliance_claim"] == "False" for row in compliance)
    assert len(checklist) == 12
    for key in (
        "operational_release_authorized",
        "release_approved",
        "certification_claimed",
        "airworthiness_claimed",
        "compliance_claimed",
    ):
        assert manifest["flags"][key] is False


def test_escalations_are_open() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p10_risk_escalation.csv")
    assert rows
    assert all(
        row["disposition"] == "ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED" for row in rows
    )


def test_tampered_escalation_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    path = project / DATA / "p10_risk_escalation.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
        fields = list(rows[0].keys())
    rows[0]["disposition"] = "CLOSED"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "escalated/not closed" in completed.stderr
