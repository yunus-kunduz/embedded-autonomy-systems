#!/usr/bin/env python3
"""Validate the Project 03 P12 external-validation-readiness package."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Sequence

PROJECT_ROOT = Path(__file__).resolve().parents[2]
P12 = Path("14-external-validation-readiness")
DATA = P12 / "data"
READINESS = P12 / "readiness"
RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"
PRR_RECOMMENDATION = "PRR_NOT_READY_EXTERNAL_EXECUTION_REQUIRED"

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
    f"{DATA}/p12_regulatory_tracker.csv",
    f"{DATA}/p12_readiness_gates.csv",
    f"{DATA}/p12_artifact_index.csv",
    f"{READINESS}/p12_readiness_evaluation.json",
    f"{READINESS}/p12_campaign_dossiers.md",
    f"{READINESS}/p12_prr_input.md",
    f"{READINESS}/p12_external_validation_report.md",
)

REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    f"{P12}/README.md": (
        "## Honesty boundary",
        "## Scope boundary",
        "## Readiness results",
        "## External action areas",
        "## Reproduce",
        "## Limitations and external actions",
    ),
    f"{READINESS}/p12_campaign_dossiers.md": (
        "## Campaign summary",
        "## Campaign dossiers",
        "## Honesty",
    ),
    f"{READINESS}/p12_prr_input.md": (
        "## PRR recommendation",
        "## Readiness gates",
        "## Open risks and external actions",
        "## Honesty",
    ),
    f"{READINESS}/p12_external_validation_report.md": (
        "## Deliverables and computed results",
        "## Honesty statement",
        "## External limitations and next steps",
    ),
}

REQUIRED_PHRASES: dict[str, tuple[str, ...]] = {
    f"{P12}/README.md": (
        "planned_not_executed",
        "no certification",
        "no airworthiness",
        "not authorized",
        "not_executed",
    ),
    f"{READINESS}/p12_campaign_dossiers.md": (
        "no physical evidence",
        "not_executed",
    ),
    f"{READINESS}/p12_prr_input.md": (
        "prr_not_ready_external_execution_required",
        "no release",
    ),
    f"{READINESS}/p12_external_validation_report.md": (
        "planning-only",
        "no certification",
        "no airworthiness",
        "zero external executions",
    ),
}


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
        and params.get("baseline_date") == "2026-12-23",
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
        isinstance(safety, dict) and len(safety) == 18 and all(v is True for v in safety.values()),
        "p12_parameters.json: expected 18 true safety flags",
    )
    scope = params.get("scope")
    _expect(
        errors,
        isinstance(scope, dict)
        and scope.get("release_authority") == RELEASE_AUTHORITY
        and scope.get("certification_claimed") is False
        and scope.get("airworthiness_claimed") is False
        and scope.get("compliance_claimed") is False
        and scope.get("operational_release_authorized") is False,
        "p12_parameters.json: scope honesty fields are wrong",
    )
    prr = params.get("prr")
    _expect(
        errors,
        isinstance(prr, dict)
        and prr.get("recommendation") == PRR_RECOMMENDATION
        and prr.get("operational_release_authorized") is False,
        "p12_parameters.json: PRR honesty fields are wrong",
    )


def _validate_campaigns(
    project_root: Path, params: dict[str, Any], errors: list[str]
) -> dict[str, Any] | None:
    rows = _read_csv_rows(
        project_root / DATA / "p12_campaign_plan.csv", "p12_campaign_plan.csv", errors
    )
    if rows is None:
        return None
    expected = params["expected_counts"]
    _expect(
        errors,
        len(rows) == int(expected["campaigns"]),
        f"campaigns: expected {expected['campaigns']} rows",
    )
    _expect(
        errors,
        all(row["status"] == "PLANNED_NOT_EXECUTED" for row in rows),
        "campaigns: every campaign must be PLANNED_NOT_EXECUTED",
    )
    _expect(
        errors,
        all(row["execution_claim"] == "False" for row in rows),
        "campaigns: an execution claim is present",
    )
    _expect(
        errors,
        all(row["result"] == "NOT_EXECUTED" and row["evidence"] == "NONE" for row in rows),
        "campaigns: a result or evidence claim is present",
    )
    _expect(
        errors,
        all(not row["executed_date"] and not row["operator"] for row in rows),
        "campaigns: execution metadata must be empty",
    )
    _expect(
        errors,
        all(row["article_serial"] == "TBD" for row in rows),
        "campaigns: article serial must be TBD",
    )
    _expect(
        errors,
        all(row["approvals"] for row in rows),
        "campaigns: approvals state must be recorded",
    )
    cards_path = project_root / "09-verification-and-validation/data/p9_test_cards.csv"
    with cards_path.open(encoding="utf-8", newline="") as handle:
        cards = [dict(row) for row in csv.DictReader(handle)]
    physical = sorted(row["card_id"] for row in cards if row["status"] == "NOT_EXECUTED")
    sources = [row["source"] for row in rows if row["campaign_class"] == "P9_PHYSICAL_TEST_CARD"]
    _expect(errors, len(physical) == 22, "campaigns: P9 physical card count is not 22")
    _expect(
        errors,
        sorted(sources) == physical,
        "campaigns: P9 physical cards are not covered exactly once",
    )
    gate_ids = {row["gate_id"] for row in rows}
    _expect(errors, gate_ids <= {f"RG-{i:02d}" for i in range(1, 11)}, "campaigns: unknown gate")
    return {
        "rows": len(rows),
        "physical_cards": len(physical),
        "covered": len(set(sources)),
        "by_category": _count_by(rows, "category"),
        "executed": sum(1 for row in rows if row["status"] != "PLANNED_NOT_EXECUTED"),
    }


def _count_by(rows: Sequence[dict[str, str]], key: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in rows:
        counts[row[key]] = counts.get(row[key], 0) + 1
    return dict(sorted(counts.items()))


def _validate_plans(
    project_root: Path, params: dict[str, Any], errors: list[str]
) -> dict[str, int]:
    expected = params["expected_counts"]
    counts: dict[str, int] = {}
    toolchain = _read_csv_rows(
        project_root / DATA / "p12_toolchain_plan.csv", "p12_toolchain_plan.csv", errors
    )
    if toolchain is not None:
        counts["toolchain_items"] = len(toolchain)
        _expect(
            errors,
            len(toolchain) == int(expected["toolchain_items"]),
            f"toolchain: expected {expected['toolchain_items']} items",
        )
        _expect(
            errors,
            all(row["status"] == "OPEN" and row["executed"] == "False" for row in toolchain),
            "toolchain: every item must be OPEN and unexecuted",
        )
        _expect(
            errors,
            all(row["gate_id"] for row in toolchain),
            "toolchain: an item has no gate",
        )
    security = _read_csv_rows(
        project_root / DATA / "p12_security_roadmap.csv", "p12_security_roadmap.csv", errors
    )
    if security is not None:
        counts["security_actions"] = len(security)
        _expect(
            errors,
            len(security) == int(expected["security_actions"]),
            f"security: expected {expected['security_actions']} actions",
        )
        _expect(
            errors,
            all(row["status"] == "OPEN" for row in security),
            "security: every action must be OPEN",
        )
        threats = [row for row in security if row["source_type"] == "STRIDE_THREAT"]
        counts["threats_covered"] = len({row["source"] for row in threats})
        _expect(
            errors,
            len(threats) == int(expected["threats_total"]),
            "security: not every STRIDE threat has an action",
        )
        _expect(
            errors,
            sum(1 for row in threats if row["residual_band"] == "HIGH")
            == int(expected["threats_residual_high"]),
            "security: residual HIGH count differs",
        )
    regulatory = _read_csv_rows(
        project_root / DATA / "p12_regulatory_tracker.csv", "p12_regulatory_tracker.csv", errors
    )
    if regulatory is not None:
        counts["regulatory_actions"] = len(regulatory)
        _expect(
            errors,
            len(regulatory) == int(expected["regulatory_actions"]),
            f"regulatory: expected {expected['regulatory_actions']} actions",
        )
        _expect(
            errors,
            all(row["status"] == "OPEN" for row in regulatory),
            "regulatory: every action must be OPEN",
        )
        compliance = [row for row in regulatory if row["source_type"] == "P10_COMPLIANCE_ITEM"]
        counts["compliance_covered"] = len({row["source"] for row in compliance})
        _expect(
            errors,
            len(compliance) == int(expected["compliance_items"]),
            "regulatory: not every P10 compliance item is covered",
        )
        categories = {row["category"] for row in regulatory}
        _expect(
            errors,
            {"PARTNER", "INSURANCE", "AUTHORITY", "REVIEW"} <= categories,
            "regulatory: partner, insurance, authority or review action missing",
        )
    return counts


def _validate_gates_and_evaluation(
    project_root: Path, params: dict[str, Any], errors: list[str]
) -> None:
    gates = _read_csv_rows(
        project_root / DATA / "p12_readiness_gates.csv", "p12_readiness_gates.csv", errors
    )
    evaluation = _load_json_object(
        project_root / READINESS / "p12_readiness_evaluation.json",
        "p12_readiness_evaluation.json",
        errors,
    )
    if gates is None:
        return
    expected = params["expected_counts"]
    _expect(
        errors,
        len(gates) == int(expected["readiness_gates"]),
        "gates: unexpected gate count",
    )
    _expect(
        errors,
        {row["gate_id"] for row in gates} == {f"RG-{i:02d}" for i in range(1, 11)},
        "gates: gate identifiers differ",
    )
    _expect(
        errors,
        all(row["passes"] == "False" for row in gates),
        "gates: a gate must not pass at this baseline",
    )
    _expect(
        errors,
        all(row["status"] == "BLOCKED_EXTERNAL" for row in gates),
        "gates: every gate must be BLOCKED_EXTERNAL",
    )
    _expect(
        errors,
        all(row["planning_ready"] == "True" for row in gates),
        "gates: a gate has no planned requirements",
    )
    _expect(
        errors,
        all(row["campaigns_executed"] == "0" and row["actions_closed"] == "0" for row in gates),
        "gates: execution or closure must be zero",
    )
    if evaluation is None:
        return
    _expect(errors, evaluation.get("passes") is True, "evaluation: checks did not pass")
    _expect(
        errors,
        evaluation.get("overall") == OVERALL
        and evaluation.get("claim_status") == CLAIM_STATUS
        and evaluation.get("release_authority") == RELEASE_AUTHORITY,
        "evaluation: unexpected metadata",
    )
    external = evaluation.get("external_execution")
    _expect(
        errors,
        isinstance(external, dict)
        and external.get("external_executions_claimed") == 0
        and external.get("external_execution_complete") is False,
        "evaluation: external execution must be incomplete and unclaimed",
    )
    readiness = evaluation.get("readiness")
    _expect(
        errors,
        isinstance(readiness, dict)
        and readiness.get("gates_passed") == 0
        and readiness.get("gates_blocked_external") == int(expected["gates_blocked"])
        and readiness.get("readiness_percentage") == 0.0,
        "evaluation: readiness must be zero and all gates blocked",
    )
    prr = evaluation.get("prr")
    _expect(
        errors,
        isinstance(prr, dict)
        and prr.get("recommendation") == PRR_RECOMMENDATION
        and prr.get("ready") is False
        and prr.get("operational_release_authorized") is False,
        "evaluation: PRR must be not ready with no release",
    )


def _validate_boundary_and_provenance(
    project_root: Path, params: dict[str, Any], errors: list[str]
) -> None:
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
        _expect(
            errors,
            boundary.get("physical_execution") == "NOT_EXECUTED"
            and boundary.get("external_executions_claimed") == 0,
            "p12_boundary_scan.json: external execution claim",
        )
        checks = boundary.get("checks")
        expected_checks = int(params["expected_counts"]["boundary_checks"])
        _expect(
            errors,
            isinstance(checks, list)
            and len(checks) == expected_checks
            and all(c.get("passes") is True for c in checks),
            f"p12_boundary_scan.json: expected {expected_checks} passing checks",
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
    _validate_campaigns(project_root, params, errors)
    _validate_plans(project_root, params, errors)
    _validate_gates_and_evaluation(project_root, params, errors)
    _validate_boundary_and_provenance(project_root, params, errors)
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
    print("External validation readiness validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
