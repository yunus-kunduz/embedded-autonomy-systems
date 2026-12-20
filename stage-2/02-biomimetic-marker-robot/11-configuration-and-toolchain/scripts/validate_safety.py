#!/usr/bin/env python3
"""Validate the P10 safety, security, compliance and release baseline."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
P10 = Path("10-safety-security-and-compliance")
DATA = P10 / "data"
PLOTS = P10 / "plots"
SAFETY = P10 / "safety"
COMPLIANCE = P10 / "compliance"
RELEASE = P10 / "release"
VERIFICATION = P10 / "verification"
SUMMARY_PATH = Path("12-results-and-evidence/p10/p10_assurance_summary.md")
FIRMWARE_ROOT_REL = "05-embedded-control-and-avionics/firmware"

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
STATUS = "HOST_REFERENCE_ASSURANCE_ONLY_NOT_BENCH_CERTIFIED"
DISPOSITION = "REFERENCE_BASELINE_COMPLETE_WITH_EXTERNAL_GAPS"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_COMPLIANCE_CLAIM"
SUMMARY_LINE = (
    "P10 analysis: fmea=23 fmea_residual_high=8 fta_trees=2 fta_cut_sets=12 fta_min_order=2 "
    "stride=18 stride_residual_high=5 safety_reqs=23 compliance=34 gaps=33 tailored_out=1 "
    "checklist=18:3/6/5/4 blocking=9 escalations=13 artifacts=244 boundary_checks=10/10 "
    "hits=0 overall=PASS_HOST_REFERENCE"
)

REQUIRED_FILES: tuple[str, ...] = (
    f"{P10}/README.md",
    f"{P10}/analysis/run_p10_analysis.py",
    f"{P10}/data/p10_parameters.json",
    f"{P10}/data/p10_assessment_catalog.json",
    f"{P10}/data/p10_analysis_results.json",
    f"{P10}/data/p10_provenance.json",
    f"{P10}/data/p10_boundary_scan.json",
    f"{P10}/data/p10_fmea.csv",
    f"{P10}/data/p10_fta_cut_sets.csv",
    f"{P10}/data/p10_fta_importance.csv",
    f"{P10}/data/p10_fta_tree_summary.csv",
    f"{P10}/data/p10_threat_model.csv",
    f"{P10}/data/p10_safety_requirements.csv",
    f"{P10}/data/p10_compliance_roadmap.csv",
    f"{P10}/data/p10_external_gaps.csv",
    f"{P10}/data/p10_release_checklist.csv",
    f"{P10}/data/p10_risk_escalation.csv",
    f"{P10}/data/p10_artifact_index.csv",
    f"{P10}/data/p10_traceability.csv",
    f"{P10}/data/p10_provenance.json",
    f"{P10}/plots/p10_fmea_rpn.svg",
    f"{P10}/plots/p10_fta_importance.svg",
    f"{P10}/plots/p10_stride_risk.svg",
    f"{P10}/plots/p10_compliance_readiness.svg",
    f"{P10}/safety/p10_safety_security_case.md",
    f"{P10}/compliance/p10_compliance_roadmap.md",
    f"{P10}/release/p10_release_checklist.md",
    f"{P10}/release/p10_release_manifest.json",
    f"{P10}/verification/p10_assurance_report.md",
    f"{SUMMARY_PATH}",
)

REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    f"{P10}/README.md": (
        "## 1. Summary",
        "## 2. Scope boundary",
        "## 3. Deliverables",
        "## 4. Key results",
        "## 5. Open actions carried forward",
        "## 6. Honesty rule",
    ),
    f"{P10}/safety/p10_safety_security_case.md": (
        "## 1. Purpose, scope and claim boundary",
        "## 2. Goal structure (GSN-style)",
        "## 3. Safety requirements trace and assurance evidence",
        "## 4. FMEA summary (23 modes)",
        "## 5. FTA summary (2 trees, 12 minimal cut sets)",
        "## 6. STRIDE threat model summary (18 threats, 6 categories)",
        "## 7. Residual risk escalation and open actions",
        "## 8. Compliance roadmap and external evidence gaps",
        "## 9. Assumptions, limitations and NOT_EXECUTED boundary",
        "## 10. Maintenance, review triggers and reproduction",
    ),
    f"{P10}/compliance/p10_compliance_roadmap.md": (
        "## 1. Claim boundary",
        "## 2. Roadmap summary",
        "## 3. EMC roadmap from the P2 matrix (13 methods)",
        "## 4. Non-EMC compliance items (21 items)",
        "## 5. External gap register (33 gaps)",
        "## 6. EMC tailoring rationale (RS105)",
        "## 7. Ownership, planned gates and external actions",
        "## 8. Reproduce and limitations",
    ),
    f"{P10}/release/p10_release_checklist.md": (
        "## 1. Disposition and authority",
        "## 2. Release checklist results (18 items)",
        "## 3. Blocking items and external actions",
        "## 4. Release manifest and P0-P9 artifact hashes (244 entries)",
        "## 5. Provenance and deterministic regeneration",
        "## 6. What this baseline does not authorize",
        "## 7. Reproduce",
    ),
    f"{P10}/verification/p10_assurance_report.md": (
        "## 1. Validation approach",
        "## 2. Acceptance criteria assessment",
        "## 3. Independent recomputation and boundary checks",
        "### 3.1 Boundary scan (10/10 checks pass)",
        "### 3.2 Recomputed numerical checks",
        "## 4. Requirement coverage and residual gaps",
        "## 5. Limitations and not-executed scope",
        "## 6. Reproduce",
    ),
    f"{SUMMARY_PATH}": (
        "## 1. Executed commands and results",
        "## 2. Key computed results",
        "## 3. Not executed",
        "## 4. P10 test inventory (17 tests)",
        "## 5. Limitations and open items",
    ),
}

REQUIRED_PHRASES: dict[str, tuple[str, ...]] = {
    f"{P10}/README.md": (
        "host-reference",
        "not executed",
        "no bench",
        "pass_host_reference",
        "host_reference_assurance_only_not_bench_certified",
        "reference_baseline_complete_with_external_gaps",
        "no_certification_or_compliance_claim",
        "none_advisory_only_to_p5_placement_gate",
        "bench_or_field_evidence=none",
        "10/10",
    ),
    f"{P10}/safety/p10_safety_security_case.md": (
        "reference** safety and security case",
        "not** a certification",
        "no certification",
        "no compliance",
        "not_executed",
        "no bench",
        "not field reliability",
        "illustrative",
        "pass_host_reference",
        "none_advisory_only_to_p5_placement_gate",
        "bench_or_field_evidence=none",
    ),
    f"{P10}/compliance/p10_compliance_roadmap.md": (
        "planning and gap-tracking baseline only",
        "no certification",
        "no compliance",
        "not_executed",
        "tailored out",
        "none_advisory_only_to_p5_placement_gate",
        "external_evidence=none",
    ),
    f"{P10}/release/p10_release_checklist.md": (
        "release checklist",
        "operational release",
        "not authorize",
        "no bench",
        "not_executed",
        "pass_host_reference",
        "sha-256",
        "none_advisory_only_to_p5_placement_gate",
    ),
    f"{P10}/verification/p10_assurance_report.md": (
        "host-reference",
        "not_executed",
        "no bench",
        "open",
        "placement gate",
        "pass_host_reference",
        "no certification",
        "no compliance",
        "recomputed",
        "none_advisory_only_to_p5_placement_gate",
    ),
    f"{SUMMARY_PATH}": (
        "host-reference",
        "not executed",
        "no bench",
        "pass_host_reference",
        "host_reference_assurance_only_not_bench_certified",
        "no_certification_or_compliance_claim",
        "none_advisory_only_to_p5_placement_gate",
        "bench_or_field_evidence=none",
        "p10 test inventory (17 tests)",
    ),
}

FMEA_COLUMNS = [
    "fm_id",
    "saf_id",
    "item",
    "failure_mode",
    "effect",
    "severity",
    "occurrence",
    "detection",
    "initial_rpn",
    "initial_risk_band",
    "controls",
    "residual_severity",
    "residual_occurrence",
    "residual_detection",
    "residual_rpn",
    "residual_risk_band",
    "risk_reduction",
    "escalation_required",
    "escalation_action",
    "open_actions",
    "risk_ids",
    "evidence_refs",
    "owner",
    "due_gate",
]
FTA_CUT_COLUMNS = [
    "tree_id",
    "tree_title",
    "top_event",
    "cut_set_id",
    "order",
    "basic_events",
    "basic_event_count",
    "cut_set_probability_per_hour",
    "exact_top_probability_per_hour",
    "cut_set_probability_sum_per_hour",
    "probability_is_illustrative",
    "note",
]
FTA_IMPORTANCE_COLUMNS = [
    "tree_id",
    "event_id",
    "description",
    "probability_per_hour",
    "birnbaum_importance",
    "fussell_vesely_importance",
    "raw_importance",
    "risk_reduction_per_hour",
    "risk_achievement_per_hour",
    "fv_rank",
    "birnbaum_rank",
]
FTA_TREE_COLUMNS = [
    "tree_id",
    "tree_title",
    "top_event",
    "basic_event_count",
    "gate_count",
    "cut_set_count",
    "min_cut_set_order",
    "single_order_cut_sets",
    "top_probability_per_hour",
    "top_probability_per_1000h",
    "top_probability_per_million_hours",
    "cut_set_probability_sum_per_hour",
    "probability_is_illustrative",
    "assumptions",
]
THREAT_COLUMNS = [
    "threat_id",
    "stride_category",
    "title",
    "asset_interface",
    "threat_scenario",
    "initial_likelihood",
    "initial_impact",
    "initial_score",
    "initial_risk_band",
    "controls",
    "residual_likelihood",
    "residual_impact",
    "residual_score",
    "residual_risk_band",
    "risk_reduction",
    "escalation_required",
    "escalation_action",
    "requirement_ids",
    "risk_ids",
    "open_actions",
    "evidence_refs",
    "external_validation_required",
    "owner",
    "due_gate",
]
SAFETY_COLUMNS = [
    "saf_id",
    "requirement",
    "parent_sys",
    "verification_methods",
    "fmea_ids",
    "fta_tree_ids",
    "stride_threat_ids",
    "p9_host_cards",
    "p9_physical_cards",
    "p9_host_evidence_phases",
    "physical_status",
    "verification_closure",
    "p10_assurance_evidence",
    "fmea_residual_rpn",
    "fmea_residual_band",
    "stride_max_residual_score",
    "stride_max_residual_band",
    "escalation_required",
    "risk_ids",
    "open_actions",
]
COMPLIANCE_COLUMNS = [
    "item_id",
    "category",
    "standard_or_regulation",
    "requirement_or_clause",
    "applicability",
    "project_readiness",
    "current_evidence",
    "external_gap",
    "execution_status",
    "certification_or_compliance_claim",
    "owner",
    "planned_gate",
    "risk_ids",
    "open_actions",
    "source_ref",
]
GAP_COLUMNS = [
    "gap_id",
    "item_id",
    "category",
    "standard_or_regulation",
    "gap_description",
    "execution_status",
    "severity_for_release",
    "blocking_for_operational_release",
    "owner",
    "planned_gate",
    "risk_ids",
    "open_actions",
    "source_ref",
]
CHECKLIST_COLUMNS = [
    "item_id",
    "category",
    "rule",
    "requirement",
    "status",
    "blocking_for_operational_release",
    "evidence_summary",
    "computed_result",
    "limitation",
    "owner",
    "open_actions",
    "risk_ids",
]
ARTIFACT_COLUMNS = ["phase", "path", "extension", "size_bytes", "sha256"]
ESCALATION_COLUMNS = [
    "escalation_id",
    "source_type",
    "source_id",
    "requirement_or_asset",
    "title",
    "initial_score",
    "residual_score",
    "residual_band",
    "risk_ids",
    "open_actions",
    "escalation_action",
    "owner",
    "due_gate",
    "disposition",
]
TRACE_COLUMNS = [
    "artifact_id",
    "artifact",
    "path",
    "requirements",
    "verification_method",
    "status",
]

CHECKLIST_STATUS: dict[str, str] = {
    "boundary_audit": "PASS_HOST_REFERENCE",
    "safety_requirements_traced": "PASS_HOST_REFERENCE",
    "fmea_complete": "PASS_WITH_LIMITATION",
    "fta_complete": "PASS_WITH_LIMITATION",
    "stride_complete": "PASS_WITH_LIMITATION",
    "crypto_and_secure_boot_external": "EXTERNAL_ACTION_REQUIRED",
    "target_build_and_hil": "BLOCKED_NOT_EXECUTED",
    "physical_test_cards": "BLOCKED_NOT_EXECUTED",
    "environmental_ip67_tests": "BLOCKED_NOT_EXECUTED",
    "emc_tests": "BLOCKED_NOT_EXECUTED",
    "battery_transport_safety": "EXTERNAL_ACTION_REQUIRED",
    "radio_spectrum_privacy_legal": "EXTERNAL_ACTION_REQUIRED",
    "machinery_functional_safety_standards": "EXTERNAL_ACTION_REQUIRED",
    "compliance_roadmap_complete": "PASS_WITH_LIMITATION",
    "residual_risk_escalated": "PASS_HOST_REFERENCE",
    "artifact_manifest_hashes": "PASS_WITH_LIMITATION",
    "provenance_and_determinism": "PASS_WITH_LIMITATION",
    "operational_release_authorization": "EXTERNAL_ACTION_REQUIRED",
}

PROVENANCE_INPUTS = [
    "10-safety-security-and-compliance/data/p10_parameters.json",
    "10-safety-security-and-compliance/data/p10_assessment_catalog.json",
    "10-safety-security-and-compliance/analysis/run_p10_analysis.py",
    "00-program-management/risk-register/risk_register.md",
    "01-requirements/system-requirements/system_requirements.md",
    "01-requirements/software-requirements/software_requirements.md",
    "01-requirements/safety-requirements/safety_requirements.md",
    "02-architecture/emc/emc_applicability_matrix.csv",
    "06-perception-and-autonomy/data/p6_analysis_results.json",
    "07-mission-comms-and-hmi/data/p7_analysis_results.json",
    "08-payload-and-cyber-security/data/p8_analysis_results.json",
    "08-payload-and-cyber-security/data/p8_boundary_audit.json",
    "09-verification-and-validation/data/p9_analysis_results.json",
    "09-verification-and-validation/data/p9_requirement_coverage.csv",
    "09-verification-and-validation/data/p9_test_cards.csv",
    "09-verification-and-validation/data/p9_boundary_scan.json",
]
PROVENANCE_OUTPUTS = [
    "10-safety-security-and-compliance/data/p10_fmea.csv",
    "10-safety-security-and-compliance/data/p10_fta_cut_sets.csv",
    "10-safety-security-and-compliance/data/p10_fta_importance.csv",
    "10-safety-security-and-compliance/data/p10_fta_tree_summary.csv",
    "10-safety-security-and-compliance/data/p10_threat_model.csv",
    "10-safety-security-and-compliance/data/p10_safety_requirements.csv",
    "10-safety-security-and-compliance/data/p10_compliance_roadmap.csv",
    "10-safety-security-and-compliance/data/p10_external_gaps.csv",
    "10-safety-security-and-compliance/data/p10_release_checklist.csv",
    "10-safety-security-and-compliance/data/p10_artifact_index.csv",
    "10-safety-security-and-compliance/data/p10_traceability.csv",
    "10-safety-security-and-compliance/data/p10_risk_escalation.csv",
    "10-safety-security-and-compliance/data/p10_analysis_results.json",
    "10-safety-security-and-compliance/data/p10_boundary_scan.json",
    "10-safety-security-and-compliance/plots/p10_fmea_rpn.svg",
    "10-safety-security-and-compliance/plots/p10_fta_importance.svg",
    "10-safety-security-and-compliance/plots/p10_stride_risk.svg",
    "10-safety-security-and-compliance/plots/p10_compliance_readiness.svg",
    "10-safety-security-and-compliance/safety/p10_safety_security_case.md",
    "10-safety-security-and-compliance/compliance/p10_compliance_roadmap.md",
    "10-safety-security-and-compliance/release/p10_release_checklist.md",
    "10-safety-security-and-compliance/release/p10_release_manifest.json",
    "10-safety-security-and-compliance/verification/p10_assurance_report.md",
    "12-results-and-evidence/p10/p10_assurance_summary.md",
]
EXPECTED_COUNTS = {
    "safety_requirements": 23,
    "fmea_modes": 23,
    "fmea_residual_high_or_critical": 8,
    "fta_trees": 2,
    "fta_cut_sets": 12,
    "fta_basic_events": 13,
    "fta_min_cut_set_order": 2,
    "fta_single_order_cut_sets": 0,
    "stride_threats": 18,
    "stride_categories": 6,
    "stride_residual_high_or_critical": 5,
    "compliance_items": 34,
    "compliance_external_gaps": 33,
    "compliance_tailored_out": 1,
    "release_checklist_items": 18,
    "release_checklist_pass_host_reference": 3,
    "release_checklist_pass_with_limitation": 6,
    "release_checklist_external_action_required": 5,
    "release_checklist_blocked_not_executed": 4,
    "release_checklist_blocking_true": 9,
    "risk_escalations": 13,
    "artifact_index_entries": 244,
    "traceability_rows": 20,
    "boundary_checks": 10,
}
SAFETY_KEYS = {
    "single_placement_gate_sole_release_path",
    "no_direct_release_authority",
    "soc_advisory_only",
    "no_second_release_path",
    "no_excluded_functionality",
    "no_destructive_anti_tamper",
    "visible_recoverable_payload",
    "host_only_not_bench_hil_emc_field",
    "physical_cards_not_executed",
    "no_crypto_validation_claim",
    "no_certification_or_compliance_claim",
    "no_operational_release_authorization",
    "simulation_never_labelled_as_physical_evidence",
}
# Forbidden identifier fragments are assembled at runtime so this source file
# does not contain the literal prohibited tokens.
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
TOKENS = "|".join("".join(parts) for parts in _FORBIDDEN_FRAGMENTS)
FORBIDDEN_IDENTIFIER_RE = re.compile(rf"(?:^|[._-])({TOKENS})(?:[._-]|$)", re.IGNORECASE)
BACKTICK_RE = re.compile(r"(?<!`)`([^`\n]+)`(?!`)")
CALL_RE = re.compile(r"\bhal_(latch_enable_set|set_cell_driver)\s*\(")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _close(actual: Any, expected: Any, rel: float = 1e-12, abs_tol: float = 1e-17) -> bool:
    if isinstance(actual, bool) or isinstance(expected, bool):
        return False
    if not isinstance(actual, (int, float)) or not isinstance(expected, (int, float)):
        return False
    return math.isclose(float(actual), float(expected), rel_tol=rel, abs_tol=abs_tol)


def _expect(errors: list[str], condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def _load_json_object(path: Path, label: str, errors: list[str]) -> dict[str, Any] | None:
    if not path.is_file():
        errors.append(f"missing required P10 file: {label}")
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{label}: invalid JSON ({exc})")
        return None
    if not isinstance(data, dict):
        errors.append(f"{label}: top-level JSON must be an object")
        return None
    return data


def _read_csv(
    path: Path, columns: list[str], label: str, errors: list[str]
) -> list[dict[str, str]] | None:
    if not path.is_file():
        errors.append(f"missing required P10 file: {label}")
        return None
    try:
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames != columns:
                errors.append(f"{label}: unexpected columns {reader.fieldnames}")
                return None
            return list(reader)
    except OSError as exc:
        errors.append(f"{label}: cannot read CSV ({exc})")
        return None


def _forbidden_hits(text: str) -> list[str]:
    hits = [match.group(0) for match in FORBIDDEN_IDENTIFIER_RE.finditer(text)]
    for match in BACKTICK_RE.finditer(text):
        if FORBIDDEN_IDENTIFIER_RE.search(match.group(1)):
            hits.append(match.group(0))
    return hits


def _split_tokens(value: str) -> list[str]:
    return sorted(token.strip() for token in value.split(";") if token.strip())


def _join_tokens(values: Sequence[str]) -> str:
    return "; ".join(sorted(set(values)))


def _validate_docs(project_root: Path, errors: list[str]) -> None:
    for relative in REQUIRED_FILES:
        if not (project_root / relative).is_file():
            errors.append(f"missing required P10 file: {relative}")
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
    doc_paths = [project_root / relative for relative in REQUIRED_FILES if relative.endswith(".md")]
    for path in sorted(set(doc_paths)):
        if not path.is_file():
            continue
        relative = path.relative_to(project_root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        for token in BACKTICK_RE.findall(text):
            if FORBIDDEN_IDENTIFIER_RE.search(token):
                errors.append(f"{relative}: forbidden identifier token in `{token}`")
    generator = project_root / P10 / "analysis/run_p10_analysis.py"
    if generator.is_file() and _forbidden_hits(
        generator.read_text(encoding="utf-8", errors="replace")
    ):
        errors.append(f"{P10}/analysis/run_p10_analysis.py: forbidden identifier token")


def _validate_parameters(params: dict[str, Any], errors: list[str]) -> None:
    _expect(
        errors,
        params.get("schema_version") == "1.0"
        and params.get("phase") == "P10"
        and params.get("revision") == "P10-RevA"
        and params.get("baseline_date") == "2026-12-19",
        "p10_parameters.json: expected schema 1.0 / P10 / P10-RevA / 2026-12-19",
    )
    _expect(
        errors,
        params.get("status") == STATUS and params.get("disposition") == DISPOSITION,
        "p10_parameters.json: unexpected status or disposition",
    )
    scope = params.get("scope")
    if not isinstance(scope, dict):
        errors.append("p10_parameters.json: missing scope object")
    else:
        expected_scope = {
            "project": "stage-2/02-biomimetic-marker-robot",
            "phase": "P10",
            "release_authority": RELEASE_AUTHORITY,
            "single_placement_gate_sole_release_path": True,
            "soc_advisory_only": True,
            "host_reference_only": True,
            "physical_execution": "NOT_EXECUTED",
            "external_evidence": "NONE",
            "operational_release_authorized": False,
            "release_approved": False,
            "certification_claimed": False,
            "compliance_claimed": False,
        }
        for key, expected in expected_scope.items():
            _expect(
                errors,
                scope.get(key) == expected,
                f"p10_parameters.json: scope.{key} must be {expected!r}",
            )
    safety = params.get("safety")
    if not isinstance(safety, dict):
        errors.append("p10_parameters.json: missing safety flags")
    else:
        _expect(
            errors,
            set(safety) == SAFETY_KEYS,
            "p10_parameters.json: safety flags do not match the expected 13-key set",
        )
        for key, value in safety.items():
            _expect(
                errors,
                value is True,
                f"p10_parameters.json: safety flag {key} must be true",
            )
    counts = params.get("expected_counts")
    if not isinstance(counts, dict):
        errors.append("p10_parameters.json: missing expected_counts")
    else:
        for key, expected in EXPECTED_COUNTS.items():
            _expect(
                errors,
                counts.get(key) == expected,
                f"p10_parameters.json: expected_counts.{key} must be {expected}",
            )
    scoring = params.get("scoring")
    if not isinstance(scoring, dict):
        errors.append("p10_parameters.json: missing scoring thresholds")
    else:
        expected_fmea = {
            "scale_min": 1,
            "scale_max": 10,
            "critical_min": 200,
            "high_min": 100,
            "medium_min": 50,
        }
        expected_stride = {
            "scale_min": 1,
            "scale_max": 5,
            "critical_min": 20,
            "high_min": 12,
            "medium_min": 6,
        }
        _expect(
            errors,
            scoring.get("fmea") == expected_fmea,
            "p10_parameters.json: FMEA scoring thresholds modified",
        )
        _expect(
            errors,
            scoring.get("stride") == expected_stride,
            "p10_parameters.json: STRIDE scoring thresholds modified",
        )
    policy = params.get("compliance_policy")
    if not isinstance(policy, dict):
        errors.append("p10_parameters.json: missing compliance_policy")
    else:
        required_categories = [
            "BATTERY",
            "EMC_MIL_STD_461_STYLE",
            "ENVIRONMENTAL_MIL_STD_810H",
            "FUNCTIONAL_SAFETY_LIFECYCLE",
            "INGRESS_IP67",
            "MACHINERY_ROBOT_SAFETY",
            "MATERIALS_SUPPLY_CHAIN",
            "PRIVACY",
            "PRODUCT_SECURITY",
            "RADIO_SPECTRUM",
        ]
        expected_policy: dict[str, Any] = {
            "claim_status": CLAIM_STATUS,
            "execution_status_required": "NOT_EXECUTED",
            "required_gap_categories": required_categories,
            "emc_matrix_path": "02-architecture/emc/emc_applicability_matrix.csv",
            "emc_expected_methods": 13,
            "emc_expected_planned_not_executed": 12,
            "emc_expected_tailored_out": 1,
            "emc_owner": "Electrical + EMC + V&V",
            "emc_open_actions": "OA-20; OA-21",
            "emc_risk_ids": "RISK-008; RISK-020; RISK-024",
            "emc_planned_gate": "P12",
            "emc_source_ref": "02-architecture/emc/emc_applicability_matrix.csv",
        }
        for key, expected in expected_policy.items():
            _expect(
                errors,
                policy.get(key) == expected,
                f"p10_parameters.json: compliance_policy.{key} modified",
            )
    index = params.get("artifact_index")
    if not isinstance(index, dict):
        errors.append("p10_parameters.json: missing artifact_index policy")
    else:
        phases = [
            "00-program-management",
            "01-requirements",
            "02-architecture",
            "03-mechanical-design-and-manufacturing",
            "04-power-and-energy",
            "05-embedded-control-and-avionics",
            "06-perception-and-autonomy",
            "07-mission-comms-and-hmi",
            "08-payload-and-cyber-security",
            "09-verification-and-validation",
        ]
        _expect(
            errors,
            index.get("phases") == phases,
            "p10_parameters.json: artifact_index.phases modified",
        )
        _expect(
            errors,
            index.get("allowed_extensions")
            == [".md", ".csv", ".json", ".svg", ".py", ".c", ".h", ".stl"],
            "p10_parameters.json: artifact_index.allowed_extensions modified",
        )
        _expect(
            errors,
            index.get("excluded_path_parts")
            == ["__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", "build", ".git"],
            "p10_parameters.json: artifact_index.excluded_path_parts modified",
        )
        _expect(
            errors,
            index.get("expected_entries") == 244,
            "p10_parameters.json: artifact_index.expected_entries must be 244",
        )
        _expect(
            errors,
            isinstance(index.get("database_note"), str) and bool(index.get("database_note")),
            "p10_parameters.json: artifact_index.database_note missing",
        )
    boundary = params.get("boundary")
    if not isinstance(boundary, dict):
        errors.append("p10_parameters.json: missing boundary policy")
    else:
        _expect(
            errors,
            boundary.get("release_authority") == RELEASE_AUTHORITY
            and boundary.get("expected_single_gate_caller")
            == "05-embedded-control-and-avionics/firmware/src/payload_gate.c"
            and boundary.get("expected_gate_call_sites") == 9
            and boundary.get("expected_firmware_files_scanned") == 40
            and boundary.get("max_forbidden_hits") == 0
            and boundary.get("generator_is_analysis_only") is True
            and boundary.get("no_bench_or_field_evidence") is True
            and boundary.get("expected_physical_cards_not_executed") == 28
            and boundary.get("expected_physical_categories")
            == ["BENCH", "DROP", "EMC", "ENVIRONMENTAL", "FIELD", "HIL"],
            "p10_parameters.json: boundary policy modified",
        )
        _expect(
            errors,
            boundary.get("scanned_extensions") == [".md", ".json", ".csv", ".svg", ".py"]
            and boundary.get("scan_excluded_names")
            == [
                "p10_boundary_scan.json",
                "p10_provenance.json",
                "p10_release_manifest.json",
            ],
            "p10_parameters.json: boundary scan policy modified",
        )


# ---------------------------------------------------------------------------
# Independent recomputation helpers
# ---------------------------------------------------------------------------


def _fmea_band(rpn: int, scoring: dict[str, Any]) -> str:
    if rpn >= int(scoring["critical_min"]):
        return "CRITICAL"
    if rpn >= int(scoring["high_min"]):
        return "HIGH"
    if rpn >= int(scoring["medium_min"]):
        return "MEDIUM"
    return "LOW"


def _stride_band(score: int, scoring: dict[str, Any]) -> str:
    if score >= int(scoring["critical_min"]):
        return "CRITICAL"
    if score >= int(scoring["high_min"]):
        return "HIGH"
    if score >= int(scoring["medium_min"]):
        return "MEDIUM"
    return "LOW"


def _eval_gate(node: dict[str, Any], values: dict[str, bool]) -> bool:
    if "event" in node:
        return values[str(node["event"])]
    child_values = [_eval_gate(child, values) for child in node.get("children", [])]
    gate_type = str(node["gate_type"])
    if gate_type == "AND":
        return all(child_values)
    if gate_type == "OR":
        return any(child_values)
    raise ValueError(f"unsupported gate type: {gate_type}")


def _gate_count(node: dict[str, Any]) -> int:
    if "event" in node:
        return 0
    return 1 + sum(_gate_count(child) for child in node.get("children", []))


def _csv_value(value: Any) -> str:
    return str(value)


def _validate_provenance(project_root: Path, params: dict[str, Any], errors: list[str]) -> None:
    path = project_root / DATA / "p10_provenance.json"
    prov = _load_json_object(path, "data/p10_provenance.json", errors)
    if prov is None:
        return
    _expect(
        errors,
        prov.get("schema_version") == "1.0"
        and prov.get("phase") == "P10"
        and prov.get("revision") == params.get("revision")
        and prov.get("baseline_date") == params.get("baseline_date"),
        "p10_provenance.json: unexpected schema/phase/revision/baseline_date",
    )
    if "No timestamps" not in str(prov.get("determinism", "")):
        errors.append("p10_provenance.json: determinism statement missing")
    serialized = json.dumps(
        {key: prov.get(key) for key in ("hashes", "algorithms", "boundary")},
        sort_keys=True,
    ).lower()
    for banned in ("python_version", "platform", "hostname", "git_commit"):
        if banned in serialized:
            errors.append(
                f"p10_provenance.json: platform/timestamp field {banned} must not be embedded"
            )
    hashes = prov.get("hashes")
    if not isinstance(hashes, dict):
        errors.append("p10_provenance.json: missing hashes object")
        return
    named = {
        "parameters": PROVENANCE_INPUTS[0],
        "catalog": PROVENANCE_INPUTS[1],
        "analysis_script": PROVENANCE_INPUTS[2],
    }
    for key, relative in named.items():
        entry = hashes.get(key)
        target = project_root / relative
        expected_hash = _sha256(target) if target.is_file() else None
        if (
            not isinstance(entry, dict)
            or entry.get("path") != relative
            or entry.get("sha256") != expected_hash
        ):
            errors.append(f"p10_provenance.json: hashes.{key} does not match {relative}")
    inputs = hashes.get("inputs")
    outputs = hashes.get("outputs")
    if not isinstance(inputs, list) or not isinstance(outputs, list):
        errors.append("p10_provenance.json: hashes.inputs and hashes.outputs must be lists")
        return
    expected_inputs = PROVENANCE_INPUTS[3:]
    if [entry.get("path") for entry in inputs if isinstance(entry, dict)] != expected_inputs:
        errors.append("p10_provenance.json: input path list or order differs from expected")
    if [entry.get("path") for entry in outputs if isinstance(entry, dict)] != PROVENANCE_OUTPUTS:
        errors.append("p10_provenance.json: output path list or order differs from expected")
    if len(inputs) != 13 or len(outputs) != 24:
        errors.append(
            f"p10_provenance.json: expected 13 other inputs and 24 outputs, found {len(inputs)}/{len(outputs)}"
        )
    self_rel = f"{P10}/data/p10_provenance.json"
    for entry in inputs + outputs:
        if not isinstance(entry, dict):
            errors.append("p10_provenance.json: hash entry must be an object")
            continue
        relative = str(entry.get("path", ""))
        if relative == self_rel:
            errors.append("p10_provenance.json: provenance must not hash itself")
            continue
        target = project_root / relative
        if not target.is_file():
            errors.append(f"p10_provenance.json: hashed file missing: {relative}")
        elif entry.get("sha256") != _sha256(target):
            errors.append(f"p10_provenance.json: sha256 mismatch for {relative}")
    boundary_cfg = prov.get("boundary")
    _expect(
        errors,
        isinstance(boundary_cfg, dict)
        and boundary_cfg.get("release_authority") == RELEASE_AUTHORITY
        and boundary_cfg.get("claim_status") == CLAIM_STATUS
        and boundary_cfg.get("operational_release_authorized") is False
        and boundary_cfg.get("release_approved") is False
        and boundary_cfg.get("physical_execution") == "NOT_EXECUTED"
        and boundary_cfg.get("external_evidence") == "NONE"
        and boundary_cfg.get("bench_or_field_evidence") == "NONE",
        "p10_provenance.json: boundary block guard failed",
    )


def _validate_results_meta(
    project_root: Path, params: dict[str, Any], results: dict[str, Any], errors: list[str]
) -> None:
    _expect(
        errors,
        results.get("schema_version") == "1.0"
        and results.get("phase") == "P10"
        and results.get("revision") == params.get("revision")
        and results.get("baseline_date") == params.get("baseline_date")
        and results.get("overall") == OVERALL
        and results.get("status") == STATUS
        and results.get("disposition") == DISPOSITION
        and results.get("claim_status") == CLAIM_STATUS
        and results.get("release_authority") == RELEASE_AUTHORITY,
        "p10_analysis_results.json: top-level metadata mismatch",
    )
    if results.get("safety_flags") != params.get("safety"):
        errors.append("p10_analysis_results.json: safety_flags differ from parameters")
    expected_hashes = {relative: _sha256(project_root / relative) for relative in PROVENANCE_INPUTS}
    if results.get("input_hashes") != expected_hashes:
        errors.append("p10_analysis_results.json: input_hashes do not match committed inputs")
    summary = results.get("summary")
    if not isinstance(summary, dict):
        errors.append("p10_analysis_results.json: missing summary")
        return
    expected_scalars = {
        "overall": OVERALL,
        "status": STATUS,
        "disposition": DISPOSITION,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "operational_release_authorized": False,
        "release_approved": False,
        "certification_claimed": False,
        "compliance_claimed": False,
        "physical_execution": "NOT_EXECUTED",
        "external_evidence": "NONE",
        "bench_or_field_evidence": "NONE",
        "host_only_not_bench_hil_emc_field": True,
        "physical_cards_not_executed_flag": True,
        "no_crypto_validation_claim": True,
        "no_certification_or_compliance_claim": True,
        "no_operational_release_authorization": True,
        "simulation_never_labelled_as_physical_evidence": True,
    }
    for key, expected in expected_scalars.items():
        if summary.get(key) != expected:
            errors.append(f"p10_analysis_results.json: summary.{key} must be {expected!r}")


def _validate_fmea(
    project_root: Path,
    params: dict[str, Any],
    results: dict[str, Any],
    catalog: dict[str, Any],
    errors: list[str],
) -> tuple[list[dict[str, Any]], dict[str, Any]] | None:
    modes = catalog.get("fmea_modes")
    if not isinstance(modes, list):
        errors.append("catalog: fmea_modes must be a list")
        return None
    scoring = params["scoring"]["fmea"]
    rows: list[dict[str, Any]] = []
    for mode in modes:
        if not isinstance(mode, dict):
            errors.append("catalog: FMEA mode must be an object")
            return None
        values = [
            int(mode[key])
            for key in (
                "severity",
                "occurrence",
                "detection",
                "residual_severity",
                "residual_occurrence",
                "residual_detection",
            )
        ]
        if any(
            not (int(scoring["scale_min"]) <= value <= int(scoring["scale_max"]))
            for value in values
        ):
            errors.append(f"catalog: FMEA score out of range in {mode.get('fm_id')}")
            return None
        severity, occurrence, detection, r_sev, r_occ, r_det = values
        initial_rpn = severity * occurrence * detection
        residual_rpn = r_sev * r_occ * r_det
        initial_band = _fmea_band(initial_rpn, scoring)
        residual_band = _fmea_band(residual_rpn, scoring)
        row = dict(mode)
        row.update(
            {
                "severity": severity,
                "occurrence": occurrence,
                "detection": detection,
                "initial_rpn": initial_rpn,
                "initial_risk_band": initial_band,
                "residual_severity": r_sev,
                "residual_occurrence": r_occ,
                "residual_detection": r_det,
                "residual_rpn": residual_rpn,
                "residual_risk_band": residual_band,
                "risk_reduction": initial_rpn - residual_rpn,
                "escalation_required": "true" if residual_band in {"CRITICAL", "HIGH"} else "false",
            }
        )
        rows.append(row)
    bands = ("CRITICAL", "HIGH", "MEDIUM", "LOW")
    initial_counts = {
        band: sum(1 for row in rows if row["initial_risk_band"] == band) for band in bands
    }
    residual_counts = {
        band: sum(1 for row in rows if row["residual_risk_band"] == band) for band in bands
    }
    escalated = sum(1 for row in rows if row["escalation_required"] == "true")
    summary = {
        "mode_count": len(rows),
        "safety_requirements_covered": len({str(row["saf_id"]) for row in rows}),
        "all_23_saf_covered": len({str(row["saf_id"]) for row in rows}) == 23,
        "initial_band_counts": initial_counts,
        "residual_band_counts": residual_counts,
        "initial_critical": initial_counts["CRITICAL"],
        "initial_high": initial_counts["HIGH"],
        "initial_high_or_critical": initial_counts["CRITICAL"] + initial_counts["HIGH"],
        "residual_critical": residual_counts["CRITICAL"],
        "residual_high": residual_counts["HIGH"],
        "residual_high_or_critical": residual_counts["CRITICAL"] + residual_counts["HIGH"],
        "escalated": escalated,
        "max_initial_rpn": max(int(row["initial_rpn"]) for row in rows),
        "max_residual_rpn": max(int(row["residual_rpn"]) for row in rows),
        "mean_initial_rpn": round(sum(int(row["initial_rpn"]) for row in rows) / len(rows), 3),
        "mean_residual_rpn": round(sum(int(row["residual_rpn"]) for row in rows) / len(rows), 3),
        "total_rpn_reduction": sum(int(row["risk_reduction"]) for row in rows),
        "modes_with_positive_reduction": sum(1 for row in rows if int(row["risk_reduction"]) > 0),
        "scoring_formula": "RPN = severity * occurrence * detection (1-10 scales)",
        "bands": {
            "CRITICAL": f">={scoring['critical_min']}",
            "HIGH": f">={scoring['high_min']}",
            "MEDIUM": f">={scoring['medium_min']}",
            "LOW": f"<{scoring['medium_min']}",
        },
    }
    if len(rows) != EXPECTED_COUNTS["fmea_modes"]:
        errors.append(f"FMEA: expected {EXPECTED_COUNTS['fmea_modes']} modes, found {len(rows)}")
    if not summary["all_23_saf_covered"]:
        errors.append("FMEA: not all 23 SAF requirements are covered one-to-one")
    if (summary["initial_critical"], summary["initial_high"]) != (4, 16) or summary[
        "initial_high_or_critical"
    ] != 20:
        errors.append("FMEA: initial band counts differ from expected 4 critical / 16 high")
    if (summary["residual_critical"], summary["residual_high"]) != (0, 8) or summary[
        "residual_high_or_critical"
    ] != 8:
        errors.append("FMEA: residual band counts differ from expected 0 critical / 8 high")
    if (
        summary["total_rpn_reduction"] != 1665
        or summary["max_initial_rpn"] != 252
        or summary["max_residual_rpn"] != 189
    ):
        errors.append("FMEA: expected total reduction 1665, max initial 252, max residual 189")
    if summary["mean_initial_rpn"] != 151.783 or summary["mean_residual_rpn"] != 79.391:
        errors.append("FMEA: mean RPN values differ from expected 151.783 / 79.391")

    block = results.get("fmea")
    if not isinstance(block, dict):
        errors.append("p10_analysis_results.json: missing fmea block")
        return rows, summary
    if block.get("columns") != FMEA_COLUMNS:
        errors.append("p10_analysis_results.json: fmea.columns mismatch")
    if block.get("rows") != rows:
        errors.append("p10_analysis_results.json: fmea.rows differ from independent recomputation")
    if block.get("summary") != summary:
        errors.append(
            "p10_analysis_results.json: fmea.summary differs from independent recomputation"
        )

    csv_rows = _read_csv(
        project_root / DATA / "p10_fmea.csv", FMEA_COLUMNS, "data/p10_fmea.csv", errors
    )
    if csv_rows is not None:
        expected_csv = [
            {column: _csv_value(row[column]) for column in FMEA_COLUMNS} for row in rows
        ]
        if csv_rows != expected_csv:
            errors.append("data/p10_fmea.csv: rows differ from independent recomputation")
    return rows, summary


def _validate_fta(
    project_root: Path, results: dict[str, Any], catalog: dict[str, Any], errors: list[str]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]] | None:
    trees = catalog.get("fta_trees")
    if not isinstance(trees, list):
        errors.append("catalog: fta_trees must be a list")
        return None
    tree_rows: list[dict[str, Any]] = []
    cut_rows: list[dict[str, Any]] = []
    importance_rows: list[dict[str, Any]] = []
    all_cut_sum = 0.0
    total_basic = 0
    for tree in trees:
        if not isinstance(tree, dict):
            errors.append("catalog: FTA tree must be an object")
            return None
        events = tree.get("basic_events", [])
        event_ids = [str(event["event_id"]) for event in events]
        probabilities = [float(event["probability_per_hour"]) for event in events]
        count = len(events)
        top_node = tree["tree"]
        top_probability = 0.0
        true_sets: list[int] = []
        conditional_true = [0.0] * count
        conditional_false = [0.0] * count
        for mask in range(1 << count):
            values = {event_ids[index]: bool(mask & (1 << index)) for index in range(count)}
            if not _eval_gate(top_node, values):
                continue
            weight = 1.0
            for index in range(count):
                weight *= (
                    probabilities[index] if (mask & (1 << index)) else (1.0 - probabilities[index])
                )
            top_probability += weight
            true_sets.append(mask)
            for index in range(count):
                cweight = 1.0
                for other in range(count):
                    if other == index:
                        continue
                    cweight *= (
                        probabilities[other]
                        if (mask & (1 << other))
                        else (1.0 - probabilities[other])
                    )
                if mask & (1 << index):
                    conditional_true[index] += cweight
                else:
                    conditional_false[index] += cweight
        unique_sets = sorted(
            {
                frozenset(index for index in range(count) if mask & (1 << index))
                for mask in true_sets
            },
            key=lambda item: (len(item), sorted(item)),
        )
        minimal = [item for item in unique_sets if not any(other < item for other in unique_sets)]
        cut_sets: list[dict[str, Any]] = []
        for order_index, cut in enumerate(minimal, start=1):
            indices = sorted(cut)
            probability = 1.0
            for index in indices:
                probability *= probabilities[index]
            cut_sets.append(
                {
                    "tree_id": str(tree["tree_id"]),
                    "tree_title": str(tree["title"]),
                    "top_event": str(tree["top_event"]),
                    "cut_set_id": f"{tree['tree_id']}-CS-{order_index:02d}",
                    "order": len(indices),
                    "basic_events": "; ".join(event_ids[index] for index in indices),
                    "basic_event_count": len(indices),
                    "cut_set_probability_per_hour": probability,
                    "exact_top_probability_per_hour": top_probability,
                }
            )
        cut_sum = 0.0
        for cut_row in cut_sets:
            cut_sum += float(cut_row["cut_set_probability_per_hour"])
        if cut_sum < top_probability - 1e-18:
            errors.append(f"FTA {tree.get('tree_id')}: cut-set sum is not an upper bound")
        importance: list[dict[str, Any]] = []
        for index, event in enumerate(events):
            p_true = conditional_true[index]
            p_false = conditional_false[index]
            importance.append(
                {
                    "tree_id": str(tree["tree_id"]),
                    "event_id": event_ids[index],
                    "description": str(event["description"]),
                    "probability_per_hour": probabilities[index],
                    "birnbaum_importance": p_true - p_false,
                    "fussell_vesely_importance": (top_probability - p_false) / top_probability,
                    "raw_importance": p_true / top_probability,
                    "risk_reduction_per_hour": top_probability - p_false,
                    "risk_achievement_per_hour": p_true - top_probability,
                }
            )
        fv_order = sorted(
            range(len(importance)),
            key=lambda i: (-float(importance[i]["fussell_vesely_importance"]), event_ids[i]),
        )
        for rank, position in enumerate(fv_order, start=1):
            importance[position]["fv_rank"] = rank
        birnbaum_order = sorted(
            range(len(importance)),
            key=lambda i: (-float(importance[i]["birnbaum_importance"]), event_ids[i]),
        )
        for rank, position in enumerate(birnbaum_order, start=1):
            importance[position]["birnbaum_rank"] = rank
        orders = [int(row["order"]) for row in cut_sets]
        summary_row = {
            "tree_id": str(tree["tree_id"]),
            "tree_title": str(tree["title"]),
            "top_event": str(tree["top_event"]),
            "description": str(tree["description"]),
            "saf_ids": [str(item) for item in tree.get("saf_ids", [])],
            "basic_event_count": count,
            "gate_count": _gate_count(top_node),
            "cut_set_count": len(cut_sets),
            "min_cut_set_order": min(orders) if orders else 0,
            "max_cut_set_order": max(orders) if orders else 0,
            "single_order_cut_sets": sum(1 for order in orders if order == 1),
            "top_probability_per_hour": top_probability,
            "top_probability_per_1000h": top_probability * 1000.0,
            "top_probability_per_million_hours": top_probability * 1e6,
            "cut_set_probability_sum_per_hour": cut_sum,
            "cut_set_sum_is_upper_bound": cut_sum >= top_probability - 1e-18,
            "probability_is_illustrative": True,
            "assumptions": (
                "Independent basic events; constant illustrative per-hour engineering allocations; "
                "no common-cause, repair, dormancy or field-reliability model."
            ),
            "method": "exact truth-table enumeration over all 2^n basic-event states",
        }
        tree_rows.append(summary_row)
        total_basic += count
        all_cut_sum += cut_sum
        for cut_row in cut_sets:
            cut_rows.append(
                {
                    **cut_row,
                    "cut_set_probability_sum_per_hour": cut_sum,
                    "probability_is_illustrative": "true",
                    "note": (
                        "Product of independent basic-event allocations; sum of cut-set probabilities "
                        "is an upper bound, exact top probability comes from full truth-table enumeration."
                    ),
                }
            )
        importance_rows.extend(importance)

    fta_summary = {
        "tree_count": len(tree_rows),
        "basic_event_count": total_basic,
        "cut_set_count": len(cut_rows),
        "min_cut_set_order": min(int(row["min_cut_set_order"]) for row in tree_rows),
        "max_cut_set_order": max(int(row["max_cut_set_order"]) for row in tree_rows),
        "single_order_cut_sets": sum(int(row["single_order_cut_sets"]) for row in tree_rows),
        "trees_without_single_order_cut_set": sum(
            1 for row in tree_rows if int(row["single_order_cut_sets"]) == 0
        ),
        "importance_rows": len(importance_rows),
        "max_top_probability_per_hour": max(
            float(row["top_probability_per_hour"]) for row in tree_rows
        ),
        "sum_cut_set_probability_per_hour": all_cut_sum,
        "probability_is_illustrative": True,
        "probability_unit": "per hour (illustrative engineering allocation, not field reliability)",
    }
    if (
        len(tree_rows) != 2
        or total_basic != 13
        or len(cut_rows) != 12
        or len(importance_rows) != 13
    ):
        errors.append(
            f"FTA: expected 2 trees / 13 basic events / 12 cut sets / 13 importance rows, "
            f"found {len(tree_rows)}/{total_basic}/{len(cut_rows)}/{len(importance_rows)}"
        )
    if fta_summary["min_cut_set_order"] != 2 or fta_summary["single_order_cut_sets"] != 0:
        errors.append("FTA: expected minimum cut-set order 2 with zero single-order cut sets")
    tree_map = {row["tree_id"]: row for row in tree_rows}
    if not _close(
        tree_map.get("TOP_UNINTENDED_RELEASE", {}).get("top_probability_per_hour"),
        3.8976795074270404e-11,
        rel=1e-12,
        abs_tol=1e-22,
    ):
        errors.append("FTA: TOP_UNINTENDED_RELEASE exact top probability mismatch")
    if not _close(
        tree_map.get("TOP_LOSS_OF_SAFE_STOP", {}).get("top_probability_per_hour"),
        6.04089381700036e-08,
        rel=1e-12,
        abs_tol=1e-19,
    ):
        errors.append("FTA: TOP_LOSS_OF_SAFE_STOP exact top probability mismatch")

    block = results.get("fta")
    if not isinstance(block, dict):
        errors.append("p10_analysis_results.json: missing fta block")
        return cut_rows, importance_rows, tree_rows, fta_summary

    def compare_rows(
        actual: Any, expected: list[dict[str, Any]], label: str, exact_keys: set[str]
    ) -> None:
        if not isinstance(actual, list) or len(actual) != len(expected):
            errors.append(f"{label}: row count mismatch")
            return
        for index, (got, want) in enumerate(zip(actual, expected, strict=False)):
            if not isinstance(got, dict) or set(got) != set(want):
                errors.append(f"{label}[{index}]: keys differ")
                continue
            for key, expected_value in want.items():
                actual_value = got.get(key)
                if key in exact_keys:
                    if actual_value != expected_value:
                        errors.append(f"{label}[{index}].{key}: value differs from recomputation")
                else:
                    if not _close(actual_value, expected_value):
                        errors.append(f"{label}[{index}].{key}: value differs from recomputation")

    if block.get("tree_columns") != FTA_TREE_COLUMNS:
        errors.append("p10_analysis_results.json: fta.tree_columns mismatch")
    if block.get("cut_sets_columns") != FTA_CUT_COLUMNS:
        errors.append("p10_analysis_results.json: fta.cut_sets_columns mismatch")
    if block.get("importance_columns") != FTA_IMPORTANCE_COLUMNS:
        errors.append("p10_analysis_results.json: fta.importance_columns mismatch")
    compare_rows(
        block.get("trees"),
        tree_rows,
        "fta.trees",
        {
            "tree_id",
            "tree_title",
            "top_event",
            "description",
            "saf_ids",
            "basic_event_count",
            "gate_count",
            "cut_set_count",
            "min_cut_set_order",
            "max_cut_set_order",
            "single_order_cut_sets",
            "cut_set_sum_is_upper_bound",
            "probability_is_illustrative",
            "assumptions",
            "method",
        },
    )
    compare_rows(
        block.get("cut_sets"),
        cut_rows,
        "fta.cut_sets",
        {
            "tree_id",
            "tree_title",
            "top_event",
            "cut_set_id",
            "order",
            "basic_events",
            "basic_event_count",
            "probability_is_illustrative",
            "note",
        },
    )
    compare_rows(
        block.get("importance"),
        importance_rows,
        "fta.importance",
        {"tree_id", "event_id", "description", "fv_rank", "birnbaum_rank"},
    )
    if block.get("summary") != fta_summary:
        errors.append("p10_analysis_results.json: fta.summary differs from recomputation")

    csv_cut = _read_csv(
        project_root / DATA / "p10_fta_cut_sets.csv",
        FTA_CUT_COLUMNS,
        "data/p10_fta_cut_sets.csv",
        errors,
    )
    if csv_cut is not None:
        if len(csv_cut) != len(cut_rows):
            errors.append("data/p10_fta_cut_sets.csv: row count mismatch")
        else:
            float_keys = {
                "cut_set_probability_per_hour",
                "exact_top_probability_per_hour",
                "cut_set_probability_sum_per_hour",
            }
            int_keys = {"order", "basic_event_count"}
            for index, (got, want) in enumerate(zip(csv_cut, cut_rows, strict=False)):
                for column in FTA_CUT_COLUMNS:
                    if column in float_keys:
                        try:
                            ok = _close(float(got[column]), float(want[column]))
                        except ValueError:
                            ok = False
                    elif column in int_keys:
                        ok = got[column] == str(want[column])
                    else:
                        ok = got[column] == _csv_value(want[column])
                    if not ok:
                        errors.append(f"data/p10_fta_cut_sets.csv[{index}].{column}: mismatch")
    csv_importance = _read_csv(
        project_root / DATA / "p10_fta_importance.csv",
        FTA_IMPORTANCE_COLUMNS,
        "data/p10_fta_importance.csv",
        errors,
    )
    if csv_importance is not None:
        if len(csv_importance) != len(importance_rows):
            errors.append("data/p10_fta_importance.csv: row count mismatch")
        else:
            float_keys = {
                "probability_per_hour",
                "birnbaum_importance",
                "fussell_vesely_importance",
                "raw_importance",
                "risk_reduction_per_hour",
                "risk_achievement_per_hour",
            }
            exact_keys = {"tree_id", "event_id", "description", "fv_rank", "birnbaum_rank"}
            for index, (got, want) in enumerate(zip(csv_importance, importance_rows, strict=False)):
                for column in FTA_IMPORTANCE_COLUMNS:
                    if column in float_keys:
                        try:
                            ok = _close(float(got[column]), float(want[column]))
                        except ValueError:
                            ok = False
                    elif column in exact_keys:
                        ok = got[column] == str(want[column])
                    else:
                        ok = False
                    if not ok:
                        errors.append(f"data/p10_fta_importance.csv[{index}].{column}: mismatch")
    csv_trees = _read_csv(
        project_root / DATA / "p10_fta_tree_summary.csv",
        FTA_TREE_COLUMNS,
        "data/p10_fta_tree_summary.csv",
        errors,
    )
    if csv_trees is not None:
        if len(csv_trees) != len(tree_rows):
            errors.append("data/p10_fta_tree_summary.csv: row count mismatch")
        else:
            float_keys = {
                "top_probability_per_hour",
                "top_probability_per_1000h",
                "top_probability_per_million_hours",
                "cut_set_probability_sum_per_hour",
            }
            int_keys = {
                "basic_event_count",
                "gate_count",
                "cut_set_count",
                "min_cut_set_order",
                "single_order_cut_sets",
            }
            for index, (got, want) in enumerate(zip(csv_trees, tree_rows, strict=False)):
                for column in FTA_TREE_COLUMNS:
                    if column in float_keys:
                        try:
                            ok = _close(float(got[column]), float(want[column]))
                        except ValueError:
                            ok = False
                    elif column in int_keys:
                        ok = got[column] == str(want[column])
                    elif column == "probability_is_illustrative":
                        ok = got[column] == "True" and want[column] is True
                    else:
                        ok = got[column] == _csv_value(want[column])
                    if not ok:
                        errors.append(f"data/p10_fta_tree_summary.csv[{index}].{column}: mismatch")
    return cut_rows, importance_rows, tree_rows, fta_summary


def _validate_stride(
    project_root: Path,
    params: dict[str, Any],
    results: dict[str, Any],
    catalog: dict[str, Any],
    errors: list[str],
) -> tuple[list[dict[str, Any]], dict[str, Any]] | None:
    threats = catalog.get("stride_threats")
    if not isinstance(threats, list):
        errors.append("catalog: stride_threats must be a list")
        return None
    scoring = params["scoring"]["stride"]
    rows: list[dict[str, Any]] = []
    for threat in threats:
        if not isinstance(threat, dict):
            errors.append("catalog: STRIDE threat must be an object")
            return None
        values = [
            int(threat[key])
            for key in (
                "initial_likelihood",
                "initial_impact",
                "residual_likelihood",
                "residual_impact",
            )
        ]
        if any(
            not (int(scoring["scale_min"]) <= value <= int(scoring["scale_max"]))
            for value in values
        ):
            errors.append(f"catalog: STRIDE score out of range in {threat.get('threat_id')}")
            return None
        i_like, i_impact, r_like, r_impact = values
        initial_score = i_like * i_impact
        residual_score = r_like * r_impact
        initial_band = _stride_band(initial_score, scoring)
        residual_band = _stride_band(residual_score, scoring)
        row = dict(threat)
        row.update(
            {
                "initial_likelihood": i_like,
                "initial_impact": i_impact,
                "initial_score": initial_score,
                "initial_risk_band": initial_band,
                "residual_likelihood": r_like,
                "residual_impact": r_impact,
                "residual_score": residual_score,
                "residual_risk_band": residual_band,
                "risk_reduction": initial_score - residual_score,
                "escalation_required": "true" if residual_band in {"CRITICAL", "HIGH"} else "false",
                "external_validation_required": "true"
                if bool(threat["external_validation_required"])
                else "false",
            }
        )
        rows.append(row)
    categories: dict[str, int] = {}
    for row in rows:
        key = str(row["stride_category"])
        categories[key] = categories.get(key, 0) + 1
    bands = ("CRITICAL", "HIGH", "MEDIUM", "LOW")
    initial_counts = {
        band: sum(1 for row in rows if row["initial_risk_band"] == band) for band in bands
    }
    residual_counts = {
        band: sum(1 for row in rows if row["residual_risk_band"] == band) for band in bands
    }
    summary = {
        "threat_count": len(rows),
        "category_count": len(categories),
        "category_counts": dict(sorted(categories.items())),
        "each_category_three": all(count == 3 for count in categories.values())
        and len(categories) == 6,
        "initial_band_counts": initial_counts,
        "residual_band_counts": residual_counts,
        "initial_critical": initial_counts["CRITICAL"],
        "initial_high": initial_counts["HIGH"],
        "initial_high_or_critical": initial_counts["CRITICAL"] + initial_counts["HIGH"],
        "residual_critical": residual_counts["CRITICAL"],
        "residual_high": residual_counts["HIGH"],
        "residual_high_or_critical": residual_counts["CRITICAL"] + residual_counts["HIGH"],
        "escalated": sum(1 for row in rows if row["escalation_required"] == "true"),
        "external_validation_required": sum(
            1 for row in rows if row["external_validation_required"] == "true"
        ),
        "max_initial_score": max(int(row["initial_score"]) for row in rows),
        "max_residual_score": max(int(row["residual_score"]) for row in rows),
        "mean_initial_score": round(sum(int(row["initial_score"]) for row in rows) / len(rows), 3),
        "mean_residual_score": round(
            sum(int(row["residual_score"]) for row in rows) / len(rows), 3
        ),
        "total_score_reduction": sum(int(row["risk_reduction"]) for row in rows),
        "scoring_formula": "risk = likelihood * impact (1-5 scales)",
        "bands": {
            "CRITICAL": f">={scoring['critical_min']}",
            "HIGH": f">={scoring['high_min']}",
            "MEDIUM": f">={scoring['medium_min']}",
            "LOW": f"<{scoring['medium_min']}",
        },
    }
    if len(rows) != 18 or len(categories) != 6 or not summary["each_category_three"]:
        errors.append("STRIDE: expected 18 threats across 6 categories with 3 threats each")
    if (summary["initial_critical"], summary["initial_high"]) != (1, 12) or summary[
        "initial_high_or_critical"
    ] != 13:
        errors.append("STRIDE: initial band counts differ from expected 1 critical / 12 high")
    if (summary["residual_critical"], summary["residual_high"]) != (0, 5) or summary[
        "residual_high_or_critical"
    ] != 5:
        errors.append("STRIDE: residual band counts differ from expected 0 critical / 5 high")
    if summary["external_validation_required"] != 18 or summary["total_score_reduction"] != 84:
        errors.append("STRIDE: expected 18 external validations and total score reduction 84")
    if summary["max_initial_score"] != 20 or summary["max_residual_score"] != 15:
        errors.append("STRIDE: max scores differ from expected 20 initial / 15 residual")

    block = results.get("threat_model")
    if not isinstance(block, dict):
        errors.append("p10_analysis_results.json: missing threat_model block")
        return rows, summary
    if block.get("columns") != THREAT_COLUMNS:
        errors.append("p10_analysis_results.json: threat_model.columns mismatch")
    if block.get("rows") != rows:
        errors.append(
            "p10_analysis_results.json: threat_model.rows differ from independent recomputation"
        )
    if block.get("summary") != summary:
        errors.append("p10_analysis_results.json: threat_model.summary differs from recomputation")
    csv_rows = _read_csv(
        project_root / DATA / "p10_threat_model.csv",
        THREAT_COLUMNS,
        "data/p10_threat_model.csv",
        errors,
    )
    if csv_rows is not None:
        expected_csv = [
            {column: _csv_value(row[column]) for column in THREAT_COLUMNS} for row in rows
        ]
        if csv_rows != expected_csv:
            errors.append("data/p10_threat_model.csv: rows differ from independent recomputation")
    return rows, summary


# ---------------------------------------------------------------------------
# Safety traceability, compliance, checklist, escalation, index and manifest
# ---------------------------------------------------------------------------


def _load_safety_requirements(project_root: Path, errors: list[str]) -> list[dict[str, str]]:
    path = project_root / "01-requirements/safety-requirements/safety_requirements.md"
    if not path.is_file():
        errors.append("missing P1 safety requirements file")
        return []
    rows: list[dict[str, str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| SAF-"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 4:
            continue
        rows.append(
            {
                "saf_id": cells[0],
                "requirement": cells[1],
                "parent_sys": cells[2],
                "verification_methods": cells[3],
            }
        )
    if len(rows) != 23 or [row["saf_id"] for row in rows] != [
        f"SAF-{index:03d}" for index in range(1, 24)
    ]:
        errors.append(f"P1 safety requirements: expected SAF-001..SAF-023, found {len(rows)} rows")
    return rows


def _load_p9_coverage(project_root: Path, errors: list[str]) -> dict[str, dict[str, str]]:
    path = project_root / "09-verification-and-validation/data/p9_requirement_coverage.csv"
    if not path.is_file():
        errors.append("missing P9 requirement coverage CSV")
        return {}
    try:
        with path.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
    except OSError as exc:
        errors.append(f"cannot read P9 coverage CSV ({exc})")
        return {}
    return {row["req_id"]: row for row in rows if row.get("req_id")}


def _validate_traceability(
    project_root: Path,
    results: dict[str, Any],
    catalog: dict[str, Any],
    errors: list[str],
) -> None:
    trace = catalog.get("traceability")
    if not isinstance(trace, list) or len(trace) != 20:
        errors.append("catalog: traceability must contain 20 rows")
        return
    seen: list[str] = []
    for index, row in enumerate(trace):
        if not isinstance(row, dict) or set(row) != set(TRACE_COLUMNS):
            errors.append(f"catalog: traceability[{index}] has unexpected shape")
            return
        artifact_id = str(row["artifact_id"])
        seen.append(artifact_id)
        if row["status"] not in {"HOST_REFERENCE_ONLY", "PASS_HOST_REFERENCE"}:
            errors.append(f"traceability {artifact_id}: unexpected status {row['status']!r}")
        if not str(row["requirements"]).strip() or not str(row["verification_method"]).strip():
            errors.append(
                f"traceability {artifact_id}: missing requirements or verification method"
            )
        target = project_root / str(row["path"])
        if not target.is_file():
            errors.append(f"traceability {artifact_id}: path missing: {row['path']}")
    if len(set(seen)) != 20:
        errors.append("traceability: artifact IDs are not unique")
    csv_rows = _read_csv(
        project_root / DATA / "p10_traceability.csv",
        TRACE_COLUMNS,
        "data/p10_traceability.csv",
        errors,
    )
    if csv_rows is not None:
        expected_csv = [
            {column: _csv_value(row[column]) for column in TRACE_COLUMNS} for row in trace
        ]
        if csv_rows != expected_csv:
            errors.append("data/p10_traceability.csv: rows differ from catalog")
    block = results.get("traceability")
    if not isinstance(block, dict):
        errors.append("p10_analysis_results.json: missing traceability block")
    else:
        if block.get("columns") != TRACE_COLUMNS or block.get("rows") != trace:
            errors.append("p10_analysis_results.json: traceability block differs from catalog")


def _validate_safety_trace(
    project_root: Path,
    results: dict[str, Any],
    fmea_rows: list[dict[str, Any]],
    stride_rows: list[dict[str, Any]],
    tree_rows: list[dict[str, Any]],
    errors: list[str],
) -> tuple[list[dict[str, Any]], dict[str, Any]] | None:
    safety_reqs = _load_safety_requirements(project_root, errors)
    if len(safety_reqs) != 23:
        return None
    p9_coverage = _load_p9_coverage(project_root, errors)
    if len(p9_coverage) != 92:
        errors.append(f"P9 coverage: expected 92 requirements, found {len(p9_coverage)}")
    rows: list[dict[str, Any]] = []
    for requirement in safety_reqs:
        saf_id = requirement["saf_id"]
        fmea_matches = [row for row in fmea_rows if str(row["saf_id"]) == saf_id]
        fta_matches = [
            str(tree["tree_id"])
            for tree in tree_rows
            if saf_id in [str(item) for item in tree.get("saf_ids", [])]
        ]
        stride_matches = [
            row for row in stride_rows if saf_id in _split_tokens(str(row["requirement_ids"]))
        ]
        p9 = p9_coverage.get(saf_id, {})
        fmea_ids = _join_tokens([str(row["fm_id"]) for row in fmea_matches])
        stride_ids = _join_tokens([str(row["threat_id"]) for row in stride_matches])
        risk_ids = _join_tokens(
            [
                token
                for row in fmea_matches + stride_matches
                for token in _split_tokens(str(row["risk_ids"]))
            ]
        )
        open_actions = _join_tokens(
            [
                token
                for row in fmea_matches + stride_matches
                for token in _split_tokens(str(row["open_actions"]))
            ]
        )
        fmea_residual_rpn = int(fmea_matches[0]["residual_rpn"]) if fmea_matches else 0
        fmea_residual_band = (
            str(fmea_matches[0]["residual_risk_band"]) if fmea_matches else "NOT_MAPPED"
        )
        if stride_matches:
            top_threat = max(
                stride_matches, key=lambda row: (int(row["residual_score"]), str(row["threat_id"]))
            )
            stride_max_score = int(top_threat["residual_score"])
            stride_max_band = str(top_threat["residual_risk_band"])
        else:
            stride_max_score = 0
            stride_max_band = "NOT_MAPPED"
        fmea_escalated = bool(fmea_matches and fmea_matches[0]["escalation_required"] == "true")
        stride_escalated = any(str(row["escalation_required"]) == "true" for row in stride_matches)
        evidence = "; ".join(
            [
                f"FMEA {fmea_ids or 'none'}",
                f"FTA {'; '.join(fta_matches) if fta_matches else 'none'}",
                f"STRIDE {stride_ids or 'none'}",
                "compliance roadmap/external gaps",
                "release manifest/boundary scan",
            ]
        )
        rows.append(
            {
                "saf_id": saf_id,
                "requirement": requirement["requirement"],
                "parent_sys": requirement["parent_sys"],
                "verification_methods": requirement["verification_methods"],
                "fmea_ids": fmea_ids,
                "fta_tree_ids": _join_tokens(fta_matches),
                "stride_threat_ids": stride_ids,
                "p9_host_cards": p9.get("host_test_cards", ""),
                "p9_physical_cards": p9.get("physical_test_cards", ""),
                "p9_host_evidence_phases": p9.get("host_evidence_phases", ""),
                "physical_status": p9.get("physical_status", ""),
                "verification_closure": p9.get("verification_closure", ""),
                "p10_assurance_evidence": evidence,
                "fmea_residual_rpn": fmea_residual_rpn,
                "fmea_residual_band": fmea_residual_band,
                "stride_max_residual_score": stride_max_score,
                "stride_max_residual_band": stride_max_band,
                "escalation_required": "true" if (fmea_escalated or stride_escalated) else "false",
                "risk_ids": risk_ids,
                "open_actions": open_actions,
            }
        )
    escalated_ids = [str(row["saf_id"]) for row in rows if row["escalation_required"] == "true"]
    no_host = [str(row["saf_id"]) for row in rows if not str(row["p9_host_cards"]).strip()]
    summary = {
        "safety_requirements_total": len(rows),
        "with_fmea_link": sum(1 for row in rows if str(row["fmea_ids"]).strip()),
        "with_fta_link": sum(1 for row in rows if str(row["fta_tree_ids"]).strip()),
        "with_stride_link": sum(1 for row in rows if str(row["stride_threat_ids"]).strip()),
        "with_p10_assurance_evidence": sum(
            1 for row in rows if "FMEA FM-" in str(row["p10_assurance_evidence"])
        ),
        "with_p9_host_cards": sum(1 for row in rows if str(row["p9_host_cards"]).strip()),
        "without_p9_host_cards": no_host,
        "physical_status_not_executed": sum(
            1 for row in rows if row["physical_status"] == "NOT_EXECUTED"
        ),
        "verification_closure_open": sum(
            1 for row in rows if row["verification_closure"] == "OPEN"
        ),
        "escalation_required": len(escalated_ids),
        "escalated_saf_ids": escalated_ids,
        "all_23_saf_ids": len(rows) == 23
        and sorted(str(row["saf_id"]) for row in rows)
        == [f"SAF-{index:03d}" for index in range(1, 24)],
        "mapping": "P10 FMEA/FTA/STRIDE assurance links over P1 SAF baseline and P9 coverage",
    }
    expected = {
        "safety_requirements_total": 23,
        "with_fmea_link": 23,
        "with_fta_link": 12,
        "with_stride_link": 10,
        "with_p10_assurance_evidence": 23,
        "with_p9_host_cards": 22,
        "without_p9_host_cards": ["SAF-022"],
        "physical_status_not_executed": 23,
        "verification_closure_open": 23,
        "escalation_required": 9,
        "all_23_saf_ids": True,
    }
    for key, expected_value in expected.items():
        if summary[key] != expected_value:
            errors.append(f"safety trace: {key} must be {expected_value!r}, found {summary[key]!r}")
    if any(str(row["fmea_ids"]).count(";") > 0 for row in rows):
        errors.append("safety trace: each SAF requirement must map to exactly one FMEA row")
    block = results.get("safety_requirements")
    if not isinstance(block, dict):
        errors.append("p10_analysis_results.json: missing safety_requirements block")
    else:
        if block.get("columns") != SAFETY_COLUMNS:
            errors.append("p10_analysis_results.json: safety_requirements.columns mismatch")
        if block.get("rows") != rows:
            errors.append(
                "p10_analysis_results.json: safety_requirements.rows differ from recomputation"
            )
        if block.get("summary") != summary:
            errors.append(
                "p10_analysis_results.json: safety_requirements.summary differs from recomputation"
            )
    csv_rows = _read_csv(
        project_root / DATA / "p10_safety_requirements.csv",
        SAFETY_COLUMNS,
        "data/p10_safety_requirements.csv",
        errors,
    )
    if csv_rows is not None:
        expected_csv = [
            {column: _csv_value(row[column]) for column in SAFETY_COLUMNS} for row in rows
        ]
        if csv_rows != expected_csv:
            errors.append(
                "data/p10_safety_requirements.csv: rows differ from independent recomputation"
            )
    return rows, summary


def _validate_compliance(
    project_root: Path,
    params: dict[str, Any],
    results: dict[str, Any],
    catalog: dict[str, Any],
    errors: list[str],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]] | None:
    policy = params["compliance_policy"]
    emc_path = project_root / policy["emc_matrix_path"]
    if not emc_path.is_file():
        errors.append("EMC matrix missing")
        return None
    try:
        with emc_path.open(encoding="utf-8", newline="") as handle:
            emc_rows = list(csv.DictReader(handle))
    except OSError as exc:
        errors.append(f"cannot read EMC matrix ({exc})")
        return None
    if len(emc_rows) != 13:
        errors.append(f"EMC matrix: expected 13 rows, found {len(emc_rows)}")
        return None
    matrix_sha = _sha256(emc_path)
    rows: list[dict[str, Any]] = []
    emc_planned = 0
    emc_tailored = 0
    for row in emc_rows:
        method_id = row["method_id"].strip()
        source_status = row["status"].strip()
        if source_status == "PLANNED_NOT_EXECUTED":
            execution_status = "NOT_EXECUTED"
            readiness = "INTERNAL_BASELINE_READY_NOT_CERTIFIED"
            external_gap = (
                f"External {method_id} {row['method_title'].strip()} test not executed; "
                f"planned verification: {row['planned_verification'].strip()}"
            )
            emc_planned += 1
        elif source_status == "NOT_APPLICABLE_TAILORED_OUT":
            execution_status = "NOT_APPLICABLE_TAILORED_OUT"
            readiness = "TAILORED_OUT_DOCUMENTED"
            external_gap = (
                "Tailored out with documented rationale; high-frequency transient robustness "
                "covered by CS115/CS116/ESD; revisit only under change control."
            )
            emc_tailored += 1
        else:
            errors.append(f"EMC matrix: unexpected status for {method_id}: {source_status}")
            return None
        rows.append(
            {
                "item_id": f"COMP-EMC-{method_id}",
                "category": "EMC_MIL_STD_461_STYLE",
                "standard_or_regulation": "MIL-STD-461G (style) / customer-tailored EMC control plan",
                "requirement_or_clause": (
                    f"{method_id} - {row['method_title'].strip()} ({row['range_or_test'].strip()})"
                ),
                "applicability": row["applicability"].strip(),
                "project_readiness": readiness,
                "current_evidence": (
                    f"P2 EMC matrix (sha256={matrix_sha[:16]}...) rationale: "
                    f"{row['rationale_and_platform_impact'].strip()} Design controls: "
                    f"{row['design_controls'].strip()}"
                ),
                "external_gap": external_gap,
                "execution_status": execution_status,
                "certification_or_compliance_claim": "NONE",
                "owner": str(policy["emc_owner"]),
                "planned_gate": str(policy["emc_planned_gate"]),
                "risk_ids": str(policy["emc_risk_ids"]),
                "open_actions": str(policy["emc_open_actions"]),
                "source_ref": str(policy["emc_source_ref"]),
            }
        )
    catalog_items = catalog.get("compliance_items")
    if not isinstance(catalog_items, list) or len(catalog_items) != 21:
        errors.append("catalog: compliance_items must contain 21 items")
        return None
    for item in catalog_items:
        rows.append(
            {
                "item_id": str(item["item_id"]),
                "category": str(item["category"]),
                "standard_or_regulation": str(item["standard_or_regulation"]),
                "requirement_or_clause": str(item["requirement_or_clause"]),
                "applicability": str(item["applicability"]),
                "project_readiness": str(item["project_readiness"]),
                "current_evidence": str(item["current_evidence"]),
                "external_gap": str(item["external_gap"]),
                "execution_status": "NOT_EXECUTED",
                "certification_or_compliance_claim": "NONE",
                "owner": str(item["owner"]),
                "planned_gate": str(item["planned_gate"]),
                "risk_ids": str(item["risk_ids"]),
                "open_actions": str(item["open_actions"]),
                "source_ref": str(item["source_ref"]),
            }
        )
    gap_rows: list[dict[str, Any]] = []
    for row in rows:
        if row["execution_status"] != "NOT_EXECUTED":
            continue
        gap_rows.append(
            {
                "gap_id": f"GAP-{len(gap_rows) + 1:02d}",
                "item_id": row["item_id"],
                "category": row["category"],
                "standard_or_regulation": row["standard_or_regulation"],
                "gap_description": row["external_gap"],
                "execution_status": row["execution_status"],
                "severity_for_release": "BLOCKING_FOR_OPERATIONAL_RELEASE",
                "blocking_for_operational_release": "true",
                "owner": row["owner"],
                "planned_gate": row["planned_gate"],
                "risk_ids": row["risk_ids"],
                "open_actions": row["open_actions"],
                "source_ref": row["source_ref"],
            }
        )
    categories: dict[str, int] = {}
    readiness_counts: dict[str, int] = {}
    execution_counts: dict[str, int] = {}
    for row in rows:
        categories[str(row["category"])] = categories.get(str(row["category"]), 0) + 1
        readiness_counts[str(row["project_readiness"])] = (
            readiness_counts.get(str(row["project_readiness"]), 0) + 1
        )
        execution_counts[str(row["execution_status"])] = (
            execution_counts.get(str(row["execution_status"]), 0) + 1
        )
    required_categories = [str(item) for item in policy["required_gap_categories"]]
    missing_categories = sorted(set(required_categories) - set(categories))
    claim_count = sum(1 for row in rows if str(row["certification_or_compliance_claim"]) != "NONE")
    summary = {
        "item_count": len(rows),
        "emc_rows": len(emc_rows),
        "emc_planned_not_executed": emc_planned,
        "emc_tailored_out": emc_tailored,
        "catalog_items": len(catalog_items),
        "category_count": len(categories),
        "category_counts": dict(sorted(categories.items())),
        "required_gap_categories": required_categories,
        "missing_required_categories": missing_categories,
        "all_required_categories_present": not missing_categories,
        "readiness_counts": dict(sorted(readiness_counts.items())),
        "execution_status_counts": dict(sorted(execution_counts.items())),
        "external_gaps": len(gap_rows),
        "tailored_out": sum(
            1 for row in rows if row["execution_status"] == "NOT_APPLICABLE_TAILORED_OUT"
        ),
        "blocking_gaps": sum(
            1 for row in gap_rows if row["blocking_for_operational_release"] == "true"
        ),
        "claim_count": claim_count,
        "no_certification_or_compliance_claim": claim_count == 0,
        "claim_status": str(policy["claim_status"]),
        "emc_matrix_sha256": matrix_sha,
        "all_gaps_not_executed": all(row["execution_status"] == "NOT_EXECUTED" for row in gap_rows),
    }
    expected = {
        "item_count": 34,
        "emc_rows": 13,
        "emc_planned_not_executed": 12,
        "emc_tailored_out": 1,
        "catalog_items": 21,
        "category_count": 10,
        "external_gaps": 33,
        "tailored_out": 1,
        "blocking_gaps": 33,
        "claim_count": 0,
        "all_required_categories_present": True,
        "all_gaps_not_executed": True,
    }
    for key, expected_value in expected.items():
        if summary[key] != expected_value:
            errors.append(f"compliance: {key} must be {expected_value!r}, found {summary[key]!r}")
    if summary["readiness_counts"] != {
        "EXTERNAL_ACTION_REQUIRED": 9,
        "INTERNAL_BASELINE_READY_NOT_CERTIFIED": 24,
        "TAILORED_OUT_DOCUMENTED": 1,
    }:
        errors.append("compliance: readiness counts differ from 24/9/1")
    if summary["execution_status_counts"] != {"NOT_APPLICABLE_TAILORED_OUT": 1, "NOT_EXECUTED": 33}:
        errors.append("compliance: execution status counts differ from 33/1")
    tailored = [row for row in rows if row["execution_status"] == "NOT_APPLICABLE_TAILORED_OUT"]
    if len(tailored) != 1 or tailored[0]["item_id"] != "COMP-EMC-RS105":
        errors.append("compliance: RS105 must be the sole tailored-out item")
    if any(row["certification_or_compliance_claim"] != "NONE" for row in rows):
        errors.append("compliance: a certification or compliance claim was detected")
    block = results.get("compliance")
    if not isinstance(block, dict):
        errors.append("p10_analysis_results.json: missing compliance block")
    else:
        if block.get("columns") != COMPLIANCE_COLUMNS or block.get("gap_columns") != GAP_COLUMNS:
            errors.append("p10_analysis_results.json: compliance columns mismatch")
        if block.get("rows") != rows:
            errors.append("p10_analysis_results.json: compliance.rows differ from recomputation")
        if block.get("gaps") != gap_rows:
            errors.append("p10_analysis_results.json: compliance.gaps differ from recomputation")
        if block.get("summary") != summary:
            errors.append(
                "p10_analysis_results.json: compliance.summary differs from recomputation"
            )
    csv_rows = _read_csv(
        project_root / DATA / "p10_compliance_roadmap.csv",
        COMPLIANCE_COLUMNS,
        "data/p10_compliance_roadmap.csv",
        errors,
    )
    if csv_rows is not None:
        expected_csv = [
            {column: _csv_value(row[column]) for column in COMPLIANCE_COLUMNS} for row in rows
        ]
        if csv_rows != expected_csv:
            errors.append(
                "data/p10_compliance_roadmap.csv: rows differ from independent recomputation"
            )
    csv_gaps = _read_csv(
        project_root / DATA / "p10_external_gaps.csv",
        GAP_COLUMNS,
        "data/p10_external_gaps.csv",
        errors,
    )
    if csv_gaps is not None:
        expected_csv = [
            {column: _csv_value(row[column]) for column in GAP_COLUMNS} for row in gap_rows
        ]
        if csv_gaps != expected_csv:
            errors.append("data/p10_external_gaps.csv: rows differ from independent recomputation")
    return rows, gap_rows, summary


def _validate_escalation(
    project_root: Path,
    results: dict[str, Any],
    fmea_rows: list[dict[str, Any]],
    stride_rows: list[dict[str, Any]],
    errors: list[str],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for row in fmea_rows:
        if row["escalation_required"] != "true":
            continue
        rows.append(
            {
                "escalation_id": f"ESC-{len(rows) + 1:02d}",
                "source_type": "FMEA",
                "source_id": str(row["fm_id"]),
                "requirement_or_asset": str(row["saf_id"]),
                "title": f"{row['item']}: {row['failure_mode']}",
                "initial_score": int(row["initial_rpn"]),
                "residual_score": int(row["residual_rpn"]),
                "residual_band": str(row["residual_risk_band"]),
                "risk_ids": str(row["risk_ids"]),
                "open_actions": str(row["open_actions"]),
                "escalation_action": str(row["escalation_action"]),
                "owner": str(row["owner"]),
                "due_gate": str(row["due_gate"]),
                "disposition": "ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED",
            }
        )
    for row in stride_rows:
        if row["escalation_required"] != "true":
            continue
        rows.append(
            {
                "escalation_id": f"ESC-{len(rows) + 1:02d}",
                "source_type": "STRIDE",
                "source_id": str(row["threat_id"]),
                "requirement_or_asset": str(row["asset_interface"]),
                "title": str(row["title"]),
                "initial_score": int(row["initial_score"]),
                "residual_score": int(row["residual_score"]),
                "residual_band": str(row["residual_risk_band"]),
                "risk_ids": str(row["risk_ids"]),
                "open_actions": str(row["open_actions"]),
                "escalation_action": str(row["escalation_action"]),
                "owner": str(row["owner"]),
                "due_gate": str(row["due_gate"]),
                "disposition": "ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED",
            }
        )
    risk_ids = sorted({token for row in rows for token in _split_tokens(str(row["risk_ids"]))})
    open_actions = sorted(
        {token for row in rows for token in _split_tokens(str(row["open_actions"]))}
    )
    summary = {
        "total": len(rows),
        "fmea": sum(1 for row in rows if row["source_type"] == "FMEA"),
        "stride": sum(1 for row in rows if row["source_type"] == "STRIDE"),
        "residual_critical": sum(1 for row in rows if row["residual_band"] == "CRITICAL"),
        "residual_high": sum(1 for row in rows if row["residual_band"] == "HIGH"),
        "unique_risk_ids": risk_ids,
        "unique_risk_id_count": len(risk_ids),
        "unique_open_actions": open_actions,
        "unique_open_action_count": len(open_actions),
        "all_have_risk_ids": all(str(row["risk_ids"]).strip() for row in rows),
        "all_have_open_actions": all(str(row["open_actions"]).strip() for row in rows),
        "all_have_escalation_action": all(str(row["escalation_action"]).strip() for row in rows),
        "all_not_closed": all(
            row["disposition"] == "ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED"
            for row in rows
        ),
        "disposition": "ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED",
    }
    if (
        summary["total"] != 13
        or summary["fmea"] != 8
        or summary["stride"] != 5
        or summary["residual_critical"] != 0
        or summary["residual_high"] != 13
    ):
        errors.append(
            "risk escalation: expected 13 escalations (8 FMEA + 5 STRIDE, HIGH 13, CRITICAL 0)"
        )
    if (
        summary["unique_risk_ids"]
        != [
            "RISK-005",
            "RISK-007",
            "RISK-008",
            "RISK-010",
            "RISK-012",
            "RISK-014",
            "RISK-018",
            "RISK-019",
            "RISK-020",
            "RISK-021",
            "RISK-022",
            "RISK-025",
            "RISK-031",
            "RISK-032",
        ]
        or summary["unique_risk_id_count"] != 14
    ):
        errors.append("risk escalation: unique risk ID set differs from expected 14 IDs")
    if (
        summary["unique_open_actions"]
        != [
            "OA-04",
            "OA-09",
            "OA-11",
            "OA-12",
            "OA-13",
            "OA-15",
            "OA-17",
            "OA-18",
            "OA-20",
            "OA-21",
            "OA-22",
        ]
        or summary["unique_open_action_count"] != 11
    ):
        errors.append("risk escalation: unique open action set differs from expected 11 actions")
    if "OA-21" not in open_actions or "OA-22" not in open_actions:
        errors.append("risk escalation: OA-21 and OA-22 must appear in escalations")
    if not (
        summary["all_have_risk_ids"]
        and summary["all_have_open_actions"]
        and summary["all_have_escalation_action"]
        and summary["all_not_closed"]
    ):
        errors.append(
            "risk escalation: every escalation requires risk IDs, open actions and an open disposition"
        )
    block = results.get("risk_escalation")
    if not isinstance(block, dict):
        errors.append("p10_analysis_results.json: missing risk_escalation block")
    else:
        if block.get("columns") != ESCALATION_COLUMNS:
            errors.append("p10_analysis_results.json: risk_escalation.columns mismatch")
        if block.get("rows") != rows:
            errors.append(
                "p10_analysis_results.json: risk_escalation.rows differ from recomputation"
            )
        if block.get("summary") != summary:
            errors.append(
                "p10_analysis_results.json: risk_escalation.summary differs from recomputation"
            )
    csv_rows = _read_csv(
        project_root / DATA / "p10_risk_escalation.csv",
        ESCALATION_COLUMNS,
        "data/p10_risk_escalation.csv",
        errors,
    )
    if csv_rows is not None:
        expected_csv = [
            {column: _csv_value(row[column]) for column in ESCALATION_COLUMNS} for row in rows
        ]
        if csv_rows != expected_csv:
            errors.append(
                "data/p10_risk_escalation.csv: rows differ from independent recomputation"
            )
    return rows, summary


def _validate_checklist(
    project_root: Path,
    params: dict[str, Any],
    results: dict[str, Any],
    catalog: dict[str, Any],
    boundary_passes: bool | None,
    errors: list[str],
) -> tuple[list[dict[str, Any]], dict[str, Any]] | None:
    items = catalog.get("release_checklist")
    if not isinstance(items, list) or len(items) != 18:
        errors.append("catalog: release_checklist must contain 18 items")
        return None
    expected_status = {
        "boundary_audit": "PASS_HOST_REFERENCE",
        "safety_requirements_traced": "PASS_HOST_REFERENCE",
        "fmea_complete": "PASS_WITH_LIMITATION",
        "fta_complete": "PASS_WITH_LIMITATION",
        "stride_complete": "PASS_WITH_LIMITATION",
        "crypto_and_secure_boot_external": "EXTERNAL_ACTION_REQUIRED",
        "target_build_and_hil": "BLOCKED_NOT_EXECUTED",
        "physical_test_cards": "BLOCKED_NOT_EXECUTED",
        "environmental_ip67_tests": "BLOCKED_NOT_EXECUTED",
        "emc_tests": "BLOCKED_NOT_EXECUTED",
        "battery_transport_safety": "EXTERNAL_ACTION_REQUIRED",
        "radio_spectrum_privacy_legal": "EXTERNAL_ACTION_REQUIRED",
        "machinery_functional_safety_standards": "EXTERNAL_ACTION_REQUIRED",
        "compliance_roadmap_complete": "PASS_WITH_LIMITATION",
        "residual_risk_escalated": "PASS_HOST_REFERENCE",
        "artifact_manifest_hashes": "PASS_WITH_LIMITATION",
        "provenance_and_determinism": "PASS_WITH_LIMITATION",
        "operational_release_authorization": "EXTERNAL_ACTION_REQUIRED",
    }
    cs_rows = _read_csv(
        project_root / DATA / "p10_release_checklist.csv",
        CHECKLIST_COLUMNS,
        "data/p10_release_checklist.csv",
        errors,
    )
    if cs_rows is None:
        return None
    if len(cs_rows) != 18:
        errors.append(f"data/p10_release_checklist.csv: expected 18 rows, found {len(cs_rows)}")
        return None
    seen_rules: list[str] = []
    for item, row in zip(items, cs_rows, strict=False):
        rule = str(item["rule"])
        seen_rules.append(rule)
        status = expected_status.get(rule)
        if status is None:
            errors.append(f"release checklist: unknown rule {rule!r}")
            continue
        blocking = (
            "true" if status in {"EXTERNAL_ACTION_REQUIRED", "BLOCKED_NOT_EXECUTED"} else "false"
        )
        for column in (
            "item_id",
            "category",
            "rule",
            "requirement",
            "owner",
            "open_actions",
            "risk_ids",
        ):
            if row.get(column) != _csv_value(item.get(column, "")):
                errors.append(
                    f"release checklist {item.get('item_id')}: {column} differs from catalog"
                )
        if row.get("status") != status:
            errors.append(
                f"release checklist {item.get('item_id')}: status {row.get('status')!r} must be {status!r}"
            )
        if row.get("blocking_for_operational_release") != blocking:
            errors.append(
                f"release checklist {item.get('item_id')}: blocking flag must be {blocking!r}"
            )
        if not row.get("computed_result", "").strip() or not row.get("limitation", "").strip():
            errors.append(
                f"release checklist {item.get('item_id')}: computed result/limitation missing"
            )
        if not row.get("evidence_summary", "").strip():
            errors.append(f"release checklist {item.get('item_id')}: evidence summary missing")
    if sorted(seen_rules) != sorted(expected_status):
        errors.append("release checklist: rule set differs from expected 18 rules")
    # Spot-check key computed evidence strings against independently known facts.
    by_rule = {row["rule"]: row for row in cs_rows}
    if by_rule["boundary_audit"]["computed_result"] != (
        "boundary checks 10/10 pass; forbidden_identifier_hits=0; "
        "sole caller=05-embedded-control-and-avionics/firmware/src/payload_gate.c; "
        "call_sites=9; firmware_files=40"
    ):
        errors.append("release checklist: boundary_audit computed_result mismatch")
    for rule, needle in {
        "fmea_complete": "modes=23; all_23_saf_covered=true; initial_critical=4; residual_critical=0; residual_high=8; escalated=8",
        "fta_complete": "trees=2; cut_sets=12; min_order=2; single_order=0; max_top_probability_per_hour=6.040894e-08",
        "stride_complete": "threats=18; categories=6 (3 each=true); residual_high=5; residual_critical=0; escalated=5; external_validation_required=18",
        "compliance_roadmap_complete": "items=34; categories=10; required_categories_present=true; external_gaps=33; tailored_out=1; claim_count=0; no_certification_or_compliance_claim=true",
        "operational_release_authorization": "operational_release_authorized=false; release_approved=false; certification_claimed=false; compliance_claimed=false; external_gaps=33; external_evidence=NONE; residual risks open",
    }.items():
        if by_rule[rule]["computed_result"] != needle:
            errors.append(
                f"release checklist {rule}: computed_result differs from expected evidence"
            )
    if boundary_passes is False and by_rule["boundary_audit"]["status"] != "PASS_HOST_REFERENCE":
        errors.append("release checklist: boundary result inconsistent")
    status_counts = {
        status: sum(1 for row in cs_rows if row["status"] == status)
        for status in (
            "PASS_HOST_REFERENCE",
            "PASS_WITH_LIMITATION",
            "EXTERNAL_ACTION_REQUIRED",
            "BLOCKED_NOT_EXECUTED",
        )
    }
    blocking_true = sum(1 for row in cs_rows if row["blocking_for_operational_release"] == "true")
    summary = {
        "item_count": len(cs_rows),
        "status_counts": status_counts,
        "pass_host_reference": status_counts["PASS_HOST_REFERENCE"],
        "pass_with_limitation": status_counts["PASS_WITH_LIMITATION"],
        "external_action_required": status_counts["EXTERNAL_ACTION_REQUIRED"],
        "blocked_not_executed": status_counts["BLOCKED_NOT_EXECUTED"],
        "blocking_true": blocking_true,
        "blocking_false": len(cs_rows) - blocking_true,
        "all_items_have_computed_result": all(
            str(row["computed_result"]).strip() for row in cs_rows
        ),
        "all_items_have_limitation": all(str(row["limitation"]).strip() for row in cs_rows),
        "all_items_have_evidence_ref": all(str(row["evidence_summary"]).strip() for row in cs_rows),
        "operational_release_authorized": False,
        "release_approved": False,
        "requires_external_evidence": status_counts["EXTERNAL_ACTION_REQUIRED"]
        + status_counts["BLOCKED_NOT_EXECUTED"],
    }
    if (
        status_counts
        != {
            "PASS_HOST_REFERENCE": 3,
            "PASS_WITH_LIMITATION": 6,
            "EXTERNAL_ACTION_REQUIRED": 5,
            "BLOCKED_NOT_EXECUTED": 4,
        }
        or blocking_true != 9
        or summary["blocking_false"] != 9
    ):
        errors.append("release checklist: expected 3/6/5/4 statuses and 9 blocking items")
    block = results.get("release_checklist")
    if not isinstance(block, dict):
        errors.append("p10_analysis_results.json: missing release_checklist block")
    else:
        if block.get("columns") != CHECKLIST_COLUMNS:
            errors.append("p10_analysis_results.json: release_checklist.columns mismatch")
        if block.get("rows") != cs_rows:
            errors.append("p10_analysis_results.json: release_checklist.rows differ from CSV")
        if block.get("summary") != summary:
            errors.append(
                "p10_analysis_results.json: release_checklist.summary differs from recomputation"
            )
    return cs_rows, summary


def _collect_index_files(
    params: dict[str, Any], project_root: Path, errors: list[str]
) -> list[tuple[str, str, Path]]:
    cfg = params["artifact_index"]
    phases = [str(item) for item in cfg["phases"]]
    allowed = {str(item).lower() for item in cfg["allowed_extensions"]}
    excluded_parts = {str(item) for item in cfg["excluded_path_parts"]}
    collected: list[tuple[str, str, Path]] = []
    for phase in phases:
        root = project_root / phase
        if not root.is_dir():
            errors.append(f"artifact index: missing phase directory {phase}")
            continue
        for path in sorted(root.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in allowed:
                continue
            if any(part in excluded_parts for part in path.relative_to(project_root).parts):
                continue
            collected.append((phase, path.relative_to(project_root).as_posix(), path))
    collected.sort(key=lambda entry: entry[1])
    return collected


def _compute_index(
    params: dict[str, Any], project_root: Path, errors: list[str]
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cfg = params["artifact_index"]
    files = _collect_index_files(params, project_root, errors)
    rows: list[dict[str, Any]] = []
    by_phase: dict[str, dict[str, Any]] = {}
    by_extension: dict[str, int] = {}
    byte_lines: list[str] = []
    total_bytes = 0
    for phase, relative, path in files:
        size = path.stat().st_size
        digest = _sha256(path)
        total_bytes += size
        rows.append(
            {
                "phase": phase,
                "path": relative,
                "extension": path.suffix.lower(),
                "size_bytes": size,
                "sha256": digest,
            }
        )
        byte_lines.append(f"{digest}  {relative}\n")
        by_extension[path.suffix.lower()] = by_extension.get(path.suffix.lower(), 0) + 1
        bucket = by_phase.setdefault(phase, {"entries": 0, "total_bytes": 0, "lines": []})
        bucket["entries"] += 1
        bucket["total_bytes"] += size
        bucket["lines"].append(f"{digest}  {relative}\n")
    phase_digests: list[dict[str, Any]] = []
    for phase in [str(item) for item in cfg["phases"]]:
        bucket = by_phase.get(phase, {"entries": 0, "total_bytes": 0, "lines": []})
        digest = _sha256_bytes("".join(bucket["lines"]).encode("utf-8"))
        phase_digests.append(
            {
                "phase": phase,
                "entries": int(bucket["entries"]),
                "total_bytes": int(bucket["total_bytes"]),
                "digest_sha256": digest,
            }
        )
    index_digest = _sha256_bytes("".join(byte_lines).encode("utf-8"))
    summary = {
        "entries": len(rows),
        "total_bytes": total_bytes,
        "by_phase": {phase: int(bucket["entries"]) for phase, bucket in sorted(by_phase.items())},
        "by_extension": dict(sorted(by_extension.items())),
        "phase_digests": phase_digests,
        "index_digest_sha256": index_digest,
        "hash_algorithm": "SHA-256",
        "phases": [str(item) for item in cfg["phases"]],
        "allowed_extensions": [str(item) for item in cfg["allowed_extensions"]],
        "excluded_path_parts": [str(item) for item in cfg["excluded_path_parts"]],
        "scope_note": str(cfg["database_note"]),
    }
    return rows, summary


def _validate_index_and_manifest(
    project_root: Path,
    params: dict[str, Any],
    results: dict[str, Any],
    summaries: dict[str, Any],
    errors: list[str],
) -> dict[str, Any] | None:
    rows, summary = _compute_index(params, project_root, errors)
    if len(rows) != 244:
        errors.append(f"artifact index: expected 244 entries, found {len(rows)}")
    if summary["total_bytes"] != 4022496:
        errors.append(
            f"artifact index: expected total bytes 4022496, found {summary['total_bytes']}"
        )
    if [entry["phase"] for entry in summary["phase_digests"]] != [
        str(item) for item in params["artifact_index"]["phases"]
    ]:
        errors.append("artifact index: phase digest order mismatch")
    if any(
        entry["entries"] == 0 or not entry["digest_sha256"] for entry in summary["phase_digests"]
    ):
        errors.append("artifact index: empty phase digest")
    csv_rows = _read_csv(
        project_root / DATA / "p10_artifact_index.csv",
        ARTIFACT_COLUMNS,
        "data/p10_artifact_index.csv",
        errors,
    )
    if csv_rows is not None:
        expected_csv = [
            {column: _csv_value(row[column]) for column in ARTIFACT_COLUMNS} for row in rows
        ]
        if csv_rows != expected_csv:
            errors.append("data/p10_artifact_index.csv: rows/hashes differ from recomputation")
    block = results.get("artifact_index")
    if not isinstance(block, dict):
        errors.append("p10_analysis_results.json: missing artifact_index block")
    else:
        if block.get("columns") != ARTIFACT_COLUMNS:
            errors.append("p10_analysis_results.json: artifact_index.columns mismatch")
        if block.get("rows") != rows:
            errors.append(
                "p10_analysis_results.json: artifact_index.rows differ from recomputation"
            )
        if block.get("summary") != summary:
            errors.append(
                "p10_analysis_results.json: artifact_index.summary differs from recomputation"
            )

    index_path = project_root / DATA / "p10_artifact_index.csv"
    referenced = [
        "02-architecture/emc/emc_applicability_matrix.csv",
        "08-payload-and-cyber-security/data/p8_analysis_results.json",
        "08-payload-and-cyber-security/data/p8_boundary_audit.json",
        "09-verification-and-validation/data/p9_analysis_results.json",
        "09-verification-and-validation/data/p9_requirement_coverage.csv",
        "09-verification-and-validation/data/p9_boundary_scan.json",
    ]
    expected_manifest = {
        "schema_version": "1.0",
        "phase": "P10",
        "revision": str(params["revision"]),
        "baseline_date": str(params["baseline_date"]),
        "status": str(params["status"]),
        "disposition": str(params["disposition"]),
        "overall": OVERALL,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "flags": {
            "operational_release_authorized": False,
            "release_approved": False,
            "certification_claimed": False,
            "compliance_claimed": False,
            "external_evidence": "NONE",
            "physical_execution": "NOT_EXECUTED",
        },
        "artifact_index": {
            "path": "10-safety-security-and-compliance/data/p10_artifact_index.csv",
            "sha256": _sha256(index_path) if index_path.is_file() else "",
            "entry_count": int(summary["entries"]),
            "total_bytes": int(summary["total_bytes"]),
            "hash_algorithm": str(summary["hash_algorithm"]),
            "index_digest_sha256": str(summary["index_digest_sha256"]),
            "allowed_extensions": list(summary["allowed_extensions"]),
            "excluded_path_parts": list(summary["excluded_path_parts"]),
            "phases": list(summary["phases"]),
            "phase_digests": list(summary["phase_digests"]),
            "scope_note": str(summary["scope_note"]),
        },
        "referenced_baselines": [
            {
                "path": relative,
                "sha256": _sha256(project_root / relative)
                if (project_root / relative).is_file()
                else "",
            }
            for relative in referenced
        ],
        "summary": {
            "fmea_modes": int(summaries["fmea"]["mode_count"]),
            "fmea_initial_critical": int(summaries["fmea"]["initial_critical"]),
            "fmea_residual_critical": int(summaries["fmea"]["residual_critical"]),
            "fmea_residual_high_or_critical": int(summaries["fmea"]["residual_high_or_critical"]),
            "fta_trees": int(summaries["fta"]["tree_count"]),
            "fta_cut_sets": int(summaries["fta"]["cut_set_count"]),
            "fta_min_cut_set_order": int(summaries["fta"]["min_cut_set_order"]),
            "fta_single_order_cut_sets": int(summaries["fta"]["single_order_cut_sets"]),
            "stride_threats": int(summaries["stride"]["threat_count"]),
            "stride_residual_high_or_critical": int(
                summaries["stride"]["residual_high_or_critical"]
            ),
            "compliance_items": int(summaries["compliance"]["item_count"]),
            "external_gaps": int(summaries["compliance"]["external_gaps"]),
            "tailored_out": int(summaries["compliance"]["tailored_out"]),
            "risk_escalations": int(summaries["escalation"]["total"]),
            "artifact_index_entries": int(summary["entries"]),
        },
        "notes": [
            "Operational release is not authorized; this manifest records a reference assurance baseline only.",
            "No certification, compliance, bench, HIL, environmental, EMC, drop, field, target-build or cryptographic validation is claimed.",
            "P0-P9 artifact hashes are computed from phase directories only; P10 outputs and top-level programme documents are outside the index.",
        ],
    }
    manifest_path = project_root / RELEASE / "p10_release_manifest.json"
    manifest = _load_json_object(manifest_path, "release/p10_release_manifest.json", errors)
    if manifest is None:
        return None
    if manifest != expected_manifest:
        errors.append(
            "release/p10_release_manifest.json: content differs from independent recomputation"
        )
    manifest_sha = _sha256(manifest_path) if manifest_path.is_file() else ""
    results_manifest = results.get("release_manifest")
    if not isinstance(results_manifest, dict):
        errors.append("p10_analysis_results.json: missing release_manifest block")
    else:
        if (
            results_manifest.get("path") != "release/p10_release_manifest.json"
            or results_manifest.get("sha256") != manifest_sha
            or results_manifest.get("summary") != expected_manifest["summary"]
            or results_manifest.get("flags") != expected_manifest["flags"]
        ):
            errors.append("p10_analysis_results.json: release_manifest block differs from manifest")
    result_summary = results.get("summary", {})
    for key, expected_value in {
        "artifact_index_entries": 244,
        "artifact_index_total_bytes": summary["total_bytes"],
        "artifact_index_digest_sha256": summary["index_digest_sha256"],
        "manifest_sha256": manifest_sha,
        "traceability_rows": 20,
    }.items():
        if result_summary.get(key) != expected_value:
            errors.append(f"p10_analysis_results.json: summary.{key} must be {expected_value!r}")
    return {
        "rows": rows,
        "summary": summary,
        "manifest": manifest,
        "manifest_sha": manifest_sha,
    }


# ---------------------------------------------------------------------------
# Boundary scan, plots, docs scans and deterministic regeneration
# ---------------------------------------------------------------------------


def _firmware_files(project_root: Path) -> list[Path]:
    root = project_root / FIRMWARE_ROOT_REL
    if not root.is_dir():
        return []
    return sorted(root.rglob("*.c")) + sorted(root.rglob("*.h"))


def _firmware_callers(project_root: Path) -> tuple[list[str], list[dict[str, Any]]]:
    root = project_root / FIRMWARE_ROOT_REL / "src"
    pattern = re.compile(r"\bhal_(latch_enable_set|set_cell_driver)\s*\(")
    callers: set[str] = set()
    call_sites: list[dict[str, Any]] = []
    for path in sorted(root.glob("*.c")) if root.is_dir() else []:
        if path.name == "hal_sim.c":
            continue
        for line_number, line in enumerate(
            path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1
        ):
            stripped = line.strip()
            if stripped.startswith(("//", "*", "/*")):
                continue
            if pattern.search(line) and not stripped.startswith("bool "):
                relative = path.relative_to(project_root).as_posix()
                callers.add(relative)
                call_sites.append({"file": relative, "line": line_number, "call": stripped[:120]})
    return sorted(callers), call_sites


def _p10_scan_files(project_root: Path, params: dict[str, Any]) -> list[Path]:
    cfg = params["boundary"]
    p10_dir = project_root / P10
    extensions = {str(item).lower() for item in cfg["scanned_extensions"]}
    excluded = {str(item) for item in cfg["scan_excluded_names"]}
    files: list[Path] = []
    for path in sorted(p10_dir.rglob("*")):
        if not path.is_file() or path.name in excluded:
            continue
        if "__pycache__" in path.parts:
            continue
        if path.suffix.lower() in extensions:
            files.append(path)
    return files


def _validate_boundary(
    project_root: Path,
    params: dict[str, Any],
    results: dict[str, Any],
    index_info: dict[str, Any] | None,
    errors: list[str],
) -> None:
    boundary = _load_json_object(
        project_root / DATA / "p10_boundary_scan.json",
        "data/p10_boundary_scan.json",
        errors,
    )
    if boundary is None:
        return
    cfg = params["boundary"]
    safety_flags = params["safety"]
    _expect(
        errors,
        boundary.get("schema_version") == "1.0"
        and boundary.get("phase") == "P10"
        and boundary.get("revision") == params.get("revision")
        and boundary.get("baseline_date") == params.get("baseline_date")
        and boundary.get("status") == STATUS
        and boundary.get("release_authority") == RELEASE_AUTHORITY
        and boundary.get("claim_status") == CLAIM_STATUS
        and boundary.get("bench_or_field_evidence") == "NONE",
        "p10_boundary_scan.json: metadata/authority/claim status mismatch",
    )
    checks = boundary.get("checks")
    if not isinstance(checks, list) or len(checks) != 10:
        errors.append("p10_boundary_scan.json: expected 10 boundary checks")
        checks = []
    else:
        expected_ids = [f"BA-{index:02d}" for index in range(1, 11)]
        if [check.get("check_id") for check in checks if isinstance(check, dict)] != expected_ids:
            errors.append("p10_boundary_scan.json: boundary check IDs must be BA-01..BA-10")
        for check in checks:
            if not isinstance(check, dict) or check.get("passes") is not True:
                errors.append(
                    f"p10_boundary_scan.json: check {check.get('check_id') if isinstance(check, dict) else '?'} did not pass"
                )
            elif not str(check.get("name", "")).strip() or not str(check.get("detail", "")).strip():
                errors.append(
                    f"p10_boundary_scan.json: check {check.get('check_id')} missing name/detail"
                )
        for expected_id, expected_name in {
            "BA-01": "safety flags all true",
            "BA-02": "release authority remains advisory only to the P5 single placement gate",
            "BA-03": "single placement gate is the sole firmware caller of latch and cell energy",
            "BA-04": "forbidden identifier scan clean in P10 files and firmware sources",
            "BA-05": "P6, P7, P8 and P9 advisory-only authority and single-gate boundary preserved",
            "BA-06": "all 28 P9 physical test cards remain NOT_EXECUTED with no bench or field evidence",
            "BA-07": "no certification, compliance, hardware, cryptographic or operational-release claim",
            "BA-08": "P10 evidence is Python standard-library analysis only with no target build artifacts",
            "BA-09": "compliance roadmap and external gaps are honest: 34 items, 13 EMC methods, 33 gaps, 1 tailored out, zero claims",
            "BA-10": "release manifest and P0-P9 artifact index hashes are complete and all release flags are false",
        }.items():
            match = next(
                (
                    check
                    for check in checks
                    if isinstance(check, dict) and check.get("check_id") == expected_id
                ),
                None,
            )
            if match is None or match.get("name") != expected_name:
                errors.append(f"p10_boundary_scan.json: {expected_id} name mismatch")
    if boundary.get("passes") is not True:
        errors.append("p10_boundary_scan.json: passes must be true")

    # BA-01 / BA-02
    if len(safety_flags) != 13 or not all(value is True for value in safety_flags.values()):
        errors.append("boundary: all 13 safety flags must be true")
    if boundary.get("expected_callers") != [str(cfg["expected_single_gate_caller"])]:
        errors.append("p10_boundary_scan.json: expected_callers mismatch")

    # BA-03
    callers, call_sites = _firmware_callers(project_root)
    if callers != [str(cfg["expected_single_gate_caller"])] or len(call_sites) != int(
        cfg["expected_gate_call_sites"]
    ):
        errors.append(
            f"boundary: firmware caller recomputation failed (callers={callers}, call_sites={len(call_sites)})"
        )
    if (
        boundary.get("single_placement_gate_callers") != callers
        or boundary.get("firmware_call_site_count") != len(call_sites)
        or boundary.get("firmware_call_sites") != call_sites
    ):
        errors.append("p10_boundary_scan.json: firmware caller/call-site record mismatch")

    # BA-04 direct recomputation
    p10_files = _p10_scan_files(project_root, params)
    scanned_rel = [path.relative_to(project_root / P10).as_posix() for path in p10_files]
    if (
        boundary.get("scanned_file_count") != len(p10_files)
        or boundary.get("scanned_files") != scanned_rel
    ):
        errors.append("p10_boundary_scan.json: scanned P10 file list differs from recomputation")
    if len(p10_files) != 25:
        errors.append(f"boundary: expected 25 scanned P10 files, found {len(p10_files)}")
    p10_hits: list[dict[str, Any]] = []
    for path in p10_files:
        hits = _forbidden_hits(path.read_text(encoding="utf-8", errors="replace"))
        if hits:
            p10_hits.append(
                {"file": path.relative_to(project_root / P10).as_posix(), "hits": sorted(set(hits))}
            )
    firmware_files = _firmware_files(project_root)
    firmware_hits: list[dict[str, Any]] = []
    for path in firmware_files:
        hits = _forbidden_hits(path.read_text(encoding="utf-8", errors="replace"))
        if hits:
            firmware_hits.append(
                {"file": path.relative_to(project_root).as_posix(), "hits": sorted(set(hits))}
            )
    if len(firmware_files) != 40 or boundary.get("firmware_files_scanned") != len(firmware_files):
        errors.append("boundary: firmware file scan count must be 40")
    total_hits = sum(len(entry["hits"]) for entry in p10_hits + firmware_hits)
    if total_hits != 0 or boundary.get("forbidden_identifier_hits") != 0:
        errors.append(f"boundary: forbidden identifier hits must be 0, found {total_hits}")
    if boundary.get("forbidden_hits") != p10_hits + firmware_hits:
        errors.append("p10_boundary_scan.json: forbidden_hits differs from recomputation")

    # BA-05 preservation of prior phase authority and boundary.
    p6 = _load_json_object(
        project_root / "06-perception-and-autonomy/data/p6_analysis_results.json",
        "P6 results",
        errors,
    )
    p7 = _load_json_object(
        project_root / "07-mission-comms-and-hmi/data/p7_analysis_results.json",
        "P7 results",
        errors,
    )
    p8 = _load_json_object(
        project_root / "08-payload-and-cyber-security/data/p8_analysis_results.json",
        "P8 results",
        errors,
    )
    p8_boundary = _load_json_object(
        project_root / "08-payload-and-cyber-security/data/p8_boundary_audit.json",
        "P8 boundary audit",
        errors,
    )
    p9 = _load_json_object(
        project_root / "09-verification-and-validation/data/p9_analysis_results.json",
        "P9 results",
        errors,
    )
    p9_boundary = _load_json_object(
        project_root / "09-verification-and-validation/data/p9_boundary_scan.json",
        "P9 boundary scan",
        errors,
    )
    if all(item is not None for item in (p6, p7, p8, p8_boundary, p9, p9_boundary)):
        try:
            assert p6 is not None and p7 is not None and p8 is not None
            assert p8_boundary is not None and p9 is not None and p9_boundary is not None
            preserved_ok = bool(
                p6["summary"].get("site_fail_closed") is True
                and p6["summary"].get("release_authority") == RELEASE_AUTHORITY
                and p7["summary"].get("release_authority") == RELEASE_AUTHORITY
                and p7["summary"].get("single_placement_gate_remains_only_release_path") is True
                and p8["summary"].get("release_authority") == RELEASE_AUTHORITY
                and p8["summary"].get("single_placement_gate_remains_only_release_path") is True
                and p8["summary"].get("soc_advisory_only") is True
                and p8["summary"].get("no_second_release_path") is True
                and p8_boundary.get("passes") is True
                and p8_boundary.get("forbidden_identifier_hits") == 0
                and p9["summary"].get("overall") == OVERALL
                and p9["summary"].get("release_authority") == RELEASE_AUTHORITY
                and p9["summary"].get("boundary_pass") is True
                and p9_boundary.get("passes") is True
                and p9_boundary.get("forbidden_identifier_hits") == 0
            )
            if not preserved_ok:
                errors.append(
                    "boundary: P6/P7/P8/P9 advisory authority or single-gate boundary regression"
                )
            for key, obj in (
                ("p6_release_authority", p6),
                ("p7_release_authority", p7),
                ("p8_release_authority", p8),
                ("p9_release_authority", p9),
            ):
                if boundary.get(key) != obj["summary"].get("release_authority"):
                    errors.append(f"p10_boundary_scan.json: {key} mismatch")
            if (
                boundary.get("p8_boundary_pass") is not True
                or boundary.get("p9_boundary_pass") is not True
            ):
                errors.append("p10_boundary_scan.json: P8/P9 boundary pass flags must be true")
        except (AssertionError, KeyError, TypeError) as exc:
            errors.append(f"boundary: prior phase source field missing ({exc})")
    else:
        errors.append("boundary: cannot verify P6-P9 authority preservation")

    # BA-06 P9 test cards status
    cards_path = project_root / "09-verification-and-validation/data/p9_test_cards.csv"
    if cards_path.is_file():
        with cards_path.open(encoding="utf-8", newline="") as handle:
            cards = list(csv.DictReader(handle))
        physical_categories = {str(item) for item in cfg["expected_physical_categories"]}
        physical = [row for row in cards if row.get("category") in physical_categories]
        not_executed = [row for row in physical if row.get("status") == "NOT_EXECUTED"]
        host_cards = [row for row in cards if row.get("status") == "EXECUTED_HOST_REFERENCE"]
        if (
            len(cards) != 56
            or len(host_cards) != 28
            or len(physical) != 28
            or len(not_executed) != 28
            or sorted({row.get("category", "") for row in physical}) != sorted(physical_categories)
        ):
            errors.append(
                "boundary: P9 test card counts must be 56 total / 28 host / 28 physical NOT_EXECUTED"
            )
        if (
            boundary.get("host_executed_cards") != 28
            or boundary.get("physical_cards_not_executed") != 28
        ):
            errors.append("p10_boundary_scan.json: host/physical card counts mismatch")
        if not all(row.get("status") == "NOT_EXECUTED" for row in physical):
            errors.append("boundary: a physical P9 test card is not NOT_EXECUTED")
    else:
        errors.append("boundary: P9 test cards CSV missing")

    # BA-07 claims
    scope = params["scope"]
    if not (
        params.get("status") == STATUS
        and params.get("disposition") == DISPOSITION
        and scope.get("physical_execution") == "NOT_EXECUTED"
        and scope.get("external_evidence") == "NONE"
        and scope.get("operational_release_authorized") is False
        and scope.get("release_approved") is False
        and scope.get("certification_claimed") is False
        and scope.get("compliance_claimed") is False
        and cfg.get("no_bench_or_field_evidence") is True
        and safety_flags.get("no_crypto_validation_claim") is True
        and safety_flags.get("no_certification_or_compliance_claim") is True
        and safety_flags.get("no_operational_release_authorization") is True
        and safety_flags.get("host_only_not_bench_hil_emc_field") is True
        and safety_flags.get("simulation_never_labelled_as_physical_evidence") is True
    ):
        errors.append(
            "boundary: no-hardware/crypto/certification/operational-release claim guard failed"
        )
    summary = results.get("summary", {})
    if (
        summary.get("status") != STATUS
        or summary.get("disposition") != DISPOSITION
        or summary.get("claim_status") != CLAIM_STATUS
        or summary.get("operational_release_authorized") is not False
        or summary.get("release_approved") is not False
        or summary.get("certification_claimed") is not False
        or summary.get("compliance_claimed") is not False
        or summary.get("physical_execution") != "NOT_EXECUTED"
        or summary.get("external_evidence") != "NONE"
        or summary.get("bench_or_field_evidence") != "NONE"
    ):
        errors.append("p10_analysis_results.json: claim/authority boundary fields modified")

    # BA-08 python-only analysis
    p10_dir = project_root / P10
    py_files = sorted(
        path.relative_to(p10_dir).as_posix() for path in p10_files if path.suffix.lower() == ".py"
    )
    disallowed_suffixes = {".c", ".h", ".o", ".elf", ".bin", ".so", ".a", ".hex", ".s"}
    disallowed_artifacts = sorted(
        path.relative_to(p10_dir).as_posix()
        for path in p10_dir.rglob("*")
        if path.is_file()
        and "__pycache__" not in path.parts
        and path.suffix.lower() in disallowed_suffixes
    )
    generator_path = p10_dir / "analysis/run_p10_analysis.py"
    imported_modules: list[str] = []
    if generator_path.is_file():
        script_text = generator_path.read_text(encoding="utf-8")
        imported_modules = sorted(
            set(re.findall(r"^(?:import|from)\s+([A-Za-z_][A-Za-z0-9_]*)", script_text, re.M))
        )
    allowed_modules = {"__future__", "csv", "hashlib", "html", "json", "pathlib", "re", "typing"}
    if (
        py_files != ["analysis/run_p10_analysis.py"]
        or disallowed_artifacts
        or not imported_modules
        or not set(imported_modules) <= allowed_modules
    ):
        errors.append(
            "boundary: P10 must contain only the stdlib analysis generator with no build artifacts"
        )
    if boundary.get("p10_python_only") is not True:
        errors.append("p10_boundary_scan.json: p10_python_only must be true")

    # BA-09 compliance honesty against source EMC matrix.
    emc_path = project_root / "02-architecture/emc/emc_applicability_matrix.csv"
    if emc_path.is_file():
        with emc_path.open(encoding="utf-8", newline="") as handle:
            emc_rows = list(csv.DictReader(handle))
        matrix_methods = {row["method_id"].strip(): row["status"].strip() for row in emc_rows}
        roadmap_path = p10_dir / "data/p10_compliance_roadmap.csv"
        gaps_path = p10_dir / "data/p10_external_gaps.csv"
        if roadmap_path.is_file() and gaps_path.is_file():
            with roadmap_path.open(encoding="utf-8", newline="") as handle:
                roadmap_rows = list(csv.DictReader(handle))
            with gaps_path.open(encoding="utf-8", newline="") as handle:
                gap_rows = list(csv.DictReader(handle))
            emc_items = [row for row in roadmap_rows if row["category"] == "EMC_MIL_STD_461_STYLE"]
            tailored = [
                row
                for row in roadmap_rows
                if row["execution_status"] == "NOT_APPLICABLE_TAILORED_OUT"
            ]
            if (
                len(emc_rows) != 13
                or len(roadmap_rows) != 34
                or len(emc_items) != 13
                or len(gap_rows) != 33
                or len(tailored) != 1
                or tailored[0]["item_id"] != "COMP-EMC-RS105"
                or matrix_methods.get("RS105") != "NOT_APPLICABLE_TAILORED_OUT"
                or any(row["certification_or_compliance_claim"] != "NONE" for row in roadmap_rows)
                or any(row["execution_status"] != "NOT_EXECUTED" for row in gap_rows)
                or any(row["blocking_for_operational_release"] != "true" for row in gap_rows)
            ):
                errors.append("boundary: compliance roadmap honesty constraints failed")
    else:
        errors.append("boundary: EMC applicability matrix missing")

    # BA-10 manifest/index integrity from index validator.
    if index_info is None:
        errors.append("boundary: artifact index/manifest validation did not complete")
    else:
        manifest = index_info["manifest"]
        index_path = project_root / DATA / "p10_artifact_index.csv"
        if (
            manifest.get("artifact_index", {}).get("sha256") != _sha256(index_path)
            or manifest.get("artifact_index", {}).get("entry_count") != 244
            or index_info["manifest_sha"]
            != _sha256(project_root / RELEASE / "p10_release_manifest.json")
        ):
            errors.append("boundary: manifest/index hash cross-check failed")

    expected_results_block = {
        "path": "data/p10_boundary_scan.json",
        "passes": bool(boundary["passes"]),
        "release_authority": str(boundary["release_authority"]),
        "claim_status": str(boundary["claim_status"]),
        "single_placement_gate_callers": list(boundary["single_placement_gate_callers"]),
        "forbidden_identifier_hits": int(boundary["forbidden_identifier_hits"]),
        "firmware_files_scanned": int(boundary["firmware_files_scanned"]),
        "firmware_call_site_count": int(boundary["firmware_call_site_count"]),
        "scanned_file_count": int(boundary["scanned_file_count"]),
        "checks_passed": sum(1 for check in boundary["checks"] if check["passes"]),
        "checks_total": len(boundary["checks"]),
        "physical_cards_not_executed": int(boundary["physical_cards_not_executed"]),
        "host_executed_cards": int(boundary["host_executed_cards"]),
        "bench_or_field_evidence": str(boundary["bench_or_field_evidence"]),
    }
    if results.get("boundary_scan") != expected_results_block:
        errors.append(
            "p10_analysis_results.json: boundary_scan block differs from p10_boundary_scan.json"
        )
    for key, expected_value in (
        ("boundary_pass", True),
        ("boundary_checks_passed", 10),
        ("boundary_checks_total", 10),
        ("forbidden_identifier_hits", 0),
        ("single_placement_gate_callers", callers),
        ("firmware_files_scanned", len(firmware_files)),
        ("firmware_call_sites", len(call_sites)),
        ("physical_cards_not_executed", 28),
        ("host_executed_cards", 28),
    ):
        if summary.get(key) != expected_value:
            errors.append(f"p10_analysis_results.json: summary.{key} must be {expected_value!r}")


def _validate_plots_and_scans(project_root: Path, errors: list[str]) -> None:
    specs = {
        "p10_fmea_rpn.svg": (
            "P10 FMEA initial vs residual RPN (host reference, not field reliability)",
            "FM-01 SAF-001",
            "120 -&gt; 100 (HIGH)",
            "CRITICAL &gt;=200",
        ),
        "p10_fta_importance.svg": (
            "P10 FTA Fussell-Vesely importance by basic event",
            "not field reliability",
            "FV=0.9992",
            "UNINTENDED BE1",
        ),
        "p10_stride_risk.svg": (
            "P10 STRIDE threat model initial vs residual risk score",
            "TH-01 Spoofing",
            "20 -&gt; 15 (HIGH)",
            "CRITICAL &gt;=20",
        ),
        "p10_compliance_readiness.svg": (
            "P10 compliance roadmap readiness by category",
            "34 items; 33 external gaps; 1 tailored out; 0 certification/compliance claims.",
            "EMC_MIL_STD_461_STYLE",
            "EXTERNAL_ACTION_REQUIRED",
        ),
    }
    for name, phrases in specs.items():
        path = project_root / PLOTS / name
        if not path.is_file():
            errors.append(f"missing P10 plot: {name}")
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if "<svg" not in text or not text.rstrip().endswith("</svg>"):
            errors.append(f"plots/{name}: malformed SVG")
        for phrase in phrases:
            if phrase not in text:
                errors.append(f"plots/{name}: missing label {phrase!r}")
        if _forbidden_hits(text):
            errors.append(f"plots/{name}: forbidden identifier token")
    for name in specs:
        path = project_root / PLOTS / name
        if path.is_file() and FORBIDDEN_IDENTIFIER_RE.search(
            path.read_text(encoding="utf-8", errors="replace")
        ):
            errors.append(f"plots/{name}: forbidden raw identifier token")
    data_dir = project_root / DATA
    if data_dir.is_dir():
        for path in sorted(data_dir.iterdir()):
            if not path.is_file() or path.suffix.lower() not in {".json", ".csv"}:
                continue
            relative = path.relative_to(project_root).as_posix()
            text = path.read_text(encoding="utf-8", errors="replace")
            if path.suffix.lower() == ".json":
                try:
                    data = json.loads(text)
                except json.JSONDecodeError:
                    errors.append(f"{relative}: invalid JSON during forbidden scan")
                    continue
                hits = _json_string_forbidden_hits(data)
                if hits:
                    errors.append(f"{relative}: forbidden identifier token")
            elif FORBIDDEN_IDENTIFIER_RE.search(text):
                errors.append(f"{relative}: forbidden identifier token")


def _json_string_forbidden_hits(value: Any) -> list[str]:
    if isinstance(value, str):
        return [token for token in (value,) if FORBIDDEN_IDENTIFIER_RE.search(token)]
    if isinstance(value, dict):
        return [
            hit
            for key, item in value.items()
            for hit in _json_string_forbidden_hits(key) + _json_string_forbidden_hits(item)
        ]
    if isinstance(value, list):
        return [hit for item in value for hit in _json_string_forbidden_hits(item)]
    return []


def _tree_files(root: Path) -> list[Path]:
    return sorted(
        path.relative_to(root)
        for path in root.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    )


def _validate_regeneration(project_root: Path, errors: list[str]) -> None:
    generator_rel = P10 / "analysis/run_p10_analysis.py"
    generator = project_root / generator_rel
    if not generator.is_file():
        errors.append("cannot regenerate: P10 analysis generator is missing")
        return
    with tempfile.TemporaryDirectory(prefix="p10_validate_") as tmp:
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
                timeout=120,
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
            errors.append("deterministic regeneration did not report the expected P10 summary line")
        committed_root = project_root / P10
        generated_root = tmp_project / P10
        generated_files = _tree_files(generated_root)
        committed_files = _tree_files(committed_root)
        if generated_files != committed_files:
            missing = sorted(set(committed_files) - set(generated_files))
            extra = sorted(set(generated_files) - set(committed_files))
            errors.append(
                "deterministic regeneration file set differs in 10-safety-security-and-compliance "
                f"(missing={[p.as_posix() for p in missing]}, extra={[p.as_posix() for p in extra]})"
            )
        for relative in generated_files:
            committed_path = committed_root / relative
            regenerated_path = generated_root / relative
            if not committed_path.is_file():
                errors.append(
                    f"regeneration produced uncommitted file: {P10}/{relative.as_posix()}"
                )
            elif committed_path.read_bytes() != regenerated_path.read_bytes():
                errors.append(
                    "deterministic regeneration mismatch: "
                    f"{P10}/{relative.as_posix()} differs from parameters/generator output"
                )
        committed_summary = project_root / SUMMARY_PATH
        generated_summary = tmp_project / SUMMARY_PATH
        if not generated_summary.is_file():
            errors.append("regeneration did not produce the P10 evidence summary")
        elif (
            not committed_summary.is_file()
            or committed_summary.read_bytes() != generated_summary.read_bytes()
        ):
            errors.append(
                f"deterministic regeneration mismatch: {SUMMARY_PATH.as_posix()} differs from output"
            )


def validate(project_root: Path) -> list[str]:
    errors: list[str] = []
    _validate_docs(project_root, errors)
    params = _load_json_object(
        project_root / DATA / "p10_parameters.json", "p10_parameters.json", errors
    )
    results = _load_json_object(
        project_root / DATA / "p10_analysis_results.json", "p10_analysis_results.json", errors
    )
    catalog = _load_json_object(
        project_root / DATA / "p10_assessment_catalog.json",
        "p10_assessment_catalog.json",
        errors,
    )
    if params is None:
        _validate_regeneration(project_root, errors)
        return errors
    _validate_parameters(params, errors)
    _validate_provenance(project_root, params, errors)
    if catalog is None or results is None:
        _validate_regeneration(project_root, errors)
        return errors
    _validate_results_meta(project_root, params, results, errors)
    fmea_result = _validate_fmea(project_root, params, results, catalog, errors)
    fta_result = _validate_fta(project_root, results, catalog, errors)
    stride_result = _validate_stride(project_root, params, results, catalog, errors)
    _validate_traceability(project_root, results, catalog, errors)
    if fmea_result is not None and fta_result is not None and stride_result is not None:
        fmea_rows, fmea_summary = fmea_result
        _, _, tree_rows, fta_summary = fta_result
        stride_rows, stride_summary = stride_result
        safety_result = _validate_safety_trace(
            project_root, results, fmea_rows, stride_rows, tree_rows, errors
        )
        compliance_result = _validate_compliance(project_root, params, results, catalog, errors)
        escalation_rows, escalation_summary = _validate_escalation(
            project_root, results, fmea_rows, stride_rows, errors
        )
        if compliance_result is not None and safety_result is not None:
            _, _, compliance_summary = compliance_result
            index_info = _validate_index_and_manifest(
                project_root,
                params,
                results,
                {
                    "fmea": fmea_summary,
                    "fta": fta_summary,
                    "stride": stride_summary,
                    "compliance": compliance_summary,
                    "escalation": escalation_summary,
                },
                errors,
            )
            boundary = _load_json_object(
                project_root / DATA / "p10_boundary_scan.json",
                "data/p10_boundary_scan.json",
                errors,
            )
            boundary_passes = boundary.get("passes") if isinstance(boundary, dict) else None
            _validate_checklist(project_root, params, results, catalog, boundary_passes, errors)
            _validate_boundary(project_root, params, results, index_info, errors)
            _validate_plots_and_scans(project_root, errors)
        else:
            errors.append("P10 validation could not complete cross-component checks")
    else:
        errors.append("P10 validation could not complete FMEA/FTA/STRIDE recomputation")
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
            print(f"P10 validation error: {error}", file=sys.stderr)
        print(
            f"Safety, security and compliance validation failed with {len(errors)} error(s).",
            file=sys.stderr,
        )
        return 1
    print("Safety, security and compliance validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
