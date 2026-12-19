"""Safety, security, compliance and release baseline checks for P10."""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "11-configuration-and-toolchain" / "scripts" / "validate_safety.py"
P10 = Path("10-safety-security-and-compliance")
DATA = P10 / "data"
PLOTS = P10 / "plots"
SUMMARY_PATH = Path("12-results-and-evidence/p10/p10_assurance_summary.md")
SUMMARY_LINE = (
    "P10 analysis: fmea=23 fmea_residual_high=8 fta_trees=2 fta_cut_sets=12 fta_min_order=2 "
    "stride=18 stride_residual_high=5 safety_reqs=23 compliance=34 gaps=33 tailored_out=1 "
    "checklist=18:3/6/5/4 blocking=9 escalations=13 artifacts=244 boundary_checks=10/10 "
    "hits=0 overall=PASS_HOST_REFERENCE"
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
    return _load_json(PROJECT_ROOT / DATA / "p10_analysis_results.json")


def _params() -> dict[str, Any]:
    return _load_json(PROJECT_ROOT / DATA / "p10_parameters.json")


def _catalog() -> dict[str, Any]:
    return _load_json(PROJECT_ROOT / DATA / "p10_assessment_catalog.json")


def _eval_gate(node: dict[str, Any], values: dict[str, bool]) -> bool:
    if "event" in node:
        return values[str(node["event"])]
    child_values = [_eval_gate(child, values) for child in node.get("children", [])]
    if node["gate_type"] == "AND":
        return all(child_values)
    if node["gate_type"] == "OR":
        return any(child_values)
    raise AssertionError(f"unexpected gate type {node['gate_type']!r}")


def _close(left: float, right: float, rel: float = 1e-12, abs_tol: float = 1e-18) -> bool:
    return math.isclose(left, right, rel_tol=rel, abs_tol=abs_tol)


def test_safety_validation_passes() -> None:
    completed = _run_validator(PROJECT_ROOT)
    assert completed.returncode == 0, completed.stderr
    assert "Safety, security and compliance validation passed." in completed.stdout


def test_fmea_recomputation_and_bands() -> None:
    results = _results()
    params = _params()
    fmea = results["fmea"]
    summary = fmea["summary"]
    rows = fmea["rows"]
    assert len(rows) == 23
    assert summary["mode_count"] == 23
    assert summary["all_23_saf_covered"] is True
    assert summary["initial_critical"] == 4
    assert summary["initial_high"] == 16
    assert summary["initial_high_or_critical"] == 20
    assert summary["residual_critical"] == 0
    assert summary["residual_high"] == 8
    assert summary["residual_high_or_critical"] == 8
    assert summary["escalated"] == 8
    assert summary["max_initial_rpn"] == 252
    assert summary["max_residual_rpn"] == 189
    assert summary["mean_initial_rpn"] == 151.783
    assert summary["mean_residual_rpn"] == 79.391
    assert summary["total_rpn_reduction"] == 1665
    scoring = params["scoring"]["fmea"]

    def band(rpn: int) -> str:
        if rpn >= scoring["critical_min"]:
            return "CRITICAL"
        if rpn >= scoring["high_min"]:
            return "HIGH"
        if rpn >= scoring["medium_min"]:
            return "MEDIUM"
        return "LOW"

    for row in rows:
        initial = row["severity"] * row["occurrence"] * row["detection"]
        residual = row["residual_severity"] * row["residual_occurrence"] * row["residual_detection"]
        assert row["initial_rpn"] == initial
        assert row["residual_rpn"] == residual
        assert row["initial_risk_band"] == band(initial)
        assert row["residual_risk_band"] == band(residual)
        assert row["risk_reduction"] == initial - residual
        assert row["escalation_required"] == (
            "true" if band(residual) in {"HIGH", "CRITICAL"} else "false"
        )
        assert all(
            1 <= row[key] <= 10
            for key in (
                "severity",
                "occurrence",
                "detection",
                "residual_severity",
                "residual_occurrence",
                "residual_detection",
            )
        )
    by_id = {row["fm_id"]: row for row in rows}
    assert (by_id["FM-01"]["initial_rpn"], by_id["FM-01"]["residual_rpn"]) == (120, 100)
    assert (by_id["FM-22"]["initial_rpn"], by_id["FM-22"]["residual_rpn"]) == (252, 189)
    assert by_id["FM-22"]["residual_risk_band"] == "HIGH"
    csv_rows = _read_csv(PROJECT_ROOT / DATA / "p10_fmea.csv")
    assert len(csv_rows) == 23
    assert [row["fm_id"] for row in csv_rows] == [row["fm_id"] for row in rows]


def test_fta_truth_table_cut_sets_and_importance() -> None:
    results = _results()
    catalog = _catalog()
    fta = results["fta"]
    summary = fta["summary"]
    assert summary["tree_count"] == 2
    assert summary["basic_event_count"] == 13
    assert summary["cut_set_count"] == 12
    assert summary["importance_rows"] == 13
    assert summary["min_cut_set_order"] == 2
    assert summary["single_order_cut_sets"] == 0
    assert summary["trees_without_single_order_cut_set"] == 2
    tree_rows = {row["tree_id"]: row for row in fta["trees"]}
    assert set(tree_rows) == {"TOP_UNINTENDED_RELEASE", "TOP_LOSS_OF_SAFE_STOP"}
    assert _close(
        tree_rows["TOP_UNINTENDED_RELEASE"]["top_probability_per_hour"], 3.8976795074270404e-11
    )
    assert _close(
        tree_rows["TOP_LOSS_OF_SAFE_STOP"]["top_probability_per_hour"], 6.04089381700036e-08
    )
    assert tree_rows["TOP_UNINTENDED_RELEASE"]["cut_set_count"] == 8
    assert tree_rows["TOP_LOSS_OF_SAFE_STOP"]["cut_set_count"] == 4
    cut_rows = fta["cut_sets"]
    assert len(cut_rows) == 12
    assert all(row["probability_is_illustrative"] == "true" for row in cut_rows)
    assert all(row["order"] >= 2 for row in cut_rows)
    # Independently enumerate the truth table and verify exact probability and minimal cut sets.
    for tree in catalog["fta_trees"]:
        events = tree["basic_events"]
        ids = [event["event_id"] for event in events]
        probs = [float(event["probability_per_hour"]) for event in events]
        count = len(events)
        total = 0.0
        true_sets: list[frozenset[int]] = []
        for mask in range(1 << count):
            values = {ids[i]: bool(mask & (1 << i)) for i in range(count)}
            if not _eval_gate(tree["tree"], values):
                continue
            weight = 1.0
            for i in range(count):
                weight *= probs[i] if (mask & (1 << i)) else (1.0 - probs[i])
            total += weight
            true_sets.append(frozenset(i for i in range(count) if mask & (1 << i)))
        assert _close(total, tree_rows[tree["tree_id"]]["top_probability_per_hour"])
        unique_sets = sorted(set(true_sets), key=lambda item: (len(item), sorted(item)))
        minimal = [item for item in unique_sets if not any(other < item for other in unique_sets)]
        expected_cuts = [
            "; ".join(ids[index] for index in sorted(cut))
            for cut in sorted(minimal, key=lambda item: (len(item), sorted(item)))
        ]
        observed_cuts = [
            row["basic_events"] for row in cut_rows if row["tree_id"] == tree["tree_id"]
        ]
        assert observed_cuts == expected_cuts
        assert sum(1 for cut in minimal if len(cut) == 1) == 0
        tree_cut_sum = sum(
            row["cut_set_probability_per_hour"]
            for row in cut_rows
            if row["tree_id"] == tree["tree_id"]
        )
        assert tree_cut_sum >= total - 1e-18
        assert _close(tree_cut_sum, tree_rows[tree["tree_id"]]["cut_set_probability_sum_per_hour"])
    importance = fta["importance"]
    assert len(importance) == 13
    first_tree = [row for row in importance if row["tree_id"] == "TOP_UNINTENDED_RELEASE"]
    assert sorted(row["fv_rank"] for row in first_tree) == list(range(1, 8))
    assert sorted(row["birnbaum_rank"] for row in first_tree) == list(range(1, 8))
    assert _close(first_tree[0]["fussell_vesely_importance"], 0.9992006394564603)
    assert _close(first_tree[0]["birnbaum_importance"], 7.789127712434878e-07)
    assert _close(first_tree[0]["risk_reduction_per_hour"], 3.89456385621744e-11)
    assert len(_read_csv(PROJECT_ROOT / DATA / "p10_fta_cut_sets.csv")) == 12
    assert len(_read_csv(PROJECT_ROOT / DATA / "p10_fta_importance.csv")) == 13
    assert len(_read_csv(PROJECT_ROOT / DATA / "p10_fta_tree_summary.csv")) == 2


def test_stride_recomputation_and_categories() -> None:
    results = _results()
    params = _params()
    stride = results["threat_model"]
    summary = stride["summary"]
    rows = stride["rows"]
    assert len(rows) == 18
    assert summary["category_count"] == 6
    assert summary["each_category_three"] is True
    assert summary["category_counts"] == {
        "Denial of service": 3,
        "Elevation of privilege": 3,
        "Information disclosure": 3,
        "Repudiation": 3,
        "Spoofing": 3,
        "Tampering": 3,
    }
    assert summary["initial_critical"] == 1
    assert summary["initial_high"] == 12
    assert summary["initial_high_or_critical"] == 13
    assert summary["residual_critical"] == 0
    assert summary["residual_high"] == 5
    assert summary["residual_high_or_critical"] == 5
    assert summary["escalated"] == 5
    assert summary["external_validation_required"] == 18
    assert summary["max_initial_score"] == 20
    assert summary["max_residual_score"] == 15
    assert summary["total_score_reduction"] == 84
    scoring = params["scoring"]["stride"]

    def band(score: int) -> str:
        if score >= scoring["critical_min"]:
            return "CRITICAL"
        if score >= scoring["high_min"]:
            return "HIGH"
        if score >= scoring["medium_min"]:
            return "MEDIUM"
        return "LOW"

    for row in rows:
        initial = row["initial_likelihood"] * row["initial_impact"]
        residual = row["residual_likelihood"] * row["residual_impact"]
        assert row["initial_score"] == initial
        assert row["residual_score"] == residual
        assert row["initial_risk_band"] == band(initial)
        assert row["residual_risk_band"] == band(residual)
        assert row["risk_reduction"] == initial - residual
        assert row["escalation_required"] == (
            "true" if band(residual) in {"HIGH", "CRITICAL"} else "false"
        )
        assert row["external_validation_required"] == "true"
    csv_rows = _read_csv(PROJECT_ROOT / DATA / "p10_threat_model.csv")
    assert len(csv_rows) == 18
    assert [row["threat_id"] for row in csv_rows] == [row["threat_id"] for row in rows]


def test_safety_requirement_traceability() -> None:
    results = _results()
    safety = results["safety_requirements"]
    summary = safety["summary"]
    rows = safety["rows"]
    assert len(rows) == 23
    assert [row["saf_id"] for row in rows] == [f"SAF-{index:03d}" for index in range(1, 24)]
    assert summary["with_fmea_link"] == 23
    assert summary["with_fta_link"] == 12
    assert summary["with_stride_link"] == 10
    assert summary["with_p10_assurance_evidence"] == 23
    assert summary["with_p9_host_cards"] == 22
    assert summary["without_p9_host_cards"] == ["SAF-022"]
    assert summary["physical_status_not_executed"] == 23
    assert summary["verification_closure_open"] == 23
    assert summary["escalation_required"] == 9
    assert summary["escalated_saf_ids"] == [
        "SAF-001",
        "SAF-007",
        "SAF-009",
        "SAF-010",
        "SAF-012",
        "SAF-013",
        "SAF-014",
        "SAF-015",
        "SAF-022",
    ]
    assert len({row["saf_id"] for row in rows}) == 23
    assert all(row["fmea_ids"].startswith("FM-") and ";" not in row["fmea_ids"] for row in rows)
    assert all(row["physical_status"] == "NOT_EXECUTED" for row in rows)
    assert all(row["verification_closure"] == "OPEN" for row in rows)
    assert all("FMEA FM-" in row["p10_assurance_evidence"] for row in rows)
    by_id = {row["saf_id"]: row for row in rows}
    assert by_id["SAF-001"]["fta_tree_ids"] == "TOP_UNINTENDED_RELEASE"
    assert by_id["SAF-022"]["p9_host_cards"] == ""
    assert by_id["SAF-022"]["escalation_required"] == "true"
    csv_rows = _read_csv(PROJECT_ROOT / DATA / "p10_safety_requirements.csv")
    assert len(csv_rows) == 23
    assert [row["saf_id"] for row in csv_rows] == [row["saf_id"] for row in rows]


def test_compliance_roadmap_emc_and_external_gaps() -> None:
    results = _results()
    compliance = results["compliance"]
    summary = compliance["summary"]
    rows = compliance["rows"]
    gaps = compliance["gaps"]
    assert summary["item_count"] == 34
    assert len(rows) == 34
    assert summary["emc_rows"] == 13
    assert summary["catalog_items"] == 21
    assert summary["emc_planned_not_executed"] == 12
    assert summary["emc_tailored_out"] == 1
    assert summary["category_count"] == 10
    assert summary["external_gaps"] == 33
    assert summary["tailored_out"] == 1
    assert summary["blocking_gaps"] == 33
    assert summary["claim_count"] == 0
    assert summary["no_certification_or_compliance_claim"] is True
    assert summary["all_required_categories_present"] is True
    assert summary["all_gaps_not_executed"] is True
    assert summary["readiness_counts"] == {
        "EXTERNAL_ACTION_REQUIRED": 9,
        "INTERNAL_BASELINE_READY_NOT_CERTIFIED": 24,
        "TAILORED_OUT_DOCUMENTED": 1,
    }
    assert summary["execution_status_counts"] == {
        "NOT_APPLICABLE_TAILORED_OUT": 1,
        "NOT_EXECUTED": 33,
    }
    assert len(gaps) == 33
    assert all(row["execution_status"] == "NOT_EXECUTED" for row in gaps)
    assert all(row["blocking_for_operational_release"] == "true" for row in gaps)
    assert all(row["severity_for_release"] == "BLOCKING_FOR_OPERATIONAL_RELEASE" for row in gaps)
    assert all(row["certification_or_compliance_claim"] == "NONE" for row in rows)
    tailored = [row for row in rows if row["execution_status"] == "NOT_APPLICABLE_TAILORED_OUT"]
    assert len(tailored) == 1
    assert tailored[0]["item_id"] == "COMP-EMC-RS105"
    assert tailored[0]["project_readiness"] == "TAILORED_OUT_DOCUMENTED"
    emc_rows = [row for row in rows if row["category"] == "EMC_MIL_STD_461_STYLE"]
    assert len(emc_rows) == 13
    with (PROJECT_ROOT / "02-architecture/emc/emc_applicability_matrix.csv").open(
        encoding="utf-8", newline=""
    ) as handle:
        matrix = {row["method_id"]: row["status"] for row in csv.DictReader(handle)}
    assert len(matrix) == 13
    assert matrix["RS105"] == "NOT_APPLICABLE_TAILORED_OUT"
    assert sum(1 for status in matrix.values() if status == "PLANNED_NOT_EXECUTED") == 12
    assert (
        summary["emc_matrix_sha256"]
        == hashlib.sha256(
            (PROJECT_ROOT / "02-architecture/emc/emc_applicability_matrix.csv").read_bytes()
        ).hexdigest()
    )
    assert len(_read_csv(PROJECT_ROOT / DATA / "p10_compliance_roadmap.csv")) == 34
    assert len(_read_csv(PROJECT_ROOT / DATA / "p10_external_gaps.csv")) == 33


def test_release_checklist_counts_and_blocking() -> None:
    results = _results()
    checklist = results["release_checklist"]
    summary = checklist["summary"]
    rows = checklist["rows"]
    assert summary["item_count"] == 18
    assert len(rows) == 18
    assert summary["pass_host_reference"] == 3
    assert summary["pass_with_limitation"] == 6
    assert summary["external_action_required"] == 5
    assert summary["blocked_not_executed"] == 4
    assert summary["blocking_true"] == 9
    assert summary["blocking_false"] == 9
    assert summary["requires_external_evidence"] == 9
    assert summary["operational_release_authorized"] is False
    assert summary["release_approved"] is False
    assert summary["all_items_have_computed_result"] is True
    assert summary["all_items_have_limitation"] is True
    assert summary["all_items_have_evidence_ref"] is True
    assert summary["status_counts"] == {
        "PASS_HOST_REFERENCE": 3,
        "PASS_WITH_LIMITATION": 6,
        "EXTERNAL_ACTION_REQUIRED": 5,
        "BLOCKED_NOT_EXECUTED": 4,
    }
    by_rule = {row["rule"]: row for row in rows}
    assert by_rule["boundary_audit"]["status"] == "PASS_HOST_REFERENCE"
    assert by_rule["safety_requirements_traced"]["status"] == "PASS_HOST_REFERENCE"
    assert by_rule["residual_risk_escalated"]["status"] == "PASS_HOST_REFERENCE"
    for rule in (
        "fmea_complete",
        "fta_complete",
        "stride_complete",
        "compliance_roadmap_complete",
        "artifact_manifest_hashes",
        "provenance_and_determinism",
    ):
        assert by_rule[rule]["status"] == "PASS_WITH_LIMITATION"
    for rule in (
        "crypto_and_secure_boot_external",
        "battery_transport_safety",
        "radio_spectrum_privacy_legal",
        "machinery_functional_safety_standards",
        "operational_release_authorization",
    ):
        assert by_rule[rule]["status"] == "EXTERNAL_ACTION_REQUIRED"
        assert by_rule[rule]["blocking_for_operational_release"] == "true"
    for rule in (
        "target_build_and_hil",
        "physical_test_cards",
        "environmental_ip67_tests",
        "emc_tests",
    ):
        assert by_rule[rule]["status"] == "BLOCKED_NOT_EXECUTED"
        assert by_rule[rule]["blocking_for_operational_release"] == "true"
    blocking = [row for row in rows if row["blocking_for_operational_release"] == "true"]
    assert len(blocking) == 9
    assert {row["status"] for row in blocking} <= {
        "EXTERNAL_ACTION_REQUIRED",
        "BLOCKED_NOT_EXECUTED",
    }
    assert "12 other inputs" not in by_rule["provenance_and_determinism"]["computed_result"]
    assert "13 other inputs" in by_rule["provenance_and_determinism"]["computed_result"]
    csv_rows = _read_csv(PROJECT_ROOT / DATA / "p10_release_checklist.csv")
    assert len(csv_rows) == 18
    assert [row["item_id"] for row in csv_rows] == [row["item_id"] for row in rows]


def test_risk_escalation_completeness() -> None:
    results = _results()
    escalation = results["risk_escalation"]
    summary = escalation["summary"]
    rows = escalation["rows"]
    assert summary["total"] == 13
    assert len(rows) == 13
    assert summary["fmea"] == 8
    assert summary["stride"] == 5
    assert summary["residual_critical"] == 0
    assert summary["residual_high"] == 13
    assert summary["unique_risk_id_count"] == 14
    assert summary["unique_open_action_count"] == 11
    assert summary["all_have_risk_ids"] is True
    assert summary["all_have_open_actions"] is True
    assert summary["all_have_escalation_action"] is True
    assert summary["all_not_closed"] is True
    assert summary["disposition"] == "ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED"
    assert summary["unique_risk_ids"] == [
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
    assert summary["unique_open_actions"] == [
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
    assert "OA-21" in summary["unique_open_actions"]
    assert "OA-22" in summary["unique_open_actions"]
    assert all(row["residual_band"] == "HIGH" for row in rows)
    assert all(
        row["disposition"] == "ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED" for row in rows
    )
    assert all(row["risk_ids"] and row["open_actions"] and row["escalation_action"] for row in rows)
    assert [row["escalation_id"] for row in rows] == [f"ESC-{index:02d}" for index in range(1, 14)]
    fmea_source = sorted(row["source_id"] for row in rows if row["source_type"] == "FMEA")
    stride_source = sorted(row["source_id"] for row in rows if row["source_type"] == "STRIDE")
    assert fmea_source == sorted(
        row["fm_id"] for row in results["fmea"]["rows"] if row["escalation_required"] == "true"
    )
    assert stride_source == sorted(
        row["threat_id"]
        for row in results["threat_model"]["rows"]
        if row["escalation_required"] == "true"
    )
    csv_rows = _read_csv(PROJECT_ROOT / DATA / "p10_risk_escalation.csv")
    assert len(csv_rows) == 13
    assert [row["escalation_id"] for row in csv_rows] == [row["escalation_id"] for row in rows]


def test_artifact_index_and_manifest_hashes() -> None:
    results = _results()
    manifest = _load_json(PROJECT_ROOT / P10 / "release/p10_release_manifest.json")
    index_path = PROJECT_ROOT / DATA / "p10_artifact_index.csv"
    index_rows = _read_csv(index_path)
    assert len(index_rows) == 244
    assert manifest["phase"] == "P10"
    assert manifest["status"] == "HOST_REFERENCE_ASSURANCE_ONLY_NOT_BENCH_CERTIFIED"
    assert manifest["disposition"] == "REFERENCE_BASELINE_COMPLETE_WITH_EXTERNAL_GAPS"
    assert manifest["overall"] == "PASS_HOST_REFERENCE"
    assert manifest["claim_status"] == "NO_CERTIFICATION_OR_COMPLIANCE_CLAIM"
    assert manifest["release_authority"] == "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
    assert manifest["flags"] == {
        "operational_release_authorized": False,
        "release_approved": False,
        "certification_claimed": False,
        "compliance_claimed": False,
        "external_evidence": "NONE",
        "physical_execution": "NOT_EXECUTED",
    }
    total_bytes = 0
    lines: list[str] = []
    phase_lines: dict[str, list[str]] = {}
    for row in index_rows:
        path = PROJECT_ROOT / row["path"]
        assert path.is_file(), row["path"]
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        assert digest == row["sha256"]
        assert len(data) == int(row["size_bytes"])
        assert path.suffix.lower() == row["extension"]
        total_bytes += len(data)
        line = f"{digest}  {row['path']}\n"
        lines.append(line)
        phase_lines.setdefault(row["phase"], []).append(line)
    assert total_bytes == 3997764
    digest_all = hashlib.sha256("".join(lines).encode("utf-8")).hexdigest()
    assert results["summary"]["artifact_index_entries"] == 244
    assert results["summary"]["artifact_index_total_bytes"] == total_bytes
    assert results["summary"]["artifact_index_digest_sha256"] == digest_all
    artifact_meta = manifest["artifact_index"]
    assert artifact_meta["sha256"] == hashlib.sha256(index_path.read_bytes()).hexdigest()
    assert artifact_meta["entry_count"] == 244
    assert artifact_meta["total_bytes"] == total_bytes
    assert artifact_meta["hash_algorithm"] == "SHA-256"
    assert artifact_meta["index_digest_sha256"] == digest_all
    assert len(artifact_meta["phase_digests"]) == 10
    for phase_entry in artifact_meta["phase_digests"]:
        phase = phase_entry["phase"]
        assert phase in phase_lines
        assert len(phase_lines[phase]) == phase_entry["entries"]
        phase_digest = hashlib.sha256("".join(phase_lines[phase]).encode("utf-8")).hexdigest()
        assert phase_digest == phase_entry["digest_sha256"]
    manifest_path = PROJECT_ROOT / P10 / "release/p10_release_manifest.json"
    assert (
        manifest["artifact_index"]["path"]
        == "10-safety-security-and-compliance/data/p10_artifact_index.csv"
    )
    assert (
        results["release_manifest"]["sha256"]
        == hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    )
    assert results["release_manifest"]["summary"] == manifest["summary"]
    assert results["release_manifest"]["flags"] == manifest["flags"]
    assert len(manifest["referenced_baselines"]) == 6
    for entry in manifest["referenced_baselines"]:
        target = PROJECT_ROOT / entry["path"]
        assert target.is_file()
        assert entry["sha256"] == hashlib.sha256(target.read_bytes()).hexdigest()


def test_provenance_hash_chain() -> None:
    results = _results()
    provenance = _load_json(PROJECT_ROOT / DATA / "p10_provenance.json")
    hashes = provenance["hashes"]
    assert provenance["phase"] == "P10"
    assert provenance["revision"] == "P10-RevA"
    assert len(hashes["inputs"]) == 13
    assert len(hashes["outputs"]) == 24
    params_path = PROJECT_ROOT / DATA / "p10_parameters.json"
    catalog_path = PROJECT_ROOT / DATA / "p10_assessment_catalog.json"
    script_path = PROJECT_ROOT / P10 / "analysis/run_p10_analysis.py"
    assert (
        hashes["parameters"]["path"] == "10-safety-security-and-compliance/data/p10_parameters.json"
    )
    assert hashes["parameters"]["sha256"] == hashlib.sha256(params_path.read_bytes()).hexdigest()
    assert hashes["catalog"]["sha256"] == hashlib.sha256(catalog_path.read_bytes()).hexdigest()
    assert (
        hashes["analysis_script"]["sha256"] == hashlib.sha256(script_path.read_bytes()).hexdigest()
    )
    for entry in hashes["inputs"] + hashes["outputs"]:
        target = PROJECT_ROOT / entry["path"]
        assert target.is_file(), entry["path"]
        assert entry["sha256"] == hashlib.sha256(target.read_bytes()).hexdigest()
    assert "10-safety-security-and-compliance/data/p10_provenance.json" not in [
        entry["path"] for entry in hashes["inputs"] + hashes["outputs"]
    ]
    algorithm_text = json.dumps(provenance["algorithms"]).lower()
    for banned in ("python_version", "hostname", "git_commit", "platform"):
        assert banned not in algorithm_text
    assert "No timestamps" in provenance["determinism"]
    assert provenance["boundary"] == {
        "release_authority": "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE",
        "claim_status": "NO_CERTIFICATION_OR_COMPLIANCE_CLAIM",
        "operational_release_authorized": False,
        "release_approved": False,
        "physical_execution": "NOT_EXECUTED",
        "external_evidence": "NONE",
        "bench_or_field_evidence": "NONE",
    }
    assert results["input_hashes"] == {
        **{entry["path"]: entry["sha256"] for entry in hashes["inputs"]},
        "10-safety-security-and-compliance/data/p10_parameters.json": hashes["parameters"][
            "sha256"
        ],
        "10-safety-security-and-compliance/data/p10_assessment_catalog.json": hashes["catalog"][
            "sha256"
        ],
        "10-safety-security-and-compliance/analysis/run_p10_analysis.py": hashes["analysis_script"][
            "sha256"
        ],
    }


def test_boundary_scan_checks() -> None:
    boundary = _load_json(PROJECT_ROOT / DATA / "p10_boundary_scan.json")
    assert boundary["passes"] is True
    assert boundary["schema_version"] == "1.0"
    assert boundary["phase"] == "P10"
    assert boundary["status"] == "HOST_REFERENCE_ASSURANCE_ONLY_NOT_BENCH_CERTIFIED"
    assert boundary["release_authority"] == "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
    assert boundary["claim_status"] == "NO_CERTIFICATION_OR_COMPLIANCE_CLAIM"
    assert boundary["bench_or_field_evidence"] == "NONE"
    checks = boundary["checks"]
    assert len(checks) == 10
    assert [check["check_id"] for check in checks] == [f"BA-{index:02d}" for index in range(1, 11)]
    assert all(check["passes"] is True for check in checks)
    assert all(check["name"] and check["detail"] for check in checks)
    assert boundary["single_placement_gate_callers"] == [
        "05-embedded-control-and-avionics/firmware/src/payload_gate.c"
    ]
    assert boundary["expected_callers"] == [
        "05-embedded-control-and-avionics/firmware/src/payload_gate.c"
    ]
    assert boundary["firmware_call_site_count"] == 9
    assert len(boundary["firmware_call_sites"]) == 9
    assert boundary["firmware_files_scanned"] == 40
    assert boundary["forbidden_identifier_hits"] == 0
    assert boundary["forbidden_hits"] == []
    assert boundary["scanned_file_count"] == len(boundary["scanned_files"]) == 25
    assert "README.md" in boundary["scanned_files"]
    assert "data/p10_analysis_results.json" in boundary["scanned_files"]
    assert boundary["host_executed_cards"] == 28
    assert boundary["physical_cards_not_executed"] == 28
    assert boundary["p10_python_only"] is True
    assert boundary["p8_boundary_pass"] is True
    assert boundary["p9_boundary_pass"] is True
    assert boundary["p6_release_authority"] == "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
    assert boundary["p7_release_authority"] == "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
    assert boundary["p8_release_authority"] == "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
    assert boundary["p9_release_authority"] == "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
    results = _results()
    assert results["summary"]["boundary_checks_passed"] == 10
    assert results["summary"]["boundary_checks_total"] == 10
    assert results["summary"]["forbidden_identifier_hits"] == 0
    assert results["summary"]["physical_cards_not_executed"] == 28
    assert results["boundary_scan"]["checks_passed"] == 10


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
    spec = importlib.util.spec_from_file_location("validate_safety", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for token in tokens:
        assert module.FORBIDDEN_IDENTIFIER_RE.search(f"{token}_placement")
        assert module.FORBIDDEN_IDENTIFIER_RE.search(f"PREFIX_{token.upper()}")
        assert module._forbidden_hits(f"`{token}_placeholder`")
    # Plain prose exclusion sentences and normal words must remain allowed.
    prose = (
        "The product contains no prohibited payload and no hidden placement; "
        "this sentence is an exclusion statement only."
    )
    assert not module.FORBIDDEN_IDENTIFIER_RE.search(prose)
    assert module._forbidden_hits(prose) == []


def test_tampered_fmea_score_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    results_path = project / DATA / "p10_analysis_results.json"
    results = _load_json(results_path)
    results["fmea"]["rows"][0]["residual_rpn"] = 999
    _save_json(results_path, results)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "fmea" in completed.stderr.lower()
    assert "deterministic regeneration mismatch" in completed.stderr


def test_tampered_checklist_status_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    checklist_path = project / DATA / "p10_release_checklist.csv"
    rows = _read_csv(checklist_path)
    target = next(row for row in rows if row["rule"] == "target_build_and_hil")
    assert target["status"] == "BLOCKED_NOT_EXECUTED"
    target["status"] = "PASS_HOST_REFERENCE"
    _rewrite_csv(checklist_path, rows)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "release checklist" in completed.stderr
    assert "target_build_and_hil" in completed.stderr or "REL-07" in completed.stderr
    assert "deterministic regeneration mismatch" in completed.stderr


def test_tampered_fta_probability_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    results_path = project / DATA / "p10_analysis_results.json"
    results = _load_json(results_path)
    results["fta"]["cut_sets"][0]["cut_set_probability_per_hour"] *= 2.0
    results["fta"]["trees"][0]["top_probability_per_hour"] *= 2.0
    _save_json(results_path, results)
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "fta" in completed.stderr.lower()
    assert "deterministic regeneration mismatch" in completed.stderr


def test_regeneration_mismatch_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    plot = project / PLOTS / "p10_fmea_rpn.svg"
    text = plot.read_text(encoding="utf-8")
    assert text.rstrip().endswith("</svg>")
    plot.write_text(text.replace("</svg>", "<!-- drift -->\n</svg>"), encoding="utf-8")
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "deterministic regeneration mismatch" in completed.stderr
    assert "p10_fmea_rpn.svg" in completed.stderr


def test_missing_required_phrase_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    readme = project / P10 / "README.md"
    text = readme.read_text(encoding="utf-8")
    assert "bench_or_field_evidence=NONE" in text
    readme.write_text(
        text.replace("bench_or_field_evidence=NONE", "bench_or_field_evidence=PENDING"),
        encoding="utf-8",
    )
    completed = _run_validator(project)
    assert completed.returncode == 1
    assert "missing required phrase 'bench_or_field_evidence=none'" in completed.stderr
