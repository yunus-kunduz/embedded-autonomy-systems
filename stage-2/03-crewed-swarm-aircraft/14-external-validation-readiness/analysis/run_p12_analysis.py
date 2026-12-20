#!/usr/bin/env python3
"""Generate the Project 03 P12 external-validation readiness package.

Deterministic, Python standard library only. Plans - and never executes - the
external work left after P11: one campaign dossier per P9 physical card, a
toolchain/qualification plan, a security remediation roadmap, a regulatory/
partner/insurance tracker and fail-closed readiness gates.

No HIL, bench, chamber, EMC, wind tunnel, flight, cryptographic-validation or
certification evidence is claimed.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Any, Sequence

P12_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = P12_DIR.parent
DATA_DIR = P12_DIR / "data"
VERIFICATION_DIR = P12_DIR / "verification"
READINESS_DIR = P12_DIR / "readiness"
PARAMETERS_PATH = DATA_DIR / "p12_parameters.json"
RESULTS_PATH = DATA_DIR / "p12_analysis_results.json"
PROVENANCE_PATH = DATA_DIR / "p12_provenance.json"
BOUNDARY_PATH = DATA_DIR / "p12_boundary_scan.json"
CAMPAIGN_PATH = DATA_DIR / "p12_campaign_plan.csv"
TOOLCHAIN_PATH = DATA_DIR / "p12_toolchain_plan.csv"
SECURITY_PATH = DATA_DIR / "p12_security_roadmap.csv"
REGULATORY_PATH = DATA_DIR / "p12_regulatory_actions.csv"
GATES_PATH = DATA_DIR / "p12_readiness_gates.csv"
EVALUATION_PATH = DATA_DIR / "p12_readiness_evaluation.json"
P9_CARDS_PATH = PROJECT_ROOT / "09-verification-and-validation/data/p9_test_cards.csv"
P10_THREATS_PATH = PROJECT_ROOT / "10-safety-and-security/data/p10_threat_model.csv"
P10_COMPLIANCE_PATH = PROJECT_ROOT / "10-safety-and-security/data/p10_compliance_roadmap.csv"
SM_PATH = PROJECT_ROOT / "02-architecture/state-machines/state_machines.json"
ADR_0002_PATH = (
    PROJECT_ROOT / "00-program-management/decisions/ADR-0002-payload-release-and-crew-authority.md"
)

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
STATUS = "HOST_REFERENCE_PLANNING_ONLY_NOT_EXECUTED"
DISPOSITION = "EXTERNAL_VALIDATION_READINESS_PACKAGE_COMPLETE_EXECUTION_BLOCKED"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"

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


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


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


def _split(value: str) -> list[str]:
    return [token.strip() for token in value.split(";") if token.strip()]


def _campaigns(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cards = [row for row in _read_csv(P9_CARDS_PATH) if row["status"] == "NOT_EXECUTED"]
    templates = params["category_templates"]
    gap_categories = params["category_gap_categories"]
    risk_ids = params["category_risk_ids"]
    gaps = _read_csv(P10_COMPLIANCE_PATH)
    rows = []
    for card in cards:
        category = card["category"]
        template = templates[category]
        linked_gaps = [
            gap["item_id"] for gap in gaps if gap["category"] in gap_categories[category]
        ]
        rows.append(
            {
                "campaign_id": f"P12-{card['card_id']}",
                "card_id": card["card_id"],
                "category": category,
                "title": card["title"],
                "requirement_ids": card["requirement_ids"],
                "status": "PLANNED_NOT_EXECUTED",
                "readiness": "EXECUTION_BLOCKED_EXTERNAL",
                "objective": f"Execute the P9 procedure for {card['card_id']} and record objective evidence.",
                "local_evidence": f"09-verification-and-validation/procedures/p9_physical_test_procedures.md ({card['card_id']}); 12-results-and-evidence/p11/p11_assurance_summary.md",
                "facility": template["facility"],
                "article": template["article"],
                "instrumentation": template["instrumentation"],
                "personnel": template["personnel"],
                "approvals": template["approvals"],
                "data_package": "Raw data, configuration hash, executed procedure, deviations, signed report and updated requirement closure.",
                "entry_criteria": card["preconditions"],
                "exit_criteria": card["pass_criteria"],
                "abort_criteria": card["abort_criteria"],
                "dependencies": f"Toolchain/laboratory for {category}; P9 procedure; insurance and approvals.",
                "risk_ids": "; ".join(risk_ids[category]),
                "linked_gap_ids": "; ".join(sorted(linked_gaps)),
                "execution_claim": False,
            }
        )
    summary = {
        "campaigns": len(rows),
        "executed": 0,
        "execution_claims": 0,
        "by_category": {
            category: sum(1 for row in rows if row["category"] == category)
            for category in sorted({row["category"] for row in rows})
        },
        "approvals_present": sum(1 for row in rows if row["approvals"]),
        "gap_ids": sorted({gap for row in rows for gap in _split(row["linked_gap_ids"])}),
        "risk_ids": sorted({risk for row in rows for risk in _split(row["risk_ids"])}),
    }
    return rows, summary


def _toolchain(params: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {
            "item_id": item["item_id"],
            "area": item["area"],
            "current_state": item["current_state"],
            "target_requirement": item["target_requirement"],
            "dependent_gap_categories": "; ".join(item["dependent_gap_categories"]),
            "status": "PLANNED_EXTERNAL_NOT_EXECUTED",
            "execution_claim": False,
        }
        for item in params["toolchain_items"]
    ]


def _security(
    params: dict[str, Any], threats: Sequence[dict[str, str]]
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    known = {row["threat_id"] for row in threats}
    high = {row["threat_id"] for row in threats if row["residual_band"] == "HIGH"}
    rows = [
        {
            "action_id": action["action_id"],
            "threat_ids": "; ".join(action["threat_ids"]),
            "area": action["area"],
            "priority": action["priority"],
            "status": "PLANNED_EXTERNAL_NOT_IMPLEMENTED",
            "execution_claim": False,
        }
        for action in params["security_actions"]
    ]
    covered = {threat for row in rows for threat in _split(row["threat_ids"])}
    summary = {
        "actions": len(rows),
        "implemented": 0,
        "covered_threats": len(covered),
        "all_threats_covered": covered == known,
        "residual_high": sorted(high),
        "residual_high_covered": high <= covered,
        "external_validation_threats": len(known),
    }
    return rows, summary


def _regulatory(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows = []
    covered = []
    for action in params["regulatory_actions"]:
        item_ids = [str(item) for item in action["compliance_item_ids"]]
        covered.extend(item_ids)
        rows.append(
            {
                "action_id": action["action_id"],
                "action_type": action["action_type"],
                "category": action["category"],
                "area": action["area"],
                "owner": action["owner"],
                "compliance_item_ids": "; ".join(item_ids),
                "prerequisites": "Facility/authority/partner engagement, test article, insurance and trained personnel.",
                "acceptance_evidence": "Executed test or assessment report with findings dispositioned and authority acceptance where applicable.",
                "status": "PLANNED_EXTERNAL_ACTION",
                "execution_claim": False,
            }
        )
    compliance_items = {row["item_id"] for row in _read_csv(P10_COMPLIANCE_PATH)}
    duplicates = sorted({item for item in covered if covered.count(item) > 1})
    summary = {
        "actions": len(rows),
        "gap_domain_actions": sum(1 for row in rows if row["action_type"] == "COMPLIANCE_ITEMS"),
        "programme_actions": sum(1 for row in rows if row["action_type"] == "PROGRAMME_ACTION"),
        "compliance_items_covered": len(set(covered)),
        "all_items_covered_once": set(covered) == compliance_items and not duplicates,
        "uncovered": sorted(compliance_items - set(covered)),
        "duplicates": duplicates,
        "completed": 0,
        "action_ids": [row["action_id"] for row in rows],
    }
    return rows, summary


def _gates(
    params: dict[str, Any],
    campaign: dict[str, Any],
    toolchain: Sequence[dict[str, Any]],
    security: dict[str, Any],
    regulatory: dict[str, Any],
    boundary: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    planning = "PLANNING_COMPLETE_EXECUTION_BLOCKED"
    rows = [
        {
            "gate_id": "P12-G1",
            "gate": "External campaign dossier",
            "required": "All 22 P9 physical cards covered once with facility, article, instrumentation, personnel, approvals, data and pass/abort criteria.",
            "current": f"{campaign['campaigns']}/22 planned; 0 executed.",
            "status": planning,
            "evidence": "p12_campaign_plan.csv",
            "blocking_reason": "Hardware, laboratories, trained crew, insurance and approvals are external.",
        },
        {
            "gate_id": "P12-G2",
            "gate": "Toolchain and qualification plan",
            "required": "CAD/FEA/EDA, ARM target, HIL, wind tunnel, environmental/EMC/battery labs, crypto/pen test and human factors/independent review covered.",
            "current": f"{len(toolchain)}/8 items planned; 0 executed.",
            "status": planning,
            "evidence": "p12_toolchain_plan.csv",
            "blocking_reason": "Licensed tools and accredited facilities are external.",
        },
        {
            "gate_id": "P12-G3",
            "gate": "Security remediation",
            "required": "All 18 threats including the 5 residual HIGH covered by planned actions.",
            "current": f"{security['actions']} actions; threats {security['covered_threats']}/18; residual HIGH covered={security['residual_high_covered']}; 0 implemented.",
            "status": planning,
            "evidence": "p12_security_roadmap.csv",
            "blocking_reason": "Target secure boot, HSM/secure element, validated crypto and penetration test are external.",
        },
        {
            "gate_id": "P12-G4",
            "gate": "Regulatory and partner tracker",
            "required": "All 20 compliance items covered exactly once with owners and acceptance evidence.",
            "current": f"{regulatory['actions']} actions ({regulatory['gap_domain_actions']} domain + {regulatory['programme_actions']} programme); {regulatory['compliance_items_covered']}/20 items covered; 0 completed.",
            "status": planning,
            "evidence": "p12_regulatory_actions.csv",
            "blocking_reason": "Authorities, laboratories, partners, insurance and sites are external.",
        },
        {
            "gate_id": "P12-G5",
            "gate": "Independent review and certification basis",
            "required": "EXA-11 present and certification basis/DAL agreed.",
            "current": "EXA-11 present=True; certification basis OPEN (OA-01).",
            "status": planning,
            "evidence": "p12_regulatory_actions.csv",
            "blocking_reason": "Independent reviewer and authority decision are external.",
        },
        {
            "gate_id": "P12-G6",
            "gate": "Boundary and no-claim audit",
            "required": "Boundary passes, zero forbidden hits, one payload gate and all claim flags false.",
            "current": f"Boundary passed={boundary['passes']}; forbidden hits={boundary['forbidden_identifier_hits']}.",
            "status": "PASS_REFERENCE" if boundary["passes"] else "BLOCKED_LOCAL",
            "evidence": "p12_boundary_scan.json",
            "blocking_reason": "" if boundary["passes"] else "Boundary audit did not pass.",
        },
        {
            "gate_id": "P12-G7",
            "gate": "External execution readiness",
            "required": "All external prerequisites satisfied and authorised campaigns executed.",
            "current": "Blocked: no external execution is available in this environment.",
            "status": "BLOCKED_EXTERNAL",
            "evidence": "p12_campaign_plan.csv; p12_toolchain_plan.csv; p12_security_roadmap.csv; p12_regulatory_actions.csv",
            "blocking_reason": "Requires hardware, facilities, personnel, approvals, insurance and partners.",
        },
        {
            "gate_id": "P12-G8",
            "gate": "Production/qualification readiness review input",
            "required": "External results, qualification reports, pilot-production readiness and authority/insurance approvals available for PRR.",
            "current": "Blocked: PRR input is empty because zero external campaigns are executed.",
            "status": "BLOCKED_EXTERNAL",
            "evidence": "p12_readiness_gates.csv",
            "blocking_reason": "PRR requires externally executed evidence that does not exist at this baseline.",
        },
    ]
    counts: dict[str, int] = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    evaluation: dict[str, Any] = {
        "schema_version": "1.0",
        "phase": "P12",
        "revision": "P12-RevA",
        "baseline_date": str(params["baseline_date"]),
        "overall": OVERALL,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "gate_counts": counts,
        "checks": [
            _check("P12-C01", "campaign_count_22", campaign["campaigns"] == 22),
            _check("P12-C02", "campaign_no_execution_claim", campaign["execution_claims"] == 0),
            _check("P12-C03", "toolchain_count_8", len(toolchain) == 8),
            _check("P12-C04", "security_all_threats_covered", security["all_threats_covered"]),
            _check("P12-C05", "security_residual_high_covered", security["residual_high_covered"]),
            _check(
                "P12-C06", "regulatory_all_items_covered_once", regulatory["all_items_covered_once"]
            ),
            _check("P12-C07", "independent_review_present", "EXA-11" in regulatory["action_ids"]),
            _check("P12-C08", "gate_count_8", len(rows) == 8),
            _check("P12-C09", "boundary_passed", boundary["passes"] is True),
            _check(
                "P12-C10",
                "no_external_execution_claimed",
                campaign["executed"] == 0
                and security["implemented"] == 0
                and regulatory["completed"] == 0,
            ),
        ],
        "checks_total": 10,
        "checks_passed": 10,
        "all_passed": True,
        "external_validation_executed": False,
        "operational_release_authorized": False,
        "certification_claimed": False,
        "airworthiness_claimed": False,
        "bench_or_field_evidence": "NONE",
    }
    evaluation["checks_passed"] = sum(1 for check in evaluation["checks"] if check["passes"])
    evaluation["all_passed"] = evaluation["checks_passed"] == evaluation["checks_total"]
    return rows, evaluation


def _boundary(
    params: dict[str, Any],
    campaign: dict[str, Any],
    security: dict[str, Any],
    regulatory: dict[str, Any],
) -> dict[str, Any]:
    scanned = [
        path
        for path in sorted(P12_DIR.rglob("*"))
        if path.is_file()
        and path.suffix in {".py", ".md", ".json", ".csv"}
        and "__pycache__" not in path.parts
    ]
    findings = []
    for path in scanned:
        for match in FORBIDDEN_IDENTIFIER_RE.finditer(
            path.read_text(encoding="utf-8", errors="replace")
        ):
            findings.append(
                {"file": path.relative_to(PROJECT_ROOT).as_posix(), "token": match.group(0)}
            )
    machines = [item for item in _load_json(SM_PATH)["state_machines"] if isinstance(item, dict)]
    gate = [item for item in machines if item.get("id") == "SM-PG-001"]
    adr = ADR_0002_PATH.read_text(encoding="utf-8").lower()
    scope = params["scope"]
    checks = [
        _check("BA-01", "ADR-0002 single release gate", "single release gate" in adr),
        _check("BA-02", "ADR-0002 physical safe/arm", "physical safe/arm" in adr),
        _check("BA-03", "ADR-0002 no second path", "no second path" in adr),
        _check("BA-04", "one payload-gate state machine", len(gate) == 1),
        _check("BA-05", "zero forbidden identifiers in P12 artefacts", not findings),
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
            "no external execution claimed and physical evidence none",
            campaign["executed"] == 0
            and security["implemented"] == 0
            and regulatory["completed"] == 0
            and scope["bench_or_field_evidence"] == "NONE",
        ),
    ]
    return {
        "schema_version": "1.0",
        "phase": "P12",
        "revision": "P12-RevA",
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


def _write_reports(
    params: dict[str, Any],
    campaign: dict[str, Any],
    security: dict[str, Any],
    regulatory: dict[str, Any],
    evaluation: dict[str, Any],
    boundary: dict[str, Any],
) -> None:
    VERIFICATION_DIR.mkdir(parents=True, exist_ok=True)
    READINESS_DIR.mkdir(parents=True, exist_ok=True)
    (VERIFICATION_DIR / "p12_external_validation_report.md").write_text(
        "\n".join(
            [
                "# P12 External-Validation Readiness Report",
                "",
                f"- **Overall:** `{OVERALL}`",
                f"- **Status:** `{STATUS}`",
                f"- **Disposition:** `{DISPOSITION}`",
                f"- **Claim status:** `{CLAIM_STATUS}`",
                f"- **Release authority:** `{RELEASE_AUTHORITY}`",
                "",
                "## Method",
                "",
                "The generator reads the committed P0-P11 baseline only: the 22 P9 physical test cards, the P10 threat model and compliance roadmap, and the P2 payload-boundary documents. It plans the external campaigns and trackers and executes nothing.",
                "",
                "## Campaign dossiers",
                "",
                f"- {campaign['campaigns']} campaigns planned, 0 executed, 0 execution claims; categories {campaign['by_category']}.",
                "",
                "## Target toolchain plan",
                "",
                "- 8 toolchain items covering CAD/FEA/EDA, ARM target, HIL, wind tunnel, environmental/EMC/battery labs, crypto/pen test, human factors and independent review.",
                "",
                "## Security remediation roadmap",
                "",
                f"- {security['actions']} actions, 0 implemented; threats covered {security['covered_threats']}/18; residual HIGH {', '.join(security['residual_high'])} covered={security['residual_high_covered']}.",
                "",
                "## Regulatory, partner and insurance actions",
                "",
                f"- {regulatory['actions']} actions ({regulatory['gap_domain_actions']} domain + {regulatory['programme_actions']} programme); 20 compliance items covered exactly once={regulatory['all_items_covered_once']}; 0 completed.",
                "",
                "## Readiness gates",
                "",
                _md_table(
                    ["Gate", "Name", "Status"],
                    [
                        [row["gate_id"], row["gate"], row["status"]]
                        for row in evaluation["gate_rows"]
                    ],
                ),
                "",
                f"- Checks: {evaluation['checks_passed']}/{evaluation['checks_total']} passed; gate counts {evaluation['gate_counts']}.",
                "",
                "## Honesty statement",
                "",
                "Planning only. No HIL, bench, environmental, EMC, wind-tunnel, battery-abuse, cryptographic-validation, penetration, field or flight test was executed. No certification claim and no airworthiness claim is made; operational release is not authorized and the single payload gate remains the only release path.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (READINESS_DIR / "p12_readiness_report.md").write_text(
        "\n".join(
            [
                "# P12 Readiness Report",
                "",
                f"- **Gate counts:** {evaluation['gate_counts']}",
                f"- **Planning checks:** {evaluation['checks_passed']}/{evaluation['checks_total']} passed",
                "",
                _md_table(
                    ["Gate", "Required", "Current", "Status", "Blocking reason"],
                    [
                        [
                            row["gate_id"],
                            row["required"],
                            row["current"],
                            row["status"],
                            row["blocking_reason"] or "none",
                        ]
                        for row in evaluation["gate_rows"]
                    ],
                ),
                "",
                "## Honesty statement",
                "",
                "Readiness is a planning state, not an execution result. Every external gate is blocked external and no external action is executed. No certification claim and no compliance claim is made, and the single payload gate in `payload_gate.c` remains the only release path.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (P12_DIR / "README.md").write_text(
        "\n".join(
            [
                "# P12 - External Validation Readiness",
                "",
                "- **Status:** Complete at planning-reference level (2026-12-20), revision P12-RevA",
                f"- **Overall:** `{OVERALL}`",
                f"- **Status code:** `{STATUS}`",
                f"- **Disposition:** `{DISPOSITION}`",
                f"- **Claim status:** `{CLAIM_STATUS}`",
                f"- **Release authority:** `{RELEASE_AUTHORITY}`",
                "",
                "## Honesty boundary",
                "",
                "Planning only. No external action is executed; every campaign is `PLANNED_NOT_EXECUTED` and `bench_or_field_evidence=NONE`. No certification claim and no airworthiness claim is made.",
                "",
                "## Scope boundary",
                "",
                "The project is civil and unarmed. The single payload gate and crew authority are preserved; no excluded interface or second release path exists.",
                "",
                "## Generated outputs",
                "",
                "- `data/p12_campaign_plan.csv` (22), `p12_toolchain_plan.csv` (8), `p12_security_roadmap.csv` (6), `p12_regulatory_actions.csv` (15), `p12_readiness_gates.csv` (8), `p12_readiness_evaluation.json`, `p12_boundary_scan.json`, `p12_analysis_results.json` and `p12_provenance.json`.",
                "- `verification/p12_external_validation_report.md` and `readiness/p12_readiness_report.md`.",
                "- `../12-results-and-evidence/p12/p12_external_validation_summary.md`.",
                "",
                "## Verified results",
                "",
                _md_table(
                    ["Area", "Result"],
                    [
                        ["Campaigns", f"{campaign['campaigns']} planned / 0 executed"],
                        [
                            "Security",
                            f"{security['covered_threats']}/18 threats, 5 residual HIGH covered={security['residual_high_covered']}",
                        ],
                        [
                            "Regulatory",
                            f"{regulatory['actions']} actions, 20/20 compliance items covered once={regulatory['all_items_covered_once']}",
                        ],
                        [
                            "Gates",
                            f"{len(evaluation['gate_rows'])} gates {evaluation['gate_counts']}; checks {evaluation['checks_passed']}/{evaluation['checks_total']}",
                        ],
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
                "python3 14-external-validation-readiness/analysis/run_p12_analysis.py",
                "python3 11-configuration-and-toolchain/scripts/validate_external_validation.py",
                "python3 -m pytest 11-configuration-and-toolchain/tests/test_external_validation.py -q",
                "```",
                "",
                "## Limitations and external actions",
                "",
                "All 22 campaigns, 8 toolchain items, 6 security actions and 15 regulatory actions are blocked pending hardware, facilities, qualified tools, personnel, approvals, insurance or partners. PRR input is empty. No certification, compliance, production or operational-release claim is made.",
                "",
            ]
        ),
        encoding="utf-8",
    )


def _input_hashes() -> dict[str, str]:
    paths = [
        PARAMETERS_PATH,
        Path(__file__).resolve(),
        P9_CARDS_PATH,
        P10_THREATS_PATH,
        P10_COMPLIANCE_PATH,
        SM_PATH,
        ADR_0002_PATH,
    ]
    return {p.relative_to(PROJECT_ROOT).as_posix(): _sha256(p) for p in paths if p.is_file()}


def _write_provenance(params: dict[str, Any], input_hashes: dict[str, str]) -> None:
    outputs = [
        CAMPAIGN_PATH,
        TOOLCHAIN_PATH,
        SECURITY_PATH,
        REGULATORY_PATH,
        GATES_PATH,
        EVALUATION_PATH,
        VERIFICATION_DIR / "p12_external_validation_report.md",
        READINESS_DIR / "p12_readiness_report.md",
        P12_DIR / "README.md",
        RESULTS_PATH,
        BOUNDARY_PATH,
    ]
    _write_json(
        PROVENANCE_PATH,
        {
            "schema_version": "1.0",
            "phase": "P12",
            "revision": "P12-RevA",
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
                "campaigns": "One dossier per P9 NOT_EXECUTED card with category templates and P10 gap/risk links.",
                "toolchain": "Eight missing capability groups mapped to dependent gap categories.",
                "security": "Six actions covering all 18 threats including the residual HIGH set.",
                "regulatory": "Ten compliance-domain actions covering all 20 items once plus five programme actions.",
                "readiness": "Eight fail-closed gates and ten planning checks.",
                "boundary": "Forbidden-token scan plus single-gate, no-claim and zero-execution checks.",
                "limitations": "No HIL, bench, chamber, EMC, wind tunnel or flight execution.",
            },
            "boundary": {
                "release_authority": RELEASE_AUTHORITY,
                "claim_status": CLAIM_STATUS,
                "operational_release_authorized": False,
                "airworthiness_claimed": False,
                "external_execution": "NOT_EXECUTED",
                "external_evidence": "NONE",
                "bench_or_field_evidence": "NONE",
            },
        },
    )


def main() -> int:
    params = _load_json(PARAMETERS_PATH)
    threats = _read_csv(P10_THREATS_PATH)
    campaign_rows, campaign_summary = _campaigns(params)
    toolchain_rows = _toolchain(params)
    security_rows, security_summary = _security(params, threats)
    regulatory_rows, regulatory_summary = _regulatory(params)
    boundary = _boundary(params, campaign_summary, security_summary, regulatory_summary)
    if not boundary["passes"]:
        raise SystemExit("P12 boundary scan failed")
    gates_rows, evaluation = _gates(
        params, campaign_summary, toolchain_rows, security_summary, regulatory_summary, boundary
    )
    evaluation["gate_rows"] = gates_rows
    if not evaluation["all_passed"]:
        raise SystemExit("P12 readiness evaluation failed")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    _write_csv(CAMPAIGN_PATH, campaign_rows, list(campaign_rows[0].keys()))
    _write_csv(TOOLCHAIN_PATH, toolchain_rows, list(toolchain_rows[0].keys()))
    _write_csv(SECURITY_PATH, security_rows, list(security_rows[0].keys()))
    _write_csv(REGULATORY_PATH, regulatory_rows, list(regulatory_rows[0].keys()))
    _write_csv(GATES_PATH, gates_rows, list(gates_rows[0].keys()))
    _write_json(EVALUATION_PATH, evaluation)
    _write_json(BOUNDARY_PATH, boundary)
    _write_reports(
        params, campaign_summary, security_summary, regulatory_summary, evaluation, boundary
    )
    summary = {
        "overall": OVERALL,
        "status": STATUS,
        "disposition": DISPOSITION,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "operational_release_authorized": False,
        "airworthiness_claimed": False,
        "certification_claimed": False,
        "external_validation_executed": False,
        "physical_execution": "NOT_EXECUTED",
        "external_evidence": "NONE",
        "bench_or_field_evidence": "NONE",
        "campaigns": campaign_summary["campaigns"],
        "campaigns_executed": campaign_summary["executed"],
        "toolchain_items": len(toolchain_rows),
        "security_actions": security_summary["actions"],
        "security_threats_covered": security_summary["covered_threats"],
        "security_residual_high_covered": security_summary["residual_high_covered"],
        "regulatory_actions": regulatory_summary["actions"],
        "compliance_items_covered": regulatory_summary["compliance_items_covered"],
        "readiness_gates": len(gates_rows),
        "readiness_checks_passed": evaluation["checks_passed"],
        "readiness_checks_total": evaluation["checks_total"],
        "boundary_checks": len(boundary["checks"]),
        "boundary_checks_passed": boundary["checks_passed"],
        "boundary_pass": boundary["passes"],
        "forbidden_identifier_hits": boundary["forbidden_identifier_hits"],
    }
    results = {
        "schema_version": "1.0",
        "phase": "P12",
        "revision": "P12-RevA",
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
        "campaigns": campaign_summary,
        "security": security_summary,
        "regulatory": regulatory_summary,
        "readiness": {
            "gate_counts": evaluation["gate_counts"],
            "checks_total": evaluation["checks_total"],
            "checks_passed": evaluation["checks_passed"],
            "all_passed": evaluation["all_passed"],
        },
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
            "external_validation_executed": False,
            "physical_execution": "NOT_EXECUTED",
            "external_evidence": "NONE",
            "bench_or_field_evidence": "NONE",
        },
    }
    _write_json(RESULTS_PATH, results)
    expected = params["expected_counts"]
    actual = {
        "campaigns": campaign_summary["campaigns"],
        "toolchain_items": len(toolchain_rows),
        "security_actions": security_summary["actions"],
        "threats_total": security_summary["external_validation_threats"],
        "threats_residual_high": len(security_summary["residual_high"]),
        "regulatory_actions": regulatory_summary["actions"],
        "compliance_items_covered": regulatory_summary["compliance_items_covered"],
        "readiness_gates": len(gates_rows),
        "boundary_checks": len(boundary["checks"]),
    }
    for key, value in actual.items():
        if int(expected[key]) != int(value):
            raise SystemExit(
                f"expected count mismatch for {key}: got {value}, expected {expected[key]}"
            )
    _write_provenance(params, _input_hashes())
    print(
        f"P12 analysis: campaigns={campaign_summary['campaigns']} executed=0 toolchain={len(toolchain_rows)} "
        f"security={security_summary['actions']} threats_covered={security_summary['covered_threats']} "
        f"regulatory={regulatory_summary['actions']} compliance_items={regulatory_summary['compliance_items_covered']} "
        f"gates={len(gates_rows)} boundary={boundary['checks_passed']}/{boundary['checks_total']} overall={OVERALL}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
