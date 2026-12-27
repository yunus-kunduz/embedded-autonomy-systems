"""Assurance hardening, traceability, SBOM, update verifier and SIL bridge checks for P11."""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "11-configuration-and-toolchain" / "scripts" / "validate_assurance.py"
P11 = Path("13-assurance-hardening")
DATA = P11 / "data"
PLOTS = P11 / "plots"
SUMMARY_PATH = Path("12-results-and-evidence/p11/p11_assurance_summary.md")
SUMMARY_LINE = (
    "P11 analysis: traceability=92 host_mapped=85 physical_only=7 unexplained=0 sbom=39 "
    "update_rows=17 rejected=12 accepted=5 bridge=8/8 boundary_checks=12/12 hits=0 "
    "overall=PASS_HOST_REFERENCE"
)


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


def _results() -> dict[str, Any]:
    return _load_json(PROJECT_ROOT / DATA / "p11_analysis_results.json")


def _params() -> dict[str, Any]:
    return _load_json(PROJECT_ROOT / DATA / "p11_parameters.json")


def test_assurance_validation_passes() -> None:
    completed = _run_validator(PROJECT_ROOT)
    assert completed.returncode == 0, completed.stderr
    assert "Assurance hardening validation passed." in completed.stdout


def test_traceability_audit_recomputation() -> None:
    results = _results()
    trace = results["traceability"]
    rows = _read_csv(PROJECT_ROOT / DATA / "p11_traceability_audit.csv")
    assert len(rows) == 92
    assert trace["requirements_total"] == 92
    assert (trace["sys_total"], trace["swr_total"], trace["saf_total"]) == (36, 33, 23)
    assert trace["p1_links_swr"] == 79
    assert trace["p1_links_saf"] == 55
    assert (trace["p2_links_sys"], trace["p2_links_swr"], trace["p2_links_saf"]) == (128, 37, 72)
    assert trace["p2_requirements_linked"] == 92
    assert trace["p1_trace_parent_ok"] == 92
    assert trace["p9_coverage_present"] == 92
    assert trace["p9_text_matches_p1"] == 92
    assert trace["p9_verification_methods_match"] == 92
    assert trace["host_card_mapped"] == 85
    assert trace["physical_only_gaps"] == 7
    assert trace["unexplained_gaps"] == 0
    assert trace["zero_unexplained_gaps"] is True
    assert trace["expected_physical_only_match"] is True
    assert trace["physical_only_requirement_ids"] == [
        "SAF-022",
        "SWR-AVN-001",
        "SYS-AVN-002",
        "SYS-ENV-001",
        "SYS-ENV-002",
        "SYS-ENV-003",
        "SYS-MEC-002",
    ]
    assert trace["audit_status_counts"] == {
        "JUSTIFIED_PHYSICAL_ONLY_NO_HOST_CARD": 7,
        "TRACED_HOST_REFERENCE_PHYSICAL_OPEN": 85,
    }
    assert trace["host_card_links"] == 183
    assert trace["physical_card_links"] == 215
    assert (trace["test_cards_total"], trace["host_cards"]) == (56, 28)
    assert trace["physical_cards_not_executed"] == 28
    assert trace["all_test_cards_used"] is True
    assert trace["verification_closure_open"] == 92
    assert trace["physical_status_not_executed"] == 92
    assert all(row["physical_status"] == "NOT_EXECUTED" for row in rows)
    assert all(row["verification_closure"] == "OPEN" for row in rows)
    assert all(row["audit_status"] != "UNEXPLAINED_GAP" for row in rows)
    assert all(
        row["p1_trace_parent_ok"] == "true"
        and row["p2_component_link_ok"] == "true"
        and row["p9_coverage_present"] == "true"
        and row["p9_text_matches_p1"] == "true"
        and row["p9_verification_methods_match"] == "true"
        for row in rows
    )


def test_reference_sbom_inventory_and_hashes() -> None:
    results = _results()
    sbom_summary = results["sbom"]
    sbom = _load_json(PROJECT_ROOT / DATA / "p11_sbom.json")
    rows = _read_csv(PROJECT_ROOT / DATA / "p11_sbom.csv")
    assert sbom["component_count"] == len(sbom["components"]) == len(rows) == 39
    assert sbom["format"] == "PROJECT02-P11-SBOM-REFERENCE-1.0"
    assert sbom["status"] == "REFERENCE_INVENTORY_ONLY_NOT_SUPPLIER_QUALIFIED"
    assert sbom["claim_status"] == "NO_CERTIFICATION_OR_COMPLIANCE_CLAIM"
    for key in (
        "supplier_qualified",
        "production_bom",
        "vulnerability_scan_executed",
        "license_audit_executed",
        "crypto_validation",
        "hardware_qualification_claimed",
    ):
        assert sbom[key] is False
    assert sbom_summary["hashed_components"] == 29
    assert sbom_summary["component_count"] == 39
    assert sbom_summary["by_category"] == {
        "bridge_source": 2,
        "dev_tool": 4,
        "firmware_source": 26,
        "generator": 1,
        "hardware": 5,
        "runtime": 1,
    }
    assert sbom_summary["by_status"] == {
        "dev_only": 3,
        "host_only": 5,
        "host_reference_source": 26,
        "planned": 5,
    }
    components = sbom["components"]
    assert [row["component_id"] for row in rows] == [row["component_id"] for row in components]
    hashed = [row for row in components if row["sha256"]]
    unhashed = [row for row in components if not row["sha256"]]
    assert len(hashed) == 29
    assert len(unhashed) == 10
    for component in hashed:
        target = PROJECT_ROOT / component["source"]
        assert target.is_file(), component["source"]
        assert component["sha256"] == hashlib.sha256(target.read_bytes()).hexdigest()
    assert sum(1 for row in components if row["category"] == "firmware_source") == 26
    assert sum(1 for row in components if row["category"] == "bridge_source") == 2
    assert sum(1 for row in components if row["category"] == "generator") == 1
    assert all(row["license"] == "MIT" for row in components if row["category"] == "generator")


def test_update_verifier_decisions_and_rotation() -> None:
    results = _results()
    update = results["update_verification"]
    rows = _read_csv(PROJECT_ROOT / DATA / "p11_update_verification.csv")
    envelopes = _load_json(PROJECT_ROOT / DATA / "p11_update_envelopes.json")
    assert envelopes["envelope_count"] == len(envelopes["envelopes"]) == 17
    assert update["envelope_count"] == 17
    assert update["scenario_count"] == 12
    assert len(update["scenario_ids"]) == 12
    assert update["verification_rows"] == len(rows) == 17
    assert update["accepted_rows"] == 5
    assert update["rejected_rows"] == 12
    assert update["passed_rows"] == 17
    assert update["failed_rows"] == 0
    assert update["all_passed"] is True
    assert update["reason_counts"] == {
        "ACCEPTED": 4,
        "DEBUG_PATH_REJECTED": 1,
        "HASH_MISMATCH": 2,
        "INVALID_SIGNATURE": 1,
        "KEY_ROTATION_ACCEPTED": 1,
        "MALFORMED_ENVELOPE_REJECTED": 1,
        "REVOKED_KEY_REJECTED": 2,
        "ROLLBACK_REJECTED": 1,
        "ROTATION_OLD_KEY_REJECTED": 1,
        "ROTATION_SIGNATURE_REJECTED": 1,
        "UNSIGNED_ENVELOPE_REJECTED": 1,
        "WRONG_KEY_REJECTED": 1,
    }
    assert update["signature_reference"] == "REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED"
    assert update["crypto_validation"] is False
    assert update["hardware_secure_boot_verified"] is False
    assert update["boot_time_measured"] is False
    assert update["secure_boot_claim"] is False
    assert update["host_reference_only"] is True
    assert update["active_key_initial"] == "update-key-1"
    assert update["rotation_new_key"] == "update-key-2"
    assert update["revoked_keys_initial"] == ["update-key-0"]
    assert update["revoked_keys_after_rotation"] == ["update-key-0", "update-key-1"]
    assert update["rollback_floor_version"] == 2
    assert all(row["passes"] == "true" for row in rows)
    assert all(
        row["signature_reference"] == "REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED" for row in rows
    )
    assert all(row["accepted"] == "true" for row in rows if row["decision"] != "REJECTED")
    accepted_decisions = {row["decision"] for row in rows if row["accepted"] == "true"}
    assert accepted_decisions == {"UPDATE_ACCEPTED", "RECOVERY_ACCEPTED", "KEY_ROTATION_ACCEPTED"}
    rotation = next(row for row in rows if row["scenario_id"] == "UP-04_key_rotation_accepted")
    assert rotation["decision"] == "KEY_ROTATION_ACCEPTED"
    assert rotation["active_slot_after"] == "A"
    recovery = next(row for row in rows if row["envelope_label"] == "valid_recovery_v3_b")
    assert recovery["recovery_mode"] == "SAFE_LOCKED_RECOVERY"
    rejected = [row for row in rows if row["accepted"] == "false"]
    assert len(rejected) == 12
    assert all(row["active_slot_after"] == "A" for row in rejected)
    assert envelopes["crypto_validation"] is False
    assert envelopes["hardware_secure_boot_verified"] is False
    assert envelopes["boot_time_measured"] is False


def test_host_sil_bridge_scenarios_and_boundary() -> None:
    results = _results()
    bridge = _load_json(PROJECT_ROOT / DATA / "p11_sil_bridge_results.json")
    summary = bridge["summary"]
    rows = _read_csv(PROJECT_ROOT / DATA / "p11_sil_bridge_summary.csv")
    assert results["sil_bridge"] == summary
    assert bridge["status"] == "HOST_C_SIL_BRIDGE_FEASIBLE_NOT_TARGET_BUILD"
    assert bridge["claim_status"] == "NO_CERTIFICATION_OR_COMPLIANCE_CLAIM"
    assert bridge["release_authority"] == "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
    assert summary["scenario_count"] == len(bridge["scenarios"]) == 8
    assert summary["passed"] == 8
    assert summary["failed"] == 0
    assert summary["all_passed"] is True
    assert summary["total_steps"] == 44
    assert summary["host_only"] is True
    assert summary["target_build_executed"] is False
    assert summary["target_toolchain_used"] is False
    assert summary["hardware_sil_executed"] is False
    assert summary["hil_executed"] is False
    assert summary["bench_or_field_evidence"] == "NONE"
    assert summary["physical_execution"] == "NOT_EXECUTED"
    assert summary["ctypes_loaded"] is True
    assert summary["compiler_version_embedded"] is False
    assert summary["stack_usage_embedded"] is False
    assert "-std=c11" in summary["gcc_flags"]
    assert "-Werror" in summary["gcc_flags"]
    assert summary["nominal_expected_states"] == [1, 2, 3, 4, 4, 5, 0]
    assert summary["nominal_expected_release_count"] == 1
    assert summary["nominal_expected_latched_mask"] == 4
    assert len(rows) == 8
    assert all(row["passes"] == "true" for row in rows)
    assert all(scenario["passes"] is True for scenario in bridge["scenarios"])
    assert sum(int(row["steps"]) for row in rows) == 44
    assert all(row["final_rail_powered"] == "false" for row in rows)
    assert all(row["final_any_driver_on"] == "false" for row in rows)
    nominal = next(row for row in rows if row["scenario_id"] == "BR-01_nominal_release_cell2")
    assert nominal["actual_states"] == "1; 2; 3; 4; 4; 5; 0"
    assert nominal["actual_release_count"] == "1"
    assert nominal["actual_latched_mask"] == "4"
    for key in ("bridge_sources", "firmware_sources"):
        for entry in summary[key]:
            target = PROJECT_ROOT / entry["path"]
            assert target.is_file()
            assert entry["sha256"] == hashlib.sha256(target.read_bytes()).hexdigest()


def test_artifact_index_and_release_manifest() -> None:
    results = _results()
    index = results["artifact_index"]
    rows = _read_csv(PROJECT_ROOT / DATA / "p11_artifact_index.csv")
    manifest = _load_json(PROJECT_ROOT / P11 / "release/p11_release_manifest.json")
    assert len(rows) == index["entries"] == 288
    assert len(manifest["artifact_index"]["phases"]) == 11
    assert manifest["artifact_index"]["entry_count"] == 288
    assert manifest["artifact_index"]["total_bytes"] == index["total_bytes"]
    assert sum(int(row["size_bytes"]) for row in rows) == index["total_bytes"]
    assert results["summary"]["artifact_index_entries"] == 288
    assert results["summary"]["artifact_index_total_bytes"] == index["total_bytes"]
    assert [row["phase"] for row in index["phase_digests"]] == index["phases"]
    assert len(index["by_phase"]) == 11
    assert index["by_extension"] == {
        ".c": 23,
        ".csv": 65,
        ".h": 17,
        ".json": 29,
        ".md": 100,
        ".py": 12,
        ".stl": 18,
        ".svg": 24,
    }
    assert index["hash_algorithm"] == "SHA-256"
    lines: list[str] = []
    for row in rows:
        target = PROJECT_ROOT / row["path"]
        assert target.is_file(), row["path"]
        assert row["sha256"] == hashlib.sha256(target.read_bytes()).hexdigest()
        assert int(row["size_bytes"]) == target.stat().st_size
        assert row["extension"] == target.suffix.lower()
        lines.append(f"{row['sha256']}  {row['path']}\n")
    computed_digest = hashlib.sha256("".join(lines).encode("utf-8")).hexdigest()
    assert index["index_digest_sha256"] == computed_digest
    assert manifest["artifact_index"]["index_digest_sha256"] == computed_digest
    index_path = PROJECT_ROOT / DATA / "p11_artifact_index.csv"
    assert (
        manifest["artifact_index"]["sha256"] == hashlib.sha256(index_path.read_bytes()).hexdigest()
    )
    manifest_path = PROJECT_ROOT / P11 / "release/p11_release_manifest.json"
    manifest_sha = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    assert results["release_manifest"]["sha256"] == manifest_sha
    assert manifest["overall"] == "PASS_HOST_REFERENCE"
    assert manifest["claim_status"] == "NO_CERTIFICATION_OR_COMPLIANCE_CLAIM"
    assert manifest["release_authority"] == "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
    for key in (
        "operational_release_authorized",
        "release_approved",
        "certification_claimed",
        "compliance_claimed",
        "target_build_executed",
        "hardware_secure_boot_verified",
        "boot_time_measured",
        "crypto_validation",
    ):
        assert manifest["flags"][key] is False
        assert results["flags"][key] is False
    assert manifest["flags"]["external_evidence"] == "NONE"
    assert manifest["flags"]["physical_execution"] == "NOT_EXECUTED"
    assert manifest["flags"]["bench_or_field_evidence"] == "NONE"
    assert len(manifest["referenced_baselines"]) == 12
    for entry in manifest["referenced_baselines"]:
        target = PROJECT_ROOT / entry["path"]
        assert target.is_file()
        assert entry["sha256"] == hashlib.sha256(target.read_bytes()).hexdigest()


def test_provenance_hash_chain() -> None:
    provenance = _load_json(PROJECT_ROOT / DATA / "p11_provenance.json")
    results = _results()
    hashes = provenance["hashes"]
    assert provenance["phase"] == "P11"
    assert provenance["revision"] == "P11-RevA"
    assert len(hashes["inputs"]) == 26
    assert len(hashes["outputs"]) == 20
    assert hashes["parameters"]["path"] == "13-assurance-hardening/data/p11_parameters.json"
    assert (
        hashes["analysis_script"]["path"] == "13-assurance-hardening/analysis/run_p11_analysis.py"
    )
    assert (
        hashes["parameters"]["sha256"]
        == hashlib.sha256(
            (PROJECT_ROOT / "13-assurance-hardening/data/p11_parameters.json").read_bytes()
        ).hexdigest()
    )
    assert (
        hashes["analysis_script"]["sha256"]
        == hashlib.sha256(
            (PROJECT_ROOT / "13-assurance-hardening/analysis/run_p11_analysis.py").read_bytes()
        ).hexdigest()
    )
    assert [entry["path"] for entry in hashes["bridge_sources"]] == [
        "13-assurance-hardening/bridge/p11_bridge.c",
        "13-assurance-hardening/bridge/p11_bridge.h",
    ]
    for entry in hashes["inputs"] + hashes["outputs"] + hashes["bridge_sources"]:
        target = PROJECT_ROOT / entry["path"]
        assert target.is_file(), entry["path"]
        assert entry["sha256"] == hashlib.sha256(target.read_bytes()).hexdigest()
    self_path = "13-assurance-hardening/data/p11_provenance.json"
    assert self_path not in [
        entry["path"]
        for entry in hashes["inputs"]
        + hashes["outputs"]
        + hashes["bridge_sources"]
        + [hashes["parameters"], hashes["analysis_script"]]
    ]
    assert "No timestamps" in provenance["determinism"]
    assert "Python version" in provenance["determinism"]
    assert "compiler version" in provenance["determinism"]
    serialized = json.dumps(provenance["hashes"]).lower()
    for banned in ("python_version", "hostname", "git_commit", "platform", "compiler_version"):
        assert banned not in serialized
    assert provenance["boundary"] == {
        "release_authority": "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE",
        "claim_status": "NO_CERTIFICATION_OR_COMPLIANCE_CLAIM",
        "operational_release_authorized": False,
        "release_approved": False,
        "physical_execution": "NOT_EXECUTED",
        "external_evidence": "NONE",
        "bench_or_field_evidence": "NONE",
    }
    expected_input_hashes = {
        **{entry["path"]: entry["sha256"] for entry in hashes["inputs"]},
        hashes["parameters"]["path"]: hashes["parameters"]["sha256"],
        hashes["analysis_script"]["path"]: hashes["analysis_script"]["sha256"],
        **{entry["path"]: entry["sha256"] for entry in hashes["bridge_sources"]},
    }
    assert results["input_hashes"] == expected_input_hashes


def test_boundary_scan_checks() -> None:
    boundary = _load_json(PROJECT_ROOT / DATA / "p11_boundary_scan.json")
    results = _results()
    assert boundary["passes"] is True
    assert boundary["phase"] == "P11"
    assert boundary["status"] == "HOST_REFERENCE_ASSURANCE_ONLY_NOT_BENCH_VERIFIED"
    assert boundary["release_authority"] == "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
    assert boundary["claim_status"] == "NO_CERTIFICATION_OR_COMPLIANCE_CLAIM"
    checks = boundary["checks"]
    assert len(checks) == 12
    assert [check["check_id"] for check in checks] == [f"BA-{index:02d}" for index in range(1, 13)]
    assert all(check["passes"] is True and check["name"] and check["detail"] for check in checks)
    assert boundary["single_placement_gate_callers"] == [
        "05-embedded-control-and-avionics/firmware/src/payload_gate.c"
    ]
    assert boundary["firmware_call_site_count"] == 9
    assert len(boundary["firmware_call_sites"]) == 9
    assert boundary["bridge_direct_energy_calls"] == 0
    assert boundary["firmware_files_scanned"] == 40
    assert boundary["scanned_file_count"] == len(boundary["scanned_files"]) == 22
    assert boundary["forbidden_identifier_hits"] == 0
    assert boundary["forbidden_hits"] == []
    assert boundary["p11_python_only"] is True
    assert boundary["host_executed_cards"] == 28
    assert boundary["physical_cards_not_executed"] == 28
    assert boundary["bench_or_field_evidence"] == "NONE"
    assert boundary["p8_boundary_pass"] is True
    assert boundary["p9_boundary_pass"] is True
    assert boundary["p10_boundary_pass"] is True
    for key in (
        "p6_release_authority",
        "p7_release_authority",
        "p8_release_authority",
        "p9_release_authority",
        "p10_release_authority",
    ):
        assert boundary[key] == "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
    assert results["summary"]["boundary_checks"] == 12
    assert results["summary"]["boundary_checks_passed"] == 12
    assert results["summary"]["boundary_pass"] is True
    assert results["summary"]["forbidden_identifier_hits"] == 0
    assert results["boundary_scan"]["checks_passed"] == 12
    assert results["boundary_scan"]["checks_total"] == 12
    params = _params()
    assert len(params["safety"]) == 18
    assert all(value is True for value in params["safety"].values())


def test_forbidden_identifier_regex_blocks_prohibited_tokens() -> None:
    fragments = (
        (("mine",)),
        (("land", "mine")),
        (("py", "ro")),
        (("pyro", "technic")),
        (("explo", "sive")),
        (("incen", "diary")),
        (("wea", "pon")),
        (("effec", "tor")),
        (("target", "ing")),
        (("engage", "ment")),
        (("muni", "tion")),
        (("war", "head")),
        (("ca", "mo")),
        (("camo", "uflage")),
        (("steal", "th")),
        (("co", "vert")),
    )
    tokens = ["".join(parts) for parts in fragments]
    spec = importlib.util.spec_from_file_location("validate_assurance", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for token in tokens:
        assert module.FORBIDDEN_IDENTIFIER_RE.search(f"{token}_placement")
        assert module.FORBIDDEN_IDENTIFIER_RE.search(f"PREFIX_{token.upper()}")
        assert module._forbidden_hits(f"`{token}_placeholder`")
    prose = (
        "The product contains no prohibited payload and no hidden placement; "
        "this sentence is an exclusion statement only."
    )
    assert not module.FORBIDDEN_IDENTIFIER_RE.search(prose)
    assert module._forbidden_hits(prose) == []


def test_tampered_traceability_row_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    csv_path = project / DATA / "p11_traceability_audit.csv"
    rows = _read_csv(csv_path)
    target = next(row for row in rows if row["req_id"] == "SYS-MEC-001")
    target["audit_status"] = "UNEXPLAINED_GAP"
    _rewrite_csv(csv_path, rows)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "traceability" in completed.stderr.lower()
    assert "deterministic regeneration mismatch" in completed.stderr


def test_tampered_sbom_hash_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    path = project / DATA / "p11_sbom.json"
    data = _load_json(path)
    data["components"][0]["sha256"] = "0" * 64
    _save_json(path, data)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "sbom" in completed.stderr.lower()
    assert "deterministic regeneration mismatch" in completed.stderr


def test_tampered_update_decision_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    csv_path = project / DATA / "p11_update_verification.csv"
    rows = _read_csv(csv_path)
    target = next(row for row in rows if row["envelope_label"] == "revoked_old_key_update")
    target["decision"] = "UPDATE_ACCEPTED"
    target["accepted"] = "true"
    _rewrite_csv(csv_path, rows)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "update_verification" in completed.stderr or "update verification" in completed.stderr
    assert "deterministic regeneration mismatch" in completed.stderr


def test_tampered_bridge_step_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    path = project / DATA / "p11_sil_bridge_results.json"
    data = _load_json(path)
    data["scenarios"][0]["steps"][0]["actual"]["state"] = 9
    _save_json(path, data)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "bridge" in completed.stderr.lower()
    assert "deterministic regeneration mismatch" in completed.stderr


def test_tampered_safety_flag_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    path = project / DATA / "p11_parameters.json"
    params = _load_json(path)
    assert params["safety"]["single_placement_gate_sole_release_path"] is True
    params["safety"]["single_placement_gate_sole_release_path"] = False
    _save_json(path, params)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "safety flag single_placement_gate_sole_release_path must be true" in completed.stderr


def test_missing_required_phrase_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    readme = project / P11 / "README.md"
    text = readme.read_text(encoding="utf-8")
    assert "bench_or_field_evidence=NONE" in text
    readme.write_text(
        text.replace("bench_or_field_evidence=NONE", "bench_or_field_evidence=PENDING"),
        encoding="utf-8",
    )
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "missing required phrase 'bench_or_field_evidence=none'" in completed.stderr


def test_regeneration_mismatch_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    plot = project / PLOTS / "p11_bridge_scenarios.svg"
    text = plot.read_text(encoding="utf-8")
    assert text.rstrip().endswith("</svg>")
    plot.write_text(text.replace("</svg>", "<!-- drift -->\n</svg>"), encoding="utf-8")
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "deterministic regeneration mismatch" in completed.stderr
    assert "p11_bridge_scenarios.svg" in completed.stderr


def test_tampered_artifact_index_and_boundary_scan_are_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    csv_path = project / DATA / "p11_artifact_index.csv"
    rows = _read_csv(csv_path)
    rows[0]["sha256"] = "0" * 64
    _rewrite_csv(csv_path, rows)
    path = project / DATA / "p11_boundary_scan.json"
    data = _load_json(path)
    data["checks"][0]["passes"] = False
    _save_json(path, data)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "p11_artifact_index.csv" in completed.stderr
    assert "p11_boundary_scan.json" in completed.stderr
    assert "deterministic regeneration mismatch" in completed.stderr


def test_injected_forbidden_token_in_p11_file_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    doc = project / P11 / "traceability/p11_traceability_audit.md"
    text = doc.read_text(encoding="utf-8")
    token = "".join(("wea", "pon")) + "_module"
    doc.write_text(text + f"\nExtra identifier `{token}`.\n", encoding="utf-8")
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "forbidden identifier token" in completed.stderr
    assert "deterministic regeneration mismatch" in completed.stderr
