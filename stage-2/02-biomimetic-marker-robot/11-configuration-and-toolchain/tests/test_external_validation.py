"""External-validation readiness checks for P12."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = (
    PROJECT_ROOT / "11-configuration-and-toolchain" / "scripts" / "validate_external_validation.py"
)
P12 = Path("14-external-validation-readiness")
DATA = P12 / "data"
RELEASE = P12 / "release"
SUMMARY_PATH = Path("12-results-and-evidence/p12/p12_external_validation_summary.md")
SUMMARY_LINE = (
    "P12 analysis: campaigns=28 executed=0 toolchain=12 security=11 threats_covered=18 "
    "regulatory=16 gaps=33 gates=10 boundary_checks=14/14 hits=0 "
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


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def _params() -> dict[str, Any]:
    return _load_json(PROJECT_ROOT / DATA / "p12_parameters.json")


def _catalog() -> dict[str, Any]:
    return _load_json(PROJECT_ROOT / DATA / "p12_action_catalog.json")


def _results() -> dict[str, Any]:
    return _load_json(PROJECT_ROOT / DATA / "p12_analysis_results.json")


def _split(value: str) -> list[str]:
    return [token.strip() for token in value.split(";") if token.strip()]


def test_external_validation_validation_passes() -> None:
    completed = _run_validator(PROJECT_ROOT)
    assert completed.returncode == 0, completed.stderr
    assert "External-validation readiness validation passed." in completed.stdout


def test_campaign_catalog_coverage_and_no_execution() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p12_campaign_plan.csv")
    p9 = _read_csv(PROJECT_ROOT / "09-verification-and-validation/data/p9_test_cards.csv")
    physical = {row["card_id"] for row in p9 if row["status"] == "NOT_EXECUTED"}
    assert len(rows) == 28
    assert {row["card_id"] for row in rows} == physical
    assert len({row["campaign_id"] for row in rows}) == 28
    assert Counter(row["category"] for row in rows) == {
        "HIL": 5,
        "BENCH": 8,
        "ENVIRONMENTAL": 4,
        "EMC": 3,
        "DROP": 2,
        "FIELD": 6,
    }
    assert all(row["status"] == "PLANNED_NOT_EXECUTED" for row in rows)
    assert all(row["readiness"] == "EXECUTION_BLOCKED_EXTERNAL" for row in rows)
    assert all(row["execution_claim"] == "false" for row in rows)


def test_campaign_metadata_matches_p9_and_catalog() -> None:
    rows = {row["card_id"]: row for row in _read_csv(PROJECT_ROOT / DATA / "p12_campaign_plan.csv")}
    p9 = {
        row["card_id"]: row
        for row in _read_csv(PROJECT_ROOT / "09-verification-and-validation/data/p9_test_cards.csv")
        if row["status"] == "NOT_EXECUTED"
    }
    catalog = _catalog()["campaigns"]
    assert set(rows) == set(p9) == set(catalog)
    for card_id, row in rows.items():
        assert row["entry_criteria"] == p9[card_id]["preconditions"]
        assert row["exit_criteria"] == p9[card_id]["pass_criteria"]
        assert row["abort_criteria"] == p9[card_id]["abort_criteria"]
        assert row["objective"] == catalog[card_id]["objective"]
        for key in (
            "facility",
            "article",
            "instrumentation",
            "personnel",
            "approvals",
            "data_package",
            "dependencies",
            "local_evidence",
            "risk_ids",
            "linked_gap_ids",
            "linked_toolchain_ids",
        ):
            assert row[key].strip(), (card_id, key)


def test_toolchain_plan_is_complete_and_planned() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p12_toolchain_plan.csv")
    assert [row["item_id"] for row in rows] == [f"TC-{i:02d}" for i in range(1, 13)]
    assert all(row["status"] == "PLANNED_EXTERNAL_NOT_EXECUTED" for row in rows)
    assert all(row["execution_claim"] == "false" for row in rows)
    gaps = {
        row["gap_id"]
        for row in _read_csv(
            PROJECT_ROOT / "10-safety-security-and-compliance/data/p10_external_gaps.csv"
        )
    }
    for row in rows:
        assert set(_split(row["linked_gap_ids"])) <= gaps


def test_security_roadmap_covers_all_threats() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p12_security_roadmap.csv")
    threats = _read_csv(
        PROJECT_ROOT / "10-safety-security-and-compliance/data/p10_threat_model.csv"
    )
    known = {row["threat_id"] for row in threats}
    residual_high = {
        row["threat_id"] for row in threats if row["residual_risk_band"] in {"HIGH", "CRITICAL"}
    }
    external = {
        row["threat_id"] for row in threats if row["external_validation_required"].lower() == "true"
    }
    covered = {threat for row in rows for threat in _split(row["threat_ids"])}
    assert len(rows) == 11
    assert covered == known
    assert residual_high <= covered
    assert external <= covered
    assert residual_high == set(_params()["security_policy"]["residual_high_threat_ids"])
    assert all(row["execution_claim"] == "false" for row in rows)


def test_regulatory_tracker_covers_all_gaps_once() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p12_regulatory_actions.csv")
    gaps = {
        row["gap_id"]
        for row in _read_csv(
            PROJECT_ROOT / "10-safety-security-and-compliance/data/p10_external_gaps.csv"
        )
    }
    covered = [gap for row in rows for gap in _split(row["source_gap_ids"])]
    assert len(rows) == 16
    assert Counter(row["action_type"] for row in rows) == {
        "P10_EXTERNAL_GAP": 10,
        "PROGRAMME_ACTION": 6,
    }
    assert set(covered) == gaps
    assert all(count == 1 for count in Counter(covered).values())
    assert any(row["action_id"] == "EXA-11" for row in rows)
    assert all(row["execution_claim"] == "false" for row in rows)


def test_readiness_gates_and_evaluation() -> None:
    gates = _read_csv(PROJECT_ROOT / DATA / "p12_readiness_gates.csv")
    evaluation = _load_json(PROJECT_ROOT / DATA / "p12_readiness_evaluation.json")
    assert [row["gate_id"] for row in gates] == [f"P12-G{i}" for i in range(1, 11)]
    assert Counter(row["status"] for row in gates) == {
        "PASS_REFERENCE": 3,
        "PLANNING_COMPLETE_EXECUTION_BLOCKED": 5,
        "BLOCKED_EXTERNAL": 2,
    }
    assert evaluation["checks_total"] == 22
    assert evaluation["checks_passed"] == 22
    assert evaluation["all_passed"] is True
    assert evaluation["external_validation_executed"] is False
    assert evaluation["operational_release_authorized"] is False
    assert evaluation["certification_claimed"] is False
    assert evaluation["compliance_claimed"] is False


def test_boundary_scan_passes() -> None:
    boundary = _load_json(PROJECT_ROOT / DATA / "p12_boundary_scan.json")
    assert boundary["passes"] is True
    assert boundary["forbidden_identifier_hits"] == 0
    assert boundary["firmware_forbidden_identifier_hits"] == 0
    assert boundary["single_placement_gate_callers"] == [
        "05-embedded-control-and-avionics/firmware/src/payload_gate.c"
    ]
    assert boundary["firmware_call_site_count"] == 9
    assert boundary["p12_direct_energy_calls"] == 0
    assert boundary["physical_cards_not_executed"] == 28
    assert boundary["host_executed_cards"] == 28
    assert boundary["bench_or_field_evidence"] == "NONE"
    assert len(boundary["checks"]) == 14
    assert all(check["passes"] for check in boundary["checks"])


def test_boundary_regex_flags_identifier_and_ignores_prose() -> None:
    fragments = (
        ("wea", "pon"),
        ("effec", "tor"),
        ("target", "ing"),
    )
    pattern = re.compile(
        r"(?:^|[._-])(" + "|".join("".join(parts) for parts in fragments) + r")(?:[._-]|$)",
        re.IGNORECASE,
    )
    synthetic = "_".join(["sensor", "wea" + "pon"]) + "_driver"
    assert pattern.search(synthetic)
    prose = "The product is not a " + "wea" + "pon" + " system and has no excluded function."
    assert not pattern.search(prose)


def test_boundary_synthetic_violation_is_rejected(tmp_path: Path) -> None:
    project = _copy_project(tmp_path)
    generator = project / P12 / "analysis/run_p12_analysis.py"
    token = "wea" + "pon" + "_interface"
    generator.write_text(
        generator.read_text(encoding="utf-8") + f"\n# synthetic {token}\n",
        encoding="utf-8",
    )
    completed = _run_validator(project)
    assert completed.returncode != 0


def test_artifact_index_and_manifest() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p12_artifact_index.csv")
    results = _results()
    manifest = _load_json(PROJECT_ROOT / RELEASE / "p12_release_manifest.json")
    assert rows
    assert rows == sorted(rows, key=lambda row: row["path"])
    assert len(rows) == results["artifact_index"]["entries"]
    assert sum(int(row["bytes"]) for row in rows) == results["artifact_index"]["total_bytes"]
    digest_source = "\n".join(f"{row['path']}|{row['sha256']}|{row['bytes']}" for row in rows)
    digest = hashlib.sha256(digest_source.encode("utf-8")).hexdigest()
    assert digest == results["artifact_index"]["index_digest_sha256"]
    assert manifest["artifact_index"]["entry_count"] == len(rows)
    assert manifest["artifact_index"]["index_digest_sha256"] == digest
    assert (
        manifest["artifact_index"]["sha256"]
        == hashlib.sha256((PROJECT_ROOT / DATA / "p12_artifact_index.csv").read_bytes()).hexdigest()
    )
    for key in (
        "operational_release_authorized",
        "release_approved",
        "certification_claimed",
        "compliance_claimed",
        "external_validation_executed",
    ):
        assert manifest["flags"][key] is False


def test_provenance_chain_is_current() -> None:
    provenance = _load_json(PROJECT_ROOT / DATA / "p12_provenance.json")
    hashes = provenance["hashes"]
    for key, relative in (
        ("parameters", DATA / "p12_parameters.json"),
        ("catalog", DATA / "p12_action_catalog.json"),
        ("analysis_script", P12 / "analysis/run_p12_analysis.py"),
    ):
        entry = hashes[key]
        path = PROJECT_ROOT / relative
        assert entry["path"] == relative.as_posix()
        assert entry["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    for group in ("inputs", "outputs"):
        assert hashes[group]
        for entry in hashes[group]:
            path = PROJECT_ROOT / entry["path"]
            assert path.is_file(), entry["path"]
            assert entry["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    output_paths = {entry["path"] for entry in hashes["outputs"]}
    assert SUMMARY_PATH.as_posix() in output_paths
    assert (DATA / "p12_analysis_results.json").as_posix() in output_paths


def test_summary_line_and_counts() -> None:
    params = _params()
    results = _results()
    summary = results["summary"]
    line = (
        f"P12 analysis: campaigns={summary['campaigns']} "
        f"executed={summary['campaigns_executed']} "
        f"toolchain={summary['toolchain_items']} "
        f"security={summary['security_actions']} "
        f"threats_covered={summary['security_threats_covered']} "
        f"regulatory={summary['regulatory_actions']} "
        f"gaps={summary['external_gaps_covered']} "
        f"gates={summary['readiness_gates']} "
        f"boundary_checks={summary['boundary_checks_passed']}/{summary['boundary_checks']} "
        f"hits={summary['forbidden_identifier_hits']} overall={summary['overall']}"
    )
    assert line == SUMMARY_LINE
    assert params["summary_line"] == SUMMARY_LINE
    expected = params["expected_counts"]
    assert summary["campaigns"] == expected["campaigns"]
    assert summary["toolchain_items"] == expected["toolchain_items"]
    assert summary["security_actions"] == expected["security_actions"]
    assert summary["regulatory_actions"] == expected["regulatory_actions"]
    assert summary["external_gaps_covered"] == expected["external_gaps"]
    assert summary["readiness_gates"] == expected["readiness_gates"]
    assert summary["artifact_index_entries"] == expected["artifact_index_entries"]
    assert summary["artifact_index_total_bytes"] == expected["artifact_index_total_bytes"]


def test_no_claim_flags_anywhere() -> None:
    results = _results()
    manifest = _load_json(PROJECT_ROOT / RELEASE / "p12_release_manifest.json")
    for block in (results["flags"], manifest["flags"]):
        for key in (
            "operational_release_authorized",
            "release_approved",
            "certification_claimed",
            "compliance_claimed",
            "external_validation_executed",
        ):
            assert block[key] is False
        assert block["physical_execution"] == "NOT_EXECUTED"
        assert block["external_evidence"] == "NONE"
        assert block["bench_or_field_evidence"] == "NONE"


def test_parameters_schema_and_safety_flags() -> None:
    params = _params()
    assert params["schema_version"] == "1.0"
    assert params["phase"] == "P12"
    assert params["revision"] == "P12-RevA"
    assert params["status"] == "HOST_REFERENCE_PLANNING_ONLY_NOT_EXECUTED"
    assert (
        params["disposition"] == "EXTERNAL_VALIDATION_READINESS_PACKAGE_COMPLETE_EXECUTION_BLOCKED"
    )
    assert len(params["safety"]) == 18
    assert all(value is True for value in params["safety"].values())
    assert params["scope"]["release_authority"] == ("NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE")
    assert params["scope"]["operational_release_authorized"] is False


def test_csv_shapes() -> None:
    for name, columns, rows in (
        ("p12_campaign_plan.csv", 23, 28),
        ("p12_toolchain_plan.csv", 10, 12),
        ("p12_security_roadmap.csv", 11, 11),
        ("p12_regulatory_actions.csv", 14, 16),
        ("p12_readiness_gates.csv", 7, 10),
        ("p12_artifact_index.csv", 4, None),
    ):
        path = PROJECT_ROOT / DATA / name
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            assert len(reader.fieldnames or []) == columns, name
            data = list(reader)
        assert rows is None or len(data) == rows, name


def test_campaign_links_resolve() -> None:
    rows = _read_csv(PROJECT_ROOT / DATA / "p12_campaign_plan.csv")
    risk_text = (PROJECT_ROOT / "00-program-management/risk-register/risk_register.md").read_text(
        encoding="utf-8", errors="replace"
    )
    risks = set(re.findall(r"RISK-\d{3}", risk_text))
    gaps = {
        row["gap_id"]
        for row in _read_csv(
            PROJECT_ROOT / "10-safety-security-and-compliance/data/p10_external_gaps.csv"
        )
    }
    toolchain = {
        row["item_id"] for row in _read_csv(PROJECT_ROOT / DATA / "p12_toolchain_plan.csv")
    }
    for row in rows:
        assert set(_split(row["risk_ids"])) <= risks, row["card_id"]
        assert set(_split(row["linked_gap_ids"])) <= gaps, row["card_id"]
        assert set(_split(row["linked_toolchain_ids"])) <= toolchain, row["card_id"]


def test_readiness_report_and_summary_exist() -> None:
    report = (PROJECT_ROOT / P12 / "readiness/p12_readiness_report.md").read_text(encoding="utf-8")
    summary = (PROJECT_ROOT / SUMMARY_PATH).read_text(encoding="utf-8")
    assert "## Gate matrix" in report
    assert "Planning state" in report or "planning state" in report
    assert "## Computed results" in summary
    assert "No external action was executed" in summary
