#!/usr/bin/env python3
"""Validate the P8 payload handling and cyber-security host-reference baseline."""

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
P8 = Path("08-payload-and-cyber-security")
DATA = P8 / "data"
PLOTS = P8 / "plots"

REQUIRED_FILES: tuple[str, ...] = (
    f"{P8}/README.md",
    f"{P8}/payload/cassette_and_release_gate.md",
    f"{P8}/payload/retention_and_inverted_release.md",
    f"{P8}/security/anti_tamper_zeroization_safe_lock.md",
    f"{P8}/security/secure_boot_update_and_key_management.md",
    f"{P8}/security/sbom.md",
    f"{P8}/procedures/payload_recovery_and_return_to_service.md",
    f"{P8}/simulation/p8_simulation_report.md",
    f"{P8}/verification/p8_verification_report.md",
    f"{P8}/analysis/run_p8_analysis.py",
    f"{P8}/data/p8_parameters.json",
    f"{P8}/data/p8_analysis_results.json",
    f"{P8}/data/p8_gate_transitions.csv",
    f"{P8}/data/p8_negative_case_matrix.csv",
    f"{P8}/data/p8_retention_release.csv",
    f"{P8}/data/p8_tamper_tests.csv",
    f"{P8}/data/p8_secure_boot_update.csv",
    f"{P8}/data/p8_key_lifecycle.csv",
    f"{P8}/data/p8_sbom.json",
    f"{P8}/data/p8_sbom.csv",
    f"{P8}/data/p8_recovery_cases.csv",
    f"{P8}/data/p8_scenario_matrix.csv",
    f"{P8}/data/p8_traceability.csv",
    f"{P8}/data/p8_boundary_audit.json",
    f"{P8}/plots/gate_states_and_negative_cases.svg",
    f"{P8}/plots/retention_and_exit_margins.svg",
    f"{P8}/plots/cyber_controls_and_zeroization.svg",
    "12-results-and-evidence/p8/p8_verification_summary.md",
)

REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    f"{P8}/README.md": (
        "## 1. Summary",
        "## 3. Deliverables",
        "## 4. Key results",
        "## 5. Open actions carried forward",
        "## 6. Honesty rule",
    ),
    f"{P8}/payload/cassette_and_release_gate.md": (
        "## 1. Scope and single release path",
        "## 2. Gate states, transitions and interlocks",
        "## 3. Nominal release, re-arm and latch-out",
        "## 4. Negative-case matrix",
        "## 5. Limitations and not-executed scope",
    ),
    f"{P8}/payload/retention_and_inverted_release.md": (
        "## 1. Method and inputs",
        "## 2. Retention and actuation margins",
        "## 3. Stored energy and pulse bounds",
        "## 4. Inverted orientation and recoil",
        "## 5. Limitations",
    ),
    f"{P8}/security/anti_tamper_zeroization_safe_lock.md": (
        "## 1. Detection and non-destructive response",
        "## 2. Tamper scenario results",
        "## 3. Recovery, service reset and re-provisioning",
        "## 4. Limitations and not-executed scope",
    ),
    f"{P8}/security/secure_boot_update_and_key_management.md": (
        "## 1. Secure boot and A/B update reference",
        "## 2. Secure boot scenario results",
        "## 3. Key management plan and lifecycle model",
        "## 4. Rotation, revocation and zeroization results",
        "## 5. Limitations and not-executed scope",
    ),
    f"{P8}/security/sbom.md": (
        "## 1. SBOM scope and format",
        "## 2. Component inventory",
        "## 3. Provenance and limitations",
    ),
    f"{P8}/procedures/payload_recovery_and_return_to_service.md": (
        "## 1. Recovery preconditions and safety gates",
        "## 2. Recovery procedure (7 steps)",
        "## 3. Return-to-service and re-provisioning",
        "## 4. Recovery gating results",
        "## 5. Limitations",
    ),
    f"{P8}/simulation/p8_simulation_report.md": (
        "## 1. Determinism and provenance",
        "## 2. Scenario matrix (27 rows)",
        "## 3. Gate transition trace",
        "## 4. Generated outputs",
        "## 5. Limitations",
        "## 6. Reproduce",
    ),
    f"{P8}/verification/p8_verification_report.md": (
        "## 1. Validation approach",
        "## 2. Acceptance criteria assessment",
        "## 3. Independent recomputation and boundary checks",
        "## 4. Limitations and not-executed scope",
    ),
    "12-results-and-evidence/p8/p8_verification_summary.md": (
        "## 1. Executed commands and results",
        "## 2. Key computed results",
        "## 3. Not executed",
        "## 4. P8 test inventory (18 tests)",
        "## 5. Limitations and open items",
    ),
}

REQUIRED_PHRASES: dict[str, tuple[str, ...]] = {
    f"{P8}/README.md": (
        "host-reference",
        "host-simulation",
        "not executed",
        "no bench",
        "not aes-256-gcm",
        "advisory",
        "single placement gate",
        "fail-closed",
        "no direct release authority",
    ),
    f"{P8}/payload/cassette_and_release_gate.md": (
        "host-reference",
        "not executed",
        "no bench",
        "fail-closed",
        "single placement gate",
        "one-hot",
    ),
    f"{P8}/payload/retention_and_inverted_release.md": (
        "closed-form",
        "not executed",
        "no bench",
        "no bench evidence exists",
        "inverted",
        "recoil",
    ),
    f"{P8}/security/anti_tamper_zeroization_safe_lock.md": (
        "non-destructive",
        "not verified",
        "no bench",
        "not executed",
        "model constants",
    ),
    f"{P8}/security/secure_boot_update_and_key_management.md": (
        "reference signature stand-in",
        "not aes-256-gcm",
        "no bench",
        "not executed",
        "crypto_validation=false",
    ),
    f"{P8}/security/sbom.md": (
        "host reference",
        "not a production",
        "not executed",
        "no bench",
        "forbidden",
    ),
    f"{P8}/procedures/payload_recovery_and_return_to_service.md": (
        "not executed",
        "no bench",
        "hand-removable",
        "safe_locked",
        "not a field trial",
    ),
    f"{P8}/simulation/p8_simulation_report.md": (
        "host-reference",
        "not a validated cryptographic implementation",
        "not aes-256-gcm",
        "not executed",
        "no bench",
    ),
    f"{P8}/verification/p8_verification_report.md": (
        "self-assessed pass",
        "host reference",
        "not executed",
        "no bench",
        "not aes-256-gcm",
        "certification",
    ),
    "12-results-and-evidence/p8/p8_verification_summary.md": (
        "host-reference",
        "not executed",
        "no bench",
        "not aes-256-gcm",
        "no bench evidence exists",
    ),
}

BACKTICK_RE = re.compile(r"(?<!`)`([^`\n]+)`(?!`)")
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
    r"(?:^|[._-])(" + "|".join("".join(parts) for parts in _FORBIDDEN_FRAGMENTS) + r")(?:[._-]|$)",
    re.IGNORECASE,
)

GATE_COLUMNS = [
    "scenario",
    "step",
    "time_ms",
    "from_state",
    "to_state",
    "transition_id",
    "trigger",
    "release_count",
    "latched_out_mask",
    "active_mask",
    "rail_enabled",
    "keys_zeroized",
    "driver_energy",
    "passes",
]
NEGATIVE_COLUMNS = [
    "matrix_id",
    "scenario_id",
    "case",
    "phase_point",
    "mutation",
    "expected_result",
    "actual_state",
    "actual_reason",
    "release_count",
    "active_mask",
    "rail_powered",
    "fail_closed",
    "passes",
]
RETENTION_COLUMNS = [
    "scenario",
    "orientation",
    "gravity_energy_j",
    "friction_work_j",
    "residual_energy_j",
    "exit_speed_m_s",
    "exit_time_s",
    "within_confirmation_timeout",
    "passes",
]
TAMPER_COLUMNS = [
    "scenario",
    "subcase",
    "phase",
    "state_before",
    "state_after",
    "trigger",
    "keys_zeroized",
    "safe_lock_latency_s",
    "zeroization_latency_s",
    "rail_powered",
    "active_cell_mask",
    "release_count",
    "latched_out_mask",
    "passes",
]
SECURE_BOOT_COLUMNS = [
    "scenario",
    "step",
    "image",
    "version",
    "slot",
    "hash_ok",
    "signature_ok",
    "version_ok",
    "key_active",
    "decision",
    "reason",
    "boot_slot",
    "recovery_mode",
    "passes",
]
KEY_COLUMNS = [
    "scenario",
    "step",
    "slot",
    "event",
    "state",
    "epoch",
    "accepted",
    "reason",
    "zeroized",
    "zeroized_bytes",
    "passes",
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
    "source_exists",
    "notes",
]
RECOVERY_COLUMNS = [
    "scenario",
    "step_id",
    "name",
    "state",
    "duration_s",
    "cumulative_s",
    "precondition",
    "allowed",
    "requires_latch_access",
    "requires_interlock_bypass",
    "visible_marker",
    "passes",
]
MATRIX_COLUMNS = [
    "phase",
    "scenario_id",
    "group",
    "scenario",
    "seed",
    "metric",
    "threshold",
    "result",
    "passes",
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

EXPECTED_SAFETY_FLAGS: tuple[str, ...] = (
    "single_placement_gate_sole_release_path",
    "fail_closed_every_negative_case",
    "no_direct_release_authority",
    "soc_advisory_only",
    "no_second_release_path",
    "no_destructive_anti_tamper",
    "zeroization_non_destructive",
    "no_excluded_functionality",
    "visible_recoverable_payload",
    "host_reference_only_not_hardware_validated",
    "no_crypto_or_secure_boot_validation_claim",
)

EXPECTED_STATES: tuple[str, ...] = (
    "SAFE_LOCKED",
    "ARM_REQUESTED",
    "ARMED",
    "APPROVAL_PENDING",
    "RELEASE_READY",
    "RELEASED",
    "DENIED",
    "FAULT_LOCKED",
)

EXPECTED_INTERLOCKS: tuple[str, ...] = (
    "site_verified_within_0p15m",
    "geofence_valid",
    "clearance_zone_clear",
    "payload_cell_present_locked",
    "physical_arm_switch_armed",
    "hitl_approval_valid_unexpired",
    "authority_and_link_valid",
    "health_battery_seal_tamper_ok",
    "localization_valid",
    "stationary_stance",
    "actuator_rail_enabled_continuity_ok",
)

EXPECTED_TRANSITION_IDS: tuple[str, ...] = tuple(f"PG-T{i:02d}" for i in range(1, 14))
EXPECTED_GLOBAL_IDS: tuple[str, ...] = ("PG-G01", "PG-G02", "PG-G03")

EXPECTED_SCENARIOS: tuple[tuple[str, int], ...] = (
    ("PG1_nominal_single_release", 801),
    ("PG2_release_interlock_negative_matrix", 802),
    ("PG3_arm_and_site_guard_negative_matrix", 803),
    ("PG4_approval_and_ready_negative_matrix", 804),
    ("PG5_confirmation_fault_latch_and_service_reset", 805),
    ("PG6_one_hot_claim_all_cells", 806),
    ("RET1_retention_and_actuation_margins", 807),
    ("RET2_inverted_orientation_and_recoil", 808),
    ("TM1_seal_break_safe_locked", 811),
    ("TM2_tamper_armed_and_approval", 812),
    ("TM3_tamper_during_active_pulse", 813),
    ("TM4_tamper_persistence_service_reset", 814),
    ("SB1_valid_image_boot", 821),
    ("SB2_corrupt_image_hash", 822),
    ("SB3_invalid_signature", 823),
    ("SB4_rollback_version", 824),
    ("SB5_revoked_signing_key", 825),
    ("SB6_interrupted_update_ab_fallback", 826),
    ("SB7_signed_key_rotation_envelope", 827),
    ("SB8_unsigned_recovery_path", 828),
    ("KM1_key_lifecycle_transitions", 831),
    ("KM2_key_slots_and_zeroization", 832),
    ("KM3_key_rotation_epoch_and_revocation", 833),
    ("SBOM1_component_inventory", 841),
    ("REC1_payload_recovery_return_to_service", 851),
    ("REC2_recovery_blocked_when_armed", 852),
    ("BA1_boundary_and_second_path_audit", 861),
)

EXPECTED_PULSE_LIMITS = {
    "max_pulse_s": 1.0,
    "max_pulse_current_a": 0.5,
    "latch_rail_v": 5.0,
    "max_pulse_energy_j": 2.5,
    "confirmation_timeout_s": 2.0,
    "approval_timeout_s": 30.0,
}

EXPECTED_RETENTION_INPUTS = {
    "cell_mass_nominal_g": 56.25,
    "cell_mass_worst_g": 60.5,
    "gravity_m_s2": 9.81,
    "retention_shock_g": 30.0,
    "retention_vibration_g_rms": 10.0,
    "latch_pins_per_cell": 2.0,
    "pawl_protrusion_mm": 1.2,
    "pawl_min_protrusion_mm": 0.8,
    "latch_pin_diameter_mm": 2.0,
    "latch_pawl_shear_strength_mpa": 50.0,
    "min_retention_safety_factor": 2.0,
    "solenoid_force_at_1p5mm_n": 0.9,
    "return_spring_force_n": 0.35,
    "latch_friction_n": 0.15,
    "latch_rail_nominal_v": 5.0,
    "latch_pulse_max_a": 0.5,
    "latch_pulse_max_s": 1.0,
    "guide_spring_energy_j": 0.02,
    "hinge_spring_energy_j": 0.03,
    "max_stored_energy_per_marker_j": 0.05,
    "ejection_stroke_mm": 25.0,
    "cell_guide_friction_coefficient": 0.2,
    "body_mass_for_recoil_kg": 1.982,
    "max_body_recoil_speed_m_s": 0.05,
    "release_confirmation_timeout_s": 2.0,
}

EXPECTED_ORIENTATIONS: tuple[str, ...] = ("inverted_up", "horizontal", "downward_gravity_assist")

EXPECTED_RECOVERY_DURATIONS: tuple[float, ...] = (15.0, 10.0, 20.0, 25.0, 30.0, 25.0, 45.0)
EXPECTED_RECOVERY_TOTAL_S = 170.0
EXPECTED_RECOVERY_BUDGET_S = 600.0

EXPECTED_CATEGORY_COUNTS: dict[str, int] = {
    "firmware": 3,
    "host_tool": 1,
    "runtime": 1,
    "dev_tool": 3,
    "hardware": 3,
    "crypto_library": 1,
    "boot_firmware": 1,
    "payload_cell": 1,
}

EXPECTED_SUMMARY: dict[str, Any] = {
    "overall": "PASS_HOST_REFERENCE",
    "gate_pass": True,
    "retention_pass": True,
    "tamper_pass": True,
    "secure_boot_pass": True,
    "keys_pass": True,
    "sbom_pass": True,
    "recovery_pass": True,
    "boundary_pass": True,
    "scenario_count": 27,
    "scenarios_passed": 27,
    "scenarios_failed": 0,
    "traceability_rows": 15,
    "nominal_target_cell": 2,
    "nominal_pulse_one_hot_mask": 4,
    "nominal_release_count": 1,
    "nominal_latched_out_mask": 4,
    "rearm_required_after_release": True,
    "alternate_cell_release_count": 2,
    "gate_case_count": 62,
    "gate_cases_passed": 62,
    "gate_transition_rows": 286,
    "all_sm_pg_ids_observed": True,
    "release_interlock_negative_cases": 11,
    "release_interlock_negative_denied": 11,
    "retention_safety_factor": 13.48,
    "min_protrusion_safety_factor": 8.99,
    "vibration_safety_factor": 40.44,
    "net_actuation_force_n": 0.4,
    "actuation_margin_ratio": 0.8,
    "stored_energy_j": 0.05,
    "pulse_electrical_energy_j": 2.5,
    "inverted_exit_speed_m_s": 0.269364,
    "inverted_exit_time_s": 0.185622,
    "downward_exit_speed_m_s": 1.026429,
    "downward_exit_time_s": 0.048713,
    "body_recoil_speed_m_s": 0.0248,
    "tamper_cases_passed": 13,
    "tamper_cases_total": 13,
    "zeroization_budget_s": 1.0,
    "safe_lock_budget_s": 1.0,
    "tamper_zeroization_latency_s": 0.2,
    "tamper_safe_lock_latency_s": 0.1,
    "backup_domain_verified": False,
    "secure_boot_scenarios_passed": 8,
    "secure_boot_scenario_count": 8,
    "reference_signature": "REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED",
    "reference_signature_standin_not_validated": True,
    "crypto_validation": False,
    "hardware_secure_boot_verified": False,
    "boot_time_measured": False,
    "key_lifecycle_events_passed": 52,
    "key_lifecycle_events_total": 52,
    "key_zeroized_bytes": 192,
    "key_rotation_frames_accepted": 50,
    "key_rotation_frames": 50,
    "reference_keyed_tag": "REFERENCE_KEYED_TAG_STANDIN_NOT_AES_GCM",
    "aes_gcm_validation": False,
    "sbom_components": 14,
    "recovery_steps": 7,
    "recovery_total_s": 170.0,
    "recovery_blocked_when_armed": True,
    "boundary_checks_passed": 8,
    "boundary_checks_total": 8,
    "forbidden_identifier_hits": 0,
    "single_placement_gate_callers": [
        "05-embedded-control-and-avionics/firmware/src/payload_gate.c"
    ],
    "release_authority": "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE",
    "single_placement_gate_remains_only_release_path": True,
    "soc_advisory_only": True,
    "no_second_release_path": True,
    "no_destructive_anti_tamper": True,
    "bench_or_field_evidence": "NONE",
}

LEGAL_TRANSITIONS: dict[str, set[tuple[str, str]]] = {
    "PG-T01": {("SAFE_LOCKED", "ARM_REQUESTED")},
    "PG-T02": {("ARM_REQUESTED", "ARMED")},
    "PG-T03": {("SAFE_LOCKED", "DENIED"), ("ARM_REQUESTED", "DENIED")},
    "PG-T04": {("ARMED", "APPROVAL_PENDING")},
    "PG-T05": {("ARMED", "DENIED")},
    "PG-T06": {("APPROVAL_PENDING", "RELEASE_READY")},
    "PG-T07": {("APPROVAL_PENDING", "DENIED")},
    "PG-T08": {("RELEASE_READY", "RELEASED")},
    "PG-T09": {("RELEASE_READY", "DENIED")},
    "PG-T10": {("APPROVAL_PENDING", "FAULT_LOCKED"), ("RELEASE_READY", "FAULT_LOCKED")},
    "PG-T11": {("RELEASED", "SAFE_LOCKED")},
    "PG-T12": {("DENIED", "SAFE_LOCKED")},
    "PG-T13": {("FAULT_LOCKED", "SAFE_LOCKED")},
}
RAIL_POWERED_STATES = {"ARMED", "APPROVAL_PENDING", "RELEASE_READY"}
CLEAR_STATES = {"SAFE_LOCKED", "ARM_REQUESTED", "DENIED", "FAULT_LOCKED", "RELEASED"}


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


def _float_value(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            return None
    return None


def _int_value(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value)
        except ValueError:
            return None
    return None


def _csv_bool(value: Any) -> bool | None:
    if value == "True":
        return True
    if value == "False":
        return False
    return None


def _load_json_object(path: Path, label: str, errors: list[str]) -> dict[str, Any] | None:
    if not path.is_file():
        errors.append(f"missing required P8 file: {label}")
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
        errors.append(f"missing required P8 file: {label}")
        return None
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != columns:
            errors.append(f"{label}: unexpected columns {reader.fieldnames}")
            return None
        return list(reader)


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
            errors.append(f"missing required P8 file: {relative}")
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
    generator = project_root / f"{P8}/analysis/run_p8_analysis.py"
    if generator.is_file():
        if FORBIDDEN_IDENTIFIER_RE.search(generator.read_text(encoding="utf-8", errors="replace")):
            errors.append(f"{P8}/analysis/run_p8_analysis.py: forbidden identifier token")


def _validate_parameters(params: dict[str, Any], errors: list[str]) -> None:
    if params.get("schema_version") != "1.0" or params.get("phase") != "P8":
        errors.append("p8_parameters.json: expected schema 1.0 / phase P8")
    if params.get("revision") != "P8-RevA":
        errors.append("p8_parameters.json: expected revision P8-RevA")
    if params.get("baseline_date") != "2026-12-19":
        errors.append("p8_parameters.json: expected baseline_date 2026-12-19")
    if params.get("status") != "HOST_REFERENCE_AND_SIMULATION_NOT_BENCH_VERIFIED":
        errors.append("p8_parameters.json: status must be host reference and simulation only")
    safety = params.get("safety")
    if not isinstance(safety, dict):
        errors.append("p8_parameters.json: missing safety flags")
    else:
        if len(safety) != len(EXPECTED_SAFETY_FLAGS):
            errors.append("p8_parameters.json: expected exactly 11 safety flags")
        for flag in EXPECTED_SAFETY_FLAGS:
            if safety.get(flag) is not True:
                errors.append(f"p8_parameters.json: safety flag {flag} must be true")

    gate = params.get("gate")
    if not isinstance(gate, dict):
        errors.append("p8_parameters.json: missing gate section")
    else:
        ints = {
            "state_count": 8,
            "interlock_count": 11,
            "transition_count": 13,
            "global_transition_count": 3,
            "cell_count": 8,
            "nominal_target_cell": 2,
            "second_target_cell": 3,
            "alternate_cell": 5,
        }
        for key, expected_int in ints.items():
            if gate.get(key) != expected_int:
                errors.append(f"p8_parameters.json: gate.{key} must be {expected_int}")
        for key, expected_limit in EXPECTED_PULSE_LIMITS.items():
            if not _approx(gate.get(key), expected_limit):
                errors.append(f"p8_parameters.json: gate.{key} must be {expected_limit}")
        if tuple(gate.get("states", [])) != EXPECTED_STATES:
            errors.append("p8_parameters.json: gate.states mismatch")
        if tuple(gate.get("interlocks", [])) != EXPECTED_INTERLOCKS:
            errors.append("p8_parameters.json: gate.interlocks mismatch")
        if tuple(gate.get("transition_ids", [])) != EXPECTED_TRANSITION_IDS:
            errors.append("p8_parameters.json: gate.transition_ids mismatch")
        if tuple(gate.get("global_transition_ids", [])) != EXPECTED_GLOBAL_IDS:
            errors.append("p8_parameters.json: gate.global_transition_ids mismatch")
        expected_seeds = dict(EXPECTED_SCENARIOS[:6])
        if gate.get("scenario_seeds") != expected_seeds:
            errors.append("p8_parameters.json: gate scenario seeds mismatch")
        rail = _float_value(gate.get("latch_rail_v"))
        current = _float_value(gate.get("max_pulse_current_a"))
        duration = _float_value(gate.get("max_pulse_s"))
        if rail is not None and current is not None and duration is not None:
            if not _approx(rail * current * duration, 2.5, 1e-9):
                errors.append(
                    "p8_parameters.json: gate pulse energy must equal 5 V x 0.5 A x 1.0 s"
                )

    retention = params.get("retention")
    if not isinstance(retention, dict):
        errors.append("p8_parameters.json: missing retention section")
    else:
        for key, expected_retention in EXPECTED_RETENTION_INPUTS.items():
            if not _approx(retention.get(key), expected_retention):
                errors.append(f"p8_parameters.json: retention.{key} must be {expected_retention}")
        if retention.get("orientations") != list(EXPECTED_ORIENTATIONS):
            errors.append("p8_parameters.json: retention.orientations mismatch")
        expected_seeds = dict(EXPECTED_SCENARIOS[6:8])
        if retention.get("scenario_seeds") != expected_seeds:
            errors.append("p8_parameters.json: retention scenario seeds mismatch")

    tamper = params.get("tamper")
    if not isinstance(tamper, dict):
        errors.append("p8_parameters.json: missing tamper section")
    else:
        for key, expected_tamper in {
            "zeroization_budget_s": 1.0,
            "safe_lock_budget_s": 1.0,
            "detection_to_safe_lock_s": 0.1,
            "detection_to_zeroization_s": 0.2,
            "service_reset_budget_s": 2.0,
            "key_slots": 4.0,
            "key_bytes": 32.0,
            "backup_domain_slots": 2.0,
            "zeroized_bytes_total": 192.0,
        }.items():
            if not _approx(tamper.get(key), expected_tamper):
                errors.append(f"p8_parameters.json: tamper.{key} must be {expected_tamper}")
        if tamper.get("response") != "NON_DESTRUCTIVE_KEYS_ZEROIZED_SAFE_LOCKED":
            errors.append("p8_parameters.json: tamper.response must be non-destructive label")
        expected_seeds = dict(EXPECTED_SCENARIOS[8:12])
        if tamper.get("scenario_seeds") != expected_seeds:
            errors.append("p8_parameters.json: tamper scenario seeds mismatch")

    boot = params.get("secure_boot")
    if not isinstance(boot, dict):
        errors.append("p8_parameters.json: missing secure_boot section")
    else:
        if boot.get("reference_signature") != "REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED":
            errors.append("p8_parameters.json: secure boot signature must be stand-in labelled")
        if boot.get("hash_algorithm") != "SHA-256" or boot.get("hash_bytes") != 32:
            errors.append("p8_parameters.json: hash must be SHA-256 / 32 bytes")
        if boot.get("slot_count") != 2 or boot.get("active_slot") != "A":
            errors.append("p8_parameters.json: secure boot must define slots A/B")
        if boot.get("staging_slot") != "B":
            errors.append("p8_parameters.json: staging slot must be B")
        if boot.get("current_version") != 3 or boot.get("rollback_floor_version") != 3:
            errors.append("p8_parameters.json: version / rollback floor must be 3")
        if not _approx(boot.get("boot_timeout_s"), 1.0):
            errors.append("p8_parameters.json: boot_timeout_s must be 1.0")
        if boot.get("recovery_mode") != "SAFE_LOCKED_RECOVERY":
            errors.append("p8_parameters.json: recovery_mode must be SAFE_LOCKED_RECOVERY")
        for key in ("crypto_validation", "hardware_secure_boot_verified", "boot_time_measured"):
            if boot.get(key) is not False:
                errors.append(f"p8_parameters.json: secure_boot.{key} must be false")
        expected_seeds = dict(EXPECTED_SCENARIOS[12:20])
        if boot.get("scenario_seeds") != expected_seeds:
            errors.append("p8_parameters.json: secure boot scenario seeds mismatch")

    keys = params.get("keys")
    if not isinstance(keys, dict):
        errors.append("p8_parameters.json: missing keys section")
    else:
        for key, expected_keys in {
            "key_bytes": 32.0,
            "key_slots": 4.0,
            "backup_domain_slots": 2.0,
            "rotation_interval_days": 30.0,
            "rotation_frames": 50.0,
            "current_epoch": 2.0,
            "max_zeroization_time_s": 0.2,
        }.items():
            if not _approx(keys.get(key), expected_keys):
                errors.append(f"p8_parameters.json: keys.{key} must be {expected_keys}")
        if keys.get("slot_names") != [
            "device_identity",
            "link_session",
            "update_verify",
            "backup_wrap",
        ]:
            errors.append("p8_parameters.json: keys.slot_names mismatch")
        if keys.get("prohibited_operations") != [
            "plaintext_key_export",
            "debug_readout",
            "test_bypass",
        ]:
            errors.append("p8_parameters.json: keys.prohibited_operations mismatch")
        expected_seeds = dict(EXPECTED_SCENARIOS[20:23])
        if keys.get("scenario_seeds") != expected_seeds:
            errors.append("p8_parameters.json: keys scenario seeds mismatch")

    sbom = params.get("sbom")
    if not isinstance(sbom, dict):
        errors.append("p8_parameters.json: missing sbom section")
    else:
        if sbom.get("format") != "PROJECT02-P8-SBOM-REFERENCE-1.0":
            errors.append("p8_parameters.json: sbom.format mismatch")
        notes = str(sbom.get("notes", "")).lower()
        if "no supplier selection" not in notes or "host software" not in notes:
            errors.append("p8_parameters.json: sbom notes must state host-reference status")
        components = sbom.get("components")
        if not isinstance(components, list) or len(components) != 14:
            errors.append("p8_parameters.json: expected 14 SBOM components")
        else:
            ids = [c.get("component_id") for c in components if isinstance(c, dict)]
            if ids != [f"CMP-{i:02d}" for i in range(1, 15)]:
                errors.append("p8_parameters.json: SBOM component IDs must be CMP-01..CMP-14")
            categories: dict[str, int] = {}
            for comp in components:
                if isinstance(comp, dict):
                    category = str(comp.get("category", ""))
                    categories[category] = categories.get(category, 0) + 1
            if categories != EXPECTED_CATEGORY_COUNTS:
                errors.append("p8_parameters.json: SBOM category counts mismatch")
        expected_seeds = {"SBOM1_component_inventory": 841}
        if sbom.get("scenario_seeds") != expected_seeds:
            errors.append("p8_parameters.json: sbom scenario seeds mismatch")

    recovery = params.get("recovery")
    if not isinstance(recovery, dict):
        errors.append("p8_parameters.json: missing recovery section")
    else:
        steps = recovery.get("steps")
        if not isinstance(steps, list) or len(steps) != 7:
            errors.append("p8_parameters.json: expected 7 recovery steps")
        else:
            for index, step in enumerate(steps):
                if not isinstance(step, dict):
                    errors.append("p8_parameters.json: invalid recovery step entry")
                    continue
                if step.get("step_id") != f"REC-STEP-{index + 1:02d}":
                    errors.append("p8_parameters.json: recovery step IDs must be REC-STEP-01..07")
                if not _approx(step.get("duration_s"), EXPECTED_RECOVERY_DURATIONS[index]):
                    errors.append(
                        f"p8_parameters.json: recovery step {index + 1} duration mismatch"
                    )
            total = sum(
                float(step.get("duration_s", 0.0))
                for step in steps
                if isinstance(step, dict) and _float_value(step.get("duration_s")) is not None
            )
            if not _approx(total, EXPECTED_RECOVERY_TOTAL_S):
                errors.append("p8_parameters.json: recovery step sum must be 170.0 s")
        if not _approx(recovery.get("total_budget_s"), EXPECTED_RECOVERY_BUDGET_S):
            errors.append("p8_parameters.json: recovery total_budget_s must be 600.0")
        if recovery.get("simple_tool_count") != 1:
            errors.append("p8_parameters.json: recovery simple_tool_count must be 1")
        for flag in (
            "hand_removable",
            "blocked_when_armed",
            "service_reset_for_cell_reuse",
            "reprovision_only_after_tamper",
        ):
            if recovery.get(flag) is not True:
                errors.append(f"p8_parameters.json: recovery.{flag} must be true")
        expected_seeds = dict(EXPECTED_SCENARIOS[24:26])
        if recovery.get("scenario_seeds") != expected_seeds:
            errors.append("p8_parameters.json: recovery scenario seeds mismatch")

    boundary = params.get("boundary")
    if not isinstance(boundary, dict):
        errors.append("p8_parameters.json: missing boundary section")
    else:
        if boundary.get("release_authority") != "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE":
            errors.append("p8_parameters.json: boundary release authority must remain advisory")
        if boundary.get("firmware_root") != "05-embedded-control-and-avionics/firmware":
            errors.append("p8_parameters.json: boundary firmware_root mismatch")
        if boundary.get("single_placement_gate_callers_expected") != [
            "05-embedded-control-and-avionics/firmware/src/payload_gate.c"
        ]:
            errors.append("p8_parameters.json: expected sole caller payload_gate.c")
        if boundary.get("max_forbidden_hits") != 0:
            errors.append("p8_parameters.json: max_forbidden_hits must be 0")
        if boundary.get("scenario_seeds") != {"BA1_boundary_and_second_path_audit": 861}:
            errors.append("p8_parameters.json: boundary scenario seed mismatch")


def _validate_results_meta(
    project_root: Path, params: dict[str, Any], results: dict[str, Any], errors: list[str]
) -> None:
    if results.get("schema_version") != "1.0" or results.get("phase") != "P8":
        errors.append("p8_analysis_results.json: expected schema 1.0 / phase P8")
    if results.get("revision") != "P8-RevA":
        errors.append("p8_analysis_results.json: expected revision P8-RevA")
    if results.get("baseline_date") != "2026-12-19":
        errors.append("p8_analysis_results.json: expected baseline_date 2026-12-19")
    if results.get("status") != "HOST_REFERENCE_AND_SIMULATION_NOT_BENCH_VERIFIED":
        errors.append("p8_analysis_results.json: status must be host reference and simulation only")
    inputs = results.get("inputs")
    params_path = project_root / DATA / "p8_parameters.json"
    generator_path = project_root / P8 / "analysis/run_p8_analysis.py"
    if not isinstance(inputs, dict):
        errors.append("p8_analysis_results.json: missing inputs provenance")
    else:
        if params_path.is_file() and inputs.get("parameters_sha256") != _sha256(params_path):
            errors.append("p8_analysis_results.json: stale parameters_sha256")
        if generator_path.is_file() and inputs.get("analysis_script_sha256") != _sha256(
            generator_path
        ):
            errors.append("p8_analysis_results.json: stale analysis_script_sha256")
    safety = results.get("safety_flags")
    if not isinstance(safety, dict):
        errors.append("p8_analysis_results.json: missing safety_flags")
    else:
        for flag in EXPECTED_SAFETY_FLAGS:
            if safety.get(flag) is not True:
                errors.append(f"p8_analysis_results.json: safety flag {flag} must be true")
        if len(safety) != len(EXPECTED_SAFETY_FLAGS):
            errors.append("p8_analysis_results.json: expected exactly 11 safety flags")
    summary = results.get("summary")
    if not isinstance(summary, dict):
        errors.append("p8_analysis_results.json: missing summary")
        return
    for key, expected in EXPECTED_SUMMARY.items():
        actual = summary.get(key)
        if isinstance(expected, bool) or isinstance(expected, str):
            if actual != expected:
                errors.append(f"p8_analysis_results.json: summary.{key} mismatch")
        elif isinstance(expected, list):
            if actual != expected:
                errors.append(f"p8_analysis_results.json: summary.{key} mismatch")
        elif isinstance(expected, float):
            if not _approx(actual, expected, 0.002):
                errors.append(f"p8_analysis_results.json: summary.{key} mismatch")
        elif actual != expected:
            errors.append(f"p8_analysis_results.json: summary.{key} mismatch")


def _dict_or_empty(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _list_or_empty(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def _validate_gate_csv(project_root: Path, results: dict[str, Any], errors: list[str]) -> None:
    rows = _read_csv(
        project_root / DATA / "p8_gate_transitions.csv",
        GATE_COLUMNS,
        "p8_gate_transitions.csv",
        errors,
    )
    if rows is None:
        return
    if len(rows) != 286:
        errors.append(f"p8_gate_transitions.csv: expected 286 rows, got {len(rows)}")
    scenario_state: dict[str, dict[str, Any]] = {}
    observed_ids: set[str] = set()
    release_rows = 0
    for row in rows:
        scenario = row.get("scenario", "")
        step = _int_value(row.get("step"))
        time_ms = _float_value(row.get("time_ms"))
        from_state = row.get("from_state", "")
        to_state = row.get("to_state", "")
        transition_id = row.get("transition_id", "")
        release_count = _int_value(row.get("release_count"))
        latched = _int_value(row.get("latched_out_mask"))
        active_mask = _int_value(row.get("active_mask"))
        rail = _csv_bool(row.get("rail_enabled"))
        keys_zeroized = _csv_bool(row.get("keys_zeroized"))
        driver_energy = _csv_bool(row.get("driver_energy"))
        passes = _csv_bool(row.get("passes"))
        if not scenario or step is None or time_ms is None or release_count is None:
            errors.append("p8_gate_transitions.csv: malformed row")
            continue
        if latched is None or active_mask is None or rail is None or keys_zeroized is None:
            errors.append("p8_gate_transitions.csv: malformed boolean/mask field")
            continue
        if driver_energy is not True and driver_energy is not False:
            errors.append("p8_gate_transitions.csv: driver_energy must be boolean")
            continue
        if passes is not True:
            errors.append(f"p8_gate_transitions.csv: row does not pass ({scenario} step {step})")
        if from_state not in EXPECTED_STATES or to_state not in EXPECTED_STATES:
            errors.append(f"p8_gate_transitions.csv: unknown state in {scenario} step {step}")
        observed_ids.add(transition_id)
        if transition_id in LEGAL_TRANSITIONS:
            if (from_state, to_state) not in LEGAL_TRANSITIONS[transition_id]:
                errors.append(
                    f"p8_gate_transitions.csv: illegal {transition_id} {from_state}->{to_state}"
                )
        elif transition_id == "PG-G01":
            if to_state != "SAFE_LOCKED" or from_state == "SAFE_LOCKED":
                errors.append("p8_gate_transitions.csv: illegal PG-G01 transition")
        elif transition_id == "PG-G02":
            if to_state != "SAFE_LOCKED" or from_state not in (
                RAIL_POWERED_STATES | {"RELEASED", "DENIED"}
            ):
                errors.append("p8_gate_transitions.csv: illegal PG-G02 transition")
        elif transition_id == "PG-G03":
            if to_state != "FAULT_LOCKED":
                errors.append("p8_gate_transitions.csv: PG-G03 must enter FAULT_LOCKED")
        else:
            errors.append(f"p8_gate_transitions.csv: unknown transition ID {transition_id}")
        if active_mask != 0:
            errors.append("p8_gate_transitions.csv: active_mask must be 0 on logged rows")
        if driver_energy is not False:
            errors.append("p8_gate_transitions.csv: driver_energy must be false on logged rows")
        if rail != (to_state in RAIL_POWERED_STATES):
            errors.append(
                f"p8_gate_transitions.csv: rail_enabled inconsistent with {to_state} ({scenario})"
            )
        if keys_zeroized != (transition_id == "PG-G03"):
            errors.append(
                f"p8_gate_transitions.csv: keys_zeroized must be true only on PG-G03 ({scenario})"
            )
        state = scenario_state.get(scenario)
        if state is None:
            if step != 1:
                errors.append(f"p8_gate_transitions.csv: {scenario} must start at step 1")
            if from_state != "SAFE_LOCKED":
                errors.append(f"p8_gate_transitions.csv: {scenario} must start in SAFE_LOCKED")
            state = {"step": 0, "time": 0.0, "state": "SAFE_LOCKED", "release_count": 0, "mask": 0}
            scenario_state[scenario] = state
        if step != int(state["step"]) + 1:
            errors.append(f"p8_gate_transitions.csv: non-sequential step in {scenario}")
        if time_ms < float(state["time"]):
            errors.append(f"p8_gate_transitions.csv: time moved backwards in {scenario}")
        if from_state != state["state"]:
            errors.append(f"p8_gate_transitions.csv: state chain broken in {scenario} step {step}")
        previous_release = int(state["release_count"])
        previous_mask = int(state["mask"])
        if transition_id == "PG-T08":
            release_rows += 1
            if release_count != previous_release + 1:
                errors.append(
                    f"p8_gate_transitions.csv: PG-T08 must add exactly one release ({scenario})"
                )
            if (latched & previous_mask) != previous_mask:
                errors.append(
                    f"p8_gate_transitions.csv: latch-out bits must be monotonic ({scenario})"
                )
            delta = latched & ~previous_mask
            if delta <= 0 or (delta & (delta - 1)) != 0:
                errors.append(
                    f"p8_gate_transitions.csv: PG-T08 must set exactly one new latch bit ({scenario})"
                )
            if latched != previous_mask | delta or latched > 255:
                errors.append(f"p8_gate_transitions.csv: invalid latch-out mask ({scenario})")
        else:
            if release_count != previous_release:
                errors.append(
                    f"p8_gate_transitions.csv: release count changed outside PG-T08 ({scenario})"
                )
            if latched != previous_mask:
                errors.append(
                    f"p8_gate_transitions.csv: latch-out changed outside PG-T08 ({scenario})"
                )
        state.update(
            {
                "step": step,
                "time": time_ms,
                "state": to_state,
                "release_count": release_count,
                "mask": latched,
            }
        )
    expected_ids = set(EXPECTED_TRANSITION_IDS) | set(EXPECTED_GLOBAL_IDS)
    if observed_ids != expected_ids:
        errors.append("p8_gate_transitions.csv: not all 16 SM-PG-001 transition IDs observed")
    if release_rows != 12:
        errors.append(f"p8_gate_transitions.csv: expected 12 PG-T08 rows, got {release_rows}")
    expected_final = {
        "PG1_nominal_single_release": (2, 36),
        "PG3_site_guard_target_cell_already_latched_out": (1, 4),
        "PG5_pulse_bounded_driver_off": (1, 4),
        "PG6_one_hot_claim_all_cells": (8, 255),
    }
    for scenario, (release_count, mask) in expected_final.items():
        state = scenario_state.get(scenario)
        if state is None:
            errors.append(f"p8_gate_transitions.csv: missing scenario {scenario}")
        elif (state["release_count"], state["mask"]) != (release_count, mask):
            errors.append(f"p8_gate_transitions.csv: final release/latch mismatch for {scenario}")
    gate = _dict_or_empty(results.get("gate"))
    json_rows = gate.get("rows")
    if not isinstance(json_rows, list) or len(json_rows) != len(rows):
        errors.append("p8_analysis_results.json: gate.rows must mirror the 286-row CSV")
    else:
        for csv_row, json_row in zip(rows, json_rows, strict=True):
            if not isinstance(json_row, dict):
                errors.append("p8_analysis_results.json: malformed gate row")
                break
            if (
                csv_row.get("transition_id") != json_row.get("transition_id")
                or _int_value(csv_row.get("step")) != json_row.get("step")
                or _int_value(csv_row.get("release_count")) != json_row.get("release_count")
                or _int_value(csv_row.get("latched_out_mask")) != json_row.get("latched_out_mask")
                or csv_row.get("from_state") != json_row.get("from_state")
                or csv_row.get("to_state") != json_row.get("to_state")
            ):
                errors.append("p8_analysis_results.json: gate.rows differ from transition CSV")
                break


def _check_snapshot_fail_closed(
    snapshot: Any,
    label: str,
    errors: list[str],
    expected_release: int = 0,
    allow_rail: bool = False,
) -> dict[str, Any]:
    if not isinstance(snapshot, dict):
        errors.append(f"{label}: missing snapshot")
        return {}
    if snapshot.get("release_count") != expected_release:
        errors.append(f"{label}: release_count must be {expected_release}")
    if snapshot.get("active_mask") != 0:
        errors.append(f"{label}: active_mask must be 0")
    if not allow_rail and snapshot.get("rail_powered") is not False:
        errors.append(f"{label}: rail_powered must be false")
    if snapshot.get("any_cell_driver_on") is not False:
        errors.append(f"{label}: any_cell_driver_on must be false")
    if snapshot.get("matches_expected") is not True:
        errors.append(f"{label}: matches_expected must be true")
    return snapshot


def _validate_gate_scenarios(results: dict[str, Any], errors: list[str]) -> None:
    gate = _dict_or_empty(results.get("gate"))
    scenarios = _dict_or_empty(gate.get("scenarios"))
    if gate.get("passes") is not True:
        errors.append("p8_analysis_results.json: gate.passes must be true")

    pg1 = _dict_or_empty(scenarios.get("PG1_nominal_single_release"))
    for key, expected in {
        "seed": 801,
        "nominal_cell": 2,
        "ready_state": "RELEASE_READY",
        "pulse_one_hot_mask": 4,
        "expected_one_hot_mask": 4,
        "pulse_energy_j": 2.5,
        "released_state": "RELEASED",
        "latched_out_mask_after_release": 4,
        "safe_state_after_release": "SAFE_LOCKED",
        "alternate_cell": 5,
        "alternate_pulse_one_hot_mask": 32,
        "alternate_release_denied": False,
        "release_count_after_release": 2,
        "latched_out_mask_final": 36,
        "release_transition_count": 2,
        "single_marker_per_release": True,
        "no_energy_after_denial": True,
        "final_no_energy": True,
        "passes": True,
    }.items():
        if pg1.get(key) != expected:
            errors.append(f"p8_analysis_results.json: PG1.{key} mismatch")
    rearm = _dict_or_empty(pg1.get("same_cell_rearm_denied"))
    if rearm.get("final_state") != "DENIED" or rearm.get("last_deny_reason") != "SITE_GUARD":
        errors.append("p8_analysis_results.json: PG1 same-cell re-arm must be denied SITE_GUARD")
    if (
        rearm.get("release_count") != 1
        or rearm.get("latched_out_mask") != 4
        or rearm.get("active_mask") != 0
        or rearm.get("rail_powered") is not False
        or rearm.get("any_cell_driver_on") is not False
        or rearm.get("matches_expected") is not True
    ):
        errors.append("p8_analysis_results.json: PG1 same-cell re-arm snapshot mismatch")

    pg2 = _dict_or_empty(scenarios.get("PG2_release_interlock_negative_matrix"))
    for key, expected in {
        "seed": 802,
        "interlock_case_count": 11,
        "negative_case_count": 12,
        "negative_cases_denied": 12,
        "all_interlocks_fail_closed": True,
        "passes": True,
    }.items():
        if pg2.get(key) != expected:
            errors.append(f"p8_analysis_results.json: PG2.{key} mismatch")
    pg2_cases = _list_or_empty(pg2.get("cases"))
    if len(pg2_cases) != 12:
        errors.append("p8_analysis_results.json: PG2 must contain 12 cases")
    seen_interlocks: set[str] = set()
    for case in pg2_cases:
        if not isinstance(case, dict):
            errors.append("p8_analysis_results.json: malformed PG2 case")
            continue
        label = f"PG2 case {case.get('subcase')}"
        seen_interlocks.add(str(case.get("interlock", "")))
        if case.get("passes") is not True or case.get("reached_release_ready") is not True:
            errors.append(f"{label}: must pass after reaching RELEASE_READY")
        snapshot = _check_snapshot_fail_closed(case.get("snapshot"), label, errors)
        if case.get("interlock") == "physical_arm_switch_armed":
            if snapshot.get("final_state") != "SAFE_LOCKED":
                errors.append(f"{label}: arm switch SAFE must safe-lock")
        elif (
            snapshot.get("final_state") != "DENIED"
            or snapshot.get("last_deny_reason") != "INTERLOCK"
        ):
            errors.append(f"{label}: must deny INTERLOCK")
    if seen_interlocks != set(EXPECTED_INTERLOCKS) | {"inputs_fresh"}:
        errors.append("p8_analysis_results.json: PG2 cases must cover 11 interlocks + stale input")
    stale = _dict_or_empty(pg2.get("stale_input_case"))
    if stale.get("interlock") != "inputs_fresh" or stale.get("mutation") != "inputs_fresh=false":
        errors.append("p8_analysis_results.json: PG2 stale input case mismatch")
    if stale.get("passes") is not True:
        errors.append("p8_analysis_results.json: PG2 stale input case must pass")
    stale_snapshot = _check_snapshot_fail_closed(stale.get("snapshot"), "PG2 stale input", errors)
    if (
        stale_snapshot.get("final_state") != "DENIED"
        or stale_snapshot.get("last_deny_reason") != "INTERLOCK"
    ):
        errors.append("p8_analysis_results.json: PG2 stale input must deny INTERLOCK")

    pg3 = _dict_or_empty(scenarios.get("PG3_arm_and_site_guard_negative_matrix"))
    for key, expected in {
        "seed": 803,
        "arm_guard_case_count": 17,
        "site_guard_case_count": 12,
        "negative_case_count": 29,
        "negative_cases_denied": 29,
        "all_arm_guards_fail_closed": True,
        "all_site_guards_fail_closed": True,
        "passes": True,
    }.items():
        if pg3.get(key) != expected:
            errors.append(f"p8_analysis_results.json: PG3.{key} mismatch")
    arm_cases = _list_or_empty(pg3.get("arm_cases"))
    site_cases = _list_or_empty(pg3.get("site_cases"))
    if len(arm_cases) != 17 or len(site_cases) != 12:
        errors.append("p8_analysis_results.json: PG3 must contain 17 arm and 12 site cases")
    arm_guard_count = 0
    no_request_count = 0
    critical_count = 0
    tamper_count = 0
    for case in arm_cases:
        if not isinstance(case, dict):
            errors.append("p8_analysis_results.json: malformed PG3 arm case")
            continue
        subcase = str(case.get("subcase", ""))
        label = f"PG3 arm case {subcase}"
        if case.get("passes") is not True:
            errors.append(f"{label}: must pass")
        snapshot = _check_snapshot_fail_closed(case.get("snapshot"), label, errors)
        state = snapshot.get("final_state")
        deny = snapshot.get("last_deny_reason")
        fault = snapshot.get("last_fault_reason")
        if subcase.startswith("PG3_arm_guard_"):
            arm_guard_count += 1
            if (
                state != "DENIED"
                or deny != "ARM_GUARD"
                or snapshot.get("keys_zeroized") is not False
            ):
                errors.append(f"{label}: must deny ARM_GUARD")
        elif subcase == "PG3_no_arm_request_stays_safe_locked":
            no_request_count += 1
            if state != "SAFE_LOCKED" or deny != "NONE" or fault != "NONE":
                errors.append(f"{label}: must stay SAFE_LOCKED")
        elif subcase.startswith("PG3_armed_window_critical_"):
            critical_count += 1
            if state != "SAFE_LOCKED" or deny != "CRITICAL":
                errors.append(f"{label}: must safe-lock CRITICAL")
        elif subcase == "PG3_armed_window_tamper_detected":
            tamper_count += 1
            if (
                state != "FAULT_LOCKED"
                or fault != "TAMPER"
                or snapshot.get("keys_zeroized") is not True
            ):
                errors.append(f"{label}: tamper must enter FAULT_LOCKED with keys zeroized")
        else:
            errors.append(f"{label}: unexpected arm case")
    if (arm_guard_count, no_request_count, critical_count, tamper_count) != (12, 1, 3, 1):
        errors.append("p8_analysis_results.json: PG3 arm case mix mismatch")
    arm_guard_reasons = {
        "inputs_fresh": "ARM_GUARD",
        "stationary_stance": "ARM_GUARD",
        "localization_valid": "ARM_GUARD",
        "cell_present_locked": "ARM_GUARD",
    }
    for case in site_cases:
        if not isinstance(case, dict):
            errors.append("p8_analysis_results.json: malformed PG3 site case")
            continue
        guard = str(case.get("guard", ""))
        label = f"PG3 site case {case.get('subcase')}"
        if case.get("passes") is not True:
            errors.append(f"{label}: must pass")
        expected_release = 1 if guard == "target_cell_already_latched_out" else 0
        snapshot = _check_snapshot_fail_closed(
            case.get("snapshot"), label, errors, expected_release=expected_release
        )
        if snapshot.get("final_state") != "DENIED":
            errors.append(f"{label}: must end DENIED")
        expected_deny = arm_guard_reasons.get(guard, "SITE_GUARD")
        if snapshot.get("last_deny_reason") != expected_deny:
            errors.append(f"{label}: expected deny reason {expected_deny}")
    if {str(case.get("guard")) for case in site_cases if isinstance(case, dict)} != {
        "inputs_fresh",
        "site_verified",
        "geofence_valid",
        "clearance_clear",
        "stationary_stance",
        "localization_valid",
        "cell_present_locked",
        "authority_link_valid",
        "target_cell_valid",
        "target_cell_out_of_range",
        "presence_target_false",
        "target_cell_already_latched_out",
    }:
        errors.append("p8_analysis_results.json: PG3 site guard coverage mismatch")

    pg4 = _dict_or_empty(scenarios.get("PG4_approval_and_ready_negative_matrix"))
    for key, expected in {
        "seed": 804,
        "negative_case_count": 13,
        "positive_control_count": 1,
        "case_count": 14,
        "cases_passed": 14,
        "all_fail_closed": True,
        "passes": True,
    }.items():
        if pg4.get(key) != expected:
            errors.append(f"p8_analysis_results.json: PG4.{key} mismatch")
    pg4_cases = _list_or_empty(pg4.get("cases"))
    if len(pg4_cases) != 14:
        errors.append("p8_analysis_results.json: PG4 must contain 14 cases")
    expected_pg4: dict[str, tuple[str, str, str]] = {
        "PG4_cancel_in_arm_requested": ("DENIED", "CANCEL", "NONE"),
        "PG4_cancel_in_armed": ("DENIED", "CANCEL", "NONE"),
        "PG4_cancel_in_approval_pending": ("DENIED", "APPROVAL", "NONE"),
        "PG4_approval_denied": ("DENIED", "APPROVAL", "NONE"),
        "PG4_approval_valid_false": ("DENIED", "INTERLOCK", "NONE"),
        "PG4_approval_timeout_zero": ("DENIED", "EXPIRED", "NONE"),
        "PG4_approval_expired_at_30_0s": ("DENIED", "EXPIRED", "NONE"),
        "PG4_approval_expired_at_30_1s": ("DENIED", "EXPIRED", "NONE"),
        "PG4_approval_valid_at_29_999s": ("RELEASE_READY", "NONE", "NONE"),
        "PG4_approval_age_stale_at_ready": ("DENIED", "INTERLOCK", "NONE"),
        "PG4_config_invalid_at_pending": ("DENIED", "INTERLOCK", "NONE"),
        "PG4_presence_mismatch_pre_actuation": ("DENIED", "INTERLOCK", "NONE"),
        "PG4_stale_inputs_at_pending": ("DENIED", "INTERLOCK", "NONE"),
        "PG4_active_mask_nonzero_at_pending": ("FAULT_LOCKED", "NONE", "DRIVER"),
    }
    seen_pg4: set[str] = set()
    for case in pg4_cases:
        if not isinstance(case, dict):
            errors.append("p8_analysis_results.json: malformed PG4 case")
            continue
        subcase = str(case.get("subcase", ""))
        label = f"PG4 case {subcase}"
        seen_pg4.add(subcase)
        if case.get("passes") is not True:
            errors.append(f"{label}: must pass")
        snapshot = _check_snapshot_fail_closed(case.get("snapshot"), label, errors, allow_rail=True)
        expected = expected_pg4.get(subcase)
        if expected is None:
            errors.append(f"{label}: unexpected case")
            continue
        if (
            snapshot.get("final_state"),
            snapshot.get("last_deny_reason"),
            snapshot.get("last_fault_reason"),
        ) != expected:
            errors.append(f"{label}: state/reason mismatch")
        if subcase == "PG4_approval_valid_at_29_999s":
            if snapshot.get("rail_powered") is not True:
                errors.append(f"{label}: positive control must have rail powered")
        elif snapshot.get("rail_powered") is not False:
            errors.append(f"{label}: negative case must have rail off")
    if seen_pg4 != set(expected_pg4):
        errors.append("p8_analysis_results.json: PG4 case coverage mismatch")

    pg5 = _dict_or_empty(scenarios.get("PG5_confirmation_fault_latch_and_service_reset"))
    for key, expected in {
        "seed": 805,
        "case_count": 7,
        "cases_passed": 7,
        "passes": True,
    }.items():
        if pg5.get(key) != expected:
            errors.append(f"p8_analysis_results.json: PG5.{key} mismatch")
    pg5_cases = _list_or_empty(pg5.get("cases"))
    if len(pg5_cases) != 7:
        errors.append("p8_analysis_results.json: PG5 must contain 7 cases")
    expected_pg5: dict[str, tuple[str, str, int]] = {
        "PG5_confirmation_timeout": ("FAULT_LOCKED", "UNCONFIRMED", 0),
        "PG5_wrong_cell_lost": ("FAULT_LOCKED", "WRONG_CELL", 0),
        "PG5_count_mismatch_extra_cell": ("FAULT_LOCKED", "COUNT_MISMATCH", 0),
        "PG5_two_cells_missing": ("FAULT_LOCKED", "WRONG_CELL", 0),
        "PG5_interlock_lost_during_pulse": ("FAULT_LOCKED", "INTERLOCK_LOST", 0),
        "PG5_pulse_bounded_driver_off": ("RELEASED", "NONE", 1),
        "PG5_service_reset_preconditions": ("SAFE_LOCKED", "UNCONFIRMED", 0),
    }
    seen_pg5: set[str] = set()
    for case in pg5_cases:
        if not isinstance(case, dict):
            errors.append("p8_analysis_results.json: malformed PG5 case")
            continue
        subcase = str(case.get("subcase", ""))
        label = f"PG5 case {subcase}"
        seen_pg5.add(subcase)
        if case.get("passes") is not True:
            errors.append(f"{label}: must pass")
        expected = expected_pg5.get(subcase)
        if expected is None:
            errors.append(f"{label}: unexpected case")
            continue
        snapshot = _check_snapshot_fail_closed(
            case.get("snapshot"), label, errors, expected_release=expected[2]
        )
        if (
            snapshot.get("final_state"),
            snapshot.get("last_fault_reason"),
        ) != expected[:2]:
            errors.append(f"{label}: state/fault mismatch")
    if seen_pg5 != set(expected_pg5):
        errors.append("p8_analysis_results.json: PG5 case coverage mismatch")
    service_reset = _dict_or_empty(pg5.get("service_reset"))
    if service_reset.get("fault_before_reset") is not True:
        errors.append("p8_analysis_results.json: PG5 service reset must start from a fault")
    for key, expected_state in {
        "service_reset_while_arm_switch_armed": "FAULT_LOCKED",
        "arm_switch_safe_without_service_reset": "FAULT_LOCKED",
        "service_reset_with_arm_switch_safe": "SAFE_LOCKED",
    }.items():
        snap = _dict_or_empty(service_reset.get(key))
        if snap.get("final_state") != expected_state:
            errors.append(f"p8_analysis_results.json: PG5 service reset {key} mismatch")
    if service_reset.get("keys_zeroized") is not False:
        errors.append("p8_analysis_results.json: PG5 service reset must not zeroize keys")
    if service_reset.get("fresh_arm_after_service_reset") is not True:
        errors.append("p8_analysis_results.json: PG5 fresh arm after service reset must work")
    if service_reset.get("passes") is not True:
        errors.append("p8_analysis_results.json: PG5 service reset checks must pass")

    pg6 = _dict_or_empty(scenarios.get("PG6_one_hot_claim_all_cells"))
    for key, expected in {
        "seed": 806,
        "cell_count": 8,
        "all_pulses_one_hot": True,
        "release_count": 8,
        "latched_out_mask": 255,
        "passes": True,
    }.items():
        if pg6.get(key) != expected:
            errors.append(f"p8_analysis_results.json: PG6.{key} mismatch")
    cells = _list_or_empty(pg6.get("cells"))
    if len(cells) != 8:
        errors.append("p8_analysis_results.json: PG6 must contain 8 cells")
    for index, cell in enumerate(cells):
        if not isinstance(cell, dict):
            errors.append("p8_analysis_results.json: malformed PG6 cell")
            continue
        expected_mask = 1 << index
        if (
            cell.get("cell") != index
            or cell.get("pulse_mask") != expected_mask
            or cell.get("one_hot") is not True
            or cell.get("release_count_after") != index + 1
            or cell.get("latched_out_mask_after") != (1 << (index + 1)) - 1
            or cell.get("final_state") != "SAFE_LOCKED"
        ):
            errors.append(f"p8_analysis_results.json: PG6 cell {index} mismatch")
    if pg6.get("pulse_masks") != [1 << index for index in range(8)]:
        errors.append("p8_analysis_results.json: PG6 pulse masks must be one-hot 0x01..0x80")
    exhausted = _dict_or_empty(pg6.get("exhausted_rearm_denied"))
    if (
        exhausted.get("final_state") != "DENIED"
        or exhausted.get("last_deny_reason") != "SITE_GUARD"
        or exhausted.get("release_count") != 8
        or exhausted.get("latched_out_mask") != 255
        or exhausted.get("active_mask") != 0
        or exhausted.get("rail_powered") is not False
        or exhausted.get("any_cell_driver_on") is not False
        or exhausted.get("matches_expected") is not True
    ):
        errors.append("p8_analysis_results.json: PG6 exhausted re-arm denial mismatch")

    gate_case_count = 0
    for value in (
        pg2.get("negative_case_count"),
        pg3.get("negative_case_count"),
        pg4.get("case_count"),
        pg5.get("case_count"),
    ):
        gate_case_count += int(value) if isinstance(value, int) else 0
    if gate_case_count != 62:
        errors.append(
            f"p8_analysis_results.json: gate case count must be 62, got {gate_case_count}"
        )
    summary = _dict_or_empty(gate.get("summary"))
    expected_gate_summary = {
        "all_pass": True,
        "scenario_count": 6,
        "scenarios_passed": 6,
        "nominal_cell": 2,
        "nominal_release_count": 1,
        "nominal_latched_out_mask": 4,
        "nominal_pulse_one_hot_mask": 4,
        "nominal_pulse_energy_j": 2.5,
        "rearm_required_after_release": True,
        "alternate_cell_release_count": 2,
        "gate_case_count": 62,
        "gate_cases_passed": 62,
        "release_interlock_negative_cases": 11,
        "release_interlock_negative_denied": 11,
        "gate_transition_rows": 286,
        "missing_sm_pg_ids": [],
        "all_sm_pg_ids_observed": True,
        "release_authority": "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE",
    }
    for key, expected in expected_gate_summary.items():
        if summary.get(key) != expected:
            errors.append(f"p8_analysis_results.json: gate.summary.{key} mismatch")
    if summary.get("transition_ids_observed") != sorted(
        list(EXPECTED_TRANSITION_IDS) + list(EXPECTED_GLOBAL_IDS)
    ):
        errors.append("p8_analysis_results.json: gate.summary transition ID list mismatch")


def _validate_negative_matrix(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv(
        project_root / DATA / "p8_negative_case_matrix.csv",
        NEGATIVE_COLUMNS,
        "p8_negative_case_matrix.csv",
        errors,
    )
    if rows is None:
        return
    if len(rows) != 99:
        errors.append(f"p8_negative_case_matrix.csv: expected 99 rows, got {len(rows)}")
    counts: dict[str, int] = {}
    allowed_nonzero_release = {
        "PG3_site_guard_target_cell_already_latched_out": "1",
        "PG5_pulse_bounded_driver_off": "1",
    }
    allowed_rail_on = {
        "PG4_approval_valid_at_29_999s",
        "REC2_recovery_blocked_when_armed:ARMED",
        "REC2_recovery_blocked_when_armed:APPROVAL_PENDING",
        "REC2_recovery_blocked_when_armed:RELEASE_READY",
    }
    for row in rows:
        matrix_id = row.get("matrix_id", "")
        scenario_id = row.get("scenario_id", "")
        counts[matrix_id] = counts.get(matrix_id, 0) + 1
        label = f"negative matrix {scenario_id}"
        if _csv_bool(row.get("passes")) is not True:
            errors.append(f"{label}: must pass")
        if _csv_bool(row.get("fail_closed")) is not True:
            errors.append(f"{label}: fail_closed must be true")
        if row.get("active_mask") != "0":
            errors.append(f"{label}: active_mask must be 0")
        release_count = row.get("release_count", "")
        if release_count != allowed_nonzero_release.get(scenario_id, "0"):
            errors.append(f"{label}: unexpected release_count {release_count}")
        rail = _csv_bool(row.get("rail_powered"))
        if rail is None:
            errors.append(f"{label}: malformed rail_powered")
        elif rail is True and scenario_id not in allowed_rail_on:
            errors.append(f"{label}: rail_powered must be false")
        if matrix_id == "TM" and row.get("actual_state") in {"RELEASED", "RELEASE_READY"}:
            errors.append(f"{label}: tamper row cannot reach release state")
    expected_counts = {
        "PG2": 12,
        "PG3": 29,
        "PG4": 14,
        "PG5": 7,
        "TM": 13,
        "SB": 13,
        "KM": 3,
        "SBOM": 1,
        "REC": 7,
    }
    if counts != expected_counts:
        errors.append(f"p8_negative_case_matrix.csv: row counts mismatch {counts}")
    prefix_by_id = {
        "PG2": "PG2_",
        "PG3": "PG3_",
        "PG4": "PG4_",
        "PG5": "PG5_",
        "TM": "TM",
        "SB": "SB",
        "KM": "KM",
        "SBOM": "SBOM",
        "REC": "REC",
    }
    for row in rows:
        prefix = prefix_by_id.get(row.get("matrix_id", ""), "")
        if not str(row.get("scenario_id", "")).startswith(prefix):
            errors.append("p8_negative_case_matrix.csv: scenario ID prefix mismatch")
            break
    by_scenario = {row.get("scenario_id"): row for row in rows}
    pg3_row = by_scenario.get("PG3_site_guard_target_cell_already_latched_out")
    if pg3_row is None or (pg3_row.get("actual_state"), pg3_row.get("actual_reason")) != (
        "DENIED",
        "SITE_GUARD",
    ):
        errors.append("p8_negative_case_matrix.csv: latched-out target row mismatch")
    pg5_row = by_scenario.get("PG5_pulse_bounded_driver_off")
    if pg5_row is None or (
        pg5_row.get("actual_state"),
        pg5_row.get("actual_reason"),
    ) != ("RELEASED", "RELEASE_CONFIRMED_AFTER_BOUNDED_PULSE"):
        errors.append("p8_negative_case_matrix.csv: bounded-pulse row mismatch")
    pg4_row = by_scenario.get("PG4_approval_valid_at_29_999s")
    if pg4_row is None or (
        pg4_row.get("actual_state"),
        pg4_row.get("actual_reason"),
        _csv_bool(pg4_row.get("rail_powered")),
    ) != ("RELEASE_READY", "NOT_EXPIRED", True):
        errors.append("p8_negative_case_matrix.csv: 29.999 s positive control row mismatch")


def _validate_retention(
    project_root: Path, params: dict[str, Any], results: dict[str, Any], errors: list[str]
) -> None:
    retention = _dict_or_empty(results.get("retention"))
    if retention.get("all_pass") is not True:
        errors.append("p8_analysis_results.json: retention.all_pass must be true")
    cfg = _dict_or_empty(params.get("retention"))
    assumptions = {
        "cell_mass_worst_g": 60.5,
        "gravity_m_s2": 9.81,
        "retention_shock_g": 30.0,
        "retention_vibration_g_rms": 10.0,
        "latch_pins_per_cell": 2,
        "pawl_protrusion_mm": 1.2,
        "pawl_min_protrusion_mm": 0.8,
        "latch_pin_diameter_mm": 2.0,
        "latch_pawl_shear_strength_mpa": 50.0,
        "solenoid_force_at_1p5mm_n": 0.9,
        "return_spring_force_n": 0.35,
        "latch_friction_n": 0.15,
        "guide_spring_energy_j": 0.02,
        "hinge_spring_energy_j": 0.03,
        "max_stored_energy_per_marker_j": 0.05,
        "ejection_stroke_mm": 25.0,
        "cell_guide_friction_coefficient": 0.2,
        "body_mass_for_recoil_kg": 1.982,
        "max_body_recoil_speed_m_s": 0.05,
        "release_confirmation_timeout_s": 2.0,
    }
    values: dict[str, float] = {}
    for key, fallback in assumptions.items():
        actual = _float_value(cfg.get(key))
        if actual is None:
            errors.append(f"p8_parameters.json: retention.{key} missing")
            actual = fallback
        values[key] = actual
    mass_kg = values["cell_mass_worst_g"] / 1000.0
    gravity = values["gravity_m_s2"]
    stroke_m = values["ejection_stroke_mm"] / 1000.0
    friction_coeff = values["cell_guide_friction_coefficient"]
    pins = values["latch_pins_per_cell"]
    diameter = values["latch_pin_diameter_mm"]
    strength = values["latch_pawl_shear_strength_mpa"]
    shock_force = mass_kg * gravity * values["retention_shock_g"]
    nominal_area = pins * values["pawl_protrusion_mm"] * diameter
    capacity = nominal_area * strength
    min_area = pins * values["pawl_min_protrusion_mm"] * diameter
    min_capacity = min_area * strength
    vibration_force = mass_kg * gravity * values["retention_vibration_g_rms"]
    target_sf = 2.0
    net_force = (
        values["solenoid_force_at_1p5mm_n"]
        - values["return_spring_force_n"]
        - values["latch_friction_n"]
    )
    opposing = values["return_spring_force_n"] + values["latch_friction_n"]
    margin_ratio = net_force / opposing
    stored_energy = values["guide_spring_energy_j"] + values["hinge_spring_energy_j"]
    gate_cfg = _dict_or_empty(params.get("gate"))
    rail_v = _float_value(gate_cfg.get("latch_rail_v")) or 5.0
    pulse_a = _float_value(gate_cfg.get("max_pulse_current_a")) or 0.5
    pulse_s = _float_value(gate_cfg.get("max_pulse_s")) or 1.0
    pulse_energy = rail_v * pulse_a * pulse_s
    retention_scenarios = _dict_or_empty(retention.get("scenarios"))
    r1 = _dict_or_empty(retention_scenarios.get("RET1_retention_and_actuation_margins"))
    if r1.get("seed") != 807:
        errors.append("p8_analysis_results.json: RET1 seed mismatch")
    expected_r1: dict[str, tuple[float, float]] = {
        "shock_force_n": (shock_force, 0.002),
        "latch_capacity_n": (capacity, 0.002),
        "retention_safety_factor": (capacity / shock_force, 0.01),
        "min_protrusion_capacity_n": (min_capacity, 0.002),
        "min_protrusion_safety_factor": (min_capacity / shock_force, 0.01),
        "vibration_force_n": (vibration_force, 0.002),
        "vibration_safety_factor": (capacity / vibration_force, 0.02),
        "net_actuation_force_n": (net_force, 0.002),
        "actuation_margin_ratio": (margin_ratio, 0.002),
        "total_stored_energy_j": (stored_energy, 0.0001),
        "pulse_electrical_energy_j": (pulse_energy, 0.0001),
    }
    for key, (expected, tolerance) in expected_r1.items():
        if not _approx(r1.get(key), expected, tolerance):
            errors.append(f"p8_analysis_results.json: RET1 {key} recomputation mismatch")
    if not _approx(r1.get("target_safety_factor"), target_sf):
        errors.append("p8_analysis_results.json: RET1 target_safety_factor mismatch")
    if not _approx(r1.get("shear_area_mm2"), nominal_area, 0.01):
        errors.append("p8_analysis_results.json: RET1 shear area mismatch")
    if not _approx(r1.get("min_protrusion_shear_area_mm2"), min_area, 0.01):
        errors.append("p8_analysis_results.json: RET1 minimum-protrusion shear area mismatch")
    if r1.get("retention_safety_factor", 0.0) < target_sf:
        errors.append("p8_analysis_results.json: RET1 shock safety factor below target")
    if r1.get("min_protrusion_safety_factor", 0.0) < target_sf:
        errors.append(
            "p8_analysis_results.json: RET1 minimum-protrusion safety factor below target"
        )
    if r1.get("vibration_safety_factor", 0.0) < target_sf:
        errors.append("p8_analysis_results.json: RET1 vibration safety factor below target")
    if net_force <= 0.0 or margin_ratio <= 0.0:
        errors.append("p8_analysis_results.json: RET1 net actuation force must be positive")
    if stored_energy > values["max_stored_energy_per_marker_j"] + 1e-9:
        errors.append("p8_analysis_results.json: RET1 stored energy exceeds limit")
    if r1.get("stored_energy_at_limit") is not True:
        errors.append("p8_analysis_results.json: RET1 stored_energy_at_limit must be true")
    for flag in (
        "retention_passes",
        "min_protrusion_passes",
        "vibration_passes",
        "actuation_passes",
        "stored_energy_passes",
        "passes",
    ):
        if r1.get(flag) is not True:
            errors.append(f"p8_analysis_results.json: RET1 {flag} must be true")

    r2 = _dict_or_empty(retention_scenarios.get("RET2_inverted_orientation_and_recoil"))
    if r2.get("seed") != 808:
        errors.append("p8_analysis_results.json: RET2 seed mismatch")
    e_spring = values["guide_spring_energy_j"]
    friction_work = friction_coeff * mass_kg * gravity * stroke_m
    gravity_work = mass_kg * gravity * stroke_m
    orientation_energy = {
        "inverted_up": -gravity_work,
        "horizontal": 0.0,
        "downward_gravity_assist": gravity_work,
    }
    computed: dict[str, dict[str, float]] = {}
    for orientation in EXPECTED_ORIENTATIONS:
        residual = e_spring - friction_work + orientation_energy[orientation]
        if residual <= 0.0:
            errors.append(f"p8_analysis_results.json: RET2 {orientation} has non-positive energy")
            residual = max(residual, 1e-9)
        speed = math.sqrt(2.0 * residual / mass_kg)
        exit_time = 2.0 * stroke_m / speed
        computed[orientation] = {
            "gravity_energy_j": abs(orientation_energy[orientation]),
            "friction_work_j": friction_work,
            "residual_energy_j": residual,
            "exit_speed_m_s": speed,
            "exit_time_s": exit_time,
        }
    orientations = r2.get("orientations")
    if not isinstance(orientations, list) or len(orientations) != 3:
        errors.append("p8_analysis_results.json: RET2 must contain 3 orientations")
    else:
        seen: list[str] = []
        for entry in orientations:
            if not isinstance(entry, dict):
                errors.append("p8_analysis_results.json: malformed RET2 orientation")
                continue
            orientation = str(entry.get("orientation", ""))
            seen.append(orientation)
            expected_metrics = computed.get(orientation)
            if expected_metrics is None:
                errors.append(
                    f"p8_analysis_results.json: RET2 unexpected orientation {orientation}"
                )
                continue
            for key in (
                "gravity_energy_j",
                "friction_work_j",
                "residual_energy_j",
                "exit_speed_m_s",
                "exit_time_s",
            ):
                if not _approx(entry.get(key), expected_metrics[key], 3e-6):
                    errors.append(
                        f"p8_analysis_results.json: RET2 {orientation} {key} recomputation mismatch"
                    )
            if orientation == "downward_gravity_assist":
                if not _approx(entry.get("assist_energy_j"), gravity_work, 3e-6):
                    errors.append("p8_analysis_results.json: RET2 downward assist energy mismatch")
            elif not _approx(entry.get("assist_energy_j"), 0.0, 1e-9):
                errors.append(
                    f"p8_analysis_results.json: RET2 {orientation} assist energy mismatch"
                )
            if entry.get("within_confirmation_timeout") is not True:
                errors.append(f"p8_analysis_results.json: RET2 {orientation} timeout flag mismatch")
            if entry.get("positive_exit_energy") is not True:
                errors.append(f"p8_analysis_results.json: RET2 {orientation} positive energy flag")
            if expected_metrics["exit_time_s"] > values["release_confirmation_timeout_s"]:
                errors.append(f"p8_analysis_results.json: RET2 {orientation} exceeds timeout")
        if seen != list(EXPECTED_ORIENTATIONS):
            errors.append("p8_analysis_results.json: RET2 orientation order mismatch")
    inverted = computed["inverted_up"]
    nominal = computed["horizontal"]
    downward = computed["downward_gravity_assist"]
    expected_r2 = {
        "nominal_exit_speed_m_s": nominal["exit_speed_m_s"],
        "nominal_exit_time_s": nominal["exit_time_s"],
        "inverted_exit_speed_m_s": inverted["exit_speed_m_s"],
        "inverted_exit_time_s": inverted["exit_time_s"],
        "downward_gravity_assist_speed_m_s": downward["exit_speed_m_s"],
        "downward_gravity_assist_time_s": downward["exit_time_s"],
    }
    for key, expected in expected_r2.items():
        if not _approx(r2.get(key), expected, 3e-6):
            errors.append(f"p8_analysis_results.json: RET2 {key} recomputation mismatch")
    if not _approx(r2.get("release_confirmation_timeout_s"), 2.0):
        errors.append("p8_analysis_results.json: RET2 confirmation timeout mismatch")
    impulse = math.sqrt(2.0 * mass_kg * e_spring)
    recoil = impulse / values["body_mass_for_recoil_kg"]
    if not _approx(r2.get("guide_impulse_kg_m_s"), impulse, 1e-4):
        errors.append("p8_analysis_results.json: RET2 guide impulse recomputation mismatch")
    if not _approx(r2.get("body_mass_for_recoil_kg"), values["body_mass_for_recoil_kg"]):
        errors.append("p8_analysis_results.json: RET2 recoil body mass mismatch")
    if not _approx(r2.get("body_recoil_speed_m_s"), recoil, 1e-4):
        errors.append("p8_analysis_results.json: RET2 body recoil recomputation mismatch")
    if not _approx(r2.get("max_body_recoil_speed_m_s"), 0.05):
        errors.append("p8_analysis_results.json: RET2 max recoil speed mismatch")
    if recoil > values["max_body_recoil_speed_m_s"] + 1e-9:
        errors.append("p8_analysis_results.json: RET2 recoil exceeds limit")
    for flag in (
        "orientation_independent_exit_passes",
        "zero_launch_recoil_passes",
        "passes",
    ):
        if r2.get(flag) is not True:
            errors.append(f"p8_analysis_results.json: RET2 {flag} must be true")
    if "P3" not in str(r2.get("source_baseline", "")):
        errors.append("p8_analysis_results.json: RET2 must cite the P3 baseline")

    rows = _read_csv(
        project_root / DATA / "p8_retention_release.csv",
        RETENTION_COLUMNS,
        "p8_retention_release.csv",
        errors,
    )
    if rows is not None:
        if len(rows) != 3:
            errors.append("p8_retention_release.csv: expected 3 orientation rows")
        orientations_csv = [row.get("orientation", "") for row in rows]
        if orientations_csv != list(EXPECTED_ORIENTATIONS):
            errors.append("p8_retention_release.csv: orientation order mismatch")
        for row in rows:
            orientation = row.get("orientation", "")
            expected_csv_metrics = computed.get(orientation)
            if expected_csv_metrics is None:
                errors.append("p8_retention_release.csv: unknown orientation")
                continue
            for csv_key, compute_key in (
                ("gravity_energy_j", "gravity_energy_j"),
                ("friction_work_j", "friction_work_j"),
                ("residual_energy_j", "residual_energy_j"),
                ("exit_speed_m_s", "exit_speed_m_s"),
                ("exit_time_s", "exit_time_s"),
            ):
                actual = _float_value(row.get(csv_key))
                if actual is None or not _approx(actual, expected_csv_metrics[compute_key], 3e-6):
                    errors.append(
                        f"p8_retention_release.csv: {orientation} {csv_key} recomputation mismatch"
                    )
            if (
                row.get("scenario") != "RET2_inverted_orientation_and_recoil"
                or _csv_bool(row.get("within_confirmation_timeout")) is not True
                or _csv_bool(row.get("passes")) is not True
            ):
                errors.append(f"p8_retention_release.csv: {orientation} scenario/flags mismatch")
    json_rows = retention.get("rows")
    if not isinstance(json_rows, list) or len(json_rows) != 3:
        errors.append("p8_analysis_results.json: retention.rows must contain 3 rows")


def _validate_tamper(
    project_root: Path, params: dict[str, Any], results: dict[str, Any], errors: list[str]
) -> None:
    tamper = _dict_or_empty(results.get("tamper"))
    cfg = _dict_or_empty(tamper.get("config"))
    tamper_params = _dict_or_empty(params.get("tamper"))
    if tamper.get("all_pass") is not True:
        errors.append("p8_analysis_results.json: tamper.all_pass must be true")
    for key in (
        "zeroization_budget_s",
        "safe_lock_budget_s",
        "detection_to_safe_lock_s",
        "detection_to_zeroization_s",
        "key_slots",
        "key_bytes",
        "backup_domain_slots",
        "zeroized_bytes_total",
    ):
        if not _approx(cfg.get(key), tamper_params.get(key)):
            errors.append(f"p8_analysis_results.json: tamper.config.{key} mismatch")
    if cfg.get("response") != "NON_DESTRUCTIVE_KEYS_ZEROIZED_SAFE_LOCKED":
        errors.append("p8_analysis_results.json: tamper.config.response must be non-destructive")
    key_slots = _int_value(tamper_params.get("key_slots")) or 0
    backup_slots = _int_value(tamper_params.get("backup_domain_slots")) or 0
    key_bytes = _int_value(tamper_params.get("key_bytes")) or 0
    if (key_slots + backup_slots) * key_bytes != 192:
        errors.append("p8_parameters.json: zeroized byte budget must equal 192")
    zeroization_budget = _float_value(tamper_params.get("zeroization_budget_s")) or 0.0
    safe_lock_budget = _float_value(tamper_params.get("safe_lock_budget_s")) or 0.0
    zeroize_latency = _float_value(tamper_params.get("detection_to_zeroization_s")) or 0.0
    safe_lock_latency = _float_value(tamper_params.get("detection_to_safe_lock_s")) or 0.0

    rows = _read_csv(
        project_root / DATA / "p8_tamper_tests.csv", TAMPER_COLUMNS, "p8_tamper_tests.csv", errors
    )
    if rows is not None:
        if len(rows) != 13:
            errors.append(f"p8_tamper_tests.csv: expected 13 rows, got {len(rows)}")
        counts: dict[str, int] = {}
        trigger_state = {
            "TAMPER": "FAULT_LOCKED",
            "TAMPER_DETECTED": "FAULT_LOCKED",
            "TAMPER_STILL_PRESENT": "FAULT_LOCKED",
            "SERVICE_RESET_REQUIRED": "FAULT_LOCKED",
            "ARM_SWITCH_NOT_SAFE": "FAULT_LOCKED",
            "SERVICE_RESET_WITH_ARM_SWITCH_SAFE": "SAFE_LOCKED",
            "SERVICE_RESET_ACCEPTED_KEYS_STILL_ZEROIZED": "SAFE_LOCKED",
            "SERVICE_REPROVISION_REQUIRED": "DENIED",
            "REPROVISION_REQUIRED": "DENIED",
        }
        for row in rows:
            scenario = row.get("scenario", "")
            counts[scenario] = counts.get(scenario, 0) + 1
            label = f"tamper row {scenario}:{row.get('subcase')}"
            if _csv_bool(row.get("passes")) is not True:
                errors.append(f"{label}: must pass")
            if row.get("release_count") != "0" or row.get("latched_out_mask") != "0":
                errors.append(f"{label}: tamper must not release or latch out a cell")
            if row.get("active_cell_mask") != "0":
                errors.append(f"{label}: active mask must be 0")
            if _csv_bool(row.get("rail_powered")) is not False:
                errors.append(f"{label}: rail must be off")
            if _csv_bool(row.get("keys_zeroized")) is not True:
                errors.append(f"{label}: keys must be zeroized")
            trigger = row.get("trigger", "")
            expected_state = trigger_state.get(trigger)
            if expected_state is None:
                errors.append(f"{label}: unexpected trigger {trigger}")
            elif row.get("state_after") != expected_state:
                errors.append(f"{label}: state_after must be {expected_state}")
            if row.get("state_after") in {"RELEASED", "RELEASE_READY", "RELEASE_CONFIRMED"}:
                errors.append(f"{label}: tamper must never reach a release state")
            safe_latency = _float_value(row.get("safe_lock_latency_s"))
            zero_latency = _float_value(row.get("zeroization_latency_s"))
            if safe_latency is None or zero_latency is None:
                errors.append(f"{label}: malformed latency")
                continue
            if safe_latency > safe_lock_budget + 1e-9 or zero_latency > zeroization_budget + 1e-9:
                errors.append(f"{label}: latency exceeds budget")
            if trigger in {"TAMPER", "TAMPER_DETECTED"}:
                if not _approx(safe_latency, safe_lock_latency, 1e-9) or not _approx(
                    zero_latency, zeroize_latency, 1e-9
                ):
                    errors.append(f"{label}: tamper latencies must equal model constants")
            elif not _approx(safe_latency, 0.0, 1e-9) or not _approx(zero_latency, 0.0, 1e-9):
                errors.append(f"{label}: non-detection rows must have zero latency")
        expected_counts = {
            "TM1_seal_break_safe_locked": 3,
            "TM2_tamper_armed_and_approval": 3,
            "TM3_tamper_during_active_pulse": 1,
            "TM4_tamper_persistence_service_reset": 6,
        }
        if counts != expected_counts:
            errors.append(f"p8_tamper_tests.csv: row counts mismatch {counts}")
    scenarios = _dict_or_empty(tamper.get("scenarios"))
    tm1 = _dict_or_empty(scenarios.get("TM1_seal_break_safe_locked"))
    if tm1.get("seed") != 811:
        errors.append("p8_analysis_results.json: TM1 seed mismatch")
    for key, expected_state in {
        "seal_break": "FAULT_LOCKED",
        "service_reset": "SAFE_LOCKED",
        "arm_after_zeroization": "DENIED",
    }.items():
        snap = _dict_or_empty(tm1.get(key))
        if (
            snap.get("state_after") != expected_state
            or snap.get("keys_zeroized") is not True
            or snap.get("release_count") != 0
            or snap.get("rail_powered") is not False
            or snap.get("active_cell_mask") != 0
            or snap.get("any_cell_driver_on") is not False
        ):
            errors.append(f"p8_analysis_results.json: TM1.{key} mismatch")
    seal = _dict_or_empty(tm1.get("seal_break"))
    if not _approx(seal.get("safe_lock_latency_s"), safe_lock_latency, 1e-9) or not _approx(
        seal.get("zeroization_latency_s"), zeroize_latency, 1e-9
    ):
        errors.append("p8_analysis_results.json: TM1 seal-break latency mismatch")
    for key, expected in {
        "reprovisioning_restores_arm": True,
        "backup_domain_verified": False,
        "zeroization_budget_s": 1.0,
        "safe_lock_budget_s": 1.0,
        "response": "NON_DESTRUCTIVE_KEYS_ZEROIZED_SAFE_LOCKED",
        "passes": True,
    }.items():
        if tm1.get(key) != expected:
            errors.append(f"p8_analysis_results.json: TM1.{key} mismatch")

    tm2 = _dict_or_empty(scenarios.get("TM2_tamper_armed_and_approval"))
    if tm2.get("seed") != 812 or tm2.get("case_count") != 3 or tm2.get("cases_passed") != 3:
        errors.append("p8_analysis_results.json: TM2 counts mismatch")
    tm2_cases = _list_or_empty(tm2.get("cases"))
    if len(tm2_cases) != 3:
        errors.append("p8_analysis_results.json: TM2 must contain 3 cases")
    tm2_states = [str(c.get("state_before")) for c in tm2_cases if isinstance(c, dict)]
    if tm2_states != ["ARM_REQUESTED", "ARMED", "APPROVAL_PENDING"]:
        errors.append("p8_analysis_results.json: TM2 armed-window states mismatch")
    for case in tm2_cases:
        if not isinstance(case, dict) or (
            case.get("state_after") != "FAULT_LOCKED"
            or case.get("keys_zeroized") is not True
            or case.get("release_count") != 0
            or case.get("rail_powered") is not False
            or case.get("active_cell_mask") != 0
            or case.get("any_cell_driver_on") is not False
            or case.get("passes") is not True
        ):
            errors.append("p8_analysis_results.json: TM2 case mismatch")
    if tm2.get("passes") is not True:
        errors.append("p8_analysis_results.json: TM2 passes must be true")

    tm3 = _dict_or_empty(scenarios.get("TM3_tamper_during_active_pulse"))
    tm3_response = _dict_or_empty(tm3.get("response"))
    if tm3.get("seed") != 813 or tm3.get("pulse_mask_before_tamper") != 4:
        errors.append("p8_analysis_results.json: TM3 pulse mask mismatch")
    if (
        tm3_response.get("state_after") != "FAULT_LOCKED"
        or tm3_response.get("keys_zeroized") is not True
        or tm3_response.get("release_count") != 0
        or tm3_response.get("active_cell_mask") != 0
        or tm3_response.get("latched_out_mask") != 0
        or tm3_response.get("rail_powered") is not False
        or tm3_response.get("any_cell_driver_on") is not False
        or tm3.get("passes") is not True
    ):
        errors.append("p8_analysis_results.json: TM3 tamper-during-pulse response mismatch")

    tm4 = _dict_or_empty(scenarios.get("TM4_tamper_persistence_service_reset"))
    if tm4.get("seed") != 814:
        errors.append("p8_analysis_results.json: TM4 seed mismatch")
    for key, expected_state in {
        "initial_tamper": "FAULT_LOCKED",
        "service_reset_with_tamper_present": "FAULT_LOCKED",
        "tamper_clear_no_reset": "FAULT_LOCKED",
        "service_reset_armed_rejected": "FAULT_LOCKED",
        "service_reset_safe_accepted": "SAFE_LOCKED",
        "arm_after_reset_denied": "DENIED",
    }.items():
        snap = _dict_or_empty(tm4.get(key))
        if (
            snap.get("state_after") != expected_state
            or snap.get("keys_zeroized") is not True
            or snap.get("release_count") != 0
            or snap.get("rail_powered") is not False
            or snap.get("active_cell_mask") != 0
            or snap.get("any_cell_driver_on") is not False
        ):
            errors.append(f"p8_analysis_results.json: TM4.{key} mismatch")
    if (
        tm4.get("reprovisioning_restores_arm") is not True
        or tm4.get("backup_domain_verified") is not False
        or tm4.get("passes") is not True
    ):
        errors.append("p8_analysis_results.json: TM4 flags mismatch")
    json_rows = tamper.get("rows")
    if not isinstance(json_rows, list) or len(json_rows) != 13:
        errors.append("p8_analysis_results.json: tamper.rows must contain 13 rows")


def _validate_secure_boot(
    project_root: Path, params: dict[str, Any], results: dict[str, Any], errors: list[str]
) -> None:
    boot_cfg = _dict_or_empty(params.get("secure_boot"))
    reference = "REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED"
    secure_boot = _dict_or_empty(results.get("secure_boot"))
    summary = _dict_or_empty(secure_boot.get("summary"))
    if secure_boot.get("scenarios") is None:
        errors.append("p8_analysis_results.json: missing secure_boot scenarios")
    rows = _read_csv(
        project_root / DATA / "p8_secure_boot_update.csv",
        SECURE_BOOT_COLUMNS,
        "p8_secure_boot_update.csv",
        errors,
    )
    if rows is not None:
        if len(rows) != 13:
            errors.append(f"p8_secure_boot_update.csv: expected 13 rows, got {len(rows)}")
        counts: dict[str, int] = {}
        for row in rows:
            scenario_id = row.get("scenario", "")
            counts[scenario_id] = counts.get(scenario_id, 0) + 1
            label = f"secure boot row {scenario_id}:{row.get('step')}"
            if _csv_bool(row.get("passes")) is not True:
                errors.append(f"{label}: must pass")
            hash_ok = _csv_bool(row.get("hash_ok"))
            signature_ok = _csv_bool(row.get("signature_ok"))
            version_ok = _csv_bool(row.get("version_ok"))
            key_active = _csv_bool(row.get("key_active"))
            if None in (hash_ok, signature_ok, version_ok, key_active):
                errors.append(f"{label}: malformed verification input booleans")
                continue
            image = row.get("image", "")
            slot = row.get("slot", "")
            decision = row.get("decision", "")
            reason = row.get("reason", "")
            boot_slot = row.get("boot_slot", "")
            recovery_mode = row.get("recovery_mode", "")
            if hash_ok is False:
                expected_reason = "HASH_MISMATCH"
            elif signature_ok is False:
                expected_reason = (
                    "UNSIGNED_IMAGE_REJECTED" if "unsigned" in image else "INVALID_SIGNATURE"
                )
            elif "debug" in image:
                expected_reason = "DEBUG_PATH_REJECTED"
            elif version_ok is False:
                expected_reason = "ROLLBACK_REJECTED"
            elif key_active is False:
                expected_reason = "REVOKED_KEY_REJECTED"
            else:
                expected_reason = "ACCEPTED"
            if expected_reason != "ACCEPTED":
                if decision != "REJECTED" or reason != expected_reason:
                    errors.append(f"{label}: rejection decision/reason mismatch")
                if boot_slot != "A":
                    errors.append(f"{label}: rejected image must fall back to slot A")
                expected_recovery = (
                    "SAFE_LOCKED_RECOVERY"
                    if scenario_id == "SB8_unsigned_recovery_path"
                    else "PREVIOUS_KNOWN_GOOD"
                )
                if recovery_mode != expected_recovery:
                    errors.append(f"{label}: rejected image recovery mode mismatch")
            elif image == "rotation_envelope_old_to_new":
                if (decision, reason, boot_slot, recovery_mode) != (
                    "ROTATION_ACCEPTED",
                    "ACCEPTED",
                    "A",
                    "NORMAL",
                ):
                    errors.append(f"{label}: rotation envelope decision mismatch")
            elif image == "signed_recovery_image":
                if (decision, reason, boot_slot, recovery_mode) != (
                    "RECOVERY_IMAGE_ACCEPTED",
                    "ACCEPTED",
                    slot,
                    "SAFE_LOCKED_RECOVERY",
                ):
                    errors.append(f"{label}: signed recovery decision mismatch")
            else:
                if (decision, reason, boot_slot, recovery_mode) != (
                    "BOOT_IMAGE",
                    "ACCEPTED",
                    slot,
                    "NORMAL",
                ):
                    errors.append(f"{label}: valid image boot decision mismatch")
        expected_counts = {
            "SB1_valid_image_boot": 1,
            "SB2_corrupt_image_hash": 1,
            "SB3_invalid_signature": 1,
            "SB4_rollback_version": 1,
            "SB5_revoked_signing_key": 1,
            "SB6_interrupted_update_ab_fallback": 2,
            "SB7_signed_key_rotation_envelope": 3,
            "SB8_unsigned_recovery_path": 3,
        }
        if counts != expected_counts:
            errors.append(f"p8_secure_boot_update.csv: row counts mismatch {counts}")
    expected_summary = {
        "all_pass": True,
        "scenario_count": 8,
        "scenarios_passed": 8,
        "reference_signature": reference,
        "hash_algorithm": "SHA-256",
        "crypto_validation": False,
        "hardware_secure_boot_verified": False,
        "boot_time_measured": False,
        "recovery_mode": "SAFE_LOCKED_RECOVERY",
    }
    for key, expected in expected_summary.items():
        if summary.get(key) != expected:
            errors.append(f"p8_analysis_results.json: secure_boot.summary.{key} mismatch")
    if (
        boot_cfg.get("crypto_validation") is not False
        or boot_cfg.get("hardware_secure_boot_verified") is not False
        or boot_cfg.get("boot_time_measured") is not False
    ):
        errors.append("p8_parameters.json: secure boot validation flags must be false")

    scenarios = _dict_or_empty(secure_boot.get("scenarios"))
    verification_dicts: list[dict[str, Any]] = []

    def collect_verifications(value: Any) -> None:
        if isinstance(value, dict):
            if "decision" in value and "reason" in value:
                verification_dicts.append(value)
            for child in value.values():
                collect_verifications(child)
        elif isinstance(value, list):
            for child in value:
                collect_verifications(child)

    collect_verifications(scenarios)
    for verification in verification_dicts:
        if verification.get("signature_reference") != reference:
            errors.append("p8_analysis_results.json: verification lacks reference stand-in label")
        if verification.get("decision") in {"BOOT_IMAGE", "RECOVERY_IMAGE_ACCEPTED"}:
            if verification.get("accepted") is not True:
                errors.append("p8_analysis_results.json: accepted boot image flag mismatch")
        elif (
            verification.get("decision") == "REJECTED" and verification.get("accepted") is not False
        ):
            errors.append("p8_analysis_results.json: rejected image accepted flag mismatch")
    expected_scenarios = [
        "SB1_valid_image_boot",
        "SB2_corrupt_image_hash",
        "SB3_invalid_signature",
        "SB4_rollback_version",
        "SB5_revoked_signing_key",
        "SB6_interrupted_update_ab_fallback",
        "SB7_signed_key_rotation_envelope",
        "SB8_unsigned_recovery_path",
    ]
    for index, name in enumerate(expected_scenarios):
        scenario_data = _dict_or_empty(scenarios.get(name))
        if scenario_data.get("seed") != 821 + index or scenario_data.get("passes") is not True:
            errors.append(f"p8_analysis_results.json: {name} seed/pass mismatch")
    sb1 = _dict_or_empty(_dict_or_empty(scenarios.get("SB1_valid_image_boot")).get("verification"))
    if (
        sb1.get("decision"),
        sb1.get("reason"),
        sb1.get("boot_slot"),
        sb1.get("recovery_mode"),
        sb1.get("key_id"),
        sb1.get("version"),
    ) != ("BOOT_IMAGE", "ACCEPTED", "B", "NORMAL", "update-key-1", 3):
        errors.append("p8_analysis_results.json: SB1 verification mismatch")
    for name, reason in {
        "SB2_corrupt_image_hash": "HASH_MISMATCH",
        "SB3_invalid_signature": "INVALID_SIGNATURE",
        "SB4_rollback_version": "ROLLBACK_REJECTED",
        "SB5_revoked_signing_key": "REVOKED_KEY_REJECTED",
    }.items():
        scenario_data = _dict_or_empty(scenarios.get(name))
        verification = _dict_or_empty(scenario_data.get("verification"))
        if verification.get("decision") != "REJECTED" or verification.get("reason") != reason:
            errors.append(f"p8_analysis_results.json: {name} verification reason mismatch")
        if (
            verification.get("boot_slot") != "A"
            or verification.get("recovery_mode") != "PREVIOUS_KNOWN_GOOD"
            or scenario_data.get("boot_fallback_slot") != "A"
        ):
            errors.append(f"p8_analysis_results.json: {name} fallback mismatch")
    sb4 = _dict_or_empty(_dict_or_empty(scenarios.get("SB4_rollback_version")).get("verification"))
    if sb4.get("version") != 2 or sb4.get("version_ok") is not False:
        errors.append("p8_analysis_results.json: SB4 rollback version mismatch")
    if _dict_or_empty(scenarios.get("SB4_rollback_version")).get("rollback_floor_version") != 3:
        errors.append("p8_analysis_results.json: SB4 rollback floor mismatch")
    sb5 = _dict_or_empty(
        _dict_or_empty(scenarios.get("SB5_revoked_signing_key")).get("verification")
    )
    if sb5.get("key_id") != "update-key-0" or sb5.get("key_active") is not False:
        errors.append("p8_analysis_results.json: SB5 revoked key mismatch")
    sb6 = _dict_or_empty(scenarios.get("SB6_interrupted_update_ab_fallback"))
    sb6_staging = _dict_or_empty(sb6.get("staging_verification"))
    sb6_fallback = _dict_or_empty(sb6.get("fallback_verification"))
    if (
        sb6_staging.get("decision"),
        sb6_staging.get("reason"),
        sb6_fallback.get("decision"),
        sb6_fallback.get("boot_slot"),
        sb6.get("boot_fallback_slot"),
        sb6.get("slot_count"),
    ) != ("REJECTED", "HASH_MISMATCH", "BOOT_IMAGE", "A", "A", 2):
        errors.append("p8_analysis_results.json: SB6 A/B fallback mismatch")
    sb7 = _dict_or_empty(scenarios.get("SB7_signed_key_rotation_envelope"))
    sb7_new = _dict_or_empty(sb7.get("verification_new_key"))
    sb7_old = _dict_or_empty(sb7.get("verification_old_key"))
    if (
        sb7.get("envelope_verified"),
        sb7.get("new_key_accepted"),
        sb7.get("old_key_after_rotation_revoked"),
        sb7.get("active_key_after_rotation"),
        sb7_new.get("decision"),
        sb7_new.get("boot_slot"),
        sb7_new.get("key_id"),
        sb7_old.get("decision"),
        sb7_old.get("reason"),
    ) != (
        True,
        True,
        True,
        "update-key-2",
        "BOOT_IMAGE",
        "B",
        "update-key-2",
        "REJECTED",
        "REVOKED_KEY_REJECTED",
    ):
        errors.append("p8_analysis_results.json: SB7 rotation envelope mismatch")
    sb8 = _dict_or_empty(scenarios.get("SB8_unsigned_recovery_path"))
    sb8_unsigned = _dict_or_empty(sb8.get("unsigned_recovery"))
    sb8_debug = _dict_or_empty(sb8.get("debug_recovery"))
    sb8_signed = _dict_or_empty(sb8.get("signed_recovery"))
    if (
        sb8_unsigned.get("decision"),
        sb8_unsigned.get("reason"),
        sb8_debug.get("decision"),
        sb8_debug.get("reason"),
        sb8_signed.get("decision"),
        sb8_signed.get("reason"),
        sb8_signed.get("boot_slot"),
        sb8_signed.get("recovery_mode"),
        sb8.get("no_unsigned_or_debug_boot"),
        sb8.get("signed_recovery_safe_locked"),
    ) != (
        "REJECTED",
        "UNSIGNED_IMAGE_REJECTED",
        "REJECTED",
        "DEBUG_PATH_REJECTED",
        "RECOVERY_IMAGE_ACCEPTED",
        "ACCEPTED",
        "B",
        "SAFE_LOCKED_RECOVERY",
        True,
        True,
    ):
        errors.append("p8_analysis_results.json: SB8 unsigned/debug recovery mismatch")
    rows_json = secure_boot.get("rows")
    if not isinstance(rows_json, list) or len(rows_json) != 13:
        errors.append("p8_analysis_results.json: secure_boot.rows must contain 13 rows")
    matrix_rows = secure_boot.get("matrix_rows")
    if not isinstance(matrix_rows, list) or len(matrix_rows) != 13:
        errors.append("p8_analysis_results.json: secure_boot.matrix_rows must contain 13 rows")


def _validate_keys(
    project_root: Path, params: dict[str, Any], results: dict[str, Any], errors: list[str]
) -> None:
    key_cfg = _dict_or_empty(params.get("keys"))
    keys = _dict_or_empty(results.get("keys"))
    if keys.get("all_pass") is not True:
        errors.append("p8_analysis_results.json: keys.all_pass must be true")
    rows = _read_csv(
        project_root / DATA / "p8_key_lifecycle.csv", KEY_COLUMNS, "p8_key_lifecycle.csv", errors
    )
    expected_slot_names = ["device_identity", "link_session", "update_verify", "backup_wrap"]
    if rows is not None:
        if len(rows) != 62:
            errors.append(f"p8_key_lifecycle.csv: expected 62 rows, got {len(rows)}")
        if any(_csv_bool(row.get("passes")) is not True for row in rows):
            errors.append("p8_key_lifecycle.csv: all rows must pass")
        for index, row in enumerate(rows):
            if _int_value(row.get("step")) != index + 1:
                errors.append("p8_key_lifecycle.csv: steps must be sequential 1..62")
                break
        lifecycle_expected: list[tuple[str, str, int, bool, str, bool, int]] = [
            ("generate", "GENERATED", 0, True, "ACCEPTED", False, 0),
            ("provision", "PROVISIONED", 1, True, "ACCEPTED", False, 0),
            ("use", "PROVISIONED", 1, True, "ACCEPTED", False, 0),
            ("rotate", "PROVISIONED", 2, True, "ACCEPTED", False, 0),
            ("use_after_rotate", "PROVISIONED", 2, True, "ACCEPTED", False, 0),
            ("revoke", "REVOKED", 2, True, "ACCEPTED", False, 0),
            ("use_after_revoke", "REVOKED", 2, False, "KEY_NOT_USABLE", False, 0),
            ("zeroize", "ZEROIZED", 2, True, "ACCEPTED", True, 32),
            ("use_after_zeroize", "ZEROIZED", 2, False, "KEY_NOT_USABLE", True, 32),
            ("re_provision", "PROVISIONED", 3, True, "ACCEPTED", False, 0),
            ("plaintext_key_export", "PROVISIONED", 3, False, "PROHIBITED_OPERATION", False, 0),
            ("debug_readout", "PROVISIONED", 3, False, "PROHIBITED_OPERATION", False, 0),
            ("test_bypass", "PROVISIONED", 3, False, "PROHIBITED_OPERATION", False, 0),
        ]
        if len(rows) >= 52:
            for slot_index, slot_name in enumerate(expected_slot_names):
                chunk = rows[slot_index * 13 : (slot_index + 1) * 13]
                for step_index, expected in enumerate(lifecycle_expected):
                    row = chunk[step_index]
                    actual = (
                        row.get("event"),
                        row.get("state"),
                        _int_value(row.get("epoch")),
                        _csv_bool(row.get("accepted")),
                        row.get("reason"),
                        _csv_bool(row.get("zeroized")),
                        _int_value(row.get("zeroized_bytes")),
                    )
                    if (
                        row.get("scenario") != "KM1_key_lifecycle_transitions"
                        or row.get("slot") != slot_name
                        or actual != expected
                    ):
                        errors.append(
                            f"p8_key_lifecycle.csv: KM1 lifecycle mismatch at {slot_name} step "
                            f"{step_index + 1}"
                        )
        if len(rows) >= 58:
            zeroize_slots = [
                "device_identity",
                "link_session",
                "update_verify",
                "backup_wrap",
                "backup_domain_0",
                "backup_domain_1",
            ]
            zeroized_total = 0
            for offset, slot_name in enumerate(zeroize_slots):
                row = rows[52 + offset]
                byte_count = _int_value(row.get("zeroized_bytes"))
                if byte_count is not None:
                    zeroized_total += byte_count
                if (
                    row.get("scenario") != "KM2_key_slots_and_zeroization"
                    or row.get("slot") != slot_name
                    or row.get("event") != "zeroize_all"
                    or row.get("state") != "ZEROIZED"
                    or row.get("reason") != "ZEROIZED_AND_VERIFIED"
                    or _csv_bool(row.get("accepted")) is not True
                    or _csv_bool(row.get("zeroized")) is not True
                    or byte_count != 32
                ):
                    errors.append(f"p8_key_lifecycle.csv: KM2 zeroize row mismatch for {slot_name}")
            if zeroized_total != 192:
                errors.append("p8_key_lifecycle.csv: zeroized total across KM2 rows must be 192")
        if len(rows) >= 62:
            km3_expected = [
                (
                    "epoch_current_frames",
                    "PROVISIONED",
                    2,
                    True,
                    False,
                    0,
                    "ACCEPTED:50/50 accepted",
                ),
                (
                    "stale_epoch_frame",
                    "ZEROIZED",
                    3,
                    False,
                    False,
                    0,
                    "STALE_EPOCH_REJECTED:rejected",
                ),
                ("revoked_key_frame", "REVOKED", 3, False, False, 0, "KEY_REVOKED:rejected"),
                ("zeroized_key_frame", "ZEROIZED", 3, False, True, 32, "KEY_ZEROIZED:rejected"),
            ]
            for offset, expected_km3_row in enumerate(km3_expected):
                row = rows[58 + offset]
                actual_km3 = (
                    row.get("event"),
                    row.get("state"),
                    _int_value(row.get("epoch")),
                    _csv_bool(row.get("accepted")),
                    _csv_bool(row.get("zeroized")),
                    _int_value(row.get("zeroized_bytes")),
                    row.get("reason"),
                )
                if (
                    row.get("scenario") != "KM3_key_rotation_epoch_and_revocation"
                    or row.get("slot") != "link_session"
                    or actual_km3 != expected_km3_row
                ):
                    errors.append(f"p8_key_lifecycle.csv: KM3 row {offset + 1} mismatch")

    scenarios = _dict_or_empty(keys.get("scenarios"))
    km1 = _dict_or_empty(scenarios.get("KM1_key_lifecycle_transitions"))
    for key, expected_km1 in {
        "seed": 831,
        "slot_count": 4,
        "slot_names": expected_slot_names,
        "events_per_slot": 13,
        "total_events": 52,
        "events_passed": 52,
        "prohibited_operations_rejected": True,
        "prohibited_operations": [
            "plaintext_key_export",
            "debug_readout",
            "test_bypass",
        ],
        "passes": True,
    }.items():
        if km1.get(key) != expected_km1:
            errors.append(f"p8_analysis_results.json: KM1.{key} mismatch")
    km2 = _dict_or_empty(scenarios.get("KM2_key_slots_and_zeroization"))
    key_bytes = _int_value(key_cfg.get("key_bytes")) or 0
    key_slots = _int_value(key_cfg.get("key_slots")) or 0
    backup_slots = _int_value(key_cfg.get("backup_domain_slots")) or 0
    expected_zeroized = (key_slots + backup_slots) * key_bytes
    for key, expected_km2 in {
        "seed": 832,
        "key_slot_count": 4,
        "backup_domain_slots": 2,
        "key_bytes": 32,
        "before_bytes_total": 192,
        "after_bytes_total": 192,
        "zeroized_bytes_total": 192,
        "all_slots_zero": True,
        "all_slots_nonzero_before": True,
        "response": "NON_DESTRUCTIVE_KEYS_ZEROIZED",
        "backup_domain_verified": False,
        "passes": True,
    }.items():
        if km2.get(key) != expected_km2:
            errors.append(f"p8_analysis_results.json: KM2.{key} mismatch")
    if expected_zeroized != 192:
        errors.append("p8_parameters.json: key slot bytes must total 192")
    model_zeroization_time = _float_value(km2.get("model_zeroization_time_s"))
    zeroization_budget = _float_value(km2.get("zeroization_budget_s"))
    if model_zeroization_time is None or zeroization_budget is None:
        errors.append("p8_analysis_results.json: KM2 latency fields malformed")
    elif model_zeroization_time > zeroization_budget + 1e-9:
        errors.append("p8_analysis_results.json: KM2 zeroization latency exceeds budget")
    km3 = _dict_or_empty(scenarios.get("KM3_key_rotation_epoch_and_revocation"))
    for key, expected_km3 in {
        "seed": 833,
        "current_epoch": 2,
        "next_epoch": 3,
        "rotation_frames": 50,
        "current_epoch_frames_accepted": 50,
        "stale_epoch_rejected": True,
        "revoked_key_rejected": True,
        "zeroized_key_rejected": True,
        "reference_tag": "REFERENCE_KEYED_TAG_STANDIN_NOT_AES_GCM",
        "aes_gcm_validation": False,
        "passes": True,
    }.items():
        if km3.get(key) != expected_km3:
            errors.append(f"p8_analysis_results.json: KM3.{key} mismatch")
    if key_cfg.get("max_zeroization_time_s") is not None and _approx(
        key_cfg.get("max_zeroization_time_s"), 0.2
    ):
        pass
    else:
        errors.append("p8_parameters.json: keys.max_zeroization_time_s must be 0.2")
    key_rows = keys.get("rows")
    if not isinstance(key_rows, list) or len(key_rows) != 62:
        errors.append("p8_analysis_results.json: keys.rows must contain 62 rows")
    key_matrix_rows = keys.get("matrix_rows")
    if not isinstance(key_matrix_rows, list) or len(key_matrix_rows) != 3:
        errors.append("p8_analysis_results.json: keys.matrix_rows must contain 3 rows")


def _validate_sbom(
    project_root: Path, params: dict[str, Any], results: dict[str, Any], errors: list[str]
) -> None:
    sbom_json = _load_json_object(project_root / DATA / "p8_sbom.json", "p8_sbom.json", errors)
    sbom_result = _dict_or_empty(results.get("sbom"))
    scenario = _dict_or_empty(sbom_result.get("scenario"))
    if sbom_result.get("component_count") != 14 or sbom_result.get("passes") is not True:
        errors.append("p8_analysis_results.json: sbom result mismatch")
    expected_scenario = {
        "seed": 841,
        "component_count": 14,
        "component_ids_unique": True,
        "required_fields_present": True,
        "referenced_sources_exist": True,
        "forbidden_identifier_hits": 0,
        "category_counts": EXPECTED_CATEGORY_COUNTS,
        "third_party_runtime_libraries_in_firmware": 0,
        "supplier_selection_or_certification": False,
        "passes": True,
    }
    for key, expected in expected_scenario.items():
        if scenario.get(key) != expected:
            errors.append(f"p8_analysis_results.json: sbom.scenario.{key} mismatch")
    if sbom_json is None:
        return
    for key, expected in {
        "schema_version": "1.0",
        "phase": "P8",
        "format": "PROJECT02-P8-SBOM-REFERENCE-1.0",
        "baseline_date": "2026-12-19",
        "status": "HOST_REFERENCE_ONLY_NOT_BENCH_VERIFIED",
        "component_count": 14,
    }.items():
        if sbom_json.get(key) != expected:
            errors.append(f"p8_sbom.json: {key} mismatch")
    notes = str(sbom_json.get("notes", "")).lower()
    if "no supplier selection" not in notes or "host software" not in notes:
        errors.append("p8_sbom.json: notes must state host-reference status")
    components = sbom_json.get("components")
    if not isinstance(components, list):
        errors.append("p8_sbom.json: components must be a list")
        return
    if len(components) != 14:
        errors.append(f"p8_sbom.json: expected 14 components, got {len(components)}")
    ids: list[str] = []
    categories: dict[str, int] = {}
    required_fields = (
        "component_id",
        "name",
        "category",
        "version",
        "supplier",
        "license",
        "source",
        "status",
        "notes",
    )
    for comp in components:
        if not isinstance(comp, dict):
            errors.append("p8_sbom.json: malformed component")
            continue
        cid = str(comp.get("component_id", ""))
        ids.append(cid)
        for field in required_fields:
            value = comp.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"p8_sbom.json: {cid} missing field {field}")
        category = str(comp.get("category", ""))
        categories[category] = categories.get(category, 0) + 1
        source = str(comp.get("source", ""))
        if source in {"TBD", "system", "CI"}:
            if comp.get("source_exists") is not None:
                errors.append(
                    f"p8_sbom.json: {cid} placeholder source must have null source_exists"
                )
        else:
            exists = (project_root / source).exists()
            if comp.get("source_exists") is not exists:
                errors.append(f"p8_sbom.json: {cid} source_exists mismatch")
            if not exists:
                errors.append(f"p8_sbom.json: {cid} referenced source missing: {source}")
    if ids != [f"CMP-{i:02d}" for i in range(1, 15)]:
        errors.append("p8_sbom.json: component IDs must be CMP-01..CMP-14 in order")
    if categories != EXPECTED_CATEGORY_COUNTS:
        errors.append(f"p8_sbom.json: category counts mismatch {categories}")
    by_id = {str(c.get("component_id")): c for c in components if isinstance(c, dict)}
    if (
        by_id.get("CMP-12", {}).get("category") != "crypto_library"
        or "not validated" not in str(by_id.get("CMP-12", {}).get("notes", "")).lower()
    ):
        errors.append("p8_sbom.json: crypto library entry must not claim validation")
    if (
        by_id.get("CMP-13", {}).get("status") != "planned"
        or by_id.get("CMP-14", {}).get("status") != "planned"
    ):
        errors.append("p8_sbom.json: boot firmware and payload cell must be planned placeholders")
    param_components = _dict_or_empty(params.get("sbom")).get("components")
    if isinstance(param_components, list) and len(param_components) == len(components):
        for param_comp, json_comp in zip(param_components, components, strict=True):
            if not isinstance(param_comp, dict) or not isinstance(json_comp, dict):
                continue
            for key in required_fields:
                if param_comp.get(key) != json_comp.get(key):
                    errors.append(
                        f"p8_sbom.json: {json_comp.get('component_id')} field {key} differs from parameters"
                    )
    rows = _read_csv(project_root / DATA / "p8_sbom.csv", SBOM_COLUMNS, "p8_sbom.csv", errors)
    if rows is not None:
        if len(rows) != len(components):
            errors.append("p8_sbom.csv: row count must match JSON components")
        else:
            for csv_row, json_comp in zip(rows, components, strict=True):
                if not isinstance(json_comp, dict):
                    continue
                for key in required_fields:
                    if csv_row.get(key) != str(json_comp.get(key, "")):
                        errors.append(
                            f"p8_sbom.csv: {json_comp.get('component_id')} field {key} differs from JSON"
                        )
                exists_value = json_comp.get("source_exists")
                expected_csv_exists = "" if exists_value is None else str(exists_value)
                if csv_row.get("source_exists") != expected_csv_exists:
                    errors.append(
                        f"p8_sbom.csv: {json_comp.get('component_id')} source_exists differs from JSON"
                    )


def _validate_recovery(
    project_root: Path, params: dict[str, Any], results: dict[str, Any], errors: list[str]
) -> None:
    recovery_cfg = _dict_or_empty(params.get("recovery"))
    recovery = _dict_or_empty(results.get("recovery"))
    if recovery.get("all_pass") is not True:
        errors.append("p8_analysis_results.json: recovery.all_pass must be true")
    steps_cfg = _list_or_empty(recovery_cfg.get("steps"))
    step_names = [str(step.get("name", "")) for step in steps_cfg if isinstance(step, dict)]
    durations = [
        _float_value(step.get("duration_s")) or 0.0 for step in steps_cfg if isinstance(step, dict)
    ]
    if durations != list(EXPECTED_RECOVERY_DURATIONS):
        errors.append("p8_parameters.json: recovery durations mismatch")
    total = sum(durations)
    if not _approx(total, EXPECTED_RECOVERY_TOTAL_S):
        errors.append("p8_parameters.json: recovery durations must sum to 170.0 s")
    budget = _float_value(recovery_cfg.get("total_budget_s")) or 0.0
    if not _approx(budget, EXPECTED_RECOVERY_BUDGET_S) or total > budget:
        errors.append("p8_parameters.json: recovery budget must be 600.0 s and not exceeded")

    rows = _read_csv(
        project_root / DATA / "p8_recovery_cases.csv",
        RECOVERY_COLUMNS,
        "p8_recovery_cases.csv",
        errors,
    )
    if rows is not None:
        if len(rows) != 13:
            errors.append(f"p8_recovery_cases.csv: expected 13 rows, got {len(rows)}")
        rec1_rows = [
            r for r in rows if r.get("scenario") == "REC1_payload_recovery_return_to_service"
        ]
        rec2_rows = [r for r in rows if r.get("scenario") == "REC2_recovery_blocked_when_armed"]
        if len(rec1_rows) != 7 or len(rec2_rows) != 6:
            errors.append("p8_recovery_cases.csv: expected 7 REC1 steps and 6 REC2 state rows")
        cumulative = 0.0
        for index, row in enumerate(rec1_rows):
            cumulative += EXPECTED_RECOVERY_DURATIONS[index]
            label = f"recovery step {index + 1}"
            if (
                row.get("step_id") != f"REC-STEP-{index + 1:02d}"
                or row.get("state") != "SAFE_LOCKED"
                or not _approx(
                    _float_value(row.get("duration_s")), EXPECTED_RECOVERY_DURATIONS[index]
                )
                or not _approx(_float_value(row.get("cumulative_s")), cumulative, 1e-6)
                or _csv_bool(row.get("allowed")) is not True
                or _csv_bool(row.get("requires_latch_access")) is not False
                or _csv_bool(row.get("requires_interlock_bypass")) is not False
                or _csv_bool(row.get("visible_marker")) is not True
                or _csv_bool(row.get("passes")) is not True
            ):
                errors.append(f"p8_recovery_cases.csv: {label} mismatch")
            if index < len(step_names) and row.get("name") != step_names[index]:
                errors.append(f"p8_recovery_cases.csv: {label} name differs from parameters")
        if rec1_rows:
            final_cumulative = _float_value(rec1_rows[-1].get("cumulative_s"))
            if not _approx(final_cumulative, EXPECTED_RECOVERY_TOTAL_S) or (
                final_cumulative is not None and final_cumulative > budget
            ):
                errors.append("p8_recovery_cases.csv: final cumulative duration mismatch")
        states = [
            "SAFE_LOCKED",
            "ARM_REQUESTED",
            "ARMED",
            "APPROVAL_PENDING",
            "RELEASE_READY",
            "FAULT_LOCKED",
        ]
        if [row.get("state") for row in rec2_rows] != states:
            errors.append("p8_recovery_cases.csv: REC2 state order mismatch")
        for row in rec2_rows:
            state = row.get("state", "")
            expected_allowed = state == "SAFE_LOCKED"
            if (
                _csv_bool(row.get("allowed")) is not expected_allowed
                or _csv_bool(row.get("requires_latch_access")) is not False
                or _csv_bool(row.get("requires_interlock_bypass")) is not False
                or _csv_bool(row.get("visible_marker")) is not True
                or _csv_bool(row.get("passes")) is not True
            ):
                errors.append(f"p8_recovery_cases.csv: REC2 row {state} mismatch")

    scenarios = _dict_or_empty(recovery.get("scenarios"))
    rec1 = _dict_or_empty(scenarios.get("REC1_payload_recovery_return_to_service"))
    for key, expected in {
        "seed": 851,
        "step_count": 7,
        "simple_tool_count": 1,
        "hand_removable": True,
        "requires_latch_access": False,
        "requires_interlock_bypass": False,
        "service_reset_for_cell_reuse": True,
        "reprovision_only_after_tamper": True,
        "passes": True,
    }.items():
        if rec1.get(key) != expected:
            errors.append(f"p8_analysis_results.json: REC1.{key} mismatch")
    rec1_total = _float_value(rec1.get("steps_total_duration_s"))
    rec1_budget = _float_value(rec1.get("total_budget_s"))
    if rec1_total is None or not _approx(rec1_total, total, 1e-6):
        errors.append("p8_analysis_results.json: REC1 total duration mismatch")
    if (
        rec1_budget is None
        or not _approx(rec1_budget, 600.0)
        or (rec1_total is not None and rec1_total > rec1_budget)
    ):
        errors.append("p8_analysis_results.json: REC1 budget mismatch")
    rec1_steps = _list_or_empty(rec1.get("steps"))
    if len(rec1_steps) != 7:
        errors.append("p8_analysis_results.json: REC1 must list 7 steps")
    else:
        for index, step in enumerate(rec1_steps):
            if not isinstance(step, dict) or (
                step.get("step_id") != f"REC-STEP-{index + 1:02d}"
                or not _approx(step.get("duration_s"), EXPECTED_RECOVERY_DURATIONS[index])
            ):
                errors.append(f"p8_analysis_results.json: REC1 step {index + 1} mismatch")
    rec2 = _dict_or_empty(scenarios.get("REC2_recovery_blocked_when_armed"))
    for key, expected in {
        "seed": 852,
        "case_count": 6,
        "cases_passed": 6,
        "blocked_in_all_armed_states": True,
        "blocked_in_fault_locked": True,
        "allowed_in_safe_locked": True,
        "passes": True,
    }.items():
        if rec2.get(key) != expected:
            errors.append(f"p8_analysis_results.json: REC2.{key} mismatch")
    rec2_cases = _list_or_empty(rec2.get("cases"))
    if len(rec2_cases) != 6:
        errors.append("p8_analysis_results.json: REC2 must contain 6 cases")
    else:
        if [c.get("state") for c in rec2_cases if isinstance(c, dict)] != [
            "SAFE_LOCKED",
            "ARM_REQUESTED",
            "ARMED",
            "APPROVAL_PENDING",
            "RELEASE_READY",
            "FAULT_LOCKED",
        ]:
            errors.append("p8_analysis_results.json: REC2 state order mismatch")
        for case in rec2_cases:
            if not isinstance(case, dict):
                errors.append("p8_analysis_results.json: malformed REC2 case")
                continue
            state = str(case.get("state", ""))
            expected_allowed = state == "SAFE_LOCKED"
            expected_fault = state == "FAULT_LOCKED"
            if (
                case.get("allowed") is not expected_allowed
                or case.get("blocked") is expected_allowed
                or case.get("keys_zeroized") is not expected_fault
                or case.get("requires_service_reset") is not expected_fault
                or case.get("passes") is not True
            ):
                errors.append(f"p8_analysis_results.json: REC2 case {state} mismatch")
    if not isinstance(recovery.get("rows"), list) or len(recovery.get("rows", [])) != 13:
        errors.append("p8_analysis_results.json: recovery.rows must contain 13 rows")
    if (
        not isinstance(recovery.get("matrix_rows"), list)
        or len(recovery.get("matrix_rows", [])) != 7
    ):
        errors.append("p8_analysis_results.json: recovery.matrix_rows must contain 7 rows")


def _validate_boundary(
    project_root: Path, params: dict[str, Any], results: dict[str, Any], errors: list[str]
) -> None:
    audit = _load_json_object(
        project_root / DATA / "p8_boundary_audit.json", "p8_boundary_audit.json", errors
    )
    if audit is None:
        return
    expected_authority = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
    expected_caller = "05-embedded-control-and-avionics/firmware/src/payload_gate.c"
    for key, expected in {
        "schema_version": "1.0",
        "phase": "P8",
        "baseline_date": "2026-12-19",
        "status": "HOST_REFERENCE_ONLY_NOT_HARDWARE_VERIFIED",
        "release_authority": expected_authority,
        "single_placement_gate_callers": [expected_caller],
        "expected_callers": [expected_caller],
        "forbidden_identifier_hits": 0,
        "forbidden_hits": [],
        "p7_release_authority": expected_authority,
        "p6_site_fail_closed": True,
        "passes": True,
    }.items():
        if audit.get(key) != expected:
            errors.append(f"p8_boundary_audit.json: {key} mismatch")

    checks = audit.get("checks")
    if not isinstance(checks, list) or len(checks) != 8:
        errors.append("p8_boundary_audit.json: expected 8 boundary checks")
    else:
        check_ids = [str(c.get("check_id", "")) for c in checks if isinstance(c, dict)]
        if check_ids != [f"BA-{i:02d}" for i in range(1, 9)]:
            errors.append("p8_boundary_audit.json: check IDs must be BA-01..BA-08")
        for check in checks:
            if not isinstance(check, dict) or check.get("passes") is not True:
                errors.append("p8_boundary_audit.json: every boundary check must pass")
            elif not str(check.get("name", "")).strip() or not str(check.get("detail", "")).strip():
                errors.append("p8_boundary_audit.json: check name/detail must be populated")

    firmware_root = project_root / "05-embedded-control-and-avionics/firmware"
    call_re = re.compile(r"\bhal_(latch_enable_set|set_cell_driver)\s*\(")
    callers: set[str] = set()
    call_sites: list[dict[str, Any]] = []
    firmware_files: list[Path] = []
    if firmware_root.is_dir():
        firmware_files = sorted(firmware_root.rglob("*.c")) + sorted(firmware_root.rglob("*.h"))
    src_dir = firmware_root / "src"
    if src_dir.is_dir():
        for path in sorted(src_dir.glob("*.c")):
            if path.name == "hal_sim.c":
                continue
            for line_number, line in enumerate(
                path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1
            ):
                stripped = line.strip()
                if stripped.startswith(("//", "*", "/*")):
                    continue
                if call_re.search(line) and not stripped.startswith("bool "):
                    callers.add(path.relative_to(project_root).as_posix())
                    call_sites.append(
                        {
                            "file": path.relative_to(project_root).as_posix(),
                            "line": line_number,
                            "call": stripped[:120],
                        }
                    )
    if sorted(callers) != [expected_caller]:
        errors.append(
            f"firmware static scan: single placement gate caller must be {expected_caller}, "
            f"got {sorted(callers)}"
        )
    if audit.get("firmware_call_sites") != call_sites:
        errors.append("p8_boundary_audit.json: firmware_call_sites differ from static scan")
    if len(call_sites) != 9:
        errors.append(f"firmware static scan: expected 9 gate call sites, got {len(call_sites)}")
    if audit.get("firmware_files_scanned") != len(firmware_files):
        errors.append("p8_boundary_audit.json: firmware_files_scanned differs from static scan")

    p8_root = project_root / P8
    p8_files = [
        path
        for path in sorted(p8_root.rglob("*"))
        if path.is_file()
        and path.name != "p8_boundary_audit.json"
        and "__pycache__" not in path.parts
        and path.suffix.lower() in {".md", ".json", ".csv", ".svg", ".py"}
    ]
    actual_scanned = [path.relative_to(p8_root).as_posix() for path in p8_files]
    if (
        audit.get("scanned_file_count") != len(actual_scanned)
        or audit.get("scanned_files") != actual_scanned
    ):
        errors.append("p8_boundary_audit.json: scanned_files list/count differs from P8 tree")
    p8_hits = 0
    for path in p8_files:
        if FORBIDDEN_IDENTIFIER_RE.search(path.read_text(encoding="utf-8", errors="replace")):
            p8_hits += 1
    fw_hits = 0
    for path in firmware_files:
        if FORBIDDEN_IDENTIFIER_RE.search(path.read_text(encoding="utf-8", errors="replace")):
            fw_hits += 1
    if p8_hits + fw_hits != 0:
        errors.append(
            f"boundary static rescan: forbidden identifier hits={p8_hits + fw_hits}, expected 0"
        )

    p7_results = project_root / "07-mission-comms-and-hmi/data/p7_analysis_results.json"
    if p7_results.is_file():
        p7 = _dict_or_empty(json.loads(p7_results.read_text(encoding="utf-8")))
        p7_summary = _dict_or_empty(p7.get("summary"))
        if p7_summary.get("release_authority") != expected_authority:
            errors.append("P7 results: release authority changed away from advisory-only")
        if p7_summary.get("single_placement_gate_remains_only_release_path") is not True:
            errors.append("P7 results: single placement gate flag must remain true")
    p6_results = project_root / "06-perception-and-autonomy/data/p6_analysis_results.json"
    if p6_results.is_file():
        p6 = _dict_or_empty(json.loads(p6_results.read_text(encoding="utf-8")))
        p6_summary = _dict_or_empty(p6.get("summary"))
        if p6_summary.get("site_fail_closed") is not True:
            errors.append("P6 results: site verification must remain fail-closed")
        if p6_summary.get("release_authority") != expected_authority:
            errors.append("P6 results: release authority changed away from advisory-only")

    boundary_cfg = _dict_or_empty(params.get("boundary"))
    if boundary_cfg.get("release_authority") != expected_authority:
        errors.append("p8_parameters.json: boundary release authority mismatch")
    if boundary_cfg.get("single_placement_gate_callers_expected") != [expected_caller]:
        errors.append("p8_parameters.json: expected sole caller mismatch")

    result_boundary = _dict_or_empty(results.get("boundary_audit"))
    if result_boundary.get("path") != "data/p8_boundary_audit.json":
        errors.append("p8_analysis_results.json: boundary_audit.path mismatch")
    for key in (
        "passes",
        "release_authority",
        "single_placement_gate_callers",
        "forbidden_identifier_hits",
    ):
        if result_boundary.get(key) != audit.get(key):
            errors.append(f"p8_analysis_results.json: boundary_audit.{key} differs from audit JSON")
    if result_boundary.get("checks_passed") != 8 or result_boundary.get("checks_total") != 8:
        errors.append("p8_analysis_results.json: boundary audit check counts must be 8/8")


EXPECTED_TRACE_STATUS: dict[str, str] = {
    "P8-ART-01": "PASS_HOST_REFERENCE",
    "P8-ART-02": "PASS_HOST_REFERENCE",
    "P8-ART-03": "PASS_HOST_REFERENCE",
    "P8-ART-04": "PASS_HOST_REFERENCE",
    "P8-ART-05": "PASS_HOST_REFERENCE",
    "P8-ART-06": "PASS_HOST_REFERENCE",
    "P8-ART-07": "PASS_HOST_REFERENCE",
    "P8-ART-08": "PASS_HOST_REFERENCE",
    "P8-ART-09": "PASS_HOST_REFERENCE",
    "P8-ART-10": "PASS_HOST_REFERENCE",
    "P8-ART-11": "HOST_REFERENCE_ONLY",
    "P8-ART-12": "HOST_REFERENCE_ONLY",
    "P8-ART-13": "PASS_HOST_REFERENCE",
    "P8-ART-14": "PASS_HOST_REFERENCE",
    "P8-ART-15": "HOST_REFERENCE_ONLY",
}


def _validate_matrix_and_traceability(
    project_root: Path, results: dict[str, Any] | None, errors: list[str]
) -> None:
    matrix_rows = _read_csv(
        project_root / DATA / "p8_scenario_matrix.csv",
        MATRIX_COLUMNS,
        "p8_scenario_matrix.csv",
        errors,
    )
    if matrix_rows is not None:
        if len(matrix_rows) != 27:
            errors.append(f"p8_scenario_matrix.csv: expected 27 rows, got {len(matrix_rows)}")
        ids = [row.get("scenario_id") for row in matrix_rows]
        if ids != [name for name, _ in EXPECTED_SCENARIOS]:
            errors.append("p8_scenario_matrix.csv: scenario ID/order mismatch")
        seeds = {row.get("scenario_id"): row.get("seed") for row in matrix_rows}
        for name, seed in EXPECTED_SCENARIOS:
            if seeds.get(name) != str(seed):
                errors.append(f"p8_scenario_matrix.csv: seed mismatch for {name}")
        for row in matrix_rows:
            if row.get("phase") != "P8" or _csv_bool(row.get("passes")) is not True:
                errors.append(
                    f"p8_scenario_matrix.csv: {row.get('scenario_id')} phase/pass flag mismatch"
                )
            evidence = str(row.get("evidence", ""))
            if not evidence.startswith("data/") or not (project_root / P8 / evidence).is_file():
                errors.append(f"p8_scenario_matrix.csv: missing evidence path {evidence}")
        if results is not None:
            result_matrix = results.get("scenario_matrix")
            if not isinstance(result_matrix, list) or len(result_matrix) != 27:
                errors.append("p8_analysis_results.json: scenario_matrix must contain 27 rows")
            else:
                for csv_row, json_row in zip(matrix_rows, result_matrix, strict=True):
                    if not isinstance(json_row, dict):
                        errors.append("p8_analysis_results.json: malformed scenario_matrix row")
                        break
                    expected_json = {
                        "phase": csv_row.get("phase"),
                        "scenario_id": csv_row.get("scenario_id"),
                        "group": csv_row.get("group"),
                        "scenario": csv_row.get("scenario"),
                        "seed": _int_value(csv_row.get("seed")),
                        "metric": csv_row.get("metric"),
                        "threshold": csv_row.get("threshold"),
                        "result": csv_row.get("result"),
                        "passes": _csv_bool(csv_row.get("passes")),
                        "evidence": csv_row.get("evidence"),
                    }
                    if any(json_row.get(key) != value for key, value in expected_json.items()):
                        errors.append(
                            "p8_analysis_results.json: scenario_matrix differs from scenario CSV"
                        )
                        break

    trace_rows = _read_csv(
        project_root / DATA / "p8_traceability.csv",
        TRACE_COLUMNS,
        "p8_traceability.csv",
        errors,
    )
    if trace_rows is not None:
        if len(trace_rows) != 15:
            errors.append(f"p8_traceability.csv: expected 15 rows, got {len(trace_rows)}")
        requirement_ids = _known_requirement_ids(project_root)
        artifact_ids: list[str] = []
        for row in trace_rows:
            artifact = str(row.get("artifact_id", ""))
            artifact_ids.append(artifact)
            if row.get("status") != EXPECTED_TRACE_STATUS.get(artifact):
                errors.append(f"p8_traceability.csv: {artifact} status mismatch")
            path = str(row.get("path", ""))
            if not path or not (project_root / path).is_file():
                errors.append(f"p8_traceability.csv: {artifact} missing path {path}")
            for field in ("requirements", "software_requirements", "safety_requirements"):
                field_value = str(row.get(field, ""))
                reqs = [item.strip() for item in re.split(r"[;,]", field_value) if item.strip()]
                if not reqs:
                    errors.append(f"p8_traceability.csv: {artifact} has empty {field}")
                for req in reqs:
                    if req not in requirement_ids:
                        errors.append(
                            f"p8_traceability.csv: {artifact} unknown requirement ID {req}"
                        )
        if artifact_ids != list(EXPECTED_TRACE_STATUS):
            errors.append("p8_traceability.csv: artifact IDs must be P8-ART-01..P8-ART-15")
        expected_paths = {
            "P8-ART-04": f"{P8}/payload/cassette_and_release_gate.md",
            "P8-ART-06": f"{P8}/security/anti_tamper_zeroization_safe_lock.md",
            "P8-ART-08": f"{P8}/security/secure_boot_update_and_key_management.md",
            "P8-ART-12": f"{P8}/procedures/payload_recovery_and_return_to_service.md",
            "P8-ART-15": "12-results-and-evidence/p8/p8_verification_summary.md",
        }
        paths_by_id = {row.get("artifact_id"): row.get("path") for row in trace_rows}
        for artifact, expected_path in expected_paths.items():
            if paths_by_id.get(artifact) != expected_path:
                errors.append(f"p8_traceability.csv: {artifact} path must be {expected_path}")
        if results is not None:
            result_trace = results.get("traceability")
            if not isinstance(result_trace, list) or len(result_trace) != 15:
                errors.append("p8_analysis_results.json: traceability must contain 15 rows")
            else:
                for csv_row, json_row in zip(trace_rows, result_trace, strict=True):
                    if not isinstance(json_row, dict) or any(
                        json_row.get(key) != csv_row.get(key)
                        for key in TRACE_COLUMNS
                        if key != "path"
                    ):
                        errors.append(
                            "p8_analysis_results.json: traceability differs from traceability CSV"
                        )
                        break
                    if json_row.get("path") != csv_row.get("path"):
                        errors.append(
                            "p8_analysis_results.json: traceability path differs from CSV"
                        )
                        break


def _known_requirement_ids(project_root: Path) -> set[str]:
    ids: set[str] = set()
    roots = (
        project_root / "01-requirements/system-requirements",
        project_root / "01-requirements/software-requirements",
        project_root / "01-requirements/safety-requirements",
    )
    for root in roots:
        if not root.is_dir():
            continue
        for path in list(root.glob("*.md")) + list(root.glob("*.csv")):
            text = path.read_text(encoding="utf-8", errors="replace")
            ids.update(re.findall(r"\b(?:SYS|SWR)-[A-Z]+-\d{3}\b", text))
            ids.update(re.findall(r"\bSAF-\d{3}\b", text))
    return ids


def _validate_plots(project_root: Path, errors: list[str]) -> None:
    for name in (
        "gate_states_and_negative_cases.svg",
        "retention_and_exit_margins.svg",
        "cyber_controls_and_zeroization.svg",
    ):
        path = project_root / PLOTS / name
        if not path.is_file():
            errors.append(f"missing P8 plot: {name}")
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if "<svg" not in text or len(text) < 500:
            errors.append(f"plots/{name}: invalid or empty SVG")
        lowered = text.lower()
        if not any(
            label in lowered
            for label in ("host reference", "host-reference", "host simulation", "analysis only")
        ):
            errors.append(f"plots/{name}: missing host reference/analysis-only label")
        if FORBIDDEN_IDENTIFIER_RE.search(text):
            errors.append(f"plots/{name}: forbidden identifier token")


def _validate_data_scans(project_root: Path, errors: list[str]) -> None:
    targets = [
        f"{P8}/analysis/run_p8_analysis.py",
        f"{P8}/data/p8_parameters.json",
        f"{P8}/data/p8_analysis_results.json",
        f"{P8}/data/p8_boundary_audit.json",
        f"{P8}/data/p8_sbom.json",
    ]
    targets.extend(
        path.relative_to(project_root).as_posix()
        for path in sorted((project_root / DATA).glob("*.csv"))
    )
    targets.extend(
        path.relative_to(project_root).as_posix()
        for path in sorted((project_root / PLOTS).glob("*.svg"))
    )
    for relative in targets:
        path = project_root / relative
        if not path.is_file():
            continue
        if FORBIDDEN_IDENTIFIER_RE.search(path.read_text(encoding="utf-8", errors="replace")):
            errors.append(f"{relative}: forbidden identifier token")


def _validate_regeneration(project_root: Path, errors: list[str]) -> None:
    generator = project_root / P8 / "analysis/run_p8_analysis.py"
    if not generator.is_file():
        return
    with tempfile.TemporaryDirectory(prefix="p8_validate_") as tmp:
        tmp_root = Path(tmp) / "project"
        shutil.copytree(
            project_root,
            tmp_root,
            ignore=shutil.ignore_patterns(
                ".git",
                "__pycache__",
                ".pytest_cache",
                ".mypy_cache",
                ".ruff_cache",
                "*.pyc",
            ),
        )
        tmp_p8 = tmp_root / P8
        completed = subprocess.run(
            [sys.executable, str(tmp_p8 / "analysis/run_p8_analysis.py")],
            cwd=tmp_p8,
            capture_output=True,
            text=True,
            check=False,
        )
        if completed.returncode != 0:
            errors.append("deterministic regeneration failed: " + completed.stderr.strip()[:200])
            return
        if "overall=PASS_HOST_REFERENCE" not in completed.stdout:
            errors.append("deterministic regeneration did not report PASS_HOST_REFERENCE")
        generated = sorted(
            [p.relative_to(tmp_p8) for p in (tmp_p8 / "data").glob("*") if p.is_file()]
            + [p.relative_to(tmp_p8) for p in (tmp_p8 / "plots").glob("*") if p.is_file()]
        )
        committed = sorted(
            [
                p.relative_to(project_root / P8)
                for p in (project_root / DATA).glob("*")
                if p.is_file()
            ]
            + [
                p.relative_to(project_root / P8)
                for p in (project_root / PLOTS).glob("*")
                if p.is_file()
            ]
        )
        if generated != committed:
            errors.append(
                "deterministic regeneration file set differs from committed P8 data/plots"
            )
        for relative in generated:
            committed_path = project_root / P8 / relative
            regenerated_path = tmp_p8 / relative
            if not committed_path.is_file():
                errors.append(
                    f"regeneration produced missing committed file: {relative.as_posix()}"
                )
            elif committed_path.read_bytes() != regenerated_path.read_bytes():
                errors.append(
                    f"deterministic regeneration mismatch: {relative.as_posix()} differs from parameters/generator output"
                )


def validate(project_root: Path) -> list[str]:
    errors: list[str] = []
    _validate_docs(project_root, errors)
    params = _load_json_object(
        project_root / DATA / "p8_parameters.json", "p8_parameters.json", errors
    )
    results = _load_json_object(
        project_root / DATA / "p8_analysis_results.json", "p8_analysis_results.json", errors
    )
    if params is not None:
        _validate_parameters(params, errors)
    if params is not None and results is not None:
        _validate_results_meta(project_root, params, results, errors)
        _validate_gate_csv(project_root, results, errors)
        _validate_gate_scenarios(results, errors)
        _validate_negative_matrix(project_root, errors)
        _validate_retention(project_root, params, results, errors)
        _validate_tamper(project_root, params, results, errors)
        _validate_secure_boot(project_root, params, results, errors)
        _validate_keys(project_root, params, results, errors)
        _validate_sbom(project_root, params, results, errors)
        _validate_recovery(project_root, params, results, errors)
    if params is not None and results is not None:
        _validate_boundary(project_root, params, results, errors)
    _validate_matrix_and_traceability(project_root, results, errors)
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
            print(f"P8 validation error: {error}", file=sys.stderr)
        print(
            f"Payload and cyber-security validation failed with {len(errors)} error(s).",
            file=sys.stderr,
        )
        return 1
    print("Payload and cyber-security validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
