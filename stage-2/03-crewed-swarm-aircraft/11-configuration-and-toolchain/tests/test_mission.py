"""Swarm, crew-station and payload checks for Project 03 P8."""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "11-configuration-and-toolchain" / "scripts" / "validate_mission.py"
P8 = Path("08-mission-autonomy-and-crew-station")
DATA = P8 / "data"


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


def test_mission_validation_passes() -> None:
    completed = _run_validator(PROJECT_ROOT)
    assert completed.returncode == 0, completed.stderr
    assert "Mission, swarm, crew-station and payload validation passed." in completed.stdout


def test_payload_gate_matrix() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p8_payload_gate.csv")
    assert len(rows) == 22
    assert all(row["status"] == "PASS" for row in rows)
    negatives = [row for row in rows if row["category"] == "interlock_negative"]
    assert len(negatives) == 11
    assert all("release=0" in row["actual"] for row in negatives)
    assert len([row for row in rows if row["category"] == "one_hot"]) == 8
    summary = _load_json(PROJECT_ROOT / DATA / "p8_analysis_results.json")["payload_gate"]
    assert summary["all_negatives_denied"] is True


def test_swarm_scenarios() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p8_swarm_scenarios.csv")
    assert len(rows) == 6
    assert all(float(row["min_separation_m"]) >= 50.0 for row in rows)
    assert all(row["crew_approval_required"] == "True" for row in rows)
    assert all(row["crewed_continues"] == "True" for row in rows)
    by_kind = {row["kind"]: row for row in rows}
    assert by_kind["delegation_sufficient"]["release_proposal"] == "UNCREWED"
    assert by_kind["delegation_insufficient"]["release_proposal"] == "CREWED"
    assert by_kind["conflict"]["break_safe"] == "True"


def test_authority_modes() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p8_authority_modes.csv")
    assert [row["mode"] for row in rows] == [
        "CREWED_DIRECT",
        "MANUAL",
        "HOTL",
        "HITL",
        "CONTINGENCY",
    ]
    assert all(row["crew_required"] == "True" for row in rows)
    params = _load_json(PROJECT_ROOT / DATA / "p8_parameters.json")
    assert params["approval"]["two_step"] is True
    assert params["approval"]["default_on_expiry"] == "DENY"


def test_datalink_budget() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p8_datalink_budget.csv")
    assert len(rows) == 6
    for row in rows:
        assert int(row["bandwidth_bit_s"]) == int(row["bytes"]) * 8 * int(row["rate_hz"])
    summary = _load_json(PROJECT_ROOT / DATA / "p8_analysis_results.json")["datalink"]
    assert summary["duty_ok"] is True
    assert summary["eirp_ok"] is True
    assert summary["crypto_validation"] is False
    assert summary["crypto_status"] == "REFERENCE_AEAD_STANDIN_NOT_AES_GCM"


def test_cockpit_layout() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p8_cockpit_layout.csv")
    assert len(rows) == 12
    assert all(int(row["reach_mm"]) <= 700 for row in rows)
    critical = [row for row in rows if row["critical"] == "True"]
    assert critical
    assert all(row["touchscreen"] == "False" for row in critical)


def test_sbom_reference() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p8_sbom.csv")
    assert len(rows) == 10
    assert len({row["component"] for row in rows}) == 10
    assert all(row["supplier_qualified"] == "False" for row in rows)


def test_boundary_scan() -> None:
    boundary = _load_json(PROJECT_ROOT / DATA / "p8_boundary_scan.json")
    assert boundary["passes"] is True
    assert boundary["forbidden_identifier_hits"] == 0
    assert boundary["payload_gate_machines"] == 1
    assert boundary["bench_or_field_evidence"] == "NONE"
    assert boundary["checks_passed"] == boundary["checks_total"] == 10


def test_tampered_payload_status_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    path = project / DATA / "p8_payload_gate.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
        fields = list(rows[0].keys())
    rows[0]["status"] = "FAIL"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "a case failed" in completed.stderr
