#!/usr/bin/env python3
"""Validate the P11 assurance-hardening package."""

from __future__ import annotations

import argparse
import csv
import hashlib
import hmac
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
P11 = Path("13-assurance-hardening")
DATA = P11 / "data"
PLOTS = P11 / "plots"
TRACE = P11 / "traceability"
SECURITY = P11 / "security"
BRIDGE = P11 / "bridge"
RELEASE = P11 / "release"
VERIFICATION = P11 / "verification"
SUMMARY_PATH = Path("12-results-and-evidence/p11/p11_assurance_summary.md")
FIRMWARE_ROOT_REL = "05-embedded-control-and-avionics/firmware"
BRIDGE_STATUS = "HOST_C_SIL_BRIDGE_FEASIBLE_NOT_TARGET_BUILD"

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
STATUS = "HOST_REFERENCE_ASSURANCE_ONLY_NOT_BENCH_VERIFIED"
DISPOSITION = "ASSURANCE_HARDENING_COMPLETE_WITH_EXTERNAL_LIMITATIONS"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_COMPLIANCE_CLAIM"
SUMMARY_LINE = (
    "P11 analysis: traceability=92 host_mapped=85 physical_only=7 unexplained=0 "
    "sbom=39 update_rows=17 rejected=12 accepted=5 bridge=8/8 "
    "boundary_checks=12/12 hits=0 overall=PASS_HOST_REFERENCE"
)
EXPECTED_INDEX_ENTRIES = 272
EXPECTED_INDEX_TOTAL_BYTES = 4905970
EXPECTED_P11_SCANNED_FILES = 22

REQUIRED_FILES: tuple[str, ...] = (
    f"{P11}/README.md",
    f"{P11}/analysis/run_p11_analysis.py",
    f"{P11}/bridge/p11_bridge.c",
    f"{P11}/bridge/p11_bridge.h",
    f"{P11}/bridge/p11_sil_bridge_report.md",
    f"{P11}/data/p11_parameters.json",
    f"{P11}/data/p11_analysis_results.json",
    f"{P11}/data/p11_provenance.json",
    f"{P11}/data/p11_boundary_scan.json",
    f"{P11}/data/p11_traceability_audit.csv",
    f"{P11}/data/p11_sbom.json",
    f"{P11}/data/p11_sbom.csv",
    f"{P11}/data/p11_update_envelopes.json",
    f"{P11}/data/p11_update_verification.csv",
    f"{P11}/data/p11_sil_bridge_summary.csv",
    f"{P11}/data/p11_sil_bridge_results.json",
    f"{P11}/data/p11_artifact_index.csv",
    f"{P11}/plots/p11_traceability_coverage.svg",
    f"{P11}/plots/p11_update_verification.svg",
    f"{P11}/plots/p11_bridge_scenarios.svg",
    f"{P11}/plots/p11_sbom_categories.svg",
    f"{P11}/traceability/p11_traceability_audit.md",
    f"{P11}/security/p11_security_supply_chain_report.md",
    f"{P11}/verification/p11_assurance_report.md",
    f"{P11}/release/p11_release_manifest.json",
    f"{SUMMARY_PATH}",
)

REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    f"{P11}/README.md": (
        "## Honesty boundary",
        "## Scope boundary",
        "## Generated outputs",
        "## Verified results",
        "## Reproduce",
        "## Limitations and external actions",
    ),
    f"{P11}/traceability/p11_traceability_audit.md": (
        "## Method",
        "## Summary",
        "## Audit status counts",
        "## Justified physical-only gaps",
        "## Per-requirement audit table",
        "## Limitations",
    ),
    f"{P11}/security/p11_security_supply_chain_report.md": (
        "## Reference SBOM",
        "### SBOM component inventory",
        "## Host secure-update verifier",
        "### Verification check rows",
        "### Reason counts",
        "## Limitations and external actions",
    ),
    f"{P11}/bridge/p11_sil_bridge_report.md": (
        "## Method",
        "## Scenario summary",
        "## Step-level results",
        "## State and reason enumeration verified",
        "## Boundary and limitations",
    ),
    f"{P11}/verification/p11_assurance_report.md": (
        "## Deliverables and computed results",
        "## Boundary audit checks",
        "## Honesty statement",
        "## External limitations and next-phase entry",
    ),
    f"{SUMMARY_PATH}": (
        "## Computed results",
        "## Output index",
        "## Limitations",
    ),
}

REQUIRED_PHRASES: dict[str, tuple[str, ...]] = {
    f"{P11}/README.md": (
        "host-reference",
        "not_executed",
        "no bench",
        "no certification, compliance",
        "bench_or_field_evidence=none",
        "host_reference_assurance_only_not_bench_verified",
        "assurance_hardening_complete_with_external_limitations",
        "no_certification_or_compliance_claim",
        "none_advisory_only_to_p5_placement_gate",
        "pass_host_reference",
        "reference_signature_standin_not_validated",
        "12/12",
        "22 p11 scanned files",
        "payload_gate.c",
    ),
    f"{P11}/traceability/p11_traceability_audit.md": (
        "host-reference",
        "not executed",
        "no bench",
        "bench_or_field_evidence=none",
        "no certification, compliance",
        "none_advisory_only_to_p5_placement_gate",
        "unexplained gaps",
        "justified physical-only gaps",
    ),
    f"{P11}/security/p11_security_supply_chain_report.md": (
        "reference_signature_standin_not_validated",
        "not validated cryptography",
        "crypto validation",
        "no supplier qualification",
        "certification or compliance claim",
        "bench_or_field_evidence=none",
        "reference inventory",
        "operational release is not authorized",
    ),
    f"{P11}/bridge/p11_sil_bridge_report.md": (
        "host-only",
        "not a target build",
        "bench_or_field_evidence=none",
        "payload_gate.c",
        "no second release path",
        "none_advisory_only_to_p5_placement_gate",
        "certification or compliance claim",
        "host_c_sil_bridge_feasible_not_target_build",
    ),
    f"{P11}/verification/p11_assurance_report.md": (
        "host-reference",
        "not_executed",
        "no target build",
        "no certification, compliance",
        "bench_or_field_evidence=none",
        "12/12 checks passed",
        "open",
        "none_advisory_only_to_p5_placement_gate",
    ),
    f"{SUMMARY_PATH}": (
        "host-reference",
        "not_executed",
        "no target build",
        "no certification",
        "no compliance",
        "bench_or_field_evidence=none",
        "p0-p10 artifact index",
        "none_advisory_only_to_p5_placement_gate",
    ),
}

TRACE_COLUMNS = [
    "req_id",
    "req_type",
    "parent_sys",
    "p1_documented",
    "p1_trace_parent_ok",
    "p2_component_count",
    "p2_component_link_ok",
    "p9_coverage_present",
    "p9_text_matches_p1",
    "p9_verification_methods_match",
    "host_test_cards",
    "physical_test_cards",
    "host_card_status",
    "physical_status",
    "verification_closure",
    "host_evidence_link",
    "gap_disposition",
    "gap_justification",
    "audit_status",
]
SBOM_COLUMNS = [
    "component_id",
    "name",
    "category",
    "version",
    "supplier",
    "license",
    "source",
    "status",
    "sha256",
    "notes",
]
UPDATE_COLUMNS = [
    "scenario_id",
    "check_id",
    "envelope_type",
    "envelope_label",
    "version",
    "key_id",
    "slot",
    "hash_ok",
    "signature_ok",
    "unsigned",
    "version_ok",
    "key_active",
    "revoked",
    "debug_path",
    "decision",
    "reason",
    "accepted",
    "active_slot_after",
    "recovery_mode",
    "signature_reference",
    "passes",
]
BRIDGE_SUMMARY_COLUMNS = [
    "scenario_id",
    "title",
    "steps",
    "expected_states",
    "actual_states",
    "expected_release_count",
    "actual_release_count",
    "expected_deny_reason",
    "actual_deny_reason",
    "expected_fault_reason",
    "actual_fault_reason",
    "expected_latched_mask",
    "actual_latched_mask",
    "final_rail_powered",
    "final_any_driver_on",
    "passes",
]
ARTIFACT_COLUMNS = ["phase", "path", "extension", "size_bytes", "sha256"]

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
    "traceability_zero_unexplained_gaps",
    "sbom_reference_inventory_only",
    "update_verifier_reference_standin_not_validated",
    "sil_bridge_host_only_not_target_build",
    "no_target_build_or_hil",
}
EXPECTED_FLAGS = {
    "operational_release_authorized": False,
    "release_approved": False,
    "certification_claimed": False,
    "compliance_claimed": False,
    "target_build_executed": False,
    "hardware_secure_boot_verified": False,
    "boot_time_measured": False,
    "crypto_validation": False,
    "external_evidence": "NONE",
    "physical_execution": "NOT_EXECUTED",
    "bench_or_field_evidence": "NONE",
}
EXPECTED_COUNTS = {
    "traceability_requirements": 92,
    "traceability_sys": 36,
    "traceability_swr": 33,
    "traceability_saf": 23,
    "traceability_host_card_mapped": 85,
    "traceability_physical_only_gaps": 7,
    "traceability_unexplained_gaps": 0,
    "traceability_p1_links_ok": 92,
    "traceability_p2_linked": 92,
    "sbom_components": 39,
    "update_scenarios": 12,
    "update_verification_rows": 17,
    "update_rejected_rows": 12,
    "update_accepted_rows": 5,
    "bridge_scenarios": 8,
    "bridge_scenarios_passed": 8,
    "boundary_checks": 12,
    "artifact_index_entries": 272,
}
GAP_JUSTIFICATIONS: dict[str, str] = {
    "SYS-MEC-002": (
        "Stowed envelope, ground clearance and mass budget are physical dimensional and "
        "weighing properties verified by bench cards; host CAD/analysis cannot execute them."
    ),
    "SYS-AVN-002": (
        "Isolation, filtering, shielding and grounding targets require EMC chamber and "
        "hardware test execution; host analysis cannot demonstrate emissions immunity."
    ),
    "SYS-ENV-001": (
        "IP67 ingress protection and environmental operating/storage ranges require a "
        "physical article in environmental chambers; no host card can establish them."
    ),
    "SYS-ENV-002": (
        "Shock, vibration, rain and salt-fog qualification requires external laboratory "
        "testing of hardware; host simulation is not environmental qualification."
    ),
    "SYS-ENV-003": (
        "Night/low-light operation and eye-safety qualification require physical light "
        "measurements and field test execution; no host card can establish them."
    ),
    "SWR-AVN-001": (
        "Motor-drive electrical limits, PWM slew/edge-rate EMI controls and non-releasing "
        "EMC test modes require target hardware and bench/HIL execution."
    ),
    "SAF-022": (
        "Demonstration that motor-drive emissions do not disturb safety functions and that "
        "EMC test modes cannot release the payload requires external EMC testing."
    ),
}
PROVENANCE_INPUTS = [
    "13-assurance-hardening/data/p11_parameters.json",
    "13-assurance-hardening/bridge/p11_bridge.c",
    "13-assurance-hardening/bridge/p11_bridge.h",
    "13-assurance-hardening/analysis/run_p11_analysis.py",
    "00-program-management/traceability/traceability_matrix.csv",
    "01-requirements/system-requirements/system_requirements.md",
    "01-requirements/software-requirements/software_requirements.md",
    "01-requirements/safety-requirements/safety_requirements.md",
    "02-architecture/traceability/component_traceability.csv",
    "05-embedded-control-and-avionics/firmware/src/hal_sim.c",
    "05-embedded-control-and-avionics/firmware/src/log.c",
    "05-embedded-control-and-avionics/firmware/src/crc.c",
    "05-embedded-control-and-avionics/firmware/src/payload_gate.c",
    "05-embedded-control-and-avionics/firmware/include/mkr_payload_gate.h",
    "05-embedded-control-and-avionics/firmware/include/mkr_hal.h",
    "05-embedded-control-and-avionics/firmware/include/mkr_log.h",
    "05-embedded-control-and-avionics/firmware/include/mkr_types.h",
    "05-embedded-control-and-avionics/firmware/include/mkr_config.h",
    "06-perception-and-autonomy/data/p6_analysis_results.json",
    "07-mission-comms-and-hmi/data/p7_analysis_results.json",
    "08-payload-and-cyber-security/data/p8_analysis_results.json",
    "08-payload-and-cyber-security/data/p8_boundary_audit.json",
    "09-verification-and-validation/data/p9_analysis_results.json",
    "09-verification-and-validation/data/p9_requirement_coverage.csv",
    "09-verification-and-validation/data/p9_test_cards.csv",
    "09-verification-and-validation/data/p9_boundary_scan.json",
    "10-safety-security-and-compliance/data/p10_parameters.json",
    "10-safety-security-and-compliance/data/p10_analysis_results.json",
    "10-safety-security-and-compliance/data/p10_boundary_scan.json",
    "10-safety-security-and-compliance/release/p10_release_manifest.json",
]
PROVENANCE_OUTPUTS = [
    "13-assurance-hardening/data/p11_traceability_audit.csv",
    "13-assurance-hardening/data/p11_sbom.json",
    "13-assurance-hardening/data/p11_sbom.csv",
    "13-assurance-hardening/data/p11_update_envelopes.json",
    "13-assurance-hardening/data/p11_update_verification.csv",
    "13-assurance-hardening/data/p11_sil_bridge_summary.csv",
    "13-assurance-hardening/data/p11_sil_bridge_results.json",
    "13-assurance-hardening/data/p11_analysis_results.json",
    "13-assurance-hardening/data/p11_boundary_scan.json",
    "13-assurance-hardening/data/p11_artifact_index.csv",
    "13-assurance-hardening/plots/p11_traceability_coverage.svg",
    "13-assurance-hardening/plots/p11_update_verification.svg",
    "13-assurance-hardening/plots/p11_bridge_scenarios.svg",
    "13-assurance-hardening/plots/p11_sbom_categories.svg",
    "13-assurance-hardening/traceability/p11_traceability_audit.md",
    "13-assurance-hardening/security/p11_security_supply_chain_report.md",
    "13-assurance-hardening/bridge/p11_sil_bridge_report.md",
    "13-assurance-hardening/verification/p11_assurance_report.md",
    "13-assurance-hardening/release/p11_release_manifest.json",
    "12-results-and-evidence/p11/p11_assurance_summary.md",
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
CALL_RE = re.compile(r"\bhal_(latch_enable_set|set_cell_driver)\s*\(")
PY_IMPORT_RE = re.compile(r"^(?:import|from)\s+([A-Za-z_][A-Za-z0-9_]*)", re.M)
ALLOWED_IMPORTS = {
    "__future__",
    "csv",
    "ctypes",
    "hashlib",
    "hmac",
    "html",
    "json",
    "pathlib",
    "re",
    "subprocess",
    "tempfile",
    "typing",
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _expect(errors: list[str], condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def _load_json_object(path: Path, label: str, errors: list[str]) -> dict[str, Any] | None:
    if not path.is_file():
        errors.append(f"missing required P11 file: {label}")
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
    path: Path, columns: Sequence[str], label: str, errors: list[str]
) -> list[dict[str, str]] | None:
    if not path.is_file():
        errors.append(f"missing required P11 file: {label}")
        return None
    try:
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames != list(columns):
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


def _json_string_forbidden_hits(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value] if FORBIDDEN_IDENTIFIER_RE.search(value) else []
    if isinstance(value, dict):
        return [
            hit
            for key, item in value.items()
            for hit in _json_string_forbidden_hits(key) + _json_string_forbidden_hits(item)
        ]
    if isinstance(value, list):
        return [hit for item in value for hit in _json_string_forbidden_hits(item)]
    return []


def _split_tokens(value: str) -> list[str]:
    return sorted(
        token.strip()
        for token in re.split(r"[;,]", value)
        if token.strip() and token.strip() not in {"-", "\u2014"}
    )


def _bool(value: bool) -> str:
    return "true" if value else "false"


def _csv_value(value: Any) -> str:
    return str(value)


def _tree_files(root: Path) -> list[Path]:
    return sorted(
        path.relative_to(root)
        for path in root.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    )


def _validate_docs(project_root: Path, errors: list[str]) -> None:
    for relative in REQUIRED_FILES:
        if not (project_root / relative).is_file():
            errors.append(f"missing required P11 file: {relative}")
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
    for relative in (
        f"{P11}/analysis/run_p11_analysis.py",
        f"{P11}/bridge/p11_bridge.c",
        f"{P11}/bridge/p11_bridge.h",
    ):
        path = project_root / relative
        if path.is_file() and _forbidden_hits(path.read_text(encoding="utf-8", errors="replace")):
            errors.append(f"{relative}: forbidden identifier token")


def _validate_parameters(params: dict[str, Any], errors: list[str]) -> None:
    _expect(
        errors,
        params.get("schema_version") == "1.0"
        and params.get("phase") == "P11"
        and params.get("revision") == "P11-RevA"
        and params.get("baseline_date") == "2026-12-19",
        "p11_parameters.json: expected schema 1.0 / P11 / P11-RevA / 2026-12-19",
    )
    _expect(
        errors,
        params.get("status") == STATUS and params.get("disposition") == DISPOSITION,
        "p11_parameters.json: unexpected status or disposition",
    )
    scope = params.get("scope")
    expected_scope = {
        "project": "stage-2/02-biomimetic-marker-robot",
        "phase": "P11",
        "title": (
            "Assurance hardening: traceability audit, SBOM, update verifier, host C SIL bridge "
            "and boundary audit"
        ),
        "release_authority": RELEASE_AUTHORITY,
        "single_placement_gate_sole_release_path": True,
        "soc_advisory_only": True,
        "host_reference_only": True,
        "target_build": "BLOCKED_NOT_EXECUTED",
        "physical_execution": "NOT_EXECUTED",
        "external_evidence": "NONE",
        "bench_or_field_evidence": "NONE",
        "crypto_validation": False,
        "hardware_secure_boot_verified": False,
        "boot_time_measured": False,
        "operational_release_authorized": False,
        "release_approved": False,
        "certification_claimed": False,
        "compliance_claimed": False,
    }
    if not isinstance(scope, dict):
        errors.append("p11_parameters.json: missing scope object")
    else:
        for key, expected in expected_scope.items():
            _expect(
                errors,
                scope.get(key) == expected,
                f"p11_parameters.json: scope.{key} must be {expected!r}",
            )
    safety = params.get("safety")
    if not isinstance(safety, dict):
        errors.append("p11_parameters.json: missing safety flags")
    else:
        _expect(
            errors,
            set(safety) == SAFETY_KEYS,
            "p11_parameters.json: safety flags do not match the expected 18-key set",
        )
        for key, value in safety.items():
            _expect(
                errors,
                value is True,
                f"p11_parameters.json: safety flag {key} must be true",
            )
    counts = params.get("expected_counts")
    if not isinstance(counts, dict):
        errors.append("p11_parameters.json: missing expected_counts")
    else:
        for key, expected in EXPECTED_COUNTS.items():
            _expect(
                errors,
                counts.get(key) == expected,
                f"p11_parameters.json: expected_counts.{key} must be {expected}",
            )
    policy = params.get("traceability_policy")
    expected_physical_only = [
        "SYS-MEC-002",
        "SYS-AVN-002",
        "SYS-ENV-001",
        "SYS-ENV-002",
        "SYS-ENV-003",
        "SWR-AVN-001",
        "SAF-022",
    ]
    if not isinstance(policy, dict):
        errors.append("p11_parameters.json: missing traceability_policy")
    else:
        expected_policy = {
            "expected_physical_only_requirements": expected_physical_only,
            "expected_test_cards_total": 56,
            "expected_host_cards": 28,
            "expected_physical_cards_not_executed": 28,
            "expected_physical_categories": [
                "BENCH",
                "DROP",
                "EMC",
                "ENVIRONMENTAL",
                "FIELD",
                "HIL",
            ],
            "host_evidence_status": "EXECUTED_HOST_REFERENCE",
            "physical_status": "NOT_EXECUTED",
            "closure_status": "OPEN",
        }
        for key, expected in expected_policy.items():
            _expect(
                errors,
                policy.get(key) == expected,
                f"p11_parameters.json: traceability_policy.{key} modified",
            )
    sbom = params.get("sbom")
    if not isinstance(sbom, dict):
        errors.append("p11_parameters.json: missing sbom policy")
    else:
        expected_sbom = {
            "format": "PROJECT02-P11-SBOM-REFERENCE-1.0",
            "status": "REFERENCE_INVENTORY_ONLY_NOT_SUPPLIER_QUALIFIED",
            "firmware_source_dir": "05-embedded-control-and-avionics/firmware/src",
            "firmware_include_dir": "05-embedded-control-and-avionics/firmware/include",
            "bridge_sources": [
                "13-assurance-hardening/bridge/p11_bridge.c",
                "13-assurance-hardening/bridge/p11_bridge.h",
            ],
            "generator_source": "13-assurance-hardening/analysis/run_p11_analysis.py",
        }
        for key, expected in expected_sbom.items():
            _expect(
                errors,
                sbom.get(key) == expected,
                f"p11_parameters.json: sbom.{key} modified",
            )
        extra = sbom.get("extra_components")
        _expect(
            errors,
            isinstance(extra, list)
            and len(extra) == 10
            and len(sbom.get("extra_components", [])) == 10,
            "p11_parameters.json: sbom.extra_components must contain 10 entries",
        )
        if isinstance(extra, list):
            ids = [
                str(item.get("component_id")) if isinstance(item, dict) else "" for item in extra
            ]
            _expect(
                errors,
                ids
                == [
                    "CMP-SW-01",
                    "CMP-DEV-01",
                    "CMP-DEV-02",
                    "CMP-DEV-03",
                    "CMP-DEV-04",
                    "CMP-HW-01",
                    "CMP-HW-02",
                    "CMP-HW-03",
                    "CMP-HW-04",
                    "CMP-HW-05",
                ],
                "p11_parameters.json: sbom.extra_components IDs modified",
            )
        _expect(
            errors,
            isinstance(sbom.get("notes"), str) and bool(sbom.get("notes")),
            "p11_parameters.json: sbom.notes missing",
        )
    update = params.get("update")
    if not isinstance(update, dict):
        errors.append("p11_parameters.json: missing update policy")
    else:
        expected_update = {
            "format": "PROJECT02-P11-UPDATE-ENVELOPE-REFERENCE-1.0",
            "envelope_domain": "P11-REFERENCE-UPDATE-ENVELOPE-STANDIN-NOT-VALIDATED|",
            "rotation_domain": "P11-REFERENCE-KEY-ROTATION-STANDIN-NOT-VALIDATED|",
            "key_material_prefix": "P11-REFERENCE-KEY-MATERIAL-NOT-SECRET|",
            "signature_reference": "REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED",
            "active_slot": "A",
            "staging_slot": "B",
            "current_version": 3,
            "rollback_floor_version": 2,
            "old_key": "update-key-0",
            "active_key": "update-key-1",
            "new_key": "update-key-2",
            "revoked_keys": ["update-key-0"],
            "payload_label": "marker-node-firmware-v3",
            "recovery_payload_label": "signed-recovery-image",
        }
        for key, expected in expected_update.items():
            _expect(
                errors,
                update.get(key) == expected,
                f"p11_parameters.json: update.{key} modified",
            )
    bridge = params.get("bridge")
    if not isinstance(bridge, dict):
        errors.append("p11_parameters.json: missing bridge policy")
    else:
        expected_bridge = {
            "status": BRIDGE_STATUS,
            "gcc_flags": [
                "-std=c11",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-Wpedantic",
                "-Wconversion",
                "-Wshadow",
                "-Wstrict-prototypes",
                "-Wmissing-prototypes",
                "-Wdouble-promotion",
                "-Wundef",
                "-Wformat=2",
                "-Wcast-qual",
                "-Wswitch-enum",
            ],
            "firmware_sources": [
                "05-embedded-control-and-avionics/firmware/src/hal_sim.c",
                "05-embedded-control-and-avionics/firmware/src/log.c",
                "05-embedded-control-and-avionics/firmware/src/crc.c",
                "05-embedded-control-and-avionics/firmware/src/payload_gate.c",
            ],
            "start_time_us": 1000000,
            "step_us": 100000,
            "nominal_target_cell": 2,
            "nominal_expected_states": [1, 2, 3, 4, 4, 5, 0],
            "nominal_expected_release_count": 1,
            "nominal_expected_latched_mask": 4,
            "expected_scenarios": 8,
        }
        for key, expected in expected_bridge.items():
            _expect(
                errors,
                bridge.get(key) == expected,
                f"p11_parameters.json: bridge.{key} modified",
            )
    index = params.get("artifact_index")
    if not isinstance(index, dict):
        errors.append("p11_parameters.json: missing artifact_index policy")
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
            "10-safety-security-and-compliance",
        ]
        base_index = {
            "phases": phases,
            "allowed_extensions": [".md", ".csv", ".json", ".svg", ".py", ".c", ".h", ".stl"],
            "excluded_path_parts": [
                "__pycache__",
                ".pytest_cache",
                ".mypy_cache",
                ".ruff_cache",
                "build",
                ".git",
            ],
            "expected_entries": EXPECTED_INDEX_ENTRIES,
        }
        for key, expected in base_index.items():
            _expect(
                errors,
                index.get(key) == expected,
                f"p11_parameters.json: artifact_index.{key} modified",
            )
        _expect(
            errors,
            index.get("database_note")
            == (
                "P0-P10 phase artifacts only; top-level programme docs, P11 package, toolchain "
                "scripts and evidence summaries are outside the P0-P10 artifact index."
            ),
            "p11_parameters.json: artifact_index.database_note modified",
        )
    boundary = params.get("boundary")
    if not isinstance(boundary, dict):
        errors.append("p11_parameters.json: missing boundary policy")
    else:
        expected_boundary = {
            "release_authority": RELEASE_AUTHORITY,
            "expected_single_gate_caller": (
                "05-embedded-control-and-avionics/firmware/src/payload_gate.c"
            ),
            "expected_gate_call_sites": 9,
            "expected_firmware_files_scanned": 40,
            "expected_p1_requirements": 92,
            "expected_p1_sys": 36,
            "expected_p1_swr": 33,
            "expected_p1_saf": 23,
            "max_forbidden_hits": 0,
            "generator_is_analysis_only": True,
            "no_bench_or_field_evidence": True,
            "expected_physical_cards_not_executed": 28,
            "expected_physical_categories": [
                "BENCH",
                "DROP",
                "EMC",
                "ENVIRONMENTAL",
                "FIELD",
                "HIL",
            ],
            "expected_bridge_sources": [
                "13-assurance-hardening/bridge/p11_bridge.c",
                "13-assurance-hardening/bridge/p11_bridge.h",
            ],
            "scanned_extensions": [".md", ".json", ".csv", ".svg", ".py", ".c", ".h"],
            "scan_excluded_names": [
                "p11_boundary_scan.json",
                "p11_provenance.json",
                "p11_release_manifest.json",
            ],
        }
        for key, expected in expected_boundary.items():
            _expect(
                errors,
                boundary.get(key) == expected,
                f"p11_parameters.json: boundary.{key} modified",
            )


def _validate_provenance(project_root: Path, params: dict[str, Any], errors: list[str]) -> None:
    path = project_root / DATA / "p11_provenance.json"
    prov = _load_json_object(path, "data/p11_provenance.json", errors)
    if prov is None:
        return
    _expect(
        errors,
        prov.get("schema_version") == "1.0"
        and prov.get("phase") == "P11"
        and prov.get("revision") == params.get("revision")
        and prov.get("baseline_date") == params.get("baseline_date"),
        "p11_provenance.json: unexpected schema/phase/revision/baseline_date",
    )
    determinism = str(prov.get("determinism", ""))
    _expect(
        errors,
        "No timestamps" in determinism
        and "Python version" in determinism
        and "compiler version" in determinism,
        "p11_provenance.json: determinism statement missing",
    )
    serialized = json.dumps(
        {key: prov.get(key) for key in ("hashes", "algorithms", "boundary")},
        sort_keys=True,
    ).lower()
    for banned in ("python_version", "platform", "hostname", "git_commit", "compiler_version"):
        if banned in serialized:
            errors.append(f"p11_provenance.json: platform/timestamp field {banned} embedded")
    hashes = prov.get("hashes")
    if not isinstance(hashes, dict):
        errors.append("p11_provenance.json: missing hashes object")
        return
    named = {
        "parameters": PROVENANCE_INPUTS[0],
        "analysis_script": PROVENANCE_INPUTS[3],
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
            errors.append(f"p11_provenance.json: hashes.{key} does not match {relative}")
    bridge_entries = hashes.get("bridge_sources")
    expected_bridge = [
        {
            "path": relative,
            "sha256": _sha256(project_root / relative)
            if (project_root / relative).is_file()
            else "",
        }
        for relative in PROVENANCE_INPUTS[1:3]
    ]
    _expect(
        errors,
        bridge_entries == expected_bridge,
        "p11_provenance.json: hashes.bridge_sources differ from bridge C/H sources",
    )
    inputs = hashes.get("inputs")
    outputs = hashes.get("outputs")
    if not isinstance(inputs, list) or not isinstance(outputs, list):
        errors.append("p11_provenance.json: hashes.inputs and hashes.outputs must be lists")
        return
    expected_inputs = PROVENANCE_INPUTS[4:]
    if [entry.get("path") for entry in inputs if isinstance(entry, dict)] != expected_inputs:
        errors.append("p11_provenance.json: input path list or order differs from expected")
    if [entry.get("path") for entry in outputs if isinstance(entry, dict)] != PROVENANCE_OUTPUTS:
        errors.append("p11_provenance.json: output path list or order differs from expected")
    if len(inputs) != len(expected_inputs) or len(outputs) != len(PROVENANCE_OUTPUTS):
        errors.append(
            "p11_provenance.json: expected "
            f"{len(expected_inputs)} other inputs and {len(PROVENANCE_OUTPUTS)} outputs, "
            f"found {len(inputs)}/{len(outputs)}"
        )
    self_rel = f"{P11}/data/p11_provenance.json"
    for entry in inputs + outputs:
        if not isinstance(entry, dict):
            errors.append("p11_provenance.json: hash entry must be an object")
            continue
        relative = str(entry.get("path", ""))
        if relative == self_rel:
            errors.append("p11_provenance.json: provenance must not hash itself")
            continue
        target = project_root / relative
        if not target.is_file():
            errors.append(f"p11_provenance.json: hashed file missing: {relative}")
        elif entry.get("sha256") != _sha256(target):
            errors.append(f"p11_provenance.json: sha256 mismatch for {relative}")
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
        "p11_provenance.json: boundary block guard failed",
    )
    algorithms = prov.get("algorithms")
    if not isinstance(algorithms, dict):
        errors.append("p11_provenance.json: missing algorithms object")
    else:
        for key in (
            "traceability_audit",
            "sbom",
            "update_verifier",
            "sil_bridge",
            "artifact_index_manifest",
            "boundary_scan",
            "limitations",
        ):
            _expect(
                errors,
                isinstance(algorithms.get(key), str) and bool(algorithms.get(key)),
                f"p11_provenance.json: algorithms.{key} missing",
            )


def _validate_results_meta(
    project_root: Path, params: dict[str, Any], results: dict[str, Any], errors: list[str]
) -> None:
    _expect(
        errors,
        results.get("schema_version") == "1.0"
        and results.get("phase") == "P11"
        and results.get("revision") == params.get("revision")
        and results.get("baseline_date") == params.get("baseline_date")
        and results.get("overall") == OVERALL
        and results.get("status") == STATUS
        and results.get("disposition") == DISPOSITION
        and results.get("claim_status") == CLAIM_STATUS
        and results.get("release_authority") == RELEASE_AUTHORITY,
        "p11_analysis_results.json: top-level metadata mismatch",
    )
    _expect(
        errors,
        results.get("safety_flags") == params.get("safety"),
        "p11_analysis_results.json: safety_flags differ from parameters",
    )
    _expect(
        errors,
        results.get("scope") == params.get("scope"),
        "p11_analysis_results.json: scope differs from parameters",
    )
    _expect(
        errors,
        results.get("flags") == EXPECTED_FLAGS,
        "p11_analysis_results.json: flags block modified",
    )
    expected_hashes = {
        relative: _sha256(project_root / relative) if (project_root / relative).is_file() else ""
        for relative in PROVENANCE_INPUTS
    }
    _expect(
        errors,
        results.get("input_hashes") == expected_hashes,
        "p11_analysis_results.json: input_hashes do not match committed inputs",
    )
    summary = results.get("summary")
    if not isinstance(summary, dict):
        errors.append("p11_analysis_results.json: missing summary")
        return
    expected_scalars: dict[str, Any] = {
        "overall": OVERALL,
        "status": STATUS,
        "disposition": DISPOSITION,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        **EXPECTED_FLAGS,
        "traceability_requirements": 92,
        "traceability_sys": 36,
        "traceability_swr": 33,
        "traceability_saf": 23,
        "traceability_p1_links_swr": 79,
        "traceability_p1_links_saf": 55,
        "traceability_p2_links_sys": 128,
        "traceability_p2_links_swr": 37,
        "traceability_p2_links_saf": 72,
        "traceability_p2_requirements_linked": 92,
        "traceability_host_mapped": 85,
        "traceability_physical_only_gaps": 7,
        "traceability_unexplained_gaps": 0,
        "sbom_components": 39,
        "sbom_hashed_components": 29,
        "update_scenarios": 12,
        "update_verification_rows": 17,
        "update_accepted_rows": 5,
        "update_rejected_rows": 12,
        "update_passed_rows": 17,
        "bridge_scenarios": 8,
        "bridge_scenarios_passed": 8,
        "bridge_total_steps": 44,
        "physical_cards_not_executed": 28,
        "host_cards": 28,
        "artifact_index_entries": EXPECTED_INDEX_ENTRIES,
        "artifact_index_total_bytes": EXPECTED_INDEX_TOTAL_BYTES,
        "boundary_checks": 12,
        "boundary_checks_passed": 12,
        "boundary_pass": True,
        "forbidden_identifier_hits": 0,
    }
    for key, expected in expected_scalars.items():
        if summary.get(key) != expected:
            errors.append(f"p11_analysis_results.json: summary.{key} must be {expected!r}")


# ---------------------------------------------------------------------------
# Independent traceability recomputation (P1 -> P2 -> P9)
# ---------------------------------------------------------------------------


def _parse_requirement_markdown(path: Path) -> dict[str, dict[str, Any]]:
    rows: dict[str, dict[str, Any]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not cells or not re.match(r"^(SYS|SWR|SAF)-", cells[0]):
            continue
        req_id = cells[0]
        if req_id.startswith("SYS") and len(cells) >= 3:
            rows[req_id] = {"text": cells[1], "parents": [], "verification": cells[2]}
        elif len(cells) >= 4:
            rows[req_id] = {
                "text": cells[1],
                "parents": _split_tokens(cells[2]),
                "verification": cells[3],
            }
    return rows


def _read_source_csv(path: Path, label: str, errors: list[str]) -> list[dict[str, str]] | None:
    if not path.is_file():
        errors.append(f"traceability audit: missing source {label}")
        return None
    try:
        with path.open(encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))
    except OSError as exc:
        errors.append(f"traceability audit: cannot read {label} ({exc})")
        return None


def _recompute_traceability(
    project_root: Path, params: dict[str, Any], errors: list[str]
) -> tuple[list[dict[str, str]], dict[str, Any]] | None:
    cfg = params.get("traceability_policy")
    if not isinstance(cfg, dict):
        return None
    expected_physical_only = sorted(
        str(item) for item in cfg.get("expected_physical_only_requirements", [])
    )
    sys_doc = _parse_requirement_markdown(
        project_root / "01-requirements/system-requirements/system_requirements.md"
    )
    swr_doc = _parse_requirement_markdown(
        project_root / "01-requirements/software-requirements/software_requirements.md"
    )
    saf_doc = _parse_requirement_markdown(
        project_root / "01-requirements/safety-requirements/safety_requirements.md"
    )
    docs: dict[str, dict[str, Any]] = {}
    docs.update(sys_doc)
    docs.update(swr_doc)
    docs.update(saf_doc)
    _expect(
        errors,
        len(sys_doc) == 36 and len(swr_doc) == 33 and len(saf_doc) == 23,
        f"traceability audit: P1 requirement counts unexpected SYS={len(sys_doc)} "
        f"SWR={len(swr_doc)} SAF={len(saf_doc)}",
    )
    matrix_rows = _read_source_csv(
        project_root / "00-program-management/traceability/traceability_matrix.csv",
        "P1 traceability matrix",
        errors,
    )
    components = _read_source_csv(
        project_root / "02-architecture/traceability/component_traceability.csv",
        "P2 component traceability",
        errors,
    )
    coverage_rows = _read_source_csv(
        project_root / "09-verification-and-validation/data/p9_requirement_coverage.csv",
        "P9 requirement coverage",
        errors,
    )
    card_rows = _read_source_csv(
        project_root / "09-verification-and-validation/data/p9_test_cards.csv",
        "P9 test cards",
        errors,
    )
    if matrix_rows is None or components is None or coverage_rows is None or card_rows is None:
        return None
    matrix_by_sys = {row["sys_id"]: row for row in matrix_rows}
    matrix_swr: dict[str, list[str]] = {}
    matrix_saf: dict[str, list[str]] = {}
    for sys_id, row in matrix_by_sys.items():
        matrix_swr[sys_id] = _split_tokens(row.get("software_requirements", ""))
        matrix_saf[sys_id] = _split_tokens(row.get("safety_requirements", ""))
    child_map: dict[str, set[str]] = {}
    for req_id, doc in swr_doc.items():
        for parent in doc["parents"]:
            child_map.setdefault(parent, set()).add(req_id)
    for req_id, doc in saf_doc.items():
        for parent in doc["parents"]:
            child_map.setdefault(parent, set()).add(req_id)
    p2_sys: dict[str, int] = {}
    p2_swr: dict[str, int] = {}
    p2_saf: dict[str, int] = {}
    for row in components:
        for token in _split_tokens(row.get("parent_sys", "")):
            p2_sys[token] = p2_sys.get(token, 0) + 1
        for token in _split_tokens(row.get("allocated_swr", "")):
            p2_swr[token] = p2_swr.get(token, 0) + 1
        for token in _split_tokens(row.get("allocated_saf", "")):
            p2_saf[token] = p2_saf.get(token, 0) + 1
    coverage = {row["req_id"]: row for row in coverage_rows}
    cards = {row["card_id"]: row for row in card_rows}
    host_card_ids = {
        row["card_id"] for row in card_rows if row["status"] == "EXECUTED_HOST_REFERENCE"
    }
    physical_card_ids = {row["card_id"] for row in card_rows if row["status"] == "NOT_EXECUTED"}
    used_cards: set[str] = set()
    ordered_ids = sorted(sys_doc) + sorted(swr_doc) + sorted(saf_doc)
    audit_rows: list[dict[str, str]] = []
    host_mapped = 0
    unexplained = 0
    status_counts: dict[str, int] = {}
    host_links = 0
    physical_links = 0
    for req_id in ordered_ids:
        req_type = req_id.split("-", 1)[0]
        doc = docs[req_id]
        cov = coverage.get(req_id, {})
        if req_type == "SYS":
            expected_swr = set(matrix_swr.get(req_id, []))
            expected_saf = set(matrix_saf.get(req_id, []))
            children = child_map.get(req_id, set())
            p1_trace_ok = bool(
                req_id in matrix_by_sys
                and expected_swr <= set(swr_doc)
                and expected_saf <= set(saf_doc)
                and all(req_id in swr_doc[child]["parents"] for child in expected_swr)
                and all(req_id in saf_doc[child]["parents"] for child in expected_saf)
                and expected_swr == {c for c in children if c.startswith("SWR-")}
                and expected_saf == {c for c in children if c.startswith("SAF-")}
            )
            parent_text = ""
            comp_count = p2_sys.get(req_id, 0)
        elif req_type == "SWR":
            parents = doc["parents"]
            p1_trace_ok = bool(
                parents
                and all(parent in sys_doc for parent in parents)
                and all(req_id in matrix_swr.get(parent, []) for parent in parents)
            )
            parent_text = "; ".join(parents)
            comp_count = p2_swr.get(req_id, 0)
        else:
            parents = doc["parents"]
            p1_trace_ok = bool(
                parents
                and all(parent in sys_doc for parent in parents)
                and all(req_id in matrix_saf.get(parent, []) for parent in parents)
            )
            parent_text = "; ".join(parents)
            comp_count = p2_saf.get(req_id, 0)
        p2_link_ok = comp_count > 0
        p9_present = req_id in coverage
        text_matches = bool(cov.get("requirement", "").strip() == doc["text"].strip())
        verification_matches = bool(
            cov.get("verification_methods", "").strip() == doc["verification"].strip()
        )
        host_cards = _split_tokens(cov.get("host_test_cards", ""))
        physical_cards = _split_tokens(cov.get("physical_test_cards", ""))
        used_cards.update(host_cards)
        used_cards.update(physical_cards)
        host_status_ok = all(card in host_card_ids for card in host_cards)
        physical_status_ok = all(card in physical_card_ids for card in physical_cards)
        if host_cards:
            host_mapped += 1
            host_links += len(host_cards)
            host_card_status = (
                "EXECUTED_HOST_REFERENCE" if host_status_ok else "INVALID_HOST_CARD_LINK"
            )
            host_evidence_link = (
                "09-verification-and-validation/data/p9_test_cards.csv#" + ";".join(host_cards)
            )
            gap_disposition = "HOST_REFERENCE_EXECUTED_PHYSICAL_OPEN"
            gap_justification = (
                "Physical verification cards remain NOT_EXECUTED and verification closure is OPEN; "
                "host-reference evidence only, not bench or field evidence."
            )
        else:
            host_card_status = "NO_HOST_CARD_PHYSICAL_ONLY"
            host_evidence_link = "NONE_PHYSICAL_ONLY"
            gap_disposition = "JUSTIFIED_PHYSICAL_ONLY_NO_HOST_CARD"
            gap_justification = GAP_JUSTIFICATIONS.get(req_id, "UNJUSTIFIED_PHYSICAL_ONLY_GAP")
        physical_links += len(physical_cards)
        physical_status = cov.get("physical_status", "")
        verification_closure = cov.get("verification_closure", "")
        checks_ok = bool(
            p1_trace_ok
            and p2_link_ok
            and p9_present
            and text_matches
            and verification_matches
            and host_status_ok
            and physical_status_ok
            and physical_status == "NOT_EXECUTED"
            and verification_closure == "OPEN"
            and bool(physical_cards)
        )
        if not host_cards:
            physical_only_ok = bool(
                req_id in expected_physical_only and req_id in GAP_JUSTIFICATIONS
            )
            audit_status = (
                "JUSTIFIED_PHYSICAL_ONLY_NO_HOST_CARD" if physical_only_ok else "UNEXPLAINED_GAP"
            )
            if not (checks_ok and physical_only_ok):
                unexplained += 1
        else:
            audit_status = "TRACED_HOST_REFERENCE_PHYSICAL_OPEN" if checks_ok else "UNEXPLAINED_GAP"
            if not checks_ok:
                unexplained += 1
        status_counts[audit_status] = status_counts.get(audit_status, 0) + 1
        audit_rows.append(
            {
                "req_id": req_id,
                "req_type": req_type,
                "parent_sys": parent_text,
                "p1_documented": _bool(req_id in docs),
                "p1_trace_parent_ok": _bool(p1_trace_ok),
                "p2_component_count": str(comp_count),
                "p2_component_link_ok": _bool(p2_link_ok),
                "p9_coverage_present": _bool(p9_present),
                "p9_text_matches_p1": _bool(text_matches),
                "p9_verification_methods_match": _bool(verification_matches),
                "host_test_cards": "; ".join(host_cards),
                "physical_test_cards": "; ".join(physical_cards),
                "host_card_status": host_card_status,
                "physical_status": physical_status,
                "verification_closure": verification_closure,
                "host_evidence_link": host_evidence_link,
                "gap_disposition": gap_disposition,
                "gap_justification": gap_justification,
                "audit_status": audit_status,
            }
        )
    physical_only_ids = sorted(
        row["req_id"]
        for row in audit_rows
        if row["host_card_status"] == "NO_HOST_CARD_PHYSICAL_ONLY"
    )
    unused_cards = sorted(set(cards) - used_cards)
    all_cards_used = not unused_cards and used_cards == set(cards)
    physical_categories = sorted(str(item) for item in cfg.get("expected_physical_categories", []))
    actual_physical_categories = sorted(
        {
            row["category"]
            for row in card_rows
            if len(row["card_id"].split("-")) > 0 and row["status"] == "NOT_EXECUTED"
        }
    )
    summary: dict[str, Any] = {
        "requirements_total": len(audit_rows),
        "sys_total": len(sys_doc),
        "swr_total": len(swr_doc),
        "saf_total": len(saf_doc),
        "p1_links_swr": sum(len(items) for items in matrix_swr.values()),
        "p1_links_saf": sum(len(items) for items in matrix_saf.values()),
        "p2_links_sys": sum(p2_sys.values()),
        "p2_links_swr": sum(p2_swr.values()),
        "p2_links_saf": sum(p2_saf.values()),
        "p2_requirements_linked": sum(
            1 for row in audit_rows if row["p2_component_link_ok"] == "true"
        ),
        "p1_trace_parent_ok": sum(1 for row in audit_rows if row["p1_trace_parent_ok"] == "true"),
        "p9_coverage_present": sum(1 for row in audit_rows if row["p9_coverage_present"] == "true"),
        "p9_text_matches_p1": sum(1 for row in audit_rows if row["p9_text_matches_p1"] == "true"),
        "p9_verification_methods_match": sum(
            1 for row in audit_rows if row["p9_verification_methods_match"] == "true"
        ),
        "host_card_mapped": host_mapped,
        "physical_only_gaps": len(physical_only_ids),
        "physical_only_requirement_ids": physical_only_ids,
        "unexplained_gaps": unexplained,
        "zero_unexplained_gaps": unexplained == 0,
        "expected_physical_only_match": physical_only_ids == expected_physical_only,
        "audit_status_counts": dict(sorted(status_counts.items())),
        "host_card_links": host_links,
        "physical_card_links": physical_links,
        "test_cards_total": len(card_rows),
        "host_cards": len(host_card_ids),
        "physical_cards_not_executed": len(physical_card_ids),
        "all_test_cards_used": all_cards_used,
        "unused_test_cards": unused_cards,
        "physical_categories": physical_categories,
        "actual_physical_categories": actual_physical_categories,
        "verification_closure_open": sum(
            1 for row in audit_rows if row["verification_closure"] == "OPEN"
        ),
        "physical_status_not_executed": sum(
            1 for row in audit_rows if row["physical_status"] == "NOT_EXECUTED"
        ),
        "host_evidence_status": str(cfg.get("host_evidence_status")),
        "physical_status": str(cfg.get("physical_status")),
        "closure_status": str(cfg.get("closure_status")),
        "gap_dispositions": {
            "host_reference_executed_physical_open": host_mapped,
            "justified_physical_only_no_host_card": len(physical_only_ids),
            "unexplained_gaps": unexplained,
        },
    }
    return audit_rows, summary


def _validate_traceability(
    project_root: Path,
    params: dict[str, Any],
    results: dict[str, Any],
    errors: list[str],
) -> dict[str, Any] | None:
    recomputed = _recompute_traceability(project_root, params, errors)
    if recomputed is None:
        return None
    rows, summary = recomputed
    csv_rows = _read_csv(
        project_root / DATA / "p11_traceability_audit.csv",
        TRACE_COLUMNS,
        "data/p11_traceability_audit.csv",
        errors,
    )
    if csv_rows is not None and csv_rows != rows:
        errors.append("data/p11_traceability_audit.csv: rows differ from P1/P2/P9 recomputation")
    block = results.get("traceability")
    if not isinstance(block, dict):
        errors.append("p11_analysis_results.json: missing traceability block")
    elif block != summary:
        errors.append("p11_analysis_results.json: traceability summary differs from recomputation")
    if len(rows) != 92 or summary["host_card_mapped"] != 85:
        errors.append("traceability recomputation: expected 92 requirements and 85 host-mapped")
    if summary["physical_only_gaps"] != 7 or summary["unexplained_gaps"] != 0:
        errors.append("traceability recomputation: expected 7 justified gaps and 0 unexplained")
    _expect(
        errors,
        summary["audit_status_counts"]
        == {
            "JUSTIFIED_PHYSICAL_ONLY_NO_HOST_CARD": 7,
            "TRACED_HOST_REFERENCE_PHYSICAL_OPEN": 85,
        },
        "traceability recomputation: audit status counts mismatch",
    )
    _expect(
        errors,
        summary["physical_only_requirement_ids"] == sorted(GAP_JUSTIFICATIONS),
        "traceability recomputation: physical-only requirement IDs mismatch",
    )
    _expect(
        errors,
        summary["test_cards_total"] == 56
        and summary["host_cards"] == 28
        and summary["physical_cards_not_executed"] == 28
        and summary["all_test_cards_used"] is True
        and summary["verification_closure_open"] == 92
        and summary["physical_status_not_executed"] == 92,
        "traceability recomputation: test-card or closure counts mismatch",
    )
    return summary


# ---------------------------------------------------------------------------
# Independent reference SBOM recomputation
# ---------------------------------------------------------------------------


def _validate_sbom(
    project_root: Path,
    params: dict[str, Any],
    results: dict[str, Any],
    errors: list[str],
) -> dict[str, Any] | None:
    cfg = params.get("sbom")
    if not isinstance(cfg, dict):
        return None
    components: list[dict[str, str]] = []
    seen_ids: set[str] = set()
    duplicate = False

    def add_component(entry: dict[str, str]) -> None:
        nonlocal duplicate
        component_id = entry["component_id"]
        if component_id in seen_ids:
            duplicate = True
        seen_ids.add(component_id)
        components.append(entry)

    firmware_files: list[Path] = []
    for relative_dir in (str(cfg["firmware_include_dir"]), str(cfg["firmware_source_dir"])):
        directory = project_root / relative_dir
        if not directory.is_dir():
            errors.append(f"SBOM recomputation: missing firmware directory {relative_dir}")
            continue
        firmware_files.extend(
            path
            for path in sorted(directory.glob("*"))
            if path.is_file() and path.suffix in {".c", ".h"}
        )
    firmware_files.sort(key=lambda path: path.relative_to(project_root).as_posix())
    _expect(
        errors,
        len(firmware_files) == 26,
        f"SBOM recomputation: expected 26 firmware source files, found {len(firmware_files)}",
    )
    for index, path in enumerate(firmware_files, start=1):
        relative = path.relative_to(project_root).as_posix()
        first_lines = path.read_text(encoding="utf-8", errors="replace")[:400]
        license_name = "MIT" if "SPDX-License-Identifier: MIT" in first_lines else "UNSPECIFIED"
        add_component(
            {
                "component_id": f"CMP-FW-{index:02d}",
                "name": path.name,
                "category": "firmware_source",
                "version": str(params.get("revision")),
                "supplier": "Project02",
                "license": license_name,
                "source": relative,
                "status": "host_reference_source",
                "sha256": _sha256(path),
                "notes": (
                    "firmware C source hash for reference inventory; no target binary or target "
                    "build artifact"
                ),
            }
        )
    bridge_sources = [str(item) for item in cfg["bridge_sources"]]
    for index, relative in enumerate(bridge_sources, start=1):
        path = project_root / relative
        if not path.is_file():
            errors.append(f"SBOM recomputation: missing bridge source {relative}")
            continue
        add_component(
            {
                "component_id": f"CMP-BR-{index:02d}",
                "name": path.name,
                "category": "bridge_source",
                "version": str(params.get("revision")),
                "supplier": "Project02",
                "license": "MIT",
                "source": relative,
                "status": "host_only",
                "sha256": _sha256(path),
                "notes": (
                    "host-only C11 SIL feasibility bridge source; compiled in a temporary "
                    "directory, never committed as a binary"
                ),
            }
        )
    generator_rel = str(cfg["generator_source"])
    generator_path = project_root / generator_rel
    if generator_path.is_file():
        add_component(
            {
                "component_id": "CMP-GEN-01",
                "name": generator_path.name,
                "category": "generator",
                "version": str(params.get("revision")),
                "supplier": "Project02",
                "license": "MIT",
                "source": generator_rel,
                "status": "host_only",
                "sha256": _sha256(generator_path),
                "notes": "Python standard-library-only deterministic P11 analysis generator",
            }
        )
    else:
        errors.append(f"SBOM recomputation: missing generator {generator_rel}")
    for extra in cfg["extra_components"]:
        add_component(
            {
                "component_id": str(extra["component_id"]),
                "name": str(extra["name"]),
                "category": str(extra["category"]),
                "version": str(extra["version"]),
                "supplier": str(extra["supplier"]),
                "license": str(extra["license"]),
                "source": str(extra["source"]),
                "status": str(extra["status"]),
                "sha256": "",
                "notes": str(extra["notes"]),
            }
        )
    if duplicate:
        errors.append("SBOM recomputation: duplicate component_id")
    by_category: dict[str, int] = {}
    for row in components:
        category = row["category"]
        by_category[category] = by_category.get(category, 0) + 1
    by_status: dict[str, int] = {}
    for row in components:
        status = row["status"]
        by_status[status] = by_status.get(status, 0) + 1
    summary = {
        "component_count": len(components),
        "by_category": dict(sorted(by_category.items())),
        "by_status": dict(sorted(by_status.items())),
        "hashed_components": sum(1 for row in components if row["sha256"]),
        "firmware_source_components": len(firmware_files),
        "bridge_source_components": len(bridge_sources),
        "extra_components": len(cfg["extra_components"]),
        "supplier_qualified": False,
        "production_bom": False,
        "vulnerability_scan_executed": False,
        "license_audit_executed": False,
        "crypto_validation": False,
        "hardware_qualification_claimed": False,
    }
    csv_rows = _read_csv(
        project_root / DATA / "p11_sbom.csv",
        SBOM_COLUMNS,
        "data/p11_sbom.csv",
        errors,
    )
    if csv_rows is not None and csv_rows != components:
        errors.append("data/p11_sbom.csv: rows/hashes differ from SBOM recomputation")
    sbom_doc = _load_json_object(
        project_root / DATA / "p11_sbom.json", "data/p11_sbom.json", errors
    )
    expected_doc = {
        "schema_version": "1.0",
        "phase": "P11",
        "revision": str(params.get("revision")),
        "baseline_date": str(params.get("baseline_date")),
        "format": str(cfg["format"]),
        "status": str(cfg["status"]),
        "claim_status": CLAIM_STATUS,
        "supplier_qualified": False,
        "production_bom": False,
        "vulnerability_scan_executed": False,
        "license_audit_executed": False,
        "crypto_validation": False,
        "hardware_qualification_claimed": False,
        "component_count": len(components),
        "by_category": summary["by_category"],
        "by_status": summary["by_status"],
        "components": components,
        "notes": str(cfg["notes"]),
    }
    if sbom_doc is not None and sbom_doc != expected_doc:
        errors.append("data/p11_sbom.json: content differs from SBOM recomputation")
    block = results.get("sbom")
    if not isinstance(block, dict):
        errors.append("p11_analysis_results.json: missing sbom block")
    elif block != summary:
        errors.append("p11_analysis_results.json: sbom summary differs from recomputation")
    _expect(
        errors,
        summary["component_count"] == 39
        and summary["hashed_components"] == 29
        and summary["firmware_source_components"] == 26
        and summary["bridge_source_components"] == 2
        and summary["extra_components"] == 10,
        "SBOM recomputation: expected 39 components, 29 hashed, 26 firmware, 2 bridge, 10 extra",
    )
    _expect(
        errors,
        summary["by_category"]
        == {
            "bridge_source": 2,
            "dev_tool": 4,
            "firmware_source": 26,
            "generator": 1,
            "hardware": 5,
            "runtime": 1,
        },
        "SBOM recomputation: category counts mismatch",
    )
    for row in components:
        if row["category"] in {"firmware_source", "bridge_source", "generator"}:
            target = project_root / row["source"]
            if not target.is_file() or row["sha256"] != _sha256(target):
                errors.append(f"SBOM recomputation: source hash mismatch for {row['component_id']}")
        elif row["sha256"] != "":
            errors.append(
                f"SBOM recomputation: non-source component {row['component_id']} has hash"
            )
    return summary


# ---------------------------------------------------------------------------
# Independent host secure-update envelope recomputation
# ---------------------------------------------------------------------------


def _canonical(data: dict[str, Any]) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _reference_key(key_id: str, prefix: str) -> bytes:
    return hashlib.sha256(f"{prefix}{key_id}".encode("utf-8")).digest()


def _sign_header(header: dict[str, Any], key_id: str, domain: str, prefix: str) -> str:
    return hmac.new(
        _reference_key(key_id, prefix),
        domain.encode("utf-8") + _canonical(header),
        hashlib.sha256,
    ).hexdigest()


def _expected_update_envelope(
    cfg: dict[str, Any],
    *,
    version: int,
    slot: str,
    key_id: str,
    payload_label: str,
    recovery: bool = False,
    debug: bool = False,
) -> dict[str, Any]:
    payload = f"{payload_label}:v{version}".encode("utf-8")
    header: dict[str, Any] = {
        "envelope_type": "recovery" if recovery else "firmware",
        "version": int(version),
        "slot": slot,
        "key_id": key_id,
        "payload_sha256": hashlib.sha256(payload).hexdigest(),
        "payload_len": len(payload),
        "recovery": bool(recovery),
        "debug": bool(debug),
    }
    return {
        "format": str(cfg["format"]),
        "header": header,
        "payload_hex": payload.hex(),
        "signature": _sign_header(
            header,
            key_id,
            str(cfg["envelope_domain"]),
            str(cfg["key_material_prefix"]),
        ),
        "signature_reference": str(cfg["signature_reference"]),
    }


def _expected_rotation_envelope(
    cfg: dict[str, Any],
    *,
    old_key_id: str,
    new_key_id: str,
    valid_from_version: int,
    slot: str,
) -> dict[str, Any]:
    header: dict[str, Any] = {
        "envelope_type": "key_rotation",
        "version": int(valid_from_version),
        "valid_from_version": int(valid_from_version),
        "slot": slot,
        "key_id": old_key_id,
        "old_key_id": old_key_id,
        "new_key_id": new_key_id,
        "new_key_sha256": hashlib.sha256(
            _reference_key(new_key_id, str(cfg["key_material_prefix"]))
        ).hexdigest(),
    }
    return {
        "format": str(cfg["format"]),
        "header": header,
        "payload_hex": "",
        "signature": _sign_header(
            header,
            old_key_id,
            str(cfg["rotation_domain"]),
            str(cfg["key_material_prefix"]),
        ),
        "signature_reference": str(cfg["signature_reference"]),
    }


def _recompute_update_envelopes(
    project_root: Path, params: dict[str, Any], errors: list[str]
) -> dict[str, Any] | None:
    cfg = params.get("update")
    if not isinstance(cfg, dict):
        return None
    staging_slot = str(cfg["staging_slot"])
    active_slot = str(cfg["active_slot"])
    current_version = int(cfg["current_version"])
    rollback_floor = int(cfg["rollback_floor_version"])
    old_key = str(cfg["old_key"])
    active_key = str(cfg["active_key"])
    new_key = str(cfg["new_key"])
    payload_label = str(cfg["payload_label"])
    recovery_label = str(cfg["recovery_payload_label"])
    envelopes: dict[str, dict[str, Any]] = {}
    envelopes["valid_update_v4_b"] = _expected_update_envelope(
        cfg,
        version=current_version + 1,
        slot=staging_slot,
        key_id=active_key,
        payload_label=payload_label,
    )
    envelopes["valid_update_v3_b"] = _expected_update_envelope(
        cfg,
        version=current_version,
        slot=staging_slot,
        key_id=active_key,
        payload_label=payload_label,
    )
    envelopes["valid_recovery_v3_b"] = _expected_update_envelope(
        cfg,
        version=current_version,
        slot=staging_slot,
        key_id=active_key,
        payload_label=recovery_label,
        recovery=True,
    )
    envelopes["valid_rotation_key1_to_key2"] = _expected_rotation_envelope(
        cfg,
        old_key_id=active_key,
        new_key_id=new_key,
        valid_from_version=current_version + 1,
        slot=active_slot,
    )
    envelopes["valid_post_rotation_update_v4_b_key2"] = _expected_update_envelope(
        cfg,
        version=current_version + 1,
        slot=staging_slot,
        key_id=new_key,
        payload_label=payload_label,
    )
    corrupt = json.loads(json.dumps(envelopes["valid_update_v4_b"]))
    payload_bytes = bytearray(bytes.fromhex(str(corrupt["payload_hex"])))
    payload_bytes[-1] ^= 0x01
    corrupt["payload_hex"] = bytes(payload_bytes).hex()
    envelopes["corrupt_payload_update"] = corrupt
    truncated = json.loads(json.dumps(envelopes["valid_update_v4_b"]))
    full_payload = bytes.fromhex(str(truncated["payload_hex"]))
    truncated["payload_hex"] = full_payload[: max(1, len(full_payload) // 2)].hex()
    envelopes["truncated_payload_update"] = truncated
    unsigned = json.loads(json.dumps(envelopes["valid_update_v4_b"]))
    unsigned["signature"] = ""
    envelopes["unsigned_update"] = unsigned
    bad_sig = json.loads(json.dumps(envelopes["valid_update_v4_b"]))
    signature = str(bad_sig["signature"])
    bad_sig["signature"] = signature[:-1] + ("0" if signature[-1] != "0" else "1")
    envelopes["bad_signature_update"] = bad_sig
    envelopes["debug_update"] = _expected_update_envelope(
        cfg,
        version=current_version + 1,
        slot=staging_slot,
        key_id=active_key,
        payload_label=payload_label,
        debug=True,
    )
    envelopes["rollback_v1_b"] = _expected_update_envelope(
        cfg,
        version=rollback_floor - 1,
        slot=staging_slot,
        key_id=active_key,
        payload_label=payload_label,
    )
    envelopes["revoked_old_key_update"] = _expected_update_envelope(
        cfg,
        version=current_version + 1,
        slot=staging_slot,
        key_id=old_key,
        payload_label=payload_label,
    )
    envelopes["wrong_key_update"] = _expected_update_envelope(
        cfg,
        version=current_version + 1,
        slot=staging_slot,
        key_id="update-key-9",
        payload_label=payload_label,
    )
    envelopes["replay_old_key_update"] = _expected_update_envelope(
        cfg,
        version=current_version,
        slot=staging_slot,
        key_id=old_key,
        payload_label=payload_label,
    )
    envelopes["rotation_wrong_old_key"] = _expected_rotation_envelope(
        cfg,
        old_key_id="update-key-9",
        new_key_id=new_key,
        valid_from_version=current_version + 1,
        slot=active_slot,
    )
    rotation_bad_sig = json.loads(json.dumps(envelopes["valid_rotation_key1_to_key2"]))
    rotation_signature = str(rotation_bad_sig["signature"])
    rotation_bad_sig["signature"] = rotation_signature[:-1] + (
        "0" if rotation_signature[-1] != "0" else "1"
    )
    envelopes["rotation_bad_signature"] = rotation_bad_sig
    envelopes["malformed_envelope"] = {
        "format": str(cfg["format"]),
        "header": {"envelope_type": "firmware", "version": current_version + 1},
        "payload_hex": "zz",
        "signature": "",
        "signature_reference": str(cfg["signature_reference"]),
    }
    envelope_doc = {
        "schema_version": "1.0",
        "phase": "P11",
        "revision": str(params.get("revision")),
        "baseline_date": str(params.get("baseline_date")),
        "format": str(cfg["format"]),
        "status": "REFERENCE_UPDATE_ENVELOPES_STANDIN_NOT_VALIDATED",
        "signature_reference": str(cfg["signature_reference"]),
        "crypto_validation": False,
        "hardware_secure_boot_verified": False,
        "boot_time_measured": False,
        "envelope_count": len(envelopes),
        "envelopes": envelopes,
        "notes": [
            "Envelope signatures are HMAC-SHA256 reference stand-ins derived from public test "
            "material; they are not deployed secrets and not validated cryptography.",
            "No target bootloader, hardware secure boot, boot-time measurement or secure update "
            "execution is claimed.",
        ],
    }
    actual_doc = _load_json_object(
        project_root / DATA / "p11_update_envelopes.json",
        "data/p11_update_envelopes.json",
        errors,
    )
    if actual_doc is not None and actual_doc != envelope_doc:
        errors.append(
            "data/p11_update_envelopes.json: content/signatures differ from parameters recomputation"
        )
    if len(envelopes) != 17:
        errors.append(f"update envelopes: expected 17 envelopes, found {len(envelopes)}")
    return envelopes


def _verify_rotation_envelope(
    envelope: dict[str, Any],
    *,
    active_key_id: str,
    revoked_keys: Sequence[str],
    rollback_floor: int,
    active_slot: str,
    cfg: dict[str, Any],
) -> dict[str, Any]:
    header = envelope.get("header")
    signature = envelope.get("signature", "")
    unsigned = not isinstance(signature, str) or signature == ""
    key_id = str(header.get("key_id", "")) if isinstance(header, dict) else ""
    old_key_id = str(header.get("old_key_id", "")) if isinstance(header, dict) else ""
    new_key_id = str(header.get("new_key_id", "")) if isinstance(header, dict) else ""
    valid_from = 0
    if isinstance(header, dict):
        try:
            valid_from = int(header.get("valid_from_version", 0))
        except (TypeError, ValueError):
            valid_from = 0
    prefix = str(cfg["key_material_prefix"])
    rotation_domain = str(cfg["rotation_domain"])
    required_ok = bool(
        isinstance(header, dict)
        and header.get("envelope_type") == "key_rotation"
        and key_id == old_key_id
        and bool(old_key_id)
        and bool(new_key_id)
        and valid_from > 0
    )
    new_key_hash_ok = bool(
        isinstance(header, dict)
        and header.get("new_key_sha256")
        == hashlib.sha256(_reference_key(new_key_id, prefix)).hexdigest()
    )
    header_dict: dict[str, Any] = header if isinstance(header, dict) else {}
    expected_sig = (
        _sign_header(header_dict, old_key_id, rotation_domain, prefix) if required_ok else ""
    )
    signature_ok = bool(
        not unsigned
        and isinstance(signature, str)
        and required_ok
        and hmac.compare_digest(signature, expected_sig)
    )
    version_ok = required_ok and valid_from >= rollback_floor
    revoked = old_key_id in revoked_keys
    key_active = bool(old_key_id == active_key_id and not revoked)
    reason = "KEY_ROTATION_ACCEPTED"
    decision = "KEY_ROTATION_ACCEPTED"
    if not required_ok:
        reason = "MALFORMED_ENVELOPE_REJECTED"
    elif unsigned:
        reason = "UNSIGNED_ENVELOPE_REJECTED"
    elif revoked:
        reason = "REVOKED_KEY_REJECTED"
    elif old_key_id != active_key_id:
        reason = "ROTATION_OLD_KEY_REJECTED"
    elif not new_key_hash_ok:
        reason = "ROTATION_NEW_KEY_HASH_MISMATCH"
    elif not signature_ok:
        reason = "ROTATION_SIGNATURE_REJECTED"
    elif not version_ok:
        reason = "ROLLBACK_REJECTED"
    accepted = reason == "KEY_ROTATION_ACCEPTED"
    if not accepted:
        decision = "REJECTED"
    return {
        "decision": decision,
        "reason": reason,
        "hash_ok": new_key_hash_ok,
        "signature_ok": signature_ok,
        "unsigned": unsigned,
        "version_ok": version_ok,
        "key_active": key_active,
        "revoked": revoked,
        "debug_path": False,
        "version": valid_from,
        "slot": "-",
        "key_id": old_key_id,
        "accepted": accepted,
        "active_slot_after": active_slot,
        "recovery_mode": "NORMAL",
        "signature_reference": str(cfg["signature_reference"]),
    }


def _verify_update_envelope(
    envelope: dict[str, Any],
    *,
    active_key_id: str,
    revoked_keys: Sequence[str],
    rollback_floor: int,
    active_slot: str,
    cfg: dict[str, Any],
) -> dict[str, Any]:
    header_value = envelope.get("header")
    header: dict[str, Any] = header_value if isinstance(header_value, dict) else {}
    if header.get("envelope_type") == "key_rotation":
        return _verify_rotation_envelope(
            envelope,
            active_key_id=active_key_id,
            revoked_keys=revoked_keys,
            rollback_floor=rollback_floor,
            active_slot=active_slot,
            cfg=cfg,
        )
    payload_hex = envelope.get("payload_hex", "")
    signature = envelope.get("signature", "")
    unsigned = not isinstance(signature, str) or signature == ""
    payload = b""
    payload_hex_ok = isinstance(payload_hex, str) and bool(payload_hex)
    if payload_hex_ok:
        try:
            payload = bytes.fromhex(str(payload_hex))
        except ValueError:
            payload_hex_ok = False
    header_ok = bool(
        header
        and header.get("envelope_type") in {"firmware", "recovery"}
        and isinstance(header.get("version"), int)
        and isinstance(header.get("slot"), str)
        and bool(header.get("slot"))
        and isinstance(header.get("key_id"), str)
        and bool(header.get("key_id"))
        and isinstance(header.get("payload_sha256"), str)
        and isinstance(header.get("payload_len"), int)
        and isinstance(header.get("recovery"), bool)
        and isinstance(header.get("debug"), bool)
    )
    malformed = not (payload_hex_ok and header_ok and len(payload) > 0)
    computed_hash = hashlib.sha256(payload).hexdigest()
    hash_ok = bool(
        not malformed
        and computed_hash == header.get("payload_sha256")
        and len(payload) == header.get("payload_len")
    )
    key_id = str(header.get("key_id", ""))
    signature_ok = bool(
        not malformed
        and not unsigned
        and isinstance(signature, str)
        and hmac.compare_digest(
            signature,
            _sign_header(
                header,
                key_id,
                str(cfg["envelope_domain"]),
                str(cfg["key_material_prefix"]),
            ),
        )
    )
    try:
        version = int(header.get("version", 0))
    except (TypeError, ValueError):
        version = 0
    version_ok = bool(not malformed and version >= rollback_floor)
    revoked = key_id in revoked_keys
    key_active = bool(key_id == active_key_id and not revoked)
    debug_path = bool(header.get("debug", False))
    slot = str(header.get("slot", ""))
    reason = "ACCEPTED"
    if malformed:
        reason = "MALFORMED_ENVELOPE_REJECTED"
    elif debug_path:
        reason = "DEBUG_PATH_REJECTED"
    elif unsigned:
        reason = "UNSIGNED_ENVELOPE_REJECTED"
    elif not hash_ok:
        reason = "HASH_MISMATCH"
    elif revoked:
        reason = "REVOKED_KEY_REJECTED"
    elif not key_active:
        reason = "WRONG_KEY_REJECTED"
    elif not signature_ok:
        reason = "INVALID_SIGNATURE"
    elif not version_ok:
        reason = "ROLLBACK_REJECTED"
    accepted = reason == "ACCEPTED"
    recovery = bool(header.get("recovery", False)) if header_ok else False
    if accepted:
        decision = "RECOVERY_ACCEPTED" if recovery else "UPDATE_ACCEPTED"
        recovery_mode = "SAFE_LOCKED_RECOVERY" if recovery else "NORMAL"
        active_slot_after = slot
    else:
        decision = "REJECTED"
        recovery_mode = "SAFE_LOCKED_RECOVERY" if recovery else "PREVIOUS_KNOWN_GOOD"
        active_slot_after = active_slot
    return {
        "decision": decision,
        "reason": reason,
        "hash_ok": hash_ok,
        "signature_ok": signature_ok,
        "unsigned": unsigned,
        "version_ok": version_ok,
        "key_active": key_active,
        "revoked": revoked,
        "debug_path": debug_path,
        "version": version,
        "slot": slot,
        "key_id": key_id,
        "accepted": accepted,
        "active_slot_after": active_slot_after,
        "recovery_mode": recovery_mode,
        "signature_reference": str(cfg["signature_reference"]),
    }


def _update_scenario_specs(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    active_slot = str(cfg["active_slot"])
    staging_slot = str(cfg["staging_slot"])
    active_key = str(cfg["active_key"])
    new_key = str(cfg["new_key"])
    revoked_base = [str(item) for item in cfg["revoked_keys"]]
    post_rotation_revoked = sorted(set(revoked_base + [active_key]))
    return [
        {
            "scenario_id": "UP-01_valid_update_accepted",
            "checks": [
                (
                    "UP-01-1",
                    "valid_update_v4_b",
                    active_key,
                    revoked_base,
                    active_slot,
                    True,
                    "ACCEPTED",
                    "UPDATE_ACCEPTED",
                    staging_slot,
                )
            ],
        },
        {
            "scenario_id": "UP-02_valid_recovery_accepted",
            "checks": [
                (
                    "UP-02-1",
                    "valid_recovery_v3_b",
                    active_key,
                    revoked_base,
                    active_slot,
                    True,
                    "ACCEPTED",
                    "RECOVERY_ACCEPTED",
                    staging_slot,
                )
            ],
        },
        {
            "scenario_id": "UP-03_valid_current_version_staging_accepted",
            "checks": [
                (
                    "UP-03-1",
                    "valid_update_v3_b",
                    active_key,
                    revoked_base,
                    active_slot,
                    True,
                    "ACCEPTED",
                    "UPDATE_ACCEPTED",
                    staging_slot,
                )
            ],
        },
        {
            "scenario_id": "UP-04_key_rotation_accepted",
            "checks": [
                (
                    "UP-04-1",
                    "valid_rotation_key1_to_key2",
                    active_key,
                    revoked_base,
                    active_slot,
                    True,
                    "KEY_ROTATION_ACCEPTED",
                    "KEY_ROTATION_ACCEPTED",
                    active_slot,
                )
            ],
        },
        {
            "scenario_id": "UP-05_post_rotation_update_accepted",
            "checks": [
                (
                    "UP-05-1",
                    "valid_post_rotation_update_v4_b_key2",
                    new_key,
                    post_rotation_revoked,
                    active_slot,
                    True,
                    "ACCEPTED",
                    "UPDATE_ACCEPTED",
                    staging_slot,
                )
            ],
        },
        {
            "scenario_id": "UP-06_tampered_payload_rejected",
            "checks": [
                (
                    "UP-06-1",
                    "corrupt_payload_update",
                    active_key,
                    revoked_base,
                    active_slot,
                    False,
                    "HASH_MISMATCH",
                    "REJECTED",
                    active_slot,
                ),
                (
                    "UP-06-2",
                    "truncated_payload_update",
                    active_key,
                    revoked_base,
                    active_slot,
                    False,
                    "HASH_MISMATCH",
                    "REJECTED",
                    active_slot,
                ),
            ],
        },
        {
            "scenario_id": "UP-07_unsigned_and_bad_signature_rejected",
            "checks": [
                (
                    "UP-07-1",
                    "unsigned_update",
                    active_key,
                    revoked_base,
                    active_slot,
                    False,
                    "UNSIGNED_ENVELOPE_REJECTED",
                    "REJECTED",
                    active_slot,
                ),
                (
                    "UP-07-2",
                    "bad_signature_update",
                    active_key,
                    revoked_base,
                    active_slot,
                    False,
                    "INVALID_SIGNATURE",
                    "REJECTED",
                    active_slot,
                ),
            ],
        },
        {
            "scenario_id": "UP-08_rollback_and_debug_rejected",
            "checks": [
                (
                    "UP-08-1",
                    "rollback_v1_b",
                    active_key,
                    revoked_base,
                    active_slot,
                    False,
                    "ROLLBACK_REJECTED",
                    "REJECTED",
                    active_slot,
                ),
                (
                    "UP-08-2",
                    "debug_update",
                    active_key,
                    revoked_base,
                    active_slot,
                    False,
                    "DEBUG_PATH_REJECTED",
                    "REJECTED",
                    active_slot,
                ),
            ],
        },
        {
            "scenario_id": "UP-09_revoked_and_wrong_key_rejected",
            "checks": [
                (
                    "UP-09-1",
                    "revoked_old_key_update",
                    active_key,
                    revoked_base,
                    active_slot,
                    False,
                    "REVOKED_KEY_REJECTED",
                    "REJECTED",
                    active_slot,
                ),
                (
                    "UP-09-2",
                    "wrong_key_update",
                    active_key,
                    revoked_base,
                    active_slot,
                    False,
                    "WRONG_KEY_REJECTED",
                    "REJECTED",
                    active_slot,
                ),
            ],
        },
        {
            "scenario_id": "UP-10_rotation_rejected",
            "checks": [
                (
                    "UP-10-1",
                    "rotation_wrong_old_key",
                    active_key,
                    revoked_base,
                    active_slot,
                    False,
                    "ROTATION_OLD_KEY_REJECTED",
                    "REJECTED",
                    active_slot,
                ),
                (
                    "UP-10-2",
                    "rotation_bad_signature",
                    active_key,
                    revoked_base,
                    active_slot,
                    False,
                    "ROTATION_SIGNATURE_REJECTED",
                    "REJECTED",
                    active_slot,
                ),
            ],
        },
        {
            "scenario_id": "UP-11_malformed_rejected",
            "checks": [
                (
                    "UP-11-1",
                    "malformed_envelope",
                    active_key,
                    revoked_base,
                    active_slot,
                    False,
                    "MALFORMED_ENVELOPE_REJECTED",
                    "REJECTED",
                    active_slot,
                )
            ],
        },
        {
            "scenario_id": "UP-12_post_rotation_replay_rejected",
            "checks": [
                (
                    "UP-12-1",
                    "replay_old_key_update",
                    new_key,
                    post_rotation_revoked,
                    active_slot,
                    False,
                    "REVOKED_KEY_REJECTED",
                    "REJECTED",
                    active_slot,
                )
            ],
        },
    ]


def _validate_update_verification(
    project_root: Path,
    params: dict[str, Any],
    results: dict[str, Any],
    errors: list[str],
) -> dict[str, Any] | None:
    cfg = params.get("update")
    envelopes = _recompute_update_envelopes(project_root, params, errors)
    if not isinstance(cfg, dict) or envelopes is None:
        return None
    active_slot = str(cfg["active_slot"])
    staging_slot = str(cfg["staging_slot"])
    rollback_floor = int(cfg["rollback_floor_version"])
    old_key = str(cfg["old_key"])
    active_key = str(cfg["active_key"])
    new_key = str(cfg["new_key"])
    revoked_base = [str(item) for item in cfg["revoked_keys"]]
    post_rotation_revoked = sorted(set(revoked_base + [active_key]))
    specs = _update_scenario_specs(cfg)
    rows: list[dict[str, str]] = []
    scenario_ids: list[str] = []
    accepted_count = 0
    rejected_count = 0
    passed_count = 0
    reason_counts: dict[str, int] = {}
    for spec in specs:
        scenario_id = str(spec["scenario_id"])
        scenario_ids.append(scenario_id)
        for (
            check_id,
            envelope_label,
            active_key_id,
            revoked_keys,
            scenario_active_slot,
            expected_accepted,
            expected_reason,
            expected_decision,
            expected_active_slot_after,
        ) in spec["checks"]:
            envelope = envelopes[str(envelope_label)]
            verification = _verify_update_envelope(
                envelope,
                active_key_id=str(active_key_id),
                revoked_keys=list(revoked_keys),
                rollback_floor=rollback_floor,
                active_slot=str(scenario_active_slot),
                cfg=cfg,
            )
            header_value = envelope.get("header")
            header: dict[str, Any] = header_value if isinstance(header_value, dict) else {}
            envelope_type = str(header.get("envelope_type", "malformed"))
            passes = bool(
                verification["accepted"] is expected_accepted
                and verification["reason"] == expected_reason
                and verification["decision"] == expected_decision
                and verification["active_slot_after"] == expected_active_slot_after
                and (
                    verification["accepted"]
                    or verification["active_slot_after"] == scenario_active_slot
                )
            )
            accepted = bool(verification["accepted"])
            passed = bool(passes)
            if accepted:
                accepted_count += 1
            else:
                rejected_count += 1
            if passed:
                passed_count += 1
            reason_counts[str(verification["reason"])] = (
                reason_counts.get(str(verification["reason"]), 0) + 1
            )
            rows.append(
                {
                    "scenario_id": scenario_id,
                    "check_id": str(check_id),
                    "envelope_type": envelope_type,
                    "envelope_label": str(envelope_label),
                    "version": str(verification["version"]),
                    "key_id": str(verification["key_id"]),
                    "slot": str(verification["slot"]),
                    "hash_ok": _bool(bool(verification["hash_ok"])),
                    "signature_ok": _bool(bool(verification["signature_ok"])),
                    "unsigned": _bool(bool(verification["unsigned"])),
                    "version_ok": _bool(bool(verification["version_ok"])),
                    "key_active": _bool(bool(verification["key_active"])),
                    "revoked": _bool(bool(verification["revoked"])),
                    "debug_path": _bool(bool(verification["debug_path"])),
                    "decision": str(verification["decision"]),
                    "reason": str(verification["reason"]),
                    "accepted": _bool(accepted),
                    "active_slot_after": str(verification["active_slot_after"]),
                    "recovery_mode": str(verification["recovery_mode"]),
                    "signature_reference": str(verification["signature_reference"]),
                    "passes": _bool(passed),
                }
            )
    summary: dict[str, Any] = {
        "scenario_count": len(scenario_ids),
        "scenario_ids": scenario_ids,
        "verification_rows": len(rows),
        "accepted_rows": accepted_count,
        "rejected_rows": rejected_count,
        "passed_rows": passed_count,
        "failed_rows": len(rows) - passed_count,
        "all_passed": passed_count == len(rows),
        "reason_counts": dict(sorted(reason_counts.items())),
        "envelope_count": len(envelopes),
        "active_slot_initial": active_slot,
        "staging_slot": staging_slot,
        "active_key_initial": active_key,
        "rotation_new_key": new_key,
        "revoked_keys_initial": revoked_base,
        "revoked_keys_after_rotation": post_rotation_revoked,
        "rollback_floor_version": rollback_floor,
        "current_version": int(cfg["current_version"]),
        "signature_reference": str(cfg["signature_reference"]),
        "crypto_validation": False,
        "hardware_secure_boot_verified": False,
        "boot_time_measured": False,
        "secure_boot_claim": False,
        "host_reference_only": True,
    }
    csv_rows = _read_csv(
        project_root / DATA / "p11_update_verification.csv",
        UPDATE_COLUMNS,
        "data/p11_update_verification.csv",
        errors,
    )
    if csv_rows is not None and csv_rows != rows:
        errors.append(
            "data/p11_update_verification.csv: rows/decisions differ from verifier recomputation"
        )
    block = results.get("update_verification")
    if not isinstance(block, dict):
        errors.append("p11_analysis_results.json: missing update_verification block")
    elif block != summary:
        errors.append(
            "p11_analysis_results.json: update_verification summary differs from recomputation"
        )
    _expect(
        errors,
        len(specs) == 12
        and len(rows) == 17
        and accepted_count == 5
        and rejected_count == 12
        and passed_count == 17
        and summary["all_passed"] is True,
        "update verification recomputation: expected 12 scenarios, 17 rows, 5 accepted, 12 rejected",
    )
    _expect(
        errors,
        summary["signature_reference"] == "REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED"
        and summary["crypto_validation"] is False
        and summary["hardware_secure_boot_verified"] is False
        and summary["boot_time_measured"] is False
        and summary["secure_boot_claim"] is False,
        "update verification recomputation: reference/claim flags mismatch",
    )
    _expect(
        errors,
        all(
            row["signature_reference"] == "REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED"
            and row["passes"] == "true"
            for row in rows
        ),
        "update verification recomputation: a row lacks reference marker or did not pass",
    )
    _expect(
        errors,
        old_key in revoked_base and active_key not in revoked_base and old_key != active_key,
        "update verification recomputation: key policy mismatch",
    )
    return summary


# ---------------------------------------------------------------------------
# Host-only C SIL bridge results validation
# ---------------------------------------------------------------------------


def _validate_bridge_results(
    project_root: Path,
    params: dict[str, Any],
    results: dict[str, Any],
    errors: list[str],
) -> dict[str, Any] | None:
    cfg = params.get("bridge")
    if not isinstance(cfg, dict):
        return None
    bundle = _load_json_object(
        project_root / DATA / "p11_sil_bridge_results.json",
        "data/p11_sil_bridge_results.json",
        errors,
    )
    if bundle is None:
        return None
    _expect(
        errors,
        bundle.get("schema_version") == "1.0"
        and bundle.get("phase") == "P11"
        and bundle.get("revision") == params.get("revision")
        and bundle.get("baseline_date") == params.get("baseline_date")
        and bundle.get("status") == BRIDGE_STATUS
        and bundle.get("claim_status") == CLAIM_STATUS
        and bundle.get("release_authority") == RELEASE_AUTHORITY,
        "p11_sil_bridge_results.json: top-level metadata mismatch",
    )
    summary = bundle.get("summary")
    scenarios = bundle.get("scenarios")
    if not isinstance(summary, dict) or not isinstance(scenarios, list):
        errors.append("p11_sil_bridge_results.json: missing summary or scenarios")
        return None
    _expect(
        errors,
        results.get("sil_bridge") == summary,
        "p11_analysis_results.json: sil_bridge summary differs from bridge results",
    )
    expected_summary: dict[str, Any] = {
        "scenario_count": 8,
        "passed": 8,
        "failed": 0,
        "all_passed": True,
        "total_steps": 44,
        "bridge_status": BRIDGE_STATUS,
        "host_only": True,
        "target_build_executed": False,
        "target_toolchain_used": False,
        "hardware_sil_executed": False,
        "hil_executed": False,
        "bench_or_field_evidence": "NONE",
        "physical_execution": "NOT_EXECUTED",
        "crypto_validation": False,
        "gcc_flags": list(cfg["gcc_flags"]),
        "start_time_us": int(cfg["start_time_us"]),
        "step_us": int(cfg["step_us"]),
        "nominal_target_cell": int(cfg["nominal_target_cell"]),
        "nominal_expected_states": list(cfg["nominal_expected_states"]),
        "nominal_expected_release_count": int(cfg["nominal_expected_release_count"]),
        "nominal_expected_latched_mask": int(cfg["nominal_expected_latched_mask"]),
        "ctypes_loaded": True,
        "compiler_version_embedded": False,
        "stack_usage_embedded": False,
    }
    for key, expected in expected_summary.items():
        if summary.get(key) != expected:
            errors.append(f"p11_sil_bridge_results.json: summary.{key} must be {expected!r}")
    _expect(
        errors,
        "-std=c11" in summary.get("gcc_flags", []) and "-Werror" in summary.get("gcc_flags", []),
        "p11_sil_bridge_results.json: strict C11 flags missing",
    )
    bridge_sources_expected = [
        {
            "path": str(relative),
            "sha256": _sha256(project_root / str(relative))
            if (project_root / str(relative)).is_file()
            else "",
        }
        for relative in params["sbom"]["bridge_sources"]
    ]
    firmware_sources_expected = [
        {
            "path": str(relative),
            "sha256": _sha256(project_root / str(relative))
            if (project_root / str(relative)).is_file()
            else "",
        }
        for relative in cfg["firmware_sources"]
    ]
    _expect(
        errors,
        summary.get("bridge_sources") == bridge_sources_expected,
        "p11_sil_bridge_results.json: bridge source hashes mismatch",
    )
    _expect(
        errors,
        summary.get("firmware_sources") == firmware_sources_expected,
        "p11_sil_bridge_results.json: firmware source hashes mismatch",
    )
    expected_ids = [
        "BR-01_nominal_release_cell2",
        "BR-02_approval_expiry_denied",
        "BR-03_approval_denied",
        "BR-04_estop_in_armed",
        "BR-05_tamper_fault_and_service_reset",
        "BR-06_same_cell_rearm_denied_site_guard",
        "BR-07_wrong_cell_lost_during_pulse",
        "BR-08_stale_approval_age_interlock_denied",
    ]
    actual_ids = [
        str(scenario.get("scenario_id")) for scenario in scenarios if isinstance(scenario, dict)
    ]
    _expect(
        errors,
        actual_ids == expected_ids,
        "p11_sil_bridge_results.json: scenario IDs/order mismatch",
    )
    total_steps = 0
    summary_rows: list[dict[str, str]] = []
    for scenario in scenarios:
        if not isinstance(scenario, dict):
            errors.append("p11_sil_bridge_results.json: scenario must be an object")
            continue
        scenario_id = str(scenario.get("scenario_id"))
        steps = scenario.get("steps")
        if not isinstance(steps, list) or not steps:
            errors.append(f"bridge {scenario_id}: missing steps")
            continue
        _expect(
            errors,
            scenario.get("passes") is True
            and scenario.get("step_count") == len(steps)
            and scenario.get("final_mismatches") == [],
            f"bridge {scenario_id}: scenario did not pass cleanly",
        )
        total_steps += len(steps)
        expected_states: list[int] = []
        actual_states: list[int] = []
        for index, step in enumerate(steps, start=1):
            if not isinstance(step, dict):
                errors.append(f"bridge {scenario_id}: step {index} must be an object")
                continue
            actual = step.get("actual")
            expected = step.get("expected")
            if not isinstance(actual, dict) or not isinstance(expected, dict):
                errors.append(f"bridge {scenario_id}: step {index} missing actual/expected")
                continue
            mismatches = [key for key, value in expected.items() if actual.get(key) != value]
            _expect(
                errors,
                step.get("step") == index
                and step.get("passes") is True
                and step.get("mismatches") == []
                and not mismatches,
                f"bridge {scenario_id}: step {index} expected/actual mismatch",
            )
            expected_states.append(int(expected["state"]))
            actual_states.append(int(actual["state"]))
        _expect(
            errors,
            scenario.get("expected_states") == expected_states
            and scenario.get("actual_states") == actual_states
            and expected_states == actual_states,
            f"bridge {scenario_id}: state sequence mismatch",
        )
        final_actual = scenario.get("final_actual")
        expected_final = scenario.get("expected_final")
        if isinstance(final_actual, dict) and isinstance(expected_final, dict):
            final_mismatches = [
                key for key, value in expected_final.items() if final_actual.get(key) != value
            ]
            _expect(
                errors,
                not final_mismatches and scenario.get("final_mismatches") == [],
                f"bridge {scenario_id}: final state mismatch",
            )
            summary_rows.append(
                {
                    "scenario_id": scenario_id,
                    "title": str(scenario.get("title", "")),
                    "steps": str(len(steps)),
                    "expected_states": "; ".join(str(value) for value in expected_states),
                    "actual_states": "; ".join(str(value) for value in actual_states),
                    "expected_release_count": str(expected_final.get("release_count", "")),
                    "actual_release_count": str(final_actual.get("release_count", "")),
                    "expected_deny_reason": str(expected_final.get("deny_reason", "")),
                    "actual_deny_reason": str(final_actual.get("deny_reason", "")),
                    "expected_fault_reason": str(expected_final.get("fault_reason", "")),
                    "actual_fault_reason": str(final_actual.get("fault_reason", "")),
                    "expected_latched_mask": str(expected_final.get("latched_mask", "")),
                    "actual_latched_mask": str(final_actual.get("latched_mask", "")),
                    "final_rail_powered": _bool(bool(final_actual.get("rail_powered", False))),
                    "final_any_driver_on": _bool(bool(final_actual.get("any_driver_on", False))),
                    "passes": _bool(bool(scenario.get("passes"))),
                }
            )
        else:
            errors.append(f"bridge {scenario_id}: missing final actual/expected")
    _expect(
        errors,
        total_steps == 44 and len(scenarios) == 8,
        f"bridge recomputation: expected 8 scenarios / 44 steps, found {len(scenarios)}/{total_steps}",
    )
    csv_rows = _read_csv(
        project_root / DATA / "p11_sil_bridge_summary.csv",
        BRIDGE_SUMMARY_COLUMNS,
        "data/p11_sil_bridge_summary.csv",
        errors,
    )
    if csv_rows is not None and csv_rows != summary_rows:
        errors.append("data/p11_sil_bridge_summary.csv: rows differ from bridge results")
    if total_steps != summary.get("total_steps"):
        errors.append("p11_sil_bridge_results.json: total_steps mismatch")
    # The bridge keeps the single placement gate: the generated source must not call energy HAL.
    bridge_c = project_root / BRIDGE / "p11_bridge.c"
    if bridge_c.is_file():
        energy_lines = [
            line.strip()
            for line in bridge_c.read_text(encoding="utf-8", errors="replace").splitlines()
            if CALL_RE.search(line) and not line.strip().startswith(("//", "*", "/*"))
        ]
        _expect(
            errors,
            not energy_lines,
            "bridge/p11_bridge.c: bridge adds a direct latch/cell energy call",
        )
    return summary


# ---------------------------------------------------------------------------
# P0-P10 artifact index and P11 release manifest recomputation
# ---------------------------------------------------------------------------


def _collect_index_files(
    project_root: Path, params: dict[str, Any], errors: list[str]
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
    project_root: Path, params: dict[str, Any], errors: list[str]
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cfg = params["artifact_index"]
    files = _collect_index_files(project_root, params, errors)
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
        bucket["entries"] = int(bucket["entries"]) + 1
        bucket["total_bytes"] = int(bucket["total_bytes"]) + size
        lines_value = bucket["lines"]
        if isinstance(lines_value, list):
            lines_value.append(f"{digest}  {relative}\n")
    phase_digests: list[dict[str, Any]] = []
    for phase in [str(item) for item in cfg["phases"]]:
        bucket = by_phase.get(phase, {"entries": 0, "total_bytes": 0, "lines": []})
        lines_value = bucket["lines"]
        digest = (
            _sha256_bytes("".join(lines_value).encode("utf-8"))
            if isinstance(lines_value, list)
            else ""
        )
        phase_digests.append(
            {
                "phase": phase,
                "entries": int(bucket["entries"]),
                "total_bytes": int(bucket["total_bytes"]),
                "digest_sha256": digest,
            }
        )
    index_digest = _sha256_bytes("".join(byte_lines).encode("utf-8"))
    summary: dict[str, Any] = {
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
    trace_summary: dict[str, Any],
    sbom_summary: dict[str, Any],
    update_summary: dict[str, Any],
    bridge_summary: dict[str, Any],
    errors: list[str],
) -> dict[str, Any] | None:
    rows, summary = _compute_index(project_root, params, errors)
    if len(rows) != EXPECTED_INDEX_ENTRIES:
        errors.append(
            f"artifact index: expected {EXPECTED_INDEX_ENTRIES} entries, found {len(rows)}"
        )
    if summary["total_bytes"] != EXPECTED_INDEX_TOTAL_BYTES:
        errors.append(
            "artifact index: expected total bytes "
            f"{EXPECTED_INDEX_TOTAL_BYTES}, found {summary['total_bytes']}"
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
        project_root / DATA / "p11_artifact_index.csv",
        ARTIFACT_COLUMNS,
        "data/p11_artifact_index.csv",
        errors,
    )
    if csv_rows is not None:
        expected_csv = [
            {column: _csv_value(row[column]) for column in ARTIFACT_COLUMNS} for row in rows
        ]
        if csv_rows != expected_csv:
            errors.append(
                "data/p11_artifact_index.csv: rows/hashes differ from P0-P10 recomputation"
            )
    block = results.get("artifact_index")
    if not isinstance(block, dict):
        errors.append("p11_analysis_results.json: missing artifact_index block")
    elif block != summary:
        errors.append("p11_analysis_results.json: artifact_index block differs from recomputation")
    index_path = project_root / DATA / "p11_artifact_index.csv"
    referenced = [
        "00-program-management/traceability/traceability_matrix.csv",
        "01-requirements/system-requirements/system_requirements.md",
        "01-requirements/software-requirements/software_requirements.md",
        "01-requirements/safety-requirements/safety_requirements.md",
        "02-architecture/traceability/component_traceability.csv",
        "09-verification-and-validation/data/p9_requirement_coverage.csv",
        "09-verification-and-validation/data/p9_test_cards.csv",
        "09-verification-and-validation/data/p9_analysis_results.json",
        "09-verification-and-validation/data/p9_boundary_scan.json",
        "10-safety-security-and-compliance/data/p10_analysis_results.json",
        "10-safety-security-and-compliance/data/p10_boundary_scan.json",
        "10-safety-security-and-compliance/release/p10_release_manifest.json",
    ]
    expected_manifest: dict[str, Any] = {
        "schema_version": "1.0",
        "phase": "P11",
        "revision": str(params["revision"]),
        "baseline_date": str(params["baseline_date"]),
        "status": str(params["status"]),
        "disposition": str(params["disposition"]),
        "overall": OVERALL,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "flags": dict(EXPECTED_FLAGS),
        "artifact_index": {
            "path": "13-assurance-hardening/data/p11_artifact_index.csv",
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
            "traceability_requirements": int(trace_summary["requirements_total"]),
            "traceability_host_card_mapped": int(trace_summary["host_card_mapped"]),
            "traceability_physical_only_gaps": int(trace_summary["physical_only_gaps"]),
            "traceability_unexplained_gaps": int(trace_summary["unexplained_gaps"]),
            "traceability_sys": int(trace_summary["sys_total"]),
            "traceability_swr": int(trace_summary["swr_total"]),
            "traceability_saf": int(trace_summary["saf_total"]),
            "sbom_components": int(sbom_summary["component_count"]),
            "update_scenarios": int(update_summary["scenario_count"]),
            "update_verification_rows": int(update_summary["verification_rows"]),
            "update_accepted_rows": int(update_summary["accepted_rows"]),
            "update_rejected_rows": int(update_summary["rejected_rows"]),
            "bridge_scenarios": int(bridge_summary["scenario_count"]),
            "bridge_scenarios_passed": int(bridge_summary["passed"]),
            "physical_cards_not_executed": int(trace_summary["physical_cards_not_executed"]),
            "artifact_index_entries": int(summary["entries"]),
        },
        "notes": [
            "Operational release is not authorized; this manifest records a host-reference "
            "assurance hardening baseline only.",
            "No certification, compliance, target-build, hardware secure-boot, "
            "cryptographic-validation, bench, HIL, environmental, EMC, drop or field evidence "
            "is claimed.",
            "P0-P10 artifact hashes are computed from phase directories only; P11 outputs, "
            "toolchain scripts, top-level programme documents and evidence summaries are "
            "outside the index.",
            "The reference update verifier uses HMAC-SHA256 stand-in signatures on public test "
            "material only; it is not validated cryptography and no boot time was measured.",
        ],
    }
    manifest_path = project_root / RELEASE / "p11_release_manifest.json"
    manifest = _load_json_object(manifest_path, "release/p11_release_manifest.json", errors)
    if manifest is not None and manifest != expected_manifest:
        errors.append(
            "release/p11_release_manifest.json: content differs from independent recomputation"
        )
    manifest_sha = _sha256(manifest_path) if manifest_path.is_file() else ""
    results_manifest = results.get("release_manifest")
    expected_results_manifest = {
        "path": "13-assurance-hardening/release/p11_release_manifest.json",
        "sha256": manifest_sha,
        "entry_count": int(summary["entries"]),
        "total_bytes": int(summary["total_bytes"]),
        "overall": OVERALL,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
    }
    if results_manifest != expected_results_manifest:
        errors.append("p11_analysis_results.json: release_manifest block differs from manifest")
    return {
        "rows": rows,
        "summary": summary,
        "manifest": manifest,
        "manifest_sha": manifest_sha,
    }


# ---------------------------------------------------------------------------
# Boundary scan validation and forbidden identifier scan
# ---------------------------------------------------------------------------


def _expected_scanned_p11_files(project_root: Path, params: dict[str, Any]) -> list[str]:
    cfg = params["boundary"]
    extensions = {str(item).lower() for item in cfg["scanned_extensions"]}
    excluded = {str(item) for item in cfg["scan_excluded_names"]}
    root = project_root / P11
    files: list[str] = []
    if not root.is_dir():
        return files
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if "__pycache__" in path.parts:
            continue
        if path.name in excluded:
            continue
        if path.suffix.lower() in extensions:
            files.append(path.relative_to(root).as_posix())
    return files


def _scan_firmware_call_sites(
    project_root: Path,
) -> tuple[list[str], list[dict[str, Any]]]:
    firmware_root = project_root / FIRMWARE_ROOT_REL
    src_dir = firmware_root / "src"
    call_pattern = re.compile(r"\bhal_(latch_enable_set|set_cell_driver)\s*\(")
    callers: set[str] = set()
    sites: list[dict[str, Any]] = []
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
                sites.append(
                    {
                        "file": relative,
                        "line": line_number,
                        "call": stripped[:120],
                    }
                )
    return sorted(callers), sites


def _validate_boundary(
    project_root: Path,
    params: dict[str, Any],
    results: dict[str, Any],
    boundary: dict[str, Any] | None,
    errors: list[str],
) -> None:
    if boundary is None:
        return
    cfg = params["boundary"]
    _expect(
        errors,
        boundary.get("schema_version") == "1.0"
        and boundary.get("phase") == "P11"
        and boundary.get("revision") == params.get("revision")
        and boundary.get("baseline_date") == params.get("baseline_date")
        and boundary.get("status") == STATUS
        and boundary.get("release_authority") == RELEASE_AUTHORITY
        and boundary.get("claim_status") == CLAIM_STATUS,
        "p11_boundary_scan.json: top-level metadata mismatch",
    )
    checks = boundary.get("checks")
    if not isinstance(checks, list) or len(checks) != 12:
        errors.append("p11_boundary_scan.json: expected 12 boundary checks")
        return
    expected_ids = [f"BA-{index:02d}" for index in range(1, 13)]
    actual_ids = [str(check.get("check_id")) for check in checks if isinstance(check, dict)]
    _expect(
        errors,
        actual_ids == expected_ids,
        "p11_boundary_scan.json: boundary check IDs/order mismatch",
    )
    for check in checks:
        if not isinstance(check, dict):
            errors.append("p11_boundary_scan.json: check must be an object")
            continue
        _expect(
            errors,
            check.get("passes") is True
            and isinstance(check.get("name"), str)
            and bool(check.get("name"))
            and isinstance(check.get("detail"), str)
            and bool(check.get("detail")),
            f"p11_boundary_scan.json: {check.get('check_id')} must pass with name and detail",
        )
    _expect(
        errors,
        boundary.get("passes") is True
        and boundary.get("forbidden_identifier_hits") == 0
        and boundary.get("forbidden_hits") == []
        and boundary.get("bench_or_field_evidence") == "NONE"
        and boundary.get("p11_python_only") is True,
        "p11_boundary_scan.json: pass/forbidden/evidence flags mismatch",
    )
    expected_caller = str(cfg["expected_single_gate_caller"])
    actual_callers, actual_sites = _scan_firmware_call_sites(project_root)
    _expect(
        errors,
        boundary.get("single_placement_gate_callers") == [expected_caller]
        and boundary.get("expected_callers") == [expected_caller]
        and actual_callers == [expected_caller],
        "p11_boundary_scan.json: single placement gate caller mismatch",
    )
    _expect(
        errors,
        boundary.get("firmware_call_sites") == actual_sites
        and boundary.get("firmware_call_site_count") == len(actual_sites)
        and len(actual_sites) == int(cfg["expected_gate_call_sites"]) == 9,
        "p11_boundary_scan.json: firmware gate call sites mismatch",
    )
    bridge_c = project_root / BRIDGE / "p11_bridge.c"
    bridge_calls: list[str] = []
    if bridge_c.is_file():
        call_pattern = re.compile(r"\bhal_(latch_enable_set|set_cell_driver)\s*\(")
        for line in bridge_c.read_text(encoding="utf-8", errors="replace").splitlines():
            stripped = line.strip()
            if stripped.startswith(("//", "*", "/*")):
                continue
            if call_pattern.search(line):
                bridge_calls.append(stripped)
    else:
        errors.append("p11_boundary_scan.json: missing bridge/p11_bridge.c")
    _expect(
        errors,
        boundary.get("bridge_direct_energy_calls") == len(bridge_calls) == 0,
        "p11_boundary_scan.json: bridge adds direct latch/cell energy calls",
    )
    scanned = _expected_scanned_p11_files(project_root, params)
    _expect(
        errors,
        boundary.get("scanned_files") == scanned
        and boundary.get("scanned_file_count") == len(scanned)
        and len(scanned) == EXPECTED_P11_SCANNED_FILES,
        "p11_boundary_scan.json: P11 scanned file list/count differs from tree",
    )
    firmware_root = project_root / FIRMWARE_ROOT_REL
    firmware_files = (
        sorted(firmware_root.rglob("*.c")) + sorted(firmware_root.rglob("*.h"))
        if firmware_root.is_dir()
        else []
    )
    _expect(
        errors,
        boundary.get("firmware_files_scanned") == len(firmware_files)
        and len(firmware_files) == int(cfg["expected_firmware_files_scanned"]) == 40,
        "p11_boundary_scan.json: firmware file count mismatch",
    )
    p11_hits: list[dict[str, Any]] = []
    p11_root = project_root / P11
    for relative in scanned:
        path = p11_root / relative
        hits = _forbidden_hits(path.read_text(encoding="utf-8", errors="replace"))
        if hits:
            p11_hits.append({"file": relative, "hits": sorted(set(hits))})
    firmware_hits: list[dict[str, Any]] = []
    for path in firmware_files:
        hits = _forbidden_hits(path.read_text(encoding="utf-8", errors="replace"))
        if hits:
            firmware_hits.append(
                {
                    "file": path.relative_to(project_root).as_posix(),
                    "hits": sorted(set(hits)),
                }
            )
    total_hits = sum(len(entry["hits"]) for entry in p11_hits + firmware_hits)
    _expect(
        errors,
        total_hits == 0
        and boundary.get("forbidden_identifier_hits") == 0
        and boundary.get("forbidden_hits") == [],
        f"p11_boundary_scan.json: forbidden identifier hits found ({total_hits})",
    )
    _expect(
        errors,
        boundary.get("p10_release_authority") == RELEASE_AUTHORITY
        and boundary.get("p6_release_authority") == RELEASE_AUTHORITY
        and boundary.get("p7_release_authority") == RELEASE_AUTHORITY
        and boundary.get("p8_release_authority") == RELEASE_AUTHORITY
        and boundary.get("p9_release_authority") == RELEASE_AUTHORITY
        and boundary.get("p8_boundary_pass") is True
        and boundary.get("p9_boundary_pass") is True
        and boundary.get("p10_boundary_pass") is True
        and boundary.get("host_executed_cards") == 28
        and boundary.get("physical_cards_not_executed") == 28,
        "p11_boundary_scan.json: P6-P10 preservation or test-card counts mismatch",
    )
    # Cross-check the boundary block embedded in the results file.
    checks_passed = sum(1 for check in checks if check.get("passes") is True)
    expected_block = {
        "path": "data/p11_boundary_scan.json",
        "passes": bool(boundary.get("passes")),
        "release_authority": str(boundary.get("release_authority")),
        "claim_status": str(boundary.get("claim_status")),
        "single_placement_gate_callers": list(boundary.get("single_placement_gate_callers", [])),
        "firmware_call_site_count": int(boundary.get("firmware_call_site_count", 0)),
        "bridge_direct_energy_calls": int(boundary.get("bridge_direct_energy_calls", 0)),
        "forbidden_identifier_hits": int(boundary.get("forbidden_identifier_hits", 0)),
        "firmware_files_scanned": int(boundary.get("firmware_files_scanned", 0)),
        "scanned_file_count": int(boundary.get("scanned_file_count", 0)),
        "checks_passed": checks_passed,
        "checks_total": len(checks),
        "physical_cards_not_executed": int(boundary.get("physical_cards_not_executed", 0)),
        "host_executed_cards": int(boundary.get("host_executed_cards", 0)),
        "bench_or_field_evidence": str(boundary.get("bench_or_field_evidence")),
    }
    _expect(
        errors,
        results.get("boundary_scan") == expected_block,
        "p11_analysis_results.json: boundary_scan block differs from p11_boundary_scan.json",
    )
    _expect(
        errors,
        checks_passed == len(checks) == 12 and expected_block["passes"] is True,
        "p11_boundary_scan.json: not all 12 checks passed",
    )


def _validate_plots(project_root: Path, errors: list[str]) -> None:
    expected_snippets: dict[str, tuple[str, ...]] = {
        "plots/p11_traceability_coverage.svg": (
            "P11 end-to-end traceability audit",
            "92 requirements",
            "SYS (36)",
            "SWR (33)",
            "SAF (23)",
        ),
        "plots/p11_update_verification.svg": (
            "P11 reference update-envelope verifier",
            "NOT validated cryptography",
            "ACCEPTED",
            "HASH_MISMATCH",
        ),
        "plots/p11_bridge_scenarios.svg": (
            "P11 host-only C SIL bridge scenarios",
            "BR-01_nominal_release_cell2",
            "BR-08_stale_approval_age_interlock_denied",
            "PASS",
        ),
        "plots/p11_sbom_categories.svg": (
            "P11 reference SBOM component categories",
            "39 components",
            "firmware_source",
            "hardware",
        ),
    }
    for relative, snippets in expected_snippets.items():
        path = project_root / P11 / relative
        if not path.is_file():
            errors.append(f"missing P11 plot: {P11}/{relative}")
            continue
        text = path.read_text(encoding="utf-8", errors="replace").lower()
        if "<svg" not in text or "</svg>" not in text:
            errors.append(f"{P11}/{relative}: not an SVG document")
            continue
        for snippet in snippets:
            if snippet.lower() not in text:
                errors.append(f"{P11}/{relative}: missing plot text '{snippet}'")
        if len(text) < 1000:
            errors.append(f"{P11}/{relative}: plot content unexpectedly short")
    p11_root = project_root / P11
    if p11_root.is_dir():
        for path in sorted(p11_root.rglob("*.svg")):
            if path.name not in {
                "p11_traceability_coverage.svg",
                "p11_update_verification.svg",
                "p11_bridge_scenarios.svg",
                "p11_sbom_categories.svg",
            }:
                errors.append(f"unexpected P11 plot: {path.relative_to(project_root).as_posix()}")


def _validate_forbidden_and_hygiene(
    project_root: Path, params: dict[str, Any], errors: list[str]
) -> None:
    p11_root = project_root / P11
    if not p11_root.is_dir():
        errors.append("missing P11 directory")
        return
    extensions = {str(item).lower() for item in params["boundary"]["scanned_extensions"]}
    excluded = {str(item) for item in params["boundary"]["scan_excluded_names"]}
    for path in sorted(p11_root.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        if path.name in excluded or path.suffix.lower() not in extensions:
            continue
        relative = path.relative_to(project_root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        hits = _forbidden_hits(text)
        if hits:
            errors.append(f"{relative}: forbidden identifier token ({sorted(set(hits))})")
    for relative in (
        f"{P11}/bridge/p11_bridge.c",
        f"{P11}/bridge/p11_bridge.h",
        f"{P11}/analysis/run_p11_analysis.py",
    ):
        path = project_root / relative
        if path.is_file() and _forbidden_hits(path.read_text(encoding="utf-8", errors="replace")):
            errors.append(f"{relative}: forbidden identifier token")
    generator_text = (
        (project_root / P11 / "analysis/run_p11_analysis.py").read_text(
            encoding="utf-8", errors="replace"
        )
        if (project_root / P11 / "analysis/run_p11_analysis.py").is_file()
        else ""
    )
    imported = sorted(set(PY_IMPORT_RE.findall(generator_text)))
    _expect(
        errors,
        bool(imported) and set(imported) <= ALLOWED_IMPORTS,
        f"{P11}/analysis/run_p11_analysis.py: imports outside the stdlib allowlist: "
        f"{sorted(set(imported) - ALLOWED_IMPORTS)}",
    )
    for banned_name in ("tomllib", "platform", "datetime", "time", "socket", "requests"):
        if banned_name in imported:
            errors.append(
                f"{P11}/analysis/run_p11_analysis.py: prohibited nondeterministic import "
                f"{banned_name}"
            )
    disallowed_suffixes = {".o", ".elf", ".bin", ".so", ".a", ".hex", ".s", ".out", ".exe"}
    for path in sorted(p11_root.rglob("*")):
        if path.is_file() and path.suffix.lower() in disallowed_suffixes:
            errors.append(
                f"unexpected binary/target artifact in P11: "
                f"{path.relative_to(project_root).as_posix()}"
            )
    # P11 bridge C sources must live under bridge/ only.
    for path in sorted(p11_root.rglob("*")):
        if path.is_file() and path.suffix.lower() in {".c", ".h"}:
            if path.parent.name != "bridge":
                errors.append(
                    f"P11 C source outside bridge/: {path.relative_to(project_root).as_posix()}"
                )
    # Summary must mention index size and bounded claims.
    summary_path = project_root / SUMMARY_PATH
    if summary_path.is_file():
        summary = summary_path.read_text(encoding="utf-8", errors="replace")
        for needle in (
            str(EXPECTED_INDEX_ENTRIES),
            f"{EXPECTED_INDEX_TOTAL_BYTES:,}",
            "92 requirements",
            "39 components",
            "17 rows",
            "44 steps",
        ):
            if needle not in summary and needle.replace(",", "") not in summary:
                errors.append(f"{SUMMARY_PATH}: summary missing '{needle}'")


# ---------------------------------------------------------------------------
# Deterministic regeneration check
# ---------------------------------------------------------------------------


def _validate_regeneration(project_root: Path, errors: list[str]) -> None:
    generator_rel = P11 / "analysis/run_p11_analysis.py"
    generator = project_root / generator_rel
    if not generator.is_file():
        errors.append("cannot regenerate: P11 analysis generator is missing")
        return
    with tempfile.TemporaryDirectory(prefix="p11_validate_") as tmp:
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
            errors.append("deterministic regeneration did not report the expected P11 summary line")
        committed_root = project_root / P11
        generated_root = tmp_project / P11
        generated_files = _tree_files(generated_root)
        committed_files = _tree_files(committed_root)
        if generated_files != committed_files:
            missing = sorted(set(committed_files) - set(generated_files))
            extra = sorted(set(generated_files) - set(committed_files))
            errors.append(
                "deterministic regeneration file set differs in 13-assurance-hardening "
                f"(missing={[p.as_posix() for p in missing]}, "
                f"extra={[p.as_posix() for p in extra]})"
            )
        for relative in generated_files:
            committed_path = committed_root / relative
            regenerated_path = generated_root / relative
            if not committed_path.is_file():
                errors.append(
                    f"regeneration produced uncommitted file: {P11}/{relative.as_posix()}"
                )
            elif committed_path.read_bytes() != regenerated_path.read_bytes():
                errors.append(
                    "deterministic regeneration mismatch: "
                    f"{P11}/{relative.as_posix()} differs from parameters/generator output"
                )
        committed_summary = project_root / SUMMARY_PATH
        generated_summary = tmp_project / SUMMARY_PATH
        if not generated_summary.is_file():
            errors.append("regeneration did not produce the P11 evidence summary")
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
        project_root / DATA / "p11_parameters.json", "p11_parameters.json", errors
    )
    results = _load_json_object(
        project_root / DATA / "p11_analysis_results.json",
        "p11_analysis_results.json",
        errors,
    )
    boundary = _load_json_object(
        project_root / DATA / "p11_boundary_scan.json",
        "p11_boundary_scan.json",
        errors,
    )
    if params is None:
        _validate_regeneration(project_root, errors)
        return errors
    _validate_parameters(params, errors)
    _validate_provenance(project_root, params, errors)
    if results is None:
        _validate_regeneration(project_root, errors)
        return errors
    _validate_results_meta(project_root, params, results, errors)
    trace_summary = _validate_traceability(project_root, params, results, errors)
    sbom_summary = _validate_sbom(project_root, params, results, errors)
    update_summary = _validate_update_verification(project_root, params, results, errors)
    bridge_summary = _validate_bridge_results(project_root, params, results, errors)
    if (
        trace_summary is not None
        and sbom_summary is not None
        and update_summary is not None
        and bridge_summary is not None
    ):
        _validate_index_and_manifest(
            project_root,
            params,
            results,
            trace_summary,
            sbom_summary,
            update_summary,
            bridge_summary,
            errors,
        )
    else:
        errors.append("P11 validation could not complete cross-component checks")
    _validate_boundary(project_root, params, results, boundary, errors)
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
            print(f"P11 validation error: {error}", file=sys.stderr)
        print(
            f"Assurance hardening validation failed with {len(errors)} error(s).",
            file=sys.stderr,
        )
        return 1
    print("Assurance hardening validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
