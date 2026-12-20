"""Architecture baseline checks for Project 03 P2."""

from __future__ import annotations

import csv
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "11-configuration-and-toolchain" / "scripts" / "validate_architecture.py"
ARCH = Path("02-architecture")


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


def _split(value: str) -> list[str]:
    return [token.strip() for token in value.split(";") if token.strip()]


def test_architecture_validation_passes() -> None:
    completed = _run_validator(PROJECT_ROOT)
    assert completed.returncode == 0, completed.stderr
    assert "Architecture validation passed." in completed.stdout


def test_component_traceability_covers_every_requirement() -> None:
    rows = _read_csv(PROJECT_ROOT / ARCH / "traceability/component_traceability.csv")
    assert len(rows) == 36
    assert len({row["component_id"] for row in rows}) == 36
    sys_ids = {item for row in rows for item in _split(row["sys_ids"])}
    swr_ids = {item for row in rows for item in _split(row["swr_ids"])}
    saf_ids = {item for row in rows for item in _split(row["saf_ids"])}
    assert len(sys_ids) == 36
    assert len(swr_ids) == 33
    assert len(saf_ids) == 23
    dal = {row["dal"] for row in rows}
    assert dal <= {"A", "B", "C", "D"}


def test_icd_signal_contract() -> None:
    rows = _read_csv(PROJECT_ROOT / ARCH / "icd/icd_signals.csv")
    assert len(rows) == 49
    assert len({row["signal_id"] for row in rows}) == 49
    by_id = {row["signal_id"]: row for row in rows}
    for signal in ("SIG-030", "SIG-031", "SIG-029"):
        assert by_id[signal]["type"].startswith("Hard-wired")
    for row in rows:
        assert row["fail_safe"]
        assert int(row["timeout_ms"]) >= 0
        if row["rate_hz"] != "0":
            assert int(row["timeout_ms"]) > 0


def test_state_machines_are_well_formed() -> None:
    doc = _load_json(PROJECT_ROOT / ARCH / "state-machines/state_machines.json")
    machines = {item["id"]: item for item in doc["state_machines"]}
    assert set(machines) == {"SM-AUTH-001", "SM-FBW-001", "SM-PG-001", "SM-SWM-001"}
    for machine in machines.values():
        state_ids = {item["id"] for item in machine["states"]}
        for transition in machine["transitions"]:
            assert transition["from"] in state_ids
            assert transition["to"] in state_ids
        for transition in machine["global_transitions"]:
            assert transition["to"] in state_ids
    pg = machines["SM-PG-001"]
    assert len(pg["states"]) == 8
    assert len(pg["transitions"]) == 13
    assert len(pg["global_transitions"]) == 3
    assert len(pg["release_interlocks"]) == 11


def test_emc_matrix_has_no_compliance_claim() -> None:
    rows = _read_csv(PROJECT_ROOT / ARCH / "emc/emc_applicability_matrix.csv")
    assert len(rows) == 13
    statuses = {row["method_id"]: row["project_status"] for row in rows}
    assert statuses["RS105"] == "NOT_APPLICABLE_TAILORED_OUT"
    assert sum(1 for value in statuses.values() if value == "PLANNED_NOT_EXECUTED") == 12
    text = (PROJECT_ROOT / ARCH / "emc/emc_applicability_matrix.md").read_text(encoding="utf-8")
    assert "No EMC compliance is claimed" in text


def test_budgets_close() -> None:
    doc = _load_json(PROJECT_ROOT / ARCH / "budgets/preliminary_budgets.json")
    mtow = float(doc["reference_mtow_kg"])
    mass = doc["mass_breakdown_kg"]
    assert mtow == 26000.0
    assert abs(sum(float(value) for value in mass.values()) - mtow) < 1e-6
    assert abs(float(mass["payload"]) - 5000.0) < 1e-6
    assert abs(float(doc["derived"]["payload_fraction"]) - 5000.0 / 26000.0) < 1e-9
    electrical = doc["electrical"]
    assert electrical["generation_kw"] == 180.0
    assert electrical["generation_kw"] > electrical["continuous_load_kw"]
    assert electrical["generation_kw"] > electrical["peak_load_kw"]


def test_pdr_checklist_complete_with_open_actions() -> None:
    text = (PROJECT_ROOT / ARCH / "pdr/pdr_checklist.md").read_text(encoding="utf-8")
    rows = [line for line in text.splitlines() if re.match(r"^\| \d+ \|", line)]
    assert len(rows) == 20
    assert all("| PASS" in line for line in rows)
    assert text.count("| OA-") == 5


def test_forbidden_identifier_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    target = project / ARCH / "system-architecture/system_architecture.md"
    token = "wea" + "pon" + ".fire"
    target.write_text(
        target.read_text(encoding="utf-8") + f"\n`{token}`\n",
        encoding="utf-8",
    )
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "forbidden identifier" in completed.stderr


def test_missing_architecture_document_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    (project / ARCH / "icd/icd.md").unlink()
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "missing required P2 file" in completed.stderr
