#!/usr/bin/env python3
"""Validate the Project 04 AUV baseline, requirements and traceability."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Sequence

PROJECT_ROOT = Path(__file__).resolve().parents[2]

REQUIRED_DIRS: tuple[str, ...] = (
    "00-program-management/decisions",
    "00-program-management/risk-register",
    "00-program-management/roadmap",
    "01-requirements/conops",
    "01-requirements/system-requirements",
    "01-requirements/software-requirements",
    "01-requirements/safety-requirements",
    "01-requirements/acceptance-criteria",
    "01-requirements/traceability",
    "02-architecture/system-architecture",
    "02-architecture/icd",
    "02-architecture/state-machines",
    "02-architecture/standards",
    "08-mission-and-swarm/swarm",
    "08-mission-and-swarm/tests",
    "11-configuration-and-toolchain/scripts",
    "11-configuration-and-toolchain/tests",
)
REQUIRED_FILES: tuple[str, ...] = (
    "README.md",
    "Makefile",
    "00-program-management/decisions/ADR-0001-scope-and-safety-boundary.md",
    "00-program-management/decisions/ADR-0002-swarm-role-and-underwater-lost-link.md",
    "00-program-management/roadmap/roadmap.md",
    "00-program-management/risk-register/risk_register.md",
    "01-requirements/conops/conops.md",
    "01-requirements/system-requirements/system_requirements.md",
    "01-requirements/software-requirements/software_requirements.md",
    "01-requirements/safety-requirements/safety_requirements.md",
    "01-requirements/acceptance-criteria/acceptance_criteria.md",
    "01-requirements/traceability/traceability.csv",
    "02-architecture/system-architecture/system_architecture.md",
    "02-architecture/icd/icd.md",
    "02-architecture/state-machines/state_machines.json",
    "02-architecture/standards/standards_baseline.md",
    "08-mission-and-swarm/swarm/auv_link.py",
    "08-mission-and-swarm/tests/test_auv_link.py",
)
SYS_RE = re.compile(r"^\|\s*(SYS-[A-Z]{3}-\d{3})\s*\|", re.MULTILINE)
SWR_RE = re.compile(r"^\|\s*(SWR-[A-Z]{3}-\d{3})\s*\|", re.MULTILINE)
SAF_RE = re.compile(r"^\|\s*(SAF-\d{3})\s*\|", re.MULTILINE)
EXPECTED = {"SYS": 24, "SWR": 18, "SAF": 12}

_FORBIDDEN_FRAGMENTS: tuple[tuple[str, ...], ...] = (
    ("mine",),
    ("land", "mine"),
    ("py", "ro"),
    ("pyro", "technic"),
    ("explo", "sive"),
    ("incen", "diary"),
    ("wea", "pon"),
    ("effec", "tor"),
    ("target", "ing"),
    ("engage", "ment"),
    ("muni", "tion"),
    ("war", "head"),
    ("ca", "mo"),
    ("camo", "uflage"),
    ("steal", "th"),
    ("co", "vert"),
)
FORBIDDEN_IDENTIFIER_RE = re.compile(
    rf"(?:^|[._-])({'|'.join(''.join(parts) for parts in _FORBIDDEN_FRAGMENTS)})(?:[._-]|$)",
    re.IGNORECASE,
)
TEXT_SUFFIXES = {".md", ".py", ".json", ".csv", ".c", ".h", ".txt"}
PHASE_RESULTS: tuple[str, ...] = (
    "03-mechanical-and-hydrodynamics/data/p3_results.json",
    "04-power-and-energy/data/p4_results.json",
    "06-navigation-and-fusion/data/p6_results.json",
    "07-guidance-and-control/data/p7_results.json",
    "09-verification-and-validation/data/p9_results.json",
    "10-safety-and-security/data/p10_results.json",
    "13-assurance-hardening/data/p11_results.json",
    "14-external-validation-readiness/data/p12_results.json",
)


def _ids(text: str, pattern: re.Pattern[str]) -> list[str]:
    return pattern.findall(text)


def _unique(errors: list[str], label: str, values: list[str], expected: int) -> list[str]:
    if len(values) != expected:
        errors.append(f"{label}: expected {expected} entries, found {len(values)}")
    if len(set(values)) != len(values):
        errors.append(f"{label}: duplicate identifiers")
    return values


def _scan_forbidden(root: Path, errors: list[str]) -> int:
    hits = 0
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix not in TEXT_SUFFIXES:
            continue
        if "__pycache__" in path.parts:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in FORBIDDEN_IDENTIFIER_RE.finditer(text):
            hits += 1
            errors.append(f"forbidden identifier {match.group(0)!r} in {path.relative_to(root)}")
    return hits


def validate(project_root: Path) -> list[str]:
    errors: list[str] = []
    for relative in REQUIRED_DIRS:
        if not (project_root / relative).is_dir():
            errors.append(f"missing directory: {relative}")
    for relative in REQUIRED_FILES:
        if not (project_root / relative).is_file():
            errors.append(f"missing file: {relative}")
    if errors:
        return errors

    sys_ids = _unique(
        errors,
        "system requirements",
        _ids(
            (project_root / "01-requirements/system-requirements/system_requirements.md").read_text(
                encoding="utf-8"
            ),
            SYS_RE,
        ),
        EXPECTED["SYS"],
    )
    swr_ids = _unique(
        errors,
        "software requirements",
        _ids(
            (
                project_root / "01-requirements/software-requirements/software_requirements.md"
            ).read_text(encoding="utf-8"),
            SWR_RE,
        ),
        EXPECTED["SWR"],
    )
    saf_ids = _unique(
        errors,
        "safety requirements",
        _ids(
            (project_root / "01-requirements/safety-requirements/safety_requirements.md").read_text(
                encoding="utf-8"
            ),
            SAF_RE,
        ),
        EXPECTED["SAF"],
    )

    with (project_root / "01-requirements/traceability/traceability.csv").open(
        encoding="utf-8", newline=""
    ) as handle:
        rows = [dict(row) for row in csv.DictReader(handle)]
    if [row["sys_id"] for row in rows] != sys_ids:
        errors.append("traceability: SYS order or coverage differs from the requirement document")
    swr_refs: set[str] = set()
    saf_refs: set[str] = set()
    for row in rows:
        row_swr = [item for item in row["swr_ids"].split(";") if item]
        row_saf = [item for item in row["saf_ids"].split(";") if item]
        if not row_swr:
            errors.append(f"traceability: {row['sys_id']} has no SWR")
        if not row_saf:
            errors.append(f"traceability: {row['sys_id']} has no SAF")
        for item in row_swr:
            if item not in swr_ids:
                errors.append(f"traceability: unknown SWR {item}")
            swr_refs.add(item)
        for item in row_saf:
            if item not in saf_ids:
                errors.append(f"traceability: unknown SAF {item}")
            saf_refs.add(item)
    for item in swr_ids:
        if item not in swr_refs:
            errors.append(f"traceability: SWR {item} is not allocated")
    for item in saf_ids:
        if item not in saf_refs:
            errors.append(f"traceability: SAF {item} is not allocated")

    machines = json.loads(
        (project_root / "02-architecture/state-machines/state_machines.json").read_text(
            encoding="utf-8"
        )
    )["state_machines"]
    payload = [m for m in machines if m["id"] == "SM-PAY-001"]
    if len(payload) != 1:
        errors.append("state machines: expected exactly one payload gate machine")
    else:
        if len(payload[0].get("release_interlocks", [])) < 10:
            errors.append("payload gate: fewer than 10 release interlocks")
        if payload[0]["states"][0] != "SAFE" or "RELEASED" not in payload[0]["states"]:
            errors.append("payload gate: states are not fail-closed")
    if len(machines) < 3:
        errors.append("state machines: expected at least three machines")

    readme = (project_root / "README.md").read_text(encoding="utf-8").lower()
    for phrase in ("not certified", "no airworthiness", "planned"):
        if phrase not in readme:
            errors.append(f"README: missing honesty phrase {phrase!r}")

    adapter = (project_root / "08-mission-and-swarm/swarm/auv_link.py").read_text(encoding="utf-8")
    if "UNDERWATER_VEHICLE" not in adapter or "SURFACE" not in adapter:
        errors.append("swarm adapter: missing underwater role or surface lost-link plan")

    for relative in PHASE_RESULTS:
        path = project_root / relative
        if not path.is_file():
            errors.append(f"missing phase results: {relative}")
            continue
        doc = json.loads(path.read_text(encoding="utf-8"))
        checks = doc.get("checks")
        if not isinstance(checks, list) or not checks:
            errors.append(f"{relative}: no checks list")
            continue
        failed = [str(check.get("id")) for check in checks if not check.get("passes")]
        if failed:
            errors.append(f"{relative}: failed checks {failed}")

    _scan_forbidden(project_root, errors)
    return errors


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=PROJECT_ROOT)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    errors = validate(args.project_root)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("AUV baseline validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
