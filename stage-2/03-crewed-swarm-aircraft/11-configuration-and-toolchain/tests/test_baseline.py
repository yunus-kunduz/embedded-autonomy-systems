"""Baseline completeness and safety-boundary checks for Project 03."""

from __future__ import annotations

import csv
import importlib.util
import io
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "11-configuration-and-toolchain" / "scripts" / "validate_baseline.py"

SYS_ROW_RE = re.compile(r"^\|\s*(SYS-[A-Z]+-\d{3})\s*\|", re.MULTILINE)
SWR_ROW_RE = re.compile(r"^\|\s*(SWR-[A-Z]+-\d{3})\s*\|", re.MULTILINE)
SAF_ROW_RE = re.compile(r"^\|\s*(SAF-\d{3})\s*\|", re.MULTILINE)


def _run_validator(project_root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--project-root", str(project_root)],
        capture_output=True,
        text=True,
        check=False,
    )


def _load_validator() -> Any:
    spec = importlib.util.spec_from_file_location("validate_baseline", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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


def test_baseline_and_boundary_validation_passes() -> None:
    completed = _run_validator(PROJECT_ROOT)
    assert completed.returncode == 0, completed.stderr
    assert "Baseline and boundary validation passed." in completed.stdout


def test_requirement_counts_categories_and_matrix_links() -> None:
    sys_doc = (
        PROJECT_ROOT / "01-requirements/system-requirements/system_requirements.md"
    ).read_text(encoding="utf-8")
    swr_doc = (
        PROJECT_ROOT / "01-requirements/software-requirements/software_requirements.md"
    ).read_text(encoding="utf-8")
    saf_doc = (
        PROJECT_ROOT / "01-requirements/safety-requirements/safety_requirements.md"
    ).read_text(encoding="utf-8")
    sys_ids = SYS_ROW_RE.findall(sys_doc)
    swr_ids = SWR_ROW_RE.findall(swr_doc)
    saf_ids = SAF_ROW_RE.findall(saf_doc)

    assert len(sys_ids) == 36
    assert len(swr_ids) == 33
    assert len(saf_ids) == 23
    assert {item.split("-")[1] for item in sys_ids} == {
        "PLT",
        "PRP",
        "NAV",
        "GNC",
        "SWM",
        "COM",
        "HMI",
        "AUT",
        "ENV",
        "OPS",
        "SEC",
    }

    rows = list(
        csv.DictReader(
            io.StringIO(
                (
                    PROJECT_ROOT / "00-program-management/traceability/traceability_matrix.csv"
                ).read_text(encoding="utf-8")
            )
        )
    )
    assert len(rows) == 36
    matrix_swr: set[str] = set()
    matrix_saf: set[str] = set()
    for row in rows:
        assert row["software_requirements"], f"{row['sys_id']} has no SWR link"
        assert row["safety_requirements"], f"{row['sys_id']} has no SAF link"
        matrix_swr.update(
            token.strip() for token in row["software_requirements"].split(";") if token.strip()
        )
        matrix_saf.update(
            token.strip() for token in row["safety_requirements"].split(";") if token.strip()
        )
    assert matrix_swr == set(swr_ids)
    assert matrix_saf == set(saf_ids)


def test_risk_register_is_contiguous() -> None:
    text = (PROJECT_ROOT / "00-program-management/risk-register/risk_register.md").read_text(
        encoding="utf-8"
    )
    ids = re.findall(r"^\| (RISK-\d{3}) \|", text, re.MULTILINE)
    assert ids == [f"RISK-{number:03d}" for number in range(1, 25)]


def test_forbidden_identifier_regex_blocks_prohibited_tokens() -> None:
    module = _load_validator()
    pattern = getattr(module, "FORBIDDEN_IDENTIFIER_RE")
    assert isinstance(pattern, re.Pattern)
    forbidden = (
        "mine.release",
        "landmine.place",
        "pyro.trigger",
        "pyrotechnic.release",
        "explosive.arm",
        "incendiary.cartridge",
        "weapon.fire",
        "effector.activate",
        "targeting.lock",
        "engagement.start",
        "munition.drop",
        "warhead.arm",
        "camo.mode",
        "camouflage.shell",
        "stealth.emission",
        "covert.placement",
    )
    allowed = (
        "payload.release",
        "crew.approve",
        "site.verify",
        "interlock.arm",
        "camera.capture",
        "swarm.coordinate",
        "safe_locked",
        "release_ready",
    )
    for token in forbidden:
        assert pattern.search(token), f"expected forbidden token to be rejected: {token}"
    for token in allowed:
        assert not pattern.search(token), f"expected allowed token to pass: {token}"


def test_removing_boundary_phrase_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    conops = project / "01-requirements/conops/conops.md"
    text = conops.read_text(encoding="utf-8")
    assert "not a weapon system" in text.lower()
    conops.write_text(
        text.replace(
            "It is not a weapon system and has no weapon, effector, targeting, or engagement function.",
            "It has no special functions.",
        ),
        encoding="utf-8",
    )
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "missing boundary statement" in completed.stderr


def test_missing_phase_directory_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    shutil.rmtree(project / "07-guidance-navigation-control")
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "Missing phase directory: 07-guidance-navigation-control" in completed.stderr
