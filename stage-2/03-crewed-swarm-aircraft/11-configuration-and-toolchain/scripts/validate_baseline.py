#!/usr/bin/env python3
"""Validate the P0/P1 baseline structure and safety boundary for Project 03."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Sequence

PROJECT_ROOT = Path(__file__).resolve().parents[2]

REQUIRED_DOCS: tuple[str, ...] = (
    "README.md",
    "CHANGELOG.md",
    "00-program-management/roadmap/roadmap.md",
    "00-program-management/risk-register/risk_register.md",
    "00-program-management/traceability/traceability_matrix.csv",
    "00-program-management/decisions/ADR-0001-product-scope-and-safety-boundary.md",
    "00-program-management/decisions/ADR-0002-payload-release-and-crew-authority.md",
    "01-requirements/conops/conops.md",
    "01-requirements/system-requirements/system_requirements.md",
    "01-requirements/software-requirements/software_requirements.md",
    "01-requirements/safety-requirements/safety_requirements.md",
    "01-requirements/acceptance-criteria/acceptance_criteria.md",
    "01-requirements/v-model/v_model_gates.md",
)
REQUIRED_DIRS: tuple[str, ...] = (
    "00-program-management",
    "01-requirements",
    "02-architecture",
    "03-flight-dynamics-and-aerodynamics",
    "04-propulsion-power-and-environment",
    "05-sensors-and-embedded-software",
    "06-estimation-and-sensor-fusion",
    "07-guidance-navigation-control",
    "08-mission-autonomy-and-crew-station",
    "09-verification-and-validation",
    "10-safety-and-security",
    "11-configuration-and-toolchain",
    "12-results-and-evidence",
    "13-assurance-hardening",
    "14-external-validation-readiness",
)
REQUIRED_BOUNDARY_PHRASES: dict[str, tuple[str, ...]] = {
    "00-program-management/decisions/ADR-0001-product-scope-and-safety-boundary.md": (
        "out of scope",
        "weapon",
        "targeting",
        "no excluded functionality",
        "civil",
        "payload release",
        "crewed",
    ),
    "00-program-management/decisions/ADR-0002-payload-release-and-crew-authority.md": (
        "single release gate",
        "fail-closed",
        "physical safe/arm",
        "crew hitl approval",
        "no second path",
        "latch-out",
        "swarm",
    ),
    "01-requirements/conops/conops.md": (
        "not a weapon system",
        "no weapon",
        "no excluded interface",
        "crew",
        "payload",
        "friendly",
        "human-in-the-loop",
        "explosive",
    ),
    "01-requirements/system-requirements/system_requirements.md": (
        "no excluded interface",
        "fail-closed",
        "crew",
        "payload release",
    ),
    "README.md": (
        "not a weapon system",
        "civil",
        "crewed",
        "payload",
        "no excluded",
    ),
}
FORBIDDEN_FRAGMENTS: tuple[tuple[str, ...], ...] = (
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
    rf"(?:^|[._-])({'|'.join(''.join(parts) for parts in FORBIDDEN_FRAGMENTS)})(?:[._-]|$)",
    re.IGNORECASE,
)
BACKTICK_RE = re.compile(r"(?<!`)`([^`\n]+)`(?!`)")
SYS_DEF_RE = re.compile(r"^\|\s*(SYS-[A-Z]+-\d{3})\s*\|", re.MULTILINE)
RISK_ROW_RE = re.compile(r"^\| (RISK-\d{3}) \|", re.MULTILINE)


def validate(project_root: Path) -> list[str]:
    errors: list[str] = []
    for relative in REQUIRED_DOCS:
        if not (project_root / relative).is_file():
            errors.append(f"Missing required document: {relative}")
    for relative in REQUIRED_DIRS:
        if not (project_root / relative).is_dir():
            errors.append(f"Missing phase directory: {relative}")

    for relative, phrases in REQUIRED_BOUNDARY_PHRASES.items():
        path = project_root / relative
        if not path.is_file():
            continue
        lowered = path.read_text(encoding="utf-8", errors="replace").lower()
        for phrase in phrases:
            if phrase.lower() not in lowered:
                errors.append(f"{relative}: missing boundary statement '{phrase}'")

    roadmap_path = project_root / "00-program-management/roadmap/roadmap.md"
    if roadmap_path.is_file():
        roadmap = roadmap_path.read_text(encoding="utf-8", errors="replace")
        for phase in ("P0", "P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10"):
            row = next(
                (line for line in roadmap.splitlines() if line.startswith(f"| {phase} |")),
                "",
            )
            if "Complete" not in row:
                errors.append(f"Roadmap: {phase} is not marked Complete")
        for number in range(11, 13):
            phase = f"P{number}"
            row = next(
                (line for line in roadmap.splitlines() if line.startswith(f"| {phase} |")),
                "",
            )
            if "Planned" not in row:
                errors.append(f"Roadmap: {phase} is not marked Planned")

    risk_path = project_root / "00-program-management/risk-register/risk_register.md"
    if risk_path.is_file():
        risks = RISK_ROW_RE.findall(risk_path.read_text(encoding="utf-8", errors="replace"))
        expected = [f"RISK-{number:03d}" for number in range(1, 25)]
        if risks != expected:
            errors.append(f"Risk register: expected 24 contiguous risks, found {len(risks)}")

    matrix_path = project_root / "00-program-management/traceability/traceability_matrix.csv"
    if matrix_path.is_file():
        lines = [
            line
            for line in matrix_path.read_text(encoding="utf-8", errors="replace").splitlines()
            if line.strip()
        ]
        if len(lines) - 1 != 36:
            errors.append(f"Traceability matrix: expected 36 SYS rows, found {len(lines) - 1}")

    srs_path = project_root / "01-requirements/system-requirements/system_requirements.md"
    if srs_path.is_file() and matrix_path.is_file():
        sys_defs = set(SYS_DEF_RE.findall(srs_path.read_text(encoding="utf-8")))
        matrix_ids = {
            line.split(",")[0]
            for line in matrix_path.read_text(encoding="utf-8").splitlines()[1:]
            if line.strip()
        }
        if sys_defs != matrix_ids:
            errors.append(
                "System requirement IDs do not match the traceability matrix: "
                f"doc-only={sorted(sys_defs - matrix_ids)} "
                f"matrix-only={sorted(matrix_ids - sys_defs)}"
            )

    scanned = [
        *REQUIRED_DOCS,
        "00-program-management/decisions/ADR-0001-product-scope-and-safety-boundary.md",
        "00-program-management/decisions/ADR-0002-payload-release-and-crew-authority.md",
    ]
    for relative in sorted(set(scanned)):
        path = project_root / relative
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for token in BACKTICK_RE.findall(text):
            if FORBIDDEN_IDENTIFIER_RE.search(token):
                errors.append(f"{relative}: forbidden identifier token in `{token}`")
    return errors


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project-root",
        type=Path,
        default=PROJECT_ROOT,
        help="Project 03 root directory (defaults to the path derived from this script).",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    errors = validate(args.project_root)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("Baseline and boundary validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
