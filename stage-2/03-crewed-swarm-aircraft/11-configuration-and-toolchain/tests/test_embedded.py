"""Sensors, avionics and embedded-software checks for Project 03 P5."""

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
SCRIPT = PROJECT_ROOT / "11-configuration-and-toolchain" / "scripts" / "validate_embedded.py"
P5 = Path("05-sensors-and-embedded-software")
DATA = P5 / "data"
HOST_REPORT = P5 / "firmware/reports/host_verification.json"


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
    return _load_json(PROJECT_ROOT / DATA / "p5_parameters.json")


def _results() -> dict[str, Any]:
    return _load_json(PROJECT_ROOT / DATA / "p5_analysis_results.json")


def _host() -> dict[str, Any]:
    return _load_json(PROJECT_ROOT / HOST_REPORT)


def test_embedded_validation_passes() -> None:
    completed = _run_validator(PROJECT_ROOT)
    assert completed.returncode == 0, completed.stderr
    assert "Embedded control validation passed." in completed.stdout


def test_host_verification_is_clean_and_target_blocked() -> None:
    host = _host()
    assert host["build"]["result"] == "PASS"
    assert host["tests"]["result"] == "PASS"
    assert host["tests"]["failures"] == 0
    assert host["tests"]["checks"] >= 300
    assert host["static_analysis"]["result"] == "PASS"
    assert host["ubsan"]["result"] == "PASS"
    assert host["coverage"]["line_percent"] >= 90.0
    assert host["coverage"]["branch_taken_percent"] >= 70.0
    assert host["stack_usage"]["max_stack_bytes"] <= 4096
    assert host["rule_scan"]["result"] == "PASS"
    assert host["rule_scan"]["forbidden_identifiers"] == 0
    assert not host["rule_scan"]["unauthorized_calls"]
    assert host["target_build"]["result"] == "BLOCKED_NOT_EXECUTED"


def test_payload_gate_is_sole_energy_caller() -> None:
    rule_scan = _host()["rule_scan"]
    rail_callers = rule_scan["callers"]["csa_hal_release_rail_set"]
    cell_callers = rule_scan["callers"]["csa_hal_set_cell_driver"]
    assert "src/payload_gate.c" in rail_callers
    assert "src/payload_gate.c" in cell_callers
    assert set(rail_callers) <= {
        "src/hal_sim.c",
        "src/payload_gate.c",
        "target/hal_target_stm32h7.c",
    }
    assert set(cell_callers) <= {
        "src/hal_sim.c",
        "src/payload_gate.c",
        "target/hal_target_stm32h7.c",
    }


def test_task_timing_recomputed() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p5_task_timing.csv")
    tasks = _params()["tasks"]
    assert len(rows) == 8
    for row, task in zip(rows, tasks):
        period_ms = 1000.0 / float(task["rate_hz"])
        assert abs(float(row["period_ms"]) - period_ms) < 1e-6
        assert (
            abs(float(row["wcet_utilisation"]) - float(task["wcet_us"]) / (period_ms * 1000.0))
            < 1e-4
        )
        assert int(row["headroom_us"]) > 0
    assert sum(float(row["wcet_utilisation"]) for row in rows) < 0.5


def test_ipc_contract() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p5_ipc_contract.csv")
    assert len(rows) == 6
    for row in rows:
        assert int(row["timeout_ms"]) > 0
        assert int(row["bandwidth_bit_s"]) == int(row["bytes"]) * 8 * int(row["rate_hz"])


def test_memory_map_has_no_heap() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p5_memory_map.csv")
    assert len(rows) == 6
    for row in rows:
        assert int(row["used_kib"]) <= int(row["capacity_kib"])
        if row["region"] == "HEAP":
            assert int(row["capacity_kib"]) == 0


def test_sensor_suite() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p5_sensor_suite.csv")
    assert len(rows) == 12
    assert len({row["sensor"] for row in rows}) == 12
    assert all(row["failure_mode"] and row["fusion_role"] for row in rows)


def test_boundary_and_traceability() -> None:
    boundary = _load_json(PROJECT_ROOT / DATA / "p5_boundary_scan.json")
    assert boundary["passes"] is True
    assert boundary["forbidden_identifier_hits"] == 0
    assert boundary["payload_gate_machines"] == 1
    assert boundary["target_build_result"] == "BLOCKED_NOT_EXECUTED"
    assert boundary["bench_or_field_evidence"] == "NONE"
    assert len(boundary["checks"]) == 10
    assert all(check["passes"] for check in boundary["checks"])
    traces = _read_csv(PROJECT_ROOT / DATA / "p5_traceability.csv")
    assert len(traces) == 12
    for row in traces:
        assert (PROJECT_ROOT / row["source_path"]).is_file()
        assert row["sys_ids"] and row["saf_ids"]


def test_provenance_chain() -> None:
    provenance = _load_json(PROJECT_ROOT / DATA / "p5_provenance.json")
    hashes = provenance["hashes"]
    for key, relative in (
        ("parameters", DATA / "p5_parameters.json"),
        ("analysis_script", P5 / "analysis/run_p5_analysis.py"),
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


def test_tampered_task_utilisation_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    path = project / DATA / "p5_task_timing.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
        fields = list(rows[0].keys())
    rows[0]["wcet_utilisation"] = "0.9999"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "utilisation mismatch" in completed.stderr
