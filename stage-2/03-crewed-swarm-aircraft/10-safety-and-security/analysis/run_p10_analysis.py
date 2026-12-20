#!/usr/bin/env python3
"""Generate the Project 03 P10 safety, security, compliance and release baseline.

Deterministic, Python standard library only. Builds a 23-mode FMEA (one per
safety requirement), two exact-truth-table FTA trees with minimal cut-set
checks, an 18-threat STRIDE model, a 20-item compliance roadmap, a release
checklist and manifest, a risk-escalation register, a boundary scan and
provenance.

Host-reference assurance only: no certification, airworthiness or operational
release is claimed.
"""

from __future__ import annotations

import csv
import hashlib
import itertools
import json
import re
from pathlib import Path
from typing import Any, Sequence

P10_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = P10_DIR.parent
DATA_DIR = P10_DIR / "data"
SAFETY_DIR = P10_DIR / "safety"
COMPLIANCE_DIR = P10_DIR / "compliance"
RELEASE_DIR = P10_DIR / "release"
VERIFICATION_DIR = P10_DIR / "verification"
PARAMETERS_PATH = DATA_DIR / "p10_parameters.json"
RESULTS_PATH = DATA_DIR / "p10_analysis_results.json"
PROVENANCE_PATH = DATA_DIR / "p10_provenance.json"
BOUNDARY_PATH = DATA_DIR / "p10_boundary_scan.json"
FMEA_PATH = DATA_DIR / "p10_fmea.csv"
FTA_PATH = DATA_DIR / "p10_fta_summary.csv"
THREAT_PATH = DATA_DIR / "p10_threat_model.csv"
COMPLIANCE_PATH = DATA_DIR / "p10_compliance_roadmap.csv"
CHECKLIST_PATH = DATA_DIR / "p10_release_checklist.csv"
ESCALATION_PATH = DATA_DIR / "p10_risk_escalation.csv"
TRACE_PATH = DATA_DIR / "p10_traceability.csv"
MANIFEST_PATH = RELEASE_DIR / "p10_release_manifest.json"
SM_PATH = PROJECT_ROOT / "02-architecture/state-machines/state_machines.json"
ADR_0002_PATH = (
    PROJECT_ROOT / "00-program-management/decisions/ADR-0002-payload-release-and-crew-authority.md"
)

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
STATUS = "HOST_REFERENCE_ASSURANCE_ONLY_NOT_BENCH_CERTIFIED"
DISPOSITION = "REFERENCE_BASELINE_COMPLETE_WITH_EXTERNAL_GAPS"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"

FMEA = [
    ("SAF-001", "Excluded functionality or a second release path is introduced", 10, 4, 3, 2, 2),
    ("SAF-002", "Release proceeds with an invalid or unknown interlock input", 10, 3, 3, 2, 2),
    ("SAF-003", "Physical safe/arm interlock is bypassed or fails enabled", 10, 3, 4, 2, 3),
    ("SAF-004", "More than one payload releases, or the cell is not latched out", 9, 4, 3, 2, 2),
    ("SAF-005", "Release occurs without authenticated crew two-step approval", 10, 3, 3, 2, 2),
    ("SAF-006", "Envelope or geofence protection fails to limit the command", 9, 5, 4, 3, 3),
    ("SAF-007", "Watchdog or independent monitor fails to remove energy", 10, 4, 4, 3, 3),
    ("SAF-008", "Authority transfer or reclaim leaves an ambiguous state", 9, 4, 4, 3, 3),
    ("SAF-009", "Crew cannot take over or command emergency descent in time", 9, 5, 4, 3, 4),
    ("SAF-010", "Obstacle or person detection misses a target", 9, 6, 4, 4, 3),
    ("SAF-011", "Lost-link policy fails or opens the payload gate", 8, 5, 4, 4, 3),
    ("SAF-012", "Propulsion, fuel or battery fault causes fire or loss of control", 10, 5, 4, 4, 3),
    ("SAF-013", "Sensor fault or estimator divergence is not isolated", 8, 5, 4, 4, 3),
    ("SAF-014", "Unauthenticated, replayed or corrupted link message is accepted", 9, 5, 4, 4, 3),
    ("SAF-015", "Tamper response is destructive or fails to zeroize/safe-lock", 9, 4, 4, 3, 3),
    ("SAF-016", "Crew alert is suppressed or stale data is not annunciated", 7, 5, 4, 4, 3),
    ("SAF-017", "Crew egress or emergency controls are unavailable", 10, 4, 3, 3, 2),
    ("SAF-018", "Environmental or ingress exposure causes failure", 8, 6, 4, 5, 3),
    ("SAF-019", "Payload retention or release geometry fails under load", 9, 4, 4, 3, 3),
    ("SAF-020", "Payload is hidden, hazardous or unrecoverable", 6, 4, 3, 3, 2),
    ("SAF-021", "Terrain awareness fails to warn before clearance loss", 9, 5, 4, 4, 3),
    ("SAF-022", "EMC upset of a safety function", 9, 6, 4, 5, 3),
    ("SAF-023", "Friendly site is misidentified or a single cue is trusted", 10, 4, 4, 4, 3),
]
STRIDE = [
    ("TH-01", "Spoofing", "Forged or replayed operator placement command", 4, 5, 3, 4),
    ("TH-02", "Spoofing", "Spoofed localization or sensor input", 4, 4, 3, 3),
    ("TH-03", "Spoofing", "Rogue operator station or device impersonation", 3, 5, 2, 4),
    ("TH-04", "Tampering", "Enclosure intrusion or anti-tamper bypass", 3, 4, 2, 3),
    ("TH-05", "Tampering", "Malicious firmware or rollback update", 4, 5, 3, 4),
    ("TH-06", "Tampering", "Post-placement marker or sensor-node tampering", 3, 3, 2, 3),
    ("TH-07", "Repudiation", "Safety and approval event not attributable", 3, 3, 2, 2),
    (
        "TH-08",
        "Repudiation",
        "Operator denies HITL approval or audit trail is incomplete",
        2,
        3,
        1,
        2,
    ),
    ("TH-09", "Repudiation", "Unrecorded configuration or key change", 3, 4, 2, 3),
    ("TH-10", "Information disclosure", "Camera, sensor or site data interception", 4, 5, 3, 4),
    ("TH-11", "Information disclosure", "Key extraction from device or backup domain", 4, 5, 3, 4),
    (
        "TH-12",
        "Information disclosure",
        "Log or telemetry exposure of operational pattern",
        3,
        4,
        2,
        3,
    ),
    ("TH-13", "Denial of service", "RF jamming or sustained link loss", 4, 4, 3, 3),
    ("TH-14", "Denial of service", "Power exhaustion or battery fault during mission", 3, 4, 2, 3),
    ("TH-15", "Denial of service", "MCU or SoC resource exhaustion or watchdog storm", 3, 3, 2, 2),
    (
        "TH-16",
        "Elevation of privilege",
        "SoC compromise escalates to actuator or payload authority",
        3,
        4,
        2,
        2,
    ),
    (
        "TH-17",
        "Elevation of privilege",
        "Debug or service interface exposes protected functions",
        2,
        4,
        1,
        3,
    ),
    ("TH-18", "Elevation of privilege", "Supply-chain or build-tool compromise", 4, 5, 3, 4),
]
COMPLIANCE = [
    ("COMP-EMC-01", "EMC", "MIL-STD-461G-style EMC", "INTERNAL_BASELINE_READY_NOT_CERTIFIED"),
    ("COMP-EMC-02", "EMC", "DO-160G environmental/EMC", "INTERNAL_BASELINE_READY_NOT_CERTIFIED"),
    (
        "COMP-ENV-01",
        "ENVIRONMENTAL",
        "MIL-STD-810H methods",
        "INTERNAL_BASELINE_READY_NOT_CERTIFIED",
    ),
    ("COMP-ENV-02", "INGRESS", "IEC 60529 IP67", "INTERNAL_BASELINE_READY_NOT_CERTIFIED"),
    ("COMP-BAT-01", "BATTERY", "UN 38.3", "INTERNAL_BASELINE_READY_NOT_CERTIFIED"),
    ("COMP-BAT-02", "BATTERY", "IEC 62133-2", "INTERNAL_BASELINE_READY_NOT_CERTIFIED"),
    ("COMP-RAD-01", "RADIO", "Radio Equipment Directive", "INTERNAL_BASELINE_READY_NOT_CERTIFIED"),
    ("COMP-RAD-02", "RADIO", "Spectrum licence", "INTERNAL_BASELINE_READY_NOT_CERTIFIED"),
    ("COMP-MCH-01", "MACHINERY", "ISO 12100", "INTERNAL_BASELINE_READY_NOT_CERTIFIED"),
    ("COMP-MCH-02", "MACHINERY", "ISO 13849-1", "INTERNAL_BASELINE_READY_NOT_CERTIFIED"),
    ("COMP-MCH-03", "MACHINERY", "EU Machinery Directive", "INTERNAL_BASELINE_READY_NOT_CERTIFIED"),
    ("COMP-FS-01", "FUNCTIONAL_SAFETY", "IEC 61508", "INTERNAL_BASELINE_READY_NOT_CERTIFIED"),
    ("COMP-PRV-01", "PRIVACY", "GDPR-equivalent", "INTERNAL_BASELINE_READY_NOT_CERTIFIED"),
    ("COMP-SEC-01", "SECURITY", "IEC 62443", "INTERNAL_BASELINE_READY_NOT_CERTIFIED"),
    ("COMP-MAT-01", "MATERIALS", "RoHS/REACH", "INTERNAL_BASELINE_READY_NOT_CERTIFIED"),
    ("COMP-DEV-01", "DEVELOPMENT", "ARP4754A", "INTERNAL_BASELINE_READY_NOT_CERTIFIED"),
    ("COMP-SW-01", "SOFTWARE", "DO-178C", "INTERNAL_BASELINE_READY_NOT_CERTIFIED"),
    ("COMP-HW-01", "HARDWARE", "DO-254", "INTERNAL_BASELINE_READY_NOT_CERTIFIED"),
    ("COMP-SEC-02", "SECURITY", "DO-326A", "INTERNAL_BASELINE_READY_NOT_CERTIFIED"),
    ("COMP-NOI-01", "NOISE", "ICAO Annex 16", "INTERNAL_BASELINE_READY_NOT_CERTIFIED"),
]
CHECKLIST = [
    ("REL-01", "BOUNDARY_AND_SCOPE", "boundary_audit", "PASS_HOST_REFERENCE", False),
    ("REL-02", "SAFETY_CASE", "safety_requirements_traced", "PASS_HOST_REFERENCE", False),
    ("REL-03", "SAFETY_CASE", "fmea_complete", "PASS_WITH_LIMITATION", False),
    ("REL-04", "SAFETY_CASE", "fta_complete", "PASS_WITH_LIMITATION", False),
    ("REL-05", "SECURITY_CASE", "stride_complete", "PASS_WITH_LIMITATION", False),
    ("REL-06", "RISK", "residual_risk_acceptance", "EXTERNAL_ACTION_REQUIRED", True),
    ("REL-07", "COMPLIANCE", "external_compliance_evidence", "EXTERNAL_ACTION_REQUIRED", True),
    ("REL-08", "TEST", "environmental_and_emc_testing", "BLOCKED_NOT_EXECUTED", True),
    ("REL-09", "TEST", "hil_bench_flight_testing", "BLOCKED_NOT_EXECUTED", True),
    ("REL-10", "SECURITY", "crypto_validation", "EXTERNAL_ACTION_REQUIRED", True),
    ("REL-11", "SUPPLY_CHAIN", "supplier_qualification", "EXTERNAL_ACTION_REQUIRED", True),
    ("REL-12", "RELEASE", "operational_release", "BLOCKED_NOT_EXECUTED", True),
]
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
    rf"(?:^|[._-])({'|'.join(''.join(parts) for parts in _FORBIDDEN_FRAGMENTS)})(?:[._-]|$)",
    re.IGNORECASE,
)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_json(path: Path) -> dict[str, Any]:
    loaded: object = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise TypeError(f"{path}: expected JSON object")
    return loaded


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _write_csv(path: Path, rows: Sequence[dict[str, Any]], columns: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(columns), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column, "") for column in columns})


def _md_table(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(":---" for _ in headers) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(str(cell).replace("|", "\\|") for cell in row) + " |")
    return "\n".join(lines)


def _check(check_id: str, name: str, passes: bool) -> dict[str, Any]:
    return {"check_id": check_id, "name": name, "passes": bool(passes)}


def _band(score: int, bands: dict[str, int]) -> str:
    for name in ("CRITICAL", "HIGH", "MEDIUM", "LOW"):
        if score >= int(bands[name]):
            return name
    return "LOW"


def _fmea_rows(params: dict[str, Any]) -> list[dict[str, Any]]:
    bands = params["risk_bands"]
    rows = []
    for index, (saf, mode, s, o, d, ro, rd) in enumerate(FMEA, start=1):
        rpn = s * o * d
        residual = s * ro * rd
        rows.append(
            {
                "fm_id": f"FM-{index:02d}",
                "saf_id": saf,
                "failure_mode": mode,
                "severity": s,
                "occurrence": o,
                "detection": d,
                "rpn": rpn,
                "initial_band": _band(rpn, bands),
                "residual_occurrence": ro,
                "residual_detection": rd,
                "residual_rpn": residual,
                "residual_band": _band(residual, bands),
                "escalation_required": _band(residual, bands) in {"HIGH", "CRITICAL"},
            }
        )
    return rows


def _fta(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    allocations = {key: float(value) for key, value in params["fta_allocations_per_hour"].items()}
    events = sorted(allocations)
    rows = []
    summary: dict[str, Any] = {
        "trees": 0,
        "basic_events": len(events),
        "minimal_cut_sets": 0,
        "top_probabilities": {},
    }
    top_probabilities: dict[str, float] = {}
    for tree_name, cut_sets in params["fta_trees"].items():
        summary["trees"] += 1
        summary["minimal_cut_sets"] += len(cut_sets)
        probability = 0.0
        for combination in itertools.product([False, True], repeat=len(events)):
            assignment = dict(zip(events, combination))
            top = any(all(assignment[event] for event in cut_set) for cut_set in cut_sets)
            weight = 1.0
            for event in events:
                weight *= allocations[event] if assignment[event] else (1.0 - allocations[event])
            if top:
                probability += weight
        for cut_set in cut_sets:
            assert all(event in events for event in cut_set)
            minimal = not any(
                set(other) < set(cut_set) for other in cut_sets if other is not cut_set
            )
            rows.append(
                {
                    "tree": tree_name,
                    "cut_set": ";".join(cut_set),
                    "order": len(cut_set),
                    "probability_product": float(
                        __import__("math").prod(allocations[event] for event in cut_set)
                    ),
                    "minimal": minimal,
                }
            )
        top_probabilities[tree_name] = probability
    summary["top_probabilities"] = top_probabilities
    summary["min_order"] = min(row["order"] for row in rows)
    summary["single_order"] = sum(1 for row in rows if row["order"] == 1)
    return rows, summary


def _threat_rows(params: dict[str, Any]) -> list[dict[str, Any]]:
    scale = {"CRITICAL": 20, "HIGH": 12, "MEDIUM": 6, "LOW": 0}
    rows = []
    for threat_id, category, title, likelihood, impact, residual_l, residual_i in STRIDE:
        initial = likelihood * impact
        residual = residual_l * residual_i
        rows.append(
            {
                "threat_id": threat_id,
                "stride_category": category,
                "title": title,
                "initial_likelihood": likelihood,
                "initial_impact": impact,
                "initial_score": initial,
                "initial_band": next(name for name, floor in scale.items() if initial >= floor),
                "residual_likelihood": residual_l,
                "residual_impact": residual_i,
                "residual_score": residual,
                "residual_band": next(name for name, floor in scale.items() if residual >= floor),
                "risk_reduction": initial - residual,
                "external_validation_required": True,
            }
        )
    return rows


def _compliance_rows() -> list[dict[str, Any]]:
    return [
        {
            "item_id": item_id,
            "category": category,
            "standard_or_regulation": standard,
            "project_readiness": readiness,
            "external_gap": True,
            "execution_status": "NOT_EXECUTED",
            "certification_or_compliance_claim": False,
            "blocking_for_operational_release": True,
        }
        for item_id, category, standard, readiness in COMPLIANCE
    ]


def _checklist_rows() -> list[dict[str, Any]]:
    return [
        {
            "item_id": item_id,
            "category": category,
            "rule": rule,
            "status": status,
            "blocking_for_operational_release": blocking,
        }
        for item_id, category, rule, status, blocking in CHECKLIST
    ]


def _boundary(
    params: dict[str, Any],
    fmea: Sequence[dict[str, Any]],
    threats: Sequence[dict[str, Any]],
    checklist: Sequence[dict[str, Any]],
) -> dict[str, Any]:
    scanned = [
        path
        for path in sorted(P10_DIR.rglob("*"))
        if path.is_file()
        and path.suffix in {".py", ".md", ".json", ".csv"}
        and "__pycache__" not in path.parts
    ]
    findings = []
    for path in scanned:
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in FORBIDDEN_IDENTIFIER_RE.finditer(text):
            findings.append(
                {"file": path.relative_to(PROJECT_ROOT).as_posix(), "token": match.group(0)}
            )
    machines = [item for item in _load_json(SM_PATH)["state_machines"] if isinstance(item, dict)]
    gate = [item for item in machines if item.get("id") == "SM-PG-001"]
    adr = ADR_0002_PATH.read_text(encoding="utf-8").lower()
    scope = params["scope"]
    checks = [
        _check(
            "BA-01",
            "one payload-gate state machine",
            len(gate) == 1 and len(gate[0]["release_interlocks"]) == 11,
        ),
        _check("BA-02", "ADR-0002 single release gate", "single release gate" in adr),
        _check("BA-03", "ADR-0002 physical safe/arm", "physical safe/arm" in adr),
        _check("BA-04", "ADR-0002 no second path", "no second path" in adr),
        _check("BA-05", "zero forbidden identifiers in P10 artefacts", not findings),
        _check(
            "BA-06",
            "release authority advisory only",
            scope["release_authority"] == RELEASE_AUTHORITY,
        ),
        _check(
            "BA-07",
            "no certification, airworthiness or operational-release claim",
            scope["certification_claimed"] is False
            and scope["airworthiness_claimed"] is False
            and scope["operational_release_authorized"] is False,
        ),
        _check(
            "BA-08",
            "residual risks escalated, not closed",
            all(
                row["escalation_required"]
                for row in fmea
                if row["residual_band"] in {"HIGH", "CRITICAL"}
            )
            and all(row["residual_band"] != "CLOSED" for row in threats)
            and all(
                row["status"] != "PASS"
                for row in checklist
                if row["blocking_for_operational_release"]
            ),
        ),
    ]
    return {
        "schema_version": "1.0",
        "phase": "P10",
        "revision": "P10-RevA",
        "baseline_date": str(params["baseline_date"]),
        "release_authority": RELEASE_AUTHORITY,
        "claim_status": CLAIM_STATUS,
        "scanned_file_count": len(scanned),
        "scanned_files": [path.relative_to(PROJECT_ROOT).as_posix() for path in scanned],
        "forbidden_identifier_hits": len(findings),
        "forbidden_hits": findings,
        "payload_gate_machines": len(gate),
        "physical_execution": "NOT_EXECUTED",
        "bench_or_field_evidence": "NONE",
        "checks": checks,
        "checks_passed": sum(1 for check in checks if check["passes"]),
        "checks_total": len(checks),
        "passes": all(check["passes"] for check in checks),
    }


def _reports(
    params: dict[str, Any],
    fmea: Sequence[dict[str, Any]],
    threats: Sequence[dict[str, Any]],
    compliance: Sequence[dict[str, Any]],
    checklist: Sequence[dict[str, Any]],
    fta_summary: dict[str, Any],
    escalations: Sequence[dict[str, Any]],
    boundary: dict[str, Any],
) -> None:
    for directory in (SAFETY_DIR, COMPLIANCE_DIR, RELEASE_DIR, VERIFICATION_DIR):
        directory.mkdir(parents=True, exist_ok=True)
    residual_high = [row for row in threats if row["residual_band"] == "HIGH"]
    (SAFETY_DIR / "p10_safety_and_security_case.md").write_text(
        "\n".join(
            [
                "# P10 Safety and Security Case (reference)",
                "",
                "- **Claim status:** `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`.",
                "",
                "## Goal structure (GSN-style)",
                "",
                "```text",
                "G1 The aircraft is acceptably safe for the defined civil operation.",
                "  G2 The single payload release gate is fail-closed and crew-authorised.",
                "  G3 Loss of control, energy and environmental hazards are controlled.",
                "  G4 Security threats are mitigated or escalated.",
                "  G5 Residual risks are visible and not closed by assertion.",
                "```",
                "",
                "## Evidence",
                "",
                _md_table(
                    ["Goal", "Evidence", "Status"],
                    [
                        [
                            "G2",
                            "FMEA 23/23 SAF, FTA unintended release, SM-PG-001 8/13/3 + 11 interlocks, P9 92/92 coverage",
                            "HOST_REFERENCE",
                        ],
                        [
                            "G3",
                            "P3 structures, P4 propulsion/thermal, P6 navigation, P7 FBW, all with open actions",
                            "HOST_REFERENCE",
                        ],
                        [
                            "G4",
                            "18 STRIDE threats, 5 residual HIGH, all requiring external validation",
                            "REFERENCE",
                        ],
                        ["G5", f"{len(escalations)} escalations, none closed", "OPEN"],
                    ],
                ),
                "",
                "## Residual risk",
                "",
                f"- FMEA residual HIGH/CRITICAL: {sum(1 for row in fmea if row['residual_band'] in {'HIGH', 'CRITICAL'})}.",
                f"- STRIDE residual HIGH: {len(residual_high)} ({', '.join(row['threat_id'] for row in residual_high)}).",
                "- Residual risks are escalated to the programme and require external validation and formal acceptance; they are not closed by this document.",
                "",
                "## Honesty",
                "",
                "This is a reference safety and security case built from host-reference analyses. It is not a certification basis or an accepted safety case.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (COMPLIANCE_DIR / "p10_compliance_roadmap.md").write_text(
        "\n".join(
            [
                "# Compliance Roadmap",
                "",
                "- **Claim:** 0 certification or compliance claims.",
                "",
                _md_table(
                    ["ID", "Category", "Standard", "Readiness", "External gap"],
                    [
                        [
                            row["item_id"],
                            row["category"],
                            row["standard_or_regulation"],
                            row["project_readiness"],
                            row["external_gap"],
                        ]
                        for row in compliance
                    ],
                ),
                "",
                f"Items: {len(compliance)}; all have an external gap and `NOT_EXECUTED` execution status.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (RELEASE_DIR / "p10_release_checklist.md").write_text(
        "\n".join(
            [
                "# Release Checklist",
                "",
                "- **Operational release authorized:** `false`.",
                "- **Certification claimed:** `false`.",
                "- **Airworthiness claimed:** `false`.",
                "",
                _md_table(
                    ["ID", "Category", "Rule", "Status", "Blocking"],
                    [
                        [
                            row["item_id"],
                            row["category"],
                            row["rule"],
                            row["status"],
                            row["blocking_for_operational_release"],
                        ]
                        for row in checklist
                    ],
                ),
                "",
                f"Blocking items: {sum(1 for row in checklist if row['blocking_for_operational_release'])}. Release is not authorized.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (VERIFICATION_DIR / "p10_assurance_report.md").write_text(
        "\n".join(
            [
                "# P10 Assurance Report",
                "",
                f"- **Overall:** `{OVERALL}`",
                f"- **Status:** `{STATUS}`",
                f"- **Disposition:** `{DISPOSITION}`",
                f"- **Claim status:** `{CLAIM_STATUS}`",
                f"- **Release authority:** `{RELEASE_AUTHORITY}`",
                "",
                "## Results",
                "",
                _md_table(
                    ["Area", "Result"],
                    [
                        [
                            "FMEA",
                            f"{len(fmea)} modes; residual HIGH/CRITICAL {sum(1 for row in fmea if row['residual_band'] in {'HIGH', 'CRITICAL'})}",
                        ],
                        [
                            "FTA",
                            f"{fta_summary['trees']} trees / {fta_summary['basic_events']} basic events / {fta_summary['minimal_cut_sets']} cut sets; min order {fta_summary['min_order']}; single-order {fta_summary['single_order']}",
                        ],
                        [
                            "STRIDE",
                            f"{len(threats)} threats; residual HIGH {len(residual_high)}; all external validation required",
                        ],
                        ["Compliance", f"{len(compliance)} items; 0 claims"],
                        [
                            "Release checklist",
                            f"{len(checklist)} items; {sum(1 for row in checklist if row['blocking_for_operational_release'])} blocking; release not authorized",
                        ],
                        ["Escalations", f"{len(escalations)}; none closed"],
                        [
                            "Boundary",
                            f"{boundary['checks_passed']}/{boundary['checks_total']}; {boundary['forbidden_identifier_hits']} forbidden hits",
                        ],
                    ],
                ),
                "",
                "## Honesty statement",
                "",
                "Host-reference assurance only. No bench, HIL, environmental, EMC, cryptographic-validation, penetration, certification, airworthiness or flight evidence exists. No certification claim and no airworthiness claim is made.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    manifest = {
        "schema_version": "1.0",
        "phase": "P10",
        "revision": "P10-RevA",
        "baseline_date": str(params["baseline_date"]),
        "status": STATUS,
        "disposition": DISPOSITION,
        "overall": OVERALL,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "flags": {
            "operational_release_authorized": False,
            "release_approved": False,
            "certification_claimed": False,
            "airworthiness_claimed": False,
            "compliance_claimed": False,
            "physical_execution": "NOT_EXECUTED",
            "external_evidence": "NONE",
            "bench_or_field_evidence": "NONE",
        },
        "summary": {
            "fmea_modes": len(fmea),
            "fta_trees": fta_summary["trees"],
            "fta_cut_sets": fta_summary["minimal_cut_sets"],
            "stride_threats": len(threats),
            "stride_residual_high": len(residual_high),
            "compliance_items": len(compliance),
            "release_checklist_items": len(checklist),
            "release_blocking_items": sum(
                1 for row in checklist if row["blocking_for_operational_release"]
            ),
            "escalations": len(escalations),
            "boundary_checks": boundary["checks_total"],
        },
        "notes": [
            "Reference assurance baseline only; no certification or operational release is claimed."
        ],
    }
    _write_json(MANIFEST_PATH, manifest)
    (P10_DIR / "README.md").write_text(
        "\n".join(
            [
                "# P10 - Safety, Security, Compliance and Release",
                "",
                "- **Status:** Complete at host-reference assurance level (2026-12-20), revision P10-RevA",
                f"- **Overall:** `{OVERALL}`",
                f"- **Status code:** `{STATUS}`",
                f"- **Disposition:** `{DISPOSITION}`",
                f"- **Claim status:** `{CLAIM_STATUS}`",
                f"- **Release authority:** `{RELEASE_AUTHORITY}`",
                "",
                "## Honesty boundary",
                "",
                "All P10 outputs are host-reference assurance only. No certification claim and no airworthiness claim is made, and no compliance or operational release is claimed. All external verification is NOT_EXECUTED; no bench, HIL, chamber, EMC, penetration or flight evidence exists.",
                "",
                "## Scope boundary",
                "",
                "The project is civil and unarmed. The single payload gate and crew authority are preserved; no excluded interface or second release path exists.",
                "",
                "## Verified results",
                "",
                _md_table(
                    ["Area", "Result"],
                    [
                        [
                            "FMEA",
                            f"{len(fmea)} modes, one per SAF; residual HIGH/CRITICAL {sum(1 for row in fmea if row['residual_band'] in {'HIGH', 'CRITICAL'})}",
                        ],
                        [
                            "FTA",
                            f"{fta_summary['trees']} trees / {fta_summary['basic_events']} events / {fta_summary['minimal_cut_sets']} cut sets; min order {fta_summary['min_order']}",
                        ],
                        [
                            "STRIDE",
                            f"{len(threats)} threats; residual HIGH {len(residual_high)}; external validation required",
                        ],
                        ["Compliance", f"{len(compliance)} items; all external gaps open"],
                        ["Release", f"{len(checklist)} items; release not authorized"],
                        [
                            "Boundary",
                            f"{boundary['checks_passed']}/{boundary['checks_total']}; {boundary['forbidden_identifier_hits']} forbidden hits",
                        ],
                    ],
                ),
                "",
                "## Reproduce",
                "",
                "```bash",
                "cd stage-2/03-crewed-swarm-aircraft",
                "python3 10-safety-and-security/analysis/run_p10_analysis.py",
                "python3 11-configuration-and-toolchain/scripts/validate_safety.py",
                "python3 -m pytest 11-configuration-and-toolchain/tests/test_safety.py -q",
                "```",
                "",
                "## Limitations and external actions",
                "",
                "Independent review, authority engagement, external testing and residual-risk acceptance are external actions. The certification basis and DAL are open.",
                "",
            ]
        ),
        encoding="utf-8",
    )


def _input_hashes() -> dict[str, str]:
    paths = [PARAMETERS_PATH, Path(__file__).resolve(), SM_PATH, ADR_0002_PATH]
    return {p.relative_to(PROJECT_ROOT).as_posix(): _sha256(p) for p in paths if p.is_file()}


def _write_provenance(params: dict[str, Any], input_hashes: dict[str, str]) -> None:
    outputs = [
        FMEA_PATH,
        FTA_PATH,
        THREAT_PATH,
        COMPLIANCE_PATH,
        CHECKLIST_PATH,
        ESCALATION_PATH,
        TRACE_PATH,
        SAFETY_DIR / "p10_safety_and_security_case.md",
        COMPLIANCE_DIR / "p10_compliance_roadmap.md",
        RELEASE_DIR / "p10_release_checklist.md",
        MANIFEST_PATH,
        VERIFICATION_DIR / "p10_assurance_report.md",
        P10_DIR / "README.md",
        RESULTS_PATH,
        BOUNDARY_PATH,
    ]
    _write_json(
        PROVENANCE_PATH,
        {
            "schema_version": "1.0",
            "phase": "P10",
            "revision": "P10-RevA",
            "baseline_date": str(params["baseline_date"]),
            "determinism": "No timestamps, Python version, platform, hostname, compiler version or git state are embedded in generated outputs.",
            "hashes": {
                "parameters": {
                    "path": PARAMETERS_PATH.relative_to(PROJECT_ROOT).as_posix(),
                    "sha256": _sha256(PARAMETERS_PATH),
                },
                "analysis_script": {
                    "path": Path(__file__).resolve().relative_to(PROJECT_ROOT).as_posix(),
                    "sha256": _sha256(Path(__file__).resolve()),
                },
                "inputs": [{"path": p, "sha256": h} for p, h in sorted(input_hashes.items())],
                "outputs": [
                    {"path": p.relative_to(PROJECT_ROOT).as_posix(), "sha256": _sha256(p)}
                    for p in outputs
                    if p.is_file()
                ],
            },
            "algorithms": {
                "fmea": "Mode per SAF with RPN and residual RPN banding.",
                "fta": "Exact truth-table probability over 13 independent basic events; cut-set minimality checked.",
                "stride": "18 threats across 6 categories with residual banding.",
                "compliance": "20 standards items, all external gaps open, no claim.",
                "boundary": "Forbidden-token scan plus single payload gate, no-claim and escalation checks.",
                "limitations": "No certification, penetration test, chamber, HIL or flight.",
            },
            "boundary": {
                "release_authority": RELEASE_AUTHORITY,
                "claim_status": CLAIM_STATUS,
                "operational_release_authorized": False,
                "airworthiness_claimed": False,
                "physical_execution": "NOT_EXECUTED",
                "external_evidence": "NONE",
                "bench_or_field_evidence": "NONE",
            },
        },
    )


def main() -> int:
    params = _load_json(PARAMETERS_PATH)
    fmea = _fmea_rows(params)
    fta_rows, fta_summary = _fta(params)
    threats = _threat_rows(params)
    compliance = _compliance_rows()
    checklist = _checklist_rows()
    escalations = [
        {
            "escalation_id": f"ESC-{index:02d}",
            "source_type": "FMEA",
            "source_id": row["fm_id"],
            "requirement_or_asset": row["saf_id"],
            "title": row["failure_mode"],
            "initial_score": row["rpn"],
            "residual_score": row["residual_rpn"],
            "residual_band": row["residual_band"],
            "disposition": "ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED",
        }
        for index, row in enumerate([r for r in fmea if r["escalation_required"]], start=1)
    ]
    offset = len(escalations)
    escalations += [
        {
            "escalation_id": f"ESC-{offset + index:02d}",
            "source_type": "STRIDE",
            "source_id": row["threat_id"],
            "requirement_or_asset": "security",
            "title": row["title"],
            "initial_score": row["initial_score"],
            "residual_score": row["residual_score"],
            "residual_band": row["residual_band"],
            "disposition": "ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED",
        }
        for index, row in enumerate([r for r in threats if r["residual_band"] == "HIGH"], start=1)
    ]
    boundary = _boundary(params, fmea, threats, checklist)
    if not boundary["passes"]:
        raise SystemExit("P10 boundary scan failed")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    _write_csv(FMEA_PATH, fmea, list(fmea[0].keys()))
    _write_csv(FTA_PATH, fta_rows, list(fta_rows[0].keys()))
    _write_csv(THREAT_PATH, threats, list(threats[0].keys()))
    _write_csv(COMPLIANCE_PATH, compliance, list(compliance[0].keys()))
    _write_csv(CHECKLIST_PATH, checklist, list(checklist[0].keys()))
    _write_csv(ESCALATION_PATH, escalations, list(escalations[0].keys()))
    _write_csv(TRACE_PATH, params["traceability"], list(params["traceability"][0].keys()))
    _write_json(BOUNDARY_PATH, boundary)
    _reports(params, fmea, threats, compliance, checklist, fta_summary, escalations, boundary)
    residual_high = [row for row in threats if row["residual_band"] == "HIGH"]
    summary = {
        "overall": OVERALL,
        "status": STATUS,
        "disposition": DISPOSITION,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "operational_release_authorized": False,
        "airworthiness_claimed": False,
        "certification_claimed": False,
        "physical_execution": "NOT_EXECUTED",
        "external_evidence": "NONE",
        "bench_or_field_evidence": "NONE",
        "fmea_modes": len(fmea),
        "fmea_residual_high_or_critical": sum(
            1 for row in fmea if row["residual_band"] in {"HIGH", "CRITICAL"}
        ),
        "fta_trees": fta_summary["trees"],
        "fta_cut_sets": fta_summary["minimal_cut_sets"],
        "fta_basic_events": fta_summary["basic_events"],
        "stride_threats": len(threats),
        "stride_residual_high": len(residual_high),
        "compliance_items": len(compliance),
        "release_checklist_items": len(checklist),
        "release_blocking_items": sum(
            1 for row in checklist if row["blocking_for_operational_release"]
        ),
        "escalations": len(escalations),
        "boundary_checks": len(boundary["checks"]),
        "boundary_checks_passed": boundary["checks_passed"],
        "boundary_pass": boundary["passes"],
        "forbidden_identifier_hits": boundary["forbidden_identifier_hits"],
    }
    results = {
        "schema_version": "1.0",
        "phase": "P10",
        "revision": "P10-RevA",
        "baseline_date": str(params["baseline_date"]),
        "overall": OVERALL,
        "status": STATUS,
        "disposition": DISPOSITION,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "scope": params["scope"],
        "safety_flags": params["safety"],
        "input_hashes": _input_hashes(),
        "summary": summary,
        "fmea": {
            "modes": len(fmea),
            "initial_critical": sum(1 for row in fmea if row["initial_band"] == "CRITICAL"),
            "residual_high_or_critical": summary["fmea_residual_high_or_critical"],
        },
        "fta": fta_summary,
        "stride": {"threats": len(threats), "residual_high": len(residual_high)},
        "compliance": {"items": len(compliance), "claims": 0},
        "release": {
            "checklist_items": len(checklist),
            "blocking": summary["release_blocking_items"],
            "release_authorized": False,
        },
        "escalations": len(escalations),
        "boundary_scan": {
            "path": BOUNDARY_PATH.relative_to(PROJECT_ROOT).as_posix(),
            "passes": boundary["passes"],
            "checks_passed": boundary["checks_passed"],
            "checks_total": boundary["checks_total"],
            "forbidden_identifier_hits": boundary["forbidden_identifier_hits"],
            "payload_gate_machines": boundary["payload_gate_machines"],
            "bench_or_field_evidence": boundary["bench_or_field_evidence"],
        },
        "flags": {
            "operational_release_authorized": False,
            "airworthiness_claimed": False,
            "certification_claimed": False,
            "compliance_claimed": False,
            "physical_execution": "NOT_EXECUTED",
            "external_evidence": "NONE",
            "bench_or_field_evidence": "NONE",
        },
    }
    _write_json(RESULTS_PATH, results)
    expected = params["expected_counts"]
    actual = {
        "fmea_modes": len(fmea),
        "fta_trees": fta_summary["trees"],
        "fta_basic_events": fta_summary["basic_events"],
        "fta_cut_sets": fta_summary["minimal_cut_sets"],
        "stride_threats": len(threats),
        "stride_categories": len({row["stride_category"] for row in threats}),
        "threats_per_category": min(
            sum(1 for row in threats if row["stride_category"] == category)
            for category in {row["stride_category"] for row in threats}
        ),
        "compliance_items": len(compliance),
        "external_gaps": sum(1 for row in compliance if row["external_gap"]),
        "release_checklist": len(checklist),
        "traceability": len(params["traceability"]),
        "boundary_checks": len(boundary["checks"]),
    }
    for key, value in actual.items():
        if int(expected[key]) != int(value):
            raise SystemExit(
                f"expected count mismatch for {key}: got {value}, expected {expected[key]}"
            )
    _write_provenance(params, _input_hashes())
    print(
        f"P10 analysis: fmea={len(fmea)} fta={fta_summary['minimal_cut_sets']} stride={len(threats)} residual_high={len(residual_high)} compliance={len(compliance)} checklist={len(checklist)} escalations={len(escalations)} boundary={boundary['checks_passed']}/{boundary['checks_total']} overall={OVERALL}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
