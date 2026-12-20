"""Estimation, sensor-fusion and integrity checks for Project 03 P6."""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "11-configuration-and-toolchain" / "scripts" / "validate_perception.py"
P6 = Path("06-estimation-and-sensor-fusion")
DATA = P6 / "data"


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


def _params() -> dict[str, Any]:
    return _load_json(PROJECT_ROOT / DATA / "p6_parameters.json")


def _results() -> dict[str, Any]:
    return _load_json(PROJECT_ROOT / DATA / "p6_analysis_results.json")


def test_perception_validation_passes() -> None:
    completed = _run_validator(PROJECT_ROOT)
    assert completed.returncode == 0, completed.stderr
    assert "Perception and autonomy validation passed." in completed.stdout


def test_filter_comparison() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p6_filter_comparison.csv")
    assert len(rows) == 6
    kalman = {row["metric"]: float(row["value"]) for row in rows if row["method"] == "kalman"}
    assert kalman["position_rmse_m"] <= 5.0
    assert kalman["velocity_rmse_m_s"] <= 1.0
    dead = next(
        float(row["value"])
        for row in rows
        if row["method"] == "dead_reckoning" and row["metric"] == "position_rmse_m"
    )
    assert kalman["position_rmse_m"] < dead
    for row in rows:
        value = float(row["value"])
        target = float(row["target"])
        assert row["status"] == ("PASS" if value <= target else "FAIL_OPEN_ACTION")


def test_gnss_integrity_scenarios() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p6_gnss_integrity.csv")
    by_id = {row["scenario_id"]: row for row in rows}
    assert len(rows) == 6
    assert by_id["GN-01"]["alert_triggered"] == "False"
    assert by_id["GN-02"]["gnss_excluded"] == "False"
    assert by_id["GN-04"]["gnss_excluded"] == "True"
    assert by_id["GN-06"]["gnss_excluded"] == "True"
    assert by_id["GN-03"]["status"] == "OPEN_ACTION"
    assert float(by_id["GN-02"]["max_position_error_m"]) <= 10.0


def test_hysteresis_trip_and_reset() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p6_hysteresis.csv")
    assert len(rows) == 15
    events = {row["event"]: int(row["sample"]) for row in rows if row["event"] != "NONE"}
    assert events == {"TRIP": 3, "RESET": 12}
    assert rows[-1]["latched"] == "False"


def test_daa_encounters() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p6_daa_encounters.csv")
    assert len(rows) == 3
    assert all(row["alert_level"] in {"ADVISORY", "CAUTION", "WARNING"} for row in rows)
    assert _results()["daa"]["advisory_only"] is True


def test_terrain_clearance() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p6_terrain_profile.csv")
    assert len(rows) == 6
    assert min(float(row["clearance_m"]) for row in rows) == 40.0
    assert sum(1 for row in rows if row["status"] == "WARNING") == 2


def test_aesa_has_no_electronic_attack() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p6_aesa_modes.csv")
    assert len(rows) == 6
    ecm = next(row for row in rows if row["mode"] == "ECM")
    assert ecm["status"] == "NOT_IMPLEMENTED"
    assert all(row["electronic_attack"] == "False" for row in rows)


def test_boundary_and_traceability() -> None:
    boundary = _load_json(PROJECT_ROOT / DATA / "p6_boundary_scan.json")
    assert boundary["passes"] is True
    assert boundary["forbidden_identifier_hits"] == 0
    assert boundary["payload_gate_machines"] == 1
    assert boundary["bench_or_field_evidence"] == "NONE"
    traces = _read_csv(PROJECT_ROOT / DATA / "p6_traceability.csv")
    assert len(traces) == 12
    for row in traces:
        assert (PROJECT_ROOT / row["source_path"]).is_file()
        assert row["sys_ids"] and row["saf_ids"]


def test_tampered_cpa_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    path = project / DATA / "p6_daa_encounters.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
        fields = list(rows[0].keys())
    rows[0]["cpa_m"] = "999.0"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "CPA mismatch" in completed.stderr
