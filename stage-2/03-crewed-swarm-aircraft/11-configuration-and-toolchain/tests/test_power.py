"""Propulsion, power and thermal checks for Project 03 P4."""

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
SCRIPT = PROJECT_ROOT / "11-configuration-and-toolchain" / "scripts" / "validate_power.py"
P4 = Path("04-propulsion-power-and-environment")
DATA = P4 / "data"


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
    return _load_json(PROJECT_ROOT / DATA / "p4_analysis_results.json")


def test_power_validation_passes() -> None:
    completed = _run_validator(PROJECT_ROOT)
    assert completed.returncode == 0, completed.stderr
    assert "Power, propulsion and thermal validation passed." in completed.stdout


def test_engine_stations_and_cycle() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p4_engine_stations.csv")
    summary = _results()["engine"]
    assert len(rows) == 22
    assert {row["point_id"] for row in rows} == {"SLS", "CRZ"}
    expected = ["0", "1", "2", "2.5", "3", "4", "4.5", "5", "6", "8", "9"]
    for point in ("SLS", "CRZ"):
        assert [row["station"] for row in rows if row["point_id"] == point] == expected
    assert all(float(row["t_total_k"]) > 0 for row in rows)
    assert all(float(row["p_total_pa"]) > 0 for row in rows)
    assert summary["sea_level_static_thrust_kn_total"] > 0
    assert summary["cruise_thrust_kn_total"] > 0
    assert 0.3 < summary["cruise_tsfc_kg_kgf_h"] < 3.0
    assert summary["cruise_lpt_power_limited"] is False


def test_cycle_sweep() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p4_cycle_sweep.csv")
    assert len(rows) == 9
    oprs = [float(row["opr"]) for row in rows]
    assert oprs == sorted(oprs)
    for row in rows:
        assert float(row["net_thrust_n"]) > 0
        assert 0 < float(row["thermal_efficiency"]) < 1
        assert float(row["tsfc_kg_kgf_h"]) > 0


def test_power_budget_and_shedding() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p4_power_budget.csv")
    summary = _results()["power"]
    loads = [row for row in rows if row["kind"] == "load"]
    sources = [row for row in rows if row["kind"] == "source"]
    assert len(loads) == 8
    assert len(sources) == 2
    assert sum(float(row["continuous_kw"]) for row in loads) == 143.0
    assert sum(float(row["peak_kw"]) for row in loads) == 199.0
    assert summary["generation_kw"] == 180.0
    assert summary["continuous_margin_kw"] == 37.0
    assert summary["peak_deficit_kw"] == 19.0
    assert summary["shed_plan"] == [{"load_id": "LD-AESA", "shed_kw": 65.0}]
    assert summary["peak_after_shed_kw"] == 134.0
    assert summary["converter_losses_kw"] == 14.38
    assert summary["emergency_endurance_min"] == 25.5


def test_thermal_nodes_with_fuel_sink_finding() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p4_thermal_nodes.csv")
    summary = _results()["thermal"]
    assert len(rows) == 8
    assert [row["node_id"] for row in rows if row["status"] != "PASS"] == ["TM-06"]
    for row in rows:
        expected = float(row["limit_c"]) - float(row["outlet_temp_c"])
        assert abs(float(row["margin_k"]) - expected) < 0.01
    assert summary["passed"] == 7
    assert summary["failed"] == 1
    assert summary["min_margin_k"] < 0


def test_fuel_balance_and_cg() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p4_fuel_balance.csv")
    summary = _results()["fuel"]
    assert [row["tank_id"] for row in rows] == ["TANK-03", "TANK-01", "TANK-02", "TANK-04"]
    assert summary["total_fuel_kg"] == 4900.0
    assert summary["cg_within_limits"] is True
    assert summary["imbalance_within_limit"] is True
    assert abs(summary["cg_shift_m"] + 0.245) < 1e-6


def test_bus_protection_hysteresis() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p4_bus_protection.csv")
    by_id = {row["item_id"]: row for row in rows}
    assert len(rows) == 6
    for row in rows:
        assert float(row["hysteresis"]) == abs(float(row["trip"]) - float(row["reset"]))
        assert float(row["hysteresis"]) > 0
    assert float(by_id["BP-01"]["hysteresis"]) == 10.0
    assert float(by_id["BP-03"]["hysteresis"]) == 100.0


def test_boundary_scan() -> None:
    boundary = _load_json(PROJECT_ROOT / DATA / "p4_boundary_scan.json")
    assert boundary["passes"] is True
    assert boundary["forbidden_identifier_hits"] == 0
    assert boundary["payload_gate_machines"] == 1
    assert boundary["afterburner_modelled"] is False
    assert boundary["physical_execution"] == "NOT_EXECUTED"
    assert boundary["bench_or_field_evidence"] == "NONE"
    assert boundary["checks_passed"] == boundary["checks_total"] == 10


def test_provenance_chain() -> None:
    provenance = _load_json(PROJECT_ROOT / DATA / "p4_provenance.json")
    hashes = provenance["hashes"]
    for key, relative in (
        ("parameters", DATA / "p4_parameters.json"),
        ("analysis_script", P4 / "analysis/run_p4_analysis.py"),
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


def test_tampered_thermal_margin_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    path = project / DATA / "p4_thermal_nodes.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
        fields = list(rows[0].keys())
    rows[0]["margin_k"] = "999.0"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "margin mismatch" in completed.stderr
