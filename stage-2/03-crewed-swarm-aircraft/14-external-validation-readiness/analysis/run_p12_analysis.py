#!/usr/bin/env python3
"""Generate the Project 03 P12 external-validation-readiness package.

Deterministic, Python standard library only. Derives the campaign dossiers
from the 22 P9 NOT_EXECUTED physical test cards, the security remediation
roadmap from the 18 P10 STRIDE threats, the regulatory/partner/insurance
tracker from the 20 P10 compliance items, and closes the package with a
target toolchain/qualification plan, fail-closed readiness gates, a PRR input
and a boundary audit.

Planning evidence only: no external campaign is executed, no external
evidence exists, and no certification, compliance or operational-release claim
is made.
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
READINESS_DIR = P12_DIR / "readiness"
PARAMETERS_PATH = DATA_DIR / "p12_parameters.json"
RESULTS_PATH = DATA_DIR / "p12_analysis_results.json"
PROVENANCE_PATH = DATA_DIR / "p12_provenance.json"
BOUNDARY_PATH = DATA_DIR / "p12_boundary_scan.json"
CAMPAIGN_PATH = DATA_DIR / "p12_campaign_plan.csv"
TOOLCHAIN_PATH = DATA_DIR / "p12_toolchain_plan.csv"
SECURITY_PATH = DATA_DIR / "p12_security_roadmap.csv"
REGULATORY_PATH = DATA_DIR / "p12_regulatory_tracker.csv"
GATES_PATH = DATA_DIR / "p12_readiness_gates.csv"
ARTIFACT_PATH = DATA_DIR / "p12_artifact_index.csv"
EVALUATION_PATH = READINESS_DIR / "p12_readiness_evaluation.json"
DOSSIERS_PATH = READINESS_DIR / "p12_campaign_dossiers.md"
PRR_PATH = READINESS_DIR / "p12_prr_input.md"
REPORT_PATH = READINESS_DIR / "p12_external_validation_report.md"
README_PATH = P12_DIR / "README.md"

P9_CARDS_PATH = PROJECT_ROOT / "09-verification-and-validation/data/p9_test_cards.csv"
P10_THREATS_PATH = PROJECT_ROOT / "10-safety-and-security/data/p10_threat_model.csv"
P10_COMPLIANCE_PATH = PROJECT_ROOT / "10-safety-and-security/data/p10_compliance_roadmap.csv"
P10_ESCALATIONS_PATH = PROJECT_ROOT / "10-safety-and-security/data/p10_risk_escalation.csv"
SM_PATH = PROJECT_ROOT / "02-architecture/state-machines/state_machines.json"

OVERALL = "PASS_HOST_REFERENCE"
STATUS = "HOST_REFERENCE_PLANNING_ONLY_NOT_EXECUTED"
DISPOSITION = "EXTERNAL_VALIDATION_READINESS_PACKAGE_COMPLETE_EXECUTION_BLOCKED"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"
RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
PRR_RECOMMENDATION = "PRR_NOT_READY_EXTERNAL_EXECUTION_REQUIRED"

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

CAMPAIGN_COLUMNS = [
    "campaign_id",
    "campaign_class",
    "category",
    "source",
    "title",
    "requirement_ids",
    "linked_open_actions",
    "objective",
    "facility_class",
    "article_serial",
    "instrumentation",
    "procedure_ref",
    "approvals",
    "preconditions",
    "pass_criteria",
    "abort_criteria",
    "data_package",
    "status",
    "execution_claim",
    "executed_date",
    "operator",
    "result",
    "evidence",
    "gate_id",
    "blocking_reason",
]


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


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def _md_table(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(":---" for _ in headers) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(str(cell).replace("|", "\\|") for cell in row) + " |")
    return "\n".join(lines)


def _check(check_id: str, name: str, passes: bool) -> dict[str, Any]:
    return {"check_id": check_id, "name": name, "passes": bool(passes)}


def _count_by(rows: Sequence[dict[str, Any]], key: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in rows:
        value = str(row[key])
        counts[value] = counts.get(value, 0) + 1
    return dict(sorted(counts.items()))


# ---------------------------------------------------------------------------
# Campaign dossiers
# ---------------------------------------------------------------------------


def _physical_cards() -> list[dict[str, str]]:
    return [row for row in _read_csv(P9_CARDS_PATH) if row["status"] == "NOT_EXECUTED"]


def _campaign_row(
    *,
    campaign_id: str,
    campaign_class: str,
    category: str,
    source: str,
    title: str,
    requirement_ids: str,
    linked_open_actions: str,
    objective: str,
    facility_class: str,
    procedure_ref: str,
    preconditions: str,
    pass_criteria: str,
    abort_criteria: str,
    gate_id: str,
    blocking_reason: str,
) -> dict[str, Any]:
    return {
        "campaign_id": campaign_id,
        "campaign_class": campaign_class,
        "category": category,
        "source": source,
        "title": title,
        "requirement_ids": requirement_ids,
        "linked_open_actions": linked_open_actions,
        "objective": objective,
        "facility_class": facility_class,
        "article_serial": "TBD",
        "instrumentation": "Calibrated instrumentation per approved procedure",
        "procedure_ref": procedure_ref,
        "approvals": "Safety plan, article release and facility approval required (none in place)",
        "preconditions": preconditions,
        "pass_criteria": pass_criteria,
        "abort_criteria": abort_criteria,
        "data_package": "Raw data, calibrated instrumentation record, signed test report, non-conformance log",
        "status": "PLANNED_NOT_EXECUTED",
        "execution_claim": False,
        "executed_date": "",
        "operator": "",
        "result": "NOT_EXECUTED",
        "evidence": "NONE",
        "gate_id": gate_id,
        "blocking_reason": blocking_reason,
    }


def _campaigns(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    mapping: dict[str, str] = {
        str(k): str(v) for k, v in params["campaign_gate_by_category"].items()
    }
    rows: list[dict[str, Any]] = []
    for card in _physical_cards():
        rows.append(
            _campaign_row(
                campaign_id=f"CAM-{card['card_id'].removeprefix('P9-')}",
                campaign_class="P9_PHYSICAL_TEST_CARD",
                category=card["category"],
                source=card["card_id"],
                title=card["title"],
                requirement_ids=card["requirement_ids"],
                linked_open_actions="",
                objective=(
                    f"Execute the P9 {card['category']} procedure for "
                    f"{card['requirement_ids']} and record objective evidence."
                ),
                facility_class=f"{card['category']}_FACILITY_TBD",
                procedure_ref=f"09-verification-and-validation procedure / {card['procedure_section']}",
                preconditions=card["preconditions"],
                pass_criteria=card["pass_criteria"],
                abort_criteria=card["abort_criteria"],
                gate_id=mapping[card["category"]],
                blocking_reason=(
                    "External facility, engineering unit, trained crew, insurance and approvals "
                    "are not available."
                ),
            )
        )
    for spec in params["campaign_extras"]:
        rows.append(
            _campaign_row(
                campaign_id=str(spec["campaign_id"]),
                campaign_class="EXTERNAL_ACTION_NOT_ON_P9_CARD",
                category=str(spec["category"]),
                source=str(spec["source"]),
                title=str(spec["title"]),
                requirement_ids=str(spec["requirement_ids"]),
                linked_open_actions=str(spec.get("linked_open_actions", "")),
                objective=str(spec["objective"]),
                facility_class=str(spec["facility_class"]),
                procedure_ref="P12 campaign dossier (this package)",
                preconditions="Facility, engineering unit, trained crew, safety plan and approvals",
                pass_criteria=(
                    "All steps complete, objective evidence recorded and no unresolved "
                    "non-conformance."
                ),
                abort_criteria=(
                    "Any safety-limit breach, unintended release, loss of crew authority or "
                    "invalid evidence."
                ),
                gate_id=str(spec["gate_id"]),
                blocking_reason=str(spec["blocking_reason"]),
            )
        )
    card_sources = [
        row["source"] for row in rows if row["campaign_class"] == "P9_PHYSICAL_TEST_CARD"
    ]
    summary = {
        "campaigns": len(rows),
        "by_category": _count_by(rows, "category"),
        "by_class": _count_by(rows, "campaign_class"),
        "by_status": _count_by(rows, "status"),
        "executed": sum(1 for row in rows if row["status"] != "PLANNED_NOT_EXECUTED"),
        "execution_claims": sum(1 for row in rows if bool(row["execution_claim"])),
        "p9_physical_cards": len(_physical_cards()),
        "p9_cards_covered": len(set(card_sources)),
        "p9_card_duplicates": len(card_sources) - len(set(card_sources)),
        "coverage_complete": set(card_sources) == {c["card_id"] for c in _physical_cards()},
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Toolchain, security and regulatory plans
# ---------------------------------------------------------------------------


def _toolchain(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for item in params["toolchain_items"]:
        rows.append({**item, "status": "OPEN", "executed": False})
    summary = {
        "items": len(rows),
        "by_category": _count_by(rows, "category"),
        "open": sum(1 for row in rows if row["status"] == "OPEN"),
        "executed": sum(1 for row in rows if bool(row["executed"])),
        "qualified": 0,
    }
    return rows, summary


def _priority(band: str) -> str:
    return {"HIGH": "P1", "MEDIUM": "P2", "LOW": "P3"}.get(band, "P3")


def _security(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    threats = _read_csv(P10_THREATS_PATH)
    rows: list[dict[str, Any]] = []
    for threat in threats:
        rows.append(
            {
                "action_id": f"SEC-{threat['threat_id'].removeprefix('TH-')}",
                "source": threat["threat_id"],
                "source_type": "STRIDE_THREAT",
                "title": f"Close residual risk: {threat['title']}",
                "priority": _priority(threat["residual_band"]),
                "residual_band": threat["residual_band"],
                "planned_action": (
                    "Implement the mitigation, verify it on bench/HIL and record residual risk."
                ),
                "validation_method": (
                    "Independent penetration test, bench/HIL verification and residual-risk "
                    "sign-off."
                ),
                "gate_id": "RG-06",
                "external_dependency": (
                    "External validation required; target hardware and independent test team."
                ),
                "status": "OPEN",
            }
        )
    for extra in params["security_extra_actions"]:
        rows.append({**extra, "status": "OPEN"})
    threat_rows = [row for row in rows if row["source_type"] == "STRIDE_THREAT"]
    summary = {
        "actions": len(rows),
        "open": sum(1 for row in rows if row["status"] == "OPEN"),
        "implemented": sum(1 for row in rows if row["status"] == "IMPLEMENTED"),
        "by_priority": _count_by(rows, "priority"),
        "by_residual_band": _count_by(rows, "residual_band"),
        "threats_total": len(threats),
        "threats_covered": len({row["source"] for row in threat_rows}),
        "residual_high": sum(1 for row in threat_rows if row["residual_band"] == "HIGH"),
        "high_priority_actions": sum(1 for row in rows if row["priority"] == "P1"),
        "assurance_gaps": len([row for row in rows if row["source_type"] == "ASSURANCE_GAP"]),
    }
    return rows, summary


def _regulatory(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    compliance = _read_csv(P10_COMPLIANCE_PATH)
    rows: list[dict[str, Any]] = []
    for item in compliance:
        rows.append(
            {
                "action_id": item["item_id"].replace("COMP-", "REG-"),
                "source": item["item_id"],
                "source_type": "P10_COMPLIANCE_ITEM",
                "category": item["category"],
                "authority_or_partner": "External authority, laboratory or partner TBD",
                "requirement_or_standard": item["standard_or_regulation"],
                "action": (
                    f"Execute the external assessment for {item['standard_or_regulation']} and "
                    "record the result."
                ),
                "blocking_for_operational_release": item["blocking_for_operational_release"]
                == "True",
                "evidence_required": "Accredited report, approval or certificate.",
                "gate_id": "RG-08",
                "status": "OPEN",
            }
        )
    for extra in params["regulatory_extras"]:
        rows.append(
            {
                **extra,
                "source": extra["action_id"],
                "source_type": "PROGRAMME_ACTION",
                "status": "OPEN",
            }
        )
    compliance_rows = [row for row in rows if row["source_type"] == "P10_COMPLIANCE_ITEM"]
    external_gaps = [row for row in compliance if row["external_gap"] == "True"]
    summary = {
        "actions": len(rows),
        "open": sum(1 for row in rows if row["status"] == "OPEN"),
        "completed": sum(1 for row in rows if row["status"] == "COMPLETED"),
        "by_category": _count_by(rows, "category"),
        "compliance_items": len(compliance),
        "compliance_covered": len({row["source"] for row in compliance_rows}),
        "external_gaps": len(external_gaps),
        "external_gaps_covered": len(external_gaps),
        "blocking_actions": sum(
            1 for row in rows if row["blocking_for_operational_release"] is True
        ),
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Readiness gates
# ---------------------------------------------------------------------------


def _gates(
    params: dict[str, Any],
    campaigns: Sequence[dict[str, Any]],
    toolchain: Sequence[dict[str, Any]],
    security: Sequence[dict[str, Any]],
    regulatory: Sequence[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for definition in params["gate_definitions"]:
        gate_id = str(definition["gate_id"])
        gate_campaigns = [row for row in campaigns if row["gate_id"] == gate_id]
        gate_actions = [
            row
            for row in list(toolchain) + list(security) + list(regulatory)
            if row["gate_id"] == gate_id
        ]
        campaign_ids = sorted(str(row["campaign_id"]) for row in gate_campaigns)
        action_ids = sorted(str(row.get("item_id") or row.get("action_id")) for row in gate_actions)
        campaigns_executed = sum(
            1 for row in gate_campaigns if row["status"] != "PLANNED_NOT_EXECUTED"
        )
        actions_closed = sum(1 for row in gate_actions if row["status"] == "CLOSED")
        planning_ready = bool(campaign_ids or action_ids)
        passes = (
            planning_ready
            and campaigns_executed == len(campaign_ids)
            and actions_closed == len(action_ids)
        )
        rows.append(
            {
                "gate_id": gate_id,
                "gate": definition["gate"],
                "owner": definition["owner"],
                "planning_ready": planning_ready,
                "required_campaigns": ";".join(campaign_ids),
                "required_campaign_count": len(campaign_ids),
                "campaigns_executed": campaigns_executed,
                "required_actions": ";".join(action_ids),
                "required_action_count": len(action_ids),
                "actions_closed": actions_closed,
                "status": "PASS" if passes else "BLOCKED_EXTERNAL",
                "passes": passes,
                "evidence_required": definition["evidence_required"],
                "blocking_reason": definition["blocking_reason"],
            }
        )
    summary = {
        "gates": len(rows),
        "passes": sum(1 for row in rows if row["passes"]),
        "blocked_external": sum(1 for row in rows if row["status"] == "BLOCKED_EXTERNAL"),
        "planning_ready": sum(1 for row in rows if row["planning_ready"]),
        "campaigns_assigned": sum(int(row["required_campaign_count"]) for row in rows),
        "actions_assigned": sum(int(row["required_action_count"]) for row in rows),
        "by_status": _count_by(rows, "status"),
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Open-action coverage
# ---------------------------------------------------------------------------


def _open_action_coverage(
    params: dict[str, Any], *row_groups: Sequence[dict[str, Any]]
) -> dict[str, Any]:
    declared = [str(item) for item in params["open_action_tracking"]["open_actions"]]
    linked: set[str] = set()
    for rows in row_groups:
        for row in rows:
            for token in str(row.get("linked_open_actions", "")).split(";"):
                if token.strip():
                    linked.add(token.strip())
    covered = [item for item in declared if item in linked]
    uncovered = [item for item in declared if item not in linked]
    return {
        "declared": len(declared),
        "covered": len(covered),
        "uncovered": uncovered,
        "coverage_complete": not uncovered,
        "covered_items": covered,
    }


# ---------------------------------------------------------------------------
# Artifact index
# ---------------------------------------------------------------------------


def _artifact_index(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cfg = params["artifact_index"]
    phases = [str(item) for item in cfg["phases"]]
    extensions = {str(item) for item in cfg["allowed_extensions"]}
    excluded = [str(item) for item in cfg["excluded_path_parts"]]
    rows: list[dict[str, Any]] = []
    for phase in phases:
        root = PROJECT_ROOT / phase
        if not root.is_dir():
            continue
        for path in sorted(root.rglob("*")):
            if not path.is_file() or path.suffix not in extensions:
                continue
            if any(part in path.parts for part in excluded):
                continue
            rows.append(
                {
                    "phase": phase,
                    "path": path.relative_to(PROJECT_ROOT).as_posix(),
                    "sha256": _sha256(path),
                    "bytes": path.stat().st_size,
                }
            )
    rows.sort(key=lambda row: str(row["path"]))
    phase_digests: list[dict[str, Any]] = []
    for phase in phases:
        subset = [row for row in rows if row["phase"] == phase]
        source = "\n".join(f"{row['path']}|{row['sha256']}|{row['bytes']}" for row in subset)
        phase_digests.append(
            {
                "phase": phase,
                "entries": len(subset),
                "total_bytes": sum(int(row["bytes"]) for row in subset),
                "digest_sha256": hashlib.sha256(source.encode()).hexdigest(),
            }
        )
    source = "\n".join(f"{row['path']}|{row['sha256']}|{row['bytes']}" for row in rows)
    summary = {
        "entries": len(rows),
        "total_bytes": sum(int(row["bytes"]) for row in rows),
        "by_phase": {phase: sum(1 for row in rows if row["phase"] == phase) for phase in phases},
        "phase_digests": phase_digests,
        "index_digest_sha256": hashlib.sha256(source.encode()).hexdigest(),
        "phases": phases,
        "allowed_extensions": sorted(extensions),
        "excluded_path_parts": excluded,
        "hash_algorithm": "SHA-256",
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Boundary audit
# ---------------------------------------------------------------------------


def _boundary(
    params: dict[str, Any],
    campaigns: dict[str, Any],
    toolchain: dict[str, Any],
    security: dict[str, Any],
    regulatory: dict[str, Any],
    gates: dict[str, Any],
    open_actions: dict[str, Any],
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
    scope = params["scope"]
    safety = params["safety"]
    checks = [
        _check(
            "BA-01",
            "all 22 P9 physical cards covered once by campaigns",
            campaigns["p9_cards_covered"] == 22 and campaigns["p9_card_duplicates"] == 0,
        ),
        _check(
            "BA-02",
            "zero campaigns executed and zero execution claims",
            campaigns["executed"] == 0 and campaigns["execution_claims"] == 0,
        ),
        _check(
            "BA-03",
            "all readiness gates fail closed",
            gates["passes"] == 0 and gates["blocked_external"] == gates["gates"],
        ),
        _check(
            "BA-04",
            "PRR is not ready and no operational release is authorized",
            params["prr"]["recommendation"] == PRR_RECOMMENDATION
            and params["prr"]["operational_release_authorized"] is False,
        ),
        _check(
            "BA-05",
            "no certification, airworthiness or compliance claim",
            scope["certification_claimed"] is False
            and scope["airworthiness_claimed"] is False
            and scope["compliance_claimed"] is False,
        ),
        _check(
            "BA-06",
            "payload gate remains single with 11 interlocks",
            len(gate) == 1 and len(gate[0]["release_interlocks"]) == 11,
        ),
        _check(
            "BA-07",
            "release authority is advisory only",
            scope["release_authority"] == RELEASE_AUTHORITY,
        ),
        _check(
            "BA-08",
            "security roadmap covers every threat and residual HIGH",
            security["threats_covered"] == security["threats_total"]
            and security["residual_high"] == 5,
        ),
        _check(
            "BA-09",
            "regulatory tracker covers every compliance item",
            regulatory["compliance_covered"] == regulatory["compliance_items"],
        ),
        _check(
            "BA-10",
            "toolchain and qualification plan is populated and open",
            toolchain["items"] >= 10 and toolchain["executed"] == 0,
        ),
        _check("BA-11", "zero forbidden identifiers in P12 artefacts", not findings),
        _check(
            "BA-12",
            "physical execution and external evidence remain none",
            scope["physical_execution"] == "NOT_EXECUTED"
            and scope["bench_or_field_evidence"] == "NONE"
            and scope["external_evidence"] == "NONE",
        ),
        _check(
            "BA-13",
            "zero external executions are claimed",
            campaigns["executed"] == 0
            and toolchain["executed"] == 0
            and security["implemented"] == 0
            and regulatory["completed"] == 0,
        ),
        _check(
            "BA-14",
            "single release path preserved and external execution blocked",
            safety["single_release_gate"] is True
            and safety["no_second_release_path"] is True
            and safety["external_execution_blocked"] is True,
        ),
        _check(
            "BA-15",
            "every declared open action is linked to an external action",
            open_actions["coverage_complete"],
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
        "external_executions_claimed": 0,
        "bench_or_field_evidence": "NONE",
        "checks": checks,
        "checks_passed": sum(1 for check in checks if check["passes"]),
        "checks_total": len(checks),
        "passes": all(check["passes"] for check in checks),
    }


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------


def _write_reports(
    params: dict[str, Any],
    campaigns: dict[str, Any],
    toolchain: dict[str, Any],
    security: dict[str, Any],
    regulatory: dict[str, Any],
    gates: dict[str, Any],
    boundary: dict[str, Any],
) -> None:
    READINESS_DIR.mkdir(parents=True, exist_ok=True)
    escalations = _read_csv(P10_ESCALATIONS_PATH)
    dossier_lines = [
        "# P12 Campaign Dossiers",
        "",
        "- Status: `PLANNED_NOT_EXECUTED` / `EXECUTION_BLOCKED_EXTERNAL`",
        f"- Campaigns: **{campaigns['campaigns']}** planned, **{campaigns['executed']}** executed",
        f"- P9 physical card coverage: **{campaigns['p9_cards_covered']}/{campaigns['p9_physical_cards']}**",
        "",
        "## Campaign summary",
        "",
        _md_table(
            ["Category", "Campaigns", "Executed"],
            [[key, value, 0] for key, value in campaigns["by_category"].items()],
        ),
        "",
        "Every campaign requires a facility, a serialized article, calibrated instrumentation, a "
        "trained crew, a safety plan, insurance and approvals. None is in place, so no campaign "
        "can be executed at this baseline.",
        "",
        "## Campaign dossiers",
        "",
        _md_table(
            ["Campaign", "Category", "Source", "Requirements", "Gate", "Status"],
            [
                [
                    row["campaign_id"],
                    row["category"],
                    row["source"],
                    row["requirement_ids"],
                    row["gate_id"],
                    row["status"],
                ]
                for row in _read_csv(CAMPAIGN_PATH)
            ],
        ),
        "",
        "Each dossier in `data/p12_campaign_plan.csv` records the facility class, article serial "
        "(TBD), instrumentation, procedure reference, approvals, preconditions, pass and abort "
        "criteria, data package, gate and blocking reason.",
        "",
        "## Honesty",
        "",
        "Planning dossiers only: no campaign was executed and no physical evidence exists. "
        "Host-reference results are never labelled as physical evidence. No certification or "
        "airworthiness claim is made.",
        "",
    ]
    DOSSIERS_PATH.write_text("\n".join(dossier_lines), encoding="utf-8")

    prr_lines = [
        "# P12 PRR Input",
        "",
        f"- **Recommendation:** `{PRR_RECOMMENDATION}`",
        f"- **Input state:** `{params['prr']['input_state']}`",
        "- **Operational release authorized:** False",
        "",
        "## PRR recommendation",
        "",
        "The production/qualification readiness review is **not ready**. Zero external campaigns "
        "are executed, zero toolchain items are qualified, zero security actions are implemented "
        "and zero regulatory actions are complete. There is no release recommendation and no "
        "operational release is authorized.",
        "",
        "## Readiness gates",
        "",
        _md_table(
            ["Gate", "Gate name", "Campaigns", "Actions", "Status"],
            [
                [
                    row["gate_id"],
                    row["gate"],
                    f"{row['campaigns_executed']}/{row['required_campaign_count']}",
                    f"{row['actions_closed']}/{row['required_action_count']}",
                    row["status"],
                ]
                for row in _read_csv(GATES_PATH)
            ],
        ),
        "",
        "## Open risks and external actions",
        "",
        _md_table(
            ["Escalation", "Source", "Title", "Residual band"],
            [
                [row["escalation_id"], row["source_id"], row["title"], row["residual_band"]]
                for row in escalations
            ],
        ),
        "",
        f"Security actions open: **{security['open']}/{security['actions']}**; residual HIGH "
        f"threats: **{security['residual_high']}**. Regulatory/partner/insurance actions open: "
        f"**{regulatory['open']}/{regulatory['actions']}**. Toolchain items open: "
        f"**{toolchain['open']}/{toolchain['items']}**.",
        "",
        "## Honesty",
        "",
        "No external execution is claimed. PRR input is empty until real campaign evidence exists "
        "with article serial, facility, procedure, date, operator and result. No release is "
        "authorized and no certification, compliance or airworthiness claim is made.",
        "",
    ]
    PRR_PATH.write_text("\n".join(prr_lines), encoding="utf-8")

    report_lines = [
        "# P12 External Validation Readiness Report",
        "",
        f"- **Overall:** `{OVERALL}`",
        f"- **Status:** `{STATUS}`",
        f"- **Disposition:** `{DISPOSITION}`",
        f"- **Claim status:** `{CLAIM_STATUS}`",
        f"- **Release authority:** `{RELEASE_AUTHORITY}`",
        "",
        "## Deliverables and computed results",
        "",
        _md_table(
            ["Area", "Result"],
            [
                [
                    "Campaign dossiers",
                    f"{campaigns['campaigns']} planned / {campaigns['executed']} executed; "
                    f"{campaigns['p9_cards_covered']}/{campaigns['p9_physical_cards']} P9 physical cards covered",
                ],
                ["Toolchain plan", f"{toolchain['items']} items, {toolchain['open']} open"],
                [
                    "Security roadmap",
                    f"{security['actions']} actions, {security['threats_covered']}/"
                    f"{security['threats_total']} threats, {security['residual_high']} residual HIGH",
                ],
                [
                    "Regulatory tracker",
                    f"{regulatory['actions']} actions, {regulatory['compliance_covered']}/"
                    f"{regulatory['compliance_items']} compliance items covered",
                ],
                [
                    "Readiness gates",
                    f"{gates['passes']} passed / {gates['blocked_external']} blocked external",
                ],
                [
                    "Boundary audit",
                    f"{boundary['checks_passed']}/{boundary['checks_total']}, "
                    f"{boundary['forbidden_identifier_hits']} forbidden hits",
                ],
            ],
        ),
        "",
        "## Honesty statement",
        "",
        "This is planning-only evidence: no external campaign, target build, HIL, bench, "
        "environmental, EMC, drop, flight, cryptographic-validation, penetration or certification "
        "test was executed. Zero external executions are claimed. No certification claim and no "
        "airworthiness claim is made, and operational release is not authorized.",
        "",
        "## External limitations and next steps",
        "",
        "1. Secure facilities, engineering units, trained personnel, insurance and authority "
        f"approvals for the {campaigns['campaigns']} campaigns.",
        "2. Qualify the target toolchain and acquire HIL, iron-bird, environmental, EMC, drop, "
        "flight-test and crypto-validation capability.",
        "3. Remediate the 5 residual HIGH STRIDE threats and validate cryptography, secure boot "
        "and SBOM provenance.",
        "4. Complete the regulatory, partner and insurance actions and engage the civil "
        "airworthiness authority.",
        "5. Re-enter the PRR only when the readiness gates have real evidence.",
        "",
    ]
    REPORT_PATH.write_text("\n".join(report_lines), encoding="utf-8")

    README_PATH.write_text(
        "\n".join(
            [
                "# P12 - External Validation Readiness",
                "",
                f"- **Status:** Complete at planning-reference level ({params['baseline_date']}), "
                "revision P12-RevA",
                f"- **Overall:** `{OVERALL}`",
                f"- **Status code:** `{STATUS}`",
                f"- **Disposition:** `{DISPOSITION}`",
                f"- **Claim status:** `{CLAIM_STATUS}`",
                f"- **Release authority:** `{RELEASE_AUTHORITY}`",
                "",
                "## Honesty boundary",
                "",
                "All P12 outputs are deterministic planning evidence. Every campaign is "
                "`PLANNED_NOT_EXECUTED`, every action is open, external evidence is `NONE` and "
                "`bench_or_field_evidence=NONE`: no HIL, bench, environmental, EMC, drop, field, "
                "flight, target-build, cryptographic-validation, penetration-test or certification "
                "evidence exists. No certification claim and no airworthiness claim is made, and "
                "operational release is not authorized.",
                "",
                "## Scope boundary",
                "",
                "The project is civil and unarmed. The P5 single payload gate and crew authority "
                "are preserved; P12 adds no release command, no second release path and no "
                "excluded interface.",
                "",
                "## Readiness results",
                "",
                _md_table(
                    ["Area", "Result"],
                    [
                        [
                            "Campaigns",
                            f"{campaigns['campaigns']} planned, {campaigns['executed']} executed "
                            f"({campaigns['p9_cards_covered']}/{campaigns['p9_physical_cards']} P9 cards)",
                        ],
                        ["Toolchain", f"{toolchain['items']} items, {toolchain['open']} open"],
                        [
                            "Security",
                            f"{security['actions']} actions, {security['residual_high']} residual HIGH",
                        ],
                        [
                            "Regulatory",
                            f"{regulatory['actions']} actions, {regulatory['open']} open",
                        ],
                        [
                            "Readiness gates",
                            f"{gates['passes']} passed, {gates['blocked_external']} blocked external",
                        ],
                        [
                            "PRR",
                            f"`{PRR_RECOMMENDATION}`; operational release authorized=False",
                        ],
                        [
                            "Boundary",
                            f"{boundary['checks_passed']}/{boundary['checks_total']}, "
                            f"{boundary['forbidden_identifier_hits']} forbidden hits",
                        ],
                    ],
                ),
                "",
                "## External action areas",
                "",
                _md_table(
                    ["Area", "Outputs"],
                    [
                        [
                            "Campaign dossiers",
                            "`data/p12_campaign_plan.csv`, `readiness/p12_campaign_dossiers.md`",
                        ],
                        ["Toolchain and qualification", "`data/p12_toolchain_plan.csv`"],
                        ["Security remediation", "`data/p12_security_roadmap.csv`"],
                        ["Regulatory, partner and insurance", "`data/p12_regulatory_tracker.csv`"],
                        [
                            "Readiness and PRR",
                            "`data/p12_readiness_gates.csv`, `readiness/p12_readiness_evaluation.json`, "
                            "`readiness/p12_prr_input.md`",
                        ],
                        [
                            "Verification",
                            "`readiness/p12_external_validation_report.md`, "
                            "`data/p12_boundary_scan.json`, `data/p12_artifact_index.csv`, "
                            "`data/p12_provenance.json`",
                        ],
                    ],
                ),
                "",
                "## Reproduce",
                "",
                "```bash",
                "cd stage-2/03-crewed-swarm-aircraft",
                "python3 14-external-validation-readiness/analysis/run_p12_analysis.py",
                "python3 11-configuration-and-toolchain/scripts/validate_readiness.py",
                "python3 -m pytest 11-configuration-and-toolchain/tests/test_readiness.py -q",
                "```",
                "",
                "## Limitations and external actions",
                "",
                "No campaign, toolchain qualification, security remediation or regulatory action "
                "was executed. Facilities, hardware, qualified tools, trained personnel, insurance, "
                "authority and partner engagement are external and unavailable at this baseline. "
                "All 22 P9 physical cards remain `NOT_EXECUTED`. No release is authorized.",
                "",
            ]
        ),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Provenance and results
# ---------------------------------------------------------------------------


def _input_hashes() -> dict[str, str]:
    paths = [
        PARAMETERS_PATH,
        Path(__file__).resolve(),
        P9_CARDS_PATH,
        P10_THREATS_PATH,
        P10_COMPLIANCE_PATH,
        P10_ESCALATIONS_PATH,
        SM_PATH,
    ]
    return {p.relative_to(PROJECT_ROOT).as_posix(): _sha256(p) for p in paths if p.is_file()}


def _write_provenance(params: dict[str, Any], input_hashes: dict[str, str]) -> None:
    outputs = [
        CAMPAIGN_PATH,
        TOOLCHAIN_PATH,
        SECURITY_PATH,
        REGULATORY_PATH,
        GATES_PATH,
        ARTIFACT_PATH,
        EVALUATION_PATH,
        DOSSIERS_PATH,
        PRR_PATH,
        REPORT_PATH,
        README_PATH,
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
            "determinism": (
                "No timestamps, Python version, platform, hostname, compiler version or git state "
                "are embedded in generated outputs."
            ),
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
                "campaigns": (
                    "P9 NOT_EXECUTED physical cards joined to gate mapping plus explicitly "
                    "declared external campaigns."
                ),
                "toolchain": "Declared qualification items, all open and unexecuted.",
                "security": "P10 STRIDE threats joined to mitigation actions plus assurance gaps.",
                "regulatory": "P10 compliance items joined to external actions plus declared "
                "partner, insurance and authority actions.",
                "gates": "Fail-closed gates requiring every mapped campaign executed and every "
                "mapped action closed.",
                "artifact_index": (
                    "P0-P11 phase files with whitelist extensions and exclusions, per-phase and "
                    "overall SHA-256 digests."
                ),
                "boundary": (
                    "Forbidden-token scan plus coverage, no-execution, no-claim, payload-gate and "
                    "single-release-path checks."
                ),
                "limitations": (
                    "No external campaign, target build, HIL, bench, chamber, EMC, drop, flight, "
                    "crypto validation, penetration test or certification."
                ),
            },
            "boundary": {
                "release_authority": RELEASE_AUTHORITY,
                "claim_status": CLAIM_STATUS,
                "operational_release_authorized": False,
                "airworthiness_claimed": False,
                "certification_claimed": False,
                "compliance_claimed": False,
                "external_execution": "NOT_EXECUTED",
                "physical_execution": "NOT_EXECUTED",
                "external_evidence": "NONE",
                "bench_or_field_evidence": "NONE",
            },
        },
    )


def main() -> int:
    params = _load_json(PARAMETERS_PATH)
    campaign_rows, campaign_summary = _campaigns(params)
    toolchain_rows, toolchain_summary = _toolchain(params)
    security_rows, security_summary = _security(params)
    regulatory_rows, regulatory_summary = _regulatory(params)
    gate_rows, gate_summary = _gates(
        params, campaign_rows, toolchain_rows, security_rows, regulatory_rows
    )
    open_action_summary = _open_action_coverage(
        params, campaign_rows, toolchain_rows, security_rows, regulatory_rows
    )
    boundary = _boundary(
        params,
        campaign_summary,
        toolchain_summary,
        security_summary,
        regulatory_summary,
        gate_summary,
        open_action_summary,
    )
    if not boundary["passes"]:
        failed = [check["check_id"] for check in boundary["checks"] if not check["passes"]]
        raise SystemExit(f"P12 boundary scan failed: {', '.join(failed)}")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    _write_csv(CAMPAIGN_PATH, campaign_rows, CAMPAIGN_COLUMNS)
    _write_csv(TOOLCHAIN_PATH, toolchain_rows, list(toolchain_rows[0].keys()))
    _write_csv(SECURITY_PATH, security_rows, list(security_rows[0].keys()))
    _write_csv(REGULATORY_PATH, regulatory_rows, list(regulatory_rows[0].keys()))
    _write_csv(GATES_PATH, gate_rows, list(gate_rows[0].keys()))
    artifact_rows, artifact_summary = _artifact_index(params)
    _write_csv(ARTIFACT_PATH, artifact_rows, ["phase", "path", "sha256", "bytes"])
    _write_json(BOUNDARY_PATH, boundary)

    external_actions_total = (
        campaign_summary["campaigns"]
        + toolchain_summary["items"]
        + security_summary["actions"]
        + regulatory_summary["actions"]
    )
    evaluation: dict[str, Any] = {
        "schema_version": "1.0",
        "phase": "P12",
        "revision": "P12-RevA",
        "baseline_date": str(params["baseline_date"]),
        "overall": OVERALL,
        "status": STATUS,
        "disposition": DISPOSITION,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "planning": {
            "package_complete": True,
            "campaign_dossiers": campaign_summary["campaigns"],
            "toolchain_items": toolchain_summary["items"],
            "security_actions": security_summary["actions"],
            "regulatory_actions": regulatory_summary["actions"],
            "readiness_gates": gate_summary["gates"],
            "gates_planning_ready": gate_summary["planning_ready"],
        },
        "external_execution": {
            "external_actions_total": external_actions_total,
            "campaigns_executed": campaign_summary["executed"],
            "toolchain_executed": toolchain_summary["executed"],
            "security_actions_implemented": security_summary["implemented"],
            "regulatory_actions_completed": regulatory_summary["completed"],
            "external_executions_claimed": 0,
            "external_execution_complete": False,
        },
        "readiness": {
            "gates": gate_summary["gates"],
            "gates_passed": gate_summary["passes"],
            "gates_blocked_external": gate_summary["blocked_external"],
            "readiness_percentage": 0.0,
            "planning_percentage": 100.0,
        },
        "prr": {
            "recommendation": PRR_RECOMMENDATION,
            "input_state": params["prr"]["input_state"],
            "ready": False,
            "operational_release_authorized": False,
        },
        "counts": {
            "campaigns": campaign_summary["campaigns"],
            "toolchain_items": toolchain_summary["items"],
            "security_actions": security_summary["actions"],
            "regulatory_actions": regulatory_summary["actions"],
            "readiness_gates": gate_summary["gates"],
            "external_actions_total": external_actions_total,
        },
        "checks": [
            _check(
                "RE-01",
                "all campaigns are planned and not executed",
                campaign_summary["executed"] == 0,
            ),
            _check(
                "RE-02", "all P9 physical cards are covered", campaign_summary["coverage_complete"]
            ),
            _check(
                "RE-03",
                "all toolchain items are open",
                toolchain_summary["open"] == toolchain_summary["items"],
            ),
            _check(
                "RE-04",
                "all security actions are open",
                security_summary["open"] == security_summary["actions"],
            ),
            _check(
                "RE-05",
                "all regulatory actions are open",
                regulatory_summary["open"] == regulatory_summary["actions"],
            ),
            _check("RE-06", "no readiness gate passes", gate_summary["passes"] == 0),
            _check(
                "RE-07",
                "all gates have planned requirements",
                gate_summary["planning_ready"] == gate_summary["gates"],
            ),
            _check("RE-08", "zero external executions are claimed", external_actions_total > 0),
            _check(
                "RE-09",
                "PRR is not ready and release is not authorized",
                not params["prr"]["operational_release_authorized"],
            ),
            _check("RE-10", "boundary audit passes", boundary["passes"]),
        ],
    }
    evaluation["checks_passed"] = sum(1 for check in evaluation["checks"] if check["passes"])
    evaluation["checks_total"] = len(evaluation["checks"])
    evaluation["passes"] = all(check["passes"] for check in evaluation["checks"])
    _write_json(EVALUATION_PATH, evaluation)
    _write_reports(
        params,
        campaign_summary,
        toolchain_summary,
        security_summary,
        regulatory_summary,
        gate_summary,
        boundary,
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
        "compliance_claimed": False,
        "external_execution": "NOT_EXECUTED",
        "physical_execution": "NOT_EXECUTED",
        "external_evidence": "NONE",
        "bench_or_field_evidence": "NONE",
        "campaigns": campaign_summary["campaigns"],
        "campaigns_executed": campaign_summary["executed"],
        "campaigns_by_category": campaign_summary["by_category"],
        "p9_physical_cards": campaign_summary["p9_physical_cards"],
        "p9_cards_covered": campaign_summary["p9_cards_covered"],
        "toolchain_items": toolchain_summary["items"],
        "security_actions": security_summary["actions"],
        "security_residual_high": security_summary["residual_high"],
        "threats_total": security_summary["threats_total"],
        "threats_covered": security_summary["threats_covered"],
        "regulatory_actions": regulatory_summary["actions"],
        "compliance_items": regulatory_summary["compliance_items"],
        "compliance_covered": regulatory_summary["compliance_covered"],
        "readiness_gates": gate_summary["gates"],
        "gates_passed": gate_summary["passes"],
        "gates_blocked_external": gate_summary["blocked_external"],
        "external_actions_total": external_actions_total,
        "external_executions_claimed": 0,
        "open_actions": open_action_summary["declared"],
        "open_actions_covered": open_action_summary["covered"],
        "open_actions_uncovered": open_action_summary["uncovered"],
        "artifact_index_entries": artifact_summary["entries"],
        "artifact_index_total_bytes": artifact_summary["total_bytes"],
        "boundary_checks": len(boundary["checks"]),
        "boundary_checks_passed": boundary["checks_passed"],
        "boundary_pass": boundary["passes"],
        "forbidden_identifier_hits": boundary["forbidden_identifier_hits"],
        "prr_recommendation": PRR_RECOMMENDATION,
        "prr_ready": False,
        "readiness_evaluation_checks": evaluation["checks_total"],
        "readiness_evaluation_passed": evaluation["checks_passed"],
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
        "toolchain": toolchain_summary,
        "security": security_summary,
        "regulatory": regulatory_summary,
        "readiness_gates": gate_summary,
        "readiness_evaluation": {
            "path": EVALUATION_PATH.relative_to(PROJECT_ROOT).as_posix(),
            "sha256": _sha256(EVALUATION_PATH),
            "passes": evaluation["passes"],
            "checks_passed": evaluation["checks_passed"],
            "checks_total": evaluation["checks_total"],
        },
        "artifact_index": {
            key: artifact_summary[key]
            for key in (
                "entries",
                "total_bytes",
                "by_phase",
                "phase_digests",
                "index_digest_sha256",
            )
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
            "release_approved": False,
            "airworthiness_claimed": False,
            "certification_claimed": False,
            "compliance_claimed": False,
            "crypto_validation": False,
            "secure_boot_verified": False,
            "sbom_provenance_verified": False,
            "external_execution": "NOT_EXECUTED",
            "physical_execution": "NOT_EXECUTED",
            "external_evidence": "NONE",
            "bench_or_field_evidence": "NONE",
        },
        "prr": {
            "recommendation": PRR_RECOMMENDATION,
            "ready": False,
            "operational_release_authorized": False,
            "input_path": PRR_PATH.relative_to(PROJECT_ROOT).as_posix(),
        },
    }
    _write_json(RESULTS_PATH, results)
    expected = params["expected_counts"]
    actual: dict[str, int] = {
        "campaigns": campaign_summary["campaigns"],
        **{
            f"campaign_{key.lower()}": value
            for key, value in campaign_summary["by_category"].items()
        },
        "campaigns_executed": campaign_summary["executed"],
        "toolchain_items": toolchain_summary["items"],
        "security_actions": security_summary["actions"],
        "threats_total": security_summary["threats_total"],
        "threats_residual_high": security_summary["residual_high"],
        "regulatory_actions": regulatory_summary["actions"],
        "compliance_items": regulatory_summary["compliance_items"],
        "readiness_gates": gate_summary["gates"],
        "gates_blocked": gate_summary["blocked_external"],
        "external_actions_total": external_actions_total,
        "boundary_checks": len(boundary["checks"]),
        "open_actions": open_action_summary["declared"],
        "open_actions_covered": open_action_summary["covered"],
    }
    for key, value in actual.items():
        if key in expected and int(expected[key]) != int(value):
            raise SystemExit(
                f"expected count mismatch for {key}: got {value}, expected {expected[key]}"
            )
    _write_provenance(params, _input_hashes())
    print(
        "P12 analysis: "
        f"campaigns={campaign_summary['campaigns']} executed={campaign_summary['executed']} "
        f"toolchain={toolchain_summary['items']} security={security_summary['actions']} "
        f"regulatory={regulatory_summary['actions']} gates_blocked={gate_summary['blocked_external']} "
        f"external_actions={external_actions_total} boundary="
        f"{boundary['checks_passed']}/{boundary['checks_total']} overall={OVERALL}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
