"""Assurance-hardening checks for Project 03 P11."""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "11-configuration-and-toolchain" / "scripts" / "validate_assurance.py"
P11 = Path("13-assurance-hardening")
DATA = P11 / "data"


def _run_validator(project_root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--project-root", str(project_root)],
        capture_output=True,
        text=True,
        check=False,
    )


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def _load_json(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def test_assurance_validation_passes() -> None:
    completed = _run_validator(PROJECT_ROOT)
    assert completed.returncode == 0, completed.stderr
    assert "Assurance hardening validation passed." in completed.stdout


def test_traceability_audit() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p11_traceability_audit.csv")
    assert len(rows) == 92
    assert {row["req_type"] for row in rows} == {"SYS", "SWR", "SAF"}
    assert all(row["disposition"] != "UNEXPLAINED_GAP" for row in rows)
    assert all(row["p9_card"] for row in rows)
    summary = _load_json(PROJECT_ROOT / DATA / "p11_analysis_results.json")["traceability"]
    assert summary["unexplained"] == 0
    assert summary["zero_unexplained"] is True


def test_reference_sbom() -> None:
    doc = _load_json(PROJECT_ROOT / DATA / "p11_sbom.json")
    assert doc["summary"]["components"] == 39
    assert doc["summary"]["supplier_qualified"] is False
    assert doc["summary"]["production_bom"] is False
    assert doc["summary"]["vulnerability_scan"] is False
    assert len(doc["components"]) == 39


def test_update_verifier_decisions() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p11_update_verification.csv")
    decisions = {(row["envelope_id"], row["check"]): row["decision"] for row in rows}
    assert decisions[("UP-01", "SIGNATURE")] == "ACCEPTED"
    assert decisions[("UP-03", "VERSION")] == "ROLLBACK_REJECTED"
    assert decisions[("UP-04", "HASH")] == "HASH_MISMATCH"
    assert decisions[("UP-05", "KEY")] == "REVOKED_KEY_REJECTED"
    assert decisions[("UP-06", "MODE")] == "DEBUG_PATH_REJECTED"
    assert decisions[("UP-07", "SIGNATURE")] == "UNSIGNED_IMAGE_REJECTED"
    assert decisions[("UP-08", "SIGNATURE")] == "INVALID_SIGNATURE"
    summary = _load_json(PROJECT_ROOT / DATA / "p11_analysis_results.json")["update_verification"]
    assert summary["crypto_validation"] is False
    assert summary["hardware_secure_boot_verified"] is False
    assert summary["boot_time_measured"] is False


def test_artifact_index_and_manifest() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p11_artifact_index.csv")
    manifest = _load_json(PROJECT_ROOT / P11 / "release/p11_release_manifest.json")
    assert rows
    assert manifest["artifact_index"]["entry_count"] == len(rows)
    assert manifest["artifact_index"]["total_bytes"] == sum(int(row["bytes"]) for row in rows)
    for key in (
        "operational_release_authorized",
        "release_approved",
        "certification_claimed",
        "airworthiness_claimed",
        "compliance_claimed",
        "crypto_validation",
        "hardware_secure_boot_verified",
        "boot_time_measured",
    ):
        assert manifest["flags"][key] is False


def test_tampered_update_decision_is_rejected(tmp_path: Path) -> None:
    project = tmp_path / "project"
    shutil.copytree(
        PROJECT_ROOT,
        project,
        ignore=shutil.ignore_patterns(
            ".mypy_cache", ".pytest_cache", "__pycache__", ".ruff_cache", "build"
        ),
    )
    path = project / DATA / "p11_update_verification.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
        fields = list(rows[0].keys())
    for row in rows:
        if row["envelope_id"] == "UP-03" and row["check"] == "VERSION":
            row["decision"] = "ACCEPTED"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "rollback not rejected" in completed.stderr
