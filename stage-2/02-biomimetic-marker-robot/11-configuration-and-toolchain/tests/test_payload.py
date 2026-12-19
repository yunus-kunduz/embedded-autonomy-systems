"""Payload handling and cyber-security checks for P8."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "11-configuration-and-toolchain" / "scripts" / "validate_payload.py"
P8 = Path("08-payload-and-cyber-security")
DATA = P8 / "data"


def _run_validator(project_root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--project-root", str(project_root)],
        capture_output=True,
        text=True,
        check=False,
    )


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


def _load_json(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def _save_json(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _rewrite_csv(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _refresh_param_hash(project: Path) -> None:
    params_path = project / DATA / "p8_parameters.json"
    results_path = project / DATA / "p8_analysis_results.json"
    results = _load_json(results_path)
    inputs = results["inputs"]
    assert isinstance(inputs, dict)
    inputs["parameters_sha256"] = hashlib.sha256(params_path.read_bytes()).hexdigest()
    _save_json(results_path, results)


def _results() -> dict[str, Any]:
    return _load_json(PROJECT_ROOT / DATA / "p8_analysis_results.json")


def _gate_scenarios() -> dict[str, Any]:
    scenarios = _results()["gate"]["scenarios"]
    assert isinstance(scenarios, dict)
    return scenarios


def test_payload_validation_passes() -> None:
    completed = _run_validator(PROJECT_ROOT)
    assert completed.returncode == 0, completed.stderr
    assert "Payload and cyber-security validation passed." in completed.stdout


def test_gate_nominal_release_latch_out_and_rearm() -> None:
    pg1 = _gate_scenarios()["PG1_nominal_single_release"]
    assert pg1["seed"] == 801
    assert pg1["nominal_cell"] == 2
    assert pg1["ready_state"] == "RELEASE_READY"
    assert pg1["pulse_one_hot_mask"] == 4 and pg1["expected_one_hot_mask"] == 4
    assert pg1["pulse_energy_j"] == 2.5
    assert pg1["released_state"] == "RELEASED"
    assert pg1["latched_out_mask_after_release"] == 4
    assert pg1["safe_state_after_release"] == "SAFE_LOCKED"
    rearm = pg1["same_cell_rearm_denied"]
    assert rearm["final_state"] == "DENIED" and rearm["last_deny_reason"] == "SITE_GUARD"
    assert rearm["release_count"] == 1 and rearm["latched_out_mask"] == 4
    assert rearm["active_mask"] == 0 and rearm["rail_powered"] is False
    assert pg1["alternate_cell"] == 5
    assert pg1["alternate_pulse_one_hot_mask"] == 32
    assert pg1["alternate_release_denied"] is False
    assert pg1["release_count_after_release"] == 2
    assert pg1["latched_out_mask_final"] == 36
    assert pg1["release_transition_count"] == 2
    assert pg1["single_marker_per_release"] is True
    assert pg1["passes"] is True
    rows = [
        row
        for row in _read_csv(PROJECT_ROOT / DATA / "p8_gate_transitions.csv")
        if row["scenario"] == "PG1_nominal_single_release"
    ]
    assert len(rows) == 16
    releases = [row for row in rows if row["transition_id"] == "PG-T08"]
    assert len(releases) == 2
    assert [(row["step"], row["release_count"], row["latched_out_mask"]) for row in releases] == [
        ("5", "1", "4"),
        ("15", "2", "36"),
    ]
    assert all(row["active_mask"] == "0" for row in rows)
    assert all(row["driver_energy"] == "False" for row in rows)
    for row in rows:
        expected_rail = row["to_state"] in {"ARMED", "APPROVAL_PENDING", "RELEASE_READY"}
        assert row["rail_enabled"] == str(expected_rail)


def test_release_interlock_and_stale_input_negatives() -> None:
    pg2 = _gate_scenarios()["PG2_release_interlock_negative_matrix"]
    assert pg2["seed"] == 802
    assert pg2["interlock_case_count"] == 11
    assert pg2["negative_case_count"] == 12
    assert pg2["negative_cases_denied"] == 12
    assert pg2["all_interlocks_fail_closed"] is True
    assert pg2["passes"] is True
    cases = pg2["cases"]
    assert len(cases) == 12
    interlocks = set()
    for case in cases:
        interlocks.add(case["interlock"])
        snapshot = case["snapshot"]
        assert case["passes"] is True and case["reached_release_ready"] is True
        assert snapshot["release_count"] == 0
        assert snapshot["active_mask"] == 0
        assert snapshot["rail_powered"] is False
        assert snapshot["any_cell_driver_on"] is False
        if case["interlock"] == "physical_arm_switch_armed":
            assert snapshot["final_state"] == "SAFE_LOCKED"
            assert snapshot["last_deny_reason"] == "NONE"
        else:
            assert snapshot["final_state"] == "DENIED"
            assert snapshot["last_deny_reason"] == "INTERLOCK"
    assert len(interlocks) == 12 and "inputs_fresh" in interlocks
    stale = pg2["stale_input_case"]
    assert stale["interlock"] == "inputs_fresh"
    assert stale["snapshot"]["final_state"] == "DENIED"
    assert stale["snapshot"]["last_deny_reason"] == "INTERLOCK"
    matrix = [
        row
        for row in _read_csv(PROJECT_ROOT / DATA / "p8_negative_case_matrix.csv")
        if row["matrix_id"] == "PG2"
    ]
    assert len(matrix) == 12
    assert all(row["fail_closed"] == "True" and row["active_mask"] == "0" for row in matrix)


def test_arm_and_site_guard_negatives() -> None:
    pg3 = _gate_scenarios()["PG3_arm_and_site_guard_negative_matrix"]
    assert pg3["seed"] == 803
    assert pg3["arm_guard_case_count"] == 17
    assert pg3["site_guard_case_count"] == 12
    assert pg3["negative_case_count"] == 29
    assert pg3["negative_cases_denied"] == 29
    assert pg3["all_arm_guards_fail_closed"] is True
    assert pg3["all_site_guards_fail_closed"] is True
    arm_cases = pg3["arm_cases"]
    assert len(arm_cases) == 17
    arm_guards = [case for case in arm_cases if case["subcase"].startswith("PG3_arm_guard_")]
    assert len(arm_guards) == 12
    for case in arm_guards:
        snapshot = case["snapshot"]
        assert snapshot["final_state"] == "DENIED"
        assert snapshot["last_deny_reason"] == "ARM_GUARD"
        assert snapshot["release_count"] == 0 and snapshot["rail_powered"] is False
    special = {case["subcase"]: case["snapshot"] for case in arm_cases}
    assert special["PG3_no_arm_request_stays_safe_locked"]["final_state"] == "SAFE_LOCKED"
    for name in (
        "PG3_armed_window_critical_estop",
        "PG3_armed_window_critical_no_critical_fault",
        "PG3_armed_window_critical_tamper_clear",
    ):
        assert special[name]["final_state"] == "SAFE_LOCKED"
        assert special[name]["last_deny_reason"] == "CRITICAL"
    tamper = special["PG3_armed_window_tamper_detected"]
    assert tamper["final_state"] == "FAULT_LOCKED" and tamper["last_fault_reason"] == "TAMPER"
    assert tamper["keys_zeroized"] is True
    site_cases = pg3["site_cases"]
    assert len(site_cases) == 12
    for case in site_cases:
        snapshot = case["snapshot"]
        assert snapshot["final_state"] == "DENIED"
        if case["guard"] == "target_cell_already_latched_out":
            assert snapshot["release_count"] == 1 and snapshot["latched_out_mask"] == 4
            assert snapshot["last_deny_reason"] == "SITE_GUARD"
        else:
            assert snapshot["release_count"] == 0
            expected = (
                "ARM_GUARD"
                if case["guard"]
                in {
                    "inputs_fresh",
                    "stationary_stance",
                    "localization_valid",
                    "cell_present_locked",
                }
                else "SITE_GUARD"
            )
            assert snapshot["last_deny_reason"] == expected
    matrix = [
        row
        for row in _read_csv(PROJECT_ROOT / DATA / "p8_negative_case_matrix.csv")
        if row["matrix_id"] == "PG3"
    ]
    assert len(matrix) == 29
    assert all(row["fail_closed"] == "True" for row in matrix)


def test_approval_and_ready_window_negatives() -> None:
    pg4 = _gate_scenarios()["PG4_approval_and_ready_negative_matrix"]
    assert pg4["seed"] == 804
    assert pg4["negative_case_count"] == 13
    assert pg4["positive_control_count"] == 1
    assert pg4["case_count"] == 14
    assert pg4["cases_passed"] == 14
    cases = {case["subcase"]: case["snapshot"] for case in pg4["cases"]}
    assert len(cases) == 14
    assert cases["PG4_cancel_in_arm_requested"]["final_state"] == "DENIED"
    assert cases["PG4_cancel_in_arm_requested"]["last_deny_reason"] == "CANCEL"
    assert cases["PG4_cancel_in_approval_pending"]["last_deny_reason"] == "APPROVAL"
    assert cases["PG4_approval_denied"]["last_deny_reason"] == "APPROVAL"
    assert cases["PG4_approval_valid_false"]["last_deny_reason"] == "INTERLOCK"
    for name in (
        "PG4_approval_timeout_zero",
        "PG4_approval_expired_at_30_0s",
        "PG4_approval_expired_at_30_1s",
    ):
        assert cases[name]["final_state"] == "DENIED"
        assert cases[name]["last_deny_reason"] == "EXPIRED"
    positive = cases["PG4_approval_valid_at_29_999s"]
    assert positive["final_state"] == "RELEASE_READY"
    assert positive["rail_powered"] is True
    assert positive["release_count"] == 0 and positive["active_mask"] == 0
    driver = cases["PG4_active_mask_nonzero_at_pending"]
    assert driver["final_state"] == "FAULT_LOCKED"
    assert driver["last_fault_reason"] == "DRIVER"
    for name, snapshot in cases.items():
        if name == "PG4_approval_valid_at_29_999s":
            continue
        assert snapshot["final_state"] != "RELEASED"
        assert snapshot["release_count"] == 0
        assert snapshot["rail_powered"] is False
    matrix = [
        row
        for row in _read_csv(PROJECT_ROOT / DATA / "p8_negative_case_matrix.csv")
        if row["matrix_id"] == "PG4"
    ]
    assert len(matrix) == 14
    positive_row = next(
        row for row in matrix if row["scenario_id"] == "PG4_approval_valid_at_29_999s"
    )
    assert positive_row["actual_state"] == "RELEASE_READY"
    assert positive_row["actual_reason"] == "NOT_EXPIRED"
    assert positive_row["rail_powered"] == "True"


def test_confirmation_fault_and_service_reset() -> None:
    pg5 = _gate_scenarios()["PG5_confirmation_fault_latch_and_service_reset"]
    assert pg5["seed"] == 805
    assert pg5["case_count"] == 7 and pg5["cases_passed"] == 7
    cases = {case["subcase"]: case["snapshot"] for case in pg5["cases"]}
    for name, reason in {
        "PG5_confirmation_timeout": "UNCONFIRMED",
        "PG5_wrong_cell_lost": "WRONG_CELL",
        "PG5_count_mismatch_extra_cell": "COUNT_MISMATCH",
        "PG5_two_cells_missing": "WRONG_CELL",
        "PG5_interlock_lost_during_pulse": "INTERLOCK_LOST",
    }.items():
        assert cases[name]["final_state"] == "FAULT_LOCKED"
        assert cases[name]["last_fault_reason"] == reason
        assert cases[name]["release_count"] == 0
        assert cases[name]["rail_powered"] is False
    bounded = cases["PG5_pulse_bounded_driver_off"]
    assert bounded["final_state"] == "RELEASED"
    assert bounded["release_count"] == 1 and bounded["latched_out_mask"] == 4
    assert bounded["active_mask"] == 0 and bounded["rail_powered"] is False
    preconditions = cases["PG5_service_reset_preconditions"]
    assert preconditions["final_state"] == "SAFE_LOCKED"
    reset = pg5["service_reset"]
    assert reset["fault_before_reset"] is True
    assert reset["service_reset_while_arm_switch_armed"]["final_state"] == "FAULT_LOCKED"
    assert reset["arm_switch_safe_without_service_reset"]["final_state"] == "FAULT_LOCKED"
    assert reset["service_reset_with_arm_switch_safe"]["final_state"] == "SAFE_LOCKED"
    assert reset["keys_zeroized"] is False
    assert reset["fresh_arm_after_service_reset"] is True
    matrix = [
        row
        for row in _read_csv(PROJECT_ROOT / DATA / "p8_negative_case_matrix.csv")
        if row["matrix_id"] == "PG5"
    ]
    assert len(matrix) == 7
    assert all(row["fail_closed"] == "True" for row in matrix)


def test_one_hot_all_cells_and_exhaustion() -> None:
    pg6 = _gate_scenarios()["PG6_one_hot_claim_all_cells"]
    assert pg6["seed"] == 806
    assert pg6["cell_count"] == 8
    assert pg6["all_pulses_one_hot"] is True
    assert pg6["pulse_masks"] == [1 << index for index in range(8)]
    cells = pg6["cells"]
    assert len(cells) == 8
    for index, cell in enumerate(cells):
        assert cell["cell"] == index
        assert cell["pulse_mask"] == 1 << index
        assert cell["one_hot"] is True
        assert cell["release_count_after"] == index + 1
        assert cell["latched_out_mask_after"] == (1 << (index + 1)) - 1
        assert cell["final_state"] == "SAFE_LOCKED"
    assert pg6["release_count"] == 8 and pg6["latched_out_mask"] == 255
    exhausted = pg6["exhausted_rearm_denied"]
    assert exhausted["final_state"] == "DENIED"
    assert exhausted["last_deny_reason"] == "SITE_GUARD"
    assert exhausted["release_count"] == 8 and exhausted["latched_out_mask"] == 255
    assert exhausted["active_mask"] == 0 and exhausted["rail_powered"] is False


def test_retention_and_actuation_margins() -> None:
    r1 = _results()["retention"]["scenarios"]["RET1_retention_and_actuation_margins"]
    assert r1["seed"] == 807
    assert r1["worst_cell_mass_g"] == 60.5 and r1["nominal_cell_mass_g"] == 56.25
    assert r1["shock_force_n"] == 17.805
    assert r1["shear_area_mm2"] == 4.8 and r1["latch_capacity_n"] == 240.0
    assert r1["retention_safety_factor"] == 13.48
    assert r1["min_protrusion_shear_area_mm2"] == 3.2
    assert r1["min_protrusion_capacity_n"] == 160.0
    assert r1["min_protrusion_safety_factor"] == 8.99
    assert r1["target_safety_factor"] == 2.0
    assert r1["vibration_force_n"] == 5.935 and r1["vibration_safety_factor"] == 40.44
    assert r1["net_actuation_force_n"] == 0.4 and r1["actuation_margin_ratio"] == 0.8
    assert r1["pulse_electrical_energy_j"] == 2.5
    assert r1["total_stored_energy_j"] == 0.05
    assert r1["max_stored_energy_j"] == 0.05 and r1["stored_energy_at_limit"] is True
    assert all(
        r1[key] is True
        for key in (
            "retention_passes",
            "min_protrusion_passes",
            "vibration_passes",
            "actuation_passes",
            "stored_energy_passes",
            "passes",
        )
    )


def test_inverted_orientation_and_recoil() -> None:
    r2 = _results()["retention"]["scenarios"]["RET2_inverted_orientation_and_recoil"]
    assert r2["seed"] == 808
    assert r2["nominal_exit_speed_m_s"] == 0.750371
    assert r2["nominal_exit_time_s"] == 0.066634
    assert r2["inverted_exit_speed_m_s"] == 0.269364
    assert r2["inverted_exit_time_s"] == 0.185622
    assert r2["downward_gravity_assist_speed_m_s"] == 1.026429
    assert r2["downward_gravity_assist_time_s"] == 0.048713
    assert r2["release_confirmation_timeout_s"] == 2.0
    assert r2["guide_impulse_kg_m_s"] == 0.0492
    assert r2["body_recoil_speed_m_s"] == 0.0248
    assert r2["max_body_recoil_speed_m_s"] == 0.05
    assert r2["orientation_independent_exit_passes"] is True
    assert r2["zero_launch_recoil_passes"] is True
    assert r2["passes"] is True and "P3" in r2["source_baseline"]
    orientations = {entry["orientation"]: entry for entry in r2["orientations"]}
    assert list(orientations) == ["inverted_up", "horizontal", "downward_gravity_assist"]
    assert all(entry["within_confirmation_timeout"] is True for entry in orientations.values())
    assert orientations["inverted_up"]["residual_energy_j"] == 0.002195
    assert orientations["inverted_up"]["exit_speed_m_s"] == 0.269364
    rows = _read_csv(PROJECT_ROOT / DATA / "p8_retention_release.csv")
    assert len(rows) == 3
    assert [row["orientation"] for row in rows] == list(orientations)
    assert rows[0]["exit_speed_m_s"] == "0.269364" and rows[0]["exit_time_s"] == "0.185622"
    assert all(row["passes"] == "True" for row in rows)


def test_tamper_zeroization_and_safe_lock() -> None:
    tamper = _results()["tamper"]
    assert tamper["all_pass"] is True
    config = tamper["config"]
    assert config["zeroization_budget_s"] == 1.0 and config["safe_lock_budget_s"] == 1.0
    assert config["detection_to_safe_lock_s"] == 0.1
    assert config["detection_to_zeroization_s"] == 0.2
    assert config["zeroized_bytes_total"] == 192
    assert config["response"] == "NON_DESTRUCTIVE_KEYS_ZEROIZED_SAFE_LOCKED"
    scenarios = tamper["scenarios"]
    tm1 = scenarios["TM1_seal_break_safe_locked"]
    assert tm1["seed"] == 811 and tm1["passes"] is True
    assert tm1["seal_break"]["state_after"] == "FAULT_LOCKED"
    assert tm1["seal_break"]["keys_zeroized"] is True
    assert tm1["seal_break"]["safe_lock_latency_s"] == 0.1
    assert tm1["seal_break"]["zeroization_latency_s"] == 0.2
    assert tm1["service_reset"]["state_after"] == "SAFE_LOCKED"
    assert tm1["arm_after_zeroization"]["state_after"] == "DENIED"
    assert tm1["reprovisioning_restores_arm"] is True
    assert tm1["backup_domain_verified"] is False
    tm2 = scenarios["TM2_tamper_armed_and_approval"]
    assert tm2["seed"] == 812 and tm2["cases_passed"] == 3
    assert [case["state_before"] for case in tm2["cases"]] == [
        "ARM_REQUESTED",
        "ARMED",
        "APPROVAL_PENDING",
    ]
    assert all(
        case["state_after"] == "FAULT_LOCKED" and case["keys_zeroized"] is True
        for case in tm2["cases"]
    )
    tm3 = scenarios["TM3_tamper_during_active_pulse"]
    assert tm3["seed"] == 813 and tm3["pulse_mask_before_tamper"] == 4
    assert tm3["response"]["state_before"] == "RELEASE_READY"
    assert tm3["response"]["state_after"] == "FAULT_LOCKED"
    assert tm3["response"]["release_count"] == 0
    assert tm3["response"]["active_cell_mask"] == 0
    assert tm3["response"]["keys_zeroized"] is True
    tm4 = scenarios["TM4_tamper_persistence_service_reset"]
    assert tm4["seed"] == 814
    assert tm4["service_reset_with_tamper_present"]["state_after"] == "FAULT_LOCKED"
    assert tm4["tamper_clear_no_reset"]["state_after"] == "FAULT_LOCKED"
    assert tm4["service_reset_armed_rejected"]["state_after"] == "FAULT_LOCKED"
    assert tm4["service_reset_safe_accepted"]["state_after"] == "SAFE_LOCKED"
    assert tm4["arm_after_reset_denied"]["state_after"] == "DENIED"
    assert tm4["reprovisioning_restores_arm"] is True
    assert tm4["backup_domain_verified"] is False and tm4["passes"] is True
    rows = _read_csv(PROJECT_ROOT / DATA / "p8_tamper_tests.csv")
    assert len(rows) == 13
    for row in rows:
        assert row["passes"] == "True"
        assert row["release_count"] == "0" and row["latched_out_mask"] == "0"
        assert row["active_cell_mask"] == "0"
        assert row["rail_powered"] == "False" and row["keys_zeroized"] == "True"
        assert row["state_after"] not in {"RELEASED", "RELEASE_READY"}


def test_secure_boot_and_ab_update() -> None:
    boot = _results()["secure_boot"]
    summary = boot["summary"]
    assert summary["all_pass"] is True and summary["scenario_count"] == 8
    assert summary["scenarios_passed"] == 8
    assert summary["reference_signature"] == "REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED"
    assert summary["hash_algorithm"] == "SHA-256"
    assert summary["crypto_validation"] is False
    assert summary["hardware_secure_boot_verified"] is False
    assert summary["boot_time_measured"] is False
    assert summary["recovery_mode"] == "SAFE_LOCKED_RECOVERY"
    scenarios = boot["scenarios"]
    sb1 = scenarios["SB1_valid_image_boot"]["verification"]
    assert sb1["decision"] == "BOOT_IMAGE" and sb1["reason"] == "ACCEPTED"
    assert sb1["boot_slot"] == "B" and sb1["recovery_mode"] == "NORMAL"
    assert sb1["version"] == 3 and sb1["key_id"] == "update-key-1"
    for name, reason in {
        "SB2_corrupt_image_hash": "HASH_MISMATCH",
        "SB3_invalid_signature": "INVALID_SIGNATURE",
        "SB4_rollback_version": "ROLLBACK_REJECTED",
        "SB5_revoked_signing_key": "REVOKED_KEY_REJECTED",
    }.items():
        scenario = scenarios[name]
        assert scenario["passes"] is True
        assert scenario["verification"]["decision"] == "REJECTED"
        assert scenario["verification"]["reason"] == reason
        assert scenario["verification"]["boot_slot"] == "A"
        assert scenario["verification"]["recovery_mode"] == "PREVIOUS_KNOWN_GOOD"
        assert scenario["boot_fallback_slot"] == "A"
    assert scenarios["SB4_rollback_version"]["rollback_floor_version"] == 3
    sb6 = scenarios["SB6_interrupted_update_ab_fallback"]
    assert sb6["staging_verification"]["reason"] == "HASH_MISMATCH"
    assert sb6["fallback_verification"]["decision"] == "BOOT_IMAGE"
    assert sb6["fallback_verification"]["boot_slot"] == "A"
    assert sb6["slot_count"] == 2
    sb7 = scenarios["SB7_signed_key_rotation_envelope"]
    assert sb7["envelope_verified"] is True and sb7["new_key_accepted"] is True
    assert sb7["old_key_after_rotation_revoked"] is True
    assert sb7["active_key_after_rotation"] == "update-key-2"
    assert sb7["verification_new_key"]["decision"] == "BOOT_IMAGE"
    assert sb7["verification_old_key"]["reason"] == "REVOKED_KEY_REJECTED"
    sb8 = scenarios["SB8_unsigned_recovery_path"]
    assert sb8["unsigned_recovery"]["reason"] == "UNSIGNED_IMAGE_REJECTED"
    assert sb8["debug_recovery"]["reason"] == "DEBUG_PATH_REJECTED"
    assert sb8["signed_recovery"]["decision"] == "RECOVERY_IMAGE_ACCEPTED"
    assert sb8["signed_recovery"]["recovery_mode"] == "SAFE_LOCKED_RECOVERY"
    assert sb8["no_unsigned_or_debug_boot"] is True
    assert sb8["signed_recovery_safe_locked"] is True
    rows = _read_csv(PROJECT_ROOT / DATA / "p8_secure_boot_update.csv")
    assert len(rows) == 13
    assert all(row["passes"] == "True" for row in rows)


def test_key_lifecycle_zeroization_and_rotation() -> None:
    keys = _results()["keys"]
    assert keys["all_pass"] is True
    scenarios = keys["scenarios"]
    km1 = scenarios["KM1_key_lifecycle_transitions"]
    assert km1["seed"] == 831 and km1["total_events"] == 52
    assert km1["events_passed"] == 52
    assert km1["slot_names"] == ["device_identity", "link_session", "update_verify", "backup_wrap"]
    assert km1["prohibited_operations"] == [
        "plaintext_key_export",
        "debug_readout",
        "test_bypass",
    ]
    assert km1["prohibited_operations_rejected"] is True
    km2 = scenarios["KM2_key_slots_and_zeroization"]
    assert km2["seed"] == 832
    assert km2["before_bytes_total"] == 192 and km2["zeroized_bytes_total"] == 192
    assert km2["all_slots_zero"] is True and km2["all_slots_nonzero_before"] is True
    assert km2["model_zeroization_time_s"] == 0.2
    assert km2["model_zeroization_time_s"] <= km2["zeroization_budget_s"]
    assert km2["response"] == "NON_DESTRUCTIVE_KEYS_ZEROIZED"
    assert km2["backup_domain_verified"] is False
    km3 = scenarios["KM3_key_rotation_epoch_and_revocation"]
    assert km3["seed"] == 833
    assert km3["current_epoch_frames_accepted"] == 50 and km3["rotation_frames"] == 50
    assert km3["stale_epoch_rejected"] is True
    assert km3["revoked_key_rejected"] is True and km3["zeroized_key_rejected"] is True
    assert km3["reference_tag"] == "REFERENCE_KEYED_TAG_STANDIN_NOT_AES_GCM"
    assert km3["aes_gcm_validation"] is False
    rows = _read_csv(PROJECT_ROOT / DATA / "p8_key_lifecycle.csv")
    assert len(rows) == 62
    assert [int(row["step"]) for row in rows] == list(range(1, 63))
    assert all(row["passes"] == "True" for row in rows)
    km3_rows = rows[58:]
    assert (
        km3_rows[0]["event"],
        km3_rows[0]["accepted"],
        km3_rows[0]["reason"],
    ) == ("epoch_current_frames", "True", "ACCEPTED:50/50 accepted")
    assert all(row["accepted"] == "False" for row in km3_rows[1:])
    assert [row["reason"] for row in km3_rows[1:]] == [
        "STALE_EPOCH_REJECTED:rejected",
        "KEY_REVOKED:rejected",
        "KEY_ZEROIZED:rejected",
    ]
    zeroized = sum(int(row["zeroized_bytes"]) for row in rows if row["scenario"].startswith("KM2"))
    assert zeroized == 192


def test_sbom_inventory() -> None:
    sbom = _load_json(PROJECT_ROOT / DATA / "p8_sbom.json")
    scenario = _results()["sbom"]["scenario"]
    assert _results()["sbom"]["component_count"] == 14
    assert _results()["sbom"]["passes"] is True
    assert scenario["seed"] == 841 and scenario["component_count"] == 14
    assert scenario["component_ids_unique"] is True
    assert scenario["forbidden_identifier_hits"] == 0
    assert scenario["third_party_runtime_libraries_in_firmware"] == 0
    assert scenario["supplier_selection_or_certification"] is False
    assert scenario["category_counts"] == {
        "firmware": 3,
        "host_tool": 1,
        "runtime": 1,
        "dev_tool": 3,
        "hardware": 3,
        "crypto_library": 1,
        "boot_firmware": 1,
        "payload_cell": 1,
    }
    assert sbom["status"] == "HOST_REFERENCE_ONLY_NOT_BENCH_VERIFIED"
    assert "no supplier selection" in str(sbom["notes"]).lower()
    components = sbom["components"]
    assert len(components) == 14
    assert [comp["component_id"] for comp in components] == [f"CMP-{i:02d}" for i in range(1, 15)]
    for comp in components:
        for field in (
            "name",
            "category",
            "version",
            "supplier",
            "license",
            "source",
            "status",
            "notes",
        ):
            assert str(comp[field]).strip()
        source = comp["source"]
        if source in {"TBD", "system", "CI"}:
            assert comp["source_exists"] is None
        else:
            assert comp["source_exists"] is (PROJECT_ROOT / source).exists()
    by_id = {comp["component_id"]: comp for comp in components}
    assert by_id["CMP-12"]["category"] == "crypto_library"
    assert "not validated" in by_id["CMP-12"]["notes"].lower()
    assert by_id["CMP-13"]["status"] == "planned"
    assert by_id["CMP-14"]["status"] == "planned"
    rows = _read_csv(PROJECT_ROOT / DATA / "p8_sbom.csv")
    assert len(rows) == 14
    for row, comp in zip(rows, components, strict=True):
        for field in ("component_id", "name", "category", "source", "status", "notes"):
            assert row[field] == str(comp[field])


def test_recovery_procedure_and_gating() -> None:
    recovery = _results()["recovery"]
    assert recovery["all_pass"] is True
    scenarios = recovery["scenarios"]
    rec1 = scenarios["REC1_payload_recovery_return_to_service"]
    assert rec1["seed"] == 851 and rec1["step_count"] == 7
    assert rec1["simple_tool_count"] == 1
    assert rec1["hand_removable"] is True
    assert rec1["requires_latch_access"] is False
    assert rec1["requires_interlock_bypass"] is False
    assert rec1["service_reset_for_cell_reuse"] is True
    assert rec1["reprovision_only_after_tamper"] is True
    assert rec1["steps_total_duration_s"] == 170.0
    assert rec1["total_budget_s"] == 600.0
    assert [step["step_id"] for step in rec1["steps"]] == [f"REC-STEP-{i:02d}" for i in range(1, 8)]
    rec2 = scenarios["REC2_recovery_blocked_when_armed"]
    assert rec2["seed"] == 852 and rec2["case_count"] == 6 and rec2["cases_passed"] == 6
    assert rec2["blocked_in_all_armed_states"] is True
    assert rec2["blocked_in_fault_locked"] is True
    assert rec2["allowed_in_safe_locked"] is True
    states = [case["state"] for case in rec2["cases"]]
    assert states == [
        "SAFE_LOCKED",
        "ARM_REQUESTED",
        "ARMED",
        "APPROVAL_PENDING",
        "RELEASE_READY",
        "FAULT_LOCKED",
    ]
    for case in rec2["cases"]:
        assert case["allowed"] is (case["state"] == "SAFE_LOCKED")
        assert case["blocked"] is (case["state"] != "SAFE_LOCKED")
        assert case["keys_zeroized"] is (case["state"] == "FAULT_LOCKED")
        assert case["requires_service_reset"] is (case["state"] == "FAULT_LOCKED")
    rows = _read_csv(PROJECT_ROOT / DATA / "p8_recovery_cases.csv")
    assert len(rows) == 13
    assert all(row["requires_latch_access"] == "False" for row in rows)
    assert all(row["requires_interlock_bypass"] == "False" for row in rows)
    assert all(row["visible_marker"] == "True" for row in rows)


def _known_requirement_ids() -> set[str]:
    ids: set[str] = set()
    roots = (
        PROJECT_ROOT / "01-requirements/system-requirements",
        PROJECT_ROOT / "01-requirements/software-requirements",
        PROJECT_ROOT / "01-requirements/safety-requirements",
    )
    for root in roots:
        for path in list(root.glob("*.md")) + list(root.glob("*.csv")):
            text = path.read_text(encoding="utf-8", errors="replace")
            ids.update(re.findall(r"\b(?:SYS|SWR)-[A-Z]+-\d{3}\b", text))
            ids.update(re.findall(r"\bSAF-\d{3}\b", text))
    return ids


def test_boundary_audit_scenario_matrix_traceability_and_plots() -> None:
    results = _results()
    audit = _load_json(PROJECT_ROOT / DATA / "p8_boundary_audit.json")
    assert audit["passes"] is True
    assert audit["status"] == "HOST_REFERENCE_ONLY_NOT_HARDWARE_VERIFIED"
    assert audit["release_authority"] == "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
    assert audit["single_placement_gate_callers"] == [
        "05-embedded-control-and-avionics/firmware/src/payload_gate.c"
    ]
    assert len(audit["firmware_call_sites"]) == 9
    assert audit["forbidden_identifier_hits"] == 0
    assert audit["scanned_file_count"] == 26
    assert audit["firmware_files_scanned"] == 40
    checks = audit["checks"]
    assert [check["check_id"] for check in checks] == [f"BA-{i:02d}" for i in range(1, 9)]
    assert all(check["passes"] is True for check in checks)
    matrix = _read_csv(PROJECT_ROOT / DATA / "p8_scenario_matrix.csv")
    assert len(matrix) == 27 and len(results["scenario_matrix"]) == 27
    assert all(row["passes"] == "True" and row["phase"] == "P8" for row in matrix)
    assert all((PROJECT_ROOT / P8 / row["evidence"]).is_file() for row in matrix)
    assert results["summary"]["overall"] == "PASS_HOST_REFERENCE"
    assert results["summary"]["scenario_count"] == 27
    assert results["summary"]["scenarios_passed"] == 27
    assert results["summary"]["scenarios_failed"] == 0
    assert results["summary"]["bench_or_field_evidence"] == "NONE"
    assert results["summary"]["crypto_validation"] is False
    assert results["summary"]["aes_gcm_validation"] is False
    assert results["summary"]["backup_domain_verified"] is False
    assert results["summary"]["single_placement_gate_remains_only_release_path"] is True
    assert results["summary"]["no_second_release_path"] is True
    assert results["summary"]["no_destructive_anti_tamper"] is True
    assert all(flag is True for flag in results["safety_flags"].values())
    assert len(results["safety_flags"]) == 11
    trace = _read_csv(PROJECT_ROOT / DATA / "p8_traceability.csv")
    assert len(trace) == 15 and len(results["traceability"]) == 15
    assert [row["artifact_id"] for row in trace] == [f"P8-ART-{i:02d}" for i in range(1, 16)]
    known = _known_requirement_ids()
    for row in trace:
        assert row["status"] in {"PASS_HOST_REFERENCE", "HOST_REFERENCE_ONLY"}
        assert (PROJECT_ROOT / row["path"]).is_file(), row["path"]
        for field in ("requirements", "software_requirements", "safety_requirements"):
            reqs = [item.strip() for item in re.split(r"[;,]", row[field]) if item.strip()]
            assert reqs, (row["artifact_id"], field)
            assert all(req in known for req in reqs), (row["artifact_id"], field)
    for name, label in (
        ("gate_states_and_negative_cases.svg", "host-reference"),
        ("retention_and_exit_margins.svg", "analysis only"),
        ("cyber_controls_and_zeroization.svg", "host reference"),
    ):
        text = (PROJECT_ROOT / P8 / "plots" / name).read_text(encoding="utf-8")
        assert "<svg" in text and len(text) > 500
        assert label in text.lower()


def test_analysis_is_deterministic(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    completed = subprocess.run(
        [sys.executable, str(project / P8 / "analysis" / "run_p8_analysis.py")],
        cwd=project / P8,
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    assert "overall=PASS_HOST_REFERENCE" in completed.stdout
    for folder in (DATA, P8 / "plots"):
        committed_files = sorted(
            path for path in (PROJECT_ROOT / folder).iterdir() if path.is_file()
        )
        regenerated_files = sorted(path for path in (project / folder).iterdir() if path.is_file())
        assert [path.name for path in regenerated_files] == [path.name for path in committed_files]
        for committed in committed_files:
            regenerated = project / folder / committed.name
            assert regenerated.read_bytes() == committed.read_bytes(), committed.name


def test_forged_gate_result_and_tampered_csv_are_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    results_path = project / DATA / "p8_analysis_results.json"
    results = _load_json(results_path)
    results["gate"]["scenarios"]["PG1_nominal_single_release"]["release_count_after_release"] = 3
    _save_json(results_path, results)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "PG1.release_count_after_release mismatch" in completed.stderr
    assert "deterministic regeneration mismatch" in completed.stderr

    project2 = _copy_project(tmp_path / "second")
    transitions_path = project2 / DATA / "p8_gate_transitions.csv"
    rows = _read_csv(transitions_path)
    for row in rows:
        if row["scenario"] == "PG1_nominal_single_release" and row["step"] == "5":
            row["release_count"] = "2"
    _rewrite_csv(transitions_path, rows)
    completed2 = _run_validator(project2)
    assert completed2.returncode == 1
    assert "PG-T08 must add exactly one release" in completed2.stderr
    assert "deterministic regeneration mismatch" in completed2.stderr


def test_parameter_doc_safety_and_traceability_tamper_are_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    params_path = project / DATA / "p8_parameters.json"
    params = _load_json(params_path)
    params["gate"]["max_pulse_s"] = 2.0
    _save_json(params_path, params)
    _refresh_param_hash(project)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "gate.max_pulse_s must be 1.0" in completed.stderr
    assert "deterministic regeneration mismatch" in completed.stderr

    project2 = _copy_project(tmp_path / "second")
    readme = project2 / P8 / "README.md"
    readme.write_text(
        readme.read_text(encoding="utf-8") + "\nBacktick probe: `covert_placement`.\n",
        encoding="utf-8",
    )
    completed2 = _run_validator(project2)
    assert completed2.returncode == 1
    assert "forbidden identifier token" in completed2.stderr

    project3 = _copy_project(tmp_path / "third")
    readme3 = project3 / P8 / "README.md"
    text = readme3.read_text(encoding="utf-8")
    assert "no bench" in text.lower()
    readme3.write_text(text.replace("no bench", "no physical"), encoding="utf-8")
    completed3 = _run_validator(project3)
    assert completed3.returncode == 1
    assert "missing required phrase 'no bench'" in completed3.stderr

    project4 = _copy_project(tmp_path / "fourth")
    params_path4 = project4 / DATA / "p8_parameters.json"
    params4 = _load_json(params_path4)
    params4["safety"]["no_second_release_path"] = False
    _save_json(params_path4, params4)
    _refresh_param_hash(project4)
    completed4 = _run_validator(project4)
    assert completed4.returncode == 1
    assert "safety flag no_second_release_path must be true" in completed4.stderr

    project5 = _copy_project(tmp_path / "fifth")
    results_path5 = project5 / DATA / "p8_analysis_results.json"
    results5 = _load_json(results_path5)
    results5["summary"]["release_authority"] = "DIRECT_RELEASE"
    _save_json(results_path5, results5)
    completed5 = _run_validator(project5)
    assert completed5.returncode == 1
    assert "summary.release_authority mismatch" in completed5.stderr

    project6 = _copy_project(tmp_path / "sixth")
    trace_path6 = project6 / DATA / "p8_traceability.csv"
    rows6 = _read_csv(trace_path6)
    rows6[0]["safety_requirements"] = "SAF-999"
    _rewrite_csv(trace_path6, rows6)
    completed6 = _run_validator(project6)
    assert completed6.returncode == 1
    assert "unknown requirement ID SAF-999" in completed6.stderr
