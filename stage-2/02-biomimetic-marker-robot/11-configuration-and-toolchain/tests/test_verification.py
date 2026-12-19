"""Integration, verification and validation checks for P9."""

from __future__ import annotations

import csv
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "11-configuration-and-toolchain" / "scripts" / "validate_verification.py"
P9 = Path("09-verification-and-validation")
DATA = P9 / "data"
PLOTS = P9 / "plots"
PROCEDURES = P9 / "procedures"
SUMMARY_LINE = (
    "P9 analysis: mil=67/67 sil=5/5 dt=7/7 mc_trials=2000 mc_policy=2000/2000 "
    "mc_unsafe=0 reqs=92 physical_not_executed=28 scenarios=117 "
    "boundary_checks=8/8 hits=0 overall=PASS_HOST_REFERENCE"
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
    return _load_json(PROJECT_ROOT / DATA / "p9_analysis_results.json")


def _params() -> dict[str, Any]:
    return _load_json(PROJECT_ROOT / DATA / "p9_parameters.json")


def test_verification_validation_passes() -> None:
    completed = _run_validator(PROJECT_ROOT)
    assert completed.returncode == 0, completed.stderr
    assert "Verification and validation passed." in completed.stdout


def test_mil_wrapper_matches_p6_p7_p8_matrices() -> None:
    results = _results()
    mil = results["mil"]
    rows = mil["rows"]
    assert len(rows) == 67
    assert mil["summary"]["scenario_count"] == 67
    assert mil["summary"]["scenarios_passed"] == 67
    assert mil["summary"]["all_pass"] is True
    assert mil["summary"]["p6_scenarios"] == 15
    assert mil["summary"]["p7_scenarios"] == 25
    assert mil["summary"]["p8_scenarios"] == 27
    assert mil["summary"]["evidence_level"] == "MIL_HOST_REFERENCE_ONLY"
    assert mil["summary"]["release_authority"] == "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
    phases = [row["source_phase"] for row in rows]
    assert phases.count("P6") == 15
    assert phases.count("P7") == 25
    assert phases.count("P8") == 27
    assert all(row["passes"] is True for row in rows)
    assert rows[0]["mil_id"] == "MIL-P6-01"
    assert rows[0]["scenario_id"] == "S1_gnss_denied_mapped_loop"
    assert rows[0]["seed"] == 601
    assert rows[-1]["mil_id"] == "MIL-P8-27"
    csv_rows = _read_csv(PROJECT_ROOT / DATA / "p9_mil_results.csv")
    assert len(csv_rows) == 67
    assert csv_rows[0]["scenario_id"] == "S1_gnss_denied_mapped_loop"
    assert csv_rows[-1]["mil_id"] == "MIL-P8-27"


def test_sil_host_integration_and_cross_baseline_authority() -> None:
    results = _results()
    sil = results["sil"]
    summary = sil["summary"]
    assert summary["case_count"] == 5
    assert summary["cases_passed"] == 5
    assert summary["all_pass"] is True
    assert summary["host_tests"] == 35
    assert summary["host_checks"] == 4587
    assert summary["line_coverage_percent"] == 94.7
    assert summary["branch_coverage_percent"] == 81.09
    assert summary["host_max_stack_bytes"] == 448
    assert summary["rule_scan_files"] == 40
    assert summary["target_build"] == "BLOCKED_NOT_EXECUTED"
    assert summary["release_authority"] == "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
    assert [row["sil_id"] for row in sil["rows"]] == [
        "SIL-01",
        "SIL-02",
        "SIL-03",
        "SIL-04",
        "SIL-05",
    ]
    assert all(row["passes"] is True for row in sil["rows"])
    assert "62/62" in sil["rows"][4]["threshold"]
    assert "target build is BLOCKED_NOT_EXECUTED" in sil["rows"][0]["note"]
    csv_rows = _read_csv(PROJECT_ROOT / DATA / "p9_sil_results.csv")
    assert len(csv_rows) == 5
    assert csv_rows[4]["observed"].startswith("gate=62/62; sm_pg=True; p8=27/27;")


def test_digital_twin_scenarios_and_energy_arithmetic() -> None:
    digital_twin = _results()["digital_twin"]
    scenarios = digital_twin["scenarios"]
    rows = digital_twin["rows"]
    assert len(scenarios) == 7 and len(rows) == 7
    assert [row["seed"] for row in rows] == [901, 902, 903, 904, 905, 906, 907]
    assert all(row["passes"] is True for row in rows)
    dt1 = scenarios["DT1_nominal_8_site_mission"]
    assert dt1["sites_released"] == 8 and dt1["latched_out_mask"] == 255
    assert dt1["final_state"] == "SAFE_LOCKED"
    assert dt1["energy_used_wh"] == 2.134863
    assert dt1["energy_remaining_wh"] == 41.155137
    assert len(dt1["events"]) == 24
    dt2 = scenarios["DT2_site_rejection_hold"]
    assert dt2["site_accepted"] is False and dt2["rejection_reason"] == "POSITION_TOLERANCE"
    assert dt2["sites_released"] == 0 and dt2["final_state"] == "HOLD"
    assert dt2["energy_used_wh"] == 0.15192 and dt2["energy_remaining_wh"] == 43.13808
    dt3 = scenarios["DT3_approval_expiry_rearm"]
    assert dt3["first_approval"] == "APPROVAL_EXPIRED"
    assert dt3["release_blocked_after_expiry"] is True
    assert dt3["second_approval"] == "AUTHORIZED"
    assert dt3["sites_released"] == 1 and dt3["latched_out_mask"] == 1
    dt4 = scenarios["DT4_link_loss_failsafe"]
    assert dt4["required_energy_wh"] == 13.69107
    assert dt4["high_branch_action"] == "RETURNING"
    assert dt4["low_branch_action"] == "SAFE_STOP_AND_BEACON"
    assert dt4["releases_before_failsafe"] == 3 and dt4["releases_after_failsafe"] == 0
    assert dt4["latched_out_mask"] == 7 and dt4["energy_used_wh"] == 0.69933
    assert dt4["energy_remaining_wh"] == 30.0
    dt5 = scenarios["DT5_low_energy_replan"]
    assert dt5["sites_released"] == 5 and dt5["skipped_count"] == 3
    assert dt5["latched_out_mask"] == 31 and dt5["final_state"] == "SAFE_LOCKED"
    assert dt5["energy_used_wh"] == 1.464536 and dt5["energy_remaining_wh"] == 0.135464
    dt6 = scenarios["DT6_tamper_safe_lock"]
    assert dt6["final_state"] == "FAULT_LOCKED" and dt6["keys_zeroized"] is True
    assert dt6["zeroized_bytes"] == 192 and dt6["sites_released"] == 0
    assert dt6["release_blocked_after_tamper"] is True
    dt7 = scenarios["DT7_exhaustion_and_ninth_rearm_denied"]
    assert dt7["sites_released"] == 8 and dt7["mask_after_eight"] == 255
    assert dt7["ninth_rearm_reason"] == "SITE_GUARD" and dt7["ninth_release_blocked"] is True
    assert dt7["final_state"] == "DENIED"
    csv_rows = _read_csv(PROJECT_ROOT / DATA / "p9_digital_twin_results.csv")
    assert [row["released_cells"] for row in csv_rows] == ["8", "0", "1", "3", "5", "0", "8"]


def test_monte_carlo_trials_seeds_and_summaries() -> None:
    mc = _results()["monte_carlo"]
    summary = mc["summary"]
    assert summary["total_trials"] == 2000
    assert summary["categories"] == 8
    assert summary["trials_per_category"] == 250
    assert summary["category_seeds"] == [91000, 92000, 93000, 94000, 95000, 96000, 97000, 98000]
    assert summary["total_mission_complete"] == 1353
    assert summary["overall_mission_complete_rate"] == 0.6765
    assert summary["total_policy_compliant"] == 2000
    assert summary["policy_compliance_rate"] == 1.0
    assert summary["unsafe_trials"] == 0 and summary["safe_trials"] == 2000
    assert summary["reduced_order_screening_model"] is True
    assert summary["not_a_physics_or_reliability_proof"] is True
    by_category = {row["category"]: row for row in mc["category_summaries"]}
    assert by_category["nominal"]["passed"] == 250
    assert by_category["terrain_slope"]["passed"] == 230
    assert by_category["obstacle_person"]["passed"] == 243
    assert by_category["link_loss"]["passed"] == 93
    assert by_category["low_energy"]["passed"] == 88
    assert by_category["site_quality"]["passed"] == 70
    assert by_category["approval_delay"]["passed"] == 205
    assert by_category["tamper_cyber"]["passed"] == 174
    assert all(
        row["policy_compliant"] == 250 and row["unsafe_trials"] == 0
        for row in mc["category_summaries"]
    )
    trials = _read_csv(PROJECT_ROOT / DATA / "p9_monte_carlo_trials.csv")
    assert len(trials) == 2000
    assert trials[0]["category"] == "nominal" and trials[0]["seed"] == "91000"
    assert trials[250]["category"] == "terrain_slope" and trials[250]["seed"] == "92000"
    assert trials[-1]["category"] == "tamper_cyber" and trials[-1]["seed"] == "98249"
    assert all(row["policy_ok"] == "True" and row["safe"] == "True" for row in trials)
    summary_csv = _read_csv(PROJECT_ROOT / DATA / "p9_monte_carlo_summary.csv")
    assert len(summary_csv) == 8
    assert summary_csv[0]["category_seed"] == "91000"


def test_requirement_coverage_residual_gaps_and_open_closure() -> None:
    coverage = _results()["coverage"]
    summary = coverage["summary"]
    assert summary["requirements_total"] == 92
    assert summary["requirements_sys"] == 36
    assert summary["requirements_swr"] == 33
    assert summary["requirements_saf"] == 23
    assert summary["with_host_reference_evidence"] == 85
    assert summary["without_host_reference_cards"] == 7
    assert summary["with_host_evidence_phases"] == 92
    assert summary["with_planned_test_cards"] == 92
    assert summary["physical_executed"] == 0 and summary["physical_not_executed"] == 92
    assert summary["verification_closed"] == 0 and summary["verification_open"] == 92
    assert summary["coverage_status"] == "HOST_REFERENCE_EVIDENCE_PHYSICAL_NOT_EXECUTED"
    rows = _read_csv(PROJECT_ROOT / DATA / "p9_requirement_coverage.csv")
    assert len(rows) == 92
    gaps = sorted(row["req_id"] for row in rows if not row["host_test_cards"])
    assert gaps == [
        "SAF-022",
        "SWR-AVN-001",
        "SYS-AVN-002",
        "SYS-ENV-001",
        "SYS-ENV-002",
        "SYS-ENV-003",
        "SYS-MEC-002",
    ]
    assert all(row["physical_test_cards"] for row in rows)
    assert all("P9" in row["host_evidence_phases"] for row in rows)
    assert all("NOT_EXECUTED" in row["p9_host_evidence"] for row in rows)
    assert all(row["physical_status"] == "NOT_EXECUTED" for row in rows)
    assert all(row["verification_closure"] == "OPEN" for row in rows)
    assert all(
        row["coverage_status"] == "HOST_REFERENCE_EVIDENCE_PHYSICAL_NOT_EXECUTED" for row in rows
    )
    assert all(
        "OPEN" in row["residual_gap"] and "NOT_EXECUTED" in row["residual_gap"] for row in rows
    )


def test_test_cards_and_procedures_execution_boundary() -> None:
    cards = _results()["test_cards"]
    summary = cards["summary"]
    assert summary["card_count"] == 56
    assert summary["host_executed_cards"] == 28
    assert summary["not_executed_cards"] == 28
    assert summary["all_physical_cards_not_executed"] is True
    assert summary["category_counts"] == {
        "MIL": 16,
        "SIL": 5,
        "DIGITAL_TWIN": 7,
        "HIL": 5,
        "BENCH": 8,
        "ENVIRONMENTAL": 4,
        "EMC": 3,
        "DROP": 2,
        "FIELD": 6,
    }
    rows = _read_csv(PROJECT_ROOT / DATA / "p9_test_cards.csv")
    assert len(rows) == 56
    physical = [row for row in rows if row["status"] == "NOT_EXECUTED"]
    assert len(physical) == 28
    assert all(row["result"] == "NOT_EXECUTED" for row in physical)
    assert all(
        not row["executed_date"] and not row["facility"] and not row["article_serial"]
        for row in physical
    )
    assert all(int(row["steps_count"]) >= 3 for row in physical)
    assert all(row["pass_criteria"] and row["abort_criteria"] for row in rows)
    host = [row for row in rows if row["status"] == "EXECUTED_HOST_REFERENCE"]
    assert len(host) == 28
    assert all(row["result"] == "PASS_HOST_REFERENCE" for row in host)
    procedures = (PROJECT_ROOT / PROCEDURES / "p9_physical_test_procedures.md").read_text(
        encoding="utf-8"
    )
    assert "ALL 28 PHYSICAL CARDS NOT_EXECUTED" in procedures
    assert procedures.count("result: NOT_EXECUTED") >= 28
    assert procedures.count("**Pass criteria:**") >= 28
    assert procedures.count("**Abort criteria:**") >= 28
    for row in physical:
        assert f"## {row['card_id']} — " in procedures
        assert f"| {row['card_id']} | {row['category']} | NOT_EXECUTED |" in procedures


def test_scenario_matrix_and_traceability() -> None:
    results = _results()
    matrix = results["scenario_matrix"]
    assert len(matrix) == 117
    counts: dict[str, int] = {}
    for row in matrix:
        counts[row["row_type"]] = counts.get(row["row_type"], 0) + 1
    assert counts == {
        "MIL": 67,
        "SIL": 5,
        "DIGITAL_TWIN": 7,
        "MONTE_CARLO": 8,
        "AUDIT": 2,
        "PHYSICAL_TEST": 28,
    }
    executed = [row for row in matrix if row["executed"] == "True"]
    not_executed = [row for row in matrix if row["executed"] == "False"]
    assert len(executed) == 89 and len(not_executed) == 28
    assert all(
        row["status"] == "PASS_HOST_REFERENCE" and row["passes"] == "True" for row in executed
    )
    assert all(
        row["status"] == "NOT_EXECUTED" and row["passes"] == "" and row["seed"] == ""
        for row in not_executed
    )
    matrix_csv = _read_csv(PROJECT_ROOT / DATA / "p9_scenario_matrix.csv")
    assert len(matrix_csv) == 117
    trace = results["traceability"]
    assert len(trace) == 16
    assert [row["artifact_id"] for row in trace] == [
        f"P9-ART-{index:02d}" for index in range(1, 17)
    ]
    assert all((PROJECT_ROOT / row["path"]).is_file() for row in trace)
    assert all(
        row["requirements"] and row["software_requirements"] and row["safety_requirements"]
        for row in trace
    )
    assert all(row["status"] in {"HOST_REFERENCE_ONLY", "PASS_HOST_REFERENCE"} for row in trace)


def test_boundary_scan_forbidden_and_single_gate_caller() -> None:
    boundary = _load_json(PROJECT_ROOT / DATA / "p9_boundary_scan.json")
    assert boundary["passes"] is True
    assert boundary["release_authority"] == "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
    assert boundary["bench_or_field_evidence"] == "NONE"
    assert len(boundary["checks"]) == 8
    assert [check["check_id"] for check in boundary["checks"]] == [
        f"BA-{index:02d}" for index in range(1, 9)
    ]
    assert all(check["passes"] is True for check in boundary["checks"])
    assert boundary["single_placement_gate_callers"] == [
        "05-embedded-control-and-avionics/firmware/src/payload_gate.c"
    ]
    assert boundary["firmware_call_site_count"] == 9
    assert boundary["firmware_files_scanned"] == 40
    assert boundary["forbidden_identifier_hits"] == 0
    assert boundary["forbidden_hits"] == []
    assert boundary["scanned_file_count"] == len(boundary["scanned_files"])
    assert boundary["host_executed_cards"] == 28
    assert boundary["physical_cards_not_executed"] == 28
    assert boundary["p9_python_only"] is True
    assert boundary["p8_release_authority"] == "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"


def test_provenance_hashes_and_no_timestamp_or_self_hash() -> None:
    prov = _load_json(PROJECT_ROOT / DATA / "p9_provenance.json")
    params = _params()
    hashes = prov["hashes"]
    assert (
        hashes["parameters"]["sha256"]
        == hashlib.sha256((PROJECT_ROOT / DATA / "p9_parameters.json").read_bytes()).hexdigest()
    )
    assert (
        hashes["analysis_script"]["sha256"]
        == hashlib.sha256(
            (PROJECT_ROOT / P9 / "analysis/run_p9_analysis.py").read_bytes()
        ).hexdigest()
    )
    assert len(hashes["inputs"]) == 15 and len(hashes["outputs"]) == 15
    input_paths = [entry["path"] for entry in hashes["inputs"]]
    output_paths = [entry["path"] for entry in hashes["outputs"]]
    assert f"{P9}/data/p9_provenance.json" not in output_paths
    assert f"{P9}/data/p9_provenance.json" not in input_paths
    for entry in hashes["inputs"] + hashes["outputs"]:
        path = PROJECT_ROOT / entry["path"]
        assert path.is_file()
        assert entry["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert prov["seeds"] == params["seeds"]
    assert prov["monte_carlo_seeding"]["category_seeds"] == [
        91000,
        92000,
        93000,
        94000,
        95000,
        96000,
        97000,
        98000,
    ]
    assert "No timestamps" in prov["determinism"]
    serialized = json.dumps(
        {key: prov[key] for key in ("hashes", "seeds", "algorithms", "boundary")}, sort_keys=True
    ).lower()
    assert "python_version" not in serialized
    assert "platform" not in serialized
    assert "hostname" not in serialized
    assert "git_commit" not in serialized
    assert prov["boundary"]["bench_or_field_evidence"] == "NONE"


def test_analysis_is_deterministic(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    generator = project / P9 / "analysis/run_p9_analysis.py"
    completed = subprocess.run(
        [sys.executable, str(generator)],
        cwd=project,
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    assert SUMMARY_LINE in completed.stdout
    for relative_dir in ("data", "plots", "procedures"):
        committed_root = PROJECT_ROOT / P9 / relative_dir
        generated_root = project / P9 / relative_dir
        committed = sorted(
            path.relative_to(committed_root) for path in committed_root.rglob("*") if path.is_file()
        )
        generated = sorted(
            path.relative_to(generated_root) for path in generated_root.rglob("*") if path.is_file()
        )
        assert committed == generated
        for relative in committed:
            assert (committed_root / relative).read_bytes() == (
                generated_root / relative
            ).read_bytes()


def test_plots_and_summary_documents_present() -> None:
    plot_labels = {
        "p9_test_card_status.svg": ["16 host-executed", "5 NOT_EXECUTED", "Total cards 56"],
        "p9_monte_carlo_rates.svg": [
            "2,000 trials",
            "250/250 (100.0 %)",
            "Mission complete 1353/2000 (67.7 %)",
        ],
        "p9_requirement_coverage.svg": ["92/92", "85/92", "0/92", "92/92 OPEN; 0 closed"],
    }
    for name, labels in plot_labels.items():
        text = (PROJECT_ROOT / PLOTS / name).read_text(encoding="utf-8")
        assert "<svg" in text and text.rstrip().endswith("</svg>")
        for label in labels:
            assert label in text
    docs = {
        P9 / "README.md": [
            "PASS_HOST_REFERENCE",
            "HOST_REFERENCE_ONLY_NOT_BENCH_VERIFIED",
            "bench_or_field_evidence=NONE",
        ],
        P9 / "simulation/p9_simulation_report.md": [
            "NOT_EXECUTED",
            "not a physics",
            "bench_or_field_evidence=NONE",
        ],
        P9 / "verification/p9_verification_report.md": [
            "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE",
            "open",
            "no bench",
        ],
        Path("12-results-and-evidence/p9/p9_verification_summary.md"): [
            "P9 test inventory (18 tests)",
            "NOT_EXECUTED",
            "PASS_HOST_REFERENCE",
        ],
    }
    for relative, phrases in docs.items():
        lowered = (PROJECT_ROOT / relative).read_text(encoding="utf-8").lower()
        for phrase in phrases:
            assert phrase.lower() in lowered, f"{relative} missing {phrase}"


def test_tampered_digital_twin_energy_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    results_path = project / DATA / "p9_analysis_results.json"
    results = _load_json(results_path)
    results["digital_twin"]["scenarios"]["DT1_nominal_8_site_mission"]["energy_used_wh"] = 2.2
    _save_json(results_path, results)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "digital twin" in completed.stderr
    assert "deterministic regeneration mismatch" in completed.stderr


def test_tampered_monte_carlo_trial_outcome_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    trials_path = project / DATA / "p9_monte_carlo_trials.csv"
    rows = _read_csv(trials_path)
    rows[0]["passes"] = "False"
    rows[0]["outcome"] = "ENERGY_INFEASIBLE"
    _rewrite_csv(trials_path, rows)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "Monte Carlo" in completed.stderr or "MC trial" in completed.stderr
    assert "deterministic regeneration mismatch" in completed.stderr


def test_tampered_coverage_and_physical_card_status_are_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    coverage_path = project / DATA / "p9_requirement_coverage.csv"
    rows = _read_csv(coverage_path)
    rows[0]["verification_closure"] = "CLOSED"
    _rewrite_csv(coverage_path, rows)
    catalog_path = project / DATA / "p9_test_card_catalog.json"
    catalog = _load_json(catalog_path)
    for card in catalog["cards"]:
        if card["card_id"] == "HIL-01":
            card["status"] = "EXECUTED_HOST_REFERENCE"
    _save_json(catalog_path, catalog)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "coverage" in completed.stderr
    assert "test cards" in completed.stderr or "procedures" in completed.stderr
    assert "deterministic regeneration failed" in completed.stderr


def test_tampered_matrix_and_traceability_are_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    matrix_path = project / DATA / "p9_scenario_matrix.csv"
    matrix_rows = _read_csv(matrix_path)
    for row in matrix_rows:
        if row["row_type"] == "PHYSICAL_TEST":
            row["passes"] = "True"
            break
    _rewrite_csv(matrix_path, matrix_rows)
    trace_path = project / DATA / "p9_traceability.csv"
    trace_rows = _read_csv(trace_path)
    trace_rows[0]["path"] = "09-verification-and-validation/data/missing_file.json"
    _rewrite_csv(trace_path, trace_rows)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "scenario_matrix" in completed.stderr or "p9_scenario_matrix.csv" in completed.stderr
    assert "traceability" in completed.stderr
    assert "deterministic regeneration mismatch" in completed.stderr


def test_tampered_parameters_safety_authority_and_doc_phrase_are_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    params_path = project / DATA / "p9_parameters.json"
    params = _load_json(params_path)
    params["safety"]["no_second_release_path"] = False
    params["boundary"]["release_authority"] = "DIRECT_RELEASE"
    _save_json(params_path, params)
    readme = project / P9 / "README.md"
    text = readme.read_text(encoding="utf-8")
    assert "bench_or_field_evidence=NONE" in text
    readme.write_text(
        text.replace("bench_or_field_evidence=NONE", "bench_or_field_evidence=PENDING"),
        encoding="utf-8",
    )
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "safety flags" in completed.stderr or "boundary block" in completed.stderr
    assert "missing required phrase 'bench_or_field_evidence=none'" in completed.stderr


def test_forbidden_doc_token_and_executed_physical_card_are_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    token = "".join(("land", "mine"))
    readme = project / P9 / "README.md"
    readme.write_text(
        readme.read_text(encoding="utf-8") + f"\nBacktick probe: `{token}_placement`.\n",
        encoding="utf-8",
    )
    cards_path = project / DATA / "p9_test_cards.csv"
    rows = _read_csv(cards_path)
    for row in rows:
        if row["card_id"] == "HIL-01":
            row["result"] = "EXECUTED"
            row["executed_date"] = "2026-12-19"
            row["facility"] = "UNVERIFIED"
            break
    _rewrite_csv(cards_path, rows)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "forbidden identifier token" in completed.stderr
    assert "physical card HIL-01 has execution record fields populated" in completed.stderr
    assert "deterministic regeneration" in completed.stderr
