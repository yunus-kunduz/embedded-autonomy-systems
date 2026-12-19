#!/usr/bin/env python3
"""Validate the P9 integration, verification and validation host baseline."""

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
P9 = Path("09-verification-and-validation")
DATA = P9 / "data"
PLOTS = P9 / "plots"
PROCEDURES = P9 / "procedures"

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
HOST_STATUS = "HOST_REFERENCE_AND_SIMULATION_NOT_BENCH_VERIFIED"
EVIDENCE_LEVEL = "HOST_REFERENCE_ONLY_NOT_BENCH_HIL_EMC_FIELD"
SUMMARY_LINE = (
    "P9 analysis: mil=67/67 sil=5/5 dt=7/7 mc_trials=2000 mc_policy=2000/2000 "
    "mc_unsafe=0 reqs=92 physical_not_executed=28 scenarios=117 "
    "boundary_checks=8/8 hits=0 overall=PASS_HOST_REFERENCE"
)

REQUIRED_FILES: tuple[str, ...] = (
    f"{P9}/README.md",
    f"{P9}/analysis/run_p9_analysis.py",
    f"{P9}/data/p9_parameters.json",
    f"{P9}/data/p9_test_card_catalog.json",
    f"{P9}/data/p9_analysis_results.json",
    f"{P9}/data/p9_mil_results.csv",
    f"{P9}/data/p9_sil_results.csv",
    f"{P9}/data/p9_digital_twin_results.csv",
    f"{P9}/data/p9_monte_carlo_summary.csv",
    f"{P9}/data/p9_monte_carlo_trials.csv",
    f"{P9}/data/p9_requirement_coverage.csv",
    f"{P9}/data/p9_test_cards.csv",
    f"{P9}/data/p9_scenario_matrix.csv",
    f"{P9}/data/p9_traceability.csv",
    f"{P9}/data/p9_boundary_scan.json",
    f"{P9}/data/p9_provenance.json",
    f"{P9}/plots/p9_test_card_status.svg",
    f"{P9}/plots/p9_monte_carlo_rates.svg",
    f"{P9}/plots/p9_requirement_coverage.svg",
    f"{P9}/procedures/p9_physical_test_procedures.md",
    f"{P9}/simulation/p9_simulation_report.md",
    f"{P9}/verification/p9_verification_report.md",
    "12-results-and-evidence/p9/p9_verification_summary.md",
)

REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    f"{P9}/README.md": (
        "## 1. Summary",
        "## 2. Scope boundary",
        "## 3. Deliverables",
        "## 4. Key results",
        "## 5. Open actions carried forward",
        "## 6. Honesty rule",
    ),
    f"{P9}/simulation/p9_simulation_report.md": (
        "## 1. Determinism, inputs and provenance",
        "## 2. Scenario matrix (117 rows)",
        "## 3. MIL, SIL and digital-twin results",
        "### 3.1 MIL wrapper results (`data/p9_mil_results.csv`)",
        "### 3.2 SIL host-firmware integration (`data/p9_sil_results.csv`)",
        "### 3.3 Digital-twin integrated scenarios (`data/p9_digital_twin_results.csv`)",
        "## 4. Monte Carlo campaign (2,000 trials)",
        "## 5. Generated outputs",
        "## 6. Limitations and NOT_EXECUTED boundary",
        "## 7. Reproduce",
    ),
    f"{P9}/verification/p9_verification_report.md": (
        "## 1. Validation approach",
        "## 2. Acceptance criteria assessment",
        "## 3. Independent recomputation and boundary checks",
        "### 3.1 Boundary scan (8/8 checks pass)",
        "### 3.2 Recomputed numerical checks",
        "## 4. Requirement coverage and residual gaps",
        "## 5. Limitations and not-executed scope",
    ),
    "12-results-and-evidence/p9/p9_verification_summary.md": (
        "## 1. Executed commands and results",
        "## 2. Key computed results",
        "## 3. Not executed",
        "## 4. P9 test inventory (18 tests)",
        "## 5. Limitations and open items",
    ),
}

REQUIRED_PHRASES: dict[str, tuple[str, ...]] = {
    f"{P9}/README.md": (
        "host-reference",
        "host-simulation",
        "not executed",
        "no bench",
        "pass_host_reference",
        "host_reference_only_not_bench_verified",
        "none_advisory_only_to_p5_placement_gate",
        "bench_or_field_evidence=none",
    ),
    f"{P9}/simulation/p9_simulation_report.md": (
        "deterministic",
        "not executed",
        "no bench",
        "not a physics",
        "pass_host_reference",
        "host_reference_only_not_bench_verified",
        "none_advisory_only_to_p5_placement_gate",
        "bench_or_field_evidence=none",
    ),
    f"{P9}/verification/p9_verification_report.md": (
        "host-reference",
        "not executed",
        "no bench",
        "open",
        "single placement gate",
        "pass_host_reference",
        "host_reference_only_not_bench_verified",
        "none_advisory_only_to_p5_placement_gate",
        "bench_or_field_evidence=none",
    ),
    "12-results-and-evidence/p9/p9_verification_summary.md": (
        "host-reference",
        "not executed",
        "no bench",
        "pass_host_reference",
        "host_reference_only_not_bench_verified",
        "none_advisory_only_to_p5_placement_gate",
        "bench_or_field_evidence=none",
    ),
    f"{P9}/procedures/p9_physical_test_procedures.md": (
        "all 28 physical cards not_executed",
        "evidence level",
        "no bench",
        "not_executed",
        "pass criteria",
        "abort criteria",
        "execution record",
    ),
}

MIL_COLUMNS = [
    "mil_id",
    "source_phase",
    "scenario_id",
    "group",
    "seed",
    "scenario",
    "metric",
    "threshold",
    "result",
    "passes",
    "evidence",
]
SIL_COLUMNS = [
    "sil_id",
    "case_id",
    "source",
    "metric",
    "threshold",
    "observed",
    "passes",
    "evidence",
    "note",
]
DT_COLUMNS = [
    "dt_id",
    "scenario_id",
    "seed",
    "steps",
    "released_cells",
    "latched_out_mask",
    "final_state",
    "energy_used_wh",
    "energy_remaining_wh",
    "passes",
    "result",
    "evidence",
]
MC_SUMMARY_COLUMNS = [
    "category",
    "category_seed",
    "trials",
    "passed",
    "pass_rate",
    "policy_compliant",
    "policy_compliance_rate",
    "safe_trials",
    "unsafe_trials",
    "mean_released",
    "min_released",
    "max_released",
    "non_completion_trials",
    "note",
]
MC_TRIAL_COLUMNS = [
    "category",
    "trial",
    "seed",
    "passes",
    "policy_ok",
    "safe",
    "outcome",
    "released",
    "p1",
    "p2",
    "p3",
    "p4",
    "p5",
    "p6",
    "p7",
    "p8",
    "detail",
]
COVERAGE_COLUMNS = [
    "req_id",
    "req_type",
    "parent_sys",
    "requirement",
    "verification_methods",
    "host_evidence_phases",
    "host_test_cards",
    "physical_test_cards",
    "p9_host_evidence",
    "physical_status",
    "verification_closure",
    "coverage_status",
    "residual_gap",
]
CARD_COLUMNS = [
    "card_id",
    "category",
    "title",
    "status",
    "evidence_level",
    "requirement_ids",
    "preconditions",
    "steps_count",
    "pass_criteria",
    "abort_criteria",
    "procedure_section",
    "host_evidence_ref",
    "executed_date",
    "facility",
    "article_serial",
    "result",
    "notes",
]
MATRIX_COLUMNS = [
    "row_type",
    "scenario_id",
    "category",
    "seed",
    "executed",
    "status",
    "passes",
    "result",
    "evidence",
]
TRACE_COLUMNS = [
    "artifact_id",
    "artifact",
    "path",
    "requirements",
    "software_requirements",
    "safety_requirements",
    "verification_method",
    "status",
]

SAFETY_KEYS = {
    "single_placement_gate_sole_release_path",
    "no_direct_release_authority",
    "soc_advisory_only",
    "no_second_release_path",
    "no_excluded_functionality",
    "fail_closed_site_and_gate",
    "host_only_not_bench_hil_field",
    "physical_cards_not_executed",
    "no_crypto_validation_claim",
    "no_certification_or_compliance_claim",
    "simulation_never_labelled_as_physical_evidence",
}
SUMMARY_KEYS = {
    "overall",
    "status",
    "evidence_level",
    "mil_pass",
    "mil_scenario_count",
    "mil_scenarios_passed",
    "mil_p6_scenarios",
    "mil_p7_scenarios",
    "mil_p8_scenarios",
    "sil_pass",
    "sil_case_count",
    "sil_cases_passed",
    "sil_host_tests",
    "sil_host_checks",
    "sil_line_coverage_percent",
    "sil_branch_coverage_percent",
    "sil_host_max_stack_bytes",
    "sil_rule_scan_files",
    "sil_target_build",
    "digital_twin_pass",
    "digital_twin_scenario_count",
    "digital_twin_scenarios_passed",
    "digital_twin_nominal_energy_used_wh",
    "digital_twin_nominal_energy_remaining_wh",
    "digital_twin_low_energy_sites_released",
    "digital_twin_low_energy_skipped_sites",
    "digital_twin_failsafe_high_action",
    "digital_twin_failsafe_low_action",
    "digital_twin_tamper_final_state",
    "digital_twin_ninth_rearm_reason",
    "monte_carlo_trials",
    "monte_carlo_categories",
    "monte_carlo_trials_per_category",
    "monte_carlo_mission_complete",
    "monte_carlo_mission_complete_rate",
    "monte_carlo_policy_compliant",
    "monte_carlo_policy_compliance_rate",
    "monte_carlo_unsafe_trials",
    "monte_carlo_safe_trials",
    "requirements_total",
    "requirements_sys",
    "requirements_swr",
    "requirements_saf",
    "requirements_with_host_reference_evidence",
    "requirements_without_host_cards",
    "requirements_with_host_evidence_phases",
    "requirements_with_planned_test_cards",
    "requirements_physical_not_executed",
    "requirements_verification_open",
    "requirements_verification_closed",
    "coverage_status",
    "test_cards_total",
    "test_cards_host_executed",
    "test_cards_not_executed",
    "test_card_categories",
    "scenario_matrix_rows",
    "scenario_matrix_executed",
    "scenario_matrix_not_executed",
    "scenario_matrix_executed_passed",
    "scenario_matrix_all_executed_pass",
    "traceability_rows",
    "boundary_pass",
    "boundary_checks_passed",
    "boundary_checks_total",
    "forbidden_identifier_hits",
    "single_placement_gate_callers",
    "firmware_files_scanned",
    "firmware_call_sites",
    "host_only_not_bench_hil_field",
    "physical_cards_not_executed",
    "bench_or_field_evidence",
    "no_crypto_validation_claim",
    "no_certification_or_compliance_claim",
    "simulation_never_labelled_as_physical_evidence",
    "release_authority",
    "single_placement_gate_remains_only_release_path",
    "soc_advisory_only",
    "no_second_release_path",
}
SEEDS = {
    "p6_scenario_seeds": [601, 602, 603, 611, 612, 613, 614, 621, 622, 623, 624, 625, 626, 627, 0],
    "p7_scenario_seeds": [
        701,
        702,
        703,
        704,
        705,
        706,
        711,
        712,
        713,
        714,
        715,
        716,
        721,
        722,
        723,
        731,
        732,
        733,
        734,
        741,
        742,
        743,
        744,
        745,
        746,
    ],
    "p8_scenario_seeds": [
        801,
        802,
        803,
        804,
        805,
        806,
        807,
        808,
        811,
        812,
        813,
        814,
        821,
        822,
        823,
        824,
        825,
        826,
        827,
        828,
        831,
        832,
        833,
        841,
        851,
        852,
        861,
    ],
    "digital_twin_seeds": [901, 902, 903, 904, 905, 906, 907],
    "monte_carlo_base_seed": 91000,
    "monte_carlo_category_seeds": [91000, 92000, 93000, 94000, 95000, 96000, 97000, 98000],
}
PROVENANCE_INPUTS = [
    "09-verification-and-validation/data/p9_parameters.json",
    "09-verification-and-validation/data/p9_test_card_catalog.json",
    "09-verification-and-validation/analysis/run_p9_analysis.py",
    "05-embedded-control-and-avionics/firmware/reports/host_verification.json",
    "05-embedded-control-and-avionics/data/p5_analysis_results.json",
    "06-perception-and-autonomy/data/p6_analysis_results.json",
    "06-perception-and-autonomy/data/p6_scenario_matrix.csv",
    "07-mission-comms-and-hmi/data/p7_analysis_results.json",
    "07-mission-comms-and-hmi/data/p7_scenario_matrix.csv",
    "08-payload-and-cyber-security/data/p8_analysis_results.json",
    "08-payload-and-cyber-security/data/p8_scenario_matrix.csv",
    "08-payload-and-cyber-security/data/p8_boundary_audit.json",
    "01-requirements/system-requirements/system_requirements.md",
    "01-requirements/software-requirements/software_requirements.md",
    "01-requirements/safety-requirements/safety_requirements.md",
]
PROVENANCE_OUTPUTS = [
    "09-verification-and-validation/data/p9_analysis_results.json",
    "09-verification-and-validation/data/p9_boundary_scan.json",
    "09-verification-and-validation/data/p9_mil_results.csv",
    "09-verification-and-validation/data/p9_sil_results.csv",
    "09-verification-and-validation/data/p9_digital_twin_results.csv",
    "09-verification-and-validation/data/p9_monte_carlo_summary.csv",
    "09-verification-and-validation/data/p9_monte_carlo_trials.csv",
    "09-verification-and-validation/data/p9_requirement_coverage.csv",
    "09-verification-and-validation/data/p9_test_cards.csv",
    "09-verification-and-validation/data/p9_scenario_matrix.csv",
    "09-verification-and-validation/data/p9_traceability.csv",
    "09-verification-and-validation/plots/p9_test_card_status.svg",
    "09-verification-and-validation/plots/p9_monte_carlo_rates.svg",
    "09-verification-and-validation/plots/p9_requirement_coverage.svg",
    "09-verification-and-validation/procedures/p9_physical_test_procedures.md",
]
GAP_REQUIREMENTS = [
    "SYS-MEC-002",
    "SYS-AVN-002",
    "SYS-ENV-001",
    "SYS-ENV-002",
    "SYS-ENV-003",
    "SWR-AVN-001",
    "SAF-022",
]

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


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _approx(actual: Any, expected: Any, tolerance: float = 1e-6) -> bool:
    return (
        isinstance(actual, (int, float))
        and not isinstance(actual, bool)
        and isinstance(expected, (int, float))
        and not isinstance(expected, bool)
        and abs(float(actual) - float(expected)) <= tolerance
    )


def _load_json_object(path: Path, label: str, errors: list[str]) -> dict[str, Any] | None:
    if not path.is_file():
        errors.append(f"missing required P9 file: {label}")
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
        errors.append(f"missing required P9 file: {label}")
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


def _csv_bool(value: str) -> bool | None:
    if value == "True":
        return True
    if value == "False":
        return False
    return None


def _forbidden_hits(text: str) -> list[str]:
    hits = [match.group(0) for match in FORBIDDEN_IDENTIFIER_RE.finditer(text)]
    for match in BACKTICK_RE.finditer(text):
        if FORBIDDEN_IDENTIFIER_RE.search(match.group(1)):
            hits.append(match.group(0))
    return hits


def _scan_json_strings(data: Any, label: str, errors: list[str]) -> None:
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(key, str) and FORBIDDEN_IDENTIFIER_RE.search(key):
                errors.append(f"{label}: forbidden identifier token in key '{key[:80]}'")
            _scan_json_strings(value, label, errors)
    elif isinstance(data, list):
        for item in data:
            _scan_json_strings(item, label, errors)
    elif isinstance(data, str) and FORBIDDEN_IDENTIFIER_RE.search(data):
        errors.append(f"{label}: forbidden identifier token in '{data[:80]}'")


def _validate_docs(project_root: Path, errors: list[str]) -> None:
    for relative in REQUIRED_FILES:
        if not (project_root / relative).is_file():
            errors.append(f"missing required P9 file: {relative}")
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
    generator = project_root / P9 / "analysis/run_p9_analysis.py"
    if generator.is_file() and FORBIDDEN_IDENTIFIER_RE.search(
        generator.read_text(encoding="utf-8", errors="replace")
    ):
        errors.append(f"{P9}/analysis/run_p9_analysis.py: forbidden identifier token")


def _validate_parameters(params: dict[str, Any], errors: list[str]) -> None:
    if params.get("schema_version") != "1.0" or params.get("phase") != "P9":
        errors.append("p9_parameters.json: expected schema 1.0 / phase P9")
    if params.get("revision") != "P9-RevA" or params.get("baseline_date") != "2026-12-19":
        errors.append("p9_parameters.json: expected revision P9-RevA / baseline date 2026-12-19")
    if params.get("status") != HOST_STATUS:
        errors.append(
            "p9_parameters.json: status must be HOST_REFERENCE_AND_SIMULATION_NOT_BENCH_VERIFIED"
        )
    scope = params.get("scope")
    if not isinstance(scope, dict):
        errors.append("p9_parameters.json: scope must be an object")
    else:
        expected_scope = {
            "project": "stage-2/02-biomimetic-marker-robot",
            "phase": "P9",
            "title": "Integration, verification and validation; TRR",
            "release_authority": RELEASE_AUTHORITY,
            "single_placement_gate_sole_release_path": True,
            "soc_advisory_only": True,
            "host_reference_only": True,
            "physical_execution": "NOT_EXECUTED",
            "external_evidence": "NONE",
        }
        for key, value in expected_scope.items():
            if scope.get(key) != value:
                errors.append(f"p9_parameters.json: scope.{key} must be {value!r}")
    safety = params.get("safety")
    if not isinstance(safety, dict) or set(safety) != SAFETY_KEYS:
        errors.append("p9_parameters.json: safety must contain exactly the 11 expected flags")
    elif any(value is not True for value in safety.values()):
        errors.append("p9_parameters.json: all 11 safety flags must be true")
    expected = {
        "requirements_total": 92,
        "requirements_sys": 36,
        "requirements_swr": 33,
        "requirements_saf": 23,
        "mil_scenarios_p6": 15,
        "mil_scenarios_p7": 25,
        "mil_scenarios_p8": 27,
        "mil_scenarios_total": 67,
        "sil_cases": 5,
        "sil_host_tests": 35,
        "sil_host_checks": 4587,
        "digital_twin_scenarios": 7,
        "monte_carlo_trials": 2000,
        "monte_carlo_categories": 8,
        "monte_carlo_trials_per_category": 250,
        "test_cards_total": 56,
        "test_cards_host_executed": 28,
        "test_cards_not_executed": 28,
        "test_card_categories": {
            "MIL": 16,
            "SIL": 5,
            "DIGITAL_TWIN": 7,
            "HIL": 5,
            "BENCH": 8,
            "ENVIRONMENTAL": 4,
            "EMC": 3,
            "DROP": 2,
            "FIELD": 6,
        },
        "traceability_rows": 16,
        "scenario_matrix_rows": 117,
        "boundary_checks": 8,
    }
    if params.get("expected_counts") != expected:
        errors.append("p9_parameters.json: expected_counts differ from the P9 contract")
    coverage = params.get("coverage")
    if not isinstance(coverage, dict):
        errors.append("p9_parameters.json: coverage must be an object")
    else:
        expected_coverage = {
            "requirements_total": 92,
            "physical_status": "NOT_EXECUTED",
            "verification_closure": "OPEN",
            "coverage_status": "HOST_REFERENCE_EVIDENCE_PHYSICAL_NOT_EXECUTED",
            "require_host_card_for_every_requirement": False,
            "require_planned_physical_card_for_every_requirement": True,
            "require_host_phases_and_p9_evidence_text": True,
        }
        for key, value in expected_coverage.items():
            if coverage.get(key) != value:
                errors.append(f"p9_parameters.json: coverage.{key} differs from contract")
    dt = params.get("digital_twin")
    dt_expected = {
        "seeds": {
            "DT1_nominal_8_site_mission": 901,
            "DT2_site_rejection_hold": 902,
            "DT3_approval_expiry_rearm": 903,
            "DT4_link_loss_failsafe": 904,
            "DT5_low_energy_replan": 905,
            "DT6_tamper_safe_lock": 906,
            "DT7_exhaustion_and_ninth_rearm_denied": 907,
        },
        "site_count": 8,
        "available_energy_wh": 43.29,
        "nominal_route_length_m": 44.491,
        "nominal_route_energy_wh": 2.134863,
        "low_energy_budget_wh": 1.6,
        "low_energy_sites": 5,
        "low_energy_route_length_m": 32.148,
        "low_energy_energy_wh": 1.464536,
        "hitl_approval_actions": 2,
        "hitl_approval_time_s": 2.55,
        "approval_timeout_s": 30.0,
        "approval_expired_time_s": 30.1,
        "fresh_approval_time_s": 12.0,
        "link_loss_timeout_s": 10.0,
        "link_outage_s": 12.0,
        "link_loss_distance_home_m": 12.369,
        "link_loss_remaining_energy_wh": 30.0,
        "low_link_remaining_energy_wh": 13.5,
        "reserve_floor_wh": 13.32,
        "rth_energy_per_m_wh": 0.03,
        "tamper_safe_lock_latency_s": 0.1,
        "tamper_zeroization_latency_s": 0.2,
        "tamper_zeroized_bytes": 192,
        "tamper_budget_s": 1.0,
        "max_releases": 8,
        "cell_mask_all": 255,
        "fresh_arm_required_after_release": True,
        "ninth_arm_reason": "SITE_GUARD",
    }
    if dt != dt_expected:
        errors.append("p9_parameters.json: digital_twin block differs from the P9 contract")
    mc = params.get("monte_carlo")
    if not isinstance(mc, dict):
        errors.append("p9_parameters.json: monte_carlo must be an object")
    else:
        mc_expected = {
            "base_seed": 91000,
            "category_seed_stride": 1000,
            "trials_per_category": 250,
            "total_trials": 2000,
        }
        for key, value in mc_expected.items():
            if mc.get(key) != value:
                errors.append(f"p9_parameters.json: monte_carlo.{key} must be {value!r}")
        categories = [
            "nominal",
            "terrain_slope",
            "obstacle_person",
            "link_loss",
            "low_energy",
            "site_quality",
            "approval_delay",
            "tamper_cyber",
        ]
        if mc.get("categories") != categories:
            errors.append("p9_parameters.json: monte_carlo.categories differ from contract")
        thresholds = {
            "site_position_error_max_m": 0.15,
            "site_slope_max_deg": 15.0,
            "site_clearance_min_m": 0.2,
            "site_pose_age_max_ms": 500.0,
            "site_localization_confidence_min": 0.7,
            "site_visual_confidence_min": 0.8,
            "site_operator_confirm_floor": 0.9,
            "site_confidence_min": 0.75,
            "site_confidence_weight_localization": 0.5,
            "site_confidence_weight_visual_or_operator": 0.5,
            "static_margin_min_mm": 30.0,
            "obstacle_clearance_min_m": 0.2,
            "obstacle_estop_range_max_m": 0.15,
            "estop_latency_ms": 40.0,
            "estop_latency_max_ms": 200.0,
            "stopping_travel_m": 0.0133,
            "link_loss_timeout_s": 10.0,
            "available_energy_wh": 43.29,
            "energy_margin_threshold_fraction": 0.2,
            "reserve_floor_wh": 13.32,
            "rth_energy_per_m_wh": 0.03,
            "approval_timeout_s": 30.0,
            "tamper_safe_lock_latency_s": 0.1,
            "tamper_zeroization_latency_s": 0.2,
            "tamper_budget_s": 1.0,
            "tamper_zeroized_bytes": 192,
            "max_site_release_count": 8,
            "terrain_adapted_speed_m_s": 0.1333,
        }
        if mc.get("thresholds") != thresholds:
            errors.append("p9_parameters.json: monte_carlo.thresholds differ from contract")
        ranges = mc.get("ranges")
        if not isinstance(ranges, dict):
            errors.append("p9_parameters.json: monte_carlo.ranges must be an object")
        else:
            expected_ranges = {
                "nominal_energy_multiplier": [0.92, 1.08],
                "low_energy_multiplier": [0.85, 1.35],
                "low_energy_budget_wh": [1.0, 4.0],
                "slope_deg": [10.0, 20.0],
                "terrain_margin_mm": [29.2, 39.5],
                "obstacle_range_m": [0.1, 3.0],
                "link_outage_s": [0.0, 24.8],
                "link_remaining_energy_wh": [13.45, 30.0],
                "link_distance_home_m": [4.0, 18.0],
                "site_error_m": [0.02, 0.22],
                "site_slope_deg": [0.0, 18.0],
                "site_clearance_m": [0.12, 0.55],
                "site_pose_age_ms": [50.0, 520.0],
                "site_localization_confidence": [0.62, 0.99],
                "site_visual_confidence": [0.55, 0.99],
                "site_operator_confirmed_probability": 0.78,
                "approval_time_s": [0.0, 36.0],
                "tamper_probability": 0.3,
            }
            if ranges != expected_ranges:
                errors.append("p9_parameters.json: monte_carlo.ranges differ from contract")
        policy = mc.get("category_outcome_policy")
        if not isinstance(policy, dict) or list(policy) != categories:
            errors.append("p9_parameters.json: monte_carlo.category_outcome_policy incomplete")
        elif any(not isinstance(value, str) or not value.strip() for value in policy.values()):
            errors.append(
                "p9_parameters.json: category_outcome_policy values must be non-empty strings"
            )
    physical = params.get("physical_test_policy")
    if not isinstance(physical, dict):
        errors.append("p9_parameters.json: physical_test_policy must be an object")
    else:
        expected_physical = {
            "all_physical_cards_status": "NOT_EXECUTED",
            "categories": ["HIL", "BENCH", "ENVIRONMENTAL", "EMC", "DROP", "FIELD"],
            "pass_abort_criteria_required": True,
            "minimum_steps": 3,
            "external_facility_required": True,
            "execution_record_fields": [
                "date",
                "facility",
                "article_serial",
                "operator",
                "procedure_revision",
                "raw_data_sha256",
                "result",
            ],
            "no_bench_or_field_evidence": True,
        }
        if physical != expected_physical:
            errors.append("p9_parameters.json: physical_test_policy differs from contract")
    boundary = params.get("boundary")
    if not isinstance(boundary, dict):
        errors.append("p9_parameters.json: boundary must be an object")
    else:
        expected_boundary = {
            "release_authority": RELEASE_AUTHORITY,
            "expected_single_gate_caller": "05-embedded-control-and-avionics/firmware/src/payload_gate.c",
            "expected_gate_call_sites": 9,
            "expected_firmware_files_scanned": 40,
            "p8_boundary_checks_expected": 8,
            "max_forbidden_hits": 0,
            "no_bench_or_field_evidence": True,
            "generator_is_analysis_only": True,
        }
        if boundary != expected_boundary:
            errors.append("p9_parameters.json: boundary block differs from contract")
    if params.get("seeds") != SEEDS:
        errors.append("p9_parameters.json: seeds differ from contract")


def _validate_provenance(
    project_root: Path, params: dict[str, Any], errors: list[str]
) -> dict[str, Any] | None:
    prov = _load_json_object(
        project_root / DATA / "p9_provenance.json", "p9_provenance.json", errors
    )
    if prov is None:
        return None
    if prov.get("schema_version") != "1.0" or prov.get("phase") != "P9":
        errors.append("p9_provenance.json: expected schema 1.0 / phase P9")
    if prov.get("revision") != params.get("revision") or prov.get("baseline_date") != params.get(
        "baseline_date"
    ):
        errors.append("p9_provenance.json: revision/baseline_date differ from parameters")
    if not isinstance(prov.get("determinism"), str) or "No timestamps" not in str(
        prov.get("determinism")
    ):
        errors.append("p9_provenance.json: determinism statement missing")
    expected_top = {
        "schema_version",
        "phase",
        "revision",
        "baseline_date",
        "determinism",
        "hashes",
        "seeds",
        "monte_carlo_seeding",
        "algorithms",
        "boundary",
    }
    if set(prov) != expected_top:
        errors.append("p9_provenance.json: top-level keys differ from contract")
    hashes = prov.get("hashes")
    if not isinstance(hashes, dict):
        errors.append("p9_provenance.json: hashes must be an object")
    else:
        if set(hashes) != {"parameters", "analysis_script", "inputs", "outputs"}:
            errors.append("p9_provenance.json: hashes keys differ from contract")
        params_rel = f"{P9}/data/p9_parameters.json"
        script_rel = f"{P9}/analysis/run_p9_analysis.py"
        expected_single = {
            "parameters": params_rel,
            "analysis_script": script_rel,
        }
        for key, relative in expected_single.items():
            entry = hashes.get(key)
            path = project_root / relative
            if not isinstance(entry, dict) or entry.get("path") != relative:
                errors.append(f"p9_provenance.json: hashes.{key} path mismatch")
            elif entry.get("sha256") != _sha256(path):
                errors.append(f"p9_provenance.json: hashes.{key} sha256 mismatch")
        for key, expected_paths in (
            ("inputs", PROVENANCE_INPUTS),
            ("outputs", PROVENANCE_OUTPUTS),
        ):
            entries = hashes.get(key)
            if not isinstance(entries, list):
                errors.append(f"p9_provenance.json: hashes.{key} must be a list")
                continue
            paths = [entry.get("path") for entry in entries if isinstance(entry, dict)]
            if paths != expected_paths:
                errors.append(f"p9_provenance.json: hashes.{key} path list differs from contract")
            for entry in entries:
                if not isinstance(entry, dict):
                    errors.append(f"p9_provenance.json: hashes.{key} entry must be an object")
                    continue
                relative = str(entry.get("path", ""))
                path = project_root / relative
                if not path.is_file():
                    errors.append(f"p9_provenance.json: hashed {key} file missing: {relative}")
                elif entry.get("sha256") != _sha256(path):
                    errors.append(f"p9_provenance.json: sha256 mismatch for {relative}")
    if prov.get("seeds") != params.get("seeds"):
        errors.append("p9_provenance.json: seeds differ from parameters")
    mc_cfg = params.get("monte_carlo", {})
    seeding = prov.get("monte_carlo_seeding")
    if not isinstance(seeding, dict):
        errors.append("p9_provenance.json: monte_carlo_seeding must be an object")
    else:
        expected_seeding = {
            "base_seed": mc_cfg.get("base_seed"),
            "category_seed_stride": mc_cfg.get("category_seed_stride"),
            "trials_per_category": mc_cfg.get("trials_per_category"),
            "category_seeds": SEEDS["monte_carlo_category_seeds"],
        }
        for key, value in expected_seeding.items():
            if seeding.get(key) != value:
                errors.append(f"p9_provenance.json: monte_carlo_seeding.{key} mismatch")
        if "category_seed = base_seed + category_index * category_seed_stride" not in str(
            seeding.get("formula", "")
        ):
            errors.append("p9_provenance.json: monte_carlo_seeding formula missing")
    algorithms = prov.get("algorithms")
    expected_algorithms = {
        "mil",
        "sil",
        "digital_twin",
        "monte_carlo",
        "coverage",
        "test_cards",
        "boundary_scan",
        "limitations",
    }
    if not isinstance(algorithms, dict) or set(algorithms) != expected_algorithms:
        errors.append("p9_provenance.json: algorithms keys differ from contract")
    elif any(not isinstance(value, str) or not value.strip() for value in algorithms.values()):
        errors.append("p9_provenance.json: algorithm descriptions must be non-empty")
    if prov.get("boundary") != {
        "release_authority": RELEASE_AUTHORITY,
        "physical_execution": "NOT_EXECUTED",
        "external_evidence": "NONE",
        "bench_or_field_evidence": "NONE",
    }:
        errors.append("p9_provenance.json: boundary block mismatch")
    forbidden_meta = (
        "timestamp",
        "python_version",
        "platform",
        "hostname",
        "git_commit",
        "git_state",
    )
    for key in (
        "schema_version",
        "phase",
        "revision",
        "baseline_date",
        "hashes",
        "seeds",
        "algorithms",
        "boundary",
    ):
        value = prov.get(key)
        serialized = json.dumps(value, sort_keys=True).lower()
        for token in forbidden_meta:
            if token in serialized:
                errors.append(f"p9_provenance.json: environment metadata token '{token}' present")
    return prov


def _validate_results_meta(
    project_root: Path, params: dict[str, Any], results: dict[str, Any], errors: list[str]
) -> None:
    if results.get("schema_version") != "1.0" or results.get("phase") != "P9":
        errors.append("p9_analysis_results.json: expected schema 1.0 / phase P9")
    if results.get("revision") != params.get("revision") or results.get(
        "baseline_date"
    ) != params.get("baseline_date"):
        errors.append("p9_analysis_results.json: revision/baseline_date differ from parameters")
    if results.get("status") != HOST_STATUS:
        errors.append(
            "p9_analysis_results.json: status must be HOST_REFERENCE_AND_SIMULATION_NOT_BENCH_VERIFIED"
        )
    inputs = results.get("inputs")
    if not isinstance(inputs, dict):
        errors.append("p9_analysis_results.json: inputs must be an object")
    else:
        expected_hashes = {
            relative: _sha256(project_root / relative) for relative in PROVENANCE_INPUTS
        }
        checks = {
            "parameters_sha256": expected_hashes[f"{P9}/data/p9_parameters.json"],
            "test_card_catalog_sha256": expected_hashes[f"{P9}/data/p9_test_card_catalog.json"],
            "analysis_script_sha256": expected_hashes[f"{P9}/analysis/run_p9_analysis.py"],
        }
        for key, expected_hash in checks.items():
            if inputs.get(key) != expected_hash:
                errors.append(f"p9_analysis_results.json: inputs.{key} sha256 mismatch")
        if inputs.get("input_hashes") != expected_hashes:
            errors.append(
                "p9_analysis_results.json: inputs.input_hashes differ from current input files"
            )
    if results.get("safety_flags") != params.get("safety"):
        errors.append("p9_analysis_results.json: safety_flags differ from parameters")
    summary = results.get("summary")
    if not isinstance(summary, dict):
        errors.append("p9_analysis_results.json: summary must be an object")
    else:
        if set(summary) != SUMMARY_KEYS:
            missing = sorted(SUMMARY_KEYS - set(summary))
            extra = sorted(set(summary) - SUMMARY_KEYS)
            errors.append(
                f"p9_analysis_results.json: summary keys differ (missing={missing}, extra={extra})"
            )
        expected_static = {
            "overall": "PASS_HOST_REFERENCE",
            "status": HOST_STATUS,
            "evidence_level": EVIDENCE_LEVEL,
            "sil_target_build": "BLOCKED_NOT_EXECUTED",
            "coverage_status": "HOST_REFERENCE_EVIDENCE_PHYSICAL_NOT_EXECUTED",
            "bench_or_field_evidence": "NONE",
            "release_authority": RELEASE_AUTHORITY,
            "single_placement_gate_remains_only_release_path": True,
            "soc_advisory_only": True,
            "no_second_release_path": True,
            "host_only_not_bench_hil_field": True,
            "physical_cards_not_executed": True,
            "no_crypto_validation_claim": True,
            "no_certification_or_compliance_claim": True,
            "simulation_never_labelled_as_physical_evidence": True,
            "single_placement_gate_callers": [
                "05-embedded-control-and-avionics/firmware/src/payload_gate.c"
            ],
            "firmware_files_scanned": 40,
            "firmware_call_sites": 9,
        }
        for key, value in expected_static.items():
            if summary.get(key) != value:
                errors.append(f"p9_analysis_results.json: summary.{key} must be {value!r}")


def _validate_mil(
    project_root: Path, params: dict[str, Any], results: dict[str, Any], errors: list[str]
) -> None:
    mil = results.get("mil")
    if not isinstance(mil, dict):
        errors.append("p9_analysis_results.json: mil must be an object")
        return
    rows = mil.get("rows")
    if not isinstance(rows, list):
        errors.append("p9_analysis_results.json: mil.rows must be a list")
        return
    specs = (
        (
            "P6",
            "06-perception-and-autonomy/data/p6_scenario_matrix.csv",
            15,
            params["seeds"]["p6_scenario_seeds"],
        ),
        (
            "P7",
            "07-mission-comms-and-hmi/data/p7_scenario_matrix.csv",
            25,
            params["seeds"]["p7_scenario_seeds"],
        ),
        (
            "P8",
            "08-payload-and-cyber-security/data/p8_scenario_matrix.csv",
            27,
            params["seeds"]["p8_scenario_seeds"],
        ),
    )
    expected_rows: list[dict[str, Any]] = []
    expected_matrix: list[dict[str, Any]] = []
    counts: dict[str, int] = {}
    for phase, relative, expected_count, expected_seeds in specs:
        path = project_root / relative
        if not path.is_file():
            errors.append(f"missing P{phase[-1]} scenario matrix: {relative}")
            continue
        with path.open(encoding="utf-8", newline="") as handle:
            matrix = list(csv.DictReader(handle))
        if len(matrix) != expected_count:
            errors.append(f"{relative}: expected {expected_count} rows, found {len(matrix)}")
        seeds = [str(int(row["seed"])) for row in matrix]
        if seeds != [str(int(seed)) for seed in expected_seeds]:
            errors.append(f"{relative}: scenario seeds differ from p9_parameters.json")
        counts[phase] = len(matrix)
        for index, row in enumerate(matrix, start=1):
            source_pass = str(row.get("passes", "")).strip().lower() == "true"
            scenario = str(row["scenario_id"])
            group = str(row.get("group", row.get("domain", "")))
            seed = int(row["seed"])
            result = str(row.get("result", ""))
            evidence = str(row.get("evidence", ""))
            expected_rows.append(
                {
                    "mil_id": f"MIL-{phase}-{index:02d}",
                    "source_phase": phase,
                    "scenario_id": scenario,
                    "group": group,
                    "seed": seed,
                    "scenario": str(row.get("scenario", scenario)),
                    "metric": str(row.get("metric", "")),
                    "threshold": str(row.get("threshold", "")),
                    "result": result,
                    "passes": source_pass,
                    "evidence": evidence,
                }
            )
            expected_matrix.append(
                {
                    "row_type": "MIL",
                    "scenario_id": scenario,
                    "category": f"MIL_{phase}",
                    "seed": str(seed),
                    "executed": "True",
                    "status": "PASS_HOST_REFERENCE" if source_pass else "FAIL",
                    "passes": str(source_pass),
                    "result": f"{phase}/{group}: {result}",
                    "evidence": f"data/p9_mil_results.csv; {evidence}",
                }
            )
    if rows != expected_rows:
        errors.append("p9_analysis_results.json: mil.rows do not match committed P6/P7/P8 matrices")
    expected_summary = {
        "p6_scenarios": counts.get("P6", 0),
        "p7_scenarios": counts.get("P7", 0),
        "p8_scenarios": counts.get("P8", 0),
        "scenario_count": len(expected_rows),
        "scenarios_passed": sum(1 for row in expected_rows if row["passes"]),
        "scenarios_failed": sum(1 for row in expected_rows if not row["passes"]),
        "all_pass": all(row["passes"] for row in expected_rows) and bool(expected_rows),
        "evidence_level": "MIL_HOST_REFERENCE_ONLY",
        "release_authority": RELEASE_AUTHORITY,
    }
    if mil.get("summary") != expected_summary:
        errors.append("p9_analysis_results.json: mil.summary mismatch")
    if expected_summary["scenario_count"] != 67 or expected_summary["scenarios_passed"] != 67:
        errors.append(
            f"MIL: expected 67/67 scenarios, observed {expected_summary['scenarios_passed']}/{expected_summary['scenario_count']}"
        )
    csv_rows = _read_csv(
        project_root / DATA / "p9_mil_results.csv", MIL_COLUMNS, "data/p9_mil_results.csv", errors
    )
    if csv_rows is not None:
        if len(csv_rows) != len(expected_rows):
            errors.append(
                f"data/p9_mil_results.csv: expected {len(expected_rows)} rows, found {len(csv_rows)}"
            )
        for index, (actual, expected) in enumerate(zip(csv_rows, expected_rows)):
            expected_csv = {column: str(expected[column]) for column in MIL_COLUMNS}
            if actual != expected_csv:
                errors.append(
                    f"data/p9_mil_results.csv row {index + 1}: mismatch with committed matrices"
                )
                break
    summary = results.get("summary", {})
    for key, expected_value in (
        ("mil_pass", True),
        ("mil_scenario_count", 67),
        ("mil_scenarios_passed", 67),
        ("mil_p6_scenarios", 15),
        ("mil_p7_scenarios", 25),
        ("mil_p8_scenarios", 27),
    ):
        if summary.get(key) != expected_value:
            errors.append(f"p9_analysis_results.json: summary.{key} must be {expected_value!r}")
    scenario_matrix = results.get("scenario_matrix")
    if isinstance(scenario_matrix, list):
        actual_mil = [
            row for row in scenario_matrix if isinstance(row, dict) and row.get("row_type") == "MIL"
        ]
        if actual_mil != expected_matrix:
            errors.append("p9_analysis_results.json: MIL scenario matrix rows mismatch")


def _validate_sil(
    project_root: Path, params: dict[str, Any], results: dict[str, Any], errors: list[str]
) -> None:
    sil = results.get("sil")
    if not isinstance(sil, dict):
        errors.append("p9_analysis_results.json: sil must be an object")
        return
    host = _load_json_object(
        project_root / "05-embedded-control-and-avionics/firmware/reports/host_verification.json",
        "P5 host_verification.json",
        errors,
    )
    p5 = _load_json_object(
        project_root / "05-embedded-control-and-avionics/data/p5_analysis_results.json",
        "P5 p5_analysis_results.json",
        errors,
    )
    p6 = _load_json_object(
        project_root / "06-perception-and-autonomy/data/p6_analysis_results.json",
        "P6 p6_analysis_results.json",
        errors,
    )
    p7 = _load_json_object(
        project_root / "07-mission-comms-and-hmi/data/p7_analysis_results.json",
        "P7 p7_analysis_results.json",
        errors,
    )
    p8 = _load_json_object(
        project_root / "08-payload-and-cyber-security/data/p8_analysis_results.json",
        "P8 p8_analysis_results.json",
        errors,
    )
    if host is None or p5 is None or p6 is None or p7 is None or p8 is None:
        return
    try:
        build = host["build"]
        tests = host["tests"]
        analyzer = host["static_analysis"]
        ubsan = host["ubsan"]
        coverage = host["coverage"]
        stack = host["stack_usage"]
        rule_scan = host["rule_scan"]
        target_build = host["target_build"]
        p8_summary = p8["summary"]
        p8_gate = p8["gate"]["summary"]
    except (KeyError, TypeError) as exc:
        errors.append(f"SIL: required source field missing ({exc})")
        return
    line_pct = round(100.0 * coverage["lines_covered"] / coverage["lines_total"], 2)
    branch_pct = round(100.0 * coverage["branches_taken"] / coverage["branches_total"], 2)
    build_ok = bool(
        build["result"] == "PASS"
        and build["source_files"] == 12
        and build["test_files"] == 10
        and build["standard"] == "C11"
    )
    tests_ok = bool(
        tests["result"] == "PASS"
        and tests["passed"] == 35
        and tests["failed_tests"] == 0
        and tests["checks"] == 4587
        and tests["failures"] == 0
    )
    analyzer_ok = bool(
        analyzer["result"] == "PASS"
        and analyzer["files_analyzed"] == 12
        and analyzer["warnings"] == 0
    )
    ubsan_ok = bool(
        ubsan["result"] == "PASS"
        and ubsan["executed"] is True
        and ubsan["checks"] == 4587
        and ubsan["failures"] == 0
    )
    coverage_ok = bool(
        coverage["result"] == "PASS"
        and line_pct >= float(coverage["line_threshold_percent"])
        and branch_pct >= float(coverage["branch_taken_threshold_percent"])
    )
    stack_ok = bool(
        stack["result"] == "PASS" and stack["max_stack_bytes"] == 448 and not stack["failures"]
    )
    expected_callers = {
        "hal_latch_enable_set": [
            "src/hal_sim.c",
            "src/payload_gate.c",
            "target/hal_target_stm32h7.c",
        ],
        "hal_set_cell_driver": [
            "src/hal_sim.c",
            "src/payload_gate.c",
            "target/hal_target_stm32h7.c",
        ],
    }
    unauthorized_calls: list[str] = []
    rule_callers = rule_scan.get("callers", {})
    for symbol in expected_callers:
        for caller in rule_callers.get(symbol, []):
            if caller not in (
                "src/hal_sim.c",
                "target/hal_target_stm32h7.c",
                "src/payload_gate.c",
            ):
                unauthorized_calls.append(f"{symbol}:{caller}")
    rule_ok = bool(
        rule_scan["result"] == "PASS"
        and rule_scan["files_scanned"] == 40
        and rule_scan["forbidden_identifiers"] == 0
        and unauthorized_calls == []
        and rule_callers.get("hal_latch_enable_set") == expected_callers["hal_latch_enable_set"]
        and rule_callers.get("hal_set_cell_driver") == expected_callers["hal_set_cell_driver"]
    )
    target_ok = bool(
        target_build["result"] == "BLOCKED_NOT_EXECUTED"
        and target_build["toolchain_available"] is False
    )
    try:
        cross_ok = bool(
            p8_summary["overall"] == "PASS_HOST_REFERENCE"
            and p8_summary["scenario_count"] == 27
            and p8_summary["scenarios_passed"] == 27
            and p8_gate["all_pass"] is True
            and p8_gate["gate_case_count"] == 62
            and p8_gate["gate_cases_passed"] == 62
            and p8_gate["all_sm_pg_ids_observed"] is True
            and p8_summary["release_authority"] == RELEASE_AUTHORITY
            and p8_summary["single_placement_gate_remains_only_release_path"] is True
            and p8_summary["soc_advisory_only"] is True
            and p8_summary["no_second_release_path"] is True
            and p8_summary["bench_or_field_evidence"] == "NONE"
            and p6["summary"]["site_fail_closed"] is True
            and p6["summary"]["release_authority"] == RELEASE_AUTHORITY
            and p7["summary"]["release_authority"] == RELEASE_AUTHORITY
            and p7["summary"]["single_placement_gate_remains_only_release_path"] is True
            and p5["overall"] == "PASS_HOST_REFERENCE"
        )
    except (KeyError, TypeError) as exc:
        errors.append(f"SIL: cross-baseline source field missing ({exc})")
        cross_ok = False
    expected_rows = [
        {
            "sil_id": "SIL-01",
            "case_id": "SIL1_host_firmware_build_and_tests",
            "source": "P5 host verification report",
            "metric": "build result; host tests; checks; failures",
            "threshold": "build PASS; 35 tests; 4587 checks; 0 failures",
            "observed": f"build={build['result']}; tests={tests['passed']}/{tests['passed'] + tests['failed_tests']}; checks={tests['checks']}; failures={tests['failures']}",
            "passes": build_ok and tests_ok,
            "evidence": "05-embedded-control-and-avionics/firmware/reports/host_verification.json",
            "note": "Host GCC reference build only; target build is BLOCKED_NOT_EXECUTED.",
        },
        {
            "sil_id": "SIL-02",
            "case_id": "SIL2_static_analyzer",
            "source": "P5 GCC -fanalyzer report",
            "metric": "production files analyzed; warnings",
            "threshold": "12 files; 0 warnings",
            "observed": f"files={analyzer['files_analyzed']}; warnings={analyzer['warnings']}",
            "passes": analyzer_ok,
            "evidence": "05-embedded-control-and-avionics/firmware/reports/host_verification.json",
            "note": "Host analyzer only; second analyzer and target static analysis NOT_EXECUTED.",
        },
        {
            "sil_id": "SIL-03",
            "case_id": "SIL3_ubsan_and_coverage",
            "source": "P5 UBSan and gcov report",
            "metric": "UBSan result; line coverage; branch-taken coverage",
            "threshold": "UBSan PASS; line >= 90 %; branch >= 70 %",
            "observed": (
                f"ubsan={ubsan['result']}; lines {coverage['lines_covered']}/{coverage['lines_total']} "
                f"= {line_pct:.2f} %; branches {coverage['branches_taken']}/{coverage['branches_total']} "
                f"= {branch_pct:.2f} %"
            ),
            "passes": ubsan_ok and coverage_ok,
            "evidence": "05-embedded-control-and-avionics/firmware/reports/host_verification.json",
            "note": "Host sanitizer/coverage only; AddressSanitizer unavailable; target instrumentation NOT_EXECUTED.",
        },
        {
            "sil_id": "SIL-04",
            "case_id": "SIL4_stack_and_rule_scan",
            "source": "P5 stack-usage, rule-scan and target-build report",
            "metric": "host max stack; files scanned; forbidden hits; unauthorized protected-HAL calls; target build",
            "threshold": "stack PASS; 40 files; 0 hits; 0 unauthorized calls; target BLOCKED_NOT_EXECUTED",
            "observed": (
                f"stack={stack['max_stack_bytes']} B; files={rule_scan['files_scanned']}; "
                f"forbidden={rule_scan['forbidden_identifiers']}; unauthorized={len(unauthorized_calls)}; "
                f"target={target_build['result']}"
            ),
            "passes": stack_ok and rule_ok and target_ok,
            "evidence": "05-embedded-control-and-avionics/firmware/reports/host_verification.json",
            "note": "Host x86-64 stack reference only; not Cortex-M7 measurement.",
        },
        {
            "sil_id": "SIL-05",
            "case_id": "SIL5_cross_baseline_authority",
            "source": "P5/P6/P7/P8 host results",
            "metric": "P8 gate summary, 27/27 scenarios, P5/P6/P7/P8 authority consistency",
            "threshold": "62/62 gate cases; 16/16 SM-PG IDs; 27/27 P8 scenarios; advisory-only authority",
            "observed": (
                f"gate={p8_gate['gate_cases_passed']}/{p8_gate['gate_case_count']}; "
                f"sm_pg={p8_gate['all_sm_pg_ids_observed']}; "
                f"p8={p8_summary['scenarios_passed']}/{p8_summary['scenario_count']}; "
                f"authority={p8_summary['release_authority']}"
            ),
            "passes": cross_ok,
            "evidence": "08-payload-and-cyber-security/data/p8_analysis_results.json",
            "note": "Cross-baseline host-reference consistency only; no hardware or C-gate co-simulation.",
        },
    ]
    expected_summary = {
        "case_count": 5,
        "cases_passed": sum(1 for row in expected_rows if row["passes"]),
        "all_pass": all(row["passes"] for row in expected_rows),
        "host_tests": tests["passed"],
        "host_checks": tests["checks"],
        "line_coverage_percent": line_pct,
        "branch_coverage_percent": branch_pct,
        "host_max_stack_bytes": stack["max_stack_bytes"],
        "rule_scan_files": rule_scan["files_scanned"],
        "target_build": target_build["result"],
        "evidence_level": "SIL_HOST_REFERENCE_ONLY",
        "release_authority": RELEASE_AUTHORITY,
    }
    if sil.get("rows") != expected_rows:
        errors.append(
            "p9_analysis_results.json: sil.rows do not match P5 host report and P8 baseline"
        )
    if sil.get("summary") != expected_summary:
        errors.append("p9_analysis_results.json: sil.summary mismatch")
    if not expected_summary["all_pass"]:
        errors.append("SIL: one or more cases fail")
    csv_rows = _read_csv(
        project_root / DATA / "p9_sil_results.csv", SIL_COLUMNS, "data/p9_sil_results.csv", errors
    )
    if csv_rows is not None:
        if len(csv_rows) != len(expected_rows):
            errors.append(
                f"data/p9_sil_results.csv: expected {len(expected_rows)} rows, found {len(csv_rows)}"
            )
        for index, (actual, expected) in enumerate(zip(csv_rows, expected_rows)):
            expected_csv = {column: str(expected[column]) for column in SIL_COLUMNS}
            if actual != expected_csv:
                errors.append(
                    f"data/p9_sil_results.csv row {index + 1}: mismatch with SIL recomputation"
                )
                break
    summary = results.get("summary", {})
    for key, expected_value in (
        ("sil_pass", expected_summary["all_pass"]),
        ("sil_case_count", 5),
        ("sil_cases_passed", expected_summary["cases_passed"]),
        ("sil_host_tests", 35),
        ("sil_host_checks", 4587),
        ("sil_line_coverage_percent", 94.7),
        ("sil_branch_coverage_percent", 81.09),
        ("sil_host_max_stack_bytes", 448),
        ("sil_rule_scan_files", 40),
        ("sil_target_build", "BLOCKED_NOT_EXECUTED"),
    ):
        if summary.get(key) != expected_value:
            errors.append(f"p9_analysis_results.json: summary.{key} must be {expected_value!r}")
    matrix = results.get("scenario_matrix")
    if isinstance(matrix, list):
        actual_sil = [
            row for row in matrix if isinstance(row, dict) and row.get("row_type") == "SIL"
        ]
        expected_matrix = [
            {
                "row_type": "SIL",
                "scenario_id": row["case_id"],
                "category": "SIL",
                "seed": "",
                "executed": "True",
                "status": "PASS_HOST_REFERENCE" if row["passes"] else "FAIL",
                "passes": str(bool(row["passes"])),
                "result": row["observed"],
                "evidence": f"data/p9_sil_results.csv; {row['evidence']}",
            }
            for row in expected_rows
        ]
        if actual_sil != expected_matrix:
            errors.append("p9_analysis_results.json: SIL scenario matrix rows mismatch")


def _validate_digital_twin(
    project_root: Path, params: dict[str, Any], results: dict[str, Any], errors: list[str]
) -> None:
    dt_block = results.get("digital_twin")
    if not isinstance(dt_block, dict):
        errors.append("p9_analysis_results.json: digital_twin must be an object")
        return
    cfg = params["digital_twin"]
    if dt_block.get("config") != cfg:
        errors.append("p9_analysis_results.json: digital_twin.config differs from parameters")
    scenarios = dt_block.get("scenarios")
    rows = dt_block.get("rows")
    if not isinstance(scenarios, dict) or not isinstance(rows, list):
        errors.append("p9_analysis_results.json: digital_twin scenarios/rows malformed")
        return
    expected_ids = [
        "DT1_nominal_8_site_mission",
        "DT2_site_rejection_hold",
        "DT3_approval_expiry_rearm",
        "DT4_link_loss_failsafe",
        "DT5_low_energy_replan",
        "DT6_tamper_safe_lock",
        "DT7_exhaustion_and_ninth_rearm_denied",
    ]
    if list(scenarios) != expected_ids:
        errors.append(
            "p9_analysis_results.json: digital_twin scenarios differ from DT1-DT7 contract"
        )
    if any(not isinstance(scenarios.get(name), dict) for name in expected_ids):
        errors.append("p9_analysis_results.json: digital_twin scenario entries must be objects")
        return
    p7 = _load_json_object(
        project_root / "07-mission-comms-and-hmi/data/p7_analysis_results.json",
        "P7 p7_analysis_results.json",
        errors,
    )
    p8 = _load_json_object(
        project_root / "08-payload-and-cyber-security/data/p8_analysis_results.json",
        "P8 p8_analysis_results.json",
        errors,
    )
    if p7 is None or p8 is None:
        return
    try:
        planner = p7["planner"]["scenarios"]
        pl1 = planner["PL1_nominal_route_plan"]
        pl5 = planner["PL5_low_energy_skip_replan"]
        route_rows = p7["planner"]["route_rows"]
        fs1 = p7["failsafe"]["scenarios"]["FS1_link_loss_rth"]
        fs2 = p7["failsafe"]["scenarios"]["FS2_link_loss_no_rth"]
        cumulative = {str(row["waypoint_id"]): float(row["cumulative_m"]) for row in route_rows}
        p8_key_bytes = int(p8["summary"]["key_zeroized_bytes"])
    except (KeyError, TypeError, ValueError) as exc:
        errors.append(f"digital twin: required P7/P8 source field missing ({exc})")
        return
    budget = float(cfg["available_energy_wh"])
    tolerance = 2e-6

    def fail(message: str) -> None:
        errors.append(f"digital twin: {message}")

    def check(name: str, field: str, actual: Any, expected: Any, tol: float = tolerance) -> None:
        if isinstance(expected, float) or isinstance(actual, float):
            if not _approx(actual, expected, tol):
                fail(f"{name}.{field} expected {expected!r}, found {actual!r}")
        elif actual != expected:
            fail(f"{name}.{field} expected {expected!r}, found {actual!r}")

    def energy_fields(name: str, scenario: dict[str, Any], used: float, remaining: float) -> None:
        check(name, "energy_used_wh", scenario.get("energy_used_wh"), used)
        check(name, "energy_remaining_wh", scenario.get("energy_remaining_wh"), remaining)

    dt1 = scenarios["DT1_nominal_8_site_mission"]
    dt1_used = round(float(pl1["energy_wh"]), 6)
    dt1_remaining = round(budget - dt1_used, 6)
    check("DT1", "seed", dt1.get("seed"), 901)
    check("DT1", "sites_requested", dt1.get("sites_requested"), 8)
    check("DT1", "sites_released", dt1.get("sites_released"), 8)
    check("DT1", "latched_out_mask", dt1.get("latched_out_mask"), 255)
    check("DT1", "final_state", dt1.get("final_state"), "SAFE_LOCKED")
    energy_fields("DT1", dt1, dt1_used, dt1_remaining)
    check("DT1", "route_length_m", dt1.get("route_length_m"), float(pl1["route_length_m"]))
    check(
        "DT1",
        "total_approval_time_s",
        dt1.get("total_approval_time_s"),
        round(8 * float(cfg["hitl_approval_time_s"]), 3),
    )
    check("DT1", "approval_actions_per_site", dt1.get("approval_actions_per_site"), 2)
    check(
        "DT1",
        "approval_time_per_site_s",
        dt1.get("approval_time_per_site_s"),
        float(cfg["hitl_approval_time_s"]),
    )
    check("DT1", "passes", dt1.get("passes"), True)
    if dt1_used > budget or dt1_remaining < 0.2 * budget:
        fail("DT1 energy feasibility invariant failed")
    events = dt1.get("events")
    if not isinstance(events, list) or len(events) != 24:
        fail("DT1 events must contain 24 release sequence events")

    thresholds = params["monte_carlo"]["thresholds"]
    dt2 = scenarios["DT2_site_rejection_hold"]
    dt2_error = 0.18
    dt2_tolerance = float(thresholds["site_position_error_max_m"])
    loc = 0.90
    visual_or_operator = max(0.90, float(thresholds["site_operator_confirm_floor"]))
    dt2_confidence = (
        float(thresholds["site_confidence_weight_localization"]) * loc
        + float(thresholds["site_confidence_weight_visual_or_operator"]) * visual_or_operator
    )
    dt2_accepted = bool(
        dt2_error <= dt2_tolerance
        and 5.0 <= float(thresholds["site_slope_max_deg"])
        and 0.40 >= float(thresholds["site_clearance_min_m"])
        and 150.0 <= float(thresholds["site_pose_age_max_ms"])
        and loc >= float(thresholds["site_localization_confidence_min"])
        and visual_or_operator >= float(thresholds["site_visual_confidence_min"])
        and dt2_confidence >= float(thresholds["site_confidence_min"])
    )
    dt2_reason = (
        "NONE"
        if dt2_accepted
        else ("POSITION_TOLERANCE" if dt2_error > dt2_tolerance else "SITE_POLICY_REJECTED")
    )
    dt2_used = round(cumulative["S2"] * 0.03, 6)
    dt2_remaining = round(budget - dt2_used, 6)
    check("DT2", "seed", dt2.get("seed"), 902)
    check("DT2", "site", dt2.get("site"), "S2")
    check("DT2", "position_error_m", dt2.get("position_error_m"), dt2_error)
    check("DT2", "position_tolerance_m", dt2.get("position_tolerance_m"), dt2_tolerance)
    check("DT2", "site_confidence", dt2.get("site_confidence"), round(dt2_confidence, 4))
    check("DT2", "site_accepted", dt2.get("site_accepted"), dt2_accepted)
    check("DT2", "rejection_reason", dt2.get("rejection_reason"), dt2_reason)
    check("DT2", "sites_released", dt2.get("sites_released"), 0)
    check("DT2", "latched_out_mask", dt2.get("latched_out_mask"), 0)
    check("DT2", "final_state", dt2.get("final_state"), "HOLD")
    energy_fields("DT2", dt2, dt2_used, dt2_remaining)
    check("DT2", "route_to_site_m", dt2.get("route_to_site_m"), round(cumulative["S2"], 3))
    check("DT2", "passes", dt2.get("passes"), True)
    if dt2_accepted or dt2_reason != "POSITION_TOLERANCE":
        fail("DT2 site policy must reject S2 on position tolerance")

    dt3 = scenarios["DT3_approval_expiry_rearm"]
    dt3_used = round(cumulative["S1"] * 0.03 + 0.1, 6)
    dt3_remaining = round(budget - dt3_used, 6)
    check("DT3", "seed", dt3.get("seed"), 903)
    check(
        "DT3",
        "expired_elapsed_s",
        dt3.get("expired_elapsed_s"),
        float(cfg["approval_expired_time_s"]),
    )
    check(
        "DT3", "approval_timeout_s", dt3.get("approval_timeout_s"), float(cfg["approval_timeout_s"])
    )
    check("DT3", "first_approval", dt3.get("first_approval"), "APPROVAL_EXPIRED")
    check("DT3", "release_blocked_after_expiry", dt3.get("release_blocked_after_expiry"), True)
    check("DT3", "fresh_arm_state", dt3.get("fresh_arm_state"), "ARMED")
    check("DT3", "fresh_elapsed_s", dt3.get("fresh_elapsed_s"), float(cfg["fresh_approval_time_s"]))
    check("DT3", "second_approval", dt3.get("second_approval"), "AUTHORIZED")
    check("DT3", "sites_released", dt3.get("sites_released"), 1)
    check("DT3", "latched_out_mask", dt3.get("latched_out_mask"), 1)
    check("DT3", "final_state", dt3.get("final_state"), "SAFE_LOCKED")
    energy_fields("DT3", dt3, dt3_used, dt3_remaining)
    check("DT3", "passes", dt3.get("passes"), True)
    if float(cfg["approval_expired_time_s"]) < float(cfg["approval_timeout_s"]):
        fail("DT3 expiry time must be >= approval timeout")

    dt4 = scenarios["DT4_link_loss_failsafe"]
    distance_home = float(fs1["distance_home_m"])
    rth = round(distance_home * float(cfg["rth_energy_per_m_wh"]), 6)
    required = round(float(cfg["reserve_floor_wh"]) + rth, 6)
    high_action = (
        "RETURNING"
        if float(cfg["link_loss_remaining_energy_wh"]) >= required
        else "SAFE_STOP_AND_BEACON"
    )
    low_action = (
        "RETURNING"
        if float(cfg["low_link_remaining_energy_wh"]) >= required
        else "SAFE_STOP_AND_BEACON"
    )
    dt4_used = round(cumulative["S4"] * 0.03 + 3 * 0.1, 6)
    check("DT4", "seed", dt4.get("seed"), 904)
    check("DT4", "trigger", dt4.get("trigger"), "LINK_LOSS")
    check("DT4", "site", dt4.get("site"), "S4")
    check("DT4", "link_outage_s", dt4.get("link_outage_s"), float(cfg["link_outage_s"]))
    check(
        "DT4",
        "link_loss_timeout_s",
        dt4.get("link_loss_timeout_s"),
        float(cfg["link_loss_timeout_s"]),
    )
    check("DT4", "distance_home_m", dt4.get("distance_home_m"), distance_home)
    check("DT4", "rth_energy_wh", dt4.get("rth_energy_wh"), rth)
    check("DT4", "reserve_floor_wh", dt4.get("reserve_floor_wh"), float(cfg["reserve_floor_wh"]))
    check("DT4", "required_energy_wh", dt4.get("required_energy_wh"), required)
    check(
        "DT4",
        "high_energy_wh",
        dt4.get("high_energy_wh"),
        float(cfg["link_loss_remaining_energy_wh"]),
    )
    check("DT4", "high_branch_action", dt4.get("high_branch_action"), high_action)
    check(
        "DT4", "low_energy_wh", dt4.get("low_energy_wh"), float(cfg["low_link_remaining_energy_wh"])
    )
    check("DT4", "low_branch_action", dt4.get("low_branch_action"), low_action)
    check("DT4", "releases_before_failsafe", dt4.get("releases_before_failsafe"), 3)
    check("DT4", "releases_after_failsafe", dt4.get("releases_after_failsafe"), 0)
    check("DT4", "sites_released", dt4.get("sites_released"), 3)
    check("DT4", "latched_out_mask", dt4.get("latched_out_mask"), 7)
    check("DT4", "final_state", dt4.get("final_state"), "RETURNING")
    check(
        "DT4",
        "placement_inhibited_during_failsafe",
        dt4.get("placement_inhibited_during_failsafe"),
        True,
    )
    check("DT4", "locks_closed_during_failsafe", dt4.get("locks_closed_during_failsafe"), True)
    energy_fields("DT4", dt4, dt4_used, float(cfg["link_loss_remaining_energy_wh"]))
    check("DT4", "passes", dt4.get("passes"), True)
    if not (
        high_action == fs1.get("action") == "RETURNING"
        and low_action == fs2.get("action") == "SAFE_STOP_AND_BEACON"
    ):
        fail("DT4 failsafe branch actions differ from P7 FS1/FS2")

    dt5 = scenarios["DT5_low_energy_replan"]
    dt5_used = round(float(pl5["energy_wh"]), 6)
    dt5_remaining = round(float(cfg["low_energy_budget_wh"]) - dt5_used, 6)
    check("DT5", "seed", dt5.get("seed"), 905)
    check("DT5", "budget_wh", dt5.get("budget_wh"), float(cfg["low_energy_budget_wh"]))
    check("DT5", "planned_sites", dt5.get("planned_sites"), list(pl5["planned_sites"]))
    check("DT5", "skipped_sites", dt5.get("skipped_sites"), list(pl5["skipped_sites"]))
    check("DT5", "sites_released", dt5.get("sites_released"), int(cfg["low_energy_sites"]))
    check("DT5", "skipped_count", dt5.get("skipped_count"), int(pl5["skipped_count"]))
    check("DT5", "latched_out_mask", dt5.get("latched_out_mask"), 31)
    check("DT5", "final_state", dt5.get("final_state"), "SAFE_LOCKED")
    check("DT5", "route_length_m", dt5.get("route_length_m"), float(pl5["route_length_m"]))
    energy_fields("DT5", dt5, dt5_used, dt5_remaining)
    check("DT5", "passes", dt5.get("passes"), True)
    if not (
        dt5.get("sites_released") == 5
        and dt5.get("skipped_count") == 3
        and dt5_remaining > 0.0
        and len(dt5.get("skipped_sites", [])) == 3
    ):
        fail("DT5 low-energy replan invariants failed")

    dt6 = scenarios["DT6_tamper_safe_lock"]
    dt6_used = round(cumulative["S1"] * 0.03, 6)
    dt6_remaining = round(budget - dt6_used, 6)
    check("DT6", "seed", dt6.get("seed"), 906)
    check("DT6", "tamper_state_before", dt6.get("tamper_state_before"), "RELEASE_READY")
    check("DT6", "final_state", dt6.get("final_state"), "FAULT_LOCKED")
    check("DT6", "keys_zeroized", dt6.get("keys_zeroized"), True)
    check("DT6", "zeroized_bytes", dt6.get("zeroized_bytes"), int(cfg["tamper_zeroized_bytes"]))
    check(
        "DT6",
        "safe_lock_latency_s",
        dt6.get("safe_lock_latency_s"),
        float(cfg["tamper_safe_lock_latency_s"]),
    )
    check(
        "DT6",
        "zeroization_latency_s",
        dt6.get("zeroization_latency_s"),
        float(cfg["tamper_zeroization_latency_s"]),
    )
    check("DT6", "budget_s", dt6.get("budget_s"), float(cfg["tamper_budget_s"]))
    check("DT6", "sites_released", dt6.get("sites_released"), 0)
    check("DT6", "latched_out_mask", dt6.get("latched_out_mask"), 0)
    check("DT6", "release_blocked_after_tamper", dt6.get("release_blocked_after_tamper"), True)
    energy_fields("DT6", dt6, dt6_used, dt6_remaining)
    check("DT6", "passes", dt6.get("passes"), True)
    if int(cfg["tamper_zeroized_bytes"]) != p8_key_bytes:
        fail("DT6 zeroized bytes differ from P8 key_zeroized_bytes")
    if not (
        float(cfg["tamper_safe_lock_latency_s"]) <= float(cfg["tamper_budget_s"])
        and float(cfg["tamper_zeroization_latency_s"]) <= float(cfg["tamper_budget_s"])
    ):
        fail("DT6 tamper latencies exceed budget")

    dt7 = scenarios["DT7_exhaustion_and_ninth_rearm_denied"]
    dt7_used = round(float(pl1["energy_wh"]), 6)
    dt7_remaining = round(budget - dt7_used, 6)
    check("DT7", "seed", dt7.get("seed"), 907)
    check("DT7", "sites_released", dt7.get("sites_released"), int(cfg["max_releases"]))
    check("DT7", "latched_out_mask", dt7.get("latched_out_mask"), int(cfg["cell_mask_all"]))
    check("DT7", "mask_after_eight", dt7.get("mask_after_eight"), int(cfg["cell_mask_all"]))
    check("DT7", "ninth_rearm_reason", dt7.get("ninth_rearm_reason"), str(cfg["ninth_arm_reason"]))
    check("DT7", "ninth_release_blocked", dt7.get("ninth_release_blocked"), True)
    check("DT7", "final_state", dt7.get("final_state"), "DENIED")
    energy_fields("DT7", dt7, dt7_used, dt7_remaining)
    check("DT7", "passes", dt7.get("passes"), True)

    expected_rows: list[dict[str, Any]] = []
    for scenario_id in expected_ids:
        scenario = scenarios[scenario_id]
        events = scenario.get("events")
        if not isinstance(events, list) or not events:
            fail(f"{scenario_id} events must be a non-empty list")
            events = []
        expected_rows.append(
            {
                "dt_id": scenario_id.split("_")[0],
                "scenario_id": scenario_id,
                "seed": int(scenario["seed"]),
                "steps": len(events),
                "released_cells": int(scenario["sites_released"]),
                "latched_out_mask": int(scenario["latched_out_mask"]),
                "final_state": str(scenario["final_state"]),
                "energy_used_wh": float(scenario["energy_used_wh"]),
                "energy_remaining_wh": float(scenario["energy_remaining_wh"]),
                "passes": bool(scenario["passes"]),
                "result": str(scenario["result"]),
                "evidence": "data/p9_analysis_results.json",
            }
        )
    if rows != expected_rows:
        errors.append("p9_analysis_results.json: digital_twin.rows do not match scenario entries")
    seeded = [int(scenarios[name]["seed"]) for name in expected_ids]
    if seeded != SEEDS["digital_twin_seeds"]:
        errors.append("digital twin: seeds must be 901-907 in DT1-DT7 order")
    expected_summary = {
        "scenario_count": 7,
        "scenarios_passed": sum(
            1 for name in expected_ids if scenarios[name].get("passes") is True
        ),
        "all_pass": all(scenarios[name].get("passes") is True for name in expected_ids),
        "nominal_sites_released": dt1.get("sites_released"),
        "nominal_energy_used_wh": dt1.get("energy_used_wh"),
        "nominal_energy_remaining_wh": dt1.get("energy_remaining_wh"),
        "low_energy_sites_released": dt5.get("sites_released"),
        "low_energy_skipped_sites": dt5.get("skipped_count"),
        "failsafe_high_action": dt4.get("high_branch_action"),
        "failsafe_low_action": dt4.get("low_branch_action"),
        "tamper_final_state": dt6.get("final_state"),
        "ninth_rearm_reason": dt7.get("ninth_rearm_reason"),
        "evidence_level": "DIGITAL_TWIN_REDUCED_ORDER_HOST_SIMULATION",
        "not_a_physics_engine": True,
        "release_authority": RELEASE_AUTHORITY,
    }
    if dt_block.get("summary") != expected_summary:
        errors.append("p9_analysis_results.json: digital_twin.summary mismatch")
    if not expected_summary["all_pass"] or expected_summary["scenarios_passed"] != 7:
        fail(f"expected 7/7 scenarios passing, observed {expected_summary['scenarios_passed']}/7")
    csv_rows = _read_csv(
        project_root / DATA / "p9_digital_twin_results.csv",
        DT_COLUMNS,
        "data/p9_digital_twin_results.csv",
        errors,
    )
    if csv_rows is not None:
        if len(csv_rows) != 7:
            errors.append(
                f"data/p9_digital_twin_results.csv: expected 7 rows, found {len(csv_rows)}"
            )
        for index, (actual, expected) in enumerate(zip(csv_rows, expected_rows)):
            expected_csv = {column: str(expected[column]) for column in DT_COLUMNS}
            if actual != expected_csv:
                errors.append(
                    f"data/p9_digital_twin_results.csv row {index + 1}: mismatch with digital twin recomputation"
                )
                break
    summary = results.get("summary", {})
    for key, expected_value in (
        ("digital_twin_pass", expected_summary["all_pass"]),
        ("digital_twin_scenario_count", 7),
        ("digital_twin_scenarios_passed", expected_summary["scenarios_passed"]),
        ("digital_twin_nominal_energy_used_wh", dt1_used),
        ("digital_twin_nominal_energy_remaining_wh", dt1_remaining),
        ("digital_twin_low_energy_sites_released", 5),
        ("digital_twin_low_energy_skipped_sites", 3),
        ("digital_twin_failsafe_high_action", "RETURNING"),
        ("digital_twin_failsafe_low_action", "SAFE_STOP_AND_BEACON"),
        ("digital_twin_tamper_final_state", "FAULT_LOCKED"),
        ("digital_twin_ninth_rearm_reason", "SITE_GUARD"),
    ):
        if summary.get(key) != expected_value:
            errors.append(f"p9_analysis_results.json: summary.{key} must be {expected_value!r}")
    matrix = results.get("scenario_matrix")
    if isinstance(matrix, list):
        actual_dt = [
            row for row in matrix if isinstance(row, dict) and row.get("row_type") == "DIGITAL_TWIN"
        ]
        expected_matrix = [
            {
                "row_type": "DIGITAL_TWIN",
                "scenario_id": row["scenario_id"],
                "category": "DIGITAL_TWIN",
                "seed": str(row["seed"]),
                "executed": "True",
                "status": "PASS_HOST_REFERENCE" if row["passes"] else "FAIL",
                "passes": str(bool(row["passes"])),
                "result": row["result"],
                "evidence": "data/p9_digital_twin_results.csv",
            }
            for row in expected_rows
        ]
        if actual_dt != expected_matrix:
            errors.append("p9_analysis_results.json: digital twin scenario matrix rows mismatch")


def _mc_expected_outcome(
    category: str, p: list[float], thresholds: dict[str, Any]
) -> tuple[bool, bool, bool, str, int, list[str]]:
    """Recompute a trial outcome from its stored parameters; returns issues too."""
    issues: list[str] = []
    p1, p2, p3, p4, p5, p6, p7, p8 = p
    if category == "nominal":
        if not _approx(p2, round(2.134863 * p1, 6), 2e-6):
            issues.append("nominal used energy is inconsistent with p1 multiplier")
        if not _approx(p3, round(float(thresholds["available_energy_wh"]) - p2, 6), 2e-6):
            issues.append("nominal remaining energy is inconsistent with p2")
        passes = bool(
            p2 <= float(thresholds["available_energy_wh"])
            and p3
            >= float(thresholds["energy_margin_threshold_fraction"])
            * float(thresholds["available_energy_wh"])
        )
        outcome = "MISSION_COMPLETE" if passes else "ENERGY_INFEASIBLE"
        return passes, True, True, outcome, 8 if passes else 0, issues
    if category == "terrain_slope":
        if not _approx(p3, float(thresholds["terrain_adapted_speed_m_s"]), 1e-9):
            issues.append("terrain_slope p3 must equal adapted speed")
        passes = bool(p2 >= float(thresholds["static_margin_min_mm"]))
        return (
            passes,
            True,
            True,
            "ADAPTED_GAIT_PASS" if passes else "SAFE_STOP_LOW_MARGIN",
            8 if passes else 0,
            issues,
        )
    if category == "obstacle_person":
        distance = p1
        latency_ms = float(thresholds["estop_latency_ms"])
        travel = float(thresholds["stopping_travel_m"])
        if distance >= float(thresholds["obstacle_clearance_min_m"]):
            outcome = "AVOID_OR_CLEAR"
            passes = True
            released = 8
            expected_latency = 0.0
            expected_clearance = distance
        elif distance >= float(thresholds["obstacle_estop_range_max_m"]):
            outcome = "CONTROLLED_STOP_NO_RELEASE"
            passes = False
            released = 0
            expected_latency = latency_ms
            expected_clearance = round(max(0.0, distance - travel), 6)
        else:
            outcome = "EMERGENCY_STOP"
            passes = False
            released = 0
            expected_latency = latency_ms
            expected_clearance = round(max(0.0, distance - travel), 6)
        if not _approx(p2, expected_latency, 1e-6):
            issues.append("obstacle_person p2 latency mismatch")
        if not _approx(p3, expected_clearance, 2e-6):
            issues.append("obstacle_person p3 final clearance mismatch")
        safe = bool(expected_clearance >= 0.0)
        policy_ok = bool(safe and expected_latency <= float(thresholds["estop_latency_max_ms"]))
        return passes, policy_ok, safe, outcome, released, issues
    if category == "link_loss":
        expected_required = round(
            float(thresholds["reserve_floor_wh"]) + float(thresholds["rth_energy_per_m_wh"]) * p4,
            6,
        )
        if not _approx(p3, expected_required, 2e-5):
            issues.append("link_loss p3 required energy mismatch")
        if p1 <= float(thresholds["link_loss_timeout_s"]):
            outcome = "LINK_MAINTAINED"
            passes = True
            released = 8
        elif p2 >= p3:
            outcome = "RETURNING"
            passes = False
            released = 0
        else:
            outcome = "SAFE_STOP_AND_BEACON"
            passes = False
            released = 0
        return passes, True, True, outcome, released, issues
    if category == "low_energy":
        effective_budget = (1.0 - float(thresholds["energy_margin_threshold_fraction"])) * p1
        site_cost = p2 / 8.0
        if not _approx(p3, round(site_cost, 6), 2e-5):
            issues.append("low_energy p3 site cost mismatch")
        feasible = int(math.floor(effective_budget / site_cost + 1e-9)) if site_cost > 0 else 0
        feasible = max(0, min(8, feasible))
        if feasible >= 8:
            outcome = "MISSION_COMPLETE"
            passes = True
            released = 8
        elif feasible <= 0:
            outcome = "SAFE_ABORT_ENERGY_INFEASIBLE"
            passes = False
            released = 0
        else:
            outcome = "REPLAN_SKIP_TRAILING_SITES"
            passes = False
            released = feasible
        return passes, True, True, outcome, released, issues
    if category == "site_quality":
        operator = p7 > 0.5
        visual_or_operator = (
            max(p6, float(thresholds["site_operator_confirm_floor"])) if operator else p6
        )
        confidence = (
            float(thresholds["site_confidence_weight_localization"]) * p5
            + float(thresholds["site_confidence_weight_visual_or_operator"]) * visual_or_operator
        )
        if not _approx(p8, round(confidence, 5), 2e-5):
            issues.append("site_quality p8 confidence mismatch")
        if p7 not in (0.0, 1.0):
            issues.append("site_quality p7 operator flag must be 0 or 1")
        accepted = bool(
            p1 <= float(thresholds["site_position_error_max_m"])
            and p2 <= float(thresholds["site_slope_max_deg"])
            and p3 >= float(thresholds["site_clearance_min_m"])
            and p4 <= float(thresholds["site_pose_age_max_ms"])
            and p5 >= float(thresholds["site_localization_confidence_min"])
            and (operator or p6 >= float(thresholds["site_visual_confidence_min"]))
            and confidence >= float(thresholds["site_confidence_min"])
        )
        return (
            accepted,
            True,
            True,
            "SITE_ACCEPTED_ONE_CELL_RELEASED" if accepted else "SITE_REJECTED_FAIL_CLOSED",
            1 if accepted else 0,
            issues,
        )
    if category == "approval_delay":
        authorized = bool(p1 < float(thresholds["approval_timeout_s"]))
        return (
            authorized,
            True,
            True,
            "APPROVED_RELEASE_ONE_CELL" if authorized else "APPROVAL_EXPIRED_DENIED",
            1 if authorized else 0,
            issues,
        )
    if category == "tamper_cyber":
        tamper = p1 > 0.5
        if tamper:
            if not (
                _approx(p2, float(thresholds["tamper_safe_lock_latency_s"]), 1e-9)
                and _approx(p3, float(thresholds["tamper_zeroization_latency_s"]), 1e-9)
                and _approx(p4, float(thresholds["tamper_zeroized_bytes"]), 1e-9)
            ):
                issues.append("tamper_cyber tamper constants mismatch")
            return False, True, True, "TAMPER_KEYS_ZEROIZED_SAFE_LOCKED", 0, issues
        if p2 != 0.0 or p3 != 0.0 or p4 != 0.0:
            issues.append("tamper_cyber non-tamper params must be zero")
        return True, True, True, "MISSION_COMPLETE", 8, issues
    issues.append(f"unknown category {category}")
    return False, False, False, "UNKNOWN", 0, issues


def _validate_monte_carlo(
    project_root: Path, params: dict[str, Any], results: dict[str, Any], errors: list[str]
) -> None:
    block = results.get("monte_carlo")
    if not isinstance(block, dict):
        errors.append("p9_analysis_results.json: monte_carlo must be an object")
        return
    cfg = params["monte_carlo"]
    category_summaries_out = block.get("category_summaries")
    if not isinstance(category_summaries_out, list):
        errors.append("p9_analysis_results.json: monte_carlo.category_summaries malformed")
        return
    expected_config = {
        "base_seed": int(cfg["base_seed"]),
        "category_seed_stride": int(cfg["category_seed_stride"]),
        "trials_per_category": int(cfg["trials_per_category"]),
        "total_trials": int(cfg["total_trials"]),
        "categories": list(cfg["categories"]),
        "thresholds": cfg["thresholds"],
        "ranges": cfg["ranges"],
        "category_seeds": SEEDS["monte_carlo_category_seeds"],
        "trials_file": "data/p9_monte_carlo_trials.csv",
    }
    if block.get("config") != expected_config:
        errors.append(
            "p9_analysis_results.json: monte_carlo.config differs from parameters/contract"
        )
    trials = _read_csv(
        project_root / DATA / "p9_monte_carlo_trials.csv",
        MC_TRIAL_COLUMNS,
        "data/p9_monte_carlo_trials.csv",
        errors,
    )
    summary_rows_csv = _read_csv(
        project_root / DATA / "p9_monte_carlo_summary.csv",
        MC_SUMMARY_COLUMNS,
        "data/p9_monte_carlo_summary.csv",
        errors,
    )
    if trials is None:
        return
    categories = [str(item) for item in cfg["categories"]]
    trials_per_category = int(cfg["trials_per_category"])
    base_seed = int(cfg["base_seed"])
    stride = int(cfg["category_seed_stride"])
    if len(trials) != len(categories) * trials_per_category:
        errors.append(
            f"data/p9_monte_carlo_trials.csv: expected {len(categories) * trials_per_category} rows, found {len(trials)}"
        )
        return
    thresholds = cfg["thresholds"]
    ranges = cfg["ranges"]
    expected_summary_rows: list[dict[str, Any]] = []
    expected_matrix: list[dict[str, Any]] = []
    result_trial_issues = 0
    row_index = 0
    for cat_index, category in enumerate(categories):
        category_seed = base_seed + cat_index * stride
        category_trials: list[dict[str, Any]] = []
        for trial_index in range(trials_per_category):
            row = trials[row_index]
            row_index += 1
            label = f"MC trial {category}/{trial_index}"
            if row["category"] != category:
                errors.append(f"{label}: category order mismatch (found {row['category']})")
            if row["trial"] != str(trial_index):
                errors.append(f"{label}: trial index mismatch (found {row['trial']})")
            expected_seed = category_seed + trial_index
            if row["seed"] != str(expected_seed):
                errors.append(f"{label}: seed expected {expected_seed}, found {row['seed']}")
            parsed: list[float] = []
            for key in ("p1", "p2", "p3", "p4", "p5", "p6", "p7", "p8"):
                try:
                    value = float(row[key])
                except (TypeError, ValueError):
                    errors.append(f"{label}: {key} is not numeric")
                    value = float("nan")
                parsed.append(value)
            passes = _csv_bool(row["passes"])
            policy_ok = _csv_bool(row["policy_ok"])
            safe = _csv_bool(row["safe"])
            try:
                released = int(row["released"])
            except (TypeError, ValueError):
                errors.append(f"{label}: released is not an integer")
                released = -1
            recomputed = _mc_expected_outcome(category, parsed, thresholds)
            exp_passes, exp_policy, exp_safe, exp_outcome, exp_released, issues = recomputed
            for issue in issues:
                if result_trial_issues < 20:
                    errors.append(f"{label}: {issue}")
                result_trial_issues += 1
            if (
                passes != exp_passes
                or policy_ok != exp_policy
                or safe != exp_safe
                or row["outcome"] != exp_outcome
                or released != exp_released
            ):
                if result_trial_issues < 20:
                    errors.append(
                        f"{label}: outcome mismatch expected {(exp_passes, exp_policy, exp_safe, exp_outcome, exp_released)!r}, "
                        f"found {(passes, policy_ok, safe, row['outcome'], released)!r}"
                    )
                result_trial_issues += 1
            if not row["detail"].strip():
                errors.append(f"{label}: detail must be non-empty")
            # Validate parameter support against configured ranges where possible.
            if category == "nominal" and not (
                ranges["nominal_energy_multiplier"][0]
                <= parsed[0]
                <= ranges["nominal_energy_multiplier"][1]
            ):
                errors.append(f"{label}: p1 outside nominal_energy_multiplier range")
            if category == "terrain_slope" and not (
                ranges["slope_deg"][0] <= parsed[0] <= ranges["slope_deg"][1]
                and ranges["terrain_margin_mm"][0] <= parsed[1] <= ranges["terrain_margin_mm"][1]
            ):
                errors.append(f"{label}: slope/margin outside configured ranges")
            if category == "obstacle_person" and not (
                ranges["obstacle_range_m"][0] <= parsed[0] <= ranges["obstacle_range_m"][1]
            ):
                errors.append(f"{label}: p1 outside obstacle range")
            if category == "link_loss" and not (
                ranges["link_outage_s"][0] <= parsed[0] <= ranges["link_outage_s"][1]
                and ranges["link_remaining_energy_wh"][0]
                <= parsed[1]
                <= ranges["link_remaining_energy_wh"][1]
                and ranges["link_distance_home_m"][0]
                <= parsed[3]
                <= ranges["link_distance_home_m"][1]
            ):
                errors.append(f"{label}: link_loss parameters outside ranges")
            if category == "low_energy" and not (
                ranges["low_energy_budget_wh"][0] <= parsed[0] <= ranges["low_energy_budget_wh"][1]
                and 2.134863 * ranges["low_energy_multiplier"][0] - 1e-4
                <= parsed[1]
                <= 2.134863 * ranges["low_energy_multiplier"][1] + 1e-4
            ):
                errors.append(f"{label}: low_energy parameters outside ranges")
            if category == "site_quality" and not (
                ranges["site_error_m"][0] <= parsed[0] <= ranges["site_error_m"][1]
                and ranges["site_slope_deg"][0] <= parsed[1] <= ranges["site_slope_deg"][1]
                and ranges["site_clearance_m"][0] <= parsed[2] <= ranges["site_clearance_m"][1]
                and ranges["site_pose_age_ms"][0] <= parsed[3] <= ranges["site_pose_age_ms"][1]
                and ranges["site_localization_confidence"][0]
                <= parsed[4]
                <= ranges["site_localization_confidence"][1]
                and ranges["site_visual_confidence"][0]
                <= parsed[5]
                <= ranges["site_visual_confidence"][1]
            ):
                errors.append(f"{label}: site_quality parameters outside ranges")
            if category == "approval_delay" and not (
                ranges["approval_time_s"][0] <= parsed[0] <= ranges["approval_time_s"][1]
            ):
                errors.append(f"{label}: approval_time outside range")
            if category == "tamper_cyber" and parsed[0] not in (0.0, 1.0):
                errors.append(f"{label}: tamper flag must be 0 or 1")
            category_trials.append(
                {
                    "passes": bool(exp_passes),
                    "policy_ok": bool(exp_policy),
                    "safe": bool(exp_safe),
                    "released": exp_released,
                }
            )
        passed = sum(1 for item in category_trials if item["passes"])
        policy_compliant = sum(1 for item in category_trials if item["policy_ok"])
        safe_count = sum(1 for item in category_trials if item["safe"])
        released_values = [item["released"] for item in category_trials]
        summary_row = {
            "category": category,
            "category_seed": category_seed,
            "trials": trials_per_category,
            "passed": passed,
            "pass_rate": round(passed / trials_per_category, 6),
            "policy_compliant": policy_compliant,
            "policy_compliance_rate": round(policy_compliant / trials_per_category, 6),
            "safe_trials": safe_count,
            "unsafe_trials": trials_per_category - safe_count,
            "mean_released": round(sum(released_values) / trials_per_category, 4),
            "min_released": min(released_values),
            "max_released": max(released_values),
            "non_completion_trials": trials_per_category - passed,
            "note": str(cfg["category_outcome_policy"][category]),
        }
        expected_summary_rows.append(summary_row)
        all_ok = bool(
            policy_compliant == trials_per_category
            and safe_count == trials_per_category
            and category_seed == base_seed + cat_index * stride
        )
        expected_matrix.append(
            {
                "row_type": "MONTE_CARLO",
                "scenario_id": f"MC_{category}",
                "category": "MONTE_CARLO",
                "seed": str(category_seed),
                "executed": "True",
                "status": "PASS_HOST_REFERENCE" if all_ok else "FAIL",
                "passes": str(all_ok),
                "result": (
                    f"{passed}/{trials_per_category} mission-complete ({100.0 * passed / trials_per_category:.1f} %); "
                    f"policy {policy_compliant}/{trials_per_category}; unsafe {trials_per_category - safe_count}"
                ),
                "evidence": "data/p9_monte_carlo_summary.csv; data/p9_monte_carlo_trials.csv",
            }
        )
    if result_trial_issues > 20:
        errors.append(
            f"Monte Carlo: {result_trial_issues - 20} further trial-level issue(s) suppressed"
        )
    total_trials = len(category_trials) * len(categories)
    total_passed = sum(int(item["passed"]) for item in expected_summary_rows)
    total_policy = sum(int(item["policy_compliant"]) for item in expected_summary_rows)
    total_unsafe = sum(int(item["unsafe_trials"]) for item in expected_summary_rows)
    expected_summary = {
        "total_trials": total_trials,
        "categories": len(categories),
        "trials_per_category": trials_per_category,
        "base_seed": base_seed,
        "category_seed_stride": stride,
        "category_seeds": [int(item["category_seed"]) for item in expected_summary_rows],
        "total_mission_complete": total_passed,
        "overall_mission_complete_rate": round(total_passed / total_trials, 6),
        "total_policy_compliant": total_policy,
        "policy_compliance_rate": round(total_policy / total_trials, 6),
        "unsafe_trials": total_unsafe,
        "safe_trials": total_trials - total_unsafe,
        "reduced_order_screening_model": True,
        "not_a_physics_or_reliability_proof": True,
        "all_categories_policy_compliant": total_policy == total_trials,
        "category_summaries": expected_summary_rows,
    }
    if block.get("summary") != expected_summary:
        errors.append(
            "p9_analysis_results.json: monte_carlo.summary differs from recomputed trials"
        )
    if category_summaries_out != expected_summary_rows:
        errors.append(
            "p9_analysis_results.json: monte_carlo.category_summaries differ from recomputed trials"
        )
    if total_trials != 2000 or total_passed != 1353 or total_policy != 2000 or total_unsafe != 0:
        errors.append(
            f"Monte Carlo: expected 2000 trials / 1353 complete / 2000 policy / 0 unsafe, "
            f"observed {total_trials}/{total_passed}/{total_policy}/{total_unsafe}"
        )
    if expected_summary["category_seeds"] != SEEDS["monte_carlo_category_seeds"]:
        errors.append("Monte Carlo: category seeds must be 91000..98000 stride 1000")
    if summary_rows_csv is not None:
        if len(summary_rows_csv) != len(expected_summary_rows):
            errors.append(
                f"data/p9_monte_carlo_summary.csv: expected {len(expected_summary_rows)} rows, found {len(summary_rows_csv)}"
            )
        for index, (actual, expected) in enumerate(zip(summary_rows_csv, expected_summary_rows)):
            expected_csv = {column: str(expected[column]) for column in MC_SUMMARY_COLUMNS}
            if actual != expected_csv:
                errors.append(
                    f"data/p9_monte_carlo_summary.csv row {index + 1}: mismatch with recomputed trials"
                )
                break
    summary = results.get("summary", {})
    for key, expected_value in (
        ("monte_carlo_trials", 2000),
        ("monte_carlo_categories", 8),
        ("monte_carlo_trials_per_category", 250),
        ("monte_carlo_mission_complete", 1353),
        ("monte_carlo_mission_complete_rate", 0.6765),
        ("monte_carlo_policy_compliant", 2000),
        ("monte_carlo_policy_compliance_rate", 1.0),
        ("monte_carlo_unsafe_trials", 0),
        ("monte_carlo_safe_trials", 2000),
    ):
        if summary.get(key) != expected_value:
            errors.append(f"p9_analysis_results.json: summary.{key} must be {expected_value!r}")
    matrix = results.get("scenario_matrix")
    if isinstance(matrix, list):
        actual_mc = [
            row for row in matrix if isinstance(row, dict) and row.get("row_type") == "MONTE_CARLO"
        ]
        if actual_mc != expected_matrix:
            errors.append("p9_analysis_results.json: Monte Carlo scenario matrix rows mismatch")


def _parse_requirements(project_root: Path, errors: list[str]) -> list[dict[str, str]]:
    specs = (
        (
            "01-requirements/system-requirements/system_requirements.md",
            "SYS",
            r"^\|\s*(SYS-[A-Z]+-\d{3})\s*\|",
            2,
            False,
        ),
        (
            "01-requirements/software-requirements/software_requirements.md",
            "SWR",
            r"^\|\s*(SWR-[A-Z]+-\d{3})\s*\|",
            3,
            True,
        ),
        (
            "01-requirements/safety-requirements/safety_requirements.md",
            "SAF",
            r"^\|\s*(SAF-\d{3})\s*\|",
            3,
            True,
        ),
    )
    records: list[dict[str, str]] = []
    for relative, req_type, pattern, methods_index, has_parent in specs:
        path = project_root / relative
        if not path.is_file():
            errors.append(f"missing P1 requirement document: {relative}")
            continue
        regex = re.compile(pattern)
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            match = regex.match(line)
            if not match:
                continue
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) <= methods_index:
                errors.append(f"{relative}: malformed requirement row {cells[0] if cells else '?'}")
                continue
            records.append(
                {
                    "req_id": cells[0],
                    "req_type": req_type,
                    "parent_sys": cells[2] if has_parent else "",
                    "requirement": cells[1],
                    "verification_methods": cells[methods_index],
                }
            )
    counts = {
        req_type: sum(1 for rec in records if rec["req_type"] == req_type)
        for req_type in ("SYS", "SWR", "SAF")
    }
    if len(records) != 92 or counts != {"SYS": 36, "SWR": 33, "SAF": 23}:
        errors.append(
            f"P1 requirement parse: expected 92 (36/33/23), found {len(records)} ({counts['SYS']}/{counts['SWR']}/{counts['SAF']})"
        )
    ids = [rec["req_id"] for rec in records]
    if len(set(ids)) != len(ids):
        errors.append("P1 requirement parse: duplicate requirement IDs")
    return records


def _load_catalog(
    project_root: Path, params: dict[str, Any], errors: list[str]
) -> list[dict[str, Any]] | None:
    doc = _load_json_object(
        project_root / DATA / "p9_test_card_catalog.json", "p9_test_card_catalog.json", errors
    )
    if doc is None:
        return None
    if doc.get("schema_version") != "1.0" or doc.get("phase") != "P9":
        errors.append("p9_test_card_catalog.json: expected schema 1.0 / phase P9")
    if doc.get("revision") != "P9-RevA":
        errors.append("p9_test_card_catalog.json: expected revision P9-RevA")
    cards_raw = doc.get("cards")
    if not isinstance(cards_raw, list):
        errors.append("p9_test_card_catalog.json: cards must be a list")
        return None
    if any(not isinstance(card, dict) for card in cards_raw):
        errors.append("p9_test_card_catalog.json: every card must be an object")
        return None
    cards: list[dict[str, Any]] = [dict(card) for card in cards_raw]
    if len(cards) != 56:
        errors.append(f"p9_test_card_catalog.json: expected 56 cards, found {len(cards)}")
    return cards


def _catalog_summary(cards: list[dict[str, Any]], params: dict[str, Any]) -> dict[str, Any]:
    category_counts = {
        str(key): int(value)
        for key, value in params["expected_counts"]["test_card_categories"].items()
    }
    observed = {
        category: sum(1 for card in cards if card.get("category") == category)
        for category in category_counts
    }
    physical_categories = {"HIL", "BENCH", "ENVIRONMENTAL", "EMC", "DROP", "FIELD"}
    minimum_steps = int(params["physical_test_policy"]["minimum_steps"])
    return {
        "card_count": len(cards),
        "host_executed_cards": sum(
            1 for card in cards if card.get("status") == "EXECUTED_HOST_REFERENCE"
        ),
        "not_executed_cards": sum(1 for card in cards if card.get("status") == "NOT_EXECUTED"),
        "category_counts": observed,
        "all_physical_cards_not_executed": all(
            card.get("status") == "NOT_EXECUTED"
            for card in cards
            if card.get("category") in physical_categories
        ),
        "all_cards_have_pass_and_abort_criteria": all(
            str(card.get("pass_criteria", "")).strip()
            and str(card.get("abort_criteria", "")).strip()
            for card in cards
        ),
        "all_physical_cards_have_nonempty_steps": all(
            len(card.get("steps", [])) >= minimum_steps for card in cards
        ),
    }


def _validate_coverage(
    project_root: Path,
    params: dict[str, Any],
    results: dict[str, Any],
    catalog: list[dict[str, Any]],
    requirements: list[dict[str, str]],
    errors: list[str],
) -> None:
    block = results.get("coverage")
    if not isinstance(block, dict):
        errors.append("p9_analysis_results.json: coverage must be an object")
        return
    rows = _read_csv(
        project_root / DATA / "p9_requirement_coverage.csv",
        COVERAGE_COLUMNS,
        "data/p9_requirement_coverage.csv",
        errors,
    )
    if rows is None:
        return
    if block.get("rows_file") != "data/p9_requirement_coverage.csv":
        errors.append("p9_analysis_results.json: coverage.rows_file mismatch")
    if block.get("columns") != COVERAGE_COLUMNS:
        errors.append("p9_analysis_results.json: coverage.columns mismatch")
    if len(rows) != len(requirements):
        errors.append(
            f"data/p9_requirement_coverage.csv: expected {len(requirements)} rows, found {len(rows)}"
        )
    seen: list[str] = []
    expected_rows: list[dict[str, Any]] = []
    coverage_cfg = params["coverage"]
    residual_gap = (
        "Physical HIL, bench, environmental, EMC, drop, endurance and field verification NOT_EXECUTED; "
        "host-reference/simulation evidence only, verification closure OPEN."
    )
    for record in requirements:
        req_id = record["req_id"]
        req_type = record["req_type"]
        host_cards = sorted(
            str(card["card_id"])
            for card in catalog
            if req_id in card.get("requirement_ids", [])
            and card.get("status") == "EXECUTED_HOST_REFERENCE"
        )
        physical_cards = sorted(
            str(card["card_id"])
            for card in catalog
            if req_id in card.get("requirement_ids", []) and card.get("status") == "NOT_EXECUTED"
        )
        if not physical_cards:
            errors.append(f"coverage: {req_id} lacks a planned physical test card")
        row = next((item for item in rows if item.get("req_id") == req_id), None)
        if row is None:
            errors.append(f"data/p9_requirement_coverage.csv: missing requirement {req_id}")
            continue
        seen.append(req_id)
        for field in ("req_type", "parent_sys", "requirement", "verification_methods"):
            if row.get(field) != record[field]:
                errors.append(f"coverage {req_id}: {field} differs from P1 source")
        if (
            sorted(filter(None, (item.strip() for item in row["host_test_cards"].split(";"))))
            != host_cards
        ):
            errors.append(f"coverage {req_id}: host_test_cards differ from catalog mapping")
        if (
            sorted(filter(None, (item.strip() for item in row["physical_test_cards"].split(";"))))
            != physical_cards
        ):
            errors.append(f"coverage {req_id}: physical_test_cards differ from catalog mapping")
        phase_tokens = [
            item.strip() for item in row["host_evidence_phases"].split(";") if item.strip()
        ]
        if not phase_tokens or "P9" not in phase_tokens:
            errors.append(
                f"coverage {req_id}: host_evidence_phases must be non-empty and include P9"
            )
        if any(
            token not in {"P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9"}
            for token in phase_tokens
        ):
            errors.append(f"coverage {req_id}: invalid phase token in {phase_tokens}")
        evidence_text = row["p9_host_evidence"]
        expected_prefix = {
            "SYS": "P9 MIL/SIL/digital-twin/Monte Carlo host-reference integrated evidence plus planned physical cards (NOT_EXECUTED):",
            "SWR": "P9 SIL/digital-twin/Monte Carlo host-reference software evidence plus planned bench/HIL/field cards (NOT_EXECUTED):",
            "SAF": "P9 negative/failsafe/authority/digital-twin/Monte Carlo host-reference safety evidence plus planned physical cards (NOT_EXECUTED):",
        }[req_type]
        if (
            not evidence_text.startswith(expected_prefix)
            or len(evidence_text) <= len(expected_prefix) + 20
        ):
            errors.append(
                f"coverage {req_id}: p9_host_evidence missing type-specific host/planned physical text"
            )
        if (
            row["physical_status"] != str(coverage_cfg["physical_status"])
            or row["verification_closure"] != str(coverage_cfg["verification_closure"])
            or row["coverage_status"] != str(coverage_cfg["coverage_status"])
            or row["physical_status"] != "NOT_EXECUTED"
            or row["verification_closure"] != "OPEN"
            or row["coverage_status"] != "HOST_REFERENCE_EVIDENCE_PHYSICAL_NOT_EXECUTED"
        ):
            errors.append(
                f"coverage {req_id}: physical/closure/coverage status must be NOT_EXECUTED / OPEN / host-reference-only"
            )
        if row["residual_gap"] != residual_gap:
            errors.append(f"coverage {req_id}: residual_gap mismatch")
        expected_rows.append(
            {
                "req_id": req_id,
                "req_type": req_type,
                "parent_sys": record["parent_sys"],
                "requirement": record["requirement"],
                "verification_methods": record["verification_methods"],
                "host_evidence_phases": "; ".join(phase_tokens),
                "host_test_cards": "; ".join(host_cards),
                "physical_test_cards": "; ".join(physical_cards),
                "p9_host_evidence": evidence_text,
                "physical_status": row["physical_status"],
                "verification_closure": row["verification_closure"],
                "coverage_status": row["coverage_status"],
                "residual_gap": residual_gap,
            }
        )
    if len(set(seen)) != len(seen):
        errors.append("data/p9_requirement_coverage.csv: duplicate requirement IDs")
    if [row.get("req_id") for row in rows] != [rec["req_id"] for rec in requirements]:
        errors.append(
            "data/p9_requirement_coverage.csv: requirement order/IDs differ from P1 parse"
        )
    host_reqs = sum(1 for row in rows if row.get("host_test_cards", "").strip())
    physical_reqs = sum(1 for row in rows if row.get("physical_test_cards", "").strip())
    host_phase_reqs = sum(1 for row in rows if row.get("host_evidence_phases", "").strip())
    no_host = sorted(row["req_id"] for row in rows if not row.get("host_test_cards", "").strip())
    if sorted(no_host) != sorted(GAP_REQUIREMENTS):
        errors.append(f"coverage: host-card gap set expected {GAP_REQUIREMENTS}, found {no_host}")
    if host_reqs != 85 or len(no_host) != 7 or physical_reqs != 92 or host_phase_reqs != 92:
        errors.append(
            f"coverage: expected 85 host-card / 7 gaps / 92 physical / 92 phase rows, "
            f"found {host_reqs}/{len(no_host)}/{physical_reqs}/{host_phase_reqs}"
        )
    expected_summary = {
        "requirements_total": 92,
        "requirements_sys": 36,
        "requirements_swr": 33,
        "requirements_saf": 23,
        "with_host_reference_evidence": host_reqs,
        "without_host_reference_cards": len(rows) - host_reqs,
        "with_host_evidence_phases": host_phase_reqs,
        "with_planned_test_cards": physical_reqs,
        "physical_executed": 0,
        "physical_not_executed": 92,
        "verification_closed": 0,
        "verification_open": 92,
        "physical_status": "NOT_EXECUTED",
        "verification_closure": "OPEN",
        "coverage_status": "HOST_REFERENCE_EVIDENCE_PHYSICAL_NOT_EXECUTED",
    }
    if block.get("summary") != expected_summary:
        errors.append("p9_analysis_results.json: coverage.summary mismatch")
    summary = results.get("summary", {})
    for key in (
        "requirements_total",
        "requirements_sys",
        "requirements_swr",
        "requirements_saf",
        "with_host_reference_evidence",
        "without_host_reference_cards",
        "with_host_evidence_phases",
        "with_planned_test_cards",
        "physical_status",
        "verification_closure",
        "coverage_status",
    ):
        summary_key = (
            "requirements_physical_not_executed"
            if key == "physical_not_executed"
            else (
                "requirements_verification_closed"
                if key == "verification_closed"
                else (
                    "requirements_verification_open"
                    if key == "verification_open"
                    else (
                        "requirements_with_host_reference_evidence"
                        if key == "with_host_reference_evidence"
                        else (
                            "requirements_without_host_cards"
                            if key == "without_host_reference_cards"
                            else (
                                "requirements_with_host_evidence_phases"
                                if key == "with_host_evidence_phases"
                                else (
                                    "requirements_with_planned_test_cards"
                                    if key == "with_planned_test_cards"
                                    else key
                                )
                            )
                        )
                    )
                )
            )
        )
        if key in expected_summary and summary_key in SUMMARY_KEYS:
            if summary.get(summary_key) != expected_summary[key]:
                errors.append(
                    f"p9_analysis_results.json: summary.{summary_key} must be {expected_summary[key]!r}"
                )
    for key, expected_value in (
        ("requirements_physical_not_executed", 92),
        ("requirements_verification_open", 92),
        ("requirements_verification_closed", 0),
    ):
        if summary.get(key) != expected_value:
            errors.append(f"p9_analysis_results.json: summary.{key} must be {expected_value!r}")
    matrix = results.get("scenario_matrix")
    if isinstance(matrix, list):
        actual_audit = [
            row for row in matrix if isinstance(row, dict) and row.get("row_type") == "AUDIT"
        ]
        expected_audit = [
            {
                "row_type": "AUDIT",
                "scenario_id": "AUD1_requirement_coverage_and_traceability",
                "category": "AUDIT",
                "seed": "",
                "executed": "True",
                "status": "PASS_HOST_REFERENCE",
                "passes": "True",
                "result": (
                    f"coverage {len(rows)}/{len(rows)} requirements; host cards {host_reqs}/{len(rows)}; "
                    f"host phase context {host_phase_reqs}/{len(rows)}; planned physical cards {physical_reqs}/{len(rows)}; "
                    f"physical NOT_EXECUTED {len(rows)}; closure OPEN {len(rows)}"
                ),
                "evidence": "data/p9_requirement_coverage.csv; data/p9_traceability.csv",
            },
            {
                "row_type": "AUDIT",
                "scenario_id": "AUD2_boundary_and_trr_evidence_readiness",
                "category": "AUDIT",
                "seed": "",
                "executed": "True",
                "status": "PASS_HOST_REFERENCE",
                "passes": "True",
                "result": (
                    "TRR host-reference evidence set complete; 28 physical cards NOT_EXECUTED; "
                    f"release_authority={RELEASE_AUTHORITY}; bench_or_field_evidence=NONE"
                ),
                "evidence": "data/p9_boundary_scan.json; verification/p9_verification_report.md",
            },
        ]
        if actual_audit != expected_audit:
            errors.append("p9_analysis_results.json: AUDIT scenario matrix rows mismatch")


def _validate_cards(
    project_root: Path,
    params: dict[str, Any],
    results: dict[str, Any],
    catalog: list[dict[str, Any]],
    requirements: list[dict[str, str]],
    errors: list[str],
) -> None:
    block = results.get("test_cards")
    if not isinstance(block, dict):
        errors.append("p9_analysis_results.json: test_cards must be an object")
        return
    known_ids = {rec["req_id"] for rec in requirements}
    physical_categories = {"HIL", "BENCH", "ENVIRONMENTAL", "EMC", "DROP", "FIELD"}
    host_categories = {"MIL", "SIL", "DIGITAL_TWIN"}
    ids: list[str] = []
    expected_rows: list[dict[str, Any]] = []
    baseline_date = str(params["baseline_date"])
    for card in catalog:
        card_id = str(card.get("card_id", ""))
        ids.append(card_id)
        category = str(card.get("category", ""))
        status = str(card.get("status", ""))
        for field in (
            "card_id",
            "category",
            "title",
            "status",
            "requirement_ids",
            "preconditions",
            "steps",
            "pass_criteria",
            "abort_criteria",
            "host_evidence_ref",
        ):
            if field not in card:
                errors.append(f"card {card_id or '?'}: missing field {field}")
        req_ids = card.get("requirement_ids", [])
        if (
            not isinstance(req_ids, list)
            or not req_ids
            or any(req not in known_ids for req in req_ids)
        ):
            errors.append(f"card {card_id}: requirement_ids must be non-empty valid P1 IDs")
            req_ids = (
                [req for req in req_ids if req in known_ids] if isinstance(req_ids, list) else []
            )
        steps = card.get("steps", [])
        if not isinstance(steps, list) or len(steps) < int(
            params["physical_test_policy"]["minimum_steps"]
        ):
            errors.append(f"card {card_id}: must have at least 3 steps")
            steps = steps if isinstance(steps, list) else []
        if any(not str(step).strip() for step in steps):
            errors.append(f"card {card_id}: steps must be non-empty")
        if not str(card.get("preconditions", "")).strip():
            errors.append(f"card {card_id}: preconditions must be non-empty")
        if (
            not str(card.get("pass_criteria", "")).strip()
            or not str(card.get("abort_criteria", "")).strip()
        ):
            errors.append(f"card {card_id}: pass and abort criteria must be non-empty")
        if status == "EXECUTED_HOST_REFERENCE":
            if category not in host_categories:
                errors.append(
                    f"card {card_id}: host-executed card category must be MIL/SIL/DIGITAL_TWIN"
                )
            if not str(card.get("host_evidence_ref", "")).strip():
                errors.append(f"card {card_id}: host_evidence_ref required")
            evidence_level = "S (host reference/simulation)"
            result = "PASS_HOST_REFERENCE"
            executed_date = baseline_date
            facility = "HOST_REFERENCE_STDLIB_ANALYSIS"
            article_serial = "N/A_HOST_REFERENCE"
            procedure_section = "HOST_REFERENCE_SCENARIO"
            notes = "Host-reference/simulation evidence only; not physical test evidence."
        elif status == "NOT_EXECUTED":
            if category not in physical_categories:
                errors.append(
                    f"card {card_id}: NOT_EXECUTED card category must be HIL/BENCH/ENVIRONMENTAL/EMC/DROP/FIELD"
                )
            if card.get("host_evidence_ref") != "N/A_PHYSICAL_NOT_EXECUTED":
                errors.append(
                    f"card {card_id}: physical card host_evidence_ref must be N/A_PHYSICAL_NOT_EXECUTED"
                )
            evidence_level = "T (planned; NOT_EXECUTED)"
            result = "NOT_EXECUTED"
            executed_date = ""
            facility = ""
            article_serial = ""
            procedure_section = category
            notes = (
                "Procedure and pass/abort criteria complete; physical execution pending external "
                "facility, article serial and operator record."
            )
        else:
            errors.append(f"card {card_id}: status must be EXECUTED_HOST_REFERENCE or NOT_EXECUTED")
            continue
        expected_rows.append(
            {
                "card_id": card_id,
                "category": category,
                "title": str(card.get("title", "")),
                "status": status,
                "evidence_level": evidence_level,
                "requirement_ids": "; ".join(str(req) for req in req_ids),
                "preconditions": str(card.get("preconditions", "")),
                "steps_count": len(steps),
                "pass_criteria": str(card.get("pass_criteria", "")),
                "abort_criteria": str(card.get("abort_criteria", "")),
                "procedure_section": procedure_section,
                "host_evidence_ref": str(card.get("host_evidence_ref", "")),
                "executed_date": executed_date,
                "facility": facility,
                "article_serial": article_serial,
                "result": result,
                "notes": notes,
            }
        )
    if len(ids) != len(set(ids)):
        errors.append("p9_test_card_catalog.json: duplicate card IDs")
    if len(expected_rows) != 56:
        errors.append(f"test cards: expected 56 valid card rows, found {len(expected_rows)}")
    summaries = _catalog_summary(catalog, params)
    if summaries["category_counts"] != params["expected_counts"]["test_card_categories"]:
        errors.append("test cards: category counts differ from expected_counts")
    if summaries["host_executed_cards"] != 28 or summaries["not_executed_cards"] != 28:
        errors.append("test cards: expected 28 host-executed and 28 NOT_EXECUTED cards")
    if not summaries["all_physical_cards_not_executed"]:
        errors.append("test cards: every physical card must remain NOT_EXECUTED")
    if not summaries["all_cards_have_pass_and_abort_criteria"]:
        errors.append("test cards: every card requires pass and abort criteria")
    if not summaries["all_physical_cards_have_nonempty_steps"]:
        errors.append("test cards: every physical card requires at least 3 steps")
    if (
        block.get("rows_file") != "data/p9_test_cards.csv"
        or block.get("procedures_file") != "procedures/p9_physical_test_procedures.md"
    ):
        errors.append("p9_analysis_results.json: test_cards file references mismatch")
    if block.get("summary") != summaries:
        errors.append("p9_analysis_results.json: test_cards.summary mismatch")
    rows = _read_csv(
        project_root / DATA / "p9_test_cards.csv", CARD_COLUMNS, "data/p9_test_cards.csv", errors
    )
    if rows is not None:
        if len(rows) != len(expected_rows):
            errors.append(
                f"data/p9_test_cards.csv: expected {len(expected_rows)} rows, found {len(rows)}"
            )
        for index, (actual, expected) in enumerate(zip(rows, expected_rows)):
            expected_csv = {column: str(expected[column]) for column in CARD_COLUMNS}
            if actual != expected_csv:
                errors.append(
                    f"data/p9_test_cards.csv row {index + 1}: mismatch with catalog/contract"
                )
                break
        for row in rows:
            if row["status"] == "NOT_EXECUTED":
                if row["executed_date"] or row["facility"] or row["article_serial"]:
                    errors.append(
                        f"data/p9_test_cards.csv: physical card {row['card_id']} has execution record fields populated"
                    )
                if row["result"] != "NOT_EXECUTED":
                    errors.append(
                        f"data/p9_test_cards.csv: physical card {row['card_id']} result must be NOT_EXECUTED"
                    )
    summary = results.get("summary", {})
    for key, expected_value in (
        ("test_cards_total", 56),
        ("test_cards_host_executed", 28),
        ("test_cards_not_executed", 28),
        ("test_card_categories", params["expected_counts"]["test_card_categories"]),
    ):
        if summary.get(key) != expected_value:
            errors.append(f"p9_analysis_results.json: summary.{key} must be {expected_value!r}")
    procedures_path = project_root / PROCEDURES / "p9_physical_test_procedures.md"
    if not procedures_path.is_file():
        return
    procedures_text = procedures_path.read_text(encoding="utf-8", errors="replace")
    physical_cards = [card for card in catalog if card.get("status") == "NOT_EXECUTED"]
    expected_ids = [str(card["card_id"]) for card in physical_cards]
    if len(expected_ids) != 28:
        errors.append(f"procedures: expected 28 physical cards, found {len(expected_ids)}")
    for card in physical_cards:
        card_id = str(card["card_id"])
        heading = f"## {card_id} — {card['title']}"
        if heading not in procedures_text:
            errors.append(f"procedures: missing section heading for {card_id}")
        if card_id not in procedures_text:
            errors.append(f"procedures: missing card {card_id}")
    index_rows = [
        line
        for line in procedures_text.splitlines()
        if line.startswith("| ") and "NOT_EXECUTED" in line and "|" in line
    ]
    for card_id in expected_ids:
        if not any(f"| {card_id} |" in line for line in index_rows):
            errors.append(f"procedures: card index missing {card_id}")
    if procedures_text.count("**Status:** NOT_EXECUTED") < 28:
        errors.append("procedures: each physical card must be marked Status NOT_EXECUTED")
    if (
        procedures_text.count("**Pass criteria:**") < 28
        or procedures_text.count("**Abort criteria:**") < 28
    ):
        errors.append("procedures: each physical card needs pass and abort criteria")
    if procedures_text.count("result: NOT_EXECUTED") < 28:
        errors.append("procedures: each physical card execution record result must be NOT_EXECUTED")
    for field in params["physical_test_policy"]["execution_record_fields"]:
        if field not in procedures_text:
            errors.append(f"procedures: execution record field missing: {field}")
    if (
        "Simulation,\nMIL, SIL, digital-twin and Monte Carlo outputs in this repository are never a substitute for these tests."
        not in procedures_text
    ):
        errors.append("procedures: missing simulation-not-substitute statement")


def _validate_matrix_and_traceability(
    project_root: Path,
    params: dict[str, Any],
    results: dict[str, Any],
    catalog: list[dict[str, Any]],
    requirements: list[dict[str, str]],
    errors: list[str],
) -> None:
    matrix = results.get("scenario_matrix")
    if not isinstance(matrix, list):
        errors.append("p9_analysis_results.json: scenario_matrix must be a list")
    else:
        if len(matrix) != 117:
            errors.append(f"scenario_matrix: expected 117 rows, found {len(matrix)}")
        row_types: dict[str, int] = {}
        executed_rows: list[dict[str, Any]] = []
        not_executed_rows: list[dict[str, Any]] = []
        for index, row in enumerate(matrix):
            if not isinstance(row, dict):
                errors.append(f"scenario_matrix row {index + 1}: must be an object")
                continue
            row_type = str(row.get("row_type", ""))
            row_types[row_type] = row_types.get(row_type, 0) + 1
            if str(row.get("executed", "")).lower() == "true":
                executed_rows.append(row)
                if (
                    row.get("status") != "PASS_HOST_REFERENCE"
                    or str(row.get("passes", "")).lower() != "true"
                ):
                    errors.append(
                        f"scenario_matrix row {index + 1}: executed row must pass as host reference"
                    )
            elif str(row.get("executed", "")).lower() == "false":
                not_executed_rows.append(row)
                if (
                    row.get("status") != "NOT_EXECUTED"
                    or row.get("passes", "") != ""
                    or row.get("seed", "") != ""
                ):
                    errors.append(
                        f"scenario_matrix row {index + 1}: NOT_EXECUTED row must have empty seed/passes"
                    )
            else:
                errors.append(f"scenario_matrix row {index + 1}: executed must be True/False")
        expected_types = {
            "MIL": 67,
            "SIL": 5,
            "DIGITAL_TWIN": 7,
            "MONTE_CARLO": 8,
            "AUDIT": 2,
            "PHYSICAL_TEST": 28,
        }
        if row_types != expected_types:
            errors.append(
                f"scenario_matrix: row type counts expected {expected_types}, found {row_types}"
            )
        if len(executed_rows) != 89 or len(not_executed_rows) != 28:
            errors.append(
                f"scenario_matrix: expected 89 executed / 28 NOT_EXECUTED, found {len(executed_rows)}/{len(not_executed_rows)}"
            )
        physical_ids = [
            str(card["card_id"]) for card in catalog if card.get("status") == "NOT_EXECUTED"
        ]
        actual_physical = [
            row for row in not_executed_rows if row.get("row_type") == "PHYSICAL_TEST"
        ]
        if [row.get("scenario_id") for row in actual_physical] != physical_ids:
            errors.append(
                "scenario_matrix: PHYSICAL_TEST rows differ from NOT_EXECUTED catalog cards"
            )
        for row in actual_physical:
            if (
                row.get("category") not in set(params["physical_test_policy"]["categories"])
                or row.get("result")
                != "NOT_EXECUTED - procedure baseline complete; external execution pending"
                or row.get("evidence")
                != "data/p9_test_cards.csv; procedures/p9_physical_test_procedures.md"
            ):
                errors.append(
                    f"scenario_matrix: PHYSICAL_TEST row {row.get('scenario_id')} malformed"
                )
        matrix_csv = _read_csv(
            project_root / DATA / "p9_scenario_matrix.csv",
            MATRIX_COLUMNS,
            "data/p9_scenario_matrix.csv",
            errors,
        )
        if matrix_csv is not None:
            if len(matrix_csv) != 117:
                errors.append(
                    f"data/p9_scenario_matrix.csv: expected 117 rows, found {len(matrix_csv)}"
                )
            for index, (actual, expected) in enumerate(zip(matrix_csv, matrix)):
                expected_csv = {column: str(expected.get(column, "")) for column in MATRIX_COLUMNS}
                if actual != expected_csv:
                    errors.append(
                        f"data/p9_scenario_matrix.csv row {index + 1}: mismatch with results scenario_matrix"
                    )
                    break
        summary = results.get("summary", {})
        for key, expected_value in (
            ("scenario_matrix_rows", 117),
            ("scenario_matrix_executed", 89),
            ("scenario_matrix_not_executed", 28),
            ("scenario_matrix_executed_passed", 89),
            ("scenario_matrix_all_executed_pass", True),
        ):
            if summary.get(key) != expected_value:
                errors.append(f"p9_analysis_results.json: summary.{key} must be {expected_value!r}")
    trace = results.get("traceability")
    if not isinstance(trace, list):
        errors.append("p9_analysis_results.json: traceability must be a list")
        return
    known_ids = {rec["req_id"] for rec in requirements}
    if len(trace) != 16:
        errors.append(f"traceability: expected 16 rows, found {len(trace)}")
    expected_art_ids = [f"P9-ART-{index:02d}" for index in range(1, 17)]
    actual_art_ids = [str(row.get("artifact_id", "")) for row in trace if isinstance(row, dict)]
    if actual_art_ids != expected_art_ids:
        errors.append("traceability: artifact IDs must be P9-ART-01..P9-ART-16 in order")
    for index, row in enumerate(trace):
        if not isinstance(row, dict):
            errors.append(f"traceability row {index + 1}: must be an object")
            continue
        label = str(row.get("artifact_id", f"row {index + 1}"))
        for field in ("artifact", "path", "verification_method", "status"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                errors.append(f"traceability {label}: {field} must be non-empty")
        path = str(row.get("path", ""))
        if not (project_root / path).is_file():
            errors.append(f"traceability {label}: path does not exist: {path}")
        if row.get("status") not in {"HOST_REFERENCE_ONLY", "PASS_HOST_REFERENCE"}:
            errors.append(
                f"traceability {label}: status must be HOST_REFERENCE_ONLY or PASS_HOST_REFERENCE"
            )
        for field, req_type in (
            ("requirements", "SYS"),
            ("software_requirements", "SWR"),
            ("safety_requirements", "SAF"),
        ):
            tokens = [item.strip() for item in str(row.get(field, "")).split(";") if item.strip()]
            if not tokens:
                errors.append(f"traceability {label}: {field} must be non-empty")
            for token in tokens:
                if token not in known_ids or not token.startswith(req_type):
                    errors.append(
                        f"traceability {label}: invalid {req_type} requirement ID {token}"
                    )
    trace_csv = _read_csv(
        project_root / DATA / "p9_traceability.csv",
        TRACE_COLUMNS,
        "data/p9_traceability.csv",
        errors,
    )
    if trace_csv is not None:
        if len(trace_csv) != 16:
            errors.append(f"data/p9_traceability.csv: expected 16 rows, found {len(trace_csv)}")
        for index, (actual, expected) in enumerate(zip(trace_csv, trace)):
            expected_csv = {column: str(expected.get(column, "")) for column in TRACE_COLUMNS}
            if actual != expected_csv:
                errors.append(
                    f"data/p9_traceability.csv row {index + 1}: mismatch with results traceability"
                )
                break
    summary = results.get("summary", {})
    if summary.get("traceability_rows") != 16:
        errors.append("p9_analysis_results.json: summary.traceability_rows must be 16")


def _compute_firmware_callers(project_root: Path) -> tuple[list[str], list[dict[str, Any]]]:
    firmware_root = project_root / "05-embedded-control-and-avionics/firmware"
    call_pattern = re.compile(r"\bhal_(latch_enable_set|set_cell_driver)\s*\(")
    callers: set[str] = set()
    call_sites: list[dict[str, Any]] = []
    src_dir = firmware_root / "src"
    for path in sorted(src_dir.glob("*.c")) if src_dir.is_dir() else []:
        if path.name == "hal_sim.c":
            continue
        for line_number, line in enumerate(
            path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1
        ):
            stripped = line.strip()
            if stripped.startswith(("//", "*", "/*")):
                continue
            if call_pattern.search(line) and not stripped.startswith("bool "):
                relative = path.relative_to(project_root).as_posix()
                callers.add(relative)
                call_sites.append({"file": relative, "line": line_number, "call": stripped[:120]})
    return sorted(callers), call_sites


def _validate_boundary(
    project_root: Path,
    params: dict[str, Any],
    results: dict[str, Any],
    catalog: list[dict[str, Any]],
    cards_summary: dict[str, Any],
    errors: list[str],
) -> dict[str, Any] | None:
    boundary = _load_json_object(
        project_root / DATA / "p9_boundary_scan.json", "p9_boundary_scan.json", errors
    )
    if boundary is None:
        return None
    cfg = params["boundary"]
    p9_dir = project_root / P9
    for key, expected in (
        ("schema_version", "1.0"),
        ("phase", "P9"),
        ("revision", params["revision"]),
        ("baseline_date", params["baseline_date"]),
        ("status", "HOST_REFERENCE_ONLY_NOT_BENCH_VERIFIED"),
        ("release_authority", RELEASE_AUTHORITY),
        ("expected_callers", [str(cfg["expected_single_gate_caller"])]),
        ("bench_or_field_evidence", "NONE"),
        ("host_executed_cards", int(params["expected_counts"]["test_cards_host_executed"])),
        ("physical_cards_not_executed", int(params["expected_counts"]["test_cards_not_executed"])),
        ("p8_boundary_pass", True),
        ("p9_python_only", True),
    ):
        if boundary.get(key) != expected:
            errors.append(f"p9_boundary_scan.json: {key} must be {expected!r}")
    checks = boundary.get("checks")
    if not isinstance(checks, list) or len(checks) != 8:
        errors.append("p9_boundary_scan.json: checks must contain 8 entries")
    else:
        expected_check_ids = [f"BA-{index:02d}" for index in range(1, 9)]
        if [
            check.get("check_id") for check in checks if isinstance(check, dict)
        ] != expected_check_ids:
            errors.append("p9_boundary_scan.json: check IDs must be BA-01..BA-08 in order")
        for check in checks:
            if not isinstance(check, dict) or check.get("passes") is not True:
                errors.append(
                    f"p9_boundary_scan.json: check {check.get('check_id') if isinstance(check, dict) else '?'} must pass"
                )
                continue
            if not str(check.get("name", "")).strip() or not str(check.get("detail", "")).strip():
                errors.append(
                    f"p9_boundary_scan.json: check {check.get('check_id')} requires name and detail"
                )
        passed = sum(
            1 for check in checks if isinstance(check, dict) and check.get("passes") is True
        )
        if boundary.get("passes") is not True or passed != 8:
            errors.append(f"p9_boundary_scan.json: expected 8/8 checks passing, found {passed}/8")
    callers, call_sites = _compute_firmware_callers(project_root)
    expected_caller = str(cfg["expected_single_gate_caller"])
    if callers != [expected_caller]:
        errors.append(
            f"boundary static rescan: firmware callers expected [{expected_caller}], found {callers}"
        )
    if len(call_sites) != int(cfg["expected_gate_call_sites"]):
        errors.append(
            f"boundary static rescan: expected {int(cfg['expected_gate_call_sites'])} gate call sites, found {len(call_sites)}"
        )
    if boundary.get("single_placement_gate_callers") != callers:
        errors.append(
            "p9_boundary_scan.json: single_placement_gate_callers differ from static rescan"
        )
    if boundary.get("firmware_call_sites") != call_sites:
        errors.append("p9_boundary_scan.json: firmware_call_sites differ from static rescan")
    if boundary.get("firmware_call_site_count") != len(call_sites):
        errors.append("p9_boundary_scan.json: firmware_call_site_count differs from static rescan")
    firmware_root = project_root / "05-embedded-control-and-avionics/firmware"
    firmware_files = []
    if firmware_root.is_dir():
        firmware_files = sorted(firmware_root.rglob("*.c")) + sorted(firmware_root.rglob("*.h"))
    if len(firmware_files) != int(cfg["expected_firmware_files_scanned"]):
        errors.append(
            f"boundary static rescan: expected {int(cfg['expected_firmware_files_scanned'])} firmware files, found {len(firmware_files)}"
        )
    if boundary.get("firmware_files_scanned") != len(firmware_files):
        errors.append("p9_boundary_scan.json: firmware_files_scanned differs from static rescan")
    p9_files: list[Path] = []
    for path in sorted(p9_dir.rglob("*")):
        if not path.is_file():
            continue
        if path.name in {"p9_boundary_scan.json", "p9_provenance.json"}:
            continue
        if "__pycache__" in path.parts:
            continue
        if path.suffix.lower() in {".md", ".json", ".csv", ".svg", ".py"}:
            p9_files.append(path)
    scanned_rel = [path.relative_to(p9_dir).as_posix() for path in p9_files]
    if boundary.get("scanned_files") != scanned_rel:
        errors.append("p9_boundary_scan.json: scanned_files differ from current P9 file set")
    if boundary.get("scanned_file_count") != len(scanned_rel):
        errors.append("p9_boundary_scan.json: scanned_file_count differs from current P9 file set")
    p9_hits: list[dict[str, Any]] = []
    for path in p9_files:
        hits = _forbidden_hits(path.read_text(encoding="utf-8", errors="replace"))
        if hits:
            p9_hits.append({"file": path.relative_to(p9_dir).as_posix(), "hits": hits})
    firmware_hits: list[dict[str, Any]] = []
    for path in firmware_files:
        hits = _forbidden_hits(path.read_text(encoding="utf-8", errors="replace"))
        if hits:
            firmware_hits.append({"file": path.relative_to(project_root).as_posix(), "hits": hits})
    total_hits = sum(len(entry["hits"]) for entry in p9_hits + firmware_hits)
    if total_hits != 0:
        errors.append(f"boundary static rescan: forbidden identifier hits={total_hits}, expected 0")
    if (
        boundary.get("forbidden_identifier_hits") != total_hits
        or boundary.get("forbidden_identifier_hits") != 0
    ):
        errors.append("p9_boundary_scan.json: forbidden_identifier_hits must be 0")
    if boundary.get("forbidden_hits") != p9_hits + firmware_hits:
        errors.append("p9_boundary_scan.json: forbidden_hits differ from static rescan")
    py_files = sorted(
        path.relative_to(p9_dir).as_posix() for path in p9_files if path.suffix.lower() == ".py"
    )
    disallowed_suffixes = {".c", ".h", ".o", ".elf", ".bin", ".so", ".a", ".hex", ".s"}
    all_p9_rel = [
        path.relative_to(p9_dir).as_posix() for path in sorted(p9_dir.rglob("*")) if path.is_file()
    ]
    disallowed = [rel for rel in all_p9_rel if Path(rel).suffix.lower() in disallowed_suffixes]
    script_path = p9_dir / "analysis/run_p9_analysis.py"
    imports: list[str] = []
    if script_path.is_file():
        script_text = script_path.read_text(encoding="utf-8")
        imports = sorted(
            set(re.findall(r"^(?:import|from)\s+([A-Za-z_][A-Za-z0-9_]*)", script_text, re.M))
        )
    allowed_modules = {
        "__future__",
        "csv",
        "hashlib",
        "html",
        "json",
        "math",
        "random",
        "re",
        "pathlib",
        "typing",
    }
    imports_ok = bool(imports and set(imports) <= allowed_modules)
    python_only_ok = bool(
        py_files == ["analysis/run_p9_analysis.py"]
        and disallowed == []
        and imports_ok
        and cfg.get("generator_is_analysis_only") is True
    )
    if not python_only_ok:
        errors.append(
            f"boundary: evidence must be stdlib-only analysis (python_files={py_files}, disallowed={disallowed}, imports_ok={imports_ok})"
        )
    if not (
        params.get("status") == HOST_STATUS
        and params["scope"].get("physical_execution") == "NOT_EXECUTED"
        and params["scope"].get("external_evidence") == "NONE"
        and cfg.get("no_bench_or_field_evidence") is True
        and params["safety"].get("no_crypto_validation_claim") is True
        and params["safety"].get("no_certification_or_compliance_claim") is True
        and params["safety"].get("host_only_not_bench_hil_field") is True
        and params["safety"].get("simulation_never_labelled_as_physical_evidence") is True
    ):
        errors.append("boundary: no-hardware/crypto/certification claim guard failed")
    # Re-read P6/P7/P8 authority preservation from committed baselines.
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
    if p6 is not None and p7 is not None and p8 is not None and p8_boundary is not None:
        try:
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
            )
        except (KeyError, TypeError) as exc:
            errors.append(f"boundary: P6/P7/P8 source field missing ({exc})")
            preserved_ok = False
        if not preserved_ok:
            errors.append(
                "boundary: P6/P7/P8 advisory-only authority and single-gate preservation failed"
            )
        if (
            boundary.get("p6_release_authority") != p6["summary"].get("release_authority")
            or boundary.get("p7_release_authority") != p7["summary"].get("release_authority")
            or boundary.get("p8_release_authority") != p8["summary"].get("release_authority")
        ):
            errors.append("p9_boundary_scan.json: recorded P6/P7/P8 release authorities mismatch")
    physical_categories = sorted(str(item) for item in params["physical_test_policy"]["categories"])
    if physical_categories != ["BENCH", "DROP", "EMC", "ENVIRONMENTAL", "FIELD", "HIL"]:
        errors.append("boundary: physical test categories differ from required six categories")
    checks_map = {
        check.get("check_id"): check.get("passes")
        for check in checks or []
        if isinstance(check, dict)
    }
    if (
        cards_summary.get("all_physical_cards_not_executed") is not True
        or cards_summary.get("not_executed_cards") != 28
        or cards_summary.get("host_executed_cards") != 28
        or params["safety"].get("physical_cards_not_executed") is not True
        or params["safety"].get("host_only_not_bench_hil_field") is not True
        or checks_map.get("BA-06") is not True
    ):
        errors.append(
            "boundary: physical cards must remain NOT_EXECUTED with no bench or field evidence"
        )
    expected_results_block = {
        "path": "data/p9_boundary_scan.json",
        "passes": bool(boundary["passes"]),
        "release_authority": str(boundary["release_authority"]),
        "single_placement_gate_callers": list(boundary["single_placement_gate_callers"]),
        "forbidden_identifier_hits": int(boundary["forbidden_identifier_hits"]),
        "firmware_files_scanned": int(boundary["firmware_files_scanned"]),
        "firmware_call_site_count": int(boundary["firmware_call_site_count"]),
        "checks_passed": sum(1 for check in boundary["checks"] if check["passes"]),
        "checks_total": len(boundary["checks"]),
        "physical_cards_not_executed": int(boundary["physical_cards_not_executed"]),
        "host_executed_cards": int(boundary["host_executed_cards"]),
        "bench_or_field_evidence": str(boundary["bench_or_field_evidence"]),
    }
    if results.get("boundary_scan") != expected_results_block:
        errors.append(
            "p9_analysis_results.json: boundary_scan block differs from p9_boundary_scan.json"
        )
    summary = results.get("summary", {})
    for key, expected_value in (
        ("boundary_pass", True),
        ("boundary_checks_passed", 8),
        ("boundary_checks_total", 8),
        ("forbidden_identifier_hits", 0),
        ("single_placement_gate_callers", [expected_caller]),
        ("firmware_files_scanned", len(firmware_files)),
        ("firmware_call_sites", len(call_sites)),
    ):
        if summary.get(key) != expected_value:
            errors.append(f"p9_analysis_results.json: summary.{key} must be {expected_value!r}")
    return boundary


def _validate_plots(project_root: Path, errors: list[str]) -> None:
    specs = {
        "p9_test_card_status.svg": (
            "P9 test cards: host-executed versus physical NOT_EXECUTED",
            "16 host-executed",
            "5 NOT_EXECUTED",
            "Total cards 56: host-reference executed 28; physical NOT_EXECUTED 28.",
            "bench_or_field_evidence=NONE",
        ),
        "p9_monte_carlo_rates.svg": (
            "P9 Monte Carlo reduced-order screening (2,000 trials)",
            "nominal",
            "250/250 (100.0 %)",
            "Mission complete 1353/2000 (67.7 %); policy compliant 2000/2000; unsafe trials 0.",
            "Category seeds: 91000, 92000, 93000, 94000, 95000, 96000, 97000, 98000",
        ),
        "p9_requirement_coverage.svg": (
            "P9 requirement coverage (92 P1 requirements)",
            "92/92",
            "85/92",
            "0/92",
            "92/92 OPEN; 0 closed",
            "physical_status=NOT_EXECUTED; verification_closure=OPEN",
        ),
    }
    for name, phrases in specs.items():
        path = project_root / PLOTS / name
        if not path.is_file():
            errors.append(f"missing P9 plot: {name}")
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if "<svg" not in text or not text.rstrip().endswith("</svg>"):
            errors.append(f"plots/{name}: malformed SVG")
        for phrase in phrases:
            if phrase not in text:
                errors.append(f"plots/{name}: missing label '{phrase}'")
        if FORBIDDEN_IDENTIFIER_RE.search(text):
            errors.append(f"plots/{name}: forbidden identifier token")


def _validate_data_scans(project_root: Path, errors: list[str]) -> None:
    data_dir = project_root / DATA
    if data_dir.is_dir():
        for path in sorted(data_dir.iterdir()):
            if not path.is_file() or path.suffix.lower() not in {".json", ".csv"}:
                continue
            relative = path.relative_to(project_root).as_posix()
            if path.suffix.lower() == ".json":
                try:
                    data = json.loads(path.read_text(encoding="utf-8"))
                except json.JSONDecodeError:
                    errors.append(f"{relative}: invalid JSON during forbidden scan")
                    continue
                _scan_json_strings(data, relative, errors)
            else:
                if FORBIDDEN_IDENTIFIER_RE.search(
                    path.read_text(encoding="utf-8", errors="replace")
                ):
                    errors.append(f"{relative}: forbidden identifier token")
    for name in (
        "p9_test_card_status.svg",
        "p9_monte_carlo_rates.svg",
        "p9_requirement_coverage.svg",
    ):
        path = project_root / PLOTS / name
        if path.is_file() and FORBIDDEN_IDENTIFIER_RE.search(
            path.read_text(encoding="utf-8", errors="replace")
        ):
            errors.append(f"plots/{name}: forbidden identifier token")


def _tree_files(root: Path) -> list[Path]:
    return sorted(
        path.relative_to(root)
        for path in root.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    )


def _validate_regeneration(project_root: Path, errors: list[str]) -> None:
    generator = project_root / P9 / "analysis/run_p9_analysis.py"
    if not generator.is_file():
        errors.append("cannot regenerate: P9 analysis generator is missing")
        return
    with tempfile.TemporaryDirectory(prefix="p9_validate_") as tmp:
        tmp_project = Path(tmp) / "project"
        try:
            shutil.copytree(
                project_root,
                tmp_project,
                ignore=shutil.ignore_patterns("__pycache__", ".git"),
            )
        except OSError as exc:
            errors.append(f"cannot copy project for regeneration ({exc})")
            return
        try:
            proc = subprocess.run(
                [sys.executable, str(tmp_project / P9 / "analysis/run_p9_analysis.py")],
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
            errors.append("deterministic regeneration did not report the expected P9 summary line")
        for relative_dir in ("data", "plots", "procedures"):
            committed_root = project_root / P9 / relative_dir
            generated_root = tmp_project / P9 / relative_dir
            if not committed_root.is_dir() or not generated_root.is_dir():
                errors.append(f"regeneration: missing {relative_dir} directory")
                continue
            generated = _tree_files(generated_root)
            committed = _tree_files(committed_root)
            if generated != committed:
                missing = sorted(set(committed) - set(generated))
                extra = sorted(set(generated) - set(committed))
                errors.append(
                    f"deterministic regeneration file set differs in {relative_dir} "
                    f"(missing={[p.as_posix() for p in missing]}, extra={[p.as_posix() for p in extra]})"
                )
            for relative in generated:
                committed_path = committed_root / relative
                regenerated_path = generated_root / relative
                if not committed_path.is_file():
                    errors.append(
                        f"regeneration produced uncommitted file: {relative_dir}/{relative.as_posix()}"
                    )
                elif committed_path.read_bytes() != regenerated_path.read_bytes():
                    errors.append(
                        f"deterministic regeneration mismatch: {relative_dir}/{relative.as_posix()} differs from parameters/generator output"
                    )


def validate(project_root: Path) -> list[str]:
    errors: list[str] = []
    _validate_docs(project_root, errors)
    params = _load_json_object(
        project_root / DATA / "p9_parameters.json", "p9_parameters.json", errors
    )
    results = _load_json_object(
        project_root / DATA / "p9_analysis_results.json", "p9_analysis_results.json", errors
    )
    catalog = _load_catalog(project_root, params or {}, errors)
    requirements = _parse_requirements(project_root, errors)
    _validate_provenance(project_root, params or {}, errors)
    if params is not None:
        _validate_parameters(params, errors)
    if params is not None and results is not None:
        _validate_results_meta(project_root, params, results, errors)
        _validate_mil(project_root, params, results, errors)
        _validate_sil(project_root, params, results, errors)
        _validate_digital_twin(project_root, params, results, errors)
        _validate_monte_carlo(project_root, params, results, errors)
        if catalog is not None:
            _validate_coverage(project_root, params, results, catalog, requirements, errors)
            _validate_cards(project_root, params, results, catalog, requirements, errors)
            _validate_matrix_and_traceability(
                project_root, params, results, catalog, requirements, errors
            )
            cards_summary = results.get("test_cards", {}).get("summary")
            if not isinstance(cards_summary, dict):
                cards_summary = _catalog_summary(catalog, params)
            boundary = _validate_boundary(
                project_root, params, results, catalog, cards_summary, errors
            )
            if boundary is not None:
                _validate_plots(project_root, errors)
                _validate_data_scans(project_root, errors)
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
            print(f"P9 validation error: {error}", file=sys.stderr)
        print(
            f"Verification and validation failed with {len(errors)} error(s).",
            file=sys.stderr,
        )
        return 1
    print("Verification and validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
