#!/usr/bin/env python3
"""Generate the P12 external-validation readiness package.

P12 is deterministic, Python standard-library only, and consumes the committed
P0-P11 baseline. It plans - and never executes - the external work that remains:
one campaign dossier per P9 NOT_EXECUTED physical card, a target toolchain and
qualified-tool plan, a security remediation roadmap, a regulatory/partner/
insurance action tracker, and a fail-closed readiness-gate matrix.

Every result is planning evidence only. No HIL, bench, environmental, EMC,
drop, field, target-build, cryptographic-validation, certification,
compliance or operational-release claim is made, and the P5 single placement
gate remains the only release path.
"""

from __future__ import annotations

import csv
import hashlib
import html
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Sequence

P12_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = P12_DIR.parent
DATA_DIR = P12_DIR / "data"
PLOTS_DIR = P12_DIR / "plots"
VERIFICATION_DIR = P12_DIR / "verification"
READINESS_DIR = P12_DIR / "readiness"
RELEASE_DIR = P12_DIR / "release"
SUMMARY_PATH = PROJECT_ROOT / "12-results-and-evidence/p12/p12_external_validation_summary.md"

PARAMETERS_PATH = DATA_DIR / "p12_parameters.json"
CATALOG_PATH = DATA_DIR / "p12_action_catalog.json"
RESULTS_PATH = DATA_DIR / "p12_analysis_results.json"
PROVENANCE_PATH = DATA_DIR / "p12_provenance.json"
BOUNDARY_PATH = DATA_DIR / "p12_boundary_scan.json"
ARTIFACT_INDEX_PATH = DATA_DIR / "p12_artifact_index.csv"
CAMPAIGN_PLAN_PATH = DATA_DIR / "p12_campaign_plan.csv"
CAMPAIGN_READINESS_PATH = DATA_DIR / "p12_campaign_readiness.json"
TOOLCHAIN_PLAN_PATH = DATA_DIR / "p12_toolchain_plan.csv"
SECURITY_ROADMAP_PATH = DATA_DIR / "p12_security_roadmap.csv"
REGULATORY_ACTIONS_PATH = DATA_DIR / "p12_regulatory_actions.csv"
READINESS_GATES_PATH = DATA_DIR / "p12_readiness_gates.csv"
READINESS_EVALUATION_PATH = DATA_DIR / "p12_readiness_evaluation.json"
MANIFEST_PATH = RELEASE_DIR / "p12_release_manifest.json"
EXTERNAL_VALIDATION_REPORT_PATH = VERIFICATION_DIR / "p12_external_validation_report.md"
READINESS_REPORT_PATH = READINESS_DIR / "p12_readiness_report.md"

P9_CARDS_PATH = PROJECT_ROOT / "09-verification-and-validation/data/p9_test_cards.csv"
P9_RESULTS_PATH = PROJECT_ROOT / "09-verification-and-validation/data/p9_analysis_results.json"
P9_COVERAGE_PATH = PROJECT_ROOT / "09-verification-and-validation/data/p9_requirement_coverage.csv"
P10_SAFETY_PATH = (
    PROJECT_ROOT / "10-safety-security-and-compliance/data/p10_safety_requirements.csv"
)
P10_GAPS_PATH = PROJECT_ROOT / "10-safety-security-and-compliance/data/p10_external_gaps.csv"
P10_THREATS_PATH = PROJECT_ROOT / "10-safety-security-and-compliance/data/p10_threat_model.csv"
P10_ESCALATIONS_PATH = (
    PROJECT_ROOT / "10-safety-security-and-compliance/data/p10_risk_escalation.csv"
)
P10_RELEASE_PATH = PROJECT_ROOT / "10-safety-security-and-compliance/data/p10_release_checklist.csv"
P10_COMPLIANCE_PATH = (
    PROJECT_ROOT / "10-safety-security-and-compliance/data/p10_compliance_roadmap.csv"
)
P10_BOUNDARY_PATH = PROJECT_ROOT / "10-safety-security-and-compliance/data/p10_boundary_scan.json"
P11_RESULTS_PATH = PROJECT_ROOT / "13-assurance-hardening/data/p11_analysis_results.json"
P11_MANIFEST_PATH = PROJECT_ROOT / "13-assurance-hardening/release/p11_release_manifest.json"
P11_BOUNDARY_PATH = PROJECT_ROOT / "13-assurance-hardening/data/p11_boundary_scan.json"
RISK_REGISTER_PATH = PROJECT_ROOT / "00-program-management/risk-register/risk_register.md"
FIRMWARE_ROOT_REL = "05-embedded-control-and-avionics/firmware"

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
STATUS = "HOST_REFERENCE_PLANNING_ONLY_NOT_EXECUTED"
DISPOSITION = "EXTERNAL_VALIDATION_READINESS_PACKAGE_COMPLETE_EXECUTION_BLOCKED"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_COMPLIANCE_CLAIM"
P12_REVISION = "P12-RevA"
P12_TEST_COUNT = 18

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
FORBIDDEN_IDENTIFIER_RE = re.compile(
    rf"(?:^|[._-])({'|'.join(''.join(parts) for parts in _FORBIDDEN_FRAGMENTS)})(?:[._-]|$)",
    re.IGNORECASE,
)
_BACKTICK_RE = re.compile(r"(?<!`)`([^`\n]+)`(?!`)")

CAMPAIGN_COLUMNS = [
    "campaign_id",
    "card_id",
    "category",
    "title",
    "requirement_ids",
    "status",
    "readiness",
    "objective",
    "local_evidence",
    "facility",
    "article",
    "instrumentation",
    "personnel",
    "approvals",
    "data_package",
    "entry_criteria",
    "exit_criteria",
    "abort_criteria",
    "dependencies",
    "risk_ids",
    "linked_gap_ids",
    "linked_toolchain_ids",
    "execution_claim",
]
TOOLCHAIN_COLUMNS = [
    "item_id",
    "area",
    "current_state",
    "target_requirement",
    "acceptance_evidence",
    "dependencies",
    "linked_gap_ids",
    "linked_risk_ids",
    "status",
    "execution_claim",
]
SECURITY_COLUMNS = [
    "action_id",
    "threat_ids",
    "area",
    "current_control",
    "required_action",
    "acceptance_evidence",
    "priority",
    "dependencies",
    "linked_risk_ids",
    "status",
    "execution_claim",
]
REGULATORY_COLUMNS = [
    "action_id",
    "action_type",
    "category",
    "area",
    "action",
    "owner",
    "prerequisites",
    "acceptance_evidence",
    "source_gap_ids",
    "linked_campaign_ids",
    "linked_toolchain_ids",
    "linked_risk_ids",
    "status",
    "execution_claim",
]
GATE_COLUMNS = [
    "gate_id",
    "gate",
    "required",
    "current",
    "status",
    "evidence",
    "blocking_reason",
]
ARTIFACT_COLUMNS = ["phase", "path", "sha256", "bytes"]

CATEGORY_EVIDENCE: dict[str, tuple[str, ...]] = {
    "HIL": (
        "05-embedded-control-and-avionics/firmware/reports/host_verification.md",
        "08-payload-and-cyber-security/verification/p8_verification_report.md",
        "13-assurance-hardening/bridge/p11_sil_bridge_report.md",
    ),
    "BENCH": (
        "03-mechanical-design-and-manufacturing/README.md",
        "04-power-and-energy/README.md",
        "08-payload-and-cyber-security/verification/p8_verification_report.md",
    ),
    "ENVIRONMENTAL": (
        "03-mechanical-design-and-manufacturing/README.md",
        "04-power-and-energy/thermal/thermal_analysis_report.md",
    ),
    "EMC": ("02-architecture/emc/emc_applicability_matrix.md",),
    "DROP": (
        "03-mechanical-design-and-manufacturing/structural/structural_analysis_report.md",
        "08-payload-and-cyber-security/payload/retention_and_inverted_release.md",
    ),
    "FIELD": (
        "06-perception-and-autonomy/README.md",
        "07-mission-comms-and-hmi/README.md",
        "08-payload-and-cyber-security/README.md",
    ),
}


# ---------------------------------------------------------------------------
# Generic helpers
# ---------------------------------------------------------------------------


def _forbidden_hits(text: str) -> list[str]:
    return sorted({match.group(0) for match in FORBIDDEN_IDENTIFIER_RE.finditer(text)})


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _load_json(path: Path) -> dict[str, Any]:
    loaded: object = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise TypeError(f"{path} does not contain a JSON object")
    return loaded


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def _write_csv(path: Path, rows: Sequence[dict[str, Any]], columns: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(columns), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({column: _csv_value(row.get(column, "")) for column in columns})


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _csv_value(value: Any) -> Any:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (list, tuple)):
        return "; ".join(str(item) for item in value)
    return value


def _bool(value: bool) -> str:
    return "true" if value else "false"


def _split_tokens(value: str) -> list[str]:
    return [token.strip() for token in value.split(";") if token.strip()]


def _sorted_ids(values: Sequence[str] | set[str]) -> list[str]:
    def key(value: str) -> tuple[str, int, str]:
        match = re.search(r"(\d+)$", value)
        if match:
            return (re.sub(r"\d+$", "", value), int(match.group(1)), value)
        return (value, 0, value)

    return sorted(set(values), key=key)


def _join(values: Sequence[str]) -> str:
    return "; ".join(values)


def _campaign_id(token: str) -> str:
    return token if token.startswith("P12-") else f"P12-{token}"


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
    paths = [
        PARAMETERS_PATH,
        CATALOG_PATH,
        Path(__file__).resolve(),
        P9_CARDS_PATH,
        P9_RESULTS_PATH,
        P9_COVERAGE_PATH,
        P10_SAFETY_PATH,
        P10_GAPS_PATH,
        P10_THREATS_PATH,
        P10_ESCALATIONS_PATH,
        P10_RELEASE_PATH,
        P10_COMPLIANCE_PATH,
        P10_BOUNDARY_PATH,
        P11_RESULTS_PATH,
        P11_MANIFEST_PATH,
        P11_BOUNDARY_PATH,
        RISK_REGISTER_PATH,
    ]
    return {
        path.relative_to(PROJECT_ROOT).as_posix(): _sha256(path) for path in paths if path.is_file()
    }


# ---------------------------------------------------------------------------
# Loaders
# ---------------------------------------------------------------------------


def _load_inputs() -> dict[str, Any]:
    return {
        "cards": _read_csv(P9_CARDS_PATH),
        "p9_results": _load_json(P9_RESULTS_PATH),
        "p9_coverage": _read_csv(P9_COVERAGE_PATH),
        "safety": _read_csv(P10_SAFETY_PATH),
        "gaps": _read_csv(P10_GAPS_PATH),
        "threats": _read_csv(P10_THREATS_PATH),
        "escalations": _read_csv(P10_ESCALATIONS_PATH),
        "release": _read_csv(P10_RELEASE_PATH),
        "compliance": _read_csv(P10_COMPLIANCE_PATH),
        "p10_boundary": _load_json(P10_BOUNDARY_PATH),
        "p11_results": _load_json(P11_RESULTS_PATH),
        "p11_manifest": _load_json(P11_MANIFEST_PATH),
        "p11_boundary": _load_json(P11_BOUNDARY_PATH),
    }


def _physical_cards(cards: Sequence[dict[str, str]]) -> list[dict[str, str]]:
    physical = [card for card in cards if card.get("status") == "NOT_EXECUTED"]
    if len(physical) != 28:
        raise SystemExit(f"expected 28 NOT_EXECUTED P9 cards, got {len(physical)}")
    return physical


def _card_risk_ids(
    card_id: str, safety_rows: Sequence[dict[str, str]], extra: Sequence[str]
) -> list[str]:
    risks: set[str] = set(extra)
    for row in safety_rows:
        if card_id in _split_tokens(row.get("p9_physical_cards", "")):
            risks.update(
                token
                for token in _split_tokens(row.get("risk_ids", ""))
                if token.startswith("RISK-")
            )
    return _sorted_ids(risks)


# ---------------------------------------------------------------------------
# Campaign dossiers
# ---------------------------------------------------------------------------


def _build_campaigns(
    params: dict[str, Any], catalog: dict[str, Any], inputs: dict[str, Any]
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    policy = params["campaign_policy"]
    category_order = [str(item) for item in policy["category_order"]]
    order_map = {category: index for index, category in enumerate(category_order)}
    expected_by_category = {
        str(key): int(value) for key, value in policy["expected_by_category"].items()
    }
    gap_categories = {
        str(key): [str(item) for item in value]
        for key, value in policy["category_gap_categories"].items()
    }
    default_risks = {
        str(key): [str(item) for item in value]
        for key, value in policy["category_default_risk_ids"].items()
    }
    metadata_all = catalog["campaigns"]
    gaps = inputs["gaps"]
    safety = inputs["safety"]
    physical = _physical_cards(inputs["cards"])
    counts = Counter(card["category"] for card in physical)
    if dict(counts) != expected_by_category:
        raise SystemExit(
            f"P9 physical-card categories changed: {dict(counts)} != {expected_by_category}"
        )
    rows: list[dict[str, Any]] = []
    for card in physical:
        card_id = card["card_id"]
        category = card["category"]
        metadata = metadata_all.get(card_id)
        if not isinstance(metadata, dict):
            raise SystemExit(f"missing P12 campaign metadata for {card_id}")
        extra = [str(item) for item in metadata.get("extra_risk_ids", [])]
        risk_ids = _card_risk_ids(card_id, safety, extra)
        if not risk_ids:
            risk_ids = _sorted_ids(default_risks[category])
        linked_gaps = _sorted_ids(
            [gap["gap_id"] for gap in gaps if gap.get("category") in gap_categories[category]]
        )
        local_evidence = [
            f"09-verification-and-validation/procedures/p9_physical_test_procedures.md ({card_id})",
            *CATEGORY_EVIDENCE[category],
            "12-results-and-evidence/p11/p11_assurance_summary.md",
        ]
        rows.append(
            {
                "campaign_id": f"P12-{card_id}",
                "card_id": card_id,
                "category": category,
                "title": card["title"],
                "requirement_ids": _join(_split_tokens(card["requirement_ids"])),
                "status": str(policy["status"]),
                "readiness": str(policy["readiness"]),
                "objective": str(metadata["objective"]),
                "local_evidence": "; ".join(local_evidence),
                "facility": str(metadata["facility"]),
                "article": str(metadata["article"]),
                "instrumentation": str(metadata["instrumentation"]),
                "personnel": str(metadata["personnel"]),
                "approvals": str(metadata["approvals"]),
                "data_package": str(metadata["data_package"]),
                "entry_criteria": card["preconditions"],
                "exit_criteria": card["pass_criteria"],
                "abort_criteria": card["abort_criteria"],
                "dependencies": str(metadata["dependencies"]),
                "risk_ids": _join(risk_ids),
                "linked_gap_ids": _join(linked_gaps),
                "linked_toolchain_ids": _join([str(item) for item in metadata["toolchain_ids"]]),
                "execution_claim": False,
            }
        )
    rows.sort(key=lambda row: (order_map[str(row["category"])], str(row["card_id"])))
    by_category = Counter(str(row["category"]) for row in rows)
    summary: dict[str, Any] = {
        "total": len(rows),
        "by_category": {category: by_category.get(category, 0) for category in category_order},
        "by_status": {str(policy["status"]): len(rows)},
        "by_readiness": {str(policy["readiness"]): len(rows)},
        "executed": 0,
        "execution_claim_count": 0,
        "approvals_present": sum(1 for row in rows if str(row["approvals"]).strip()),
        "pass_criteria_present": sum(1 for row in rows if str(row["exit_criteria"]).strip()),
        "abort_criteria_present": sum(1 for row in rows if str(row["abort_criteria"]).strip()),
        "requirement_ids": _sorted_ids(
            [token for row in rows for token in _split_tokens(str(row["requirement_ids"]))]
        ),
        "risk_ids": _sorted_ids(
            [token for row in rows for token in _split_tokens(str(row["risk_ids"]))]
        ),
        "gap_ids": _sorted_ids(
            [token for row in rows for token in _split_tokens(str(row["linked_gap_ids"]))]
        ),
        "toolchain_ids": _sorted_ids(
            [token for row in rows for token in _split_tokens(str(row["linked_toolchain_ids"]))]
        ),
        "card_ids": [str(row["card_id"]) for row in rows],
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Toolchain plan
# ---------------------------------------------------------------------------


def _build_toolchain(catalog: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for item in catalog["toolchain_items"]:
        rows.append(
            {
                "item_id": item["item_id"],
                "area": item["area"],
                "current_state": item["current_state"],
                "target_requirement": item["target_requirement"],
                "acceptance_evidence": item["acceptance_evidence"],
                "dependencies": item["dependencies"],
                "linked_gap_ids": _join(_sorted_ids(item["linked_gap_ids"])),
                "linked_risk_ids": _join(_sorted_ids(item["linked_risk_ids"])),
                "status": item["status"],
                "execution_claim": bool(item["execution_claim"]),
            }
        )
    summary = {
        "total": len(rows),
        "by_status": dict(sorted(Counter(str(row["status"]) for row in rows).items())),
        "execution_claim_count": sum(1 for row in rows if row["execution_claim"]),
        "item_ids": [str(row["item_id"]) for row in rows],
        "gap_ids": _sorted_ids(
            [token for row in rows for token in _split_tokens(str(row["linked_gap_ids"]))]
        ),
        "risk_ids": _sorted_ids(
            [token for row in rows for token in _split_tokens(str(row["linked_risk_ids"]))]
        ),
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Security roadmap
# ---------------------------------------------------------------------------


def _build_security(
    params: dict[str, Any], catalog: dict[str, Any], inputs: dict[str, Any]
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    policy = params["security_policy"]
    threat_rows = inputs["threats"]
    known_threats = {row["threat_id"] for row in threat_rows}
    external_validation = {
        row["threat_id"]
        for row in threat_rows
        if row.get("external_validation_required", "").lower() == "true"
    }
    residual_high = {
        row["threat_id"]
        for row in threat_rows
        if row.get("residual_risk_band") in {"HIGH", "CRITICAL"}
    }
    expected_high = {str(item) for item in policy["residual_high_threat_ids"]}
    if residual_high != expected_high:
        raise SystemExit(f"P10 residual HIGH/CRITICAL threat set changed: {sorted(residual_high)}")
    rows: list[dict[str, Any]] = []
    for action in catalog["security_actions"]:
        threat_ids = [str(item) for item in action["threat_ids"]]
        unknown = sorted(set(threat_ids) - known_threats)
        if unknown:
            raise SystemExit(f"{action['action_id']} references unknown threats: {unknown}")
        rows.append(
            {
                "action_id": action["action_id"],
                "threat_ids": _join(_sorted_ids(threat_ids)),
                "area": action["area"],
                "current_control": action["current_control"],
                "required_action": action["required_action"],
                "acceptance_evidence": action["acceptance_evidence"],
                "priority": action["priority"],
                "dependencies": action["dependencies"],
                "linked_risk_ids": _join(_sorted_ids(action["linked_risk_ids"])),
                "status": action["status"],
                "execution_claim": bool(action["execution_claim"]),
            }
        )
    covered = {token for row in rows for token in _split_tokens(str(row["threat_ids"]))}
    summary = {
        "total": len(rows),
        "by_priority": dict(sorted(Counter(str(row["priority"]) for row in rows).items())),
        "by_status": dict(sorted(Counter(str(row["status"]) for row in rows).items())),
        "covered_threat_ids": _sorted_ids(covered),
        "threat_coverage_count": len(covered),
        "all_threats_covered": covered == known_threats,
        "residual_high_threat_ids": _sorted_ids(residual_high),
        "residual_high_covered": residual_high.issubset(covered),
        "external_validation_threat_ids": _sorted_ids(external_validation),
        "external_validation_covered": external_validation.issubset(covered),
        "execution_claim_count": sum(1 for row in rows if row["execution_claim"]),
        "action_ids": [str(row["action_id"]) for row in rows],
        "risk_ids": _sorted_ids(
            [token for row in rows for token in _split_tokens(str(row["linked_risk_ids"]))]
        ),
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Regulatory, partner and insurance tracker
# ---------------------------------------------------------------------------


def _build_regulatory(
    catalog: dict[str, Any],
    inputs: dict[str, Any],
    campaign_summary: dict[str, Any],
    toolchain_summary: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    gap_ids = {row["gap_id"] for row in inputs["gaps"]}
    campaign_ids = {f"P12-{card_id}" for card_id in campaign_summary["card_ids"]}
    toolchain_ids = set(toolchain_summary["item_ids"])
    rows: list[dict[str, Any]] = []
    covered_gaps: list[str] = []
    for action in catalog["regulatory_actions"]:
        source_gaps = _sorted_ids([str(item) for item in action["source_gap_ids"]])
        unknown_gaps = sorted(set(source_gaps) - gap_ids)
        if unknown_gaps:
            raise SystemExit(
                f"{action['action_id']} references unknown external gaps: {unknown_gaps}"
            )
        linked_campaigns = _sorted_ids(
            [_campaign_id(str(item)) for item in action["linked_campaign_ids"]]
        )
        unknown_campaigns = sorted(set(linked_campaigns) - campaign_ids)
        if unknown_campaigns:
            raise SystemExit(
                f"{action['action_id']} references unknown campaigns: {unknown_campaigns}"
            )
        linked_toolchain = _sorted_ids([str(item) for item in action["linked_toolchain_ids"]])
        unknown_toolchain = sorted(set(linked_toolchain) - toolchain_ids)
        if unknown_toolchain:
            raise SystemExit(
                f"{action['action_id']} references unknown toolchain items: {unknown_toolchain}"
            )
        covered_gaps.extend(source_gaps)
        rows.append(
            {
                "action_id": action["action_id"],
                "action_type": action["action_type"],
                "category": action["category"],
                "area": action["area"],
                "action": action["action"],
                "owner": action["owner"],
                "prerequisites": action["prerequisites"],
                "acceptance_evidence": action["acceptance_evidence"],
                "source_gap_ids": _join(source_gaps),
                "linked_campaign_ids": _join(linked_campaigns),
                "linked_toolchain_ids": _join(linked_toolchain),
                "linked_risk_ids": _join(_sorted_ids(action["linked_risk_ids"])),
                "status": action["status"],
                "execution_claim": bool(action["execution_claim"]),
            }
        )
    gap_counter = Counter(covered_gaps)
    duplicates = sorted(gap for gap, count in gap_counter.items() if count > 1)
    uncovered = sorted(gap_ids - set(covered_gaps))
    by_type = Counter(str(row["action_type"]) for row in rows)
    summary = {
        "total": len(rows),
        "by_action_type": dict(sorted(by_type.items())),
        "gap_domain_count": by_type.get("P10_EXTERNAL_GAP", 0),
        "programme_count": by_type.get("PROGRAMME_ACTION", 0),
        "by_category": dict(sorted(Counter(str(row["category"]) for row in rows).items())),
        "by_status": dict(sorted(Counter(str(row["status"]) for row in rows).items())),
        "source_gap_ids": _sorted_ids(covered_gaps),
        "gap_coverage_count": len(set(covered_gaps)),
        "duplicate_gap_ids": duplicates,
        "uncovered_gap_ids": uncovered,
        "all_gaps_covered_once": not duplicates and not uncovered,
        "execution_claim_count": sum(1 for row in rows if row["execution_claim"]),
        "action_ids": [str(row["action_id"]) for row in rows],
        "linked_campaign_ids": _sorted_ids(
            [token for row in rows for token in _split_tokens(str(row["linked_campaign_ids"]))]
        ),
        "linked_toolchain_ids": _sorted_ids(
            [token for row in rows for token in _split_tokens(str(row["linked_toolchain_ids"]))]
        ),
        "risk_ids": _sorted_ids(
            [token for row in rows for token in _split_tokens(str(row["linked_risk_ids"]))]
        ),
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Readiness gates and evaluation
# ---------------------------------------------------------------------------


def _build_readiness(
    params: dict[str, Any],
    campaign_summary: dict[str, Any],
    toolchain_summary: dict[str, Any],
    security_summary: dict[str, Any],
    regulatory_summary: dict[str, Any],
    boundary: dict[str, Any],
    index_summary: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, Any]]:
    policy = params["readiness_policy"]
    planning = str(policy["planning_blocked"])
    pass_reference = str(policy["pass_reference"])
    external_blocked = str(policy["external_blocked"])
    approvals_complete = (
        campaign_summary["approvals_present"] == campaign_summary["total"]
        and campaign_summary["pass_criteria_present"] == campaign_summary["total"]
        and campaign_summary["abort_criteria_present"] == campaign_summary["total"]
    )
    execution_claims = (
        int(campaign_summary["execution_claim_count"])
        + int(toolchain_summary["execution_claim_count"])
        + int(security_summary["execution_claim_count"])
        + int(regulatory_summary["execution_claim_count"])
    )
    external_ids = {str(item) for item in regulatory_summary["action_ids"]}
    evidence_ready = bool(index_summary["entries"]) and boundary.get("passes") is True
    gates: list[dict[str, Any]] = [
        {
            "gate_id": "P12-G1",
            "gate": "HIL/bench/environmental/EMC/drop/field campaign dossier",
            "required": "All 28 P9 NOT_EXECUTED physical cards covered once with facility, article, instrumentation, personnel, approvals, data package and pass/abort criteria.",
            "current": f"{campaign_summary['total']}/28 campaigns planned; 0 executed; approvals complete={approvals_complete}.",
            "status": planning,
            "evidence": "p12_campaign_plan.csv; p12_campaign_readiness.json",
            "blocking_reason": "Hardware, engineering units, laboratories, trained crew, insurance and regulatory approvals are external.",
        },
        {
            "gate_id": "P12-G2",
            "gate": "Target toolchain, qualified tools and full-SIL capability",
            "required": "TC-01..TC-12 cover CAD/FEA/slicer, ARM target build, coverage, HIL, physics simulation, EMC, environmental, battery, crypto and human-factors/independent review.",
            "current": f"{toolchain_summary['total']}/12 items planned; 0 executed.",
            "status": planning,
            "evidence": "p12_toolchain_plan.csv",
            "blocking_reason": "Target hardware, qualified tools, licensed CAD/FEA/simulation environments and accredited laboratories are not available locally.",
        },
        {
            "gate_id": "P12-G3",
            "gate": "Security remediation and independent penetration test",
            "required": "All 18 P10 threats, including the 5 residual HIGH threats, covered by target security actions.",
            "current": (
                f"{security_summary['total']} security actions; threats covered="
                f"{security_summary['threat_coverage_count']}/18; residual HIGH covered="
                f"{security_summary['residual_high_covered']}; 0 implemented."
            ),
            "status": planning,
            "evidence": "p12_security_roadmap.csv",
            "blocking_reason": "Target secure boot/update, secure element/HSM, validated cryptography and independent penetration testing are external.",
        },
        {
            "gate_id": "P12-G4",
            "gate": "Regulatory, partner and insurance actions",
            "required": "All 33 P10 external gaps covered by tracked actions with owners, prerequisites and acceptance evidence.",
            "current": (
                f"{regulatory_summary['total']} actions ("
                f"{regulatory_summary['gap_domain_count']} gap-domain + "
                f"{regulatory_summary['programme_count']} programme); "
                f"{regulatory_summary['gap_coverage_count']}/33 gaps covered; 0 completed."
            ),
            "status": planning,
            "evidence": "p12_regulatory_actions.csv",
            "blocking_reason": "Authority, laboratory, partner, insurance and site actions are external.",
        },
        {
            "gate_id": "P12-G5",
            "gate": "Independent safety review and standards route",
            "required": "An independent review action is present and linked to the safety case and machinery/functional-safety route.",
            "current": f"EXA-11 present={('EXA-11' in external_ids)}; independent review not executed.",
            "status": planning,
            "evidence": "p12_regulatory_actions.csv; 12-results-and-evidence/p10/p10_assurance_summary.md",
            "blocking_reason": "Independent reviewer and authority/partner engagement are external.",
        },
        {
            "gate_id": "P12-G6",
            "gate": "Evidence, provenance and artifact index",
            "required": "P12 source digest, baseline input hashes, core evidence hashes and deterministic summary are generated.",
            "current": f"Evidence ready={evidence_ready}; artifact index entries={index_summary['entries']}.",
            "status": pass_reference if evidence_ready else str(policy["local_blocked"]),
            "evidence": "p12_provenance.json; p12_artifact_index.csv",
            "blocking_reason": "" if evidence_ready else "P12 evidence generation is incomplete.",
        },
        {
            "gate_id": "P12-G7",
            "gate": "Product and interface boundary",
            "required": "P12 identifier scan plus P10 and P11 boundary snapshots pass with no second release path and no excluded interface.",
            "current": f"Boundary passed={boundary.get('passes')}.",
            "status": pass_reference
            if boundary.get("passes") is True
            else str(policy["local_blocked"]),
            "evidence": "p12_boundary_scan.json",
            "blocking_reason": ""
            if boundary.get("passes") is True
            else "Boundary audit did not pass.",
        },
        {
            "gate_id": "P12-G8",
            "gate": "No false execution or certification claim",
            "required": "All campaigns/actions remain planned/not executed; operational release, certification and compliance flags are false.",
            "current": f"Execution claim count={execution_claims}.",
            "status": pass_reference if execution_claims == 0 else str(policy["local_blocked"]),
            "evidence": "p12_analysis_results.json",
            "blocking_reason": ""
            if execution_claims == 0
            else "One or more P12 items incorrectly claim execution.",
        },
        {
            "gate_id": "P12-G9",
            "gate": "External execution readiness",
            "required": "All external prerequisites satisfied and authorised campaign execution completed.",
            "current": "Blocked: no HIL/bench/environmental/EMC/drop/field/target/security/regulatory execution is available in this environment.",
            "status": external_blocked,
            "evidence": "p12_campaign_plan.csv; p12_toolchain_plan.csv; p12_security_roadmap.csv; p12_regulatory_actions.csv",
            "blocking_reason": "Requires hardware, facilities, trained personnel, approvals, insurance and industry/authority partners.",
        },
        {
            "gate_id": "P12-G10",
            "gate": "Production/qualification readiness review input",
            "required": "External campaign results, qualification reports, pilot-production readiness and authority/insurance approvals available for PRR.",
            "current": "Blocked: PRR input is empty because zero external campaigns are executed.",
            "status": external_blocked,
            "evidence": "p12_readiness_gates.csv",
            "blocking_reason": "PRR requires externally executed evidence that does not exist at this baseline.",
        },
    ]
    gate_counter = Counter(str(gate["status"]) for gate in gates)
    checks: list[dict[str, Any]] = [
        _check("P12-C01", "campaign_count_28", campaign_summary["total"] == 28),
        _check(
            "P12-C02",
            "campaign_categories_5_8_4_3_2_6",
            campaign_summary["by_category"]
            == {
                "HIL": 5,
                "BENCH": 8,
                "ENVIRONMENTAL": 4,
                "EMC": 3,
                "DROP": 2,
                "FIELD": 6,
            },
        ),
        _check(
            "P12-C03",
            "campaign_no_execution_claim",
            campaign_summary["execution_claim_count"] == 0,
        ),
        _check("P12-C04", "campaign_approvals_present", approvals_complete),
        _check("P12-C05", "toolchain_count_12", toolchain_summary["total"] == 12),
        _check(
            "P12-C06",
            "toolchain_no_execution_claim",
            toolchain_summary["execution_claim_count"] == 0,
        ),
        _check("P12-C07", "security_count_11", security_summary["total"] == 11),
        _check(
            "P12-C08",
            "security_all_18_threats_covered",
            security_summary["all_threats_covered"],
        ),
        _check(
            "P12-C09",
            "security_residual_high_covered",
            security_summary["residual_high_covered"],
        ),
        _check(
            "P12-C10",
            "security_external_validation_threats_covered",
            security_summary["external_validation_covered"],
        ),
        _check(
            "P12-C11",
            "security_no_execution_claim",
            security_summary["execution_claim_count"] == 0,
        ),
        _check("P12-C12", "regulatory_action_count_16", regulatory_summary["total"] == 16),
        _check(
            "P12-C13",
            "regulatory_gap_domain_10",
            regulatory_summary["gap_domain_count"] == 10,
        ),
        _check(
            "P12-C14",
            "regulatory_programme_6",
            regulatory_summary["programme_count"] == 6,
        ),
        _check(
            "P12-C15",
            "regulatory_all_33_gaps_covered_once",
            regulatory_summary["all_gaps_covered_once"],
        ),
        _check(
            "P12-C16",
            "regulatory_no_execution_claim",
            regulatory_summary["execution_claim_count"] == 0,
        ),
        _check("P12-C17", "independent_review_present", "EXA-11" in external_ids),
        _check("P12-C18", "readiness_gate_count_10", len(gates) == 10),
        _check("P12-C19", "boundary_passed", boundary.get("passes") is True),
        _check(
            "P12-C20",
            "no_operational_release_certification_or_compliance_claim",
            execution_claims == 0,
        ),
        _check(
            "P12-C21",
            "external_validation_not_executed",
            campaign_summary["executed"] == 0,
        ),
        _check(
            "P12-C22",
            "readiness_gate_statuses_expected",
            gate_counter
            == {
                pass_reference: 3,
                planning: 5,
                external_blocked: 2,
            },
        ),
    ]
    evaluation: dict[str, Any] = {
        "schema_version": "1.0",
        "phase": "P12",
        "revision": P12_REVISION,
        "baseline_date": str(params["baseline_date"]),
        "status": str(params["status"]),
        "disposition": str(params["disposition"]),
        "overall": OVERALL,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "gate_counts": dict(sorted(gate_counter.items())),
        "checks": checks,
        "checks_total": len(checks),
        "checks_passed": sum(1 for check in checks if check["passes"]),
        "all_passed": all(bool(check["passes"]) for check in checks),
        "external_validation_executed": False,
        "operational_release_authorized": False,
        "certification_claimed": False,
        "compliance_claimed": False,
        "bench_or_field_evidence": "NONE",
    }
    return gates, evaluation, {"gate_counts": dict(sorted(gate_counter.items()))}


def _check(check_id: str, name: str, passes: bool) -> dict[str, Any]:
    return {
        "check_id": check_id,
        "name": name,
        "passes": bool(passes),
        "detail": "pass" if passes else "fail",
    }


# ---------------------------------------------------------------------------
# Artifact index and release manifest
# ---------------------------------------------------------------------------


def _collect_artifact_files(
    project_root: Path, phase_dirs: Sequence[str], excluded_parts: Sequence[str]
) -> list[tuple[str, Path]]:
    collected: list[tuple[str, Path]] = []
    for phase in phase_dirs:
        root = project_root / phase
        if not root.is_dir():
            continue
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            if any(part in path.parts for part in excluded_parts):
                continue
            collected.append((phase, path))
    return collected


def _build_artifact_index(
    params: dict[str, Any], project_root: Path
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cfg = params["artifact_index"]
    phases = [str(item) for item in cfg["phases"]]
    extensions = {str(item) for item in cfg["allowed_extensions"]}
    excluded = [str(item) for item in cfg["excluded_path_parts"]]
    rows: list[dict[str, Any]] = []
    for phase, path in _collect_artifact_files(project_root, phases, excluded):
        if path.suffix not in extensions:
            continue
        rows.append(
            {
                "phase": phase,
                "path": path.relative_to(project_root).as_posix(),
                "sha256": _sha256(path),
                "bytes": path.stat().st_size,
            }
        )
    rows.sort(key=lambda row: str(row["path"]))
    by_phase = Counter(str(row["phase"]) for row in rows)
    by_extension = Counter(Path(str(row["path"])).suffix for row in rows)
    phase_digests: list[dict[str, Any]] = []
    for phase in phases:
        phase_rows = [row for row in rows if row["phase"] == phase]
        digest_source = "\n".join(
            f"{row['path']}|{row['sha256']}|{row['bytes']}" for row in phase_rows
        )
        phase_digests.append(
            {
                "phase": phase,
                "entries": len(phase_rows),
                "total_bytes": sum(int(row["bytes"]) for row in phase_rows),
                "digest_sha256": _sha256_bytes(digest_source.encode("utf-8")),
            }
        )
    index_digest_source = "\n".join(f"{row['path']}|{row['sha256']}|{row['bytes']}" for row in rows)
    summary: dict[str, Any] = {
        "entries": len(rows),
        "total_bytes": sum(int(row["bytes"]) for row in rows),
        "by_phase": {phase: by_phase.get(phase, 0) for phase in phases},
        "by_extension": dict(sorted(by_extension.items())),
        "phase_digests": phase_digests,
        "index_digest_sha256": _sha256_bytes(index_digest_source.encode("utf-8")),
        "hash_algorithm": "SHA-256",
        "phases": phases,
        "allowed_extensions": sorted(extensions),
        "excluded_path_parts": excluded,
        "scope_note": str(cfg["scope_note"]),
    }
    return rows, summary


def _build_manifest(
    params: dict[str, Any],
    index_summary: dict[str, Any],
    component_summaries: dict[str, dict[str, Any]],
    artifact_index_path: Path,
    referenced_baselines: dict[str, str],
) -> dict[str, Any]:
    return {
        "schema_version": "1.0",
        "phase": "P12",
        "revision": P12_REVISION,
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
            "external_validation_executed": False,
            "physical_execution": "NOT_EXECUTED",
            "external_evidence": "NONE",
            "bench_or_field_evidence": "NONE",
        },
        "artifact_index": {
            "path": artifact_index_path.relative_to(PROJECT_ROOT).as_posix(),
            "sha256": _sha256(artifact_index_path),
            "entry_count": int(index_summary["entries"]),
            "total_bytes": int(index_summary["total_bytes"]),
            "hash_algorithm": "SHA-256",
            "index_digest_sha256": str(index_summary["index_digest_sha256"]),
            "allowed_extensions": index_summary["allowed_extensions"],
            "excluded_path_parts": index_summary["excluded_path_parts"],
            "phases": index_summary["phases"],
            "phase_digests": index_summary["phase_digests"],
            "scope_note": index_summary["scope_note"],
        },
        "referenced_baselines": [
            {"path": path, "sha256": digest}
            for path, digest in sorted(referenced_baselines.items())
        ],
        "summary": {
            "campaigns": int(component_summaries["campaigns"]["total"]),
            "campaigns_executed": int(component_summaries["campaigns"]["executed"]),
            "toolchain_items": int(component_summaries["toolchain"]["total"]),
            "security_actions": int(component_summaries["security"]["total"]),
            "regulatory_actions": int(component_summaries["regulatory"]["total"]),
            "external_gaps_covered": int(component_summaries["regulatory"]["gap_coverage_count"]),
            "readiness_gates": int(component_summaries["readiness"]["gate_count"]),
            "artifact_index_entries": int(index_summary["entries"]),
        },
        "notes": [
            "Planning-only package: no external action is executed and every campaign remains NOT_EXECUTED.",
            "The artifact index covers P0-P11 phase artifacts only and excludes this P12 package.",
            "All release, claim and external-execution flags are false.",
            "The P5 single placement gate remains the only release path.",
        ],
    }


# ---------------------------------------------------------------------------
# Boundary audit
# ---------------------------------------------------------------------------


def _scan_p12_sources(project_root: Path) -> dict[str, Any]:
    p12_root = project_root / P12_DIR.name
    scan_paths: list[Path] = []
    for path in sorted(p12_root.rglob("*")):
        if path.is_file() and path.suffix in {".py", ".md", ".json", ".csv", ".svg"}:
            if "__pycache__" not in path.parts:
                scan_paths.append(path)
    for extra in (
        project_root / "11-configuration-and-toolchain/scripts/validate_external_validation.py",
        project_root / "11-configuration-and-toolchain/tests/test_external_validation.py",
    ):
        if extra.is_file():
            scan_paths.append(extra)
    findings: list[dict[str, str]] = []
    for path in sorted(set(scan_paths)):
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in FORBIDDEN_IDENTIFIER_RE.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            findings.append(
                {
                    "file": path.relative_to(project_root).as_posix(),
                    "line": str(line),
                    "identifier": match.group(0),
                }
            )
    return {
        "files_scanned": len(set(scan_paths)),
        "findings": findings,
        "finding_count": len(findings),
        "passed": not findings and bool(scan_paths),
        "scanned_files": sorted(
            path.relative_to(project_root).as_posix() for path in set(scan_paths)
        ),
    }


def _scan_firmware_call_sites(project_root: Path) -> tuple[list[str], list[dict[str, Any]]]:
    firmware_root = project_root / FIRMWARE_ROOT_REL
    src_dir = firmware_root / "src"
    call_pattern = re.compile(r"\bhal_(latch_enable_set|set_cell_driver)\s*\(")
    callers: set[str] = set()
    sites: list[dict[str, Any]] = []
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
                sites.append({"file": relative, "line": line_number, "call": stripped[:120]})
    return sorted(callers), sites


def _scan_firmware_forbidden(project_root: Path) -> tuple[int, int]:
    firmware_root = project_root / FIRMWARE_ROOT_REL
    files = 0
    hits = 0
    for path in sorted(firmware_root.rglob("*")):
        if not path.is_file() or path.suffix not in {".c", ".h"}:
            continue
        files += 1
        text = path.read_text(encoding="utf-8", errors="replace")
        hits += len(FORBIDDEN_IDENTIFIER_RE.findall(text))
    return files, hits


def _snapshot_pass(snapshot: dict[str, Any]) -> bool:
    return (
        snapshot.get("passes") is True
        and int(snapshot.get("forbidden_identifier_hits", -1)) == 0
        and snapshot.get("single_placement_gate_callers")
        == ["05-embedded-control-and-avionics/firmware/src/payload_gate.c"]
    )


def _run_boundary(
    params: dict[str, Any],
    project_root: Path,
    ctx: dict[str, Any],
) -> dict[str, Any]:
    scan = _scan_p12_sources(project_root)
    callers, call_sites = _scan_firmware_call_sites(project_root)
    firmware_files, firmware_hits = _scan_firmware_forbidden(project_root)
    p10 = _load_json(P10_BOUNDARY_PATH)
    p11 = _load_json(P11_BOUNDARY_PATH)
    campaign_summary: dict[str, Any] = ctx["campaign_summary"]
    toolchain_summary: dict[str, Any] = ctx["toolchain_summary"]
    security_summary: dict[str, Any] = ctx["security_summary"]
    regulatory_summary: dict[str, Any] = ctx["regulatory_summary"]
    execution_claims = (
        int(campaign_summary["execution_claim_count"])
        + int(toolchain_summary["execution_claim_count"])
        + int(security_summary["execution_claim_count"])
        + int(regulatory_summary["execution_claim_count"])
    )
    safety_flags = dict(params["safety"])
    scope = dict(params["scope"])
    p12_source_files = [
        project_root / P12_DIR.name / "analysis/run_p12_analysis.py",
        project_root / "11-configuration-and-toolchain/scripts/validate_external_validation.py",
        project_root / "11-configuration-and-toolchain/tests/test_external_validation.py",
    ]
    direct_energy = sum(
        1
        for file in p12_source_files
        if file.is_file()
        for line in file.read_text(encoding="utf-8", errors="replace").splitlines()
        if re.search(r"\bhal_(latch_enable_set|set_cell_driver)\s*\(", line)
    )
    checks: list[dict[str, Any]] = [
        _boundary_check(
            "BA-01",
            "all 18 P12 safety flags are true",
            all(bool(value) for value in safety_flags.values()) and len(safety_flags) == 18,
            f"{sum(1 for value in safety_flags.values() if value)}/18 true",
        ),
        _boundary_check(
            "BA-02",
            "release authority is advisory only to the P5 placement gate",
            scope.get("release_authority") == RELEASE_AUTHORITY,
            f"release_authority={scope.get('release_authority')}",
        ),
        _boundary_check(
            "BA-03",
            "no operational release, certification or compliance claim",
            scope.get("operational_release_authorized") is False
            and scope.get("certification_claimed") is False
            and scope.get("compliance_claimed") is False,
            "all claim flags false",
        ),
        _boundary_check(
            "BA-04",
            "single placement gate sole caller is payload_gate.c",
            callers == ["05-embedded-control-and-avionics/firmware/src/payload_gate.c"],
            f"callers={callers}",
        ),
        _boundary_check(
            "BA-05",
            "firmware latch/cell call sites unchanged at 9",
            len(call_sites) == 9,
            f"call_sites={len(call_sites)}",
        ),
        _boundary_check(
            "BA-06",
            "no direct energy call in P12 sources",
            direct_energy == 0,
            f"direct_energy_calls={direct_energy}",
        ),
        _boundary_check(
            "BA-07",
            "zero forbidden identifier hits in P12 scanned files",
            scan["finding_count"] == 0,
            f"files={scan['files_scanned']} hits={scan['finding_count']}",
        ),
        _boundary_check(
            "BA-08",
            "zero forbidden identifier hits in firmware sources",
            firmware_hits == 0,
            f"files={firmware_files} hits={firmware_hits}",
        ),
        _boundary_check(
            "BA-09",
            "P10 boundary snapshot passes",
            _snapshot_pass(p10),
            f"passes={p10.get('passes')}",
        ),
        _boundary_check(
            "BA-10",
            "P11 boundary snapshot passes",
            _snapshot_pass(p11),
            f"passes={p11.get('passes')}",
        ),
        _boundary_check(
            "BA-11",
            "28 physical cards remain NOT_EXECUTED and 28 host cards are executed",
            int(p11.get("physical_cards_not_executed", -1)) == 28
            and int(p11.get("host_executed_cards", -1)) == 28,
            f"physical={p11.get('physical_cards_not_executed')} host={p11.get('host_executed_cards')}",
        ),
        _boundary_check(
            "BA-12",
            "zero execution claims across all P12 trackers",
            execution_claims == 0,
            f"execution_claims={execution_claims}",
        ),
        _boundary_check(
            "BA-13",
            "all 33 external gaps covered and none executed",
            int(regulatory_summary["gap_coverage_count"]) == 33
            and all(row["status"] != "EXECUTED" for row in ctx["regulatory_rows"]),
            f"covered={regulatory_summary['gap_coverage_count']}",
        ),
        _boundary_check(
            "BA-14",
            "all 18 P10 threats are externally validated and in the security roadmap",
            security_summary["all_threats_covered"] is True
            and len(security_summary["external_validation_threat_ids"]) == 18,
            f"covered={security_summary['threat_coverage_count']} external={len(security_summary['external_validation_threat_ids'])}",
        ),
    ]
    passed = all(check["passes"] for check in checks)
    return {
        "schema_version": "1.0",
        "phase": "P12",
        "revision": P12_REVISION,
        "baseline_date": str(params["baseline_date"]),
        "status": str(params["status"]),
        "release_authority": RELEASE_AUTHORITY,
        "claim_status": CLAIM_STATUS,
        "single_placement_gate_callers": callers,
        "expected_callers": ["05-embedded-control-and-avionics/firmware/src/payload_gate.c"],
        "firmware_call_sites": call_sites,
        "firmware_call_site_count": len(call_sites),
        "p12_direct_energy_calls": direct_energy,
        "forbidden_identifier_hits": scan["finding_count"],
        "forbidden_hits": scan["findings"],
        "scanned_file_count": scan["files_scanned"],
        "scanned_files": scan["scanned_files"],
        "firmware_files_scanned": firmware_files,
        "firmware_forbidden_identifier_hits": firmware_hits,
        "p10_boundary_pass": _snapshot_pass(p10),
        "p11_boundary_pass": _snapshot_pass(p11),
        "host_executed_cards": int(p11.get("host_executed_cards", 0)),
        "physical_cards_not_executed": int(p11.get("physical_cards_not_executed", 0)),
        "bench_or_field_evidence": "NONE",
        "checks": checks,
        "passes": passed,
    }


def _boundary_check(check_id: str, name: str, passes: bool, detail: str) -> dict[str, Any]:
    return {
        "check_id": check_id,
        "name": name,
        "passes": bool(passes),
        "detail": detail,
    }


# ---------------------------------------------------------------------------
# SVG plots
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
        f'<text x="20" y="50" font-family="sans-serif" font-size="11" fill="#475569">'
        f"{safe_subtitle}</text>",
    ]


def _svg_text(
    x: float, y: float, text: str, color: str = "#334155", size: int = 11, weight: str = "400"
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


def _write_svg_campaigns(path: Path, summary: dict[str, Any]) -> None:
    categories = [(str(key), int(value)) for key, value in summary["by_category"].items()]
    width = 1000
    height = 112 + len(categories) * 34 + 34
    lines = _svg_open(
        width,
        height,
        "P12 external campaign dossiers",
        "28 planned campaigns from the 28 P9 NOT_EXECUTED physical cards; 0 executed, execution blocked external",
    )
    max_count = max(count for _, count in categories) if categories else 1
    for index, (category, count) in enumerate(categories):
        y = 76.0 + index * 34.0
        lines.append(_svg_text(20, y + 17, category, size=11, weight="700"))
        lines.append(_svg_rect(170, y, 640.0 * count / max_count, 22, "#2563eb"))
        lines.append(_svg_text(178 + 640.0 * count / max_count, y + 16, str(count), weight="700"))
    lines.append(
        _svg_text(
            20,
            height - 14,
            f"campaigns={summary['total']} executed={summary['executed']} execution_claims={summary['execution_claim_count']} bench_or_field_evidence=NONE",
        )
    )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_actions(
    path: Path,
    toolchain_summary: dict[str, Any],
    security_summary: dict[str, Any],
    regulatory_summary: dict[str, Any],
) -> None:
    groups = [
        ("Toolchain items", int(toolchain_summary["total"])),
        ("Security actions", int(security_summary["total"])),
        ("Regulatory actions", int(regulatory_summary["total"])),
    ]
    width = 1000
    height = 112 + len(groups) * 40 + 48
    lines = _svg_open(
        width,
        height,
        "P12 external action trackers",
        "All actions are planned; zero executed. External execution requires facilities, partners, authorities and insurance.",
    )
    max_count = max(count for _, count in groups) if groups else 1
    for index, (label, count) in enumerate(groups):
        y = 80.0 + index * 40.0
        lines.append(_svg_text(20, y + 18, label, size=12, weight="700"))
        lines.append(_svg_rect(240, y, 600.0 * count / max_count, 24, "#0ea5e9"))
        lines.append(
            _svg_text(
                248 + 600.0 * count / max_count,
                y + 17,
                f"{count} planned / 0 executed",
                weight="700",
            )
        )
    lines.append(
        _svg_text(
            20,
            height - 14,
            f"threats_covered={security_summary['threat_coverage_count']}/18 gaps_covered={regulatory_summary['gap_coverage_count']}/33 external_validation_executed=false",
        )
    )
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_gates(path: Path, gates: Sequence[dict[str, Any]]) -> None:
    width = 1000
    height = 108 + len(gates) * 30 + 30
    lines = _svg_open(
        width,
        height,
        "P12 readiness gates",
        "Fail-closed planning matrix; external execution gates are blocked, not passed.",
    )
    colors = {
        "PASS_REFERENCE": "#16a34a",
        "PLANNING_COMPLETE_EXECUTION_BLOCKED": "#d97706",
        "BLOCKED_EXTERNAL": "#dc2626",
        "BLOCKED_LOCAL": "#7c3aed",
    }
    for index, gate in enumerate(gates):
        y = 72.0 + index * 30.0
        status = str(gate["status"])
        color = colors.get(status, "#64748b")
        lines.append(_svg_rect(20, y, 8, 20, color))
        lines.append(_svg_text(38, y + 15, str(gate["gate_id"]), weight="700"))
        lines.append(_svg_text(100, y + 15, str(gate["gate"])[:86], size=10))
        lines.append(_svg_text(860, y + 15, status, color=color, size=9, weight="700"))
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Reports and evidence summary
# ---------------------------------------------------------------------------


def _write_external_validation_report(
    path: Path,
    params: dict[str, Any],
    ctx: dict[str, Any],
) -> None:
    campaign_summary: dict[str, Any] = ctx["campaign_summary"]
    toolchain_rows: list[dict[str, Any]] = ctx["toolchain_rows"]
    security_rows: list[dict[str, Any]] = ctx["security_rows"]
    regulatory_rows: list[dict[str, Any]] = ctx["regulatory_rows"]
    security_summary: dict[str, Any] = ctx["security_summary"]
    regulatory_summary: dict[str, Any] = ctx["regulatory_summary"]
    boundary: dict[str, Any] = ctx["boundary"]
    index_summary: dict[str, Any] = ctx["index_summary"]
    lines = [
        "# P12 External-Validation Readiness Report",
        "",
        f"- **Baseline:** P12 ({params['baseline_date']}), revision {P12_REVISION}",
        f"- **Overall:** {OVERALL}",
        f"- **Status:** {STATUS}",
        f"- **Disposition:** {DISPOSITION}",
        f"- **Claim status:** {CLAIM_STATUS}",
        f"- **Release authority:** {RELEASE_AUTHORITY}",
        "",
        "## Method",
        "",
        "The P12 generator reads the committed P0-P11 host-reference baseline only: the 56 P9 test cards, "
        "the P10 safety-requirement, external-gap, threat, escalation, release and compliance tables, and the "
        "P11 traceability/SBOM/bridge/manifest/boundary results. It derives one campaign dossier per P9 "
        "`NOT_EXECUTED` physical card, allocates each campaign to the external gap categories it informs, "
        "derives campaign risk IDs from the P10 safety-requirement links, and builds the toolchain, security, "
        "regulatory and readiness tables from the hand-authored P12 action catalogue. No external action is "
        "executed and no test card is marked executed.",
        "",
        "## Campaign dossiers",
        "",
        _md_table(
            ["Category", "Planned", "Executed"],
            [[category, count, 0] for category, count in campaign_summary["by_category"].items()],
        ),
        "",
        f"Total campaigns: **{campaign_summary['total']}**; executed: **0**; execution claims: "
        f"**{campaign_summary['execution_claim_count']}**. Approvals present: "
        f"{campaign_summary['approvals_present']}/{campaign_summary['total']}; pass criteria: "
        f"{campaign_summary['pass_criteria_present']}/{campaign_summary['total']}; abort criteria: "
        f"{campaign_summary['abort_criteria_present']}/{campaign_summary['total']}. Requirement IDs "
        f"referenced: {len(campaign_summary['requirement_ids'])}; risk IDs: "
        f"{len(campaign_summary['risk_ids'])}; external gaps: {len(campaign_summary['gap_ids'])}; "
        f"toolchain items: {len(campaign_summary['toolchain_ids'])}.",
        "",
        "Campaign IDs: " + ", ".join(f"`{item}`" for item in campaign_summary["card_ids"]),
        "",
        "## Target toolchain plan",
        "",
        _md_table(
            ["ID", "Area", "Status"],
            [[row["item_id"], row["area"], row["status"]] for row in toolchain_rows],
        ),
        "",
        "All toolchain items are planned and none is executed. Gaps referenced: "
        f"{len(ctx['toolchain_summary']['gap_ids'])}; risks referenced: "
        f"{len(ctx['toolchain_summary']['risk_ids'])}.",
        "",
        "## Security remediation roadmap",
        "",
        _md_table(
            ["ID", "Threats", "Area", "Priority", "Status"],
            [
                [
                    row["action_id"],
                    row["threat_ids"],
                    row["area"],
                    row["priority"],
                    row["status"],
                ]
                for row in security_rows
            ],
        ),
        "",
        f"Threats covered: **{security_summary['threat_coverage_count']}/18**; residual HIGH threats "
        f"covered: **{security_summary['residual_high_covered']}** "
        f"({', '.join(security_summary['residual_high_threat_ids'])}); external-validation threats "
        f"covered: **{security_summary['external_validation_covered']}**; implemented: **0**.",
        "",
        "## Regulatory, partner and insurance actions",
        "",
        _md_table(
            ["ID", "Type", "Area", "Owner", "Gaps", "Status"],
            [
                [
                    row["action_id"],
                    row["action_type"],
                    row["area"],
                    row["owner"],
                    row["source_gap_ids"] or "none",
                    row["status"],
                ]
                for row in regulatory_rows
            ],
        ),
        "",
        f"External gaps covered: **{regulatory_summary['gap_coverage_count']}/33** exactly once; "
        f"gap-domain actions: {regulatory_summary['gap_domain_count']}; programme actions: "
        f"{regulatory_summary['programme_count']}; completed: 0. Uncovered gaps: "
        f"{regulatory_summary['uncovered_gap_ids'] or 'none'}; duplicate gaps: "
        f"{regulatory_summary['duplicate_gap_ids'] or 'none'}.",
        "",
        "## Readiness gates",
        "",
        _md_table(
            ["Gate", "Name", "Status"],
            [[gate["gate_id"], gate["gate"], gate["status"]] for gate in ctx["gates"]],
        ),
        "",
        f"Gate status counts: {ctx['readiness_evaluation']['gate_counts']}. Planning checks: "
        f"{ctx['readiness_evaluation']['checks_passed']}/{ctx['readiness_evaluation']['checks_total']} passed.",
        "",
        "## Boundary and provenance",
        "",
        f"Boundary checks: **{sum(1 for check in boundary['checks'] if check['passes'])}/"
        f"{len(boundary['checks'])}** passed; forbidden identifier hits: "
        f"**{boundary['forbidden_identifier_hits']}** across {boundary['scanned_file_count']} P12 scanned "
        f"files and {boundary['firmware_files_scanned']} firmware files; single placement gate callers: "
        f"{boundary['single_placement_gate_callers']}; firmware call sites: "
        f"{boundary['firmware_call_site_count']}; P12 direct energy calls: "
        f"{boundary['p12_direct_energy_calls']}. Artifact index: {index_summary['entries']} P0-P11 "
        f"entries / {index_summary['total_bytes']} bytes / index digest "
        f"`{index_summary['index_digest_sha256']}`. Provenance records SHA-256 for the parameters, "
        "catalogue, generator, input files and generated outputs (no timestamps, Python version, platform or git state).",
        "",
        "## Honesty statement",
        "",
        "This package is planning-only host-reference evidence. No HIL, bench, environmental chamber, EMC "
        "chamber, drop, shock, vibration, endurance, RF, battery abuse, cryptographic-validation, penetration, "
        "field, target-build or certification test was executed. No bench, environmental, EMC, drop or field "
        "evidence exists (`bench_or_field_evidence=NONE`). All 28 campaigns remain NOT_EXECUTED; "
        "`external_evidence=NONE`. The reference results from P5-P11 are never labelled as physical evidence. "
        "Operational release is not authorized and no certification, compliance or operational-release claim "
        "is made.",
        "",
        "## External limitations and next-phase entry",
        "",
        "The production/qualification readiness review (PRR) is the next gate. Its entry requires externally "
        "executed campaign evidence, qualification reports, pilot-production readiness and authority/insurance "
        "approvals - none of which exists at this baseline. The P12 readiness gates G1-G5 are planning-complete "
        "but execution-blocked, G6-G8 pass as reference checks, and G9-G10 are blocked external. The P5 single "
        "placement gate remains the only release path.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_readiness_report(path: Path, ctx: dict[str, Any]) -> None:
    gates: list[dict[str, Any]] = ctx["gates"]
    evaluation: dict[str, Any] = ctx["readiness_evaluation"]
    lines = [
        "# P12 Readiness Report",
        "",
        f"- **Overall:** {OVERALL}",
        f"- **Gate counts:** {evaluation['gate_counts']}",
        f"- **Planning checks:** {evaluation['checks_passed']}/{evaluation['checks_total']} passed",
        f"- **Claim status:** {CLAIM_STATUS}",
        f"- **Release authority:** {RELEASE_AUTHORITY}",
        "",
        "## Gate matrix",
        "",
        _md_table(
            ["Gate", "Name", "Required", "Current", "Status", "Blocking reason"],
            [
                [
                    gate["gate_id"],
                    gate["gate"],
                    gate["required"],
                    gate["current"],
                    gate["status"],
                    gate["blocking_reason"] or "none",
                ]
                for gate in gates
            ],
        ),
        "",
        "## Planning evaluation",
        "",
        _md_table(
            ["Check", "Name", "Passes"],
            [[check["check_id"], check["name"], check["passes"]] for check in evaluation["checks"]],
        ),
        "",
        "## Execution blockers",
        "",
        "Every external campaign, toolchain, security and regulatory action is blocked by missing hardware, "
        "facilities, qualified tools, trained personnel, approvals, insurance or industry/authority partners. "
        "No action is marked executed and no readiness gate is closed on external evidence.",
        "",
        "## Honesty statement",
        "",
        "Readiness is a planning state, not an execution result. Every external gate is blocked external and "
        "no external action is executed. No HIL, bench, environmental, EMC, drop, field, target-build, "
        "cryptographic-validation, certification or compliance evidence exists "
        "(`bench_or_field_evidence=NONE`). No certification claim and no compliance claim is made, and "
        "operational release is not authorized; the P5 single placement gate in `payload_gate.c` remains "
        "the only release path.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def _write_summary(path: Path, params: dict[str, Any], ctx: dict[str, Any]) -> None:
    campaign_summary: dict[str, Any] = ctx["campaign_summary"]
    toolchain_summary: dict[str, Any] = ctx["toolchain_summary"]
    security_summary: dict[str, Any] = ctx["security_summary"]
    regulatory_summary: dict[str, Any] = ctx["regulatory_summary"]
    evaluation: dict[str, Any] = ctx["readiness_evaluation"]
    boundary: dict[str, Any] = ctx["boundary"]
    index_summary: dict[str, Any] = ctx["index_summary"]
    lines = [
        "# P12 External-Validation Readiness Evidence Summary",
        "",
        f"- **Baseline:** P12 ({params['baseline_date']}), revision {P12_REVISION}",
        f"- **Overall:** {OVERALL}",
        f"- **Status:** {STATUS}",
        f"- **Disposition:** {DISPOSITION}",
        f"- **Claim status:** {CLAIM_STATUS}",
        f"- **Release authority:** {RELEASE_AUTHORITY}",
        "- **Honesty:** Planning only; external execution `NOT_EXECUTED`, external evidence `NONE`, "
        "`bench_or_field_evidence=NONE`; no HIL, bench, environmental, EMC, drop, field, target build, "
        "cryptographic validation, certification, compliance or operational-release claim.",
        "",
        "## Computed results",
        "",
        _md_table(
            ["Artifact", "Result"],
            [
                [
                    "Campaign dossiers",
                    f"{campaign_summary['total']} planned / 0 executed; categories {campaign_summary['by_category']}; "
                    f"execution claims {campaign_summary['execution_claim_count']}",
                ],
                [
                    "Toolchain plan",
                    f"{toolchain_summary['total']} items / 0 executed; gaps referenced "
                    f"{len(toolchain_summary['gap_ids'])}",
                ],
                [
                    "Security roadmap",
                    f"{security_summary['total']} actions / 0 implemented; threats covered "
                    f"{security_summary['threat_coverage_count']}/18; residual HIGH "
                    f"{security_summary['residual_high_threat_ids']} covered="
                    f"{security_summary['residual_high_covered']}",
                ],
                [
                    "Regulatory tracker",
                    f"{regulatory_summary['total']} actions ({regulatory_summary['gap_domain_count']} gap-domain + "
                    f"{regulatory_summary['programme_count']} programme) / 0 completed; gaps covered "
                    f"{regulatory_summary['gap_coverage_count']}/33",
                ],
                [
                    "Readiness gates",
                    f"{len(ctx['gates'])} gates {evaluation['gate_counts']}; planning checks "
                    f"{evaluation['checks_passed']}/{evaluation['checks_total']} passed",
                ],
                [
                    "Boundary audit",
                    f"{sum(1 for check in boundary['checks'] if check['passes'])}/{len(boundary['checks'])} checks passed, "
                    f"{boundary['forbidden_identifier_hits']} forbidden hits, single gate caller "
                    f"{boundary['single_placement_gate_callers']}",
                ],
                [
                    "P0-P11 artifact index",
                    f"{index_summary['entries']} entries, {index_summary['total_bytes']} bytes, index digest "
                    f"`{index_summary['index_digest_sha256']}`",
                ],
            ],
        ),
        "",
        "## Output index",
        "",
        "- `14-external-validation-readiness/verification/p12_external_validation_report.md`",
        "- `14-external-validation-readiness/readiness/p12_readiness_report.md`",
        "- `14-external-validation-readiness/release/p12_release_manifest.json`",
        "- `14-external-validation-readiness/data/`: parameters, action catalog, campaign plan CSV and readiness JSON, "
        "toolchain plan CSV, security roadmap CSV, regulatory actions CSV, readiness gates CSV and evaluation JSON, "
        "boundary scan JSON, artifact index CSV, analysis results JSON and provenance JSON",
        "- `14-external-validation-readiness/plots/`: campaign coverage, external action trackers and readiness gates SVGs",
        "",
        "## Limitations",
        "",
        "No external action was executed. All 28 physical campaigns remain planned, all 12 toolchain items are "
        "unavailable locally, all 11 security actions are unimplemented, and all 16 regulatory actions are open. "
        "No certification, compliance, production or operational-release claim is made; no compliance claim "
        "exists and operational release is not authorized. The P5 single placement gate remains the only "
        "release path and release authority remains advisory only.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Provenance and results
# ---------------------------------------------------------------------------


def _write_provenance(params: dict[str, Any], input_hashes: dict[str, str]) -> None:
    outputs = [
        CAMPAIGN_PLAN_PATH,
        CAMPAIGN_READINESS_PATH,
        TOOLCHAIN_PLAN_PATH,
        SECURITY_ROADMAP_PATH,
        REGULATORY_ACTIONS_PATH,
        READINESS_GATES_PATH,
        READINESS_EVALUATION_PATH,
        BOUNDARY_PATH,
        ARTIFACT_INDEX_PATH,
        MANIFEST_PATH,
        EXTERNAL_VALIDATION_REPORT_PATH,
        READINESS_REPORT_PATH,
        PLOTS_DIR / "p12_campaign_coverage.svg",
        PLOTS_DIR / "p12_external_action_status.svg",
        PLOTS_DIR / "p12_readiness_gates.svg",
        SUMMARY_PATH,
        RESULTS_PATH,
    ]
    provenance: dict[str, Any] = {
        "schema_version": "1.0",
        "phase": "P12",
        "revision": P12_REVISION,
        "baseline_date": str(params["baseline_date"]),
        "determinism": "No timestamps, Python version, platform, hostname, compiler version or git state are embedded in generated outputs.",
        "hashes": {
            "parameters": {
                "path": PARAMETERS_PATH.relative_to(PROJECT_ROOT).as_posix(),
                "sha256": _sha256(PARAMETERS_PATH),
            },
            "catalog": {
                "path": CATALOG_PATH.relative_to(PROJECT_ROOT).as_posix(),
                "sha256": _sha256(CATALOG_PATH),
            },
            "analysis_script": {
                "path": Path(__file__).resolve().relative_to(PROJECT_ROOT).as_posix(),
                "sha256": _sha256(Path(__file__).resolve()),
            },
            "inputs": [
                {"path": path, "sha256": digest} for path, digest in sorted(input_hashes.items())
            ],
            "outputs": [
                {
                    "path": path.relative_to(PROJECT_ROOT).as_posix(),
                    "sha256": _sha256(path),
                }
                for path in outputs
                if path.is_file()
            ],
        },
        "algorithms": {
            "campaign_planning": "Selects the 28 P9 NOT_EXECUTED cards, joins the hand-authored P12 campaign metadata, derives risk IDs from P10 safety-requirement links, allocates external gap categories by test domain and preserves the P9 preconditions/pass/abort criteria.",
            "toolchain_planning": "Enumerates the 12 missing target, laboratory, simulation and qualification capabilities with current state, acceptance evidence, dependencies, gaps and risks.",
            "security_roadmap": "Maps 11 planned security actions to all 18 P10 STRIDE threats, including the residual HIGH set, and verifies that every threat requiring external validation is covered.",
            "regulatory_tracking": "Groups the 33 P10 external gaps into 10 domain actions and adds 6 programme actions; each gap is covered exactly once and every action stays planned.",
            "readiness_evaluation": "Builds 10 fail-closed gates and 22 planning checks; external gates are BLOCKED_EXTERNAL and reference-only gates pass only when the generated evidence, boundary and no-claim conditions hold.",
            "artifact_index_manifest": "Walks the P0-P11 phase directories with whitelist extensions and exclusions, computes SHA-256 and size per file, per-phase digests and an index digest, and records an all-false release manifest.",
            "boundary_scan": "14 checks: 18 safety flags, advisory authority, no claim flags, single placement gate sole caller with 9 call sites, zero direct energy calls, forbidden-token scan of P12 and firmware sources, consumed P10/P11 snapshots, 28 NOT_EXECUTED cards and zero execution claims.",
            "limitations": "No target build, HIL, bench, environmental, EMC, drop, field, battery abuse, cryptographic validation, penetration test, human factors, independent safety review, certification or compliance evidence exists.",
        },
        "boundary": {
            "release_authority": RELEASE_AUTHORITY,
            "claim_status": CLAIM_STATUS,
            "operational_release_authorized": False,
            "release_approved": False,
            "external_validation_executed": False,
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
    campaign_summary: dict[str, Any],
    toolchain_summary: dict[str, Any],
    security_summary: dict[str, Any],
    regulatory_summary: dict[str, Any],
    readiness_evaluation: dict[str, Any],
    index_summary: dict[str, Any],
    manifest: dict[str, Any],
    manifest_sha: str,
    boundary: dict[str, Any],
) -> dict[str, Any]:
    checks_passed = sum(1 for check in boundary["checks"] if check["passes"])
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
        "external_validation_executed": False,
        "physical_execution": "NOT_EXECUTED",
        "external_evidence": "NONE",
        "bench_or_field_evidence": "NONE",
        "campaigns": int(campaign_summary["total"]),
        "campaigns_executed": int(campaign_summary["executed"]),
        "campaign_categories": campaign_summary["by_category"],
        "campaign_execution_claims": int(campaign_summary["execution_claim_count"]),
        "toolchain_items": int(toolchain_summary["total"]),
        "toolchain_execution_claims": int(toolchain_summary["execution_claim_count"]),
        "security_actions": int(security_summary["total"]),
        "security_threats_covered": int(security_summary["threat_coverage_count"]),
        "security_residual_high_covered": bool(security_summary["residual_high_covered"]),
        "security_execution_claims": int(security_summary["execution_claim_count"]),
        "regulatory_actions": int(regulatory_summary["total"]),
        "regulatory_gap_actions": int(regulatory_summary["gap_domain_count"]),
        "regulatory_programme_actions": int(regulatory_summary["programme_count"]),
        "external_gaps_covered": int(regulatory_summary["gap_coverage_count"]),
        "regulatory_execution_claims": int(regulatory_summary["execution_claim_count"]),
        "readiness_gates": int(params["expected_counts"]["readiness_gates"]),
        "readiness_checks_passed": int(readiness_evaluation["checks_passed"]),
        "readiness_checks_total": int(readiness_evaluation["checks_total"]),
        "readiness_all_passed": bool(readiness_evaluation["all_passed"]),
        "artifact_index_entries": int(index_summary["entries"]),
        "artifact_index_total_bytes": int(index_summary["total_bytes"]),
        "boundary_checks": len(boundary["checks"]),
        "boundary_checks_passed": checks_passed,
        "boundary_pass": bool(boundary["passes"]),
        "forbidden_identifier_hits": int(boundary["forbidden_identifier_hits"]),
    }
    return {
        "schema_version": "1.0",
        "phase": "P12",
        "revision": P12_REVISION,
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
        "campaigns": campaign_summary,
        "toolchain": toolchain_summary,
        "security": security_summary,
        "regulatory": regulatory_summary,
        "readiness": {
            "gate_counts": readiness_evaluation["gate_counts"],
            "checks_total": readiness_evaluation["checks_total"],
            "checks_passed": readiness_evaluation["checks_passed"],
            "all_passed": readiness_evaluation["all_passed"],
            "external_validation_executed": False,
        },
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
            "path": MANIFEST_PATH.relative_to(PROJECT_ROOT).as_posix(),
            "sha256": manifest_sha,
            "entry_count": int(index_summary["entries"]),
            "total_bytes": int(index_summary["total_bytes"]),
            "overall": str(manifest["overall"]),
            "claim_status": str(manifest["claim_status"]),
            "release_authority": str(manifest["release_authority"]),
        },
        "boundary_scan": {
            "path": BOUNDARY_PATH.relative_to(PROJECT_ROOT).as_posix(),
            "passes": bool(boundary["passes"]),
            "release_authority": RELEASE_AUTHORITY,
            "claim_status": CLAIM_STATUS,
            "single_placement_gate_callers": list(boundary["single_placement_gate_callers"]),
            "firmware_call_site_count": int(boundary["firmware_call_site_count"]),
            "p12_direct_energy_calls": int(boundary["p12_direct_energy_calls"]),
            "forbidden_identifier_hits": int(boundary["forbidden_identifier_hits"]),
            "firmware_files_scanned": int(boundary["firmware_files_scanned"]),
            "scanned_file_count": int(boundary["scanned_file_count"]),
            "checks_passed": checks_passed,
            "checks_total": len(boundary["checks"]),
            "physical_cards_not_executed": int(boundary["physical_cards_not_executed"]),
            "host_executed_cards": int(boundary["host_executed_cards"]),
            "bench_or_field_evidence": str(boundary["bench_or_field_evidence"]),
        },
        "flags": {
            "operational_release_authorized": False,
            "release_approved": False,
            "certification_claimed": False,
            "compliance_claimed": False,
            "external_validation_executed": False,
            "physical_execution": "NOT_EXECUTED",
            "external_evidence": "NONE",
            "bench_or_field_evidence": "NONE",
        },
    }


def _check_expected_counts(params: dict[str, Any], ctx: dict[str, Any]) -> None:
    expected = params["expected_counts"]
    campaign_summary: dict[str, Any] = ctx["campaign_summary"]
    toolchain_summary: dict[str, Any] = ctx["toolchain_summary"]
    security_summary: dict[str, Any] = ctx["security_summary"]
    regulatory_summary: dict[str, Any] = ctx["regulatory_summary"]
    boundary: dict[str, Any] = ctx["boundary"]
    index_summary: dict[str, Any] = ctx["index_summary"]
    actual: dict[str, Any] = {
        "campaigns": campaign_summary["total"],
        "campaign_hil": campaign_summary["by_category"]["HIL"],
        "campaign_bench": campaign_summary["by_category"]["BENCH"],
        "campaign_environmental": campaign_summary["by_category"]["ENVIRONMENTAL"],
        "campaign_emc": campaign_summary["by_category"]["EMC"],
        "campaign_drop": campaign_summary["by_category"]["DROP"],
        "campaign_field": campaign_summary["by_category"]["FIELD"],
        "campaigns_executed": campaign_summary["executed"],
        "toolchain_items": toolchain_summary["total"],
        "security_actions": security_summary["total"],
        "threats_total": len(security_summary["covered_threat_ids"]),
        "threats_residual_high": len(security_summary["residual_high_threat_ids"]),
        "regulatory_actions": regulatory_summary["total"],
        "regulatory_gap_actions": regulatory_summary["gap_domain_count"],
        "regulatory_programme_actions": regulatory_summary["programme_count"],
        "external_gaps": len(regulatory_summary["source_gap_ids"]),
        "external_gaps_covered": regulatory_summary["gap_coverage_count"],
        "readiness_gates": len(ctx["gates"]),
        "physical_cards_not_executed": boundary["physical_cards_not_executed"],
        "boundary_checks": len(boundary["checks"]),
        "artifact_index_entries": index_summary["entries"],
        "artifact_index_total_bytes": index_summary["total_bytes"],
    }
    if not boundary["passes"]:
        raise SystemExit("P12 boundary scan did not pass")
    for key, value in actual.items():
        pinned = int(expected[key])
        if pinned not in (0, int(value)):
            raise SystemExit(f"expected count mismatch for {key}: got {value}, expected {pinned}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> int:
    params = _load_json(PARAMETERS_PATH)
    catalog = _load_json(CATALOG_PATH)
    inputs = _load_inputs()

    campaign_rows, campaign_summary = _build_campaigns(params, catalog, inputs)
    toolchain_rows, toolchain_summary = _build_toolchain(catalog)
    security_rows, security_summary = _build_security(params, catalog, inputs)
    regulatory_rows, regulatory_summary = _build_regulatory(
        catalog, inputs, campaign_summary, toolchain_summary
    )

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    VERIFICATION_DIR.mkdir(parents=True, exist_ok=True)
    READINESS_DIR.mkdir(parents=True, exist_ok=True)
    RELEASE_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)

    _write_csv(CAMPAIGN_PLAN_PATH, campaign_rows, CAMPAIGN_COLUMNS)
    _write_csv(TOOLCHAIN_PLAN_PATH, toolchain_rows, TOOLCHAIN_COLUMNS)
    _write_csv(SECURITY_ROADMAP_PATH, security_rows, SECURITY_COLUMNS)
    _write_csv(REGULATORY_ACTIONS_PATH, regulatory_rows, REGULATORY_COLUMNS)

    campaign_readiness = {
        "schema_version": "1.0",
        "phase": "P12",
        "revision": P12_REVISION,
        "baseline_date": str(params["baseline_date"]),
        "status": str(params["status"]),
        "disposition": str(params["disposition"]),
        "campaign_status": str(params["campaign_policy"]["status"]),
        "execution_readiness": str(params["campaign_policy"]["readiness"]),
        "summary": campaign_summary,
        "categories": [
            {
                "category": category,
                "planned": count,
                "executed": 0,
                "card_ids": [
                    str(row["card_id"]) for row in campaign_rows if row["category"] == category
                ],
            }
            for category, count in campaign_summary["by_category"].items()
        ],
        "campaigns": [
            {
                "campaign_id": row["campaign_id"],
                "card_id": row["card_id"],
                "category": row["category"],
                "status": row["status"],
                "readiness": row["readiness"],
                "execution_claim": row["execution_claim"],
                "approvals_present": bool(str(row["approvals"]).strip()),
                "exit_criteria_present": bool(str(row["exit_criteria"]).strip()),
                "abort_criteria_present": bool(str(row["abort_criteria"]).strip()),
                "risk_ids": _split_tokens(str(row["risk_ids"])),
                "linked_gap_ids": _split_tokens(str(row["linked_gap_ids"])),
                "linked_toolchain_ids": _split_tokens(str(row["linked_toolchain_ids"])),
            }
            for row in campaign_rows
        ],
    }
    _write_json(CAMPAIGN_READINESS_PATH, campaign_readiness)

    artifact_rows, index_summary = _build_artifact_index(params, PROJECT_ROOT)
    _write_csv(ARTIFACT_INDEX_PATH, artifact_rows, ARTIFACT_COLUMNS)

    manifest = _build_manifest(
        params,
        index_summary,
        {
            "campaigns": campaign_summary,
            "toolchain": toolchain_summary,
            "security": security_summary,
            "regulatory": regulatory_summary,
            "readiness": {"gate_count": int(params["expected_counts"]["readiness_gates"])},
        },
        ARTIFACT_INDEX_PATH,
        _input_hashes(),
    )
    _write_json(MANIFEST_PATH, manifest)
    manifest_sha = _sha256(MANIFEST_PATH)

    base_ctx: dict[str, Any] = {
        "campaign_rows": campaign_rows,
        "campaign_summary": campaign_summary,
        "toolchain_rows": toolchain_rows,
        "toolchain_summary": toolchain_summary,
        "security_rows": security_rows,
        "security_summary": security_summary,
        "regulatory_rows": regulatory_rows,
        "regulatory_summary": regulatory_summary,
        "index_summary": index_summary,
        "manifest": manifest,
        "manifest_sha": manifest_sha,
    }
    boundary_pre = _run_boundary(
        params,
        PROJECT_ROOT,
        {
            **base_ctx,
            "gates": [],
            "readiness_evaluation": {"checks_total": 0, "checks_passed": 0},
        },
    )

    input_hashes = _input_hashes()
    provisional = _assemble_results(
        params,
        input_hashes,
        campaign_summary=campaign_summary,
        toolchain_summary=toolchain_summary,
        security_summary=security_summary,
        regulatory_summary=regulatory_summary,
        readiness_evaluation={
            "gate_counts": {},
            "checks_total": 0,
            "checks_passed": 0,
            "all_passed": False,
        },
        index_summary=index_summary,
        manifest=manifest,
        manifest_sha=manifest_sha,
        boundary=boundary_pre,
    )
    _write_json(RESULTS_PATH, provisional)

    boundary = _run_boundary(params, PROJECT_ROOT, base_ctx)
    if not boundary["passes"]:
        failed = [
            f"{check['check_id']} ({check['detail']})"
            for check in boundary["checks"]
            if not check["passes"]
        ]
        raise SystemExit("P12 boundary scan failed: " + "; ".join(failed))
    _write_json(BOUNDARY_PATH, boundary)

    gates, readiness_evaluation, _ = _build_readiness(
        params,
        campaign_summary,
        toolchain_summary,
        security_summary,
        regulatory_summary,
        boundary,
        index_summary,
    )
    _write_csv(READINESS_GATES_PATH, gates, GATE_COLUMNS)
    _write_json(READINESS_EVALUATION_PATH, readiness_evaluation)

    if not readiness_evaluation["all_passed"]:
        failed_checks = [
            check["check_id"] for check in readiness_evaluation["checks"] if not check["passes"]
        ]
        raise SystemExit("P12 readiness evaluation failed: " + "; ".join(failed_checks))

    ctx: dict[str, Any] = dict(base_ctx)
    ctx["gates"] = gates
    ctx["readiness_evaluation"] = readiness_evaluation
    ctx["boundary"] = boundary

    _write_external_validation_report(EXTERNAL_VALIDATION_REPORT_PATH, params, ctx)
    _write_readiness_report(READINESS_REPORT_PATH, ctx)
    _write_summary(SUMMARY_PATH, params, ctx)

    _write_svg_campaigns(PLOTS_DIR / "p12_campaign_coverage.svg", campaign_summary)
    _write_svg_actions(
        PLOTS_DIR / "p12_external_action_status.svg",
        toolchain_summary,
        security_summary,
        regulatory_summary,
    )
    _write_svg_gates(PLOTS_DIR / "p12_readiness_gates.svg", gates)

    results = _assemble_results(
        params,
        input_hashes,
        campaign_summary=campaign_summary,
        toolchain_summary=toolchain_summary,
        security_summary=security_summary,
        regulatory_summary=regulatory_summary,
        readiness_evaluation=readiness_evaluation,
        index_summary=index_summary,
        manifest=manifest,
        manifest_sha=manifest_sha,
        boundary=boundary,
    )
    _write_json(RESULTS_PATH, results)
    _check_expected_counts(params, ctx)
    _write_provenance(params, input_hashes)

    checks_passed = sum(1 for check in boundary["checks"] if check["passes"])
    line = (
        f"P12 analysis: campaigns={campaign_summary['total']} "
        f"executed={campaign_summary['executed']} "
        f"toolchain={toolchain_summary['total']} "
        f"security={security_summary['total']} "
        f"threats_covered={security_summary['threat_coverage_count']} "
        f"regulatory={regulatory_summary['total']} "
        f"gaps={regulatory_summary['gap_coverage_count']} "
        f"gates={len(gates)} "
        f"boundary_checks={checks_passed}/{len(boundary['checks'])} "
        f"hits={boundary['forbidden_identifier_hits']} overall={OVERALL}"
    )
    expected_line = str(params["summary_line"])
    if line != expected_line:
        raise SystemExit(f"summary line mismatch:\nactual:   {line}\nexpected: {expected_line}")
    print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
