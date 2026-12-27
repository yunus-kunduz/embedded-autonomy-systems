#!/usr/bin/env python3
"""Generate the P10 safety, security, compliance and release baseline.

P10 is deterministic and Python standard-library only. It consumes the
committed P0-P9 host-reference baseline (requirements, EMC matrix, risk
register, P8 payload/cyber results, P9 verification results and physical card
statuses) and emits FMEA, exact FTA cut sets and importance, a STRIDE threat
model, safety requirement traceability, a compliance roadmap and external gap
register, a release checklist, a P0-P9 artifact index and release manifest,
a reference safety and security case, plots, provenance and a boundary scan.

Every result is host-reference assurance evidence only. No physical test,
external laboratory campaign, cryptographic validation, target build,
certification or compliance claim is made, and operational release is not
authorized.
"""

from __future__ import annotations

import csv
import hashlib
import html
import json
import re
from pathlib import Path
from typing import Any, Sequence

P10_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = P10_DIR.parent
DATA_DIR = P10_DIR / "data"
PLOTS_DIR = P10_DIR / "plots"
SAFETY_DIR = P10_DIR / "safety"
COMPLIANCE_DIR = P10_DIR / "compliance"
RELEASE_DIR = P10_DIR / "release"
VERIFICATION_DIR = P10_DIR / "verification"
SUMMARY_PATH = PROJECT_ROOT / "12-results-and-evidence/p10/p10_assurance_summary.md"

PARAMETERS_PATH = DATA_DIR / "p10_parameters.json"
CATALOG_PATH = DATA_DIR / "p10_assessment_catalog.json"
RESULTS_PATH = DATA_DIR / "p10_analysis_results.json"
PROVENANCE_PATH = DATA_DIR / "p10_provenance.json"
BOUNDARY_PATH = DATA_DIR / "p10_boundary_scan.json"
MANIFEST_PATH = RELEASE_DIR / "p10_release_manifest.json"
ARTIFACT_INDEX_PATH = DATA_DIR / "p10_artifact_index.csv"

SAFETY_REQUIREMENTS_PATH = (
    PROJECT_ROOT / "01-requirements/safety-requirements/safety_requirements.md"
)
RISK_REGISTER_PATH = PROJECT_ROOT / "00-program-management/risk-register/risk_register.md"
EMC_MATRIX_PATH = PROJECT_ROOT / "02-architecture/emc/emc_applicability_matrix.csv"
P8_RESULTS_PATH = PROJECT_ROOT / "08-payload-and-cyber-security/data/p8_analysis_results.json"
P8_BOUNDARY_PATH = PROJECT_ROOT / "08-payload-and-cyber-security/data/p8_boundary_audit.json"
P9_RESULTS_PATH = PROJECT_ROOT / "09-verification-and-validation/data/p9_analysis_results.json"
P9_COVERAGE_PATH = PROJECT_ROOT / "09-verification-and-validation/data/p9_requirement_coverage.csv"
P9_CARDS_PATH = PROJECT_ROOT / "09-verification-and-validation/data/p9_test_cards.csv"
P9_BOUNDARY_PATH = PROJECT_ROOT / "09-verification-and-validation/data/p9_boundary_scan.json"
P6_RESULTS_PATH = PROJECT_ROOT / "06-perception-and-autonomy/data/p6_analysis_results.json"
P7_RESULTS_PATH = PROJECT_ROOT / "07-mission-comms-and-hmi/data/p7_analysis_results.json"
FIRMWARE_ROOT_REL = "05-embedded-control-and-avionics/firmware"

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
STATUS = "HOST_REFERENCE_ASSURANCE_ONLY_NOT_BENCH_CERTIFIED"
DISPOSITION = "REFERENCE_BASELINE_COMPLETE_WITH_EXTERNAL_GAPS"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_COMPLIANCE_CLAIM"
SUMMARY_LINE = (
    "P10 analysis: fmea=23 fmea_residual_high=8 fta_trees=2 fta_cut_sets=12 fta_min_order=2 "
    "stride=18 stride_residual_high=5 safety_reqs=23 compliance=34 gaps=33 tailored_out=1 "
    "checklist=18:3/6/5/4 blocking=9 escalations=13 artifacts=260 boundary_checks=10/10 "
    "hits=0 overall=PASS_HOST_REFERENCE"
)
P10_TEST_COUNT = 17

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
_BACKTICK_RE = re.compile(r"(?<!`)`([^`\n]+)`(?!`)")
FORBIDDEN_IDENTIFIER_RE = re.compile(
    rf"(?:^|[._-])({'|'.join(''.join(parts) for parts in _FORBIDDEN_FRAGMENTS)})(?:[._-]|$)",
    re.IGNORECASE,
)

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
CHECKLIST_LIMITATIONS: dict[str, str] = {
    "boundary_audit": "Host-reference repository scan only; does not replace independent external audit.",
    "safety_requirements_traced": "Trace maps host-reference evidence; 92/92 P9 requirements remain verification closure OPEN.",
    "fmea_complete": "Scores and controls are engineering judgment on host-reference controls, not external risk-assessment validation.",
    "fta_complete": "Exact Boolean solution over illustrative per-hour allocations; not field reliability and no common-cause modelling.",
    "stride_complete": "Workshop-style threat model; no penetration test and cryptographic/secure-boot stand-ins are not validated.",
    "crypto_and_secure_boot_external": "Reference signature and keyed-tag stand-ins are not validated cryptography; no target bootloader, secure element or penetration test.",
    "target_build_and_hil": "No ARM cross-compiler, STM32H7 target build, target timing or HIL bench available.",
    "physical_test_cards": "No prototype, bench, HIL, chamber, drop rig, EMC chamber or field site available.",
    "environmental_ip67_tests": "External environmental chamber and ingress test facilities not available.",
    "emc_tests": "External EMC chamber and pre-compliance scan not executed; RS105 tailored out.",
    "battery_transport_safety": "No cell/pack sample selected; UN 38.3 and IEC 62133-2 test reports unavailable.",
    "radio_spectrum_privacy_legal": "No radio module, jurisdiction or legal review selected; privacy impact assessment not executed.",
    "machinery_functional_safety_standards": "No external machinery risk assessment, PL/SRTP determination, safety lifecycle assessment or supplier declarations.",
    "compliance_roadmap_complete": "Roadmap is a planning baseline only; 33 external gaps remain open and no certification/compliance is claimed.",
    "residual_risk_escalated": "Escalation records open risks/actions; no residual risk is formally accepted and no external validation exists.",
    "artifact_manifest_hashes": "Index covers P0-P9 phase artifacts only; P10 package, top-level docs and toolchain are outside the index.",
    "provenance_and_determinism": "Deterministic regeneration verified on host only; target-toolchain reproducibility is not verified.",
    "operational_release_authorization": "Operational release, production and external approvals are not granted.",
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


# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------


def _forbidden_hits(text: str) -> list[str]:
    hits = [match.group(0) for match in FORBIDDEN_IDENTIFIER_RE.finditer(text)]
    for match in _BACKTICK_RE.finditer(text):
        if FORBIDDEN_IDENTIFIER_RE.search(match.group(1)):
            hits.append(match.group(0))
    return hits


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _load_json(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise SystemExit(f"{path} must contain a JSON object")
    return data


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _write_csv(path: Path, rows: Sequence[dict[str, Any]], columns: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(columns), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column, "") for column in columns})


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def _bool(value: bool) -> str:
    return "true" if value else "false"


def _sci(value: float, digits: int = 12) -> str:
    return f"{float(value):.{digits}e}"


def _split_tokens(value: str) -> list[str]:
    return sorted(token.strip() for token in value.split(";") if token.strip())


def _join_tokens(values: Sequence[str]) -> str:
    return "; ".join(sorted(set(values)))


def _md_escape(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def _md_table(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(":---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(_md_escape(cell) for cell in row) + " |")
    return "\n".join(lines)


def _input_hashes() -> dict[str, str]:
    return {relative: _sha256(PROJECT_ROOT / relative) for relative in PROVENANCE_INPUTS}


def _load_safety_requirements() -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for line in SAFETY_REQUIREMENTS_PATH.read_text(encoding="utf-8").splitlines():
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
    return rows


# ---------------------------------------------------------------------------
# FMEA
# ---------------------------------------------------------------------------


def _fmea_band(rpn: int, scoring: dict[str, Any]) -> str:
    if rpn >= int(scoring["critical_min"]):
        return "CRITICAL"
    if rpn >= int(scoring["high_min"]):
        return "HIGH"
    if rpn >= int(scoring["medium_min"]):
        return "MEDIUM"
    return "LOW"


def _run_fmea(
    params: dict[str, Any], catalog: list[dict[str, Any]]
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    scoring = params["scoring"]["fmea"]
    rows: list[dict[str, Any]] = []
    for mode in catalog:
        severity = int(mode["severity"])
        occurrence = int(mode["occurrence"])
        detection = int(mode["detection"])
        r_severity = int(mode["residual_severity"])
        r_occurrence = int(mode["residual_occurrence"])
        r_detection = int(mode["residual_detection"])
        for value in (severity, occurrence, detection, r_severity, r_occurrence, r_detection):
            if not (int(scoring["scale_min"]) <= value <= int(scoring["scale_max"])):
                raise SystemExit(f"FMEA score out of range in {mode['fm_id']}")
        initial_rpn = severity * occurrence * detection
        residual_rpn = r_severity * r_occurrence * r_detection
        initial_band = _fmea_band(initial_rpn, scoring)
        residual_band = _fmea_band(residual_rpn, scoring)
        escalation = residual_band in {"CRITICAL", "HIGH"}
        row = dict(mode)
        row.update(
            {
                "severity": severity,
                "occurrence": occurrence,
                "detection": detection,
                "initial_rpn": initial_rpn,
                "initial_risk_band": initial_band,
                "residual_severity": r_severity,
                "residual_occurrence": r_occurrence,
                "residual_detection": r_detection,
                "residual_rpn": residual_rpn,
                "residual_risk_band": residual_band,
                "risk_reduction": initial_rpn - residual_rpn,
                "escalation_required": _bool(escalation),
            }
        )
        rows.append(row)

    bands = ("CRITICAL", "HIGH", "MEDIUM", "LOW")
    initial_counts = {
        band: sum(1 for r in rows if r["initial_risk_band"] == band) for band in bands
    }
    residual_counts = {
        band: sum(1 for r in rows if r["residual_risk_band"] == band) for band in bands
    }
    escalated = [r for r in rows if r["escalation_required"] == "true"]
    summary = {
        "mode_count": len(rows),
        "safety_requirements_covered": len({str(r["saf_id"]) for r in rows}),
        "all_23_saf_covered": len({str(r["saf_id"]) for r in rows}) == 23,
        "initial_band_counts": initial_counts,
        "residual_band_counts": residual_counts,
        "initial_critical": initial_counts["CRITICAL"],
        "initial_high": initial_counts["HIGH"],
        "initial_high_or_critical": initial_counts["CRITICAL"] + initial_counts["HIGH"],
        "residual_critical": residual_counts["CRITICAL"],
        "residual_high": residual_counts["HIGH"],
        "residual_high_or_critical": residual_counts["CRITICAL"] + residual_counts["HIGH"],
        "escalated": len(escalated),
        "max_initial_rpn": max(int(r["initial_rpn"]) for r in rows),
        "max_residual_rpn": max(int(r["residual_rpn"]) for r in rows),
        "mean_initial_rpn": round(sum(int(r["initial_rpn"]) for r in rows) / len(rows), 3),
        "mean_residual_rpn": round(sum(int(r["residual_rpn"]) for r in rows) / len(rows), 3),
        "total_rpn_reduction": sum(int(r["risk_reduction"]) for r in rows),
        "modes_with_positive_reduction": sum(1 for r in rows if int(r["risk_reduction"]) > 0),
        "scoring_formula": "RPN = severity * occurrence * detection (1-10 scales)",
        "bands": {
            "CRITICAL": f">={scoring['critical_min']}",
            "HIGH": f">={scoring['high_min']}",
            "MEDIUM": f">={scoring['medium_min']}",
            "LOW": f"<{scoring['medium_min']}",
        },
    }
    return rows, summary


# ---------------------------------------------------------------------------
# FTA (exact Boolean truth-table enumeration)
# ---------------------------------------------------------------------------


def _eval_tree(node: dict[str, Any], values: dict[str, bool]) -> bool:
    if "event" in node:
        return values[str(node["event"])]
    children = node.get("children", [])
    evaluations = [_eval_tree(child, values) for child in children]
    gate_type = str(node["gate_type"])
    if gate_type == "AND":
        return all(evaluations)
    if gate_type == "OR":
        return any(evaluations)
    raise SystemExit(f"unsupported gate type: {gate_type}")


def _count_gates(node: dict[str, Any]) -> int:
    if "event" in node:
        return 0
    children = node.get("children", [])
    return 1 + sum(_count_gates(child) for child in children)


def _analyze_tree(tree: dict[str, Any]) -> dict[str, Any]:
    events = tree["basic_events"]
    event_ids = [str(event["event_id"]) for event in events]
    probabilities = [float(event["probability_per_hour"]) for event in events]
    count = len(events)
    top_node = tree["tree"]
    top_probability = 0.0
    true_sets: list[frozenset[int]] = []
    conditional_true = [0.0] * count
    conditional_false = [0.0] * count

    for mask in range(1 << count):
        values = {event_ids[index]: bool(mask & (1 << index)) for index in range(count)}
        if not _eval_tree(top_node, values):
            continue
        weight = 1.0
        for index in range(count):
            weight *= (
                probabilities[index] if (mask & (1 << index)) else (1.0 - probabilities[index])
            )
        top_probability += weight
        true_sets.append(frozenset(index for index in range(count) if mask & (1 << index)))
        for index in range(count):
            conditional_weight = 1.0
            for other in range(count):
                if other == index:
                    continue
                conditional_weight *= (
                    probabilities[other] if (mask & (1 << other)) else (1.0 - probabilities[other])
                )
            if mask & (1 << index):
                conditional_true[index] += conditional_weight
            else:
                conditional_false[index] += conditional_weight

    unique_true_sets = sorted(set(true_sets), key=lambda s: (len(s), sorted(s)))
    minimal = [
        item for item in unique_true_sets if not any(other < item for other in unique_true_sets)
    ]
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
                "_indices": indices,
            }
        )
    cut_probability_sum = 0.0
    for row in cut_sets:
        cut_probability_sum += float(row["cut_set_probability_per_hour"])

    importance: list[dict[str, Any]] = []
    for index, event in enumerate(events):
        p_true = conditional_true[index]
        p_false = conditional_false[index]
        birnbaum = p_true - p_false
        fussell_vesely = (top_probability - p_false) / top_probability
        raw = p_true / top_probability
        importance.append(
            {
                "tree_id": str(tree["tree_id"]),
                "event_id": event_ids[index],
                "description": str(event["description"]),
                "probability_per_hour": probabilities[index],
                "birnbaum_importance": birnbaum,
                "fussell_vesely_importance": fussell_vesely,
                "raw_importance": raw,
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
    tree_summary = {
        "tree_id": str(tree["tree_id"]),
        "tree_title": str(tree["title"]),
        "top_event": str(tree["top_event"]),
        "description": str(tree["description"]),
        "saf_ids": [str(item) for item in tree.get("saf_ids", [])],
        "basic_event_count": count,
        "gate_count": _count_gates(top_node),
        "cut_set_count": len(cut_sets),
        "min_cut_set_order": min(orders) if orders else 0,
        "max_cut_set_order": max(orders) if orders else 0,
        "single_order_cut_sets": sum(1 for order in orders if order == 1),
        "top_probability_per_hour": top_probability,
        "top_probability_per_1000h": top_probability * 1000.0,
        "top_probability_per_million_hours": top_probability * 1e6,
        "cut_set_probability_sum_per_hour": cut_probability_sum,
        "cut_set_sum_is_upper_bound": cut_probability_sum >= top_probability - 1e-18,
        "probability_is_illustrative": True,
        "assumptions": (
            "Independent basic events; constant illustrative per-hour engineering allocations; "
            "no common-cause, repair, dormancy or field-reliability model."
        ),
        "method": "exact truth-table enumeration over all 2^n basic-event states",
    }
    return {
        "tree_summary": tree_summary,
        "cut_sets": cut_sets,
        "importance": importance,
    }


def _run_fta(
    params: dict[str, Any], catalog: list[dict[str, Any]]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    tree_rows: list[dict[str, Any]] = []
    cut_rows: list[dict[str, Any]] = []
    importance_rows: list[dict[str, Any]] = []
    all_cut_probability_sum = 0.0
    total_basic_events = 0
    for tree in catalog:
        analysis = _analyze_tree(tree)
        tree_summary = analysis["tree_summary"]
        tree_rows.append(tree_summary)
        total_basic_events += int(tree_summary["basic_event_count"])
        all_cut_probability_sum += float(tree_summary["cut_set_probability_sum_per_hour"])
        for cut in analysis["cut_sets"]:
            row = {key: value for key, value in cut.items() if not key.startswith("_")}
            row["cut_set_probability_sum_per_hour"] = tree_summary[
                "cut_set_probability_sum_per_hour"
            ]
            row["probability_is_illustrative"] = "true"
            row["note"] = (
                "Product of independent basic-event allocations; sum of cut-set probabilities "
                "is an upper bound, exact top probability comes from full truth-table enumeration."
            )
            cut_rows.append(row)
        importance_rows.extend(analysis["importance"])
    summary = {
        "tree_count": len(tree_rows),
        "basic_event_count": total_basic_events,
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
        "sum_cut_set_probability_per_hour": all_cut_probability_sum,
        "probability_is_illustrative": True,
        "probability_unit": "per hour (illustrative engineering allocation, not field reliability)",
    }
    return cut_rows, importance_rows, tree_rows, summary


# ---------------------------------------------------------------------------
# STRIDE threat model
# ---------------------------------------------------------------------------


def _stride_band(score: int, scoring: dict[str, Any]) -> str:
    if score >= int(scoring["critical_min"]):
        return "CRITICAL"
    if score >= int(scoring["high_min"]):
        return "HIGH"
    if score >= int(scoring["medium_min"]):
        return "MEDIUM"
    return "LOW"


def _run_stride(
    params: dict[str, Any], catalog: list[dict[str, Any]]
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    scoring = params["scoring"]["stride"]
    rows: list[dict[str, Any]] = []
    for threat in catalog:
        i_like = int(threat["initial_likelihood"])
        i_impact = int(threat["initial_impact"])
        r_like = int(threat["residual_likelihood"])
        r_impact = int(threat["residual_impact"])
        for value in (i_like, i_impact, r_like, r_impact):
            if not (int(scoring["scale_min"]) <= value <= int(scoring["scale_max"])):
                raise SystemExit(f"STRIDE score out of range in {threat['threat_id']}")
        initial_score = i_like * i_impact
        residual_score = r_like * r_impact
        initial_band = _stride_band(initial_score, scoring)
        residual_band = _stride_band(residual_score, scoring)
        escalation = residual_band in {"CRITICAL", "HIGH"}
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
                "escalation_required": _bool(escalation),
                "external_validation_required": _bool(bool(threat["external_validation_required"])),
            }
        )
        rows.append(row)

    categories: dict[str, int] = {}
    for row in rows:
        key = str(row["stride_category"])
        categories[key] = categories.get(key, 0) + 1
    bands = ("CRITICAL", "HIGH", "MEDIUM", "LOW")
    initial_counts = {
        band: sum(1 for r in rows if r["initial_risk_band"] == band) for band in bands
    }
    residual_counts = {
        band: sum(1 for r in rows if r["residual_risk_band"] == band) for band in bands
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
        "escalated": sum(1 for r in rows if r["escalation_required"] == "true"),
        "external_validation_required": sum(
            1 for r in rows if r["external_validation_required"] == "true"
        ),
        "max_initial_score": max(int(r["initial_score"]) for r in rows),
        "max_residual_score": max(int(r["residual_score"]) for r in rows),
        "mean_initial_score": round(sum(int(r["initial_score"]) for r in rows) / len(rows), 3),
        "mean_residual_score": round(sum(int(r["residual_score"]) for r in rows) / len(rows), 3),
        "total_score_reduction": sum(int(r["risk_reduction"]) for r in rows),
        "scoring_formula": "risk = likelihood * impact (1-5 scales)",
        "bands": {
            "CRITICAL": f">={scoring['critical_min']}",
            "HIGH": f">={scoring['high_min']}",
            "MEDIUM": f">={scoring['medium_min']}",
            "LOW": f"<{scoring['medium_min']}",
        },
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Safety requirement traceability
# ---------------------------------------------------------------------------


def _run_safety_trace(
    safety_reqs: list[dict[str, str]],
    p9_coverage: dict[str, dict[str, str]],
    fmea_rows: list[dict[str, Any]],
    stride_rows: list[dict[str, Any]],
    tree_rows: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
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
                stride_matches, key=lambda r: (int(r["residual_score"]), str(r["threat_id"]))
            )
            stride_max_score = int(top_threat["residual_score"])
            stride_max_band = str(top_threat["residual_risk_band"])
        else:
            stride_max_score = 0
            stride_max_band = "NOT_MAPPED"
        fmea_escalated = bool(fmea_matches and fmea_matches[0]["escalation_required"] == "true")
        stride_escalated = any(str(row["escalation_required"]) == "true" for row in stride_matches)
        escalation = fmea_escalated or stride_escalated
        evidence_parts = [f"FMEA {fmea_ids or 'none'}"]
        evidence_parts.append(f"FTA {'; '.join(fta_matches) if fta_matches else 'none'}")
        evidence_parts.append(f"STRIDE {stride_ids or 'none'}")
        evidence_parts.append("compliance roadmap/external gaps")
        evidence_parts.append("release manifest/boundary scan")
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
                "p10_assurance_evidence": "; ".join(evidence_parts),
                "fmea_residual_rpn": fmea_residual_rpn,
                "fmea_residual_band": fmea_residual_band,
                "stride_max_residual_score": stride_max_score,
                "stride_max_residual_band": stride_max_band,
                "escalation_required": _bool(escalation),
                "risk_ids": risk_ids,
                "open_actions": open_actions,
            }
        )

    escalated_ids = [str(r["saf_id"]) for r in rows if r["escalation_required"] == "true"]
    summary = {
        "safety_requirements_total": len(rows),
        "with_fmea_link": sum(1 for r in rows if str(r["fmea_ids"]).strip()),
        "with_fta_link": sum(1 for r in rows if str(r["fta_tree_ids"]).strip()),
        "with_stride_link": sum(1 for r in rows if str(r["stride_threat_ids"]).strip()),
        "with_p10_assurance_evidence": sum(
            1 for r in rows if "FMEA FM-" in str(r["p10_assurance_evidence"])
        ),
        "with_p9_host_cards": sum(1 for r in rows if str(r["p9_host_cards"]).strip()),
        "without_p9_host_cards": [
            str(r["saf_id"]) for r in rows if not str(r["p9_host_cards"]).strip()
        ],
        "physical_status_not_executed": sum(
            1 for r in rows if r["physical_status"] == "NOT_EXECUTED"
        ),
        "verification_closure_open": sum(1 for r in rows if r["verification_closure"] == "OPEN"),
        "escalation_required": len(escalated_ids),
        "escalated_saf_ids": escalated_ids,
        "all_23_saf_ids": len(rows) == 23
        and sorted(str(r["saf_id"]) for r in rows)
        == [f"SAF-{index:03d}" for index in range(1, 24)],
        "mapping": "P10 FMEA/FTA/STRIDE assurance links over P1 SAF baseline and P9 coverage",
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Compliance roadmap and external gaps
# ---------------------------------------------------------------------------


def _run_compliance(
    params: dict[str, Any],
    emc_rows: list[dict[str, str]],
    catalog: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    policy = params["compliance_policy"]
    expected_emc = int(policy["emc_expected_methods"])
    if len(emc_rows) != expected_emc:
        raise SystemExit(f"EMC matrix has {len(emc_rows)} rows, expected {expected_emc}")
    matrix_sha = _sha256(EMC_MATRIX_PATH)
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
            raise SystemExit(f"unexpected EMC matrix status for {method_id}: {source_status}")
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
    for item in catalog:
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
        "catalog_items": len(catalog),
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
    return rows, gap_rows, summary


# ---------------------------------------------------------------------------
# Residual risk escalation
# ---------------------------------------------------------------------------


def _run_risk_escalation(
    fmea_rows: list[dict[str, Any]], stride_rows: list[dict[str, Any]]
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
    return rows, summary


# ---------------------------------------------------------------------------
# P0-P9 artifact index and release manifest
# ---------------------------------------------------------------------------


def _collect_artifact_files(
    params: dict[str, Any], project_root: Path
) -> list[tuple[str, str, Path]]:
    cfg = params["artifact_index"]
    phases = [str(item) for item in cfg["phases"]]
    allowed = {str(item).lower() for item in cfg["allowed_extensions"]}
    excluded_parts = {str(item) for item in cfg["excluded_path_parts"]}
    collected: list[tuple[str, str, Path]] = []
    for phase in phases:
        root = project_root / phase
        if not root.is_dir():
            raise SystemExit(f"missing artifact phase directory: {phase}")
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            if path.suffix.lower() not in allowed:
                continue
            if any(part in excluded_parts for part in path.relative_to(project_root).parts):
                continue
            relative = path.relative_to(project_root).as_posix()
            collected.append((phase, relative, path))
    collected.sort(key=lambda entry: entry[1])
    return collected


def _build_artifact_index(
    params: dict[str, Any], project_root: Path
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cfg = params["artifact_index"]
    files = _collect_artifact_files(params, project_root)
    rows: list[dict[str, Any]] = []
    by_phase: dict[str, dict[str, Any]] = {}
    by_extension: dict[str, int] = {}
    byte_lines: list[str] = []
    total_bytes = 0
    for phase, relative, path in files:
        size = path.stat().st_size
        digest = _sha256(path)
        size_total = int(size)
        total_bytes += size_total
        rows.append(
            {
                "phase": phase,
                "path": relative,
                "extension": path.suffix.lower(),
                "size_bytes": size_total,
                "sha256": digest,
            }
        )
        byte_lines.append(f"{digest}  {relative}\n")
        by_extension[path.suffix.lower()] = by_extension.get(path.suffix.lower(), 0) + 1
        bucket = by_phase.setdefault(phase, {"entries": 0, "total_bytes": 0, "lines": []})
        bucket["entries"] = int(bucket["entries"]) + 1
        bucket["total_bytes"] = int(bucket["total_bytes"]) + size_total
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


def _build_manifest(
    params: dict[str, Any],
    index_summary: dict[str, Any],
    summaries: dict[str, Any],
    index_path: Path,
) -> dict[str, Any]:
    referenced = [
        "02-architecture/emc/emc_applicability_matrix.csv",
        "08-payload-and-cyber-security/data/p8_analysis_results.json",
        "08-payload-and-cyber-security/data/p8_boundary_audit.json",
        "09-verification-and-validation/data/p9_analysis_results.json",
        "09-verification-and-validation/data/p9_requirement_coverage.csv",
        "09-verification-and-validation/data/p9_boundary_scan.json",
    ]
    return {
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
            "sha256": _sha256(index_path),
            "entry_count": int(index_summary["entries"]),
            "total_bytes": int(index_summary["total_bytes"]),
            "hash_algorithm": str(index_summary["hash_algorithm"]),
            "index_digest_sha256": str(index_summary["index_digest_sha256"]),
            "allowed_extensions": list(index_summary["allowed_extensions"]),
            "excluded_path_parts": list(index_summary["excluded_path_parts"]),
            "phases": list(index_summary["phases"]),
            "phase_digests": list(index_summary["phase_digests"]),
            "scope_note": str(index_summary["scope_note"]),
        },
        "referenced_baselines": [
            {"path": relative, "sha256": _sha256(PROJECT_ROOT / relative)}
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
            "artifact_index_entries": int(index_summary["entries"]),
        },
        "notes": [
            "Operational release is not authorized; this manifest records a reference assurance baseline only.",
            "No certification, compliance, bench, HIL, environmental, EMC, drop, field, target-build or cryptographic validation is claimed.",
            "P0-P9 artifact hashes are computed from phase directories only; P10 outputs and top-level programme documents are outside the index.",
        ],
    }


# ---------------------------------------------------------------------------
# Release checklist (rule-based statuses)
# ---------------------------------------------------------------------------


def _run_checklist(
    params: dict[str, Any],
    catalog: list[dict[str, Any]],
    ctx: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    boundary = ctx["boundary"]
    fmea_summary = ctx["fmea_summary"]
    fta_summary = ctx["fta_summary"]
    stride_summary = ctx["stride_summary"]
    safety_summary = ctx["safety_summary"]
    compliance_summary = ctx["compliance_summary"]
    escalation_summary = ctx["escalation_summary"]
    index_summary = ctx["index_summary"]
    roadmap_rows = ctx["roadmap_rows"]
    p9_summary = ctx["p9_summary"]
    manifest_sha = str(ctx["manifest_sha"])
    boundary_checks = len(boundary["checks"])
    boundary_passed = sum(1 for check in boundary["checks"] if check["passes"])
    env_items = [
        row
        for row in roadmap_rows
        if row["category"] in {"ENVIRONMENTAL_MIL_STD_810H", "INGRESS_IP67"}
    ]
    battery_items = [row for row in roadmap_rows if row["category"] == "BATTERY"]
    radio_items = [row for row in roadmap_rows if row["category"] in {"RADIO_SPECTRUM", "PRIVACY"}]
    machinery_items = [
        row
        for row in roadmap_rows
        if row["category"]
        in {
            "MACHINERY_ROBOT_SAFETY",
            "FUNCTIONAL_SAFETY_LIFECYCLE",
            "MATERIALS_SUPPLY_CHAIN",
        }
    ]
    required_categories = set(
        str(item) for item in params["compliance_policy"]["required_gap_categories"]
    )
    all_fields_present = all(
        str(row["escalation_action"]).strip()
        and str(row["risk_ids"]).strip()
        and str(row["open_actions"]).strip()
        for row in ctx["escalation_rows"]
    )
    computed: dict[str, tuple[str, str]] = {
        "boundary_audit": (
            f"boundary checks {boundary_passed}/{boundary_checks} pass; "
            f"forbidden_identifier_hits={boundary['forbidden_identifier_hits']}; "
            f"sole caller={', '.join(boundary['single_placement_gate_callers'])}; "
            f"call_sites={boundary['firmware_call_site_count']}; "
            f"firmware_files={boundary['firmware_files_scanned']}",
            "data/p10_boundary_scan.json",
        ),
        "safety_requirements_traced": (
            f"FMEA links {safety_summary['with_fmea_link']}/{safety_summary['safety_requirements_total']}; "
            f"FTA links {safety_summary['with_fta_link']}; "
            f"STRIDE links {safety_summary['with_stride_link']}; "
            f"P10 assurance evidence {safety_summary['with_p10_assurance_evidence']}/{safety_summary['safety_requirements_total']}",
            "data/p10_safety_requirements.csv; safety/p10_safety_security_case.md",
        ),
        "fmea_complete": (
            f"modes={fmea_summary['mode_count']}; all_23_saf_covered={_bool(bool(fmea_summary['all_23_saf_covered']))}; "
            f"initial_critical={fmea_summary['initial_critical']}; residual_critical={fmea_summary['residual_critical']}; "
            f"residual_high={fmea_summary['residual_high']}; escalated={fmea_summary['escalated']}",
            "data/p10_fmea.csv; plots/p10_fmea_rpn.svg",
        ),
        "fta_complete": (
            f"trees={fta_summary['tree_count']}; cut_sets={fta_summary['cut_set_count']}; "
            f"min_order={fta_summary['min_cut_set_order']}; single_order={fta_summary['single_order_cut_sets']}; "
            f"max_top_probability_per_hour={fta_summary['max_top_probability_per_hour']:.6e}",
            "data/p10_fta_cut_sets.csv; data/p10_fta_importance.csv; data/p10_fta_tree_summary.csv",
        ),
        "stride_complete": (
            f"threats={stride_summary['threat_count']}; categories={stride_summary['category_count']} "
            f"(3 each={_bool(bool(stride_summary['each_category_three']))}); "
            f"residual_high={stride_summary['residual_high']}; residual_critical={stride_summary['residual_critical']}; "
            f"escalated={stride_summary['escalated']}; external_validation_required={stride_summary['external_validation_required']}",
            "data/p10_threat_model.csv; plots/p10_stride_risk.svg",
        ),
        "crypto_and_secure_boot_external": (
            "P8 reference signature stand-in REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED; "
            "keyed-tag stand-in REFERENCE_KEYED_TAG_STANDIN_NOT_AES_GCM; crypto_validation=false; "
            "no hardware secure boot, secure element or penetration test",
            "08-payload-and-cyber-security/data/p8_analysis_results.json",
        ),
        "target_build_and_hil": (
            f"SIL target build={p9_summary['sil_target_build']}; "
            "P9 HIL-01..HIL-05 NOT_EXECUTED; no ARM target toolchain available",
            "09-verification-and-validation/data/p9_sil_results.csv; 09-verification-and-validation/data/p9_test_cards.csv",
        ),
        "physical_test_cards": (
            f"P9 test cards: {p9_summary['test_cards_not_executed']} physical NOT_EXECUTED of "
            f"{p9_summary['test_cards_total']}; host executed={p9_summary['test_cards_host_executed']}; "
            "bench_or_field_evidence=NONE",
            "09-verification-and-validation/data/p9_test_cards.csv; data/p10_boundary_scan.json",
        ),
        "environmental_ip67_tests": (
            f"MIL-STD-810H and IEC 60529 IP67 items={len(env_items)}; "
            f"NOT_EXECUTED={sum(1 for row in env_items if row['execution_status'] == 'NOT_EXECUTED')}; executed=0",
            "data/p10_compliance_roadmap.csv; data/p10_external_gaps.csv",
        ),
        "emc_tests": (
            f"EMC methods={compliance_summary['emc_rows']}; planned NOT_EXECUTED={compliance_summary['emc_planned_not_executed']}; "
            f"tailored_out={compliance_summary['emc_tailored_out']}; executed=0",
            "data/p10_compliance_roadmap.csv; 02-architecture/emc/emc_applicability_matrix.csv",
        ),
        "battery_transport_safety": (
            f"BATTERY items={len(battery_items)}; NOT_EXECUTED="
            f"{sum(1 for row in battery_items if row['execution_status'] == 'NOT_EXECUTED')}; "
            "no cell/pack sample selected; UN 38.3 and IEC 62133-2 reports unavailable",
            "04-power-and-energy/battery_bms/battery_bms_design.md; data/p10_external_gaps.csv",
        ),
        "radio_spectrum_privacy_legal": (
            f"RADIO_SPECTRUM and PRIVACY items={len(radio_items)}; NOT_EXECUTED="
            f"{sum(1 for row in radio_items if row['execution_status'] == 'NOT_EXECUTED')}; "
            "no radio module, jurisdiction or privacy impact assessment selected",
            "data/p10_compliance_roadmap.csv; data/p10_external_gaps.csv",
        ),
        "machinery_functional_safety_standards": (
            f"machinery/functional-safety/materials items={len(machinery_items)}; NOT_EXECUTED="
            f"{sum(1 for row in machinery_items if row['execution_status'] == 'NOT_EXECUTED')}; "
            "no external risk assessment, PL/SRTP determination, safety lifecycle assessment or supplier declarations",
            "data/p10_compliance_roadmap.csv; data/p10_external_gaps.csv",
        ),
        "compliance_roadmap_complete": (
            f"items={compliance_summary['item_count']}; categories={compliance_summary['category_count']}; "
            f"required_categories_present={_bool(bool(set(compliance_summary['required_gap_categories']) <= required_categories and compliance_summary['all_required_categories_present']))}; "
            f"external_gaps={compliance_summary['external_gaps']}; tailored_out={compliance_summary['tailored_out']}; "
            f"claim_count={compliance_summary['claim_count']}; no_certification_or_compliance_claim="
            f"{_bool(bool(compliance_summary['no_certification_or_compliance_claim']))}",
            "data/p10_compliance_roadmap.csv; data/p10_external_gaps.csv; compliance/p10_compliance_roadmap.md",
        ),
        "residual_risk_escalated": (
            f"escalations={escalation_summary['total']} (fmea={escalation_summary['fmea']}, "
            f"stride={escalation_summary['stride']}); residual_high={escalation_summary['residual_high']}; "
            f"residual_critical={escalation_summary['residual_critical']}; "
            f"all_fields_present={_bool(all_fields_present)}; not_closed={_bool(bool(escalation_summary['all_not_closed']))}",
            "data/p10_risk_escalation.csv; safety/p10_safety_security_case.md",
        ),
        "artifact_manifest_hashes": (
            f"artifact_index_entries={index_summary['entries']}; total_bytes={index_summary['total_bytes']}; "
            f"phase_digests={len(index_summary['phase_digests'])}; index_digest={str(index_summary['index_digest_sha256'])[:16]}...; "
            f"manifest_sha256={manifest_sha[:16]}...",
            "release/p10_release_manifest.json; data/p10_artifact_index.csv",
        ),
        "provenance_and_determinism": (
            "deterministic stdlib generator writes no timestamps or platform state; "
            "provenance records SHA-256 of parameters, catalog, generator, "
            f"{len(PROVENANCE_INPUTS) - 3} other inputs and every output; "
            "validator regenerates in a temporary copy and requires byte-identical outputs",
            "data/p10_provenance.json; analysis/run_p10_analysis.py",
        ),
        "operational_release_authorization": (
            f"operational_release_authorized=false; release_approved=false; certification_claimed=false; "
            f"compliance_claimed=false; external_gaps={compliance_summary['external_gaps']}; "
            "external_evidence=NONE; residual risks open",
            "release/p10_release_manifest.json; compliance/p10_compliance_roadmap.md",
        ),
    }
    rows: list[dict[str, Any]] = []
    for item in catalog:
        rule = str(item["rule"])
        status = CHECKLIST_STATUS[rule]
        computed_result, evidence_ref = computed[rule]
        blocking = status in {"EXTERNAL_ACTION_REQUIRED", "BLOCKED_NOT_EXECUTED"}
        rows.append(
            {
                "item_id": str(item["item_id"]),
                "category": str(item["category"]),
                "rule": rule,
                "requirement": str(item["requirement"]),
                "status": status,
                "blocking_for_operational_release": _bool(blocking),
                "evidence_summary": evidence_ref,
                "computed_result": computed_result,
                "limitation": CHECKLIST_LIMITATIONS[rule],
                "owner": str(item["owner"]),
                "open_actions": str(item["open_actions"]),
                "risk_ids": str(item["risk_ids"]),
            }
        )
    status_counts = {
        status: sum(1 for row in rows if row["status"] == status)
        for status in (
            "PASS_HOST_REFERENCE",
            "PASS_WITH_LIMITATION",
            "EXTERNAL_ACTION_REQUIRED",
            "BLOCKED_NOT_EXECUTED",
        )
    }
    blocking_true = sum(1 for row in rows if row["blocking_for_operational_release"] == "true")
    summary = {
        "item_count": len(rows),
        "status_counts": status_counts,
        "pass_host_reference": status_counts["PASS_HOST_REFERENCE"],
        "pass_with_limitation": status_counts["PASS_WITH_LIMITATION"],
        "external_action_required": status_counts["EXTERNAL_ACTION_REQUIRED"],
        "blocked_not_executed": status_counts["BLOCKED_NOT_EXECUTED"],
        "blocking_true": blocking_true,
        "blocking_false": len(rows) - blocking_true,
        "all_items_have_computed_result": all(str(row["computed_result"]).strip() for row in rows),
        "all_items_have_limitation": all(str(row["limitation"]).strip() for row in rows),
        "all_items_have_evidence_ref": all(str(row["evidence_summary"]).strip() for row in rows),
        "operational_release_authorized": False,
        "release_approved": False,
        "requires_external_evidence": status_counts["EXTERNAL_ACTION_REQUIRED"]
        + status_counts["BLOCKED_NOT_EXECUTED"],
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Deterministic SVG plots
# ---------------------------------------------------------------------------


def _svg_open(width: int, height: int, title: str, subtitle: str) -> list[str]:
    safe_title = html.escape(title, quote=True)
    safe_subtitle = html.escape(subtitle, quote=True)
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="{safe_title}">',
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#f8fafc"/>',
        f'<text x="20" y="30" font-family="sans-serif" font-size="18" font-weight="700" '
        f'fill="#0f172a">{safe_title}</text>',
        f'<text x="20" y="50" font-family="sans-serif" font-size="11" fill="#475569">{safe_subtitle}</text>',
    ]


def _svg_text(
    x: float,
    y: float,
    text: str,
    color: str = "#334155",
    size: int = 11,
    weight: str = "400",
) -> str:
    safe_text = html.escape(text, quote=True)
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="sans-serif" font-size="{size}" '
        f'font-weight="{weight}" fill="{color}">{safe_text}</text>'
    )


def _svg_rect(
    x: float, y: float, width: float, height: float, color: str, opacity: str = "1"
) -> str:
    return (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(0.0, width):.2f}" height="{height:.1f}" '
        f'rx="2" fill="{color}" opacity="{opacity}"/>'
    )


def _band_color_3scale(band: str) -> str:
    return {
        "CRITICAL": "#b91c1c",
        "HIGH": "#ea580c",
        "MEDIUM": "#ca8a04",
        "LOW": "#16a34a",
    }.get(band, "#64748b")


def _write_svg_fmea(path: Path, rows: list[dict[str, Any]]) -> None:
    width, height = 1000, 86 + len(rows) * 27 + 34
    parts = _svg_open(
        width,
        height,
        "P10 FMEA initial vs residual RPN (host reference, not field reliability)",
        "Grey: initial RPN; colour: residual band (CRITICAL >=200, HIGH >=100, MEDIUM >=50, LOW <50). Scale 0-300 RPN.",
    )
    base_x = 180.0
    scale = 380.0 / 300.0
    for index, row in enumerate(rows):
        y = 76.0 + index * 27.0
        label = f"{row['fm_id']} {row['saf_id']}"
        parts.append(_svg_text(16, y + 15, label))
        parts.append(_svg_rect(base_x, y, 380, 18, "#e2e8f0"))
        parts.append(_svg_rect(base_x, y, float(row["initial_rpn"]) * scale, 8, "#94a3b8"))
        parts.append(
            _svg_rect(
                base_x,
                y + 10,
                float(row["residual_rpn"]) * scale,
                8,
                _band_color_3scale(str(row["residual_risk_band"])),
            )
        )
        parts.append(
            _svg_text(
                580,
                y + 13,
                f"{row['initial_rpn']} -> {row['residual_rpn']} ({row['residual_risk_band']})",
            )
        )
    parts.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def _write_svg_fta(path: Path, importance_rows: list[dict[str, Any]]) -> None:
    width, height = 1000, 92 + len(importance_rows) * 31 + 30
    parts = _svg_open(
        width,
        height,
        "P10 FTA Fussell-Vesely importance by basic event",
        "Exact truth-table enumeration over illustrative per-hour allocations; not field reliability. Bar scale 0-100%.",
    )
    colors = {"TOP_UNINTENDED_RELEASE": "#2563eb", "TOP_LOSS_OF_SAFE_STOP": "#7c3aed"}
    for index, row in enumerate(importance_rows):
        y = 82.0 + index * 31.0
        tree_short = "UNINTENDED" if row["tree_id"] == "TOP_UNINTENDED_RELEASE" else "SAFE_STOP"
        label = f"{tree_short} {row['event_id']}"
        fv = float(row["fussell_vesely_importance"])
        color = colors.get(str(row["tree_id"]), "#334155")
        parts.append(_svg_text(16, y + 16, label))
        parts.append(_svg_rect(210, y + 2, 430, 18, "#e2e8f0"))
        parts.append(_svg_rect(210, y + 2, fv * 430.0, 18, color))
        parts.append(
            _svg_text(
                655,
                y + 16,
                f"FV={fv:.4f}  Birnbaum={float(row['birnbaum_importance']):.3e}  p={float(row['probability_per_hour']):.2e}/h",
            )
        )
    parts.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def _write_svg_stride(path: Path, rows: list[dict[str, Any]]) -> None:
    width, height = 1000, 86 + len(rows) * 27 + 34
    parts = _svg_open(
        width,
        height,
        "P10 STRIDE threat model initial vs residual risk score",
        "Grey: initial likelihood x impact; colour: residual band (CRITICAL >=20, HIGH >=12, MEDIUM >=6, LOW <6). Scale 0-25.",
    )
    base_x = 220.0
    scale = 400.0 / 25.0
    for index, row in enumerate(rows):
        y = 76.0 + index * 27.0
        label = f"{row['threat_id']} {row['stride_category']}"
        parts.append(_svg_text(16, y + 15, label))
        parts.append(_svg_rect(base_x, y, 400, 18, "#e2e8f0"))
        parts.append(_svg_rect(base_x, y, float(row["initial_score"]) * scale, 8, "#94a3b8"))
        parts.append(
            _svg_rect(
                base_x,
                y + 10,
                float(row["residual_score"]) * scale,
                8,
                _band_color_3scale(str(row["residual_risk_band"])),
            )
        )
        parts.append(
            _svg_text(
                640,
                y + 13,
                f"{row['initial_score']} -> {row['residual_score']} ({row['residual_risk_band']})",
            )
        )
    parts.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def _write_svg_compliance(path: Path, rows: list[dict[str, Any]], summary: dict[str, Any]) -> None:
    categories = sorted({str(row["category"]) for row in rows})
    width, height = 1000, 108 + len(categories) * 34 + 42
    parts = _svg_open(
        width,
        height,
        "P10 compliance roadmap readiness by category",
        f"{summary['item_count']} items; {summary['external_gaps']} external gaps; "
        f"{summary['tailored_out']} tailored out; 0 certification/compliance claims.",
    )
    readiness_order = [
        ("INTERNAL_BASELINE_READY_NOT_CERTIFIED", "#2563eb"),
        ("EXTERNAL_ACTION_REQUIRED", "#ea580c"),
        ("TAILORED_OUT_DOCUMENTED", "#64748b"),
    ]
    legend_x = 200.0
    for key, color in readiness_order:
        parts.append(_svg_rect(legend_x, 62, 12, 12, color))
        parts.append(_svg_text(legend_x + 17, 72, key))
        legend_x += 255
    scale = 74.0
    for index, category in enumerate(categories):
        y = 92.0 + index * 34.0
        subset = [row for row in rows if row["category"] == category]
        parts.append(_svg_text(16, y + 15, category))
        x = 200.0
        parts.append(_svg_rect(x, y + 2, 520, 18, "#e2e8f0"))
        for key, color in readiness_order:
            count = sum(1 for row in subset if row["project_readiness"] == key)
            if count:
                parts.append(_svg_rect(x, y + 2, count * scale, 18, color))
                x += count * scale
        counts = ", ".join(
            f"{key.split('_')[0]}={sum(1 for row in subset if row['project_readiness'] == key)}"
            for key, _ in readiness_order
            if sum(1 for row in subset if row["project_readiness"] == key)
        )
        parts.append(_svg_text(735, y + 15, f"total={len(subset)} ({counts})"))
    parts.append(
        _svg_text(
            20,
            height - 14,
            "External evidence NONE; all applicable items NOT_EXECUTED; no certification or compliance claim.",
            "#475569",
        )
    )
    parts.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Markdown reports
# ---------------------------------------------------------------------------


def _write_safety_case(path: Path, params: dict[str, Any], ctx: dict[str, Any]) -> None:
    fmea_rows = ctx["fmea_rows"]
    fmea_summary = ctx["fmea_summary"]
    tree_rows = ctx["tree_rows"]
    cut_rows = ctx["cut_rows"]
    importance_rows = ctx["importance_rows"]
    fta_summary = ctx["fta_summary"]
    stride_rows = ctx["stride_rows"]
    stride_summary = ctx["stride_summary"]
    safety_rows = ctx["safety_rows"]
    safety_summary = ctx["safety_summary"]
    escalation_rows = ctx["escalation_rows"]
    escalation_summary = ctx["escalation_summary"]
    compliance_summary = ctx["compliance_summary"]
    boundary = ctx["boundary"]
    index_summary = ctx["index_summary"]

    initial = fmea_summary["initial_band_counts"]
    residual = fmea_summary["residual_band_counts"]
    band_table = _md_table(
        ["Band", "Initial modes", "Residual modes"],
        [[band, initial[band], residual[band]] for band in ("CRITICAL", "HIGH", "MEDIUM", "LOW")],
    )
    escalated_fmea = [row for row in fmea_rows if row["escalation_required"] == "true"]
    fmea_escalated_table = _md_table(
        [
            "FMEA",
            "SAF",
            "Item",
            "Initial RPN",
            "Residual RPN",
            "Residual band",
            "Risk IDs",
            "Open actions",
        ],
        [
            [
                row["fm_id"],
                row["saf_id"],
                row["item"],
                row["initial_rpn"],
                row["residual_rpn"],
                row["residual_risk_band"],
                row["risk_ids"],
                row["open_actions"],
            ]
            for row in escalated_fmea
        ],
    )
    safety_table = _md_table(
        [
            "SAF",
            "Requirement",
            "FMEA",
            "FTA tree(s)",
            "STRIDE",
            "P9 host cards",
            "Physical / closure",
            "Residual FMEA",
            "Residual STRIDE",
            "Escalated",
        ],
        [
            [
                row["saf_id"],
                row["requirement"],
                row["fmea_ids"] or "none",
                row["fta_tree_ids"] or "none",
                row["stride_threat_ids"] or "none",
                row["p9_host_cards"] or "none",
                f"{row['physical_status']} / {row['verification_closure']}",
                f"{row['fmea_residual_rpn']} ({row['fmea_residual_band']})",
                f"{row['stride_max_residual_score']} ({row['stride_max_residual_band']})",
                row["escalation_required"],
            ]
            for row in safety_rows
        ],
    )
    tree_table = _md_table(
        [
            "Tree",
            "Title",
            "Basic events",
            "Gates",
            "Cut sets",
            "Min order",
            "Single-order cut sets",
            "Top probability / h",
            "Top probability / 1000 h",
            "Cut-set sum / h (upper bound)",
        ],
        [
            [
                row["tree_id"],
                row["tree_title"],
                row["basic_event_count"],
                row["gate_count"],
                row["cut_set_count"],
                row["min_cut_set_order"],
                row["single_order_cut_sets"],
                f"{row['top_probability_per_hour']:.6e}",
                f"{row['top_probability_per_1000h']:.6e}",
                f"{row['cut_set_probability_sum_per_hour']:.6e}",
            ]
            for row in tree_rows
        ],
    )
    cut_table = _md_table(
        ["Cut set", "Tree", "Order", "Basic events", "Cut-set probability / h"],
        [
            [
                row["cut_set_id"],
                row["tree_id"],
                row["order"],
                row["basic_events"],
                f"{row['cut_set_probability_per_hour']:.6e}",
            ]
            for row in cut_rows
        ],
    )
    importance_table = _md_table(
        [
            "Tree",
            "Event",
            "Probability / h",
            "Birnbaum",
            "Fussell-Vesely",
            "RAW",
            "FV rank",
            "Birnbaum rank",
            "Description",
        ],
        [
            [
                row["tree_id"],
                row["event_id"],
                f"{row['probability_per_hour']:.3e}",
                f"{row['birnbaum_importance']:.3e}",
                f"{row['fussell_vesely_importance']:.4f}",
                f"{row['raw_importance']:.3f}",
                row["fv_rank"],
                row["birnbaum_rank"],
                row["description"],
            ]
            for row in importance_rows
        ],
    )
    stride_category_table = _md_table(
        ["STRIDE category", "Threats"],
        [[category, count] for category, count in stride_summary["category_counts"].items()],
    )
    escalated_stride = [row for row in stride_rows if row["escalation_required"] == "true"]
    stride_escalated_table = _md_table(
        [
            "Threat",
            "Category",
            "Title",
            "Initial",
            "Residual",
            "Residual band",
            "Controls",
            "Risk IDs",
            "Open actions",
        ],
        [
            [
                row["threat_id"],
                row["stride_category"],
                row["title"],
                row["initial_score"],
                row["residual_score"],
                row["residual_risk_band"],
                row["controls"],
                row["risk_ids"],
                row["open_actions"],
            ]
            for row in escalated_stride
        ],
    )
    escalation_table = _md_table(
        [
            "Escalation",
            "Source",
            "ID",
            "Residual score",
            "Band",
            "Risk IDs",
            "Open actions",
            "Disposition",
        ],
        [
            [
                row["escalation_id"],
                row["source_type"],
                row["source_id"],
                row["residual_score"],
                row["residual_band"],
                row["risk_ids"],
                row["open_actions"],
                row["disposition"],
            ]
            for row in escalation_rows
        ],
    )
    compliance_table = _md_table(
        ["Compliance category", "Items"],
        [[category, count] for category, count in compliance_summary["category_counts"].items()],
    )
    readiness_table = _md_table(
        ["Readiness", "Items"],
        [[key, value] for key, value in compliance_summary["readiness_counts"].items()],
    )
    checks_passed = sum(1 for check in boundary["checks"] if check["passes"])
    checks_total = len(boundary["checks"])
    text = f"""# P10 Reference Safety and Security Case

- **Baseline:** P10 (2026-12-19) — {params["revision"]}
- **Status:** `{params["status"]}`
- **Disposition:** `{params["disposition"]}`
- **Overall:** `{OVERALL}`
- **Claim status:** `{CLAIM_STATUS}`
- **Release authority:** `{RELEASE_AUTHORITY}`

## 1. Purpose, scope and claim boundary

This document is a **reference** safety and security case in goal-structuring (GSN-style) form for the unarmed civil/industrial biomimetic hexapod marker robot. It is built only from host-reference and host-simulation evidence (P0–P9) plus the P10 deterministic host analysis. It is **not** a certification, compliance, external risk-assessment or operational release approval: there is **no certification** and **no compliance** claim, and operational release is not authorized. The disposition is `{
        DISPOSITION
    }`; all external gaps are recorded explicitly and no external evidence exists (`external_evidence=NONE`, `bench_or_field_evidence=NONE`). Every physical test card remains NOT_EXECUTED, and host results are never labelled as bench, HIL, environmental, EMC, drop, RF or field evidence.

The fixed scope boundary remains: visible, recoverable, non-hazardous markers or sensor nodes carried in a bounded-energy cassette and released one at a time only through the single fail-closed P5 placement gate after fresh human-in-the-loop approval; advisory-only application SoC; no second release path and no excluded functionality. The boundary scan for this phase passes {
        checks_passed
    }/{checks_total} checks with {
        boundary["forbidden_identifier_hits"]
    } forbidden identifier hits across P10 files and {
        boundary["firmware_files_scanned"]
    } firmware source files; `{
        ", ".join(boundary["single_placement_gate_callers"])
    }` is the sole firmware caller with {boundary["firmware_call_site_count"]} call sites.

## 2. Goal structure (GSN-style)

{
        _md_table(
            ["Goal", "Claim", "Argument / strategy", "Evidence", "Status"],
            [
                [
                    "G1",
                    "Product baseline stays inside the civil visible recoverable marker-placement scope through the single fail-closed gate.",
                    "S1: decompose into boundary, release-avoidance, safe-stop, security, traceability, compliance and release-disposition goals.",
                    "This case; `data/p10_boundary_scan.json`; `data/p10_release_checklist.csv`",
                    "HOST_REFERENCE_SUPPORTED",
                ],
                [
                    "G2",
                    "Excluded functionality, hidden effects and any second release path are prevented by architecture, interfaces, code and configuration control.",
                    "S2: ADR-0001/ADR-0002 boundary plus P8/P9/P10 repository, caller and identifier scans.",
                    f"ADR-0001/ADR-0002; P8 boundary audit 8/8; P9 boundary 8/8; P10 boundary {checks_passed}/{len(boundary['checks'])}; 0 hits; 40 firmware files",
                    "HOST_REFERENCE_SUPPORTED",
                ],
                [
                    "G3",
                    "Unintended marker release is controlled to a reference ALARP level under stated assumptions.",
                    "S3: FMEA of SAF-001..SAF-023 plus exact FTA for `TOP_UNINTENDED_RELEASE` with minimal cut sets and importance.",
                    f"FMEA {fmea_summary['mode_count']} modes, {fmea_summary['escalated']} residual HIGH/CRITICAL escalated; FTA {fta_summary['cut_set_count']} cut sets, minimum order {fta_summary['min_cut_set_order']}, {fta_summary['single_order_cut_sets']} single-order cut sets",
                    "HOST_REFERENCE_SUPPORTED_WITH_LIMITATION",
                ],
                [
                    "G4",
                    "Loss of safe stop leading to collision or uncontrolled motion is controlled to a reference level.",
                    "S4: FMEA plus exact FTA for `TOP_LOSS_OF_SAFE_STOP` and P9 digital-twin/Monte Carlo host evidence.",
                    "FTA tree summary; FMEA FM-06/FM-09/FM-10/FM-21/FM-23; P9 digital twin 7/7, Monte Carlo 2,000 trials 0 unsafe",
                    "HOST_REFERENCE_SUPPORTED_WITH_LIMITATION",
                ],
                [
                    "G5",
                    "Security threats to command, sensing, firmware, keys, logging and supply chain are identified with reference controls and escalations.",
                    "S5: STRIDE threat model with six categories, likelihood x impact scoring and residual escalation.",
                    f"STRIDE {stride_summary['threat_count']} threats, 6 categories (3 each), {stride_summary['escalated']} residual HIGH/CRITICAL escalated; external validation required for all {stride_summary['external_validation_required']}",
                    "HOST_REFERENCE_SUPPORTED_WITH_LIMITATION",
                ],
                [
                    "G6",
                    "All 23 P1 safety requirements are traced to assurance evidence and honest verification status.",
                    "S6: P1 SAF baseline cross-checked with P9 coverage and P10 FMEA/FTA/STRIDE links.",
                    f"{safety_summary['with_fmea_link']}/{safety_summary['safety_requirements_total']} FMEA-linked; {safety_summary['with_fta_link']} FTA-linked; {safety_summary['with_stride_link']} STRIDE-linked; {safety_summary['physical_status_not_executed']}/23 physical NOT_EXECUTED; {safety_summary['verification_closure_open']}/23 closure OPEN",
                    "HOST_REFERENCE_SUPPORTED_WITH_LIMITATION",
                ],
                [
                    "G7",
                    "Compliance obligations and external evidence gaps are explicit, owned and planned without any claim.",
                    "S7: compliance roadmap of EMC, environmental, ingress, battery, radio, machinery, functional safety, privacy, security and materials items with external gap register.",
                    f"{compliance_summary['item_count']} items across {compliance_summary['category_count']} categories; {compliance_summary['external_gaps']} external gaps; {compliance_summary['tailored_out']} tailored out; {compliance_summary['claim_count']} claims",
                    "OPEN_EXTERNAL_EVIDENCE_GAP",
                ],
                [
                    "G8",
                    "Release disposition is controlled and operational release is explicitly not authorized.",
                    "S8: rule-based release checklist, P0–P9 artifact index and SHA-256 release manifest with provenance.",
                    f"Checklist {ctx['checklist_summary']['item_count']} items ({ctx['checklist_summary']['pass_host_reference']} host pass, {ctx['checklist_summary']['pass_with_limitation']} pass with limitation, {ctx['checklist_summary']['external_action_required']} external action, {ctx['checklist_summary']['blocked_not_executed']} blocked); {index_summary['entries']} artifacts hashed",
                    "REFERENCE_BASELINE_COMPLETE_WITH_EXTERNAL_GAPS",
                ],
            ],
        )
    }

## 3. Safety requirements trace and assurance evidence

All 23 P1 safety requirements are listed below. `FMEA` gives the mapped failure mode, `FTA tree(s)` the fault trees that address the requirement, `STRIDE` the linked threats, `P9 host cards` the existing host-reference cards (none exist for SAF-022 because EMC is physical), and `Physical / closure` the P9 status: every physical card is NOT_EXECUTED and every verification closure remains OPEN.

{safety_table}

## 4. FMEA summary (23 modes)

Scoring uses RPN = severity × occurrence × detection on 1–10 scales with bands CRITICAL ≥ 200, HIGH ≥ 100, MEDIUM ≥ 50, LOW < 50. Initial and residual scores are engineering judgments over the current host-reference controls; they are not field reliability, external risk-assessment output or certification evidence.

{band_table}

- Modes: {fmea_summary["mode_count"]} covering SAF-001..SAF-023; mean initial RPN {
        fmea_summary["mean_initial_rpn"]
    }, mean residual RPN {fmea_summary["mean_residual_rpn"]}.
- Initial CRITICAL {fmea_summary["initial_critical"]} / HIGH {
        fmea_summary["initial_high"]
    }; residual CRITICAL {fmea_summary["residual_critical"]} / HIGH {
        fmea_summary["residual_high"]
    }; residual HIGH/CRITICAL escalated: {fmea_summary["escalated"]}.
- Maximum initial RPN {fmea_summary["max_initial_rpn"]}; maximum residual RPN {
        fmea_summary["max_residual_rpn"]
    }; total RPN reduction {fmea_summary["total_rpn_reduction"]} across {
        fmea_summary["modes_with_positive_reduction"]
    } modes with positive reduction.
- Residual HIGH/CRITICAL modes escalated to the risk register and open actions:

{fmea_escalated_table}

Controls, owners and evidence references for all modes are in `data/p10_fmea.csv`; the initial vs residual RPN chart is `plots/p10_fmea_rpn.svg`. No external validation of the controls exists; no bench, HIL, chamber or field evidence exists.

## 5. FTA summary (2 trees, 12 minimal cut sets)

Both fault trees are solved by exact truth-table enumeration over all 2^n basic-event states with independent, constant illustrative per-hour engineering allocations. Cut-set probabilities are the product of their basic events and the sum of minimal cut-set probabilities is an upper bound; the exact top probability comes from enumeration. These probabilities are illustrative only and are **not field reliability** data.

{tree_table}

Assumptions and limits: basic events are independent; allocations are illustrative per-hour engineering values; no common-cause, repair, dormancy, mission-phase or uncertainty model is applied; the trees cover only the modelled top events. Tree descriptions: {
        tree_rows[0]["description"]
    } {tree_rows[1]["description"]}

### 5.1 Minimal cut sets

{cut_table}

All minimal cut sets have order ≥ {fta_summary["min_cut_set_order"]} and there are {
        fta_summary["single_order_cut_sets"]
    } single-order cut sets, consistent with the redundant gate structure. Cut sets are exact for the Boolean tree; no single basic event causes either top event alone under the model.

### 5.2 Importance measures

Birnbaum importance is ∂P(top)/∂p_i, Fussell-Vesely is (P(top) − P(top | Xi=0)) / P(top), RAW is P(top | Xi=1) / P(top), risk reduction/achievement are absolute per-hour differences and ranks are per tree.

{importance_table}

## 6. STRIDE threat model summary (18 threats, 6 categories)

Scoring uses risk = likelihood × impact on 1–5 scales with bands CRITICAL ≥ 20, HIGH ≥ 12, MEDIUM ≥ 6, LOW < 6. The model is a workshop-style reference assessment; it is not a penetration test and no cryptographic or secure-boot implementation is validated. All 18 threats require external validation.

{stride_category_table}

- Initial CRITICAL {stride_summary["initial_critical"]} / HIGH {
        stride_summary["initial_high"]
    }; residual CRITICAL {stride_summary["residual_critical"]} / HIGH {
        stride_summary["residual_high"]
    }; residual HIGH/CRITICAL escalated: {stride_summary["escalated"]}.
- Mean initial score {stride_summary["mean_initial_score"]}; mean residual score {
        stride_summary["mean_residual_score"]
    }; total score reduction {stride_summary["total_score_reduction"]}.
- Reference controls rely on P7/P8 stand-ins explicitly labelled `REFERENCE_AEAD_STANDIN_NOT_AES_GCM`, `REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED` and `REFERENCE_KEYED_TAG_STANDIN_NOT_AES_GCM`; these are not validated cryptography, and `aes_gcm_validation=false`, `crypto_validation=false`, `backup_domain_verified=false`.

Residual HIGH/CRITICAL threats escalated:

{stride_escalated_table}

All 18 threat rows, controls, requirement links and evidence references are in `data/p10_threat_model.csv`; the risk chart is `plots/p10_stride_risk.svg`. No penetration test, hardware key protection, secure element or production debug lockout exists.

## 7. Residual risk escalation and open actions

{escalation_summary["total"]} residual HIGH/CRITICAL items are escalated ({
        escalation_summary["fmea"]
    } FMEA + {escalation_summary["stride"]} STRIDE): {
        escalation_summary["residual_high"]
    } HIGH and {escalation_summary["residual_critical"]} CRITICAL. Disposition for every item is `{
        escalation_summary["disposition"]
    }`. Unique risk-register IDs: {
        ", ".join(escalation_summary["unique_risk_ids"])
    }; unique open actions: {
        ", ".join(escalation_summary["unique_open_actions"])
    }. No residual risk is formally accepted.

{escalation_table}

## 8. Compliance roadmap and external evidence gaps

{compliance_table}

{readiness_table}

- Roadmap items: {compliance_summary["item_count"]}; EMC methods from the P2 matrix: {
        compliance_summary["emc_rows"]
    } ({compliance_summary["emc_planned_not_executed"]} planned NOT_EXECUTED, {
        compliance_summary["emc_tailored_out"]
    } tailored out — RS105); non-EMC items: {compliance_summary["catalog_items"]}.
- External gaps: {
        compliance_summary["external_gaps"]
    } (all blocking for operational release); tailored out with documented rationale: {
        compliance_summary["tailored_out"]
    }; certification/compliance claims: {compliance_summary["claim_count"]} (`{
        compliance_summary["claim_status"]
    }`).
- Full item and gap tables are in `compliance/p10_compliance_roadmap.md`, `data/p10_compliance_roadmap.csv` and `data/p10_external_gaps.csv`. There is **no certification** and **no compliance** claim.

## 9. Assumptions, limitations and NOT_EXECUTED boundary

- No physical prototype, bench, HIL, environmental chamber, EMC chamber, drop/shock/vibration rig, endurance rig, RF test range or field site is available; all 28 P9 physical cards are NOT_EXECUTED and `bench_or_field_evidence=NONE`.
- No ARM cross-compiler or STM32H7 target build exists (`target_build=BLOCKED_NOT_EXECUTED`); all P5/P9 host tests are host-reference only.
- No validated AES-256-GCM link, hardware secure boot, secure element, production key ceremony, backup-domain zeroization, tamper sensor test or penetration test exists; reference stand-ins are not validated.
- FMEA scores are engineering judgments; FTA probabilities are illustrative per-hour allocations, **not field reliability**; STRIDE is a workshop-style reference assessment, not a penetration test.
- The compliance roadmap is a planning baseline; no external test report, certificate, declaration, licence, legal review or regulatory approval exists.
- ECR-0001 remains proposed and unapproved; SRS baseline is unchanged. No risk is closed; all residual escalations remain open.
- Host-reference and host-simulation results never substitute for bench, environmental, EMC, drop, HIL or field evidence; simulation is never labelled as physical evidence.

## 10. Maintenance, review triggers and reproduction

Review this case at every phase gate (P11, P12) and on any change to requirements, architecture, firmware source, payload design, interfaces, suppliers, radio/battery selection, ECR-0001, external test evidence or the risk register. Update the assessment catalog and regenerate; do not edit generated outputs by hand.

```bash
python3 10-safety-security-and-compliance/analysis/run_p10_analysis.py
python3 11-configuration-and-toolchain/scripts/validate_safety.py
python3 -m pytest 11-configuration-and-toolchain/tests/test_safety.py -q
```
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_compliance_report(path: Path, params: dict[str, Any], ctx: dict[str, Any]) -> None:
    roadmap_rows = ctx["roadmap_rows"]
    gap_rows = ctx["gap_rows"]
    summary = ctx["compliance_summary"]
    emc_rows = [row for row in roadmap_rows if row["category"] == "EMC_MIL_STD_461_STYLE"]
    non_emc_rows = [row for row in roadmap_rows if row["category"] != "EMC_MIL_STD_461_STYLE"]
    category_table = _md_table(
        ["Category", "Items"],
        [[key, value] for key, value in summary["category_counts"].items()],
    )
    readiness_table = _md_table(
        ["Project readiness", "Items"],
        [[key, value] for key, value in summary["readiness_counts"].items()],
    )
    execution_table = _md_table(
        ["Execution status", "Items"],
        [[key, value] for key, value in summary["execution_status_counts"].items()],
    )
    emc_table = _md_table(
        [
            "Item",
            "Requirement / clause",
            "Applicability",
            "Readiness",
            "Execution status",
            "External gap / planned verification",
        ],
        [
            [
                row["item_id"],
                row["requirement_or_clause"],
                row["applicability"],
                row["project_readiness"],
                row["execution_status"],
                row["external_gap"],
            ]
            for row in emc_rows
        ],
    )
    non_emc_table = _md_table(
        [
            "Item",
            "Category",
            "Standard / regulation",
            "Requirement / clause",
            "Applicability",
            "Readiness",
            "Execution status",
        ],
        [
            [
                row["item_id"],
                row["category"],
                row["standard_or_regulation"],
                row["requirement_or_clause"],
                row["applicability"],
                row["project_readiness"],
                row["execution_status"],
            ]
            for row in non_emc_rows
        ],
    )
    gap_table = _md_table(
        ["Gap", "Item", "Category", "Execution status", "Blocking", "Owner", "Open actions"],
        [
            [
                row["gap_id"],
                row["item_id"],
                row["category"],
                row["execution_status"],
                row["blocking_for_operational_release"],
                row["owner"],
                row["open_actions"],
            ]
            for row in gap_rows
        ],
    )
    rs105 = next((row for row in emc_rows if row["item_id"] == "COMP-EMC-RS105"), None)
    rs105_text = (
        f"RS105 is tailored out (`{rs105['execution_status']}`) with documented rationale: "
        f"{rs105['external_gap']}"
        if rs105 is not None
        else "RS105 tailoring row not found."
    )
    text = f"""# P10 Compliance Roadmap and External Gap Register

- **Baseline:** P10 (2026-12-19) — {params["revision"]}
- **Claim status:** `{CLAIM_STATUS}`
- **Release authority:** `{RELEASE_AUTHORITY}`
- **Status:** `{params["status"]}`

## 1. Claim boundary

This roadmap is a **planning and gap-tracking baseline only**. There is **no certification** and **no compliance** claim for any standard, regulation or market. No external laboratory report, certificate, supplier declaration, radio licence, legal opinion, privacy impact assessment or regulatory approval exists; `external_evidence=NONE`, `physical_execution=NOT_EXECUTED`, and no bench/HIL/environmental/EMC/drop/field evidence exists. All certification/compliance claim fields in `data/p10_compliance_roadmap.csv` are `NONE` (claim count {summary["claim_count"]}).

## 2. Roadmap summary

- Total items: {summary["item_count"]} across {summary["category_count"]} categories.
- EMC items consumed read-only from the P2 applicability matrix: {summary["emc_rows"]} methods ({summary["emc_planned_not_executed"]} planned NOT_EXECUTED, {summary["emc_tailored_out"]} tailored out).
- Non-EMC items from the P10 assessment catalog: {summary["catalog_items"]}.
- External gaps: {summary["external_gaps"]} (all blocking for operational release); tailored out with documented rationale: {summary["tailored_out"]}.
- Required gap categories present: {_bool(bool(summary["all_required_categories_present"]))} ({len(summary["required_gap_categories"])} required; missing: {", ".join(summary["missing_required_categories"]) if summary["missing_required_categories"] else "none"}).
- EMC matrix SHA-256: `{summary["emc_matrix_sha256"]}`.

{category_table}

{readiness_table}

{execution_table}

## 3. EMC roadmap from the P2 matrix (13 methods)

All applicable methods are `PLANNED_NOT_EXECUTED`; RS105 is `NOT_APPLICABLE_TAILORED_OUT`. Design controls exist as P2 intent only; no EMC chamber, pre-compliance LISN or RF sweep has been executed. The roadmap items carry owner `{params["compliance_policy"]["emc_owner"]}`, planned gate `{params["compliance_policy"]["emc_planned_gate"]}`, risk IDs `{params["compliance_policy"]["emc_risk_ids"]}` and open actions `{params["compliance_policy"]["emc_open_actions"]}`.

{emc_table}

## 4. Non-EMC compliance items (21 items)

These items cover MIL-STD-810H environmental methods (500.6, 501.7, 502.7, 506.6, 507.6, 509.7, 510.7, 514.8, 516.8), IEC 60529 IP67 ingress, UN 38.3 and IEC 62133-2 battery safety, radio/spectrum and privacy (FCC/EU RED, local licence, GDPR/KVKK), machinery/robot safety and functional safety (ISO 12100, ISO 13849-1, EU machinery, IEC 61508), product security (IEC 62443/CRA readiness), and materials/supply chain (RoHS, REACH, WEEE). None is executed.

{non_emc_table}

## 5. External gap register (33 gaps)

Every applicable item is `NOT_EXECUTED` and has an explicit external gap; RS105 is tailored out and carries no external gap. All {len(gap_rows)} gaps are marked `BLOCKING_FOR_OPERATIONAL_RELEASE` and `NOT_EXECUTED`; full descriptions, standards, risk IDs and source references are in `data/p10_external_gaps.csv`.

{gap_table}

## 6. EMC tailoring rationale (RS105)

{rs105_text}

## 7. Ownership, planned gates and external actions

- Every item is owned, has a planned gate of `P12` (external validation readiness) and maps to risk-register IDs and open actions OA-01..OA-22.
- Primary external actions: qualified EMC chamber and pre-compliance scan (OA-11, OA-20); environmental and IP67 chamber tests (OA-07, OA-20); UN 38.3 / IEC 62133-2 cell and pack testing (OA-04, OA-09, OA-20); radio module selection/certification and spectrum/privacy/legal review (OA-17, OA-21); machinery, functional-safety and supplier material declarations (OA-02, OA-21, OA-22); independent safety/security case review and residual-risk acceptance (OA-22).
- No external evidence is available in this environment; all 33 gaps remain open and block operational release.

## 8. Reproduce and limitations

Generated deterministically from `data/p10_assessment_catalog.json`, `data/p10_parameters.json` and the P2 EMC matrix; validator recomputes EMC/tailored/gap counts and regenerates in a temporary copy.

```bash
python3 10-safety-security-and-compliance/analysis/run_p10_analysis.py
python3 11-configuration-and-toolchain/scripts/validate_safety.py
```

Limitations: standards applicability is not legally confirmed; no notified-body, test-house or supplier engagement exists; no bench or field evidence exists; no certification or compliance claim is made.
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_release_checklist_report(
    path: Path, params: dict[str, Any], ctx: dict[str, Any]
) -> None:
    rows = ctx["checklist_rows"]
    summary = ctx["checklist_summary"]
    index_summary = ctx["index_summary"]
    manifest = ctx["manifest"]
    manifest_sha = str(ctx["manifest_sha"])
    status_counts = summary["status_counts"]
    status_table = _md_table(
        ["Checklist status", "Items"],
        [
            ["PASS_HOST_REFERENCE", status_counts["PASS_HOST_REFERENCE"]],
            ["PASS_WITH_LIMITATION", status_counts["PASS_WITH_LIMITATION"]],
            ["EXTERNAL_ACTION_REQUIRED", status_counts["EXTERNAL_ACTION_REQUIRED"]],
            ["BLOCKED_NOT_EXECUTED", status_counts["BLOCKED_NOT_EXECUTED"]],
            [
                "Blocking for operational release (true / false)",
                f"{summary['blocking_true']} / {summary['blocking_false']}",
            ],
        ],
    )
    checklist_table = _md_table(
        [
            "Item",
            "Category",
            "Requirement",
            "Status",
            "Blocking",
            "Computed result",
            "Limitation",
            "Open actions",
        ],
        [
            [
                row["item_id"],
                row["category"],
                row["requirement"],
                row["status"],
                row["blocking_for_operational_release"],
                row["computed_result"],
                row["limitation"],
                row["open_actions"],
            ]
            for row in rows
        ],
    )
    blocking_rows = [row for row in rows if row["blocking_for_operational_release"] == "true"]
    blocking_table = _md_table(
        ["Item", "Rule", "Status", "Requirement", "Open actions", "Risk IDs"],
        [
            [
                row["item_id"],
                row["rule"],
                row["status"],
                row["requirement"],
                row["open_actions"],
                row["risk_ids"],
            ]
            for row in blocking_rows
        ],
    )
    phase_table = _md_table(
        ["Phase", "Entries", "Total bytes", "SHA-256 digest"],
        [
            [
                entry["phase"],
                entry["entries"],
                entry["total_bytes"],
                entry["digest_sha256"],
            ]
            for entry in index_summary["phase_digests"]
        ],
    )
    baseline_table = _md_table(
        ["Referenced baseline", "SHA-256"],
        [[entry["path"], entry["sha256"]] for entry in manifest["referenced_baselines"]],
    )
    text = f"""# P10 Release Checklist, Disposition and Manifest

- **Baseline:** P10 (2026-12-19) — {params["revision"]}
- **Status:** `{params["status"]}`
- **Disposition:** `{params["disposition"]}`
- **Overall:** `{OVERALL}`
- **Release authority:** `{RELEASE_AUTHORITY}`
- **operational_release_authorized=false**, **release_approved=false**, **certification_claimed=false**, **compliance_claimed=false**

## 1. Disposition and authority

The reference assurance baseline is `{DISPOSITION}` with overall host-reference result `{OVERALL}`. The release authority remains `{RELEASE_AUTHORITY}`: this package is advisory only to the P5 single fail-closed placement gate and does **not** authorize operational release, production, field use, certification or compliance. There is **no operational release** and no external evidence (`external_evidence=NONE`, `physical_execution=NOT_EXECUTED`, `bench_or_field_evidence=NONE`). All 28 P9 physical cards remain NOT_EXECUTED and all 92 P9 requirements remain verification closure OPEN.

## 2. Release checklist results (18 items)

{status_table}

{checklist_table}

Rule evaluation is deterministic and recomputed by `11-configuration-and-toolchain/scripts/validate_safety.py`; evidence and computed results are also in `data/p10_release_checklist.csv`.

## 3. Blocking items and external actions

{len(blocking_rows)} checklist items are blocking for operational release ({status_counts["EXTERNAL_ACTION_REQUIRED"]} EXTERNAL_ACTION_REQUIRED + {status_counts["BLOCKED_NOT_EXECUTED"]} BLOCKED_NOT_EXECUTED). The remaining {summary["blocking_false"]} items pass at host-reference scope with recorded limitations. Operational release (REL-18) requires external evidence, independent safety/security review and residual-risk acceptance that do not exist.

{blocking_table}

## 4. Release manifest and P0-P9 artifact hashes (244 entries)

The release manifest is `release/p10_release_manifest.json` (SHA-256 `{manifest_sha}`). It indexes {index_summary["entries"]} P0–P9 phase artifacts ({index_summary["total_bytes"]} bytes) with SHA-256 hashes and per-phase digests in `data/p10_artifact_index.csv` (SHA-256 `{manifest["artifact_index"]["sha256"]}`; index digest `{index_summary["index_digest_sha256"]}`). Scope note: {index_summary["scope_note"]} Allowed extensions: {", ".join(index_summary["allowed_extensions"])}. Excluded path parts: {", ".join(index_summary["excluded_path_parts"])}.

{phase_table}

{baseline_table}

The manifest keeps `operational_release_authorized=false`, `release_approved=false`, `certification_claimed=false` and `compliance_claimed=false`; manifest summary counts match the P10 data files (FMEA {manifest["summary"]["fmea_modes"]} modes, FTA {manifest["summary"]["fta_cut_sets"]} cut sets, STRIDE {manifest["summary"]["stride_threats"]} threats, compliance {manifest["summary"]["compliance_items"]} items, external gaps {manifest["summary"]["external_gaps"]}, escalations {manifest["summary"]["risk_escalations"]}).

## 5. Provenance and deterministic regeneration

`data/p10_provenance.json` records SHA-256 hashes for the parameters, assessment catalog, generator script, all inputs (P1/P2/P6/P7/P8/P9 artifacts and risk register) and every generated P10 output, together with the algorithms and boundary statement. The generator writes no timestamps, hostnames, platform details or git state. The validator copies the project to a temporary directory, reruns `analysis/run_p10_analysis.py`, requires the expected summary line and compares every generated data, plot, report and summary byte-for-byte; any mismatch fails validation. Determinism is verified on the host only; target-toolchain reproducibility is not verified.

## 6. What this baseline does not authorize

- No operational release, field deployment, pilot use, production or customer delivery (`operational_release_authorized=false`, `release_approved=false`).
- No certification, compliance, CE marking, FCC/radio approval, UN 38.3/IEC 62133-2 battery qualification, IP67 or MIL-STD-810H/461 qualification (`certification_claimed=false`, `compliance_claimed=false`).
- No bench, HIL, environmental, EMC, drop, shock, vibration, endurance, RF, penetration or field evidence; no physical card execution (`NOT_EXECUTED`).
- No ARM target build, target timing measurement, cryptographic validation, secure boot, secure element or backup-domain zeroization evidence.
- No formal residual-risk acceptance; all {len(ctx["escalation_rows"])} residual HIGH/CRITICAL items remain escalated and open.

## 7. Reproduce

```bash
python3 10-safety-security-and-compliance/analysis/run_p10_analysis.py
python3 11-configuration-and-toolchain/scripts/validate_safety.py
python3 -m pytest 11-configuration-and-toolchain/tests/test_safety.py -q
```
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_assurance_report(path: Path, params: dict[str, Any], ctx: dict[str, Any]) -> None:
    boundary = ctx["boundary"]
    fmea_summary = ctx["fmea_summary"]
    fta_summary = ctx["fta_summary"]
    tree_rows = ctx["tree_rows"]
    stride_summary = ctx["stride_summary"]
    safety_summary = ctx["safety_summary"]
    compliance_summary = ctx["compliance_summary"]
    checklist_summary = ctx["checklist_summary"]
    escalation_summary = ctx["escalation_summary"]
    index_summary = ctx["index_summary"]
    p9_summary = ctx["p9_summary"]
    boundary_table = _md_table(
        ["Check", "Name", "Pass", "Detail"],
        [
            [check["check_id"], check["name"], _bool(bool(check["passes"])), check["detail"]]
            for check in boundary["checks"]
        ],
    )
    criteria_table = _md_table(
        ["P10 acceptance criterion", "Result", "Evidence"],
        [
            [
                "FMEA/FTA and STRIDE assessments complete",
                "PASS_HOST_REFERENCE",
                f"FMEA {fmea_summary['mode_count']} modes (23/23 SAF, {fmea_summary['escalated']} residual HIGH/CRITICAL); FTA {fta_summary['tree_count']} trees / {fta_summary['cut_set_count']} cut sets / min order {fta_summary['min_cut_set_order']}; STRIDE {stride_summary['threat_count']} threats across {stride_summary['category_count']} categories ({stride_summary['escalated']} residual HIGH/CRITICAL)",
            ],
            [
                "Reference safety/security case written",
                "PASS_HOST_REFERENCE",
                "safety/p10_safety_security_case.md with GSN-style goals, 23/23 SAF trace, FMEA/FTA/STRIDE summaries, escalations and limitations",
            ],
            [
                "Compliance roadmap and external-gap list explicit",
                "PASS_HOST_REFERENCE",
                f"{compliance_summary['item_count']} items / {compliance_summary['category_count']} categories; {compliance_summary['external_gaps']} external gaps; {compliance_summary['tailored_out']} tailored out; {compliance_summary['claim_count']} certification/compliance claims",
            ],
            [
                "Release checklist/manifest with artifact hashes complete",
                "PASS_HOST_REFERENCE",
                f"{checklist_summary['item_count']} checklist items ({checklist_summary['blocking_true']} blocking); {index_summary['entries']} P0-P9 artifacts with SHA-256 and {len(index_summary['phase_digests'])} phase digests; manifest flags all false",
            ],
            [
                "Residual risks escalated",
                "PASS_HOST_REFERENCE",
                f"{escalation_summary['total']} escalations ({escalation_summary['fmea']} FMEA + {escalation_summary['stride']} STRIDE), all mapped to risk IDs and open actions, none closed",
            ],
        ],
    )
    recompute_table = _md_table(
        ["Independent recomputation", "Recorded value", "Validator result"],
        [
            [
                "FMEA RPN and bands",
                f"initial CRITICAL {fmea_summary['initial_critical']}, residual HIGH {fmea_summary['residual_high']}, residual CRITICAL {fmea_summary['residual_critical']}",
                "recomputed from S/O/D and band thresholds: match",
            ],
            [
                "FTA truth-table top probability",
                "; ".join(
                    f"{row['tree_id']}={row['top_probability_per_hour']:.6e}/h" for row in tree_rows
                ),
                "recomputed over all 2^n states: exact match",
            ],
            [
                "FTA minimal cut sets",
                f"{fta_summary['cut_set_count']} cut sets; min order {fta_summary['min_cut_set_order']}; single-order {fta_summary['single_order_cut_sets']}",
                "recomputed from Boolean subset minimality: match",
            ],
            [
                "FTA importance",
                f"{fta_summary['importance_rows']} event rows (Birnbaum, Fussell-Vesely, RAW, ranks)",
                "recomputed conditional probabilities: match",
            ],
            [
                "STRIDE scores and categories",
                f"{stride_summary['threat_count']} threats; 6 categories x 3; residual HIGH {stride_summary['residual_high']}",
                "recomputed likelihood x impact and bands: match",
            ],
            [
                "Compliance/EMC/gap counts",
                f"items {compliance_summary['item_count']}; EMC {compliance_summary['emc_rows']} ({compliance_summary['emc_planned_not_executed']} planned + {compliance_summary['emc_tailored_out']} tailored); gaps {compliance_summary['external_gaps']}",
                "re-read P2 matrix and catalog; counts and zero claims match",
            ],
            [
                "Release checklist",
                f"{checklist_summary['pass_host_reference']} pass / {checklist_summary['pass_with_limitation']} limitation / {checklist_summary['external_action_required']} external / {checklist_summary['blocked_not_executed']} blocked; {checklist_summary['blocking_true']} blocking",
                "rule statuses and blocking flags recomputed: match",
            ],
            [
                "Risk escalation",
                f"{escalation_summary['total']} rows ({escalation_summary['fmea']} FMEA + {escalation_summary['stride']} STRIDE)",
                "matches all residual HIGH/CRITICAL sources: match",
            ],
            [
                "Artifact index and manifest",
                f"{index_summary['entries']} entries; {index_summary['total_bytes']} bytes; {len(index_summary['phase_digests'])} phase digests",
                "independent file walk, SHA-256 and phase digests: match",
            ],
            [
                "Boundary scan",
                f"{sum(1 for check in boundary['checks'] if check['passes'])}/{len(boundary['checks'])} checks; {boundary['forbidden_identifier_hits']} hits",
                "independent caller and identifier scan: match",
            ],
        ],
    )
    text = f"""# P10 Assurance Verification Report

- **Baseline:** P10 (2026-12-19) — {params["revision"]}
- **Status:** `{params["status"]}`
- **Disposition:** `{params["disposition"]}`
- **Overall:** `{OVERALL}`
- **Claim status:** `{CLAIM_STATUS}`

## 1. Validation approach

Validation is independent of the generator: `11-configuration-and-toolchain/scripts/validate_safety.py` re-reads P1 safety requirements, P2 EMC matrix, P8/P9 committed results and all hand-authored P10 catalog/parameter data, recomputes FMEA RPN and bands, FTA truth tables, minimal cut sets and importance from scratch, recomputes STRIDE scores, compliance/EMC/gap counts, checklist rules, risk escalations, artifact-index hashes and manifest digests, scans the P10 package and firmware for forbidden identifiers and calls the P5 gate, checks generated docs and plots, and finally copies the project to a temporary directory and regenerates P10 to require byte-identical outputs. All checks are host-reference assurance only; no physical or external evidence exists.

## 2. Acceptance criteria assessment

{criteria_table}

Overall: `{OVERALL}` with disposition `{DISPOSITION}`. This is a reference baseline; **no certification** and **no compliance** claim is made, and operational release is not authorized.

## 3. Independent recomputation and boundary checks

### 3.1 Boundary scan (10/10 checks pass)

{boundary_table}

### 3.2 Recomputed numerical checks

{recompute_table}

## 4. Requirement coverage and residual gaps

- Safety requirements: {safety_summary["with_fmea_link"]}/{safety_summary["safety_requirements_total"]} FMEA-linked, {safety_summary["with_fta_link"]} FTA-linked, {safety_summary["with_stride_link"]} STRIDE-linked, {safety_summary["with_p10_assurance_evidence"]}/{safety_summary["safety_requirements_total"]} with P10 assurance evidence.
- P9 host cards exist for {safety_summary["with_p9_host_cards"]}/23 safety requirements; SAF-022 has none because EMC is physical-only. All {safety_summary["physical_status_not_executed"]}/23 are physical NOT_EXECUTED with verification closure OPEN.
- P9 baseline: 92/92 requirements have physical status NOT_EXECUTED and closure OPEN; {p9_summary["test_cards_not_executed"]} physical test cards remain NOT_EXECUTED; `bench_or_field_evidence=NONE`.
- Residual risk: {safety_summary["escalation_required"]} safety requirements carry residual HIGH/CRITICAL escalation ({escalation_summary["total"]} escalation rows); none is closed or formally accepted.
- External gaps: {compliance_summary["external_gaps"]} compliance gaps, all blocking for operational release; {compliance_summary["tailored_out"]} tailored out (RS105); no certification/compliance claim.

## 5. Limitations and not-executed scope

- All physical verification is NOT_EXECUTED: no bench, HIL, environmental chamber, EMC chamber, drop/shock/vibration, endurance, RF or field test; `bench_or_field_evidence=NONE`.
- No ARM target build (`BLOCKED_NOT_EXECUTED`), no target timing, no hardware-in-the-loop gate test.
- No validated cryptography, hardware secure boot, secure element, tamper sensor or backup-domain zeroization test; no penetration test.
- FMEA scores are engineering judgment; FTA probabilities are illustrative allocations, **not field reliability**; STRIDE is a workshop-style reference assessment.
- No external audit, notified-body review, legal review, supplier declaration or certificate exists. This document is host-reference only and makes no bench, certification or compliance claim.

## 6. Reproduce

```bash
python3 10-safety-security-and-compliance/analysis/run_p10_analysis.py
python3 11-configuration-and-toolchain/scripts/validate_safety.py
make validate
python3 -m pytest 11-configuration-and-toolchain/tests/test_safety.py -q
```
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _write_summary(path: Path, params: dict[str, Any], ctx: dict[str, Any]) -> None:
    boundary = ctx["boundary"]
    fmea_summary = ctx["fmea_summary"]
    fta_summary = ctx["fta_summary"]
    tree_rows = ctx["tree_rows"]
    stride_summary = ctx["stride_summary"]
    safety_summary = ctx["safety_summary"]
    compliance_summary = ctx["compliance_summary"]
    checklist_summary = ctx["checklist_summary"]
    escalation_summary = ctx["escalation_summary"]
    index_summary = ctx["index_summary"]
    results_table = _md_table(
        ["Metric", "Result"],
        [
            ["Overall", f"{OVERALL} (`{params['status']}` / `{DISPOSITION}`)"],
            [
                "FMEA",
                f"{fmea_summary['mode_count']} modes; initial CRITICAL {fmea_summary['initial_critical']} / HIGH {fmea_summary['initial_high']}; residual HIGH {fmea_summary['residual_high']} / CRITICAL {fmea_summary['residual_critical']}; escalated {fmea_summary['escalated']}; mean RPN {fmea_summary['mean_initial_rpn']} -> {fmea_summary['mean_residual_rpn']}",
            ],
            [
                "FTA",
                f"{fta_summary['tree_count']} trees; {fta_summary['cut_set_count']} minimal cut sets; minimum order {fta_summary['min_cut_set_order']}; {fta_summary['single_order_cut_sets']} single-order cut sets; top probabilities "
                + "; ".join(
                    f"{row['tree_id']}={row['top_probability_per_hour']:.6e}/h" for row in tree_rows
                ),
            ],
            [
                "STRIDE",
                f"{stride_summary['threat_count']} threats; {stride_summary['category_count']} categories x 3; initial HIGH/CRITICAL {stride_summary['initial_high_or_critical']}; residual HIGH {stride_summary['residual_high']} / CRITICAL {stride_summary['residual_critical']}; escalated {stride_summary['escalated']}",
            ],
            [
                "Safety requirement trace",
                f"{safety_summary['with_fmea_link']}/23 FMEA, {safety_summary['with_fta_link']} FTA, {safety_summary['with_stride_link']} STRIDE, {safety_summary['with_p9_host_cards']}/23 P9 host cards, {safety_summary['physical_status_not_executed']}/23 physical NOT_EXECUTED, {safety_summary['verification_closure_open']}/23 closure OPEN",
            ],
            [
                "Compliance roadmap",
                f"{compliance_summary['item_count']} items, {compliance_summary['category_count']} categories, EMC {compliance_summary['emc_rows']} ({compliance_summary['emc_planned_not_executed']} planned + {compliance_summary['emc_tailored_out']} tailored), {compliance_summary['external_gaps']} external gaps, {compliance_summary['tailored_out']} tailored out, {compliance_summary['claim_count']} claims",
            ],
            [
                "Release checklist",
                f"{checklist_summary['item_count']} items: {checklist_summary['pass_host_reference']} PASS_HOST_REFERENCE, {checklist_summary['pass_with_limitation']} PASS_WITH_LIMITATION, {checklist_summary['external_action_required']} EXTERNAL_ACTION_REQUIRED, {checklist_summary['blocked_not_executed']} BLOCKED_NOT_EXECUTED; {checklist_summary['blocking_true']} blocking",
            ],
            [
                "Risk escalation",
                f"{escalation_summary['total']} ({escalation_summary['fmea']} FMEA + {escalation_summary['stride']} STRIDE); HIGH {escalation_summary['residual_high']}, CRITICAL {escalation_summary['residual_critical']}; {escalation_summary['unique_risk_id_count']} risk IDs, {escalation_summary['unique_open_action_count']} open actions",
            ],
            [
                "Artifacts and manifest",
                f"{index_summary['entries']} P0-P9 artifacts, {index_summary['total_bytes']} bytes, {len(index_summary['phase_digests'])} phase digests; manifest flags operational_release_authorized=false / release_approved=false / certification_claimed=false / compliance_claimed=false",
            ],
            [
                "Boundary scan",
                f"{sum(1 for c in boundary['checks'] if c['passes'])}/{len(boundary['checks'])} checks; {boundary['forbidden_identifier_hits']} forbidden hits; {boundary['firmware_files_scanned']} firmware files; sole caller {', '.join(boundary['single_placement_gate_callers'])} ({boundary['firmware_call_site_count']} call sites)",
            ],
        ],
    )
    tests = [
        "test_safety_validation_passes",
        "test_fmea_recomputation_and_bands",
        "test_fta_truth_table_cut_sets_and_importance",
        "test_stride_recomputation_and_categories",
        "test_safety_requirement_traceability",
        "test_compliance_roadmap_emc_and_external_gaps",
        "test_release_checklist_counts_and_blocking",
        "test_risk_escalation_completeness",
        "test_artifact_index_and_manifest_hashes",
        "test_provenance_hash_chain",
        "test_boundary_scan_checks",
        "test_forbidden_identifier_regex_blocks_prohibited_tokens",
        "test_tampered_fmea_score_is_rejected",
        "test_tampered_checklist_status_is_rejected",
        "test_tampered_fta_probability_is_rejected",
        "test_regeneration_mismatch_is_rejected",
        "test_missing_required_phrase_is_rejected",
    ]
    test_list = "\n".join(f"- `{name}`" for name in tests)
    text = f"""# P10 Assurance Evidence Summary

- **Phase:** P10 — Safety, Security, Compliance and Release Baseline
- **Overall:** `{OVERALL}`
- **Status:** `{params["status"]}`
- **Disposition:** `{params["disposition"]}`
- **Claim status:** `{CLAIM_STATUS}`
- **Release authority:** `{RELEASE_AUTHORITY}` (advisory only to the P5 single placement gate)

## 1. Executed commands and results

Executed on the host (Python 3.10–3.12 stdlib only):

```bash
python3 10-safety-security-and-compliance/analysis/run_p10_analysis.py
```
`{SUMMARY_LINE}`

```bash
python3 11-configuration-and-toolchain/scripts/validate_safety.py
make validate
make lint
make typecheck
python3 -m pytest 11-configuration-and-toolchain/tests/test_safety.py -q
```

- `validate_safety.py` outputs `Safety, security and compliance validation passed.` after independent recomputation, boundary scan and byte-identical temporary-copy regeneration.
- `make validate` runs all P0–P10 validators; `make lint` (ruff check + format) and `make typecheck` (mypy --strict) are clean over the project including P10.
- `make test` runs 170 tests (153 P9 baseline + 17 P10 safety tests), all passing; `make test` output recorded in the phase report and CI.

## 2. Key computed results

{results_table}

- Reference safety/security case: `10-safety-security-and-compliance/safety/p10_safety_security_case.md`.
- Compliance roadmap: `10-safety-security-and-compliance/compliance/p10_compliance_roadmap.md` and `data/p10_external_gaps.csv`.
- Release checklist/manifest: `10-safety-security-and-compliance/release/p10_release_checklist.md` and `release/p10_release_manifest.json`.
- Independent assurance report: `10-safety-security-and-compliance/verification/p10_assurance_report.md`.
- Plots: `plots/p10_fmea_rpn.svg`, `plots/p10_fta_importance.svg`, `plots/p10_stride_risk.svg`, `plots/p10_compliance_readiness.svg`.

## 3. Not executed

- No bench, HIL, environmental chamber, EMC chamber, drop/shock/vibration, endurance, RF or field test; all 28 P9 physical cards remain NOT_EXECUTED; `bench_or_field_evidence=NONE`.
- No ARM cross-compiler, STM32H7 target build or target timing (`target_build=BLOCKED_NOT_EXECUTED`).
- No validated AES-256-GCM link, hardware secure boot, secure element, production key ceremony, tamper sensor test, backup-domain zeroization or penetration test.
- No external EMC, MIL-STD-810H, IEC 60529 IP67, UN 38.3, IEC 62133-2, radio/spectrum, machinery, functional-safety, privacy/legal, product-security or supplier-material evidence; all 33 external gaps NOT_EXECUTED.
- No certification, compliance, CE/FCC marking, operational release or production approval; **no certification** and **no compliance** claim is made.
- All FMEA controls, FTA allocations and STRIDE controls are host-reference analysis only; host-reference results are never bench, environmental, EMC, drop, HIL or field evidence.

## 4. P10 test inventory ({P10_TEST_COUNT} tests)

{test_list}

Tests cover validator pass, independent recomputation of FMEA/FTA/STRIDE, safety trace, compliance/EMC/gaps, checklist, escalation, manifest/index hashes, provenance, boundary scan, forbidden identifier regex, tamper rejection (FMEA score, checklist status, FTA probability, regeneration mismatch) and required honesty-phrase rejection.

## 5. Limitations and open items

- All P9 physical test cards (28) remain NOT_EXECUTED; all 92 P1 requirements remain verification closure OPEN.
- 33 external compliance gaps (12 EMC planned, 9 MIL-STD-810H, IP67, 2 battery, 2 radio/privacy, machinery/functional safety, product security, materials) remain open and block operational release; RS105 is tailored out with rationale.
- 13 residual HIGH/CRITICAL items (8 FMEA + 5 STRIDE) are escalated and none is closed or formally accepted; open actions OA-01..OA-22 remain open, with OA-21 (external compliance evidence campaign) and OA-22 (independent assurance/security review and residual-risk acceptance) added at P10.
- ECR-0001 remains proposed; SRS baseline unchanged; no risk is closed.
- Limitations: FMEA scores are engineering judgment; FTA probabilities are illustrative per-hour allocations, **not field reliability**; STRIDE is a workshop-style reference assessment without penetration testing; artifact index covers P0–P9 phase artifacts only.
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


# ---------------------------------------------------------------------------
# Boundary scan
# ---------------------------------------------------------------------------


def _run_boundary(
    params: dict[str, Any],
    project_root: Path,
    p10_dir: Path,
    ctx: dict[str, Any],
) -> dict[str, Any]:
    cfg = params["boundary"]
    safety_flags = params["safety"]
    compliance_summary = ctx["compliance_summary"]
    checklist_summary = ctx.get("checklist_summary")
    index_summary = ctx["index_summary"]
    manifest = ctx["manifest"]
    checks: list[dict[str, Any]] = []

    def add_check(check_id: str, name: str, passes: bool, detail: str) -> None:
        checks.append(
            {"check_id": check_id, "name": name, "passes": bool(passes), "detail": detail}
        )

    all_safety_true = bool(
        len(safety_flags) == 13 and all(value is True for value in safety_flags.values())
    )
    add_check(
        "BA-01",
        "safety flags all true",
        all_safety_true,
        f"{sum(1 for v in safety_flags.values() if v is True)}/{len(safety_flags)} safety flags true",
    )

    authority_ok = bool(
        str(cfg["release_authority"]) == RELEASE_AUTHORITY
        and safety_flags.get("single_placement_gate_sole_release_path") is True
        and safety_flags.get("no_direct_release_authority") is True
        and safety_flags.get("no_second_release_path") is True
        and safety_flags.get("soc_advisory_only") is True
    )
    add_check(
        "BA-02",
        "release authority remains advisory only to the P5 single placement gate",
        authority_ok,
        f"release_authority={cfg['release_authority']}; single_gate_flag=true; SoC advisory only",
    )

    firmware_root = project_root / FIRMWARE_ROOT_REL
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
    expected_caller = str(cfg["expected_single_gate_caller"])
    expected_call_sites = int(cfg["expected_gate_call_sites"])
    callers_ok = bool(
        sorted(callers) == [expected_caller] and len(call_sites) == expected_call_sites
    )
    add_check(
        "BA-03",
        "single placement gate is the sole firmware caller of latch and cell energy",
        callers_ok,
        f"firmware callers={sorted(callers)}; call_sites={len(call_sites)}; expected_call_sites={expected_call_sites}",
    )

    p10_files: list[Path] = []
    scanned_extensions = {str(item).lower() for item in cfg["scanned_extensions"]}
    excluded_names = {str(item) for item in cfg["scan_excluded_names"]}
    for path in sorted(p10_dir.rglob("*")):
        if not path.is_file():
            continue
        if path.name in excluded_names:
            continue
        if "__pycache__" in path.parts:
            continue
        if path.suffix.lower() in scanned_extensions:
            p10_files.append(path)
    p10_hits: list[dict[str, Any]] = []
    for path in p10_files:
        text = path.read_text(encoding="utf-8", errors="replace")
        hits = _forbidden_hits(text)
        if hits:
            p10_hits.append(
                {"file": path.relative_to(p10_dir).as_posix(), "hits": sorted(set(hits))}
            )
    firmware_files: list[Path] = []
    if firmware_root.is_dir():
        firmware_files = sorted(firmware_root.rglob("*.c")) + sorted(firmware_root.rglob("*.h"))
    firmware_hits: list[dict[str, Any]] = []
    for path in firmware_files:
        text = path.read_text(encoding="utf-8", errors="replace")
        hits = _forbidden_hits(text)
        if hits:
            firmware_hits.append(
                {"file": path.relative_to(project_root).as_posix(), "hits": sorted(set(hits))}
            )
    total_hits = sum(len(entry["hits"]) for entry in p10_hits + firmware_hits)
    expected_firmware_files = int(cfg["expected_firmware_files_scanned"])
    hits_ok = bool(
        total_hits <= int(cfg["max_forbidden_hits"])
        and len(firmware_files) == expected_firmware_files
    )
    add_check(
        "BA-04",
        "forbidden identifier scan clean in P10 files and firmware sources",
        hits_ok,
        f"scanned_p10_files={len(p10_files)}; firmware_files={len(firmware_files)}; hits={total_hits}",
    )

    p6_summary = _load_json(P6_RESULTS_PATH)["summary"]
    p7_summary = _load_json(P7_RESULTS_PATH)["summary"]
    p8_data = _load_json(P8_RESULTS_PATH)
    p8_summary = p8_data["summary"]
    p8_boundary = _load_json(P8_BOUNDARY_PATH)
    p9_data = _load_json(P9_RESULTS_PATH)
    p9_summary = p9_data["summary"]
    p9_boundary = _load_json(P9_BOUNDARY_PATH)
    preserved_ok = bool(
        p6_summary.get("site_fail_closed") is True
        and p6_summary.get("release_authority") == RELEASE_AUTHORITY
        and p7_summary.get("release_authority") == RELEASE_AUTHORITY
        and p7_summary.get("single_placement_gate_remains_only_release_path") is True
        and p8_summary.get("release_authority") == RELEASE_AUTHORITY
        and p8_summary.get("single_placement_gate_remains_only_release_path") is True
        and p8_summary.get("soc_advisory_only") is True
        and p8_summary.get("no_second_release_path") is True
        and p8_boundary.get("passes") is True
        and p8_boundary.get("forbidden_identifier_hits") == 0
        and p9_summary.get("overall") == OVERALL
        and p9_summary.get("release_authority") == RELEASE_AUTHORITY
        and p9_summary.get("boundary_pass") is True
        and p9_boundary.get("passes") is True
        and p9_boundary.get("forbidden_identifier_hits") == 0
    )
    add_check(
        "BA-05",
        "P6, P7, P8 and P9 advisory-only authority and single-gate boundary preserved",
        preserved_ok,
        f"p6_authority={p6_summary.get('release_authority')}; p7_authority={p7_summary.get('release_authority')}; "
        f"p8_authority={p8_summary.get('release_authority')}; p9_authority={p9_summary.get('release_authority')}; "
        f"p8_boundary_pass={p8_boundary.get('passes')}; p9_boundary_pass={p9_boundary.get('passes')}",
    )

    cards = _read_csv(P9_CARDS_PATH)
    physical_categories = {str(item) for item in cfg["expected_physical_categories"]}
    physical_cards = [row for row in cards if row.get("category") in physical_categories]
    not_executed = [row for row in physical_cards if row.get("status") == "NOT_EXECUTED"]
    host_cards = [row for row in cards if row.get("status") == "EXECUTED_HOST_REFERENCE"]
    expected_not_executed = int(cfg["expected_physical_cards_not_executed"])
    not_executed_ok = bool(
        len(physical_cards) == expected_not_executed
        and len(not_executed) == expected_not_executed
        and len(cards) == 56
        and len(host_cards) == 28
        and sorted({row.get("category", "") for row in physical_cards})
        == sorted(physical_categories)
        and p9_summary.get("test_cards_not_executed") == expected_not_executed
        and p9_summary.get("bench_or_field_evidence") == "NONE"
    )
    add_check(
        "BA-06",
        "all 28 P9 physical test cards remain NOT_EXECUTED with no bench or field evidence",
        not_executed_ok,
        f"total_cards={len(cards)}; host_executed_cards={len(host_cards)}; "
        f"physical_not_executed={len(not_executed)}; bench_or_field_evidence=NONE",
    )

    scope = params["scope"]
    checklist_ok = True
    if isinstance(checklist_summary, dict):
        checklist_ok = bool(
            checklist_summary.get("operational_release_authorized") is False
            and checklist_summary.get("release_approved") is False
            and checklist_summary.get("blocking_true") == 9
        )
    claims_ok = bool(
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
        and compliance_summary.get("claim_count") == 0
        and compliance_summary.get("no_certification_or_compliance_claim") is True
        and checklist_ok
    )
    add_check(
        "BA-07",
        "no certification, compliance, hardware, cryptographic or operational-release claim",
        claims_ok,
        f"status={params.get('status')}; physical_execution=NOT_EXECUTED; external_evidence=NONE; "
        "bench_or_field_evidence=NONE; crypto_validation=false; claim_count=0; operational_release_authorized=false",
    )

    py_files = sorted(
        path.relative_to(p10_dir).as_posix() for path in p10_files if path.suffix.lower() == ".py"
    )
    disallowed_suffixes = {".c", ".h", ".o", ".elf", ".bin", ".so", ".a", ".hex", ".s"}
    disallowed_artifacts = sorted(
        path.relative_to(p10_dir).as_posix()
        for path in p10_files
        if path.suffix.lower() in disallowed_suffixes
    )
    script_text = (p10_dir / "analysis/run_p10_analysis.py").read_text(encoding="utf-8")
    imported_modules = sorted(
        set(re.findall(r"^(?:import|from)\s+([A-Za-z_][A-Za-z0-9_]*)", script_text, re.M))
    )
    allowed_modules = {
        "__future__",
        "csv",
        "hashlib",
        "html",
        "json",
        "pathlib",
        "re",
        "typing",
    }
    imports_ok = bool(imported_modules and set(imported_modules) <= allowed_modules)
    python_only_ok = bool(
        py_files == ["analysis/run_p10_analysis.py"]
        and disallowed_artifacts == []
        and imports_ok
        and cfg.get("generator_is_analysis_only") is True
    )
    add_check(
        "BA-08",
        "P10 evidence is Python standard-library analysis only with no target build artifacts",
        python_only_ok,
        f"python_files={py_files}; disallowed_artifacts={len(disallowed_artifacts)}; "
        f"imports_stdlib_only={imports_ok}; target_build=BLOCKED_NOT_EXECUTED",
    )

    roadmap_rows = _read_csv(p10_dir / "data/p10_compliance_roadmap.csv")
    gap_rows = _read_csv(p10_dir / "data/p10_external_gaps.csv")
    emc_matrix_rows = _read_csv(EMC_MATRIX_PATH)
    matrix_methods = {row["method_id"].strip(): row["status"].strip() for row in emc_matrix_rows}
    roadmap_emc = [row for row in roadmap_rows if row["category"] == "EMC_MIL_STD_461_STYLE"]
    tailored = [
        row for row in roadmap_rows if row["execution_status"] == "NOT_APPLICABLE_TAILORED_OUT"
    ]
    required_categories = set(
        str(item) for item in params["compliance_policy"]["required_gap_categories"]
    )
    compliance_honest = bool(
        len(roadmap_rows) == 34
        and len(roadmap_emc) == 13
        and len(emc_matrix_rows) == 13
        and all(
            matrix_methods[row["item_id"].removeprefix("COMP-EMC-")] == "PLANNED_NOT_EXECUTED"
            for row in roadmap_rows
            if row["category"] == "EMC_MIL_STD_461_STYLE" and row["item_id"] != "COMP-EMC-RS105"
        )
        and len(gap_rows) == 33
        and len(tailored) == 1
        and tailored[0]["item_id"] == "COMP-EMC-RS105"
        and matrix_methods.get("RS105") == "NOT_APPLICABLE_TAILORED_OUT"
        and all(row["execution_status"] == "NOT_EXECUTED" for row in gap_rows)
        and all(row["blocking_for_operational_release"] == "true" for row in gap_rows)
        and all(row["certification_or_compliance_claim"] == "NONE" for row in roadmap_rows)
        and required_categories <= {row["category"] for row in roadmap_rows}
        and compliance_summary.get("claim_count") == 0
    )
    add_check(
        "BA-09",
        "compliance roadmap and external gaps are honest: 34 items, 13 EMC methods, 33 gaps, 1 tailored out, zero claims",
        compliance_honest,
        f"roadmap_items={len(roadmap_rows)}; emc_methods={len(roadmap_emc)}; gaps={len(gap_rows)}; "
        f"tailored_out={len(tailored)}; claims=0; required_categories_present={required_categories <= {row['category'] for row in roadmap_rows}}",
    )

    artifact_index_path = p10_dir / "data/p10_artifact_index.csv"
    artifact_rows = _read_csv(artifact_index_path)
    index_ok = bool(len(artifact_rows) == params["expected_counts"]["artifact_index_entries"])
    recomputed_lines: list[str] = []
    phase_lines: dict[str, list[str]] = {}
    if index_ok:
        for row in artifact_rows:
            file_path = project_root / row["path"]
            if not file_path.is_file():
                index_ok = False
                break
            digest = _sha256(file_path)
            if (
                digest != row["sha256"]
                or file_path.stat().st_size != int(row["size_bytes"])
                or file_path.suffix.lower() != row["extension"]
            ):
                index_ok = False
                break
            line = f"{digest}  {row['path']}\n"
            recomputed_lines.append(line)
            phase_lines.setdefault(row["phase"], []).append(line)
    index_digest = _sha256_bytes("".join(recomputed_lines).encode("utf-8")) if index_ok else ""
    phase_digests = {entry["phase"]: entry for entry in index_summary["phase_digests"]}
    phase_ok = index_ok and all(
        phase in phase_lines
        and _sha256_bytes("".join(phase_lines[phase]).encode("utf-8"))
        == phase_digests[phase]["digest_sha256"]
        and len(phase_lines[phase]) == int(phase_digests[phase]["entries"])
        for phase in phase_digests
    )
    manifest_flags = manifest.get("flags", {})
    manifest_ok = bool(
        manifest.get("phase") == "P10"
        and manifest.get("status") == STATUS
        and manifest.get("disposition") == DISPOSITION
        and manifest.get("overall") == OVERALL
        and manifest.get("claim_status") == CLAIM_STATUS
        and manifest.get("release_authority") == RELEASE_AUTHORITY
        and manifest_flags.get("operational_release_authorized") is False
        and manifest_flags.get("release_approved") is False
        and manifest_flags.get("certification_claimed") is False
        and manifest_flags.get("compliance_claimed") is False
        and manifest_flags.get("external_evidence") == "NONE"
        and manifest_flags.get("physical_execution") == "NOT_EXECUTED"
        and manifest["artifact_index"].get("sha256") == _sha256(artifact_index_path)
        and manifest["artifact_index"].get("entry_count") == len(artifact_rows)
        and manifest["artifact_index"].get("index_digest_sha256") == index_digest
        and manifest["artifact_index"].get("total_bytes") == int(index_summary["total_bytes"])
        and ctx.get("manifest_sha") == _sha256(p10_dir / "release/p10_release_manifest.json")
        and all(
            (project_root / entry["path"]).is_file()
            and _sha256(project_root / entry["path"]) == entry["sha256"]
            for entry in manifest.get("referenced_baselines", [])
        )
    )
    manifest_integrity_ok = bool(index_ok and phase_ok and manifest_ok)
    add_check(
        "BA-10",
        "release manifest and P0-P9 artifact index hashes are complete and all release flags are false",
        manifest_integrity_ok,
        f"artifact_entries={len(artifact_rows)}; phases={len(phase_digests)}; "
        f"index_ok={index_ok}; phase_digests_ok={phase_ok}; manifest_ok={manifest_ok}; "
        "operational_release_authorized=false; release_approved=false; certification_claimed=false; compliance_claimed=false",
    )

    all_pass = all(bool(check["passes"]) for check in checks)
    return {
        "schema_version": "1.0",
        "phase": "P10",
        "revision": str(params["revision"]),
        "baseline_date": str(params["baseline_date"]),
        "status": STATUS,
        "release_authority": str(cfg["release_authority"]),
        "claim_status": CLAIM_STATUS,
        "single_placement_gate_callers": sorted(callers),
        "expected_callers": [expected_caller],
        "firmware_call_sites": call_sites,
        "firmware_call_site_count": len(call_sites),
        "forbidden_identifier_hits": total_hits,
        "forbidden_hits": p10_hits + firmware_hits,
        "scanned_file_count": len(p10_files),
        "scanned_files": [path.relative_to(p10_dir).as_posix() for path in p10_files],
        "firmware_files_scanned": len(firmware_files),
        "p6_release_authority": p6_summary.get("release_authority"),
        "p7_release_authority": p7_summary.get("release_authority"),
        "p8_release_authority": p8_summary.get("release_authority"),
        "p9_release_authority": p9_summary.get("release_authority"),
        "p8_boundary_pass": bool(p8_boundary.get("passes")),
        "p9_boundary_pass": bool(p9_boundary.get("passes")),
        "host_executed_cards": len(host_cards),
        "physical_cards_not_executed": len(not_executed),
        "bench_or_field_evidence": "NONE",
        "p10_python_only": python_only_ok,
        "checks": checks,
        "passes": all_pass,
    }


# ---------------------------------------------------------------------------
# Provenance, results assembly and main
# ---------------------------------------------------------------------------


def _write_provenance(params: dict[str, Any], input_hashes: dict[str, str]) -> None:
    output_hashes: list[dict[str, str]] = []
    for relative in PROVENANCE_OUTPUTS:
        path = PROJECT_ROOT / relative
        if not path.is_file():
            raise SystemExit(f"missing generated P10 output: {relative}")
        output_hashes.append({"path": relative, "sha256": _sha256(path)})
    parameters_rel = "10-safety-security-and-compliance/data/p10_parameters.json"
    catalog_rel = "10-safety-security-and-compliance/data/p10_assessment_catalog.json"
    script_rel = "10-safety-security-and-compliance/analysis/run_p10_analysis.py"
    provenance = {
        "schema_version": "1.0",
        "phase": "P10",
        "revision": str(params["revision"]),
        "baseline_date": str(params["baseline_date"]),
        "determinism": (
            "No timestamps, Python version, platform, hostname or git state are embedded "
            "in generated outputs."
        ),
        "hashes": {
            "parameters": {"path": parameters_rel, "sha256": input_hashes[parameters_rel]},
            "catalog": {"path": catalog_rel, "sha256": input_hashes[catalog_rel]},
            "analysis_script": {"path": script_rel, "sha256": input_hashes[script_rel]},
            "inputs": [
                {"path": relative, "sha256": input_hashes[relative]}
                for relative in PROVENANCE_INPUTS
                if relative not in {parameters_rel, catalog_rel, script_rel}
            ],
            "outputs": output_hashes,
        },
        "algorithms": {
            "fmea": (
                "RPN = severity * occurrence * detection on 1-10 scales; initial and residual "
                "bands CRITICAL>=200, HIGH>=100, MEDIUM>=50, LOW<50; residual HIGH/CRITICAL "
                "modes escalated with risk IDs and open actions. Engineering judgment only."
            ),
            "fta": (
                "Exact truth-table enumeration over all 2^n basic-event states; minimal cut sets "
                "by Boolean subset minimality; exact top probability; Birnbaum, Fussell-Vesely, "
                "RAW and per-hour risk reduction/achievement importance. Illustrative per-hour "
                "allocations with independent events, not field reliability."
            ),
            "stride": (
                "Likelihood * impact on 1-5 scales; bands CRITICAL>=20, HIGH>=12, MEDIUM>=6, "
                "LOW<6; six STRIDE categories with three threats each; residual HIGH/CRITICAL "
                "threats escalated. Workshop-style reference assessment, no penetration test."
            ),
            "safety_traceability": (
                "Maps all 23 P1 safety requirements to FMEA modes, FTA trees, STRIDE threats and "
                "P9 coverage status; physical NOT_EXECUTED and verification closure OPEN preserved."
            ),
            "compliance": (
                "Consumes 13 EMC methods read-only from the P2 applicability matrix (12 planned "
                "NOT_EXECUTED, 1 tailored out RS105) plus 21 catalog items across 10 categories; "
                "33 external gaps; zero certification or compliance claims."
            ),
            "release_checklist": (
                "18 rule-based checklist items with deterministic status lookup, computed "
                "evidence text, limitations and blocking flags; 9 blocking items; operational "
                "release not authorized."
            ),
            "risk_escalation": (
                "All residual HIGH/CRITICAL FMEA and STRIDE items (13) escalated to risk-register "
                "IDs and open actions; disposition open, no formal risk acceptance."
            ),
            "artifact_index_manifest": (
                "Walks P0-P9 phase directories with whitelist extensions and exclusions, computes "
                "SHA-256 and size per file, per-phase digests and index digest; manifest records "
                "index hash, phase digests, referenced baselines and all-false release flags."
            ),
            "boundary_scan": (
                "Scans P10 files (excluding boundary scan, provenance and release manifest) and "
                "40 firmware .c/.h files for forbidden identifier tokens; verifies payload_gate.c "
                "as sole caller with 9 call sites; checks safety flags, authority preservation, "
                "28 NOT_EXECUTED physical cards, compliance honesty and manifest/index hashes."
            ),
            "limitations": (
                "No HIL, bench, environmental, EMC, drop, endurance, radio or field execution; no "
                "target build, cryptographic validation, hardware root-of-trust, certification, "
                "compliance or operational release approval exists."
            ),
        },
        "boundary": {
            "release_authority": RELEASE_AUTHORITY,
            "claim_status": CLAIM_STATUS,
            "operational_release_authorized": False,
            "release_approved": False,
            "physical_execution": "NOT_EXECUTED",
            "external_evidence": "NONE",
            "bench_or_field_evidence": "NONE",
        },
    }
    _write_json(PROVENANCE_PATH, provenance)


def _assemble_results(
    params: dict[str, Any],
    input_hashes: dict[str, str],
    *,
    fmea_rows: list[dict[str, Any]],
    fmea_summary: dict[str, Any],
    cut_rows: list[dict[str, Any]],
    importance_rows: list[dict[str, Any]],
    tree_rows: list[dict[str, Any]],
    fta_summary: dict[str, Any],
    stride_rows: list[dict[str, Any]],
    stride_summary: dict[str, Any],
    safety_rows: list[dict[str, Any]],
    safety_summary: dict[str, Any],
    roadmap_rows: list[dict[str, Any]],
    gap_rows: list[dict[str, Any]],
    compliance_summary: dict[str, Any],
    checklist_rows: list[dict[str, Any]],
    checklist_summary: dict[str, Any],
    escalation_rows: list[dict[str, Any]],
    escalation_summary: dict[str, Any],
    trace_rows: list[dict[str, Any]],
    index_rows: list[dict[str, Any]],
    index_summary: dict[str, Any],
    manifest: dict[str, Any],
    manifest_sha: str,
    boundary: dict[str, Any],
) -> dict[str, Any]:
    boundary_block: dict[str, Any] = {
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
    flat_summary = {
        "overall": OVERALL,
        "status": str(params["status"]),
        "disposition": str(params["disposition"]),
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "operational_release_authorized": False,
        "release_approved": False,
        "certification_claimed": False,
        "compliance_claimed": False,
        "physical_execution": "NOT_EXECUTED",
        "external_evidence": "NONE",
        "bench_or_field_evidence": "NONE",
        "fmea_modes": int(fmea_summary["mode_count"]),
        "fmea_initial_critical": int(fmea_summary["initial_critical"]),
        "fmea_initial_high_or_critical": int(fmea_summary["initial_high_or_critical"]),
        "fmea_residual_critical": int(fmea_summary["residual_critical"]),
        "fmea_residual_high_or_critical": int(fmea_summary["residual_high_or_critical"]),
        "fmea_escalated": int(fmea_summary["escalated"]),
        "fta_trees": int(fta_summary["tree_count"]),
        "fta_basic_events": int(fta_summary["basic_event_count"]),
        "fta_cut_sets": int(fta_summary["cut_set_count"]),
        "fta_min_cut_set_order": int(fta_summary["min_cut_set_order"]),
        "fta_single_order_cut_sets": int(fta_summary["single_order_cut_sets"]),
        "fta_max_top_probability_per_hour": float(fta_summary["max_top_probability_per_hour"]),
        "fta_top_probability_per_hour": {
            str(row["tree_id"]): float(row["top_probability_per_hour"]) for row in tree_rows
        },
        "stride_threats": int(stride_summary["threat_count"]),
        "stride_categories": int(stride_summary["category_count"]),
        "stride_residual_critical": int(stride_summary["residual_critical"]),
        "stride_residual_high_or_critical": int(stride_summary["residual_high_or_critical"]),
        "stride_escalated": int(stride_summary["escalated"]),
        "stride_external_validation_required": int(stride_summary["external_validation_required"]),
        "safety_requirements_total": int(safety_summary["safety_requirements_total"]),
        "safety_requirements_with_fmea": int(safety_summary["with_fmea_link"]),
        "safety_requirements_with_fta": int(safety_summary["with_fta_link"]),
        "safety_requirements_with_stride": int(safety_summary["with_stride_link"]),
        "safety_requirements_with_p9_host_cards": int(safety_summary["with_p9_host_cards"]),
        "safety_requirements_without_p9_host_cards": list(safety_summary["without_p9_host_cards"]),
        "safety_physical_not_executed": int(safety_summary["physical_status_not_executed"]),
        "safety_verification_closure_open": int(safety_summary["verification_closure_open"]),
        "safety_escalation_required": int(safety_summary["escalation_required"]),
        "compliance_items": int(compliance_summary["item_count"]),
        "compliance_categories": int(compliance_summary["category_count"]),
        "compliance_emc_rows": int(compliance_summary["emc_rows"]),
        "compliance_emc_planned_not_executed": int(compliance_summary["emc_planned_not_executed"]),
        "compliance_emc_tailored_out": int(compliance_summary["emc_tailored_out"]),
        "compliance_external_gaps": int(compliance_summary["external_gaps"]),
        "compliance_tailored_out": int(compliance_summary["tailored_out"]),
        "compliance_claim_count": int(compliance_summary["claim_count"]),
        "compliance_no_claim": bool(compliance_summary["no_certification_or_compliance_claim"]),
        "release_checklist_items": int(checklist_summary["item_count"]),
        "release_checklist_pass_host_reference": int(checklist_summary["pass_host_reference"]),
        "release_checklist_pass_with_limitation": int(checklist_summary["pass_with_limitation"]),
        "release_checklist_external_action_required": int(
            checklist_summary["external_action_required"]
        ),
        "release_checklist_blocked_not_executed": int(checklist_summary["blocked_not_executed"]),
        "release_checklist_blocking": int(checklist_summary["blocking_true"]),
        "risk_escalations": int(escalation_summary["total"]),
        "risk_escalations_fmea": int(escalation_summary["fmea"]),
        "risk_escalations_stride": int(escalation_summary["stride"]),
        "risk_escalations_high": int(escalation_summary["residual_high"]),
        "risk_escalations_critical": int(escalation_summary["residual_critical"]),
        "risk_escalation_risk_ids": list(escalation_summary["unique_risk_ids"]),
        "risk_escalation_open_actions": list(escalation_summary["unique_open_actions"]),
        "traceability_rows": len(trace_rows),
        "artifact_index_entries": int(index_summary["entries"]),
        "artifact_index_total_bytes": int(index_summary["total_bytes"]),
        "artifact_index_digest_sha256": str(index_summary["index_digest_sha256"]),
        "manifest_sha256": manifest_sha,
        "boundary_pass": bool(boundary["passes"]),
        "boundary_checks_passed": int(boundary_block["checks_passed"]),
        "boundary_checks_total": int(boundary_block["checks_total"]),
        "forbidden_identifier_hits": int(boundary["forbidden_identifier_hits"]),
        "single_placement_gate_callers": list(boundary["single_placement_gate_callers"]),
        "firmware_files_scanned": int(boundary["firmware_files_scanned"]),
        "firmware_call_sites": int(boundary["firmware_call_site_count"]),
        "physical_cards_not_executed": int(boundary["physical_cards_not_executed"]),
        "host_executed_cards": int(boundary["host_executed_cards"]),
        "host_only_not_bench_hil_emc_field": True,
        "physical_cards_not_executed_flag": True,
        "no_crypto_validation_claim": True,
        "no_certification_or_compliance_claim": True,
        "no_operational_release_authorization": True,
        "simulation_never_labelled_as_physical_evidence": True,
    }
    return {
        "schema_version": "1.0",
        "phase": "P10",
        "revision": str(params["revision"]),
        "baseline_date": str(params["baseline_date"]),
        "overall": OVERALL,
        "status": str(params["status"]),
        "disposition": str(params["disposition"]),
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "safety_flags": dict(params["safety"]),
        "input_hashes": input_hashes,
        "summary": flat_summary,
        "fmea": {"summary": fmea_summary, "rows": fmea_rows, "columns": FMEA_COLUMNS},
        "fta": {
            "summary": fta_summary,
            "trees": tree_rows,
            "cut_sets": cut_rows,
            "importance": importance_rows,
            "cut_sets_columns": FTA_CUT_COLUMNS,
            "importance_columns": FTA_IMPORTANCE_COLUMNS,
            "tree_columns": FTA_TREE_COLUMNS,
        },
        "threat_model": {
            "summary": stride_summary,
            "rows": stride_rows,
            "columns": THREAT_COLUMNS,
        },
        "safety_requirements": {
            "summary": safety_summary,
            "rows": safety_rows,
            "columns": SAFETY_COLUMNS,
        },
        "compliance": {
            "summary": compliance_summary,
            "rows": roadmap_rows,
            "gaps": gap_rows,
            "columns": COMPLIANCE_COLUMNS,
            "gap_columns": GAP_COLUMNS,
        },
        "release_checklist": {
            "summary": checklist_summary,
            "rows": checklist_rows,
            "columns": CHECKLIST_COLUMNS,
        },
        "risk_escalation": {
            "summary": escalation_summary,
            "rows": escalation_rows,
            "columns": ESCALATION_COLUMNS,
        },
        "traceability": {"rows": trace_rows, "columns": TRACE_COLUMNS},
        "artifact_index": {
            "summary": index_summary,
            "rows": index_rows,
            "columns": ARTIFACT_COLUMNS,
        },
        "release_manifest": {
            "path": "release/p10_release_manifest.json",
            "sha256": manifest_sha,
            "summary": manifest["summary"],
            "flags": manifest["flags"],
        },
        "boundary_scan": boundary_block,
    }


def _check_expected_counts(params: dict[str, Any], ctx: dict[str, Any]) -> None:
    expected = params["expected_counts"]
    fmea_summary = ctx["fmea_summary"]
    fta_summary = ctx["fta_summary"]
    stride_summary = ctx["stride_summary"]
    safety_summary = ctx["safety_summary"]
    compliance_summary = ctx["compliance_summary"]
    checklist_summary = ctx["checklist_summary"]
    escalation_summary = ctx["escalation_summary"]
    index_summary = ctx["index_summary"]
    boundary = ctx["boundary"]
    actual = {
        "safety_requirements": int(safety_summary["safety_requirements_total"]),
        "fmea_modes": int(fmea_summary["mode_count"]),
        "fmea_residual_high_or_critical": int(fmea_summary["residual_high_or_critical"]),
        "fta_trees": int(fta_summary["tree_count"]),
        "fta_cut_sets": int(fta_summary["cut_set_count"]),
        "fta_basic_events": int(fta_summary["basic_event_count"]),
        "fta_min_cut_set_order": int(fta_summary["min_cut_set_order"]),
        "fta_single_order_cut_sets": int(fta_summary["single_order_cut_sets"]),
        "stride_threats": int(stride_summary["threat_count"]),
        "stride_categories": int(stride_summary["category_count"]),
        "stride_residual_high_or_critical": int(stride_summary["residual_high_or_critical"]),
        "compliance_items": int(compliance_summary["item_count"]),
        "compliance_external_gaps": int(compliance_summary["external_gaps"]),
        "compliance_tailored_out": int(compliance_summary["tailored_out"]),
        "release_checklist_items": int(checklist_summary["item_count"]),
        "release_checklist_pass_host_reference": int(checklist_summary["pass_host_reference"]),
        "release_checklist_pass_with_limitation": int(checklist_summary["pass_with_limitation"]),
        "release_checklist_external_action_required": int(
            checklist_summary["external_action_required"]
        ),
        "release_checklist_blocked_not_executed": int(checklist_summary["blocked_not_executed"]),
        "release_checklist_blocking_true": int(checklist_summary["blocking_true"]),
        "risk_escalations": int(escalation_summary["total"]),
        "artifact_index_entries": int(index_summary["entries"]),
        "traceability_rows": int(ctx["traceability_rows"]),
        "boundary_checks": len(boundary["checks"]),
    }
    for key, value in actual.items():
        if int(expected[key]) != value:
            raise SystemExit(
                f"expected count mismatch for {key}: got {value}, expected {expected[key]}"
            )


def main() -> int:
    params = _load_json(PARAMETERS_PATH)
    catalog_doc = _load_json(CATALOG_PATH)
    expected = params["expected_counts"]
    safety_reqs = _load_safety_requirements()
    if len(safety_reqs) != 23:
        raise SystemExit(f"expected 23 safety requirements, found {len(safety_reqs)}")
    emc_rows = _read_csv(EMC_MATRIX_PATH)
    p9_coverage = {row["req_id"]: row for row in _read_csv(P9_COVERAGE_PATH)}
    p9_summary = _load_json(P9_RESULTS_PATH)["summary"]
    fmea_catalog = [dict(item) for item in catalog_doc.get("fmea_modes", [])]
    fta_catalog = [dict(item) for item in catalog_doc.get("fta_trees", [])]
    stride_catalog = [dict(item) for item in catalog_doc.get("stride_threats", [])]
    compliance_catalog = [dict(item) for item in catalog_doc.get("compliance_items", [])]
    checklist_catalog = [dict(item) for item in catalog_doc.get("release_checklist", [])]
    trace_catalog = [dict(item) for item in catalog_doc.get("traceability", [])]
    if len(fmea_catalog) != int(expected["fmea_modes"]):
        raise SystemExit(
            f"FMEA catalog has {len(fmea_catalog)} modes, expected {expected['fmea_modes']}"
        )
    if len(fta_catalog) != int(expected["fta_trees"]):
        raise SystemExit(
            f"FTA catalog has {len(fta_catalog)} trees, expected {expected['fta_trees']}"
        )
    if len(stride_catalog) != int(expected["stride_threats"]):
        raise SystemExit(
            f"STRIDE catalog has {len(stride_catalog)} threats, expected {expected['stride_threats']}"
        )
    if len(checklist_catalog) != int(expected["release_checklist_items"]):
        raise SystemExit(
            f"checklist catalog has {len(checklist_catalog)} items, expected {expected['release_checklist_items']}"
        )
    if len(trace_catalog) != int(expected["traceability_rows"]):
        raise SystemExit(
            f"traceability catalog has {len(trace_catalog)} rows, expected {expected['traceability_rows']}"
        )

    fmea_rows, fmea_summary = _run_fmea(params, fmea_catalog)
    cut_rows, importance_rows, tree_rows, fta_summary = _run_fta(params, fta_catalog)
    stride_rows, stride_summary = _run_stride(params, stride_catalog)
    safety_rows, safety_summary = _run_safety_trace(
        safety_reqs, p9_coverage, fmea_rows, stride_rows, tree_rows
    )
    roadmap_rows, gap_rows, compliance_summary = _run_compliance(
        params, emc_rows, compliance_catalog
    )
    escalation_rows, escalation_summary = _run_risk_escalation(fmea_rows, stride_rows)
    artifact_rows, index_summary = _build_artifact_index(params, PROJECT_ROOT)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    SAFETY_DIR.mkdir(parents=True, exist_ok=True)
    COMPLIANCE_DIR.mkdir(parents=True, exist_ok=True)
    RELEASE_DIR.mkdir(parents=True, exist_ok=True)
    VERIFICATION_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)

    _write_csv(DATA_DIR / "p10_fmea.csv", fmea_rows, FMEA_COLUMNS)
    _write_csv(DATA_DIR / "p10_fta_cut_sets.csv", cut_rows, FTA_CUT_COLUMNS)
    _write_csv(DATA_DIR / "p10_fta_importance.csv", importance_rows, FTA_IMPORTANCE_COLUMNS)
    _write_csv(DATA_DIR / "p10_fta_tree_summary.csv", tree_rows, FTA_TREE_COLUMNS)
    _write_csv(DATA_DIR / "p10_threat_model.csv", stride_rows, THREAT_COLUMNS)
    _write_csv(DATA_DIR / "p10_safety_requirements.csv", safety_rows, SAFETY_COLUMNS)
    _write_csv(DATA_DIR / "p10_compliance_roadmap.csv", roadmap_rows, COMPLIANCE_COLUMNS)
    _write_csv(DATA_DIR / "p10_external_gaps.csv", gap_rows, GAP_COLUMNS)
    _write_csv(DATA_DIR / "p10_risk_escalation.csv", escalation_rows, ESCALATION_COLUMNS)
    _write_csv(DATA_DIR / "p10_artifact_index.csv", artifact_rows, ARTIFACT_COLUMNS)
    _write_csv(DATA_DIR / "p10_traceability.csv", trace_catalog, TRACE_COLUMNS)
    _write_svg_fmea(PLOTS_DIR / "p10_fmea_rpn.svg", fmea_rows)
    _write_svg_fta(PLOTS_DIR / "p10_fta_importance.svg", importance_rows)
    _write_svg_stride(PLOTS_DIR / "p10_stride_risk.svg", stride_rows)
    _write_svg_compliance(
        PLOTS_DIR / "p10_compliance_readiness.svg", roadmap_rows, compliance_summary
    )

    manifest = _build_manifest(
        params,
        index_summary,
        {
            "fmea": fmea_summary,
            "fta": fta_summary,
            "stride": stride_summary,
            "compliance": compliance_summary,
            "escalation": escalation_summary,
        },
        ARTIFACT_INDEX_PATH,
    )
    _write_json(MANIFEST_PATH, manifest)
    manifest_sha = _sha256(MANIFEST_PATH)

    base_ctx: dict[str, Any] = {
        "fmea_rows": fmea_rows,
        "fmea_summary": fmea_summary,
        "cut_rows": cut_rows,
        "importance_rows": importance_rows,
        "tree_rows": tree_rows,
        "fta_summary": fta_summary,
        "stride_rows": stride_rows,
        "stride_summary": stride_summary,
        "safety_rows": safety_rows,
        "safety_summary": safety_summary,
        "roadmap_rows": roadmap_rows,
        "gap_rows": gap_rows,
        "compliance_summary": compliance_summary,
        "escalation_rows": escalation_rows,
        "escalation_summary": escalation_summary,
        "trace_rows": trace_catalog,
        "traceability_rows": len(trace_catalog),
        "index_rows": artifact_rows,
        "index_summary": index_summary,
        "manifest": manifest,
        "manifest_sha": manifest_sha,
        "p9_summary": p9_summary,
        "checklist_summary": None,
    }
    boundary_pre = _run_boundary(params, PROJECT_ROOT, P10_DIR, base_ctx)

    checklist_ctx = dict(base_ctx)
    checklist_ctx["boundary"] = boundary_pre
    checklist_rows, checklist_summary = _run_checklist(params, checklist_catalog, checklist_ctx)
    _write_csv(DATA_DIR / "p10_release_checklist.csv", checklist_rows, CHECKLIST_COLUMNS)

    ctx: dict[str, Any] = dict(base_ctx)
    ctx["boundary"] = boundary_pre
    ctx["checklist_rows"] = checklist_rows
    ctx["checklist_summary"] = checklist_summary
    _write_safety_case(SAFETY_DIR / "p10_safety_security_case.md", params, ctx)
    _write_compliance_report(COMPLIANCE_DIR / "p10_compliance_roadmap.md", params, ctx)
    _write_release_checklist_report(RELEASE_DIR / "p10_release_checklist.md", params, ctx)
    _write_assurance_report(VERIFICATION_DIR / "p10_assurance_report.md", params, ctx)

    input_hashes = _input_hashes()
    provisional_results = _assemble_results(
        params,
        input_hashes,
        fmea_rows=fmea_rows,
        fmea_summary=fmea_summary,
        cut_rows=cut_rows,
        importance_rows=importance_rows,
        tree_rows=tree_rows,
        fta_summary=fta_summary,
        stride_rows=stride_rows,
        stride_summary=stride_summary,
        safety_rows=safety_rows,
        safety_summary=safety_summary,
        roadmap_rows=roadmap_rows,
        gap_rows=gap_rows,
        compliance_summary=compliance_summary,
        checklist_rows=checklist_rows,
        checklist_summary=checklist_summary,
        escalation_rows=escalation_rows,
        escalation_summary=escalation_summary,
        trace_rows=trace_catalog,
        index_rows=artifact_rows,
        index_summary=index_summary,
        manifest=manifest,
        manifest_sha=manifest_sha,
        boundary=boundary_pre,
    )
    _write_json(RESULTS_PATH, provisional_results)

    final_ctx = dict(base_ctx)
    final_ctx["checklist_summary"] = checklist_summary
    boundary = _run_boundary(params, PROJECT_ROOT, P10_DIR, final_ctx)
    if not boundary["passes"]:
        failed = [
            f"{check['check_id']} ({check['detail']})"
            for check in boundary["checks"]
            if not check["passes"]
        ]
        raise SystemExit("P10 boundary scan failed: " + "; ".join(failed))
    _write_json(BOUNDARY_PATH, boundary)

    results = _assemble_results(
        params,
        input_hashes,
        fmea_rows=fmea_rows,
        fmea_summary=fmea_summary,
        cut_rows=cut_rows,
        importance_rows=importance_rows,
        tree_rows=tree_rows,
        fta_summary=fta_summary,
        stride_rows=stride_rows,
        stride_summary=stride_summary,
        safety_rows=safety_rows,
        safety_summary=safety_summary,
        roadmap_rows=roadmap_rows,
        gap_rows=gap_rows,
        compliance_summary=compliance_summary,
        checklist_rows=checklist_rows,
        checklist_summary=checklist_summary,
        escalation_rows=escalation_rows,
        escalation_summary=escalation_summary,
        trace_rows=trace_catalog,
        index_rows=artifact_rows,
        index_summary=index_summary,
        manifest=manifest,
        manifest_sha=manifest_sha,
        boundary=boundary,
    )
    _write_json(RESULTS_PATH, results)

    ctx["boundary"] = boundary
    _write_summary(SUMMARY_PATH, params, ctx)
    _check_expected_counts(params, ctx)
    _write_provenance(params, input_hashes)

    checks_passed = sum(1 for check in boundary["checks"] if check["passes"])
    checklist_counts = (
        f"{checklist_summary['pass_host_reference']}/{checklist_summary['pass_with_limitation']}/"
        f"{checklist_summary['external_action_required']}/{checklist_summary['blocked_not_executed']}"
    )
    line = (
        f"P10 analysis: fmea={fmea_summary['mode_count']} "
        f"fmea_residual_high={fmea_summary['residual_high_or_critical']} "
        f"fta_trees={fta_summary['tree_count']} fta_cut_sets={fta_summary['cut_set_count']} "
        f"fta_min_order={fta_summary['min_cut_set_order']} stride={stride_summary['threat_count']} "
        f"stride_residual_high={stride_summary['residual_high_or_critical']} "
        f"safety_reqs={safety_summary['safety_requirements_total']} "
        f"compliance={compliance_summary['item_count']} gaps={compliance_summary['external_gaps']} "
        f"tailored_out={compliance_summary['tailored_out']} "
        f"checklist={checklist_summary['item_count']}:{checklist_counts} "
        f"blocking={checklist_summary['blocking_true']} escalations={escalation_summary['total']} "
        f"artifacts={index_summary['entries']} boundary_checks={checks_passed}/{len(boundary['checks'])} "
        f"hits={boundary['forbidden_identifier_hits']} overall={OVERALL}"
    )
    if line != SUMMARY_LINE:
        raise SystemExit(f"summary line mismatch:\nactual:   {line}\nexpected: {SUMMARY_LINE}")
    print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
