#!/usr/bin/env python3
"""Validate the Project 03 P12 external-validation readiness package."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Sequence

PROJECT_ROOT = Path(__file__).resolve().parents[2]
P12 = Path("14-external-validation-readiness")
DATA = P12 / "data"
VERIFICATION = P12 / "verification"
READINESS = P12 / "readiness"
RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"

REQUIRED_FILES: tuple[str, ...] = (
    f"{P12}/README.md",
    f"{P12}/analysis/run_p12_analysis.py",
    f"{DATA}/p12_parameters.json",
    f"{DATA}/p12_analysis_results.json",
    f"{DATA}/p12_provenance.json",
    f"{DATA}/p12_boundary_scan.json",
    f"{DATA}/p12_campaign_plan.csv",
    f"{DATA}/p12_toolchain_plan.csv",
    f"{DATA}/p12_security_roadmap.csv",
    f"{DATA}/p12_regulatory_actions.csv",
    f"{DATA}/p12_readiness_gates.csv",
    f"{DATA}/p12_readiness_evaluation.json",
    f"{VERIFICATION}/p12_external_validation_report.md",
    f"{READINESS}/p12_readiness_report.md",
)

REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    f"{P12}/README.md": (
        "## Honesty boundary",
        "## Scope boundary",
        "## Generated outputs",
        "## Verified results",
        "## Reproduce",
        "## Limitations and external actions",
    ),
    f"{VERIFICATION}/p12_external_validation_report.md": (
        "## Method",
        "## Campaign dossiers",
        "## Security remediation roadmap",
        "## Readiness gates",
        "## Honesty statement",
    ),
    f"{READINESS}/p12_readiness_report.md": ("## Honesty statement",),
}

REQUIRED_PHRASES: dict[str, tuple[str, ...]] = {
    f"{P12}/README.md": (
        "planning only",
        "no certification",
        "no airworthiness",
        "bench_or_field_evidence=none",
        "not_executed",
    ),
    f"{VERIFICATION}/p12_external_validation_report.md": (
        "planning only",
        "no certification",
        "no airworthiness",
        "single payload gate",
    ),
    f"{READINESS}/p12_readiness_report.md": (
        "blocked external",
        "no certification",
        "no compliance",
        "payload_gate.c",
    ),
}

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


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _expect(errors: list[str], condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def _load_json_object(path: Path, label: str, errors: list[str]) -> dict[str, Any] | None:
    if not path.is_file():
        errors.append(f"missing {label}")
        return None
    loaded: object = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        errors.append(f"{label}: expected JSON object")
        return None
    return loaded


def _read_csv_rows(path: Path, label: str, errors: list[str]) -> list[dict[str, str]] | None:
    if not path.is_file():
        errors.append(f"missing {label}")
        return None
    with path.open(encoding="utf-8", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def _tree_files(root: Path) -> list[Path]:
    return [
        p.relative_to(root)
        for p in sorted(root.rglob("*"))
        if p.is_file() and "__pycache__" not in p.parts
    ]


def _split(value: str) -> list[str]:
    return [token.strip() for token in value.split(";") if token.strip()]


def _validate_docs(project_root: Path, errors: list[str]) -> None:
    for relative in REQUIRED_FILES:
        if not (project_root / relative).is_file():
            errors.append(f"missing required P12 file: {relative}")
    for relative, headings in REQUIRED_HEADINGS.items():
        path = project_root / relative
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for heading in headings:
            if heading not in text:
                errors.append(f"{relative}: missing heading '{heading}'")
    for relative, phrases in REQUIRED_PHRASES.items():
        path = project_root / relative
        if not path.is_file():
            continue
        lowered = path.read_text(encoding="utf-8", errors="replace").lower()
        for phrase in phrases:
            if phrase.lower() not in lowered:
                errors.append(f"{relative}: missing required phrase '{phrase}'")


def _validate_parameters(params: dict[str, Any], errors: list[str]) -> None:
    _expect(
        errors,
        params.get("schema_version") == "1.0"
        and params.get("phase") == "P12"
        and params.get("revision") == "P12-RevA"
        and params.get("baseline_date") == "2026-12-20",
        "p12_parameters.json: unexpected schema, phase, revision or date",
    )
    _expect(
        errors,
        params.get("status") == "HOST_REFERENCE_PLANNING_ONLY_NOT_EXECUTED"
        and params.get("disposition")
        == "EXTERNAL_VALIDATION_READINESS_PACKAGE_COMPLETE_EXECUTION_BLOCKED",
        "p12_parameters.json: unexpected status or disposition",
    )
    safety = params.get("safety")
    _expect(
        errors,
        isinstance(safety, dict) and len(safety) == 12 and all(v is True for v in safety.values()),
        "p12_parameters.json: expected 12 true safety flags",
    )
    scope = params.get("scope")
    _expect(
        errors,
        isinstance(scope, dict)
        and scope.get("release_authority") == RELEASE_AUTHORITY
        and scope.get("certification_claimed") is False
        and scope.get("airworthiness_claimed") is False
        and scope.get("operational_release_authorized") is False,
        "p12_parameters.json: scope honesty fields are wrong",
    )


def _validate_campaigns(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p12_campaign_plan.csv", "p12_campaign_plan.csv", errors
    )
    if rows is None:
        return
    physical = {
        row["card_id"]
        for row in _read_csv_rows(
            project_root / "09-verification-and-validation/data/p9_test_cards.csv",
            "P9 cards",
            errors,
        )
        or []
        if row["status"] == "NOT_EXECUTED"
    }
    _expect(errors, len(rows) == 22, "p12_campaign_plan.csv: expected 22 rows")
    _expect(
        errors,
        {row["card_id"] for row in rows} == physical,
        "campaigns do not match the P9 physical cards",
    )
    for row in rows:
        _expect(
            errors,
            row["status"] == "PLANNED_NOT_EXECUTED"
            and row["readiness"] == "EXECUTION_BLOCKED_EXTERNAL"
            and row["execution_claim"] == "False",
            f"{row['card_id']}: campaign is not planned/blocked",
        )
        for key in (
            "facility",
            "article",
            "instrumentation",
            "personnel",
            "approvals",
            "data_package",
            "entry_criteria",
            "exit_criteria",
            "abort_criteria",
            "risk_ids",
            "linked_gap_ids",
        ):
            _expect(errors, bool(row[key].strip()), f"{row['card_id']}: empty {key}")


def _validate_security(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p12_security_roadmap.csv", "p12_security_roadmap.csv", errors
    )
    threats = _read_csv_rows(
        project_root / "10-safety-and-security/data/p10_threat_model.csv", "P10 threats", errors
    )
    if rows is None or threats is None:
        return
    known = {row["threat_id"] for row in threats}
    high = {row["threat_id"] for row in threats if row["residual_band"] == "HIGH"}
    covered = {threat for row in rows for threat in _split(row["threat_ids"])}
    _expect(errors, len(rows) == 6, "p12_security_roadmap.csv: expected 6 actions")
    _expect(errors, covered == known, "security roadmap does not cover all 18 threats")
    _expect(errors, high <= covered, "security roadmap does not cover the residual HIGH threats")
    _expect(
        errors,
        all(row["execution_claim"] == "False" for row in rows),
        "security action claims execution",
    )


def _validate_regulatory(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p12_regulatory_actions.csv", "p12_regulatory_actions.csv", errors
    )
    items = _read_csv_rows(
        project_root / "10-safety-and-security/data/p10_compliance_roadmap.csv",
        "P10 compliance",
        errors,
    )
    if rows is None or items is None:
        return
    known = {row["item_id"] for row in items}
    covered = [item for row in rows for item in _split(row["compliance_item_ids"])]
    _expect(errors, len(rows) == 15, "p12_regulatory_actions.csv: expected 15 actions")
    _expect(
        errors,
        sum(1 for row in rows if row["action_type"] == "COMPLIANCE_ITEMS") == 10,
        "expected 10 compliance-domain actions",
    )
    _expect(
        errors,
        sum(1 for row in rows if row["action_type"] == "PROGRAMME_ACTION") == 5,
        "expected 5 programme actions",
    )
    _expect(
        errors,
        set(covered) == known and all(covered.count(item) == 1 for item in set(covered)),
        "compliance items are not covered exactly once",
    )
    _expect(
        errors,
        any(row["action_id"] == "EXA-11" for row in rows),
        "independent review action EXA-11 missing",
    )
    _expect(
        errors,
        all(row["execution_claim"] == "False" for row in rows),
        "regulatory action claims execution",
    )


def _validate_readiness(project_root: Path, errors: list[str]) -> None:
    gates = _read_csv_rows(
        project_root / DATA / "p12_readiness_gates.csv", "p12_readiness_gates.csv", errors
    )
    evaluation = _load_json_object(
        project_root / DATA / "p12_readiness_evaluation.json",
        "p12_readiness_evaluation.json",
        errors,
    )
    if gates is None or evaluation is None:
        return
    _expect(
        errors,
        [row["gate_id"] for row in gates] == [f"P12-G{index}" for index in range(1, 9)],
        "p12_readiness_gates.csv: unexpected gate IDs",
    )
    _expect(
        errors,
        evaluation.get("gate_counts")
        == {"BLOCKED_EXTERNAL": 2, "PASS_REFERENCE": 1, "PLANNING_COMPLETE_EXECUTION_BLOCKED": 5},
        f"unexpected gate counts {evaluation.get('gate_counts')}",
    )
    _expect(
        errors,
        evaluation.get("checks_total") == 10
        and evaluation.get("checks_passed") == 10
        and evaluation.get("all_passed") is True,
        "readiness checks did not all pass",
    )
    for key in (
        "external_validation_executed",
        "operational_release_authorized",
        "certification_claimed",
        "airworthiness_claimed",
    ):
        _expect(errors, evaluation.get(key) is False, f"readiness {key} must be false")


def _validate_boundary_and_provenance(project_root: Path, errors: list[str]) -> None:
    boundary = _load_json_object(
        project_root / DATA / "p12_boundary_scan.json", "p12_boundary_scan.json", errors
    )
    if boundary is not None:
        _expect(errors, boundary.get("passes") is True, "p12_boundary_scan.json: did not pass")
        _expect(
            errors,
            boundary.get("forbidden_identifier_hits") == 0,
            "p12_boundary_scan.json: forbidden hits",
        )
        _expect(
            errors,
            boundary.get("payload_gate_machines") == 1,
            "p12_boundary_scan.json: payload gate machines",
        )
        _expect(
            errors,
            boundary.get("bench_or_field_evidence") == "NONE",
            "p12_boundary_scan.json: bench/field evidence",
        )
        checks = boundary.get("checks")
        _expect(
            errors,
            isinstance(checks, list)
            and len(checks) == 8
            and all(c.get("passes") is True for c in checks),
            "p12_boundary_scan.json: expected 8 passing checks",
        )
    provenance = _load_json_object(
        project_root / DATA / "p12_provenance.json", "p12_provenance.json", errors
    )
    if provenance is None:
        return
    hashes = provenance.get("hashes")
    if not isinstance(hashes, dict):
        errors.append("p12_provenance.json: missing hashes")
        return
    for key, relative in (
        ("parameters", DATA / "p12_parameters.json"),
        ("analysis_script", P12 / "analysis/run_p12_analysis.py"),
    ):
        entry = hashes.get(key)
        path = project_root / relative
        _expect(
            errors,
            isinstance(entry, dict)
            and entry.get("sha256") == _sha256(path)
            and entry.get("path") == relative.as_posix(),
            f"p12_provenance.json: {key} hash not current",
        )
    for group in ("inputs", "outputs"):
        entries = hashes.get(group)
        _expect(
            errors,
            isinstance(entries, list) and bool(entries),
            f"p12_provenance.json: missing {group}",
        )
        if not isinstance(entries, list):
            continue
        for entry in entries:
            path = project_root / str(entry["path"])
            _expect(
                errors,
                path.is_file() and entry.get("sha256") == _sha256(path),
                f"p12_provenance.json: {group} hash not current for {entry.get('path')}",
            )


def _validate_regeneration(project_root: Path, errors: list[str]) -> None:
    generator_rel = P12 / "analysis/run_p12_analysis.py"
    generator = project_root / generator_rel
    if not generator.is_file():
        errors.append("cannot regenerate: P12 analysis generator is missing")
        return
    with tempfile.TemporaryDirectory(prefix="p12_validate_") as tmp:
        tmp_project = Path(tmp) / "project"
        try:
            shutil.copytree(
                project_root,
                tmp_project,
                ignore=shutil.ignore_patterns(
                    "__pycache__", ".git", ".mypy_cache", ".pytest_cache", ".ruff_cache", "build"
                ),
            )
        except OSError as exc:
            errors.append(f"cannot copy project for regeneration ({exc})")
            return
        try:
            proc = subprocess.run(
                [sys.executable, str(tmp_project / generator_rel)],
                cwd=tmp_project,
                capture_output=True,
                text=True,
                timeout=300,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            errors.append(f"regeneration execution failed ({exc})")
            return
        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout).strip().splitlines()
            errors.append(
                "deterministic regeneration failed: " + (detail[-1] if detail else "no output")
            )
            return
        committed_root = project_root / P12
        generated_root = tmp_project / P12
        for relative in sorted(set(_tree_files(committed_root)) & set(_tree_files(generated_root))):
            if relative.suffix == ".pyc":
                continue
            if (committed_root / relative).read_bytes() != (generated_root / relative).read_bytes():
                errors.append(f"deterministic regeneration mismatch: {P12}/{relative.as_posix()}")


def validate(project_root: Path) -> list[str]:
    errors: list[str] = []
    _validate_docs(project_root, errors)
    params = _load_json_object(
        project_root / DATA / "p12_parameters.json", "p12_parameters.json", errors
    )
    results = _load_json_object(
        project_root / DATA / "p12_analysis_results.json", "p12_analysis_results.json", errors
    )
    if params is None:
        _validate_regeneration(project_root, errors)
        return errors
    _validate_parameters(params, errors)
    if results is None:
        _validate_regeneration(project_root, errors)
        return errors
    _expect(
        errors,
        results.get("phase") == "P12"
        and results.get("revision") == "P12-RevA"
        and results.get("overall") == OVERALL
        and results.get("claim_status") == CLAIM_STATUS
        and results.get("release_authority") == RELEASE_AUTHORITY,
        "p12_analysis_results.json: unexpected metadata",
    )
    _validate_campaigns(project_root, errors)
    _validate_security(project_root, errors)
    _validate_regulatory(project_root, errors)
    _validate_readiness(project_root, errors)
    _validate_boundary_and_provenance(project_root, errors)
    _validate_regeneration(project_root, errors)
    return errors


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project-root", type=Path, default=PROJECT_ROOT, help="Project 03 root directory."
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    errors = validate(args.project_root)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("External-validation readiness validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
