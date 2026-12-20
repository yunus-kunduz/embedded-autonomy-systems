"""Mechanical, aerodynamic and manufacturing checks for Project 03 P3."""

from __future__ import annotations

import csv
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = (
    PROJECT_ROOT
    / "11-configuration-and-toolchain"
    / "scripts"
    / "validate_mechanical.py"
)
P3 = Path("03-flight-dynamics-and-aerodynamics")
DATA = P3 / "data"
EXPORTS = P3 / "exports"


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
    return _load_json(PROJECT_ROOT / DATA / "p3_analysis_results.json")


def test_mechanical_validation_passes() -> None:
    completed = _run_validator(PROJECT_ROOT)
    assert completed.returncode == 0, completed.stderr
    assert "Mechanical, aerodynamic and manufacturing validation passed." in completed.stdout


def test_performance_model_is_consistent() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p3_performance.csv")
    summary = _results()["performance"]
    assert len(rows) == 8
    machs = [float(row["mach"]) for row in rows]
    assert machs == sorted(machs)
    for row in rows:
        assert float(row["cl_required"]) > 0
        assert float(row["cd"]) > 0
        assert abs(
            float(row["lift_to_drag"]) - float(row["cl_required"]) / float(row["cd"])
        ) < 0.02
    assert summary["takeoff_distance_m"] < 1500.0
    assert summary["landing_distance_m"] < 1500.0
    assert summary["supercruise_achieved"] is False
    assert summary["ceiling_target_met"] is False
    assert summary["supercruise_deficit_n"] > 0


def test_vn_diagram_limits() -> None:
    vn = _results()["vn"]
    assert vn["points"] == 8
    assert vn["n_limit_positive"] == 9.0
    assert vn["n_limit_negative"] == -3.0
    assert vn["n_ultimate_positive"] == 13.5
    assert vn["n_ultimate_negative"] == -4.5
    assert vn["speed_corner_m_s"] > vn["speed_stall_1g_m_s"]


def test_structural_margins_and_open_actions() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p3_structural_margins.csv")
    assert len(rows) == 8
    failures = [row["case_id"] for row in rows if row["status"] != "PASS"]
    assert failures == ["LC-05", "LC-06"]
    for row in rows:
        stress = float(row["stress_ultimate_mpa"])
        allowable = float(row["allowable_mpa"])
        sf = float(row["sf_ultimate"])
        if stress:
            assert abs(sf - allowable / stress) < 0.02
        margin = sf / float(row["required_sf"]) - 1.0
        assert abs(float(row["margin"]) - margin) < 0.02
        assert (row["status"] == "PASS") == (float(row["margin"]) >= 0.0)
    summary = _results()["structures"]
    assert summary["passed"] == 6
    assert summary["failed"] == 2
    assert summary["required_sf"] == 1.5


def test_mass_cg_and_inertia() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p3_mass_cg.csv")
    summary = _results()["mass"]
    assert len(rows) == 25
    assert abs(sum(float(row["mass_kg"]) for row in rows) - 26000.0) < 1e-6
    assert summary["matches_mtow"] is True
    assert summary["cg_within_limits"] is True
    assert summary["mission_cg_m"] == 10.442
    assert summary["iyy_kg_m2"] > 0
    assert summary["payload_fraction"] == 0.1923


def test_tables_and_links() -> None:
    tolerance = _read_csv(PROJECT_ROOT / DATA / "p3_tolerance_stack.csv")
    bom = _read_csv(PROJECT_ROOT / DATA / "p3_bom.csv")
    trace = _read_csv(PROJECT_ROOT / DATA / "p3_traceability.csv")
    assert len(tolerance) == 5
    assert all(row["status"] == "PASS" for row in tolerance)
    assert all(float(row["worst_case_mm"]) <= float(row["limit_mm"]) for row in tolerance)
    assert len(bom) == 40
    assert len({row["part_id"] for row in bom}) == 40
    assert len(trace) == 16
    for row in trace:
        assert (PROJECT_ROOT / row["source_path"]).is_file()
        assert row["sys_ids"] and row["saf_ids"]


def test_stl_manifest_and_files() -> None:
    manifest = _load_json(PROJECT_ROOT / EXPORTS / "stl_manifest.json")
    parts = manifest["parts"]
    summary = manifest["summary"]
    assert len(parts) == 8
    assert summary["all_watertight"] is True
    assert summary["all_manifold"] is True
    assert summary["all_fit_build_volume"] is True
    assert summary["total_quantity_per_aircraft"] == 70
    for part in parts:
        path = PROJECT_ROOT / EXPORTS / part["stl_file"]
        assert path.is_file()
        assert hashlib.sha256(path.read_bytes()).hexdigest() == part["stl_sha256"]
        assert part["shell_count"] == 1
        assert part["outward_normals"] is True


def test_boundary_scan() -> None:
    boundary = _load_json(PROJECT_ROOT / DATA / "p3_boundary_scan.json")
    assert boundary["passes"] is True
    assert boundary["forbidden_identifier_hits"] == 0
    assert boundary["payload_gate_machines"] == 1
    assert boundary["physical_execution"] == "NOT_EXECUTED"
    assert boundary["bench_or_field_evidence"] == "NONE"
    assert boundary["checks_passed"] == boundary["checks_total"] == 10


def test_provenance_chain() -> None:
    provenance = _load_json(PROJECT_ROOT / DATA / "p3_provenance.json")
    hashes = provenance["hashes"]
    for key, relative in (
        ("parameters", DATA / "p3_parameters.json"),
        ("design_catalog", DATA / "design_parameters.json"),
        ("analysis_script", P3 / "analysis/run_p3_analysis.py"),
    ):
        entry = hashes[key]
        path = PROJECT_ROOT / relative
        assert entry["path"] == relative.as_posix()
        assert entry["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    for group in ("inputs", "outputs"):
        assert hashes[group]
        for entry in hashes[group]:
            path = PROJECT_ROOT / entry["path"]
            assert path.is_file()
            assert entry["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()


def test_tampered_margin_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    path = project / DATA / "p3_structural_margins.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
        fields = list(rows[0].keys())
    rows[0]["status"] = "FAIL_OPEN_ACTION"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "status inconsistent with margin" in completed.stderr


def test_synthetic_forbidden_token_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    path = project / P3 / "performance/performance_report.md"
    token = "wea" + "pon" + ".mode"
    path.write_text(path.read_text(encoding="utf-8") + f"\n`{token}`\n", encoding="utf-8")
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "forbidden identifier token" in completed.stderr
