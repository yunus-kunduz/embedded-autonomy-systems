#!/usr/bin/env python3
"""Generate the P11 assurance-hardening package.

P11 is deterministic, Python standard-library only for its generators and
validators, and consumes the committed P0-P10 host-reference baseline. It emits
an end-to-end SYS/SWR/SAF traceability audit, a deterministic reference SBOM,
a host secure-update envelope verifier (HMAC-SHA256 reference stand-in, not
validated cryptography), a host-only GCC C11 SIL feasibility bridge to the P5
single placement gate exercised through ctypes, a P0-P10 artifact index and
release manifest, plots, reports, provenance and a boundary scan.

Every result is host-reference assurance evidence only. No target build, HIL,
bench, environmental, EMC, drop, field, cryptographic-validation,
certification, compliance or operational-release claim is made, and the P5
single placement gate remains the only release path.
"""

from __future__ import annotations

import csv
import ctypes
import hashlib
import hmac
import html
import json
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Sequence

P11_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = P11_DIR.parent
DATA_DIR = P11_DIR / "data"
PLOTS_DIR = P11_DIR / "plots"
TRACE_DIR = P11_DIR / "traceability"
SECURITY_DIR = P11_DIR / "security"
BRIDGE_DIR = P11_DIR / "bridge"
RELEASE_DIR = P11_DIR / "release"
VERIFICATION_DIR = P11_DIR / "verification"
SUMMARY_PATH = PROJECT_ROOT / "12-results-and-evidence/p11/p11_assurance_summary.md"

PARAMETERS_PATH = DATA_DIR / "p11_parameters.json"
RESULTS_PATH = DATA_DIR / "p11_analysis_results.json"
PROVENANCE_PATH = DATA_DIR / "p11_provenance.json"
BOUNDARY_PATH = DATA_DIR / "p11_boundary_scan.json"
MANIFEST_PATH = RELEASE_DIR / "p11_release_manifest.json"
ARTIFACT_INDEX_PATH = DATA_DIR / "p11_artifact_index.csv"
TRACEABILITY_PATH = DATA_DIR / "p11_traceability_audit.csv"
SBOM_JSON_PATH = DATA_DIR / "p11_sbom.json"
SBOM_CSV_PATH = DATA_DIR / "p11_sbom.csv"
UPDATE_ENVELOPES_PATH = DATA_DIR / "p11_update_envelopes.json"
UPDATE_VERIFICATION_PATH = DATA_DIR / "p11_update_verification.csv"
BRIDGE_SUMMARY_PATH = DATA_DIR / "p11_sil_bridge_summary.csv"
BRIDGE_RESULTS_PATH = DATA_DIR / "p11_sil_bridge_results.json"

P1_SYS_PATH = PROJECT_ROOT / "01-requirements/system-requirements/system_requirements.md"
P1_SWR_PATH = PROJECT_ROOT / "01-requirements/software-requirements/software_requirements.md"
P1_SAF_PATH = PROJECT_ROOT / "01-requirements/safety-requirements/safety_requirements.md"
P1_MATRIX_PATH = PROJECT_ROOT / "00-program-management/traceability/traceability_matrix.csv"
P2_COMPONENTS_PATH = PROJECT_ROOT / "02-architecture/traceability/component_traceability.csv"
P6_RESULTS_PATH = PROJECT_ROOT / "06-perception-and-autonomy/data/p6_analysis_results.json"
P7_RESULTS_PATH = PROJECT_ROOT / "07-mission-comms-and-hmi/data/p7_analysis_results.json"
P8_RESULTS_PATH = PROJECT_ROOT / "08-payload-and-cyber-security/data/p8_analysis_results.json"
P8_BOUNDARY_PATH = PROJECT_ROOT / "08-payload-and-cyber-security/data/p8_boundary_audit.json"
P9_RESULTS_PATH = PROJECT_ROOT / "09-verification-and-validation/data/p9_analysis_results.json"
P9_COVERAGE_PATH = PROJECT_ROOT / "09-verification-and-validation/data/p9_requirement_coverage.csv"
P9_CARDS_PATH = PROJECT_ROOT / "09-verification-and-validation/data/p9_test_cards.csv"
P9_BOUNDARY_PATH = PROJECT_ROOT / "09-verification-and-validation/data/p9_boundary_scan.json"
P10_PARAMETERS_PATH = PROJECT_ROOT / "10-safety-security-and-compliance/data/p10_parameters.json"
P10_RESULTS_PATH = PROJECT_ROOT / "10-safety-security-and-compliance/data/p10_analysis_results.json"
P10_BOUNDARY_PATH = PROJECT_ROOT / "10-safety-security-and-compliance/data/p10_boundary_scan.json"
P10_MANIFEST_PATH = (
    PROJECT_ROOT / "10-safety-security-and-compliance/release/p10_release_manifest.json"
)
FIRMWARE_ROOT_REL = "05-embedded-control-and-avionics/firmware"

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
P11_TEST_COUNT = 14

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


def _split_tokens(value: str) -> list[str]:
    return sorted(
        token.strip()
        for token in re.split(r"[;,]", value)
        if token.strip() and token.strip() not in {"-", "\u2014"}
    )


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


# ---------------------------------------------------------------------------
# End-to-end traceability audit (P1 -> P2 -> P9)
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
            rows[req_id] = {
                "text": cells[1],
                "parents": [],
                "verification": cells[2],
            }
        elif len(cells) >= 4:
            rows[req_id] = {
                "text": cells[1],
                "parents": _split_tokens(cells[2]),
                "verification": cells[3],
            }
    return rows


def _run_traceability(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cfg = params["traceability_policy"]
    expected_physical_only = sorted(
        str(item) for item in cfg["expected_physical_only_requirements"]
    )
    sys_doc = _parse_requirement_markdown(P1_SYS_PATH)
    swr_doc = _parse_requirement_markdown(P1_SWR_PATH)
    saf_doc = _parse_requirement_markdown(P1_SAF_PATH)
    docs: dict[str, dict[str, Any]] = {}
    docs.update(sys_doc)
    docs.update(swr_doc)
    docs.update(saf_doc)
    if len(sys_doc) != 36 or len(swr_doc) != 33 or len(saf_doc) != 23:
        raise SystemExit(
            f"P1 requirement counts unexpected: SYS={len(sys_doc)} SWR={len(swr_doc)} SAF={len(saf_doc)}"
        )

    matrix_rows = _read_csv(P1_MATRIX_PATH)
    matrix_by_sys = {row["sys_id"]: row for row in matrix_rows}
    if len(matrix_rows) != 36 or set(matrix_by_sys) != set(sys_doc):
        raise SystemExit("P1 traceability matrix does not cover the 36 SYS requirements")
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

    components = _read_csv(P2_COMPONENTS_PATH)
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

    coverage_rows = _read_csv(P9_COVERAGE_PATH)
    coverage = {row["req_id"]: row for row in coverage_rows}
    if len(coverage_rows) != 92 or set(coverage) != set(docs):
        raise SystemExit("P9 requirement coverage does not cover the 92 P1 requirements")
    card_rows = _read_csv(P9_CARDS_PATH)
    cards = {row["card_id"]: row for row in card_rows}
    host_card_ids = {
        row["card_id"] for row in card_rows if row["status"] == "EXECUTED_HOST_REFERENCE"
    }
    physical_card_ids = {row["card_id"] for row in card_rows if row["status"] == "NOT_EXECUTED"}
    used_cards: set[str] = set()

    ordered_ids = sorted(sys_doc) + sorted(swr_doc) + sorted(saf_doc)
    audit_rows: list[dict[str, Any]] = []
    host_mapped = 0
    unexplained = 0
    status_counts: dict[str, int] = {}
    host_links = 0
    physical_links = 0
    for req_id in ordered_ids:
        req_type = req_id.split("-", 1)[0]
        doc = docs[req_id]
        cov = coverage[req_id]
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
            host_link_count = len(host_cards)
            host_links += host_link_count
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
                "p2_component_count": comp_count,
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
    physical_categories = sorted(set(str(item) for item in cfg["expected_physical_categories"]))
    actual_physical_categories = sorted(
        {
            row["category"]
            for row in card_rows
            if len(row["card_id"].split("-")) > 0 and row["status"] == "NOT_EXECUTED"
        }
    )
    summary = {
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
        "host_evidence_status": str(cfg["host_evidence_status"]),
        "physical_status": str(cfg["physical_status"]),
        "closure_status": str(cfg["closure_status"]),
        "gap_dispositions": {
            "host_reference_executed_physical_open": host_mapped,
            "justified_physical_only_no_host_card": len(physical_only_ids),
            "unexplained_gaps": unexplained,
        },
    }
    return audit_rows, summary


# ---------------------------------------------------------------------------
# Deterministic reference SBOM
# ---------------------------------------------------------------------------


def _run_sbom(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cfg = params["sbom"]
    components: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    def add_component(entry: dict[str, Any]) -> None:
        component_id = str(entry["component_id"])
        if component_id in seen_ids:
            raise SystemExit(f"duplicate SBOM component_id: {component_id}")
        seen_ids.add(component_id)
        components.append(entry)

    firmware_files: list[Path] = []
    for relative_dir in (str(cfg["firmware_include_dir"]), str(cfg["firmware_source_dir"])):
        directory = PROJECT_ROOT / relative_dir
        if not directory.is_dir():
            raise SystemExit(f"missing firmware directory for SBOM: {relative_dir}")
        firmware_files.extend(
            path
            for path in sorted(directory.glob("*"))
            if path.is_file() and path.suffix in {".c", ".h"}
        )
    firmware_files.sort(key=lambda path: path.relative_to(PROJECT_ROOT).as_posix())
    if len(firmware_files) != 26:
        raise SystemExit(f"expected 26 firmware source files, found {len(firmware_files)}")
    for index, path in enumerate(firmware_files, start=1):
        relative = path.relative_to(PROJECT_ROOT).as_posix()
        first_lines = path.read_text(encoding="utf-8", errors="replace")[:400]
        license_name = "MIT" if "SPDX-License-Identifier: MIT" in first_lines else "UNSPECIFIED"
        add_component(
            {
                "component_id": f"CMP-FW-{index:02d}",
                "name": path.name,
                "category": "firmware_source",
                "version": str(params["revision"]),
                "supplier": "Project02",
                "license": license_name,
                "source": relative,
                "status": "host_reference_source",
                "sha256": _sha256(path),
                "notes": "firmware C source hash for reference inventory; no target binary or target build artifact",
            }
        )

    bridge_sources = [str(item) for item in cfg["bridge_sources"]]
    for index, relative in enumerate(bridge_sources, start=1):
        path = PROJECT_ROOT / relative
        if not path.is_file():
            raise SystemExit(f"missing bridge source for SBOM: {relative}")
        add_component(
            {
                "component_id": f"CMP-BR-{index:02d}",
                "name": path.name,
                "category": "bridge_source",
                "version": str(params["revision"]),
                "supplier": "Project02",
                "license": "MIT",
                "source": relative,
                "status": "host_only",
                "sha256": _sha256(path),
                "notes": "host-only C11 SIL feasibility bridge source; compiled in a temporary directory, never committed as a binary",
            }
        )

    generator_rel = str(cfg["generator_source"])
    generator_path = PROJECT_ROOT / generator_rel
    if not generator_path.is_file():
        raise SystemExit(f"missing generator source for SBOM: {generator_rel}")
    add_component(
        {
            "component_id": "CMP-GEN-01",
            "name": generator_path.name,
            "category": "generator",
            "version": str(params["revision"]),
            "supplier": "Project02",
            "license": "MIT",
            "source": generator_rel,
            "status": "host_only",
            "sha256": _sha256(generator_path),
            "notes": "Python standard-library-only deterministic P11 analysis generator",
        }
    )

    extra_components = [dict(item) for item in cfg["extra_components"]]
    for extra in extra_components:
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

    by_category: dict[str, int] = {}
    for row in components:
        category = str(row["category"])
        by_category[category] = by_category.get(category, 0) + 1
    status_counts: dict[str, int] = {}
    for row in components:
        status = str(row["status"])
        status_counts[status] = status_counts.get(status, 0) + 1
    summary = {
        "component_count": len(components),
        "by_category": dict(sorted(by_category.items())),
        "by_status": dict(sorted(status_counts.items())),
        "hashed_components": sum(1 for row in components if row["sha256"]),
        "firmware_source_components": len(firmware_files),
        "bridge_source_components": len(bridge_sources),
        "extra_components": len(extra_components),
        "supplier_qualified": False,
        "production_bom": False,
        "vulnerability_scan_executed": False,
        "license_audit_executed": False,
        "crypto_validation": False,
        "hardware_qualification_claimed": False,
    }
    return components, summary


# ---------------------------------------------------------------------------
# Host secure-update envelope verifier (reference stand-in, not validated crypto)
# ---------------------------------------------------------------------------


def _canonical(data: dict[str, Any]) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _reference_key(key_id: str, prefix: str) -> bytes:
    # Deterministic public test material only; never a deployed secret.
    return hashlib.sha256(f"{prefix}{key_id}".encode("utf-8")).digest()


def _sign_header(header: dict[str, Any], key_id: str, domain: str, prefix: str) -> str:
    return hmac.new(
        _reference_key(key_id, prefix),
        domain.encode("utf-8") + _canonical(header),
        hashlib.sha256,
    ).hexdigest()


def _build_update_envelope(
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


def _build_rotation_envelope(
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


def _build_update_envelopes(params: dict[str, Any]) -> dict[str, dict[str, Any]]:
    cfg = params["update"]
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
    envelopes["valid_update_v4_b"] = _build_update_envelope(
        cfg,
        version=current_version + 1,
        slot=staging_slot,
        key_id=active_key,
        payload_label=payload_label,
    )
    envelopes["valid_update_v3_b"] = _build_update_envelope(
        cfg,
        version=current_version,
        slot=staging_slot,
        key_id=active_key,
        payload_label=payload_label,
    )
    envelopes["valid_recovery_v3_b"] = _build_update_envelope(
        cfg,
        version=current_version,
        slot=staging_slot,
        key_id=active_key,
        payload_label=recovery_label,
        recovery=True,
    )
    envelopes["valid_rotation_key1_to_key2"] = _build_rotation_envelope(
        cfg,
        old_key_id=active_key,
        new_key_id=new_key,
        valid_from_version=current_version + 1,
        slot=active_slot,
    )
    envelopes["valid_post_rotation_update_v4_b_key2"] = _build_update_envelope(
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

    debug = _build_update_envelope(
        cfg,
        version=current_version + 1,
        slot=staging_slot,
        key_id=active_key,
        payload_label=payload_label,
        debug=True,
    )
    envelopes["debug_update"] = debug

    envelopes["rollback_v1_b"] = _build_update_envelope(
        cfg,
        version=rollback_floor - 1,
        slot=staging_slot,
        key_id=active_key,
        payload_label=payload_label,
    )
    envelopes["revoked_old_key_update"] = _build_update_envelope(
        cfg,
        version=current_version + 1,
        slot=staging_slot,
        key_id=old_key,
        payload_label=payload_label,
    )
    envelopes["wrong_key_update"] = _build_update_envelope(
        cfg,
        version=current_version + 1,
        slot=staging_slot,
        key_id="update-key-9",
        payload_label=payload_label,
    )
    envelopes["replay_old_key_update"] = _build_update_envelope(
        cfg,
        version=current_version,
        slot=staging_slot,
        key_id=old_key,
        payload_label=payload_label,
    )
    envelopes["rotation_wrong_old_key"] = _build_rotation_envelope(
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
        "active_slot_after": active_slot if not accepted else active_slot,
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
    envelope_domain = str(cfg["envelope_domain"])
    prefix = str(cfg["key_material_prefix"])
    signature_ok = bool(
        not malformed
        and not unsigned
        and isinstance(signature, str)
        and hmac.compare_digest(signature, _sign_header(header, key_id, envelope_domain, prefix))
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


def _run_update_verification(
    params: dict[str, Any], envelopes: dict[str, dict[str, Any]]
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cfg = params["update"]
    active_slot = str(cfg["active_slot"])
    staging_slot = str(cfg["staging_slot"])
    rollback_floor = int(cfg["rollback_floor_version"])
    active_key = str(cfg["active_key"])
    new_key = str(cfg["new_key"])
    revoked_base = [str(item) for item in cfg["revoked_keys"]]
    post_rotation_revoked = sorted(set(revoked_base + [active_key]))

    specs: list[dict[str, Any]] = [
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
                ),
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
                ),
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
                ),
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
                ),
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
                ),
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
                ),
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
                ),
            ],
        },
    ]
    required_keys = {
        "format",
        "envelope_domain",
        "rotation_domain",
        "key_material_prefix",
        "signature_reference",
        "active_slot",
        "staging_slot",
        "current_version",
        "rollback_floor_version",
        "old_key",
        "active_key",
        "new_key",
        "revoked_keys",
        "payload_label",
        "recovery_payload_label",
    }
    if not required_keys <= set(cfg):
        raise SystemExit(f"P11 update parameters missing keys: {sorted(required_keys - set(cfg))}")

    rows: list[dict[str, Any]] = []
    scenario_ids: list[str] = []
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
            rows.append(
                {
                    "scenario_id": scenario_id,
                    "check_id": check_id,
                    "envelope_type": envelope_type,
                    "envelope_label": envelope_label,
                    "version": verification["version"],
                    "key_id": verification["key_id"],
                    "slot": verification["slot"],
                    "hash_ok": _bool(bool(verification["hash_ok"])),
                    "signature_ok": _bool(bool(verification["signature_ok"])),
                    "unsigned": _bool(bool(verification["unsigned"])),
                    "version_ok": _bool(bool(verification["version_ok"])),
                    "key_active": _bool(bool(verification["key_active"])),
                    "revoked": _bool(bool(verification["revoked"])),
                    "debug_path": _bool(bool(verification["debug_path"])),
                    "decision": verification["decision"],
                    "reason": verification["reason"],
                    "accepted": _bool(bool(verification["accepted"])),
                    "active_slot_after": verification["active_slot_after"],
                    "recovery_mode": verification["recovery_mode"],
                    "signature_reference": verification["signature_reference"],
                    "passes": _bool(passes),
                }
            )
    accepted_rows = sum(1 for row in rows if row["accepted"] == "true")
    rejected_rows = sum(1 for row in rows if row["accepted"] == "false")
    passed_rows = sum(1 for row in rows if row["passes"] == "true")
    reason_counts: dict[str, int] = {}
    for row in rows:
        reason = str(row["reason"])
        reason_counts[reason] = reason_counts.get(reason, 0) + 1
    summary = {
        "scenario_count": len(scenario_ids),
        "scenario_ids": scenario_ids,
        "verification_rows": len(rows),
        "accepted_rows": accepted_rows,
        "rejected_rows": rejected_rows,
        "passed_rows": passed_rows,
        "failed_rows": len(rows) - passed_rows,
        "all_passed": passed_rows == len(rows),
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
    return rows, summary


# ---------------------------------------------------------------------------
# Host-only C SIL feasibility bridge to the P5 single placement gate
# ---------------------------------------------------------------------------


def _bridge_bit(bit: int) -> int:
    return 1 << bit


# Bits 0-13, 15-18 and 24 true; bits 14, 19-23 and 25 false for nominal inputs.
BRIDGE_BASE_FLAGS = sum(
    _bridge_bit(bit) for bit in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 24)
)
BRIDGE_BIT_TAMPER_DETECTED = _bridge_bit(14)
BRIDGE_BIT_ARM_REQUEST = _bridge_bit(19)
BRIDGE_BIT_CANCEL = _bridge_bit(20)
BRIDGE_BIT_ARRIVED = _bridge_bit(21)
BRIDGE_BIT_APPROVAL_DENIED = _bridge_bit(22)
BRIDGE_BIT_ESTOP = _bridge_bit(23)
BRIDGE_BIT_SERVICE_RESET = _bridge_bit(25)


def _bridge_step(
    label: str,
    *,
    flags: int,
    expected: dict[str, Any],
    offset_us: int | None = None,
    presence_mask: int = 0xFF,
    target_cell: int = 2,
    approval_age_ms: int = 1000,
    approval_timeout_ms: int = 30000,
    arm_switch: int | None = None,
) -> dict[str, Any]:
    return {
        "label": label,
        "flags": flags,
        "offset_us": offset_us,
        "presence_mask": presence_mask,
        "target_cell": target_cell,
        "approval_age_ms": approval_age_ms,
        "approval_timeout_ms": approval_timeout_ms,
        "arm_switch": arm_switch,
        "expected": expected,
    }


def _bridge_scenario_specs(params: dict[str, Any]) -> list[dict[str, Any]]:
    cfg = params["bridge"]
    start = int(cfg["start_time_us"])
    step = int(cfg["step_us"])
    base = BRIDGE_BASE_FLAGS
    arm = base | BRIDGE_BIT_ARM_REQUEST
    arrived = base | BRIDGE_BIT_ARRIVED
    release_presence = 0xFF & ~(1 << int(cfg["nominal_target_cell"]))
    nominal_prefix = [
        _bridge_step(
            "arm_request", flags=arm, offset_us=0, expected={"state": 1, "return_code": 0}
        ),
        _bridge_step("armed", flags=base, offset_us=step, expected={"state": 2, "return_code": 0}),
        _bridge_step(
            "arrived_at_site",
            flags=arrived,
            offset_us=2 * step,
            expected={"state": 3, "return_code": 0},
        ),
        _bridge_step(
            "release_ready",
            flags=base,
            offset_us=3 * step,
            expected={"state": 4, "return_code": 0, "active_mask": 0},
        ),
        _bridge_step(
            "pulse_cell_2",
            flags=base,
            offset_us=4 * step,
            expected={"state": 4, "return_code": 0, "active_mask": 4, "any_driver_on": True},
        ),
        _bridge_step(
            "release_confirmed",
            flags=base,
            offset_us=5 * step,
            presence_mask=release_presence,
            expected={
                "state": 5,
                "return_code": 0,
                "active_mask": 0,
                "release_count": 1,
                "latched_mask": 4,
                "rail_powered": False,
            },
        ),
        _bridge_step(
            "safe_locked_after_release",
            flags=base,
            offset_us=6 * step,
            presence_mask=release_presence,
            expected={"state": 0, "return_code": 0, "rail_powered": False, "any_driver_on": False},
        ),
    ]
    specs: list[dict[str, Any]] = [
        {
            "scenario_id": "BR-01_nominal_release_cell2",
            "title": "Nominal release of target cell 2 through ARM_REQUESTED, ARMED, APPROVAL_PENDING, RELEASE_READY, RELEASED and SAFE_LOCKED",
            "steps": nominal_prefix,
            "expected_final_state": 0,
            "expected_final_release_count": 1,
            "expected_final_latched_mask": 4,
            "expected_final_deny_reason": 0,
            "expected_final_fault_reason": 0,
            "expected_final_rail_powered": False,
            "expected_final_any_driver_on": False,
        },
        {
            "scenario_id": "BR-02_approval_expiry_denied",
            "title": "Approval timeout expiry in APPROVAL_PENDING denies with EXPIRED (6) and preserves zero releases",
            "steps": [
                nominal_prefix[0],
                nominal_prefix[1],
                nominal_prefix[2],
                _bridge_step(
                    "approval_elapsed_timeout",
                    flags=base,
                    offset_us=2 * step + 30_000_000,
                    expected={
                        "state": 6,
                        "return_code": -6,
                        "deny_reason": 6,
                        "rail_powered": False,
                    },
                ),
                _bridge_step(
                    "safe_locked_after_expiry",
                    flags=base,
                    offset_us=2 * step + 30_000_000 + step,
                    expected={"state": 0, "return_code": 0, "release_count": 0},
                ),
            ],
            "expected_final_state": 0,
            "expected_final_release_count": 0,
            "expected_final_latched_mask": 0,
            "expected_final_deny_reason": 6,
            "expected_final_fault_reason": 0,
            "expected_final_rail_powered": False,
            "expected_final_any_driver_on": False,
        },
        {
            "scenario_id": "BR-03_approval_denied",
            "title": "Operator/HITL approval denial in APPROVAL_PENDING denies with APPROVAL (4)",
            "steps": [
                nominal_prefix[0],
                nominal_prefix[1],
                nominal_prefix[2],
                _bridge_step(
                    "approval_denied_bit",
                    flags=base | BRIDGE_BIT_APPROVAL_DENIED,
                    offset_us=3 * step,
                    expected={
                        "state": 6,
                        "return_code": -6,
                        "deny_reason": 4,
                        "rail_powered": False,
                    },
                ),
                _bridge_step(
                    "safe_locked_after_denial",
                    flags=base,
                    offset_us=4 * step,
                    expected={"state": 0, "return_code": 0, "release_count": 0},
                ),
            ],
            "expected_final_state": 0,
            "expected_final_release_count": 0,
            "expected_final_latched_mask": 0,
            "expected_final_deny_reason": 4,
            "expected_final_fault_reason": 0,
            "expected_final_rail_powered": False,
            "expected_final_any_driver_on": False,
        },
        {
            "scenario_id": "BR-04_estop_in_armed",
            "title": "Emergency stop while ARMED clears latch rail and returns to SAFE_LOCKED with deny CRITICAL (8)",
            "steps": [
                nominal_prefix[0],
                nominal_prefix[1],
                _bridge_step(
                    "estop_in_armed",
                    flags=base | BRIDGE_BIT_ESTOP,
                    offset_us=2 * step,
                    expected={
                        "state": 0,
                        "return_code": -6,
                        "deny_reason": 8,
                        "rail_powered": False,
                        "active_mask": 0,
                    },
                ),
            ],
            "expected_final_state": 0,
            "expected_final_release_count": 0,
            "expected_final_latched_mask": 0,
            "expected_final_deny_reason": 8,
            "expected_final_fault_reason": 0,
            "expected_final_rail_powered": False,
            "expected_final_any_driver_on": False,
        },
        {
            "scenario_id": "BR-05_tamper_fault_and_service_reset",
            "title": "Tamper enters FAULT_LOCKED with TAMPER (1); disarmed service reset returns SAFE_LOCKED without release",
            "steps": [
                _bridge_step(
                    "tamper_detected",
                    flags=base | BRIDGE_BIT_TAMPER_DETECTED,
                    offset_us=0,
                    expected={
                        "state": 7,
                        "return_code": -5,
                        "fault_reason": 1,
                        "rail_powered": False,
                    },
                ),
                _bridge_step(
                    "service_reset_disarmed",
                    flags=base | BRIDGE_BIT_SERVICE_RESET,
                    offset_us=step,
                    arm_switch=0,
                    expected={
                        "state": 0,
                        "return_code": 0,
                        "release_count": 0,
                        "rail_powered": False,
                    },
                ),
            ],
            "expected_final_state": 0,
            "expected_final_release_count": 0,
            "expected_final_latched_mask": 0,
            "expected_final_deny_reason": 0,
            "expected_final_fault_reason": 1,
            "expected_final_fault_count": 1,
            "expected_final_rail_powered": False,
            "expected_final_any_driver_on": False,
        },
        {
            "scenario_id": "BR-06_same_cell_rearm_denied_site_guard",
            "title": "Rearming and arriving for the latched-out cell 2 is denied with SITE_GUARD (3) and no second release",
            "steps": [
                *nominal_prefix,
                _bridge_step(
                    "rearm_request_after_release",
                    flags=arm,
                    offset_us=7 * step,
                    presence_mask=release_presence,
                    expected={"state": 1, "return_code": 0},
                ),
                _bridge_step(
                    "rearmed_after_release",
                    flags=base,
                    offset_us=8 * step,
                    presence_mask=release_presence,
                    expected={"state": 2, "return_code": 0},
                ),
                _bridge_step(
                    "arrived_latched_cell_denied",
                    flags=arrived,
                    offset_us=9 * step,
                    presence_mask=release_presence,
                    expected={
                        "state": 6,
                        "return_code": -6,
                        "deny_reason": 3,
                        "rail_powered": False,
                    },
                ),
                _bridge_step(
                    "safe_locked_after_site_guard",
                    flags=base,
                    offset_us=10 * step,
                    presence_mask=release_presence,
                    expected={"state": 0, "return_code": 0, "release_count": 1},
                ),
            ],
            "expected_final_state": 0,
            "expected_final_release_count": 1,
            "expected_final_latched_mask": 4,
            "expected_final_deny_reason": 3,
            "expected_final_fault_reason": 0,
            "expected_final_rail_powered": False,
            "expected_final_any_driver_on": False,
        },
        {
            "scenario_id": "BR-07_wrong_cell_lost_during_pulse",
            "title": "Loss of a non-target cell during the release pulse enters FAULT_LOCKED with WRONG_CELL (3) and zero releases",
            "steps": [
                nominal_prefix[0],
                nominal_prefix[1],
                nominal_prefix[2],
                nominal_prefix[3],
                nominal_prefix[4],
                _bridge_step(
                    "wrong_cell_lost_during_pulse",
                    flags=base,
                    offset_us=5 * step,
                    presence_mask=0xFF & ~(1 << 0),
                    expected={
                        "state": 7,
                        "return_code": -5,
                        "fault_reason": 3,
                        "active_mask": 0,
                        "release_count": 0,
                        "rail_powered": False,
                    },
                ),
            ],
            "expected_final_state": 7,
            "expected_final_release_count": 0,
            "expected_final_latched_mask": 0,
            "expected_final_deny_reason": 0,
            "expected_final_fault_reason": 3,
            "expected_final_rail_powered": False,
            "expected_final_any_driver_on": False,
        },
        {
            "scenario_id": "BR-08_stale_approval_age_interlock_denied",
            "title": "Approval age 30001 ms above the 30000 ms timeout in APPROVAL_PENDING denies with INTERLOCK (5)",
            "steps": [
                nominal_prefix[0],
                nominal_prefix[1],
                nominal_prefix[2],
                _bridge_step(
                    "approval_age_over_timeout",
                    flags=base,
                    offset_us=3 * step,
                    approval_age_ms=30001,
                    expected={
                        "state": 6,
                        "return_code": -6,
                        "deny_reason": 5,
                        "rail_powered": False,
                    },
                ),
                _bridge_step(
                    "safe_locked_after_interlock",
                    flags=base,
                    offset_us=4 * step,
                    approval_age_ms=30001,
                    expected={"state": 0, "return_code": 0, "release_count": 0},
                ),
            ],
            "expected_final_state": 0,
            "expected_final_release_count": 0,
            "expected_final_latched_mask": 0,
            "expected_final_deny_reason": 5,
            "expected_final_fault_reason": 0,
            "expected_final_rail_powered": False,
            "expected_final_any_driver_on": False,
        },
    ]
    if start < 0 or step <= 0:
        raise SystemExit("invalid bridge timing parameters")
    return specs


def _load_bridge_library(lib_path: Path) -> Any:
    lib = ctypes.CDLL(str(lib_path))
    init_fn = lib.p11_bridge_init
    init_fn.argtypes = [ctypes.c_uint64, ctypes.c_int]
    init_fn.restype = None
    set_arm_fn = lib.p11_bridge_set_arm_switch
    set_arm_fn.argtypes = [ctypes.c_int]
    set_arm_fn.restype = None
    step_fn = lib.p11_bridge_step
    step_fn.argtypes = [
        ctypes.c_uint32,
        ctypes.c_uint8,
        ctypes.c_uint32,
        ctypes.c_uint32,
        ctypes.c_uint64,
        ctypes.c_uint32,
    ]
    step_fn.restype = ctypes.c_int
    for name in (
        "p11_bridge_state",
        "p11_bridge_rail_powered",
        "p11_bridge_any_driver_on",
    ):
        fn = getattr(lib, name)
        fn.argtypes = []
        fn.restype = ctypes.c_int
    for name in (
        "p11_bridge_active_mask",
        "p11_bridge_latched_mask",
    ):
        fn = getattr(lib, name)
        fn.argtypes = []
        fn.restype = ctypes.c_uint8
    for name in (
        "p11_bridge_release_count",
        "p11_bridge_deny_count",
        "p11_bridge_fault_count",
        "p11_bridge_last_deny_reason",
        "p11_bridge_last_fault_reason",
    ):
        fn = getattr(lib, name)
        fn.argtypes = []
        fn.restype = ctypes.c_uint32
    return lib


def _run_bridge(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cfg = params["bridge"]
    firmware_root = PROJECT_ROOT / FIRMWARE_ROOT_REL
    bridge_c = P11_DIR / "bridge/p11_bridge.c"
    bridge_h = P11_DIR / "bridge/p11_bridge.h"
    if not bridge_c.is_file() or not bridge_h.is_file():
        raise SystemExit("P11 bridge C sources are missing")
    firmware_sources = [PROJECT_ROOT / str(item) for item in cfg["firmware_sources"]]
    for source in firmware_sources:
        if not source.is_file():
            raise SystemExit(f"missing firmware source for bridge: {source}")
    bridge_sources_rel = [str(item) for item in params["sbom"]["bridge_sources"]]
    flags = [str(item) for item in cfg["gcc_flags"]]
    start = int(cfg["start_time_us"])
    step_us = int(cfg["step_us"])
    specs = _bridge_scenario_specs(params)
    summary_rows: list[dict[str, Any]] = []
    scenario_results: list[dict[str, Any]] = []

    with tempfile.TemporaryDirectory(prefix="p11_bridge_") as tmp:
        lib_path = Path(tmp) / "libp11bridge.so"
        command = [
            "gcc",
            *flags,
            "-fPIC",
            "-shared",
            f"-I{firmware_root / 'include'}",
            str(bridge_c),
            *[str(source) for source in firmware_sources],
            "-o",
            str(lib_path),
        ]
        try:
            proc = subprocess.run(
                command,
                cwd=PROJECT_ROOT,
                capture_output=True,
                text=True,
                timeout=120,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise SystemExit(f"host C bridge compilation failed to start: {exc}") from exc
        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout).strip().splitlines()
            suffix = detail[-1] if detail else "no compiler output"
            raise SystemExit(f"host C bridge compilation failed: {suffix}")
        if not lib_path.is_file():
            raise SystemExit("host C bridge compiler did not produce a shared library")
        lib = _load_bridge_library(lib_path)

        for spec in specs:
            lib.p11_bridge_init(start, 1)
            step_rows: list[dict[str, Any]] = []
            all_steps_pass = True
            states: list[int] = []
            for step_index, step_spec in enumerate(spec["steps"]):
                if step_spec["arm_switch"] is not None:
                    lib.p11_bridge_set_arm_switch(int(step_spec["arm_switch"]))
                offset = step_spec["offset_us"]
                now_us = start + (int(offset) if offset is not None else step_index * step_us)
                return_code = int(
                    lib.p11_bridge_step(
                        int(step_spec["flags"]),
                        int(step_spec["target_cell"]),
                        int(step_spec["approval_age_ms"]),
                        int(step_spec["approval_timeout_ms"]),
                        int(now_us),
                        int(step_spec["presence_mask"]),
                    )
                )
                actual = {
                    "state": int(lib.p11_bridge_state()),
                    "return_code": return_code,
                    "active_mask": int(lib.p11_bridge_active_mask()),
                    "latched_mask": int(lib.p11_bridge_latched_mask()),
                    "release_count": int(lib.p11_bridge_release_count()),
                    "deny_count": int(lib.p11_bridge_deny_count()),
                    "fault_count": int(lib.p11_bridge_fault_count()),
                    "deny_reason": int(lib.p11_bridge_last_deny_reason()),
                    "fault_reason": int(lib.p11_bridge_last_fault_reason()),
                    "rail_powered": bool(lib.p11_bridge_rail_powered()),
                    "any_driver_on": bool(lib.p11_bridge_any_driver_on()),
                }
                expected = step_spec["expected"]
                mismatches = [
                    key
                    for key, expected_value in expected.items()
                    if actual.get(key) != expected_value
                ]
                step_passes = not mismatches
                all_steps_pass = all_steps_pass and step_passes
                states.append(int(actual["state"]))
                step_rows.append(
                    {
                        "step": step_index + 1,
                        "label": step_spec["label"],
                        "now_us": int(now_us),
                        "flags": int(step_spec["flags"]),
                        "target_cell": int(step_spec["target_cell"]),
                        "presence_mask": int(step_spec["presence_mask"]),
                        "approval_age_ms": int(step_spec["approval_age_ms"]),
                        "approval_timeout_ms": int(step_spec["approval_timeout_ms"]),
                        "expected": dict(expected),
                        "actual": actual,
                        "mismatches": mismatches,
                        "passes": step_passes,
                    }
                )
            final_actual = step_rows[-1]["actual"] if step_rows else {}
            final_checks = {
                "state": spec["expected_final_state"],
                "release_count": spec["expected_final_release_count"],
                "latched_mask": spec["expected_final_latched_mask"],
                "deny_reason": spec["expected_final_deny_reason"],
                "fault_reason": spec["expected_final_fault_reason"],
                "rail_powered": spec["expected_final_rail_powered"],
                "any_driver_on": spec["expected_final_any_driver_on"],
            }
            if "expected_final_fault_count" in spec:
                final_checks["fault_count"] = spec["expected_final_fault_count"]
            final_mismatches = [
                key
                for key, expected_value in final_checks.items()
                if final_actual.get(key) != expected_value
            ]
            scenario_passes = bool(all_steps_pass and not final_mismatches and step_rows)
            expected_states = [int(item["expected"]["state"]) for item in step_rows]
            scenario_results.append(
                {
                    "scenario_id": spec["scenario_id"],
                    "title": spec["title"],
                    "step_count": len(step_rows),
                    "expected_states": expected_states,
                    "actual_states": states,
                    "expected_final": {
                        "state": spec["expected_final_state"],
                        "release_count": spec["expected_final_release_count"],
                        "latched_mask": spec["expected_final_latched_mask"],
                        "deny_reason": spec["expected_final_deny_reason"],
                        "fault_reason": spec["expected_final_fault_reason"],
                        "rail_powered": spec["expected_final_rail_powered"],
                        "any_driver_on": spec["expected_final_any_driver_on"],
                    },
                    "final_actual": final_actual,
                    "final_mismatches": final_mismatches,
                    "steps": step_rows,
                    "passes": scenario_passes,
                }
            )
            summary_rows.append(
                {
                    "scenario_id": spec["scenario_id"],
                    "title": spec["title"],
                    "steps": len(step_rows),
                    "expected_states": "; ".join(str(value) for value in expected_states),
                    "actual_states": "; ".join(str(value) for value in states),
                    "expected_release_count": spec["expected_final_release_count"],
                    "actual_release_count": final_actual.get("release_count", ""),
                    "expected_deny_reason": spec["expected_final_deny_reason"],
                    "actual_deny_reason": final_actual.get("deny_reason", ""),
                    "expected_fault_reason": spec["expected_final_fault_reason"],
                    "actual_fault_reason": final_actual.get("fault_reason", ""),
                    "expected_latched_mask": spec["expected_final_latched_mask"],
                    "actual_latched_mask": final_actual.get("latched_mask", ""),
                    "final_rail_powered": _bool(bool(final_actual.get("rail_powered", False))),
                    "final_any_driver_on": _bool(bool(final_actual.get("any_driver_on", False))),
                    "passes": _bool(scenario_passes),
                }
            )

    passed = sum(1 for row in summary_rows if row["passes"] == "true")
    summary = {
        "scenario_count": len(summary_rows),
        "passed": passed,
        "failed": len(summary_rows) - passed,
        "all_passed": passed == len(summary_rows),
        "total_steps": sum(int(row["steps"]) for row in summary_rows),
        "bridge_status": str(cfg["status"]),
        "host_only": True,
        "target_build_executed": False,
        "target_toolchain_used": False,
        "hardware_sil_executed": False,
        "hil_executed": False,
        "bench_or_field_evidence": "NONE",
        "physical_execution": "NOT_EXECUTED",
        "crypto_validation": False,
        "bridge_sources": [
            {"path": relative, "sha256": _sha256(PROJECT_ROOT / relative)}
            for relative in bridge_sources_rel
        ],
        "firmware_sources": [
            {
                "path": source.relative_to(PROJECT_ROOT).as_posix(),
                "sha256": _sha256(source),
            }
            for source in firmware_sources
        ],
        "gcc_flags": flags,
        "start_time_us": start,
        "step_us": step_us,
        "nominal_target_cell": int(cfg["nominal_target_cell"]),
        "nominal_expected_states": [int(value) for value in cfg["nominal_expected_states"]],
        "nominal_expected_release_count": int(cfg["nominal_expected_release_count"]),
        "nominal_expected_latched_mask": int(cfg["nominal_expected_latched_mask"]),
        "ctypes_loaded": True,
        "compiler_version_embedded": False,
        "stack_usage_embedded": False,
    }
    results = {
        "schema_version": "1.0",
        "phase": "P11",
        "revision": str(params["revision"]),
        "baseline_date": str(params["baseline_date"]),
        "status": str(cfg["status"]),
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "summary": summary,
        "scenarios": scenario_results,
        "notes": [
            "Host-only GCC C11 shared-library bridge compiled in a temporary directory and loaded with ctypes; no shared object or object file is committed.",
            "Exercises the unmodified P5 payload_gate.c plus deterministic simulated HAL and event log; identical release decision logic and single fail-closed gate.",
            "No ARM cross-compiler, target build, target timing measurement, hardware SIL, HIL, bench or field execution exists.",
            "Compiler version and stack usage are not embedded; only source SHA-256 hashes and the fixed strict flag set are recorded.",
        ],
    }
    return summary_rows, {"summary": summary, "results": results}


# ---------------------------------------------------------------------------
# P0-P10 artifact index and P11 release manifest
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
    return {
        "schema_version": "1.0",
        "phase": "P11",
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
            "target_build_executed": False,
            "hardware_secure_boot_verified": False,
            "boot_time_measured": False,
            "crypto_validation": False,
            "external_evidence": "NONE",
            "physical_execution": "NOT_EXECUTED",
            "bench_or_field_evidence": "NONE",
        },
        "artifact_index": {
            "path": "13-assurance-hardening/data/p11_artifact_index.csv",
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
            "traceability_requirements": int(summaries["traceability"]["requirements_total"]),
            "traceability_host_card_mapped": int(summaries["traceability"]["host_card_mapped"]),
            "traceability_physical_only_gaps": int(summaries["traceability"]["physical_only_gaps"]),
            "traceability_unexplained_gaps": int(summaries["traceability"]["unexplained_gaps"]),
            "traceability_sys": int(summaries["traceability"]["sys_total"]),
            "traceability_swr": int(summaries["traceability"]["swr_total"]),
            "traceability_saf": int(summaries["traceability"]["saf_total"]),
            "sbom_components": int(summaries["sbom"]["component_count"]),
            "update_scenarios": int(summaries["update"]["scenario_count"]),
            "update_verification_rows": int(summaries["update"]["verification_rows"]),
            "update_accepted_rows": int(summaries["update"]["accepted_rows"]),
            "update_rejected_rows": int(summaries["update"]["rejected_rows"]),
            "bridge_scenarios": int(summaries["bridge"]["scenario_count"]),
            "bridge_scenarios_passed": int(summaries["bridge"]["passed"]),
            "physical_cards_not_executed": int(
                summaries["traceability"]["physical_cards_not_executed"]
            ),
            "artifact_index_entries": int(index_summary["entries"]),
        },
        "notes": [
            "Operational release is not authorized; this manifest records a host-reference assurance hardening baseline only.",
            "No certification, compliance, target-build, hardware secure-boot, cryptographic-validation, bench, HIL, environmental, EMC, drop or field evidence is claimed.",
            "P0-P10 artifact hashes are computed from phase directories only; P11 outputs, toolchain scripts, top-level programme documents and evidence summaries are outside the index.",
            "The reference update verifier uses HMAC-SHA256 stand-in signatures on public test material only; it is not validated cryptography and no boot time was measured.",
        ],
    }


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


def _write_svg_traceability(
    path: Path, rows: list[dict[str, Any]], summary: dict[str, Any]
) -> None:
    width = 1000
    height = 260
    lines = _svg_open(
        width,
        height,
        "P11 end-to-end traceability audit",
        "P1 -> P2 -> P9 coverage for 92 requirements; host-reference only, all 28 physical cards NOT_EXECUTED",
    )
    lines.append(_svg_rect(20, 70, 14, 14, "#2563eb"))
    lines.append(_svg_text(40, 81, "host-mapped requirement (EXECUTED_HOST_REFERENCE)"))
    lines.append(_svg_rect(320, 70, 14, 14, "#d97706"))
    lines.append(_svg_text(340, 81, "justified physical-only gap (no host card)"))
    per_type: dict[str, list[int]] = {"SYS": [0, 0], "SWR": [0, 0], "SAF": [0, 0]}
    for row in rows:
        req_type = str(row["req_type"])
        if row["host_test_cards"]:
            per_type[req_type][0] += 1
        else:
            per_type[req_type][1] += 1
    max_total = max(sum(values) for values in per_type.values())
    chart_x = 120.0
    chart_width = 760.0
    for index, req_type in enumerate(("SYS", "SWR", "SAF")):
        y = 112.0 + index * 42.0
        host_count, physical_count = per_type[req_type]
        total = host_count + physical_count
        lines.append(_svg_text(24, y + 18, f"{req_type} ({total})", weight="700"))
        host_width = chart_width * host_count / max_total
        physical_width = chart_width * physical_count / max_total
        lines.append(_svg_rect(chart_x, y, host_width, 26, "#2563eb"))
        lines.append(_svg_rect(chart_x + host_width, y, physical_width, 26, "#d97706"))
        lines.append(
            _svg_text(
                chart_x + 8,
                y + 18,
                f"{host_count} host-mapped / {total}",
                color="#ffffff",
                weight="700",
            )
        )
        if physical_count:
            lines.append(
                _svg_text(
                    chart_x + host_width + 6,
                    y + 18,
                    f"{physical_count} physical-only",
                    color="#7c2d12",
                    weight="700",
                )
            )
    lines.append(
        _svg_text(
            20,
            242,
            f"unexplained gaps={summary['unexplained_gaps']} | P1 links SWR={summary['p1_links_swr']} SAF={summary['p1_links_saf']} | "
            f"P2 links SYS={summary['p2_links_sys']} SWR={summary['p2_links_swr']} SAF={summary['p2_links_saf']} | closure OPEN={summary['verification_closure_open']}/92",
            color="#334155",
        )
    )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_update(path: Path, rows: list[dict[str, Any]], summary: dict[str, Any]) -> None:
    reason_counts: dict[str, int] = {}
    for row in rows:
        reason = str(row["reason"])
        reason_counts[reason] = reason_counts.get(reason, 0) + 1
    ordered = sorted(reason_counts.items(), key=lambda item: (-item[1], item[0]))
    width = 1000
    height = 112 + len(ordered) * 28 + 32
    lines = _svg_open(
        width,
        height,
        "P11 reference update-envelope verifier",
        "HMAC-SHA256 stand-in only, NOT validated cryptography; no hardware secure boot or boot-time measurement",
    )
    max_count = max(count for _, count in ordered) if ordered else 1
    for index, (reason, count) in enumerate(ordered):
        y = 72.0 + index * 28.0
        color = "#16a34a" if reason in {"ACCEPTED", "KEY_ROTATION_ACCEPTED"} else "#dc2626"
        lines.append(_svg_text(20, y + 17, reason, size=10, weight="700"))
        bar_width = 560.0 * count / max_count
        lines.append(_svg_rect(360, y, bar_width, 20, color))
        lines.append(_svg_text(368 + bar_width, y + 15, str(count), weight="700"))
    lines.append(
        _svg_text(
            20,
            height - 14,
            f"scenarios={summary['scenario_count']} rows={summary['verification_rows']} accepted={summary['accepted_rows']} rejected={summary['rejected_rows']} passed={summary['passed_rows']}/{summary['verification_rows']} crypto_validation=false",
        )
    )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_bridge(path: Path, rows: list[dict[str, Any]], summary: dict[str, Any]) -> None:
    width = 1000
    height = 108 + len(rows) * 32 + 28
    lines = _svg_open(
        width,
        height,
        "P11 host-only C SIL bridge scenarios",
        "GCC C11 host build in a temporary directory + ctypes; P5 payload_gate.c sole release path; no target build or HIL",
    )
    for index, row in enumerate(rows):
        y = 74.0 + index * 32.0
        passed = row["passes"] == "true"
        color = "#16a34a" if passed else "#dc2626"
        lines.append(_svg_rect(20, y, 8, 22, color))
        lines.append(_svg_text(38, y + 16, str(row["scenario_id"]), size=11, weight="700"))
        lines.append(
            _svg_text(
                390,
                y + 16,
                f"steps={row['steps']} states={row['actual_states']} release={row['actual_release_count']}",
                size=10,
            )
        )
        lines.append(
            _svg_text(850, y + 16, "PASS" if passed else "FAIL", color=color, weight="700")
        )
    lines.append(
        _svg_text(
            20,
            height - 14,
            f"scenarios={summary['scenario_count']} passed={summary['passed']} failed={summary['failed']} total_steps={summary['total_steps']} host_only=true target_build=false",
        )
    )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_sbom(path: Path, summary: dict[str, Any]) -> None:
    categories = sorted(
        ((str(key), int(value)) for key, value in summary["by_category"].items()),
        key=lambda item: (-item[1], item[0]),
    )
    width = 1000
    height = 112 + len(categories) * 32 + 30
    lines = _svg_open(
        width,
        height,
        "P11 reference SBOM component categories",
        "39 components; reference inventory only, not supplier-qualified, no vulnerability scan or licence audit",
    )
    max_count = max(count for _, count in categories) if categories else 1
    for index, (category, count) in enumerate(categories):
        y = 76.0 + index * 32.0
        lines.append(_svg_text(20, y + 17, category, size=11, weight="700"))
        bar_width = 660.0 * count / max_count
        color = (
            "#0ea5e9"
            if category in {"firmware_source", "bridge_source", "generator"}
            else "#64748b"
        )
        lines.append(_svg_rect(250, y, bar_width, 22, color))
        lines.append(_svg_text(258 + bar_width, y + 16, str(count), weight="700"))
    lines.append(
        _svg_text(
            20,
            height - 14,
            f"components={summary['component_count']} hashed={summary['hashed_components']} supplier_qualified=false production_bom=false vulnerability_scan=false",
        )
    )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Reports and evidence summary
# ---------------------------------------------------------------------------


def _write_traceability_report(path: Path, params: dict[str, Any], ctx: dict[str, Any]) -> None:
    trace_rows = ctx["trace_rows"]
    trace_summary = ctx["trace_summary"]
    lines = [
        "# P11 End-to-End Traceability Audit (P1 -> P2 -> P9)",
        "",
        f"- **Baseline:** P11 ({params['baseline_date']}), revision {params['revision']}",
        f"- **Status:** {params['status']}",
        f"- **Disposition:** {params['disposition']}",
        f"- **Claim status:** {CLAIM_STATUS}",
        f"- **Release authority:** {RELEASE_AUTHORITY}",
        "- **Honesty boundary:** This audit is host-reference engineering evidence only. Physical verification is not executed, no bench or field evidence exists (`bench_or_field_evidence=NONE`), and no certification or compliance claim is made.",
        "",
        "## Method",
        "",
        "The audit reads the unchanged P1 SYS/SWR/SAF baseline documents, the P1 traceability matrix, the P2 component traceability matrix and the P9 requirement coverage and test-card tables. Every one of the 92 P1 requirements (36 SYS, 33 SWR, 23 SAF) is checked for parent-child consistency, P2 component allocation, P9 coverage presence, P1-to-P9 text and verification-method agreement, host-card execution status and physical-card status. No P1, P2 or P9 source file is modified.",
        "",
        "## Summary",
        "",
        _md_table(
            ["Metric", "Value"],
            [
                ["Requirements audited", trace_summary["requirements_total"]],
                [
                    "SYS / SWR / SAF",
                    f"{trace_summary['sys_total']} / {trace_summary['swr_total']} / {trace_summary['saf_total']}",
                ],
                [
                    "P1 matrix SYS links (SWR / SAF)",
                    f"{trace_summary['p1_links_swr']} / {trace_summary['p1_links_saf']}",
                ],
                [
                    "P2 component links (SYS / SWR / SAF)",
                    f"{trace_summary['p2_links_sys']} / {trace_summary['p2_links_swr']} / {trace_summary['p2_links_saf']}",
                ],
                [
                    "Requirements with P2 component link",
                    f"{trace_summary['p2_requirements_linked']}/92",
                ],
                [
                    "Requirements with valid P1 parent/child trace",
                    f"{trace_summary['p1_trace_parent_ok']}/92",
                ],
                [
                    "P9 coverage present / text matches / methods match",
                    f"{trace_summary['p9_coverage_present']}/92 / {trace_summary['p9_text_matches_p1']}/92 / {trace_summary['p9_verification_methods_match']}/92",
                ],
                [
                    "Host-mapped requirements (EXECUTED_HOST_REFERENCE)",
                    trace_summary["host_card_mapped"],
                ],
                [
                    "Justified physical-only gaps (no host card)",
                    trace_summary["physical_only_gaps"],
                ],
                ["Unexplained gaps", trace_summary["unexplained_gaps"]],
                [
                    "Test cards total / host / physical NOT_EXECUTED",
                    f"{trace_summary['test_cards_total']} / {trace_summary['host_cards']} / {trace_summary['physical_cards_not_executed']}",
                ],
                [
                    "All 56 test cards referenced by coverage",
                    _bool(bool(trace_summary["all_test_cards_used"])),
                ],
                [
                    "Requirements with physical status NOT_EXECUTED",
                    f"{trace_summary['physical_status_not_executed']}/92",
                ],
                [
                    "Requirements with verification closure OPEN",
                    f"{trace_summary['verification_closure_open']}/92",
                ],
            ],
        ),
        "",
        "## Audit status counts",
        "",
        _md_table(
            ["Audit status", "Count"],
            [[key, value] for key, value in trace_summary["audit_status_counts"].items()],
        ),
        "",
        "## Justified physical-only gaps",
        "",
        "Seven requirements have only physical test cards and no host card. Each is justified below; none is an unexplained gap. All listed physical cards remain `NOT_EXECUTED`.",
        "",
        _md_table(
            ["Requirement", "Physical cards", "Justification"],
            [
                [
                    row["req_id"],
                    row["physical_test_cards"],
                    row["gap_justification"],
                ]
                for row in trace_rows
                if row["host_card_status"] == "NO_HOST_CARD_PHYSICAL_ONLY"
            ],
        ),
        "",
        "## Per-requirement audit table",
        "",
        _md_table(
            [
                "Requirement",
                "Type",
                "P1 trace OK",
                "P2 components",
                "P9 text/method",
                "Host cards",
                "Physical cards",
                "Closure",
                "Audit status",
            ],
            [
                [
                    row["req_id"],
                    row["req_type"],
                    row["p1_trace_parent_ok"],
                    row["p2_component_count"],
                    f"{row['p9_text_matches_p1']}/{row['p9_verification_methods_match']}",
                    row["host_test_cards"] or "NONE",
                    row["physical_test_cards"],
                    row["verification_closure"],
                    row["audit_status"],
                ]
                for row in trace_rows
            ],
        ),
        "",
        "## Limitations",
        "",
        "- The audit verifies document and data traceability only; it is not an independent external assessment or certification audit.",
        "- Host-reference evidence is not bench, HIL, environmental, EMC, drop or field evidence; all physical test cards remain `NOT_EXECUTED` and all requirement closures remain `OPEN`.",
        "- No certification, compliance, production or operational-release claim is made; release authority remains `NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE` and the P5 single placement gate remains the only release path.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_security_report(path: Path, params: dict[str, Any], ctx: dict[str, Any]) -> None:
    sbom_rows = ctx["sbom_rows"]
    sbom_summary = ctx["sbom_summary"]
    update_rows = ctx["update_rows"]
    update_summary = ctx["update_summary"]
    lines = [
        "# P11 Security, Supply-Chain and Secure-Update Assurance Report",
        "",
        f"- **Baseline:** P11 ({params['baseline_date']}), revision {params['revision']}",
        f"- **Status:** {params['status']}",
        f"- **SBOM status:** {params['sbom']['status']}",
        f"- **Update signature reference:** {params['update']['signature_reference']}",
        "- **Honesty boundary:** Host-reference assurance only. The SBOM is a reference inventory, the update verifier uses HMAC-SHA256 stand-in signatures on public test material, and no cryptographic validation, hardware secure boot, boot-time measurement, certification or compliance claim is made. `bench_or_field_evidence=NONE`; no bench or field evidence exists.",
        "",
        "## Reference SBOM",
        "",
        _md_table(
            ["Metric", "Value"],
            [
                ["Format", params["sbom"]["format"]],
                ["Components", sbom_summary["component_count"]],
                ["Hashed components", sbom_summary["hashed_components"]],
                ["Firmware source components", sbom_summary["firmware_source_components"]],
                ["Bridge source components", sbom_summary["bridge_source_components"]],
                ["Extra host/hardware/planned components", sbom_summary["extra_components"]],
                ["Supplier qualified", _bool(bool(sbom_summary["supplier_qualified"]))],
                ["Production BOM", _bool(bool(sbom_summary["production_bom"]))],
                [
                    "Vulnerability scan executed",
                    _bool(bool(sbom_summary["vulnerability_scan_executed"])),
                ],
                ["Licence audit executed", _bool(bool(sbom_summary["license_audit_executed"]))],
                ["Crypto validation", _bool(bool(sbom_summary["crypto_validation"]))],
            ],
        ),
        "",
        "Components by category:",
        "",
        _md_table(
            ["Category", "Components"],
            [[key, value] for key, value in sbom_summary["by_category"].items()],
        ),
        "",
        "### SBOM component inventory",
        "",
        _md_table(
            [
                "ID",
                "Name",
                "Category",
                "Version",
                "Supplier",
                "Licence",
                "Source",
                "Status",
                "SHA-256",
            ],
            [
                [
                    row["component_id"],
                    row["name"],
                    row["category"],
                    row["version"],
                    row["supplier"],
                    row["license"],
                    row["source"],
                    row["status"],
                    row["sha256"] or "N/A",
                ]
                for row in sbom_rows
            ],
        ),
        "",
        "SBOM limitations: the inventory lists host source hashes and planned host/hardware components only. It is not a production bill of materials, supplier qualification, export-control determination, vulnerability scan or licence audit; hardware suppliers and versions remain planned or TBD.",
        "",
        "## Host secure-update verifier",
        "",
        "The verifier checks envelope schema, payload SHA-256 and length, HMAC-SHA256 reference signature over canonical header bytes, key activity and revocation, rollback floor, debug-path rejection, recovery image handling and key-rotation envelopes. The HMAC key is derived deterministically from public test material and is explicitly marked `REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED`; it is not a deployed secret and not validated cryptography.",
        "",
        _md_table(
            ["Metric", "Value"],
            [
                ["Envelope scenarios", update_summary["scenario_count"]],
                ["Verification check rows", update_summary["verification_rows"]],
                ["Accepted rows", update_summary["accepted_rows"]],
                ["Rejected rows", update_summary["rejected_rows"]],
                [
                    "Passed rows",
                    f"{update_summary['passed_rows']}/{update_summary['verification_rows']}",
                ],
                ["Envelopes generated", update_summary["envelope_count"]],
                ["Crypto validation", _bool(bool(update_summary["crypto_validation"]))],
                [
                    "Hardware secure boot verified",
                    _bool(bool(update_summary["hardware_secure_boot_verified"])),
                ],
                ["Boot time measured", _bool(bool(update_summary["boot_time_measured"]))],
            ],
        ),
        "",
        "### Verification check rows",
        "",
        _md_table(
            [
                "Check",
                "Scenario",
                "Envelope",
                "Type",
                "Version",
                "Key",
                "Hash OK",
                "Signature OK",
                "Decision",
                "Reason",
                "Accepted",
                "Active slot after",
                "Pass",
            ],
            [
                [
                    row["check_id"],
                    row["scenario_id"],
                    row["envelope_label"],
                    row["envelope_type"],
                    row["version"],
                    row["key_id"],
                    row["hash_ok"],
                    row["signature_ok"],
                    row["decision"],
                    row["reason"],
                    row["accepted"],
                    row["active_slot_after"],
                    row["passes"],
                ]
                for row in update_rows
            ],
        ),
        "",
        "### Reason counts",
        "",
        _md_table(
            ["Reason", "Checks"],
            [[key, value] for key, value in update_summary["reason_counts"].items()],
        ),
        "",
        "## Limitations and external actions",
        "",
        "- Reference signatures are HMAC-SHA256 stand-ins on public material, not validated cryptography, not a hardware root of trust and not a secure-boot implementation.",
        "- No target bootloader, secure element, key-provisioning ceremony, side-channel assessment, penetration test, hardware secure boot or boot-time measurement exists.",
        "- No supplier qualification, production BOM, vulnerability scan, licence audit, certification or compliance claim is made.",
        "- External cryptographic and secure-update validation remains open in OA-23; operational release is not authorized and the P5 single placement gate remains the only release path.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_bridge_report(path: Path, params: dict[str, Any], ctx: dict[str, Any]) -> None:
    bridge_rows = ctx["bridge_rows"]
    bridge_summary = ctx["bridge_summary"]
    bridge_results = ctx["bridge_results"]
    step_rows: list[list[Any]] = []
    for scenario in bridge_results["scenarios"]:
        for step in scenario["steps"]:
            actual = step["actual"]
            step_rows.append(
                [
                    scenario["scenario_id"],
                    step["step"],
                    step["label"],
                    "; ".join(str(value) for value in scenario["expected_states"]),
                    "; ".join(str(value) for value in scenario["actual_states"]),
                    actual["state"],
                    actual["return_code"],
                    actual["active_mask"],
                    actual["release_count"],
                    actual["deny_reason"],
                    actual["fault_reason"],
                    _bool(bool(actual["rail_powered"])),
                    _bool(bool(actual["any_driver_on"])),
                    _bool(bool(step["passes"])),
                ]
            )
    lines = [
        "# P11 Host-Only C SIL Bridge Feasibility Report",
        "",
        f"- **Baseline:** P11 ({params['baseline_date']}), revision {params['revision']}",
        f"- **Bridge status:** {params['bridge']['status']}",
        f"- **Overall:** {OVERALL}",
        f"- **Claim status:** {CLAIM_STATUS}",
        f"- **Release authority:** {RELEASE_AUTHORITY}",
        "- **Honesty boundary:** Host-only GCC C11 feasibility evidence. This is not a target build, not hardware SIL, not HIL, not bench or field evidence (`bench_or_field_evidence=NONE`), and no cryptographic validation, certification or compliance claim is made. The bridge adds no release path and no release authority; the unmodified P5 single placement gate in `payload_gate.c` remains the sole release path.",
        "",
        "## Method",
        "",
        "The generator compiles `13-assurance-hardening/bridge/p11_bridge.c` together with the unmodified P5 firmware sources (`hal_sim.c`, `log.c`, `crc.c`, `payload_gate.c`) as a temporary shared library with strict GCC C11 warning-as-error flags, loads it through Python `ctypes` and drives the P5 `pg_step()` state machine. The temporary binary is deleted when the generator exits; no shared object, object file or target artifact is committed. Compiler version and stack usage are not embedded; only fixed flags, source SHA-256 hashes and observed decision outputs are recorded.",
        "",
        _md_table(
            ["Bridge source", "SHA-256"],
            [[entry["path"], entry["sha256"]] for entry in bridge_summary["bridge_sources"]],
        ),
        "",
        _md_table(
            ["Firmware source compiled into host bridge", "SHA-256"],
            [[entry["path"], entry["sha256"]] for entry in bridge_summary["firmware_sources"]],
        ),
        "",
        "GCC flags: `" + " ".join(bridge_summary["gcc_flags"]) + "` plus `-fPIC -shared`.",
        "",
        "## Scenario summary",
        "",
        _md_table(
            ["Metric", "Value"],
            [
                ["Scenarios", bridge_summary["scenario_count"]],
                ["Passed / failed", f"{bridge_summary['passed']} / {bridge_summary['failed']}"],
                ["Total steps", bridge_summary["total_steps"]],
                [
                    "Host-only / ctypes loaded",
                    f"{_bool(bool(bridge_summary['host_only']))} / {_bool(bool(bridge_summary['ctypes_loaded']))}",
                ],
                ["Target build executed", _bool(bool(bridge_summary["target_build_executed"]))],
                [
                    "Hardware SIL / HIL executed",
                    f"{_bool(bool(bridge_summary['hardware_sil_executed']))} / {_bool(bool(bridge_summary['hil_executed']))}",
                ],
                ["Physical execution", bridge_summary["physical_execution"]],
                ["Bench or field evidence", bridge_summary["bench_or_field_evidence"]],
            ],
        ),
        "",
        _md_table(
            [
                "Scenario",
                "Title",
                "Steps",
                "Expected states",
                "Actual states",
                "Release count",
                "Deny reason",
                "Fault reason",
                "Latched mask",
                "Pass",
            ],
            [
                [
                    row["scenario_id"],
                    row["title"],
                    row["steps"],
                    row["expected_states"],
                    row["actual_states"],
                    row["actual_release_count"],
                    row["actual_deny_reason"],
                    row["actual_fault_reason"],
                    row["actual_latched_mask"],
                    row["passes"],
                ]
                for row in bridge_rows
            ],
        ),
        "",
        "## Step-level results",
        "",
        _md_table(
            [
                "Scenario",
                "Step",
                "Label",
                "Expected states",
                "Actual states",
                "State",
                "Return",
                "Active mask",
                "Releases",
                "Deny reason",
                "Fault reason",
                "Rail",
                "Driver",
                "Pass",
            ],
            step_rows,
        ),
        "",
        "## State and reason enumeration verified",
        "",
        _md_table(
            ["Symbol", "Value"],
            [
                ["PG_STATE_SAFE_LOCKED", 0],
                ["PG_STATE_ARM_REQUESTED", 1],
                ["PG_STATE_ARMED", 2],
                ["PG_STATE_APPROVAL_PENDING", 3],
                ["PG_STATE_RELEASE_READY", 4],
                ["PG_STATE_RELEASED", 5],
                ["PG_STATE_DENIED", 6],
                ["PG_STATE_FAULT_LOCKED", 7],
                ["PG_DENY_SITE_GUARD", 3],
                ["PG_DENY_APPROVAL", 4],
                ["PG_DENY_INTERLOCK", 5],
                ["PG_DENY_EXPIRED", 6],
                ["PG_DENY_CRITICAL", 8],
                ["PG_FAULT_TAMPER", 1],
                ["PG_FAULT_WRONG_CELL", 3],
                ["MKR_ERR_DENIED", -6],
                ["MKR_ERR_FAULT", -5],
            ],
        ),
        "",
        "## Boundary and limitations",
        "",
        "- The bridge is a thin host adapter only; it calls the P5 simulated HAL and P5 gate, adds no latch/cell caller and no second release path, and cannot bypass any fail-closed interlock.",
        "- No ARM cross-compiler, STM32H7 target build, target timing analysis, hardware SIL, HIL, bench, environmental, EMC, drop or field execution exists.",
        "- The nominal, expiry, denial, emergency-stop, tamper/reset, same-cell rearm, wrong-cell and stale-approval scenarios demonstrate decision-logic feasibility on the host only; they are not physical evidence.",
        "- No certification, compliance, production or operational-release claim is made; release authority remains `NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE`.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_assurance_report(path: Path, params: dict[str, Any], ctx: dict[str, Any]) -> None:
    trace_summary = ctx["trace_summary"]
    sbom_summary = ctx["sbom_summary"]
    update_summary = ctx["update_summary"]
    bridge_summary = ctx["bridge_summary"]
    boundary = ctx["boundary"]
    index_summary = ctx["index_summary"]
    checks_passed = sum(1 for check in boundary["checks"] if check["passes"])
    lines = [
        "# P11 Assurance Hardening Verification Report",
        "",
        f"- **Baseline:** P11 ({params['baseline_date']}), revision {params['revision']}",
        f"- **Overall:** {OVERALL}",
        f"- **Status:** {params['status']}",
        f"- **Disposition:** {params['disposition']}",
        f"- **Claim status:** {CLAIM_STATUS}",
        f"- **Release authority:** {RELEASE_AUTHORITY}",
        "- **Honesty boundary:** All P11 outputs are deterministic host-reference assurance evidence only. No target build, hardware secure boot, boot-time measurement, HIL, bench, environmental, EMC, drop, field, cryptographic-validation, certification, compliance or operational-release evidence is claimed. `bench_or_field_evidence=NONE`; all 28 physical P9 cards remain `NOT_EXECUTED`.",
        "",
        "## Deliverables and computed results",
        "",
        _md_table(
            ["Area", "Result"],
            [
                [
                    "Traceability audit",
                    f"{trace_summary['requirements_total']} requirements; {trace_summary['host_card_mapped']} host-mapped; {trace_summary['physical_only_gaps']} justified physical-only; {trace_summary['unexplained_gaps']} unexplained gaps",
                ],
                [
                    "SBOM",
                    f"{sbom_summary['component_count']} components; {sbom_summary['hashed_components']} source-hashed; reference inventory only",
                ],
                [
                    "Update verifier",
                    f"{update_summary['scenario_count']} scenarios; {update_summary['verification_rows']} check rows; {update_summary['accepted_rows']} accepted; {update_summary['rejected_rows']} rejected; {update_summary['passed_rows']} passed",
                ],
                [
                    "Host C SIL bridge",
                    f"{bridge_summary['scenario_count']} scenarios; {bridge_summary['passed']} passed; {bridge_summary['failed']} failed; {bridge_summary['total_steps']} steps; host-only",
                ],
                [
                    "P0-P10 artifact index",
                    f"{index_summary['entries']} entries; {index_summary['total_bytes']} bytes; SHA-256",
                ],
                [
                    "Boundary audit",
                    f"{checks_passed}/{len(boundary['checks'])} checks passed; {boundary['forbidden_identifier_hits']} forbidden identifier hits",
                ],
            ],
        ),
        "",
        "## Boundary audit checks",
        "",
        _md_table(
            ["Check", "Name", "Pass", "Detail"],
            [
                [check["check_id"], check["name"], _bool(bool(check["passes"])), check["detail"]]
                for check in boundary["checks"]
            ],
        ),
        "",
        "## Honesty statement",
        "",
        "- P11 closes the deterministic assurance-hardening work on the P0-P10 host-reference baseline; it does not convert host analysis into physical evidence.",
        "- The traceability audit finds zero unexplained gaps while preserving 7 justified physical-only gaps, 28 host-reference cards and 28 physical cards marked `NOT_EXECUTED`; all 92 requirements remain verification closure `OPEN`.",
        "- The SBOM is a deterministic reference inventory only: not supplier-qualified, not a production BOM, and not supported by a vulnerability scan or licence audit.",
        "- The update verifier uses HMAC-SHA256 stand-in signatures on public test material (`REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED`); `crypto_validation=false`, `hardware_secure_boot_verified=false` and `boot_time_measured=false`.",
        "- The C SIL bridge is compiled on the host only with GCC C11 and loaded with ctypes; `sil_bridge_host_only_not_target_build=true` and `no_target_build_or_hil=true`, with no target toolchain, hardware SIL or HIL execution.",
        "- No certification, compliance, production or operational-release claim is made; release authority remains `NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE` and the P5 single placement gate remains the only release path.",
        "",
        "## External limitations and next-phase entry",
        "",
        "- External update/cryptographic validation, target/ARM C bridge and SoC SIL/HIL realization, and independent P11 evidence validation remain open and are recorded as OA-23 and open actions in the risk register (33 risks remain open).",
        "- All 28 physical P9 test cards remain `NOT_EXECUTED`; no bench, HIL, environmental, EMC, drop or field evidence exists and external compliance gaps remain open.",
        "- P12 (final review and production-readiness planning) is planned next; operational release is not authorized.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_summary(path: Path, params: dict[str, Any], ctx: dict[str, Any]) -> None:
    trace_summary = ctx["trace_summary"]
    sbom_summary = ctx["sbom_summary"]
    update_summary = ctx["update_summary"]
    bridge_summary = ctx["bridge_summary"]
    boundary = ctx["boundary"]
    index_summary = ctx["index_summary"]
    checks_passed = sum(1 for check in boundary["checks"] if check["passes"])
    lines = [
        "# P11 Assurance Hardening Evidence Summary",
        "",
        f"- **Baseline:** P11 ({params['baseline_date']}), revision {params['revision']}",
        f"- **Overall:** {OVERALL}",
        f"- **Status:** {params['status']}",
        f"- **Disposition:** {params['disposition']}",
        f"- **Claim status:** {CLAIM_STATUS}",
        f"- **Release authority:** {RELEASE_AUTHORITY}",
        "- **Honesty:** Host-reference assurance only; physical execution `NOT_EXECUTED`, external evidence `NONE`, `bench_or_field_evidence=NONE`; no bench, no HIL, no target build, no certification, no compliance and no operational release authorization.",
        "",
        "## Computed results",
        "",
        _md_table(
            ["Artifact", "Result"],
            [
                [
                    "Traceability audit",
                    f"{trace_summary['requirements_total']} requirements (36 SYS / 33 SWR / 23 SAF), {trace_summary['host_card_mapped']} host-mapped, {trace_summary['physical_only_gaps']} justified physical-only, {trace_summary['unexplained_gaps']} unexplained gaps, 28 host cards + 28 physical cards NOT_EXECUTED, 92 closure OPEN",
                ],
                [
                    "Reference SBOM",
                    f"{sbom_summary['component_count']} components, {sbom_summary['hashed_components']} SHA-256 source hashes, categories {sbom_summary['by_category']}",
                ],
                [
                    "Reference update verifier",
                    f"{update_summary['scenario_count']} scenarios, {update_summary['verification_rows']} rows, {update_summary['accepted_rows']} accepted, {update_summary['rejected_rows']} rejected, {update_summary['passed_rows']} passed, crypto_validation=false",
                ],
                [
                    "Host C SIL bridge",
                    f"{bridge_summary['scenario_count']} scenarios, {bridge_summary['passed']} passed, {bridge_summary['total_steps']} steps, host-only GCC C11 + ctypes",
                ],
                [
                    "Boundary audit",
                    f"{checks_passed}/{len(boundary['checks'])} checks passed, {boundary['forbidden_identifier_hits']} forbidden hits",
                ],
                [
                    "P0-P10 artifact index",
                    f"{index_summary['entries']} entries, {index_summary['total_bytes']} bytes, index digest {index_summary['index_digest_sha256']}",
                ],
            ],
        ),
        "",
        "## Output index",
        "",
        "- `13-assurance-hardening/traceability/p11_traceability_audit.md`",
        "- `13-assurance-hardening/security/p11_security_supply_chain_report.md`",
        "- `13-assurance-hardening/bridge/p11_sil_bridge_report.md`",
        "- `13-assurance-hardening/verification/p11_assurance_report.md`",
        "- `13-assurance-hardening/release/p11_release_manifest.json`",
        "- `13-assurance-hardening/data/`: parameters, traceability audit CSV, SBOM JSON/CSV, update envelopes JSON and verification CSV, SIL bridge summary CSV and results JSON, analysis results JSON, boundary scan JSON, artifact index CSV, provenance JSON",
        "- `13-assurance-hardening/plots/`: traceability coverage, update verification, bridge scenarios and SBOM categories SVGs",
        "",
        "## Limitations",
        "",
        "No target build, hardware secure boot, boot-time measurement, cryptographic validation, HIL, bench, environmental, EMC, drop or field test was executed. All physical P9 cards remain NOT_EXECUTED and all 33 programme risks remain open. No certification, compliance, production or operational-release claim is made; the P5 single placement gate remains the only release path and release authority remains advisory only.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# P11 boundary audit
# ---------------------------------------------------------------------------


def _run_boundary(
    params: dict[str, Any],
    project_root: Path,
    p11_dir: Path,
    ctx: dict[str, Any],
) -> dict[str, Any]:
    cfg = params["boundary"]
    safety_flags = params["safety"]
    scope = params["scope"]
    trace_summary = ctx["trace_summary"]
    trace_rows = ctx["trace_rows"]
    sbom_summary = ctx["sbom_summary"]
    update_summary = ctx["update_summary"]
    bridge_summary = ctx["bridge_summary"]
    bridge_rows = ctx["bridge_rows"]
    boundary_checks_placeholder: list[dict[str, Any]] = []

    def add_check(check_id: str, name: str, passes: bool, detail: str) -> None:
        boundary_checks_placeholder.append(
            {"check_id": check_id, "name": name, "passes": bool(passes), "detail": detail}
        )

    all_flags_true = bool(
        len(safety_flags) == 18 and all(value is True for value in safety_flags.values())
    )
    scope_honest = bool(
        params.get("status") == STATUS
        and params.get("disposition") == DISPOSITION
        and scope.get("release_authority") == RELEASE_AUTHORITY
        and scope.get("single_placement_gate_sole_release_path") is True
        and scope.get("soc_advisory_only") is True
        and scope.get("host_reference_only") is True
        and scope.get("target_build") == "BLOCKED_NOT_EXECUTED"
        and scope.get("physical_execution") == "NOT_EXECUTED"
        and scope.get("external_evidence") == "NONE"
        and scope.get("bench_or_field_evidence") == "NONE"
        and scope.get("crypto_validation") is False
        and scope.get("hardware_secure_boot_verified") is False
        and scope.get("boot_time_measured") is False
        and scope.get("operational_release_authorized") is False
        and scope.get("release_approved") is False
        and scope.get("certification_claimed") is False
        and scope.get("compliance_claimed") is False
    )
    add_check(
        "BA-01",
        "all 18 P11 safety flags are true and scope honesty flags are false/blocked as required",
        all_flags_true and scope_honest,
        f"{sum(1 for value in safety_flags.values() if value is True)}/{len(safety_flags)} safety flags true; scope_honest={scope_honest}; target_build=BLOCKED_NOT_EXECUTED",
    )

    p10_results = _load_json(P10_RESULTS_PATH)
    p10_summary = p10_results["summary"]
    authority_ok = bool(
        str(cfg["release_authority"]) == RELEASE_AUTHORITY
        and str(scope.get("release_authority")) == RELEASE_AUTHORITY
        and safety_flags.get("single_placement_gate_sole_release_path") is True
        and safety_flags.get("no_direct_release_authority") is True
        and safety_flags.get("no_second_release_path") is True
        and safety_flags.get("soc_advisory_only") is True
        and p10_results.get("release_authority") == RELEASE_AUTHORITY
        and p10_summary.get("release_authority") == RELEASE_AUTHORITY
        and p10_results.get("claim_status") == CLAIM_STATUS
    )
    add_check(
        "BA-02",
        "release authority remains advisory only to the P5 single placement gate",
        authority_ok,
        f"release_authority={cfg['release_authority']}; single_gate_flag=true; SoC advisory only; P10 authority preserved",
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
    bridge_text = (p11_dir / "bridge/p11_bridge.c").read_text(encoding="utf-8")
    bridge_energy_lines = [
        line.strip()
        for line in bridge_text.splitlines()
        if call_pattern.search(line) and not line.strip().startswith(("//", "*", "/*"))
    ]
    callers_ok = bool(
        sorted(callers) == [expected_caller]
        and len(call_sites) == expected_call_sites
        and not bridge_energy_lines
    )
    add_check(
        "BA-03",
        "single placement gate is the sole firmware caller of latch and cell energy and the bridge adds no direct energy call",
        callers_ok,
        f"firmware callers={sorted(callers)}; call_sites={len(call_sites)}; expected_call_sites={expected_call_sites}; bridge_direct_energy_calls={len(bridge_energy_lines)}",
    )

    p11_files: list[Path] = []
    scanned_extensions = {str(item).lower() for item in cfg["scanned_extensions"]}
    excluded_names = {str(item) for item in cfg["scan_excluded_names"]}
    for path in sorted(p11_dir.rglob("*")):
        if not path.is_file():
            continue
        if path.name in excluded_names:
            continue
        if "__pycache__" in path.parts:
            continue
        if path.suffix.lower() in scanned_extensions:
            p11_files.append(path)
    p11_hits: list[dict[str, Any]] = []
    for path in p11_files:
        text = path.read_text(encoding="utf-8", errors="replace")
        hits = _forbidden_hits(text)
        if hits:
            p11_hits.append(
                {"file": path.relative_to(p11_dir).as_posix(), "hits": sorted(set(hits))}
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
    total_hits = sum(len(entry["hits"]) for entry in p11_hits + firmware_hits)
    expected_firmware_files = int(cfg["expected_firmware_files_scanned"])
    hits_ok = bool(
        total_hits <= int(cfg["max_forbidden_hits"])
        and len(firmware_files) == expected_firmware_files
    )
    add_check(
        "BA-04",
        "forbidden identifier scan is clean in P11 files and all 40 firmware sources",
        hits_ok,
        f"scanned_p11_files={len(p11_files)}; firmware_files={len(firmware_files)}; hits={total_hits}",
    )

    p6_summary = _load_json(P6_RESULTS_PATH)["summary"]
    p7_summary = _load_json(P7_RESULTS_PATH)["summary"]
    p8_data = _load_json(P8_RESULTS_PATH)
    p8_summary = p8_data["summary"]
    p8_boundary = _load_json(P8_BOUNDARY_PATH)
    p9_data = _load_json(P9_RESULTS_PATH)
    p9_summary = p9_data["summary"]
    p9_boundary = _load_json(P9_BOUNDARY_PATH)
    p10_boundary = _load_json(P10_BOUNDARY_PATH)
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
        and p10_results.get("overall") == OVERALL
        and p10_results.get("status") == "HOST_REFERENCE_ASSURANCE_ONLY_NOT_BENCH_CERTIFIED"
        and p10_results.get("disposition") == "REFERENCE_BASELINE_COMPLETE_WITH_EXTERNAL_GAPS"
        and p10_results.get("claim_status") == CLAIM_STATUS
        and p10_results.get("release_authority") == RELEASE_AUTHORITY
        and p10_boundary.get("passes") is True
        and p10_boundary.get("forbidden_identifier_hits") == 0
    )
    add_check(
        "BA-05",
        "P6-P10 advisory-only authority, single-gate boundary and P10 PASS_HOST_REFERENCE status are preserved",
        preserved_ok,
        f"p6_authority={p6_summary.get('release_authority')}; p7_authority={p7_summary.get('release_authority')}; "
        f"p8_boundary_pass={p8_boundary.get('passes')}; p9_boundary_pass={p9_boundary.get('passes')}; "
        f"p10_boundary_pass={p10_boundary.get('passes')}; p10_overall={p10_results.get('overall')}",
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
        f"total_cards={len(cards)}; host_executed_cards={len(host_cards)}; physical_not_executed={len(not_executed)}; bench_or_field_evidence=NONE",
    )

    claims_ok = bool(
        params.get("status") == STATUS
        and params.get("disposition") == DISPOSITION
        and scope_honest
        and cfg.get("no_bench_or_field_evidence") is True
        and safety_flags.get("no_crypto_validation_claim") is True
        and safety_flags.get("no_certification_or_compliance_claim") is True
        and safety_flags.get("no_operational_release_authorization") is True
        and safety_flags.get("host_only_not_bench_hil_emc_field") is True
        and safety_flags.get("simulation_never_labelled_as_physical_evidence") is True
        and sbom_summary.get("supplier_qualified") is False
        and sbom_summary.get("production_bom") is False
        and sbom_summary.get("vulnerability_scan_executed") is False
        and sbom_summary.get("license_audit_executed") is False
        and sbom_summary.get("crypto_validation") is False
        and update_summary.get("crypto_validation") is False
        and update_summary.get("hardware_secure_boot_verified") is False
        and update_summary.get("boot_time_measured") is False
        and bridge_summary.get("target_build_executed") is False
        and bridge_summary.get("hardware_sil_executed") is False
        and bridge_summary.get("hil_executed") is False
        and bridge_summary.get("bench_or_field_evidence") == "NONE"
        and p10_summary.get("certification_claimed") is False
        and p10_summary.get("compliance_claimed") is False
    )
    add_check(
        "BA-07",
        "no certification, compliance, cryptographic, hardware-secure-boot, boot-time or operational-release claim",
        claims_ok,
        "status=HOST_REFERENCE_ASSURANCE_ONLY_NOT_BENCH_VERIFIED; physical_execution=NOT_EXECUTED; external_evidence=NONE; "
        "bench_or_field_evidence=NONE; crypto_validation=false; hardware_secure_boot_verified=false; boot_time_measured=false; "
        "operational_release_authorized=false; release_approved=false",
    )

    all_p11_files = [
        path
        for path in sorted(p11_dir.rglob("*"))
        if path.is_file() and "__pycache__" not in path.parts
    ]
    py_files = sorted(
        path.relative_to(p11_dir).as_posix()
        for path in all_p11_files
        if path.suffix.lower() == ".py"
    )
    c_files = sorted(
        path.relative_to(p11_dir).as_posix()
        for path in all_p11_files
        if path.suffix.lower() in {".c", ".h"}
    )
    disallowed_suffixes = {".o", ".elf", ".bin", ".so", ".a", ".hex", ".s", ".out", ".exe"}
    disallowed_artifacts = sorted(
        path.relative_to(p11_dir).as_posix()
        for path in all_p11_files
        if path.suffix.lower() in disallowed_suffixes
    )
    script_text = (p11_dir / "analysis/run_p11_analysis.py").read_text(encoding="utf-8")
    imported_modules = sorted(
        set(re.findall(r"^(?:import|from)\s+([A-Za-z_][A-Za-z0-9_]*)", script_text, re.M))
    )
    allowed_modules = {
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
    imports_ok = bool(imported_modules and set(imported_modules) <= allowed_modules)
    expected_bridge_sources = sorted(
        Path(str(item)).relative_to("13-assurance-hardening").as_posix()
        for item in cfg["expected_bridge_sources"]
    )
    python_only_ok = bool(
        py_files == ["analysis/run_p11_analysis.py"]
        and c_files == expected_bridge_sources
        and disallowed_artifacts == []
        and imports_ok
        and cfg.get("generator_is_analysis_only") is True
        and str(params["bridge"]["status"]) == "HOST_C_SIL_BRIDGE_FEASIBLE_NOT_TARGET_BUILD"
    )
    add_check(
        "BA-08",
        "P11 analysis is Python standard-library only, bridge C lives only under bridge/ and no target artifact or binary is present",
        python_only_ok,
        f"python_files={py_files}; c_files={c_files}; disallowed_artifacts={len(disallowed_artifacts)}; "
        f"imports_stdlib_only={imports_ok}; target_build=BLOCKED_NOT_EXECUTED",
    )

    manifest = ctx["manifest"]
    manifest_summary = manifest.get("summary", {})
    trace_honest = bool(
        len(trace_rows) == 92
        and trace_summary["requirements_total"] == 92
        and trace_summary["sys_total"] == 36
        and trace_summary["swr_total"] == 33
        and trace_summary["saf_total"] == 23
        and trace_summary["p1_trace_parent_ok"] == 92
        and trace_summary["p1_links_swr"] == 79
        and trace_summary["p1_links_saf"] == 55
        and trace_summary["p2_links_sys"] == 128
        and trace_summary["p2_links_swr"] == 37
        and trace_summary["p2_links_saf"] == 72
        and trace_summary["p2_requirements_linked"] == 92
        and trace_summary["p9_coverage_present"] == 92
        and trace_summary["p9_text_matches_p1"] == 92
        and trace_summary["p9_verification_methods_match"] == 92
        and trace_summary["host_card_mapped"] == 85
        and trace_summary["physical_only_gaps"] == 7
        and trace_summary["unexplained_gaps"] == 0
        and trace_summary["zero_unexplained_gaps"] is True
        and trace_summary["expected_physical_only_match"] is True
        and trace_summary["all_test_cards_used"] is True
        and trace_summary["test_cards_total"] == 56
        and trace_summary["host_cards"] == 28
        and trace_summary["physical_cards_not_executed"] == 28
        and trace_summary["verification_closure_open"] == 92
        and trace_summary["physical_status_not_executed"] == 92
        and trace_summary["audit_status_counts"]
        == {
            "JUSTIFIED_PHYSICAL_ONLY_NO_HOST_CARD": 7,
            "TRACED_HOST_REFERENCE_PHYSICAL_OPEN": 85,
        }
        and manifest_summary.get("traceability_requirements") == 92
        and manifest_summary.get("traceability_host_card_mapped") == 85
        and manifest_summary.get("traceability_physical_only_gaps") == 7
        and manifest_summary.get("traceability_unexplained_gaps") == 0
    )
    add_check(
        "BA-09",
        "traceability audit is honest: 92 requirements, 85 host-mapped, 7 justified physical-only gaps, 0 unexplained, 28 physical cards NOT_EXECUTED, 92 closure OPEN",
        trace_honest,
        f"requirements={len(trace_rows)}; host_mapped={trace_summary['host_card_mapped']}; "
        f"physical_only={trace_summary['physical_only_gaps']}; unexplained={trace_summary['unexplained_gaps']}; "
        f"audit_status_counts={trace_summary['audit_status_counts']}; physical_not_executed={trace_summary['physical_cards_not_executed']}; "
        f"closure_open={trace_summary['verification_closure_open']}",
    )

    update_ok = bool(
        sbom_summary.get("component_count") == 39
        and len(ctx["sbom_rows"]) == 39
        and sbom_summary.get("hashed_components") == 29
        and sum(sbom_summary.get("by_category", {}).values()) == 39
        and sbom_summary.get("supplier_qualified") is False
        and sbom_summary.get("production_bom") is False
        and sbom_summary.get("vulnerability_scan_executed") is False
        and sbom_summary.get("license_audit_executed") is False
        and sbom_summary.get("crypto_validation") is False
        and update_summary.get("scenario_count") == 12
        and update_summary.get("verification_rows") == 17
        and len(ctx["update_rows"]) == 17
        and update_summary.get("accepted_rows") == 5
        and update_summary.get("rejected_rows") == 12
        and update_summary.get("passed_rows") == 17
        and update_summary.get("failed_rows") == 0
        and update_summary.get("all_passed") is True
        and update_summary.get("crypto_validation") is False
        and update_summary.get("hardware_secure_boot_verified") is False
        and update_summary.get("boot_time_measured") is False
        and update_summary.get("secure_boot_claim") is False
        and update_summary.get("signature_reference") == "REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED"
        and all(
            row["signature_reference"] == "REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED"
            for row in ctx["update_rows"]
        )
        and manifest_summary.get("sbom_components") == 39
        and manifest_summary.get("update_scenarios") == 12
        and manifest_summary.get("update_verification_rows") == 17
        and manifest_summary.get("update_accepted_rows") == 5
        and manifest_summary.get("update_rejected_rows") == 12
    )
    add_check(
        "BA-10",
        "SBOM and update verifier are honest: 39 reference components, 12 update scenarios/17 rows (5 accepted, 12 rejected), stand-in reference only, crypto_validation=false",
        update_ok,
        f"sbom_components={sbom_summary.get('component_count')}; hashed={sbom_summary.get('hashed_components')}; "
        f"update_scenarios={update_summary.get('scenario_count')}; update_rows={update_summary.get('verification_rows')}; "
        "accepted=5; rejected=12; crypto_validation=false; hardware_secure_boot_verified=false; boot_time_measured=false",
    )

    bridge_ok = bool(
        bridge_summary.get("scenario_count") == 8
        and len(bridge_rows) == 8
        and bridge_summary.get("passed") == 8
        and bridge_summary.get("failed") == 0
        and bridge_summary.get("all_passed") is True
        and bridge_summary.get("host_only") is True
        and bridge_summary.get("ctypes_loaded") is True
        and bridge_summary.get("target_build_executed") is False
        and bridge_summary.get("target_toolchain_used") is False
        and bridge_summary.get("hardware_sil_executed") is False
        and bridge_summary.get("hil_executed") is False
        and bridge_summary.get("bench_or_field_evidence") == "NONE"
        and bridge_summary.get("physical_execution") == "NOT_EXECUTED"
        and bridge_summary.get("compiler_version_embedded") is False
        and bridge_summary.get("stack_usage_embedded") is False
        and bridge_summary.get("bridge_status") == "HOST_C_SIL_BRIDGE_FEASIBLE_NOT_TARGET_BUILD"
        and "-std=c11" in bridge_summary.get("gcc_flags", [])
        and "-Werror" in bridge_summary.get("gcc_flags", [])
        and all(row["passes"] == "true" for row in bridge_rows)
        and all(
            (project_root / entry["path"]).is_file()
            and _sha256(project_root / entry["path"]) == entry["sha256"]
            for entry in bridge_summary.get("bridge_sources", [])
        )
        and all(
            (project_root / entry["path"]).is_file()
            and _sha256(project_root / entry["path"]) == entry["sha256"]
            for entry in bridge_summary.get("firmware_sources", [])
        )
        and manifest_summary.get("bridge_scenarios") == 8
        and manifest_summary.get("bridge_scenarios_passed") == 8
    )
    add_check(
        "BA-11",
        "host-only C SIL bridge compiles and all 8 ctypes-driven scenarios pass against the unmodified P5 gate with no target build or HIL",
        bridge_ok,
        f"bridge_scenarios={bridge_summary.get('scenario_count')}; passed={bridge_summary.get('passed')}; "
        f"steps={bridge_summary.get('total_steps')}; host_only=true; target_build_executed=false; hardware_sil_executed=false; "
        f"ctypes_loaded={bridge_summary.get('ctypes_loaded')}",
    )

    artifact_index_path = p11_dir / "data/p11_artifact_index.csv"
    artifact_rows = ctx["index_rows"]
    index_summary = ctx["index_summary"]
    index_ok = bool(len(artifact_rows) == len(ctx["index_rows"]))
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
        manifest.get("phase") == "P11"
        and manifest.get("status") == STATUS
        and manifest.get("disposition") == DISPOSITION
        and manifest.get("overall") == OVERALL
        and manifest.get("claim_status") == CLAIM_STATUS
        and manifest.get("release_authority") == RELEASE_AUTHORITY
        and manifest_flags.get("operational_release_authorized") is False
        and manifest_flags.get("release_approved") is False
        and manifest_flags.get("certification_claimed") is False
        and manifest_flags.get("compliance_claimed") is False
        and manifest_flags.get("target_build_executed") is False
        and manifest_flags.get("hardware_secure_boot_verified") is False
        and manifest_flags.get("boot_time_measured") is False
        and manifest_flags.get("crypto_validation") is False
        and manifest_flags.get("external_evidence") == "NONE"
        and manifest_flags.get("physical_execution") == "NOT_EXECUTED"
        and manifest_flags.get("bench_or_field_evidence") == "NONE"
        and manifest["artifact_index"].get("sha256") == _sha256(artifact_index_path)
        and manifest["artifact_index"].get("entry_count") == len(artifact_rows)
        and manifest["artifact_index"].get("index_digest_sha256") == index_digest
        and manifest["artifact_index"].get("total_bytes") == int(index_summary["total_bytes"])
        and len(artifact_rows) == int(params["artifact_index"]["expected_entries"])
        and len(artifact_rows) == int(params["expected_counts"]["artifact_index_entries"])
        and ctx.get("manifest_sha") == _sha256(p11_dir / "release/p11_release_manifest.json")
        and all(
            (project_root / entry["path"]).is_file()
            and _sha256(project_root / entry["path"]) == entry["sha256"]
            for entry in manifest.get("referenced_baselines", [])
        )
    )
    manifest_integrity_ok = bool(index_ok and phase_ok and manifest_ok)
    add_check(
        "BA-12",
        "P11 release manifest and P0-P10 artifact index hashes are complete and all release/claim flags are false",
        manifest_integrity_ok,
        f"artifact_entries={len(artifact_rows)}; phases={len(phase_digests)}; index_ok={index_ok}; "
        f"phase_digests_ok={phase_ok}; manifest_ok={manifest_ok}; operational_release_authorized=false; "
        "release_approved=false; certification_claimed=false; compliance_claimed=false",
    )

    all_pass = all(bool(check["passes"]) for check in boundary_checks_placeholder)
    return {
        "schema_version": "1.0",
        "phase": "P11",
        "revision": str(params["revision"]),
        "baseline_date": str(params["baseline_date"]),
        "status": STATUS,
        "release_authority": str(cfg["release_authority"]),
        "claim_status": CLAIM_STATUS,
        "single_placement_gate_callers": sorted(callers),
        "expected_callers": [expected_caller],
        "firmware_call_sites": call_sites,
        "firmware_call_site_count": len(call_sites),
        "bridge_direct_energy_calls": len(bridge_energy_lines),
        "forbidden_identifier_hits": total_hits,
        "forbidden_hits": p11_hits + firmware_hits,
        "scanned_file_count": len(p11_files),
        "scanned_files": [path.relative_to(p11_dir).as_posix() for path in p11_files],
        "firmware_files_scanned": len(firmware_files),
        "p11_python_only": python_only_ok,
        "p10_release_authority": p10_results.get("release_authority"),
        "p6_release_authority": p6_summary.get("release_authority"),
        "p7_release_authority": p7_summary.get("release_authority"),
        "p8_release_authority": p8_summary.get("release_authority"),
        "p9_release_authority": p9_summary.get("release_authority"),
        "p8_boundary_pass": bool(p8_boundary.get("passes")),
        "p9_boundary_pass": bool(p9_boundary.get("passes")),
        "p10_boundary_pass": bool(p10_boundary.get("passes")),
        "host_executed_cards": len(host_cards),
        "physical_cards_not_executed": len(not_executed),
        "bench_or_field_evidence": "NONE",
        "checks": boundary_checks_placeholder,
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
            raise SystemExit(f"missing generated P11 output: {relative}")
        output_hashes.append({"path": relative, "sha256": _sha256(path)})
    parameters_rel = "13-assurance-hardening/data/p11_parameters.json"
    bridge_rels = [
        "13-assurance-hardening/bridge/p11_bridge.c",
        "13-assurance-hardening/bridge/p11_bridge.h",
    ]
    script_rel = "13-assurance-hardening/analysis/run_p11_analysis.py"
    excluded = {parameters_rel, script_rel, *bridge_rels}
    provenance = {
        "schema_version": "1.0",
        "phase": "P11",
        "revision": str(params["revision"]),
        "baseline_date": str(params["baseline_date"]),
        "determinism": (
            "No timestamps, Python version, platform, hostname, compiler version or git state "
            "are embedded in generated outputs."
        ),
        "hashes": {
            "parameters": {"path": parameters_rel, "sha256": input_hashes[parameters_rel]},
            "bridge_sources": [
                {"path": relative, "sha256": input_hashes[relative]} for relative in bridge_rels
            ],
            "analysis_script": {"path": script_rel, "sha256": input_hashes[script_rel]},
            "inputs": [
                {"path": relative, "sha256": input_hashes[relative]}
                for relative in PROVENANCE_INPUTS
                if relative not in excluded
            ],
            "outputs": output_hashes,
        },
        "algorithms": {
            "traceability_audit": (
                "Parses 36 SYS, 33 SWR and 23 SAF P1 requirements and the P1 matrix; checks "
                "parent/child consistency in both directions, P2 component allocations (128 SYS, "
                "37 SWR, 72 SAF links), P9 coverage presence/text/verification methods and card "
                "statuses; 85 host-mapped requirements and 7 justified physical-only gaps; zero "
                "unexplained gaps; all physical cards NOT_EXECUTED and all closures OPEN."
            ),
            "sbom": (
                "Deterministic reference inventory of 26 firmware source files, 2 bridge sources, "
                "1 generator and 10 host/dev/hardware entries (39 total); SHA-256 for 29 host "
                "source files; not supplier-qualified, not a production BOM, no vulnerability scan "
                "or licence audit."
            ),
            "update_verifier": (
                "Reference HMAC-SHA256 signature stand-in on public test material only "
                "(REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED), checking schema, payload hash/length, "
                "debug path, unsigned envelopes, revocation, active key, rollback floor, recovery "
                "and key-rotation envelopes across 12 scenarios and 17 rows (5 accepted, 12 rejected). "
                "Not validated cryptography; no hardware secure boot or boot-time measurement."
            ),
            "sil_bridge": (
                "Host-only GCC C11 shared library compiled in a temporary directory from the P11 "
                "thin bridge plus unmodified P5 hal_sim.c/log.c/crc.c/payload_gate.c, loaded with "
                "ctypes; 8 scenarios/44 steps covering nominal release, approval expiry/denial, "
                "emergency stop, tamper/service reset, same-cell rearm, wrong-cell loss and stale "
                "approval age; identical fail-closed single placement gate; no target build or HIL."
            ),
            "artifact_index_manifest": (
                "Walks P0-P10 phase directories with whitelist extensions and exclusions, computes "
                "SHA-256 and size per file, per-phase digests and index digest; manifest records "
                "index hash, phase digests, referenced baselines and all-false release/claim flags."
            ),
            "boundary_scan": (
                "12 checks: 18 safety flags, advisory authority, single placement gate sole caller "
                "with 9 call sites and zero bridge direct energy calls, forbidden identifier scan "
                "in P11 and 40 firmware files, P6-P10 preservation, 28 NOT_EXECUTED physical cards, "
                "no certification/compliance/crypto/hardware-boot/operational claim, stdlib-only "
                "generator and bridge C only under bridge/ with no binaries, traceability honesty, "
                "SBOM/update honesty, bridge host-only pass and P0-P10 index/manifest integrity."
            ),
            "limitations": (
                "No target build, hardware secure boot, boot-time measurement, cryptographic "
                "validation, HIL, bench, environmental, EMC, drop, endurance, radio or field "
                "execution; no certification, compliance, production or operational release approval."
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
    trace_summary: dict[str, Any],
    sbom_summary: dict[str, Any],
    update_summary: dict[str, Any],
    bridge_summary: dict[str, Any],
    index_summary: dict[str, Any],
    manifest: dict[str, Any],
    manifest_sha: str,
    boundary: dict[str, Any],
) -> dict[str, Any]:
    checks_passed = sum(1 for check in boundary["checks"] if check["passes"])
    boundaries_passed = checks_passed == len(boundary["checks"])
    boundary_block: dict[str, Any] = {
        "path": "data/p11_boundary_scan.json",
        "passes": bool(boundary["passes"]),
        "release_authority": str(boundary["release_authority"]),
        "claim_status": str(boundary["claim_status"]),
        "single_placement_gate_callers": list(boundary["single_placement_gate_callers"]),
        "firmware_call_site_count": int(boundary["firmware_call_site_count"]),
        "bridge_direct_energy_calls": int(boundary["bridge_direct_energy_calls"]),
        "forbidden_identifier_hits": int(boundary["forbidden_identifier_hits"]),
        "firmware_files_scanned": int(boundary["firmware_files_scanned"]),
        "scanned_file_count": int(boundary["scanned_file_count"]),
        "checks_passed": checks_passed,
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
        "target_build_executed": False,
        "hardware_secure_boot_verified": False,
        "boot_time_measured": False,
        "crypto_validation": False,
        "physical_execution": "NOT_EXECUTED",
        "external_evidence": "NONE",
        "bench_or_field_evidence": "NONE",
        "traceability_requirements": int(trace_summary["requirements_total"]),
        "traceability_sys": int(trace_summary["sys_total"]),
        "traceability_swr": int(trace_summary["swr_total"]),
        "traceability_saf": int(trace_summary["saf_total"]),
        "traceability_p1_links_swr": int(trace_summary["p1_links_swr"]),
        "traceability_p1_links_saf": int(trace_summary["p1_links_saf"]),
        "traceability_p2_links_sys": int(trace_summary["p2_links_sys"]),
        "traceability_p2_links_swr": int(trace_summary["p2_links_swr"]),
        "traceability_p2_links_saf": int(trace_summary["p2_links_saf"]),
        "traceability_p2_requirements_linked": int(trace_summary["p2_requirements_linked"]),
        "traceability_host_mapped": int(trace_summary["host_card_mapped"]),
        "traceability_physical_only_gaps": int(trace_summary["physical_only_gaps"]),
        "traceability_unexplained_gaps": int(trace_summary["unexplained_gaps"]),
        "sbom_components": int(sbom_summary["component_count"]),
        "sbom_hashed_components": int(sbom_summary["hashed_components"]),
        "update_scenarios": int(update_summary["scenario_count"]),
        "update_verification_rows": int(update_summary["verification_rows"]),
        "update_accepted_rows": int(update_summary["accepted_rows"]),
        "update_rejected_rows": int(update_summary["rejected_rows"]),
        "update_passed_rows": int(update_summary["passed_rows"]),
        "bridge_scenarios": int(bridge_summary["scenario_count"]),
        "bridge_scenarios_passed": int(bridge_summary["passed"]),
        "bridge_total_steps": int(bridge_summary["total_steps"]),
        "physical_cards_not_executed": int(trace_summary["physical_cards_not_executed"]),
        "host_cards": int(trace_summary["host_cards"]),
        "artifact_index_entries": int(index_summary["entries"]),
        "artifact_index_total_bytes": int(index_summary["total_bytes"]),
        "boundary_checks": len(boundary["checks"]),
        "boundary_checks_passed": checks_passed,
        "boundary_pass": boundaries_passed,
        "forbidden_identifier_hits": int(boundary["forbidden_identifier_hits"]),
    }
    return {
        "schema_version": "1.0",
        "phase": "P11",
        "revision": str(params["revision"]),
        "baseline_date": str(params["baseline_date"]),
        "overall": OVERALL,
        "status": str(params["status"]),
        "disposition": str(params["disposition"]),
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "scope": dict(params["scope"]),
        "safety_flags": dict(params["safety"]),
        "input_hashes": dict(input_hashes),
        "summary": flat_summary,
        "traceability": trace_summary,
        "sbom": sbom_summary,
        "update_verification": update_summary,
        "sil_bridge": bridge_summary,
        "artifact_index": {
            "entries": int(index_summary["entries"]),
            "total_bytes": int(index_summary["total_bytes"]),
            "by_phase": index_summary["by_phase"],
            "by_extension": index_summary["by_extension"],
            "phase_digests": index_summary["phase_digests"],
            "index_digest_sha256": index_summary["index_digest_sha256"],
            "hash_algorithm": index_summary["hash_algorithm"],
            "phases": index_summary["phases"],
            "allowed_extensions": index_summary["allowed_extensions"],
            "excluded_path_parts": index_summary["excluded_path_parts"],
            "scope_note": index_summary["scope_note"],
        },
        "release_manifest": {
            "path": "13-assurance-hardening/release/p11_release_manifest.json",
            "sha256": manifest_sha,
            "entry_count": int(index_summary["entries"]),
            "total_bytes": int(index_summary["total_bytes"]),
            "overall": str(manifest["overall"]),
            "claim_status": str(manifest["claim_status"]),
            "release_authority": str(manifest["release_authority"]),
        },
        "boundary_scan": boundary_block,
        "flags": {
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
        },
    }


def _check_expected_counts(params: dict[str, Any], ctx: dict[str, Any]) -> None:
    expected = params["expected_counts"]
    trace_summary = ctx["trace_summary"]
    sbom_summary = ctx["sbom_summary"]
    update_summary = ctx["update_summary"]
    bridge_summary = ctx["bridge_summary"]
    index_summary = ctx["index_summary"]
    boundary = ctx["boundary"]
    actual = {
        "traceability_requirements": int(trace_summary["requirements_total"]),
        "traceability_sys": int(trace_summary["sys_total"]),
        "traceability_swr": int(trace_summary["swr_total"]),
        "traceability_saf": int(trace_summary["saf_total"]),
        "traceability_host_card_mapped": int(trace_summary["host_card_mapped"]),
        "traceability_physical_only_gaps": int(trace_summary["physical_only_gaps"]),
        "traceability_unexplained_gaps": int(trace_summary["unexplained_gaps"]),
        "traceability_p1_links_ok": int(trace_summary["p1_trace_parent_ok"]),
        "traceability_p2_linked": int(trace_summary["p2_requirements_linked"]),
        "sbom_components": int(sbom_summary["component_count"]),
        "update_scenarios": int(update_summary["scenario_count"]),
        "update_verification_rows": int(update_summary["verification_rows"]),
        "update_rejected_rows": int(update_summary["rejected_rows"]),
        "update_accepted_rows": int(update_summary["accepted_rows"]),
        "bridge_scenarios": int(bridge_summary["scenario_count"]),
        "bridge_scenarios_passed": int(bridge_summary["passed"]),
        "boundary_checks": len(boundary["checks"]),
        "artifact_index_entries": int(index_summary["entries"]),
    }
    if not boundary["passes"]:
        raise SystemExit("P11 boundary scan did not pass")
    for key, value in actual.items():
        if int(expected[key]) != value:
            raise SystemExit(
                f"expected count mismatch for {key}: got {value}, expected {expected[key]}"
            )


def main() -> int:
    params = _load_json(PARAMETERS_PATH)
    envelopes = _build_update_envelopes(params)
    trace_rows, trace_summary = _run_traceability(params)
    sbom_rows, sbom_summary = _run_sbom(params)
    update_rows, update_summary = _run_update_verification(params, envelopes)
    bridge_rows, bridge_bundle = _run_bridge(params)
    bridge_summary = bridge_bundle["summary"]
    bridge_results = bridge_bundle["results"]
    artifact_rows, index_summary = _build_artifact_index(params, PROJECT_ROOT)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    TRACE_DIR.mkdir(parents=True, exist_ok=True)
    SECURITY_DIR.mkdir(parents=True, exist_ok=True)
    BRIDGE_DIR.mkdir(parents=True, exist_ok=True)
    RELEASE_DIR.mkdir(parents=True, exist_ok=True)
    VERIFICATION_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)

    _write_csv(TRACEABILITY_PATH, trace_rows, TRACE_COLUMNS)
    _write_csv(SBOM_CSV_PATH, sbom_rows, SBOM_COLUMNS)
    _write_csv(UPDATE_VERIFICATION_PATH, update_rows, UPDATE_COLUMNS)
    _write_csv(BRIDGE_SUMMARY_PATH, bridge_rows, BRIDGE_SUMMARY_COLUMNS)
    _write_csv(ARTIFACT_INDEX_PATH, artifact_rows, ARTIFACT_COLUMNS)
    sbom_doc = {
        "schema_version": "1.0",
        "phase": "P11",
        "revision": str(params["revision"]),
        "baseline_date": str(params["baseline_date"]),
        "format": str(params["sbom"]["format"]),
        "status": str(params["sbom"]["status"]),
        "claim_status": CLAIM_STATUS,
        "supplier_qualified": False,
        "production_bom": False,
        "vulnerability_scan_executed": False,
        "license_audit_executed": False,
        "crypto_validation": False,
        "hardware_qualification_claimed": False,
        "component_count": int(sbom_summary["component_count"]),
        "by_category": sbom_summary["by_category"],
        "by_status": sbom_summary["by_status"],
        "components": sbom_rows,
        "notes": str(params["sbom"]["notes"]),
    }
    _write_json(SBOM_JSON_PATH, sbom_doc)
    envelope_doc = {
        "schema_version": "1.0",
        "phase": "P11",
        "revision": str(params["revision"]),
        "baseline_date": str(params["baseline_date"]),
        "format": str(params["update"]["format"]),
        "status": "REFERENCE_UPDATE_ENVELOPES_STANDIN_NOT_VALIDATED",
        "signature_reference": str(params["update"]["signature_reference"]),
        "crypto_validation": False,
        "hardware_secure_boot_verified": False,
        "boot_time_measured": False,
        "envelope_count": len(envelopes),
        "envelopes": envelopes,
        "notes": [
            "Envelope signatures are HMAC-SHA256 reference stand-ins derived from public test material; they are not deployed secrets and not validated cryptography.",
            "No target bootloader, hardware secure boot, boot-time measurement or secure update execution is claimed.",
        ],
    }
    _write_json(UPDATE_ENVELOPES_PATH, envelope_doc)
    _write_json(BRIDGE_RESULTS_PATH, bridge_results)

    _write_svg_traceability(PLOTS_DIR / "p11_traceability_coverage.svg", trace_rows, trace_summary)
    _write_svg_update(PLOTS_DIR / "p11_update_verification.svg", update_rows, update_summary)
    _write_svg_bridge(PLOTS_DIR / "p11_bridge_scenarios.svg", bridge_rows, bridge_summary)
    _write_svg_sbom(PLOTS_DIR / "p11_sbom_categories.svg", sbom_summary)

    manifest = _build_manifest(
        params,
        index_summary,
        {
            "traceability": trace_summary,
            "sbom": sbom_summary,
            "update": update_summary,
            "bridge": bridge_summary,
        },
        ARTIFACT_INDEX_PATH,
    )
    _write_json(MANIFEST_PATH, manifest)
    manifest_sha = _sha256(MANIFEST_PATH)

    base_ctx: dict[str, Any] = {
        "trace_rows": trace_rows,
        "trace_summary": trace_summary,
        "sbom_rows": sbom_rows,
        "sbom_summary": sbom_summary,
        "update_rows": update_rows,
        "update_summary": update_summary,
        "envelopes": envelopes,
        "bridge_rows": bridge_rows,
        "bridge_summary": bridge_summary,
        "bridge_results": bridge_results,
        "index_rows": artifact_rows,
        "index_summary": index_summary,
        "manifest": manifest,
        "manifest_sha": manifest_sha,
    }
    boundary_pre = _run_boundary(params, PROJECT_ROOT, P11_DIR, base_ctx)
    ctx: dict[str, Any] = dict(base_ctx)
    ctx["boundary"] = boundary_pre
    _write_traceability_report(TRACE_DIR / "p11_traceability_audit.md", params, ctx)
    _write_security_report(SECURITY_DIR / "p11_security_supply_chain_report.md", params, ctx)
    _write_bridge_report(BRIDGE_DIR / "p11_sil_bridge_report.md", params, ctx)
    _write_assurance_report(VERIFICATION_DIR / "p11_assurance_report.md", params, ctx)
    _write_summary(SUMMARY_PATH, params, ctx)

    input_hashes = _input_hashes()
    provisional_results = _assemble_results(
        params,
        input_hashes,
        trace_summary=trace_summary,
        sbom_summary=sbom_summary,
        update_summary=update_summary,
        bridge_summary=bridge_summary,
        index_summary=index_summary,
        manifest=manifest,
        manifest_sha=manifest_sha,
        boundary=boundary_pre,
    )
    _write_json(RESULTS_PATH, provisional_results)
    boundary = _run_boundary(params, PROJECT_ROOT, P11_DIR, base_ctx)
    if not boundary["passes"]:
        failed = [
            f"{check['check_id']} ({check['detail']})"
            for check in boundary["checks"]
            if not check["passes"]
        ]
        raise SystemExit("P11 boundary scan failed: " + "; ".join(failed))
    _write_json(BOUNDARY_PATH, boundary)
    results = _assemble_results(
        params,
        input_hashes,
        trace_summary=trace_summary,
        sbom_summary=sbom_summary,
        update_summary=update_summary,
        bridge_summary=bridge_summary,
        index_summary=index_summary,
        manifest=manifest,
        manifest_sha=manifest_sha,
        boundary=boundary,
    )
    _write_json(RESULTS_PATH, results)
    ctx["boundary"] = boundary
    _check_expected_counts(params, ctx)
    _write_provenance(params, input_hashes)

    checks_passed = sum(1 for check in boundary["checks"] if check["passes"])
    line = (
        f"P11 analysis: traceability={trace_summary['requirements_total']} "
        f"host_mapped={trace_summary['host_card_mapped']} "
        f"physical_only={trace_summary['physical_only_gaps']} "
        f"unexplained={trace_summary['unexplained_gaps']} "
        f"sbom={sbom_summary['component_count']} "
        f"update_rows={update_summary['verification_rows']} "
        f"rejected={update_summary['rejected_rows']} accepted={update_summary['accepted_rows']} "
        f"bridge={bridge_summary['passed']}/{bridge_summary['scenario_count']} "
        f"boundary_checks={checks_passed}/{len(boundary['checks'])} "
        f"hits={boundary['forbidden_identifier_hits']} overall={OVERALL}"
    )
    if line != SUMMARY_LINE:
        raise SystemExit(f"summary line mismatch:\nactual:   {line}\nexpected: {SUMMARY_LINE}")
    print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
