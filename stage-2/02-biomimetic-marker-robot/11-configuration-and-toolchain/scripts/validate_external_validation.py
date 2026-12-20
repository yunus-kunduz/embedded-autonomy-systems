#!/usr/bin/env python3
"""Validate the P12 external-validation readiness package."""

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
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
P12 = Path("14-external-validation-readiness")
DATA = P12 / "data"
PLOTS = P12 / "plots"
VERIFICATION = P12 / "verification"
READINESS = P12 / "readiness"
RELEASE = P12 / "release"
SUMMARY_PATH = Path("12-results-and-evidence/p12/p12_external_validation_summary.md")
FIRMWARE_ROOT_REL = "05-embedded-control-and-avionics/firmware"

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
STATUS = "HOST_REFERENCE_PLANNING_ONLY_NOT_EXECUTED"
DISPOSITION = "EXTERNAL_VALIDATION_READINESS_PACKAGE_COMPLETE_EXECUTION_BLOCKED"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_COMPLIANCE_CLAIM"
SUMMARY_LINE = (
    "P12 analysis: campaigns=28 executed=0 toolchain=12 security=11 threats_covered=18 "
    "regulatory=16 gaps=33 gates=10 boundary_checks=14/14 hits=0 "
    "overall=PASS_HOST_REFERENCE"
)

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
BACKTICK_RE = re.compile(r"(?<!`)`([^`\n]+)`(?!`)")

REQUIRED_FILES: tuple[str, ...] = (
    f"{P12}/README.md",
    f"{P12}/analysis/run_p12_analysis.py",
    f"{P12}/data/p12_parameters.json",
    f"{P12}/data/p12_action_catalog.json",
    f"{P12}/data/p12_analysis_results.json",
    f"{P12}/data/p12_provenance.json",
    f"{P12}/data/p12_boundary_scan.json",
    f"{P12}/data/p12_campaign_plan.csv",
    f"{P12}/data/p12_campaign_readiness.json",
    f"{P12}/data/p12_toolchain_plan.csv",
    f"{P12}/data/p12_security_roadmap.csv",
    f"{P12}/data/p12_regulatory_actions.csv",
    f"{P12}/data/p12_readiness_gates.csv",
    f"{P12}/data/p12_readiness_evaluation.json",
    f"{P12}/data/p12_artifact_index.csv",
    f"{P12}/release/p12_release_manifest.json",
    f"{P12}/verification/p12_external_validation_report.md",
    f"{P12}/readiness/p12_readiness_report.md",
    f"{P12}/plots/p12_campaign_coverage.svg",
    f"{P12}/plots/p12_external_action_status.svg",
    f"{P12}/plots/p12_readiness_gates.svg",
    f"{SUMMARY_PATH}",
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
    f"{P12}/verification/p12_external_validation_report.md": (
        "## Method",
        "## Campaign dossiers",
        "## Target toolchain plan",
        "## Security remediation roadmap",
        "## Regulatory, partner and insurance actions",
        "## Readiness gates",
        "## Boundary and provenance",
        "## Honesty statement",
        "## External limitations and next-phase entry",
    ),
    f"{P12}/readiness/p12_readiness_report.md": (
        "## Gate matrix",
        "## Planning evaluation",
        "## Execution blockers",
        "## Honesty statement",
    ),
    f"{SUMMARY_PATH}": (
        "## Computed results",
        "## Output index",
        "## Limitations",
    ),
}

REQUIRED_PHRASES: dict[str, tuple[str, ...]] = {
    f"{P12}/README.md": (
        "host-reference",
        "not_executed",
        "no bench",
        "no certification, compliance",
        "bench_or_field_evidence=none",
        "host_reference_planning_only_not_executed",
        "external_validation_readiness_package_complete_execution_blocked",
        "no_certification_or_compliance_claim",
        "none_advisory_only_to_p5_placement_gate",
        "pass_host_reference",
        "28 planned campaigns",
        "0 executed",
        "payload_gate.c",
    ),
    f"{P12}/verification/p12_external_validation_report.md": (
        "host-reference",
        "not_executed",
        "no bench",
        "bench_or_field_evidence=none",
        "no certification, compliance",
        "none_advisory_only_to_p5_placement_gate",
        "planning-only",
        "payload_gate.c",
    ),
    f"{P12}/readiness/p12_readiness_report.md": (
        "planning state",
        "not an execution result",
        "blocked external",
        "no certification",
        "no compliance",
        "bench_or_field_evidence=none",
        "payload_gate.c",
    ),
    f"{SUMMARY_PATH}": (
        "planning only",
        "not_executed",
        "no h",
        "no certification",
        "no compliance",
        "bench_or_field_evidence=none",
        "p0-p11 artifact index",
        "none_advisory_only_to_p5_placement_gate",
    ),
}

CAMPAIGN_COLUMNS = [
    "campaign_id",
    "card_id",
    "category",
    "title",
    "requirement_ids",
    "status",
    "readiness",
    "objective",
    "local_evidence",
    "facility",
    "article",
    "instrumentation",
    "personnel",
    "approvals",
    "data_package",
    "entry_criteria",
    "exit_criteria",
    "abort_criteria",
    "dependencies",
    "risk_ids",
    "linked_gap_ids",
    "linked_toolchain_ids",
    "execution_claim",
]
TOOLCHAIN_COLUMNS = [
    "item_id",
    "area",
    "current_state",
    "target_requirement",
    "acceptance_evidence",
    "dependencies",
    "linked_gap_ids",
    "linked_risk_ids",
    "status",
    "execution_claim",
]
SECURITY_COLUMNS = [
    "action_id",
    "threat_ids",
    "area",
    "current_control",
    "required_action",
    "acceptance_evidence",
    "priority",
    "dependencies",
    "linked_risk_ids",
    "status",
    "execution_claim",
]
REGULATORY_COLUMNS = [
    "action_id",
    "action_type",
    "category",
    "area",
    "action",
    "owner",
    "prerequisites",
    "acceptance_evidence",
    "source_gap_ids",
    "linked_campaign_ids",
    "linked_toolchain_ids",
    "linked_risk_ids",
    "status",
    "execution_claim",
]
GATE_COLUMNS = [
    "gate_id",
    "gate",
    "required",
    "current",
    "status",
    "evidence",
    "blocking_reason",
]
ARTIFACT_COLUMNS = ["phase", "path", "sha256", "bytes"]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _expect(errors: list[str], condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def _load_json_object(path: Path, label: str, errors: list[str]) -> dict[str, Any] | None:
    if not path.is_file():
        errors.append(f"missing {label}")
        return None
    try:
        loaded: object = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"{label}: invalid JSON ({exc})")
        return None
    if not isinstance(loaded, dict):
        errors.append(f"{label}: expected a JSON object")
        return None
    return loaded


def _read_csv(
    path: Path, columns: Sequence[str], label: str, errors: list[str]
) -> list[dict[str, str]] | None:
    if not path.is_file():
        errors.append(f"missing {label}")
        return None
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != list(columns):
            errors.append(f"{label}: unexpected columns {reader.fieldnames}")
            return None
        return [dict(row) for row in reader]


def _tree_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            files.append(path.relative_to(root))
    return files


def _split_tokens(value: str) -> list[str]:
    return [token.strip() for token in value.split(";") if token.strip()]


def _load_json(path: Path) -> dict[str, Any]:
    loaded: object = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise TypeError(f"{path}: expected JSON object")
    return loaded


def _read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


# ---------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------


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
    md_paths = [project_root / relative for relative in REQUIRED_FILES if relative.endswith(".md")]
    for path in sorted(set(md_paths)):
        if not path.is_file():
            continue
        relative = path.relative_to(project_root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        for token in BACKTICK_RE.findall(text):
            if FORBIDDEN_IDENTIFIER_RE.search(token):
                errors.append(f"{relative}: forbidden identifier token in `{token}`")


# ---------------------------------------------------------------------------
# Parameters and catalogue
# ---------------------------------------------------------------------------


def _validate_parameters(params: dict[str, Any], errors: list[str]) -> None:
    _expect(
        errors,
        params.get("schema_version") == "1.0"
        and params.get("phase") == "P12"
        and params.get("revision") == "P12-RevA"
        and params.get("baseline_date") == "2026-12-19",
        "p12_parameters.json: expected schema 1.0 / P12 / P12-RevA / 2026-12-19",
    )
    _expect(
        errors,
        params.get("status") == STATUS and params.get("disposition") == DISPOSITION,
        "p12_parameters.json: unexpected status or disposition",
    )
    scope = params.get("scope")
    expected_scope = {
        "project": "stage-2/02-biomimetic-marker-robot",
        "phase": "P12",
        "release_authority": RELEASE_AUTHORITY,
        "single_placement_gate_sole_release_path": True,
        "soc_advisory_only": True,
        "planning_only": True,
        "external_execution": "NOT_EXECUTED",
        "physical_execution": "NOT_EXECUTED",
        "external_evidence": "NONE",
        "bench_or_field_evidence": "NONE",
        "operational_release_authorized": False,
        "release_approved": False,
        "certification_claimed": False,
        "compliance_claimed": False,
    }
    if not isinstance(scope, dict):
        errors.append("p12_parameters.json: missing scope object")
    else:
        for key, expected in expected_scope.items():
            _expect(
                errors,
                scope.get(key) == expected,
                f"p12_parameters.json: scope.{key} != {expected}",
            )
    safety = params.get("safety")
    if not isinstance(safety, dict):
        errors.append("p12_parameters.json: missing safety flags")
    else:
        _expect(errors, len(safety) == 18, "p12_parameters.json: expected 18 safety flags")
        _expect(
            errors,
            all(value is True for value in safety.values()),
            "p12_parameters.json: not all safety flags are true",
        )
    expected = params.get("expected_counts")
    if not isinstance(expected, dict):
        errors.append("p12_parameters.json: missing expected_counts")
    else:
        for key in (
            "campaigns",
            "toolchain_items",
            "security_actions",
            "regulatory_actions",
            "regulatory_gap_actions",
            "regulatory_programme_actions",
            "external_gaps",
            "readiness_gates",
            "physical_cards_not_executed",
            "boundary_checks",
        ):
            _expect(errors, key in expected, f"p12_parameters.json: missing count {key}")
    _expect(
        errors,
        params.get("summary_line") == SUMMARY_LINE,
        "p12_parameters.json: summary line mismatch",
    )


def _validate_catalog(catalog: dict[str, Any], params: dict[str, Any], errors: list[str]) -> None:
    _expect(
        errors,
        catalog.get("schema_version") == "1.0" and catalog.get("phase") == "P12",
        "p12_action_catalog.json: unexpected schema or phase",
    )
    campaigns = catalog.get("campaigns")
    if not isinstance(campaigns, dict):
        errors.append("p12_action_catalog.json: missing campaigns object")
    else:
        _expect(errors, len(campaigns) == 28, "p12_action_catalog.json: expected 28 campaigns")
        for card_id, metadata in campaigns.items():
            for key in (
                "objective",
                "facility",
                "article",
                "instrumentation",
                "personnel",
                "approvals",
                "data_package",
                "dependencies",
                "toolchain_ids",
            ):
                _expect(
                    errors,
                    isinstance(metadata, dict) and bool(str(metadata.get(key, "")).strip()),
                    f"p12_action_catalog.json: {card_id} missing {key}",
                )
    for key, expected_count in (
        ("toolchain_items", 12),
        ("security_actions", 11),
        ("regulatory_actions", 16),
    ):
        items = catalog.get(key)
        _expect(
            errors,
            isinstance(items, list) and len(items) == expected_count,
            f"p12_action_catalog.json: expected {expected_count} {key}",
        )
        if isinstance(items, list):
            for item in items:
                _expect(
                    errors,
                    isinstance(item, dict) and item.get("execution_claim") is False,
                    f"p12_action_catalog.json: {key} item claims execution",
                )
    _expect(
        errors,
        params.get("campaign_policy", {}).get("execution_claim") is False,
        "p12_parameters.json: campaign policy claims execution",
    )


# ---------------------------------------------------------------------------
# Provenance
# ---------------------------------------------------------------------------


def _validate_provenance(project_root: Path, params: dict[str, Any], errors: list[str]) -> None:
    provenance = _load_json_object(
        project_root / DATA / "p12_provenance.json", "p12_provenance.json", errors
    )
    if provenance is None:
        return
    _expect(
        errors,
        provenance.get("phase") == "P12" and provenance.get("revision") == "P12-RevA",
        "p12_provenance.json: unexpected phase or revision",
    )
    hashes = provenance.get("hashes")
    if not isinstance(hashes, dict):
        errors.append("p12_provenance.json: missing hashes")
        return
    for key, relative in (
        ("parameters", DATA / "p12_parameters.json"),
        ("catalog", DATA / "p12_action_catalog.json"),
        ("analysis_script", P12 / "analysis/run_p12_analysis.py"),
    ):
        entry = hashes.get(key)
        path = project_root / relative
        _expect(
            errors,
            isinstance(entry, dict)
            and entry.get("path") == relative.as_posix()
            and path.is_file()
            and entry.get("sha256") == _sha256(path),
            f"p12_provenance.json: {key} hash is not current",
        )
    for group in ("inputs", "outputs"):
        entries = hashes.get(group)
        if not isinstance(entries, list) or not entries:
            errors.append(f"p12_provenance.json: missing {group}")
            continue
        for entry in entries:
            _expect(
                errors,
                isinstance(entry, dict)
                and isinstance(entry.get("path"), str)
                and isinstance(entry.get("sha256"), str),
                f"p12_provenance.json: malformed {group} entry",
            )
            if not isinstance(entry, dict):
                continue
            path = project_root / str(entry["path"])
            _expect(
                errors,
                path.is_file() and entry.get("sha256") == _sha256(path),
                f"p12_provenance.json: {group} hash is not current for {entry.get('path')}",
            )


# ---------------------------------------------------------------------------
# Results metadata
# ---------------------------------------------------------------------------


def _validate_results_meta(
    params: dict[str, Any], results: dict[str, Any], errors: list[str]
) -> None:
    _expect(
        errors,
        results.get("phase") == "P12"
        and results.get("revision") == "P12-RevA"
        and results.get("overall") == OVERALL
        and results.get("status") == STATUS
        and results.get("disposition") == DISPOSITION
        and results.get("claim_status") == CLAIM_STATUS
        and results.get("release_authority") == RELEASE_AUTHORITY,
        "p12_analysis_results.json: unexpected metadata",
    )
    safety = results.get("safety_flags")
    _expect(
        errors,
        isinstance(safety, dict)
        and safety == params.get("safety")
        and all(value is True for value in safety.values()),
        "p12_analysis_results.json: safety flags differ from parameters",
    )
    summary = results.get("summary")
    if not isinstance(summary, dict):
        errors.append("p12_analysis_results.json: missing summary")
        return
    _expect(
        errors,
        summary.get("campaigns") == 28
        and summary.get("campaigns_executed") == 0
        and summary.get("toolchain_items") == 12
        and summary.get("security_actions") == 11
        and summary.get("security_threats_covered") == 18
        and summary.get("regulatory_actions") == 16
        and summary.get("external_gaps_covered") == 33
        and summary.get("readiness_gates") == 10,
        "p12_analysis_results.json: unexpected summary counts",
    )
    for key in (
        "operational_release_authorized",
        "release_approved",
        "certification_claimed",
        "compliance_claimed",
        "external_validation_executed",
    ):
        _expect(
            errors,
            summary.get(key) is False,
            f"p12_analysis_results.json: summary.{key} must be false",
        )
    flags = results.get("flags")
    if isinstance(flags, dict):
        for key in (
            "operational_release_authorized",
            "release_approved",
            "certification_claimed",
            "compliance_claimed",
            "external_validation_executed",
        ):
            _expect(
                errors,
                flags.get(key) is False,
                f"p12_analysis_results.json: flags.{key} must be false",
            )
    _expect(
        errors,
        summary.get("physical_execution") == "NOT_EXECUTED"
        and summary.get("external_evidence") == "NONE"
        and summary.get("bench_or_field_evidence") == "NONE",
        "p12_analysis_results.json: honesty fields are wrong",
    )


# ---------------------------------------------------------------------------
# Workstream tables
# ---------------------------------------------------------------------------


def _p9_physical_cards(project_root: Path) -> dict[str, dict[str, str]]:
    rows = _read_rows(project_root / "09-verification-and-validation/data/p9_test_cards.csv")
    return {row["card_id"]: row for row in rows if row.get("status") == "NOT_EXECUTED"}


def _risk_ids(project_root: Path) -> set[str]:
    text = (project_root / "00-program-management/risk-register/risk_register.md").read_text(
        encoding="utf-8", errors="replace"
    )
    return set(re.findall(r"RISK-\d{3}", text))


def _validate_campaigns(project_root: Path, errors: list[str]) -> dict[str, Any] | None:
    rows = _read_csv(
        project_root / DATA / "p12_campaign_plan.csv",
        CAMPAIGN_COLUMNS,
        "p12_campaign_plan.csv",
        errors,
    )
    if rows is None:
        return None
    physical = _p9_physical_cards(project_root)
    _expect(errors, len(rows) == 28, "p12_campaign_plan.csv: expected 28 rows")
    _expect(
        errors,
        {row["card_id"] for row in rows} == set(physical),
        "p12_campaign_plan.csv: cards do not match the P9 NOT_EXECUTED set",
    )
    _expect(
        errors,
        len({row["campaign_id"] for row in rows}) == len(rows),
        "p12_campaign_plan.csv: duplicate campaign IDs",
    )
    categories = Counter(row["category"] for row in rows)
    _expect(
        errors,
        categories == {"HIL": 5, "BENCH": 8, "ENVIRONMENTAL": 4, "EMC": 3, "DROP": 2, "FIELD": 6},
        f"p12_campaign_plan.csv: unexpected categories {dict(categories)}",
    )
    gap_ids = {
        row["gap_id"]
        for row in _read_rows(
            project_root / "10-safety-security-and-compliance/data/p10_external_gaps.csv"
        )
    }
    toolchain_ids = (
        {row["item_id"] for row in _read_rows(project_root / DATA / "p12_toolchain_plan.csv")}
        if (project_root / DATA / "p12_toolchain_plan.csv").is_file()
        else set()
    )
    risks = _risk_ids(project_root)
    for row in rows:
        card = physical[row["card_id"]]
        _expect(
            errors,
            row["status"] == "PLANNED_NOT_EXECUTED"
            and row["readiness"] == "EXECUTION_BLOCKED_EXTERNAL"
            and row["execution_claim"] == "false",
            f"p12_campaign_plan.csv: {row['card_id']} does not stay planned/not executed",
        )
        _expect(
            errors,
            row["title"] == card["title"],
            f"p12_campaign_plan.csv: {row['card_id']} title differs from P9",
        )
        _expect(
            errors,
            row["entry_criteria"] == card["preconditions"]
            and row["exit_criteria"] == card["pass_criteria"]
            and row["abort_criteria"] == card["abort_criteria"],
            f"p12_campaign_plan.csv: {row['card_id']} entry/exit/abort criteria differ from P9",
        )
        for key in (
            "objective",
            "facility",
            "article",
            "instrumentation",
            "personnel",
            "approvals",
            "data_package",
            "dependencies",
        ):
            _expect(
                errors,
                bool(row[key].strip()),
                f"p12_campaign_plan.csv: {row['card_id']} has empty {key}",
            )
        _expect(
            errors,
            set(_split_tokens(row["linked_gap_ids"])) <= gap_ids,
            f"p12_campaign_plan.csv: {row['card_id']} references unknown gaps",
        )
        _expect(
            errors,
            set(_split_tokens(row["linked_toolchain_ids"])) <= toolchain_ids,
            f"p12_campaign_plan.csv: {row['card_id']} references unknown toolchain items",
        )
        _expect(
            errors,
            set(_split_tokens(row["risk_ids"])) <= risks,
            f"p12_campaign_plan.csv: {row['card_id']} references unknown risks",
        )
        _expect(
            errors,
            bool(_split_tokens(row["requirement_ids"])),
            f"p12_campaign_plan.csv: {row['card_id']} has no requirement IDs",
        )
    readiness = _load_json_object(
        project_root / DATA / "p12_campaign_readiness.json",
        "p12_campaign_readiness.json",
        errors,
    )
    if readiness is not None:
        summary = readiness.get("summary")
        _expect(
            errors,
            isinstance(summary, dict)
            and summary.get("total") == 28
            and summary.get("executed") == 0
            and summary.get("execution_claim_count") == 0
            and summary.get("by_category")
            == {"HIL": 5, "BENCH": 8, "ENVIRONMENTAL": 4, "EMC": 3, "DROP": 2, "FIELD": 6},
            "p12_campaign_readiness.json: unexpected summary",
        )
        campaigns = readiness.get("campaigns")
        _expect(
            errors,
            isinstance(campaigns, list)
            and len(campaigns) == 28
            and all(item.get("execution_claim") is False for item in campaigns),
            "p12_campaign_readiness.json: campaigns claim execution",
        )
    return {
        "total": len(rows),
        "cards": sorted(row["card_id"] for row in rows),
        "gap_ids": sorted({gap for row in rows for gap in _split_tokens(row["linked_gap_ids"])}),
        "toolchain_ids": sorted(
            {item for row in rows for item in _split_tokens(row["linked_toolchain_ids"])}
        ),
    }


def _validate_toolchain(project_root: Path, errors: list[str]) -> list[dict[str, str]] | None:
    rows = _read_csv(
        project_root / DATA / "p12_toolchain_plan.csv",
        TOOLCHAIN_COLUMNS,
        "p12_toolchain_plan.csv",
        errors,
    )
    if rows is None:
        return None
    _expect(errors, len(rows) == 12, "p12_toolchain_plan.csv: expected 12 rows")
    _expect(
        errors,
        [row["item_id"] for row in rows] == [f"TC-{index:02d}" for index in range(1, 13)],
        "p12_toolchain_plan.csv: unexpected item IDs or order",
    )
    gap_ids = {
        row["gap_id"]
        for row in _read_rows(
            project_root / "10-safety-security-and-compliance/data/p10_external_gaps.csv"
        )
    }
    risks = _risk_ids(project_root)
    for row in rows:
        _expect(
            errors,
            row["status"] == "PLANNED_EXTERNAL_NOT_EXECUTED" and row["execution_claim"] == "false",
            f"p12_toolchain_plan.csv: {row['item_id']} claims execution",
        )
        _expect(
            errors,
            set(_split_tokens(row["linked_gap_ids"])) <= gap_ids,
            f"p12_toolchain_plan.csv: {row['item_id']} references unknown gaps",
        )
        _expect(
            errors,
            set(_split_tokens(row["linked_risk_ids"])) <= risks,
            f"p12_toolchain_plan.csv: {row['item_id']} references unknown risks",
        )
    return rows


def _validate_security(
    project_root: Path, params: dict[str, Any], errors: list[str]
) -> list[dict[str, str]] | None:
    rows = _read_csv(
        project_root / DATA / "p12_security_roadmap.csv",
        SECURITY_COLUMNS,
        "p12_security_roadmap.csv",
        errors,
    )
    if rows is None:
        return None
    threats = _read_rows(
        project_root / "10-safety-security-and-compliance/data/p10_threat_model.csv"
    )
    known = {row["threat_id"] for row in threats}
    residual_high = {
        row["threat_id"] for row in threats if row["residual_risk_band"] in {"HIGH", "CRITICAL"}
    }
    external = {
        row["threat_id"] for row in threats if row["external_validation_required"].lower() == "true"
    }
    expected_high = set(str(item) for item in params["security_policy"]["residual_high_threat_ids"])
    _expect(errors, len(rows) == 11, "p12_security_roadmap.csv: expected 11 rows")
    _expect(errors, residual_high == expected_high, "P10 residual HIGH set changed")
    covered = {threat for row in rows for threat in _split_tokens(row["threat_ids"])}
    _expect(errors, covered == known, "p12_security_roadmap.csv: not all threats covered")
    _expect(
        errors,
        residual_high <= covered,
        "p12_security_roadmap.csv: residual HIGH threats not covered",
    )
    _expect(
        errors,
        external <= covered,
        "p12_security_roadmap.csv: external-validation threats not covered",
    )
    for row in rows:
        _expect(
            errors,
            row["status"] == "PLANNED_EXTERNAL_NOT_IMPLEMENTED"
            and row["execution_claim"] == "false",
            f"p12_security_roadmap.csv: {row['action_id']} claims execution",
        )
    return rows


def _validate_regulatory(project_root: Path, errors: list[str]) -> list[dict[str, str]] | None:
    rows = _read_csv(
        project_root / DATA / "p12_regulatory_actions.csv",
        REGULATORY_COLUMNS,
        "p12_regulatory_actions.csv",
        errors,
    )
    if rows is None:
        return None
    gaps = {
        row["gap_id"]
        for row in _read_rows(
            project_root / "10-safety-security-and-compliance/data/p10_external_gaps.csv"
        )
    }
    campaign_ids = {
        f"P12-{row['card_id']}"
        for row in _read_rows(
            project_root / "09-verification-and-validation/data/p9_test_cards.csv"
        )
        if row["status"] == "NOT_EXECUTED"
    }
    toolchain_ids = {
        row["item_id"] for row in _read_rows(project_root / DATA / "p12_toolchain_plan.csv")
    }
    _expect(errors, len(rows) == 16, "p12_regulatory_actions.csv: expected 16 rows")
    by_type = Counter(row["action_type"] for row in rows)
    _expect(
        errors,
        by_type == {"P10_EXTERNAL_GAP": 10, "PROGRAMME_ACTION": 6},
        f"p12_regulatory_actions.csv: unexpected action types {dict(by_type)}",
    )
    covered: list[str] = []
    for row in rows:
        covered.extend(_split_tokens(row["source_gap_ids"]))
        _expect(
            errors,
            set(_split_tokens(row["linked_campaign_ids"])) <= campaign_ids,
            f"p12_regulatory_actions.csv: {row['action_id']} references unknown campaigns",
        )
        _expect(
            errors,
            set(_split_tokens(row["linked_toolchain_ids"])) <= toolchain_ids,
            f"p12_regulatory_actions.csv: {row['action_id']} references unknown toolchain items",
        )
        _expect(
            errors,
            row["status"] == "PLANNED_EXTERNAL_ACTION" and row["execution_claim"] == "false",
            f"p12_regulatory_actions.csv: {row['action_id']} claims execution",
        )
    counter = Counter(covered)
    _expect(
        errors,
        set(covered) == gaps and all(count == 1 for count in counter.values()),
        "p12_regulatory_actions.csv: external gaps are not covered exactly once",
    )
    _expect(
        errors,
        any(row["action_id"] == "EXA-11" for row in rows),
        "p12_regulatory_actions.csv: independent review action EXA-11 missing",
    )
    return rows


# ---------------------------------------------------------------------------
# Readiness
# ---------------------------------------------------------------------------


def _validate_readiness(project_root: Path, errors: list[str]) -> None:
    gates = _read_csv(
        project_root / DATA / "p12_readiness_gates.csv",
        GATE_COLUMNS,
        "p12_readiness_gates.csv",
        errors,
    )
    evaluation = _load_json_object(
        project_root / DATA / "p12_readiness_evaluation.json",
        "p12_readiness_evaluation.json",
        errors,
    )
    if gates is None or evaluation is None:
        return
    _expect(errors, len(gates) == 10, "p12_readiness_gates.csv: expected 10 gates")
    _expect(
        errors,
        [row["gate_id"] for row in gates] == [f"P12-G{index}" for index in range(1, 11)],
        "p12_readiness_gates.csv: unexpected gate IDs",
    )
    statuses = Counter(row["status"] for row in gates)
    _expect(
        errors,
        statuses
        == {
            "PASS_REFERENCE": 3,
            "PLANNING_COMPLETE_EXECUTION_BLOCKED": 5,
            "BLOCKED_EXTERNAL": 2,
        },
        f"p12_readiness_gates.csv: unexpected statuses {dict(statuses)}",
    )
    _expect(
        errors,
        evaluation.get("checks_total") == 22
        and evaluation.get("checks_passed") == 22
        and evaluation.get("all_passed") is True,
        "p12_readiness_evaluation.json: planning checks did not all pass",
    )
    checks = evaluation.get("checks")
    _expect(
        errors,
        isinstance(checks, list)
        and len(checks) == 22
        and all(check.get("passes") is True for check in checks),
        "p12_readiness_evaluation.json: one or more checks failed",
    )
    for key in (
        "external_validation_executed",
        "operational_release_authorized",
        "certification_claimed",
        "compliance_claimed",
    ):
        _expect(
            errors,
            evaluation.get(key) is False,
            f"p12_readiness_evaluation.json: {key} must be false",
        )


# ---------------------------------------------------------------------------
# Boundary
# ---------------------------------------------------------------------------


def _scan_firmware(project_root: Path) -> tuple[set[str], int]:
    src_dir = project_root / FIRMWARE_ROOT_REL / "src"
    pattern = re.compile(r"\bhal_(latch_enable_set|set_cell_driver)\s*\(")
    callers: set[str] = set()
    sites = 0
    for path in sorted(src_dir.glob("*.c")) if src_dir.is_dir() else []:
        if path.name == "hal_sim.c":
            continue
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            stripped = line.strip()
            if stripped.startswith(("//", "*", "/*")):
                continue
            if pattern.search(line) and not stripped.startswith("bool "):
                callers.add(path.relative_to(project_root).as_posix())
                sites += 1
    return callers, sites


def _validate_boundary(project_root: Path, errors: list[str]) -> None:
    boundary = _load_json_object(
        project_root / DATA / "p12_boundary_scan.json",
        "p12_boundary_scan.json",
        errors,
    )
    if boundary is None:
        return
    _expect(
        errors,
        boundary.get("passes") is True,
        "p12_boundary_scan.json: boundary did not pass",
    )
    _expect(
        errors,
        boundary.get("release_authority") == RELEASE_AUTHORITY
        and boundary.get("claim_status") == CLAIM_STATUS,
        "p12_boundary_scan.json: authority or claim status differs",
    )
    checks = boundary.get("checks")
    _expect(
        errors,
        isinstance(checks, list)
        and len(checks) == 14
        and all(check.get("passes") is True for check in checks),
        "p12_boundary_scan.json: expected 14 passing checks",
    )
    _expect(
        errors,
        boundary.get("forbidden_identifier_hits") == 0
        and boundary.get("firmware_forbidden_identifier_hits") == 0,
        "p12_boundary_scan.json: forbidden identifier hits are not zero",
    )
    _expect(
        errors,
        boundary.get("single_placement_gate_callers")
        == ["05-embedded-control-and-avionics/firmware/src/payload_gate.c"],
        "p12_boundary_scan.json: single placement gate caller changed",
    )
    _expect(
        errors,
        boundary.get("firmware_call_site_count") == 9
        and boundary.get("p12_direct_energy_calls") == 0,
        "p12_boundary_scan.json: firmware call sites or direct energy calls changed",
    )
    _expect(
        errors,
        boundary.get("physical_cards_not_executed") == 28
        and boundary.get("host_executed_cards") == 28
        and boundary.get("bench_or_field_evidence") == "NONE",
        "p12_boundary_scan.json: physical card honesty fields changed",
    )
    _expect(
        errors,
        boundary.get("p10_boundary_pass") is True and boundary.get("p11_boundary_pass") is True,
        "p12_boundary_scan.json: consumed P10/P11 boundary did not pass",
    )
    callers, sites = _scan_firmware(project_root)
    _expect(
        errors,
        callers == {"05-embedded-control-and-avionics/firmware/src/payload_gate.c"} and sites == 9,
        "independent firmware scan disagrees with the P12 boundary record",
    )
    scan_files = boundary.get("scanned_files")
    if isinstance(scan_files, list):
        for relative in scan_files:
            path = project_root / str(relative)
            if not path.is_file():
                errors.append(f"p12_boundary_scan.json: scanned file missing: {relative}")
                continue
            hits = FORBIDDEN_IDENTIFIER_RE.findall(
                path.read_text(encoding="utf-8", errors="replace")
            )
            if hits:
                errors.append(f"{relative}: forbidden identifier token {sorted(set(hits))}")


# ---------------------------------------------------------------------------
# Artifact index and manifest
# ---------------------------------------------------------------------------


def _compute_index(
    project_root: Path, params: dict[str, Any]
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cfg = params["artifact_index"]
    phases = [str(item) for item in cfg["phases"]]
    extensions = {str(item) for item in cfg["allowed_extensions"]}
    excluded = [str(item) for item in cfg["excluded_path_parts"]]
    rows: list[dict[str, Any]] = []
    for phase in phases:
        root = project_root / phase
        if not root.is_dir():
            continue
        for path in sorted(root.rglob("*")):
            if not path.is_file() or path.suffix not in extensions:
                continue
            if any(part in path.parts for part in excluded):
                continue
            rows.append(
                {
                    "phase": phase,
                    "path": path.relative_to(project_root).as_posix(),
                    "sha256": _sha256(path),
                    "bytes": path.stat().st_size,
                }
            )
    rows.sort(key=lambda row: str(row["path"]))
    phase_digests = []
    for phase in phases:
        phase_rows = [row for row in rows if row["phase"] == phase]
        digest_source = "\n".join(
            f"{row['path']}|{row['sha256']}|{row['bytes']}" for row in phase_rows
        )
        phase_digests.append(
            {
                "phase": phase,
                "entries": len(phase_rows),
                "total_bytes": sum(int(row["bytes"]) for row in phase_rows),
                "digest_sha256": _sha256_bytes(digest_source.encode("utf-8")),
            }
        )
    index_digest_source = "\n".join(f"{row['path']}|{row['sha256']}|{row['bytes']}" for row in rows)
    return rows, {
        "entries": len(rows),
        "total_bytes": sum(int(row["bytes"]) for row in rows),
        "phase_digests": phase_digests,
        "index_digest_sha256": _sha256_bytes(index_digest_source.encode("utf-8")),
        "phases": phases,
        "allowed_extensions": sorted(extensions),
        "excluded_path_parts": excluded,
    }


def _validate_index_and_manifest(
    project_root: Path, params: dict[str, Any], errors: list[str]
) -> None:
    rows = _read_csv(
        project_root / DATA / "p12_artifact_index.csv",
        ARTIFACT_COLUMNS,
        "p12_artifact_index.csv",
        errors,
    )
    if rows is None:
        return
    expected_rows, expected_summary = _compute_index(project_root, params)
    normalized_expected = [
        {
            "phase": str(row["phase"]),
            "path": str(row["path"]),
            "sha256": str(row["sha256"]),
            "bytes": str(row["bytes"]),
        }
        for row in expected_rows
    ]
    _expect(
        errors,
        rows == normalized_expected,
        "p12_artifact_index.csv: rows do not match an independent recomputation",
    )
    manifest = _load_json_object(
        project_root / RELEASE / "p12_release_manifest.json",
        "p12_release_manifest.json",
        errors,
    )
    if manifest is None:
        return
    _expect(
        errors,
        manifest.get("phase") == "P12"
        and manifest.get("overall") == OVERALL
        and manifest.get("claim_status") == CLAIM_STATUS
        and manifest.get("release_authority") == RELEASE_AUTHORITY,
        "p12_release_manifest.json: unexpected metadata",
    )
    flags = manifest.get("flags")
    _expect(
        errors,
        isinstance(flags, dict)
        and all(
            flags.get(key) is False
            for key in (
                "operational_release_authorized",
                "release_approved",
                "certification_claimed",
                "compliance_claimed",
                "external_validation_executed",
            )
        ),
        "p12_release_manifest.json: a release or claim flag is not false",
    )
    index = manifest.get("artifact_index")
    _expect(
        errors,
        isinstance(index, dict)
        and index.get("entry_count") == expected_summary["entries"]
        and index.get("total_bytes") == expected_summary["total_bytes"]
        and index.get("index_digest_sha256") == expected_summary["index_digest_sha256"]
        and index.get("sha256") == _sha256(project_root / DATA / "p12_artifact_index.csv")
        and index.get("phase_digests") == expected_summary["phase_digests"],
        "p12_release_manifest.json: artifact index metadata is not current",
    )


# ---------------------------------------------------------------------------
# Plots and hygiene
# ---------------------------------------------------------------------------


def _validate_plots(project_root: Path, errors: list[str]) -> None:
    for name, markers in (
        ("p12_campaign_coverage.svg", ("P12 external campaign dossiers", "executed=0")),
        (
            "p12_external_action_status.svg",
            ("P12 external action trackers", "threats_covered=18/18"),
        ),
        ("p12_readiness_gates.svg", ("P12 readiness gates", "BLOCKED_EXTERNAL")),
    ):
        path = project_root / PLOTS / name
        if not path.is_file():
            errors.append(f"missing P12 plot: {name}")
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        _expect(errors, text.startswith("<svg"), f"{name}: not an SVG")
        for marker in markers:
            _expect(errors, marker in text, f"{name}: missing marker '{marker}'")


def _validate_forbidden_and_hygiene(
    project_root: Path, params: dict[str, Any], errors: list[str]
) -> None:
    for relative in (
        P12 / "analysis/run_p12_analysis.py",
        Path("11-configuration-and-toolchain/scripts/validate_external_validation.py"),
        Path("11-configuration-and-toolchain/tests/test_external_validation.py"),
    ):
        path = project_root / relative
        if not path.is_file():
            errors.append(f"missing P12 source: {relative}")
            continue
        hits = FORBIDDEN_IDENTIFIER_RE.findall(path.read_text(encoding="utf-8", errors="replace"))
        if hits:
            errors.append(f"{relative}: forbidden identifier token {sorted(set(hits))}")
    provenance = _load_json_object(
        project_root / DATA / "p12_provenance.json", "p12_provenance.json", errors
    )
    if provenance is not None:
        _expect(
            errors,
            isinstance(provenance.get("determinism"), str)
            and "No timestamps" in str(provenance.get("determinism")),
            "p12_provenance.json: determinism statement missing",
        )
        boundary = provenance.get("boundary")
        _expect(
            errors,
            isinstance(boundary, dict)
            and boundary.get("operational_release_authorized") is False
            and boundary.get("certification_claimed", False) is False
            and boundary.get("compliance_claimed", False) is False,
            "p12_provenance.json: claim flags are not false",
        )
    _expect(
        errors,
        int(params["expected_counts"]["campaigns_executed"]) == 0,
        "p12_parameters.json: expected executed campaigns must be zero",
    )


# ---------------------------------------------------------------------------
# Deterministic regeneration
# ---------------------------------------------------------------------------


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
                    "__pycache__",
                    ".git",
                    ".mypy_cache",
                    ".pytest_cache",
                    ".ruff_cache",
                    "build",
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
                timeout=240,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            errors.append(f"regeneration execution failed ({exc})")
            return
        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout).strip().splitlines()
            suffix = detail[-1] if detail else "no output"
            errors.append(
                f"deterministic regeneration failed with exit code {proc.returncode}: {suffix}"
            )
            return
        if SUMMARY_LINE not in proc.stdout:
            errors.append("deterministic regeneration did not report the expected P12 summary line")
        committed_root = project_root / P12
        generated_root = tmp_project / P12
        generated_files = _tree_files(generated_root)
        committed_files = _tree_files(committed_root)
        if generated_files != committed_files:
            missing = sorted(set(committed_files) - set(generated_files))
            extra = sorted(set(generated_files) - set(committed_files))
            errors.append(
                "deterministic regeneration file set differs in 14-external-validation-readiness "
                f"(missing={[p.as_posix() for p in missing]}, "
                f"extra={[p.as_posix() for p in extra]})"
            )
        for relative in generated_files:
            committed_path = committed_root / relative
            regenerated_path = generated_root / relative
            if not committed_path.is_file():
                errors.append(
                    f"regeneration produced uncommitted file: {P12}/{relative.as_posix()}"
                )
            elif committed_path.read_bytes() != regenerated_path.read_bytes():
                errors.append(
                    "deterministic regeneration mismatch: "
                    f"{P12}/{relative.as_posix()} differs from parameters/catalog output"
                )
        committed_summary = project_root / SUMMARY_PATH
        generated_summary = tmp_project / SUMMARY_PATH
        if not generated_summary.is_file():
            errors.append("regeneration did not produce the P12 evidence summary")
        elif (
            not committed_summary.is_file()
            or committed_summary.read_bytes() != generated_summary.read_bytes()
        ):
            errors.append(
                f"deterministic regeneration mismatch: {SUMMARY_PATH.as_posix()} differs from output"
            )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def validate(project_root: Path) -> list[str]:
    errors: list[str] = []
    _validate_docs(project_root, errors)
    params = _load_json_object(
        project_root / DATA / "p12_parameters.json", "p12_parameters.json", errors
    )
    catalog = _load_json_object(
        project_root / DATA / "p12_action_catalog.json", "p12_action_catalog.json", errors
    )
    results = _load_json_object(
        project_root / DATA / "p12_analysis_results.json",
        "p12_analysis_results.json",
        errors,
    )
    if params is None or catalog is None:
        _validate_regeneration(project_root, errors)
        return errors
    _validate_parameters(params, errors)
    _validate_catalog(catalog, params, errors)
    _validate_provenance(project_root, params, errors)
    if results is None:
        _validate_regeneration(project_root, errors)
        return errors
    _validate_results_meta(params, results, errors)
    campaign_summary = _validate_campaigns(project_root, errors)
    toolchain_rows = _validate_toolchain(project_root, errors)
    security_rows = _validate_security(project_root, params, errors)
    regulatory_rows = _validate_regulatory(project_root, errors)
    if (
        campaign_summary is not None
        and toolchain_rows is not None
        and security_rows is not None
        and regulatory_rows is not None
    ):
        _validate_readiness(project_root, errors)
        _validate_index_and_manifest(project_root, params, errors)
    else:
        errors.append("P12 validation could not complete cross-component checks")
    _validate_boundary(project_root, errors)
    _validate_plots(project_root, errors)
    _validate_forbidden_and_hygiene(project_root, params, errors)
    _validate_regeneration(project_root, errors)
    return errors


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project-root",
        type=Path,
        default=PROJECT_ROOT,
        help="Project 02 root directory (defaults to this checkout)",
    )
    args = parser.parse_args(argv)
    project_root = args.project_root.resolve()
    errors = validate(project_root)
    if errors:
        for error in errors:
            print(f"P12 validation error: {error}", file=sys.stderr)
        print(
            f"External-validation readiness validation failed with {len(errors)} error(s).",
            file=sys.stderr,
        )
        return 1
    print("External-validation readiness validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
