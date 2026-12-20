"""Fly-by-wire and GNC checks for Project 03 P7."""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "11-configuration-and-toolchain" / "scripts" / "validate_gnc.py"
P7 = Path("07-guidance-navigation-control")
DATA = P7 / "data"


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


def _results() -> dict[str, Any]:
    return _load_json(PROJECT_ROOT / DATA / "p7_analysis_results.json")


def test_gnc_validation_passes() -> None:
    completed = _run_validator(PROJECT_ROOT)
    assert completed.returncode == 0, completed.stderr
    assert "GNC and fly-by-wire validation passed." in completed.stdout


def test_stability_margins() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p7_stability_margins.csv")
    assert len(rows) == 6
    failures = [f"{row['condition_id']}/{row['axis']}" for row in rows if row["status"] != "PASS"]
    assert failures == ["FC-03/roll"]
    for row in rows:
        gm = float(row["gain_margin_db"])
        pm = float(row["phase_margin_deg"])
        assert row["gm_pass"] == str(gm >= 6.0)
        assert row["pm_pass"] == str(pm >= 45.0)
    summary = _results()["stability"]
    assert summary["gm_pass"] == 5
    assert summary["pm_pass"] == 5


def test_envelope_protection_limits_everything() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p7_envelope_protection.csv")
    assert len(rows) == 6
    assert all(row["status"] == "LIMITED" for row in rows)
    assert _results()["envelope_protection"]["all_limited"] is True


def test_mode_matrix() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p7_autopilot_modes.csv")
    transitions = _read_csv(PROJECT_ROOT / DATA / "p7_mode_transitions.csv")
    summary = _results()["autopilot"]
    assert len(rows) == 9
    assert all(row["requires_crew"] == "True" for row in rows)
    assert len(transitions) == 16
    assert sum(1 for row in transitions if row["status"] == "ALLOWED") == 12
    assert sum(1 for row in transitions if row["status"] == "DENIED") == 4
    assert summary["matrix_cells"] == 81
    assert summary["matrix_allowed"] == 12
    assert summary["matrix_denied"] == 69


def test_crew_takeover_latency() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p7_takeover_latency.csv")
    assert len(rows) == 4
    by_id = {row["id"]: row for row in rows}
    assert by_id["TO-03"]["status"] == "FAIL_OPEN_ACTION"
    assert max(float(row["total_s"]) for row in rows) == 0.33
    for row in rows:
        total = float(row["sensing_s"]) + float(row["compute_s"]) + float(row["surface_rate_s"])
        assert abs(float(row["total_s"]) - total) < 1e-9


def test_pil_hil_is_not_executed() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p7_pil_hil_scenarios.csv")
    assert len(rows) == 6
    assert all(row["status"] == "NOT_EXECUTED" for row in rows)
    assert _results()["pil_hil"]["executed"] == 0


def test_octave_output_matches_modes() -> None:
    dynamics = _results()["flight_dynamics"]
    cruise = next(item for item in dynamics if item["condition_id"] == "FC-02")
    text = (PROJECT_ROOT / P7 / "matlab/octave_output.txt").read_text(encoding="utf-8")
    assert f"wn={float(cruise['short_period_wn_rad_s']):.4f}" in text
    assert f"tau={float(cruise['roll_time_constant_s']):.4f}" in text


def test_boundary_scan() -> None:
    boundary = _load_json(PROJECT_ROOT / DATA / "p7_boundary_scan.json")
    assert boundary["passes"] is True
    assert boundary["forbidden_identifier_hits"] == 0
    assert boundary["payload_gate_machines"] == 1
    assert boundary["bench_or_field_evidence"] == "NONE"
    assert boundary["checks_passed"] == boundary["checks_total"] == 10


def test_tampered_margin_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    path = project / DATA / "p7_stability_margins.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
        fields = list(rows[0].keys())
    rows[0]["gain_margin_db"] = "0.0"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "GM flag inconsistent" in completed.stderr
