"""AUV baseline, requirement and traceability checks for Project 04."""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "11-configuration-and-toolchain" / "scripts" / "validate_baseline.py"


def _run_validator(project_root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--project-root", str(project_root)],
        capture_output=True,
        text=True,
        check=False,
    )


def test_baseline_validation_passes() -> None:
    completed = _run_validator(PROJECT_ROOT)
    assert completed.returncode == 0, completed.stderr
    assert "AUV baseline validation passed." in completed.stdout


def test_requirement_counts_and_traceability() -> None:
    with (PROJECT_ROOT / "01-requirements/traceability/traceability.csv").open(
        encoding="utf-8", newline=""
    ) as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 24
    assert all(row["swr_ids"] for row in rows)
    assert all(row["saf_ids"] for row in rows)
    swr = {item for row in rows for item in row["swr_ids"].split(";") if item}
    saf = {item for row in rows for item in row["saf_ids"].split(";") if item}
    assert len(swr) == 18
    assert len(saf) == 12


def test_payload_gate_is_single_and_fail_closed() -> None:
    data = json.loads(
        (PROJECT_ROOT / "02-architecture/state-machines/state_machines.json").read_text(
            encoding="utf-8"
        )
    )
    machines = data["state_machines"]
    payload = [machine for machine in machines if machine["id"] == "SM-PAY-001"]
    assert len(payload) == 1
    assert payload[0]["states"][0] == "SAFE"
    assert "FAULT_LOCKED" in payload[0]["states"]
    assert len(payload[0]["release_interlocks"]) == 10


def test_forbidden_identifier_is_rejected(tmp_path: Path) -> None:
    project = tmp_path / "project"
    shutil.copytree(
        PROJECT_ROOT,
        project,
        ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".mypy_cache"),
    )
    readme = project / "README.md"
    readme.write_text(
        readme.read_text(encoding="utf-8") + "\n." + "wea" + "pon" + ".\n", encoding="utf-8"
    )
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "forbidden identifier" in completed.stderr
