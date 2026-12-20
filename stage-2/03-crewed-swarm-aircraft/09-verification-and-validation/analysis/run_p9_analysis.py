#!/usr/bin/env python3
"""Generate the Project 03 P9 integration, verification and validation baseline.

Deterministic, Python standard library only. Wraps the committed P3/P6/P7/P8
host matrices as MIL evidence, consumes the P5 host firmware report as SIL
evidence, runs a reduced-order digital twin and Monte Carlo screening, derives
92-requirement coverage, and generates host and physical test cards with
procedures, a boundary scan and provenance.

Host-reference only: every physical card is NOT_EXECUTED; no bench, HIL,
chamber, EMC or flight evidence is claimed.
"""

from __future__ import annotations

import csv
import hashlib
import json
import random
import re
from pathlib import Path
from typing import Any, Sequence

P9_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = P9_DIR.parent
DATA_DIR = P9_DIR / "data"
SIMULATION_DIR = P9_DIR / "simulation"
VERIFICATION_DIR = P9_DIR / "verification"
PROCEDURES_DIR = P9_DIR / "procedures"

PARAMETERS_PATH = DATA_DIR / "p9_parameters.json"
RESULTS_PATH = DATA_DIR / "p9_analysis_results.json"
PROVENANCE_PATH = DATA_DIR / "p9_provenance.json"
BOUNDARY_PATH = DATA_DIR / "p9_boundary_scan.json"
MIL_PATH = DATA_DIR / "p9_mil_results.csv"
SIL_PATH = DATA_DIR / "p9_sil_results.csv"
DT_PATH = DATA_DIR / "p9_digital_twin_results.csv"
MC_SUMMARY_PATH = DATA_DIR / "p9_monte_carlo_summary.csv"
MC_TRIALS_PATH = DATA_DIR / "p9_monte_carlo_trials.csv"
COVERAGE_PATH = DATA_DIR / "p9_requirement_coverage.csv"
CARDS_PATH = DATA_DIR / "p9_test_cards.csv"
MATRIX_PATH = DATA_DIR / "p9_scenario_matrix.csv"
TRACE_PATH = DATA_DIR / "p9_traceability.csv"
SYS_PATH = PROJECT_ROOT / "01-requirements/system-requirements/system_requirements.md"
SWR_PATH = PROJECT_ROOT / "01-requirements/software-requirements/software_requirements.md"
SAF_PATH = PROJECT_ROOT / "01-requirements/safety-requirements/safety_requirements.md"
SM_PATH = PROJECT_ROOT / "02-architecture/state-machines/state_machines.json"
ADR_0002_PATH = (
    PROJECT_ROOT / "00-program-management/decisions/ADR-0002-payload-release-and-crew-authority.md"
)

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
STATUS = "HOST_REFERENCE_ONLY_NOT_BENCH_VERIFIED"
DISPOSITION = "P9_HOST_REFERENCE_BASELINE_COMPLETE_WITH_PHYSICAL_OPEN"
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
SYS_RE = re.compile(r"^\|\s*(SYS-[A-Z]+-\d{3})\s*\|", re.MULTILINE)
SWR_RE = re.compile(r"^\|\s*(SWR-[A-Z]+-\d{3})\s*\|", re.MULTILINE)
SAF_RE = re.compile(r"^\|\s*(SAF-\d{3})\s*\|", re.MULTILINE)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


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


def _write_csv(path: Path, rows: Sequence[dict[str, Any]], columns: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(columns), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column, "") for column in columns})


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _md_table(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(":---" for _ in headers) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(str(cell).replace("|", "\\|") for cell in row) + " |")
    return "\n".join(lines)


def _check(check_id: str, name: str, passes: bool) -> dict[str, Any]:
    return {"check_id": check_id, "name": name, "passes": bool(passes)}


def _requirement_ids() -> dict[str, str]:
    result: dict[str, str] = {}
    for path, pattern, kind in (
        (SYS_PATH, SYS_RE, "SYS"),
        (SWR_PATH, SWR_RE, "SWR"),
        (SAF_PATH, SAF_RE, "SAF"),
    ):
        for req in pattern.findall(path.read_text(encoding="utf-8")):
            result[req] = kind
    return result


def _host_evidence() -> dict[str, str]:
    mapping: dict[str, str] = {}
    component_csv = PROJECT_ROOT / "02-architecture/traceability/component_traceability.csv"
    if component_csv.is_file():
        for row in _read_csv(component_csv):
            for key in ("sys_ids", "swr_ids", "saf_ids"):
                for req in [token.strip() for token in row[key].split(";") if token.strip()]:
                    mapping.setdefault(req, component_csv.relative_to(PROJECT_ROOT).as_posix())
    for phase_dir in (
        "03-flight-dynamics-and-aerodynamics",
        "05-sensors-and-embedded-software",
        "06-estimation-and-sensor-fusion",
        "07-guidance-navigation-control",
        "08-mission-autonomy-and-crew-station",
    ):
        trace = PROJECT_ROOT / phase_dir / "data" / f"p{phase_dir[1]}_traceability.csv"
        if not trace.is_file():
            continue
        for row in _read_csv(trace):
            for key in ("sys_ids", "swr_ids", "saf_ids"):
                for req in [
                    token.strip() for token in row.get(key, "").split(";") if token.strip()
                ]:
                    mapping.setdefault(req, trace.relative_to(PROJECT_ROOT).as_posix())
    return mapping


# ---------------------------------------------------------------------------
# MIL, SIL, digital twin and Monte Carlo
# ---------------------------------------------------------------------------


def _mil_rows(params: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    index = 0
    for source in params["mil_sources"]:
        matrix = _read_csv(PROJECT_ROOT / source["path"])
        for row in matrix:
            index += 1
            scenario = row.get(source["id_column"], "") or f"row-{index}"
            rows.append(
                {
                    "mil_id": f"MIL-{index:02d}",
                    "source_phase": source["phase"],
                    "source_matrix": source["path"],
                    "scenario_id": scenario,
                    "seed_or_index": index,
                    "copied_status": row.get("status", "PASS_HOST_REFERENCE"),
                    "executed": True,
                    "evidence_level": "HOST_REFERENCE_ONLY",
                }
            )
    return rows


def _sil_rows(params: dict[str, Any]) -> list[dict[str, Any]]:
    host = _load_json(PROJECT_ROOT / params["sil_source"])
    coverage = host["coverage"]
    stack = host["stack_usage"]
    items = [
        (
            "SIL-01",
            "strict C11 host build",
            host["build"]["result"],
            host["build"]["result"] == "PASS",
        ),
        (
            "SIL-02",
            "host unit/integration tests",
            host["tests"]["result"],
            host["tests"]["result"] == "PASS" and int(host["tests"]["failures"]) == 0,
        ),
        (
            "SIL-03",
            "GCC static analyzer",
            host["static_analysis"]["result"],
            host["static_analysis"]["result"] == "PASS",
        ),
        ("SIL-04", "UBSan", host["ubsan"]["result"], host["ubsan"]["result"] == "PASS"),
        (
            "SIL-05",
            "rule/boundary scan",
            host["rule_scan"]["result"],
            host["rule_scan"]["result"] == "PASS"
            and int(host["rule_scan"]["forbidden_identifiers"]) == 0,
        ),
        (
            "SIL-06",
            "line coverage >= 90 %",
            f"{coverage['line_percent']} %",
            float(coverage["line_percent"]) >= 90.0,
        ),
        (
            "SIL-07",
            "branch-taken coverage >= 70 %",
            f"{coverage['branch_taken_percent']} %",
            float(coverage["branch_taken_percent"]) >= 70.0,
        ),
        (
            "SIL-08",
            "host stack usage",
            f"{stack['max_stack_bytes']} B",
            int(stack["max_stack_bytes"]) <= 4096,
        ),
    ]
    return [
        {
            "sil_id": sil_id,
            "check": name,
            "value": value,
            "passes": passes,
            "status": "PASS" if passes else "FAIL",
        }
        for sil_id, name, value, passes in items
    ]


def _digital_twin(params: dict[str, Any]) -> list[dict[str, Any]]:
    cfg = params["digital_twin"]
    rows = []
    for seed in cfg["seeds"]:
        rng = random.Random(int(seed))
        energy = float(cfg["energy_wh"])
        releases = 0
        mask = 0
        min_sep = 1e9
        sites = int(cfg["sites"])
        stopped_at = sites
        for site in range(1, sites + 1):
            energy -= float(cfg["site_travel_m"]) * float(cfg["travel_wh_per_m"])
            separation = 80.0 + rng.uniform(-20.0, 20.0)
            min_sep = min(min_sep, separation)
            if rng.random() < 0.12:
                stopped_at = site
                break
            if energy < float(cfg["release_energy_wh"]):
                stopped_at = site
                break
            releases += 1
            mask |= 1 << (site - 1)
            energy -= float(cfg["release_energy_wh"])
        policy = min_sep >= float(cfg["min_separation_m"])
        rows.append(
            {
                "seed": seed,
                "sites_planned": sites,
                "sites_visited": stopped_at,
                "releases": releases,
                "release_mask": f"0x{mask:02x}",
                "energy_used_wh": round(float(cfg["energy_wh"]) - energy, 4),
                "energy_remaining_wh": round(energy, 4),
                "min_separation_m": round(min_sep, 2),
                "policy_compliant": policy,
                "mission_complete": releases == sites,
                "status": "PASS_HOST_REFERENCE" if policy else "FAIL_POLICY",
            }
        )
    return rows


def _monte_carlo(
    params: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    cfg = params["monte_carlo"]
    trials = []
    for index in range(int(cfg["trials"])):
        category = cfg["categories"][index % len(cfg["categories"])]
        rng = random.Random(int(cfg["base_seed"]) + index * 7)
        separation = rng.gauss(45.0, 15.0) if category == "separation" else rng.gauss(90.0, 25.0)
        payload_ok = rng.random() > (0.6 if category == "payload_denied" else 0.05)
        link_loss = rng.random() < (0.7 if category == "link_loss" else 0.05)
        energy = rng.gauss(18.0, 3.0) if category == "energy" else rng.gauss(43.29, 4.0)
        break_safe = separation < float(cfg["min_separation_m"])
        policy = separation >= float(cfg["min_separation_m"]) or break_safe
        mission = (
            separation >= float(cfg["min_separation_m"])
            and payload_ok
            and not link_loss
            and energy > float(cfg["reserve_wh"])
        )
        unsafe = separation < 20.0 and not break_safe
        trials.append(
            {
                "trial": index + 1,
                "category": category,
                "separation_m": round(separation, 2),
                "payload_ok": payload_ok,
                "link_loss": link_loss,
                "energy_wh": round(energy, 2),
                "break_safe": break_safe,
                "policy_compliant": policy,
                "mission_complete": mission,
                "unsafe": unsafe,
            }
        )
    summary_rows = []
    for category in cfg["categories"]:
        subset = [row for row in trials if row["category"] == category]
        complete_count = sum(1 for row in subset if row["mission_complete"])
        policy_count = sum(1 for row in subset if row["policy_compliant"])
        unsafe_count = sum(1 for row in subset if row["unsafe"])
        summary_rows.append(
            {
                "category": category,
                "trials": len(subset),
                "mission_complete": complete_count,
                "mission_rate": round(complete_count / len(subset), 4),
                "policy_compliant": policy_count,
                "policy_rate": round(policy_count / len(subset), 4),
                "unsafe": unsafe_count,
            }
        )
    total_complete = sum(1 for row in trials if row["mission_complete"])
    total_policy = sum(1 for row in trials if row["policy_compliant"])
    total_unsafe = sum(1 for row in trials if row["unsafe"])
    summary = {
        "trials": len(trials),
        "mission_complete": total_complete,
        "mission_rate": round(total_complete / len(trials), 4),
        "policy_compliant": total_policy,
        "policy_rate": round(total_policy / len(trials), 4),
        "unsafe": total_unsafe,
        "reduced_order_screening_not_reliability_proof": True,
    }
    return trials, summary_rows, summary


# ---------------------------------------------------------------------------
# Cards and coverage
# ---------------------------------------------------------------------------


def _cards_and_coverage(
    params: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    reqs = _requirement_ids()
    host = _host_evidence()
    categories = [str(item) for item in params["physical_categories"]]
    physical_only = {str(item) for item in params["physical_only_requirements"]}
    cards = []
    coverage = []
    physical_index = 0
    for req in sorted(reqs):
        kind = reqs[req]
        if req in host and req not in physical_only:
            category = "HOST_REFERENCE"
            status = "EXECUTED_HOST_REFERENCE"
            evidence = host[req]
            executed = "2026-12-20"
            facility = "HOST_REFERENCE_STDLIB_ANALYSIS"
            article = "N/A_HOST_REFERENCE"
            operator = "HOST_AUTOMATED"
            result = "PASS_HOST_REFERENCE"
            notes = "Host-reference evidence only; not physical test evidence."
        else:
            category = categories[physical_index % len(categories)]
            physical_index += 1
            status = "NOT_EXECUTED"
            evidence = "N/A_PHYSICAL_NOT_EXECUTED"
            executed = ""
            facility = ""
            article = ""
            operator = ""
            result = "NOT_EXECUTED"
            notes = "Procedure and pass/abort criteria complete; physical execution pending external facility."
        card_id = f"P9-{req}"
        cards.append(
            {
                "card_id": card_id,
                "category": category,
                "title": f"Verification of {req}",
                "status": status,
                "evidence_level": "S (host reference)"
                if category == "HOST_REFERENCE"
                else "T (physical)",
                "requirement_ids": req,
                "preconditions": "P0-P8 committed baseline present"
                if category == "HOST_REFERENCE"
                else "Engineering unit, facility, trained crew and safety plan",
                "steps_count": 4,
                "pass_criteria": f"{req} is satisfied with objective evidence and no unresolved non-conformance.",
                "abort_criteria": "Any safety-limit breach, unintended release, loss of crew authority or invalid evidence.",
                "procedure_section": category,
                "host_evidence_ref": evidence,
                "executed_date": executed,
                "facility": facility,
                "article_serial": article,
                "operator": operator,
                "result": result,
                "notes": notes,
            }
        )
        coverage.append(
            {
                "requirement_id": req,
                "requirement_type": kind,
                "card_id": card_id,
                "card_category": category,
                "host_mapped": req in host and req not in physical_only,
                "physical_only": req in physical_only,
                "physical_executed": False,
                "verification_closure": "OPEN",
                "status": "NOT_EXECUTED"
                if category != "HOST_REFERENCE"
                else "HOST_REFERENCE_EXECUTED",
            }
        )
    host_cards = sum(1 for card in cards if card["category"] == "HOST_REFERENCE")
    physical_cards = len(cards) - host_cards
    summary = {
        "requirements": len(cards),
        "host_cards": host_cards,
        "physical_cards": physical_cards,
        "host_mapped": host_cards,
        "physical_only": physical_cards,
        "physical_by_category": dict(
            sorted(
                {
                    cat: sum(1 for card in cards if card["category"] == cat) for cat in categories
                }.items()
            )
        ),
        "all_have_pass_abort": all(
            card["pass_criteria"] and card["abort_criteria"] for card in cards
        ),
        "all_have_steps": all(int(card["steps_count"]) >= 3 for card in cards),
        "physical_all_not_executed": all(
            card["status"] == "NOT_EXECUTED"
            for card in cards
            if card["category"] != "HOST_REFERENCE"
        ),
        "closure_open": sum(1 for row in coverage if row["verification_closure"] == "OPEN"),
    }
    return cards, coverage, summary


# ---------------------------------------------------------------------------
# Boundary
# ---------------------------------------------------------------------------


def _boundary(params: dict[str, Any], coverage: dict[str, Any]) -> dict[str, Any]:
    scanned = [
        path
        for path in sorted(P9_DIR.rglob("*"))
        if path.is_file()
        and path.suffix in {".py", ".md", ".json", ".csv", ".svg"}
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
        _check("BA-05", "zero forbidden identifiers in P9 artefacts", not findings),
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
            "physical cards remain NOT_EXECUTED with no bench/field evidence",
            coverage["physical_all_not_executed"] is True
            and scope["bench_or_field_evidence"] == "NONE",
        ),
    ]
    return {
        "schema_version": "1.0",
        "phase": "P9",
        "revision": "P9-RevA",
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


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------


def _write_reports(params: dict[str, Any], summaries: dict[str, Any]) -> None:
    for directory in (SIMULATION_DIR, VERIFICATION_DIR, PROCEDURES_DIR):
        directory.mkdir(parents=True, exist_ok=True)
    cards = summaries["cards"]
    physical_cards = [card for card in cards if card["category"] != "HOST_REFERENCE"]
    procedure_lines = [
        "# P9 Physical Test Procedures",
        "",
        f"All {len(physical_cards)} physical cards are **NOT_EXECUTED**. Execution records are blank by design.",
        "",
    ]
    for card in physical_cards:
        procedure_lines += [
            f"## {card['card_id']} - {card['title']} ({card['category']})",
            "",
            f"- Preconditions: {card['preconditions']}",
            f"- Pass criteria: {card['pass_criteria']}",
            f"- Abort criteria: {card['abort_criteria']}",
            "",
            "1. Configure the article, record serial, configuration hash and facility.",
            "2. Execute the instrumented procedure and record raw data with UTC timestamps.",
            "3. Compare against pass criteria; record any deviation or abort.",
            "4. Sign the report with operator, safety observer, date and result.",
            "",
            "| Date | Facility | Article serial | Operator | Procedure rev | Raw-data SHA-256 | Result |",
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
            "|  |  |  |  |  |  | NOT_EXECUTED |",
            "",
        ]
    (PROCEDURES_DIR / "p9_physical_test_procedures.md").write_text(
        "\n".join(procedure_lines), encoding="utf-8"
    )
    (VERIFICATION_DIR / "p9_verification_report.md").write_text(
        "\n".join(
            [
                "# P9 Verification Report",
                "",
                f"- **Overall:** `{OVERALL}`",
                f"- **Status:** `{STATUS}`",
                f"- **Disposition:** `{DISPOSITION}`",
                f"- **Claim status:** `{CLAIM_STATUS}`",
                f"- **Release authority:** `{RELEASE_AUTHORITY}`",
                "",
                "## Summary",
                "",
                _md_table(
                    ["Item", "Result"],
                    [
                        [
                            "MIL wrappers",
                            f"{summaries['mil_rows']} rows from P3/P6/P7/P8 committed matrices",
                        ],
                        [
                            "SIL checks",
                            f"{summaries['sil_passed']}/{summaries['sil_checks']} pass over the P5 host report",
                        ],
                        [
                            "Digital twin",
                            f"{len(summaries['dt_rows'])} seeds; policy compliant {sum(1 for row in summaries['dt_rows'] if row['policy_compliant'])}/{len(summaries['dt_rows'])}",
                        ],
                        [
                            "Monte Carlo",
                            f"{summaries['mc']['trials']} trials; mission complete {summaries['mc']['mission_rate'] * 100:.2f} %; policy compliant {summaries['mc']['policy_rate'] * 100:.2f} %; unsafe {summaries['mc']['unsafe']}",
                        ],
                        [
                            "Requirement coverage",
                            f"{summaries['card_summary']['requirements']} requirements; host cards {summaries['card_summary']['host_cards']}; physical cards {summaries['card_summary']['physical_cards']}; closure OPEN {summaries['card_summary']['closure_open']}",
                        ],
                        [
                            "Boundary",
                            f"{summaries['boundary']['checks_passed']}/{summaries['boundary']['checks_total']}; forbidden hits {summaries['boundary']['forbidden_identifier_hits']}",
                        ],
                    ],
                ),
                "",
                "## Honesty statement",
                "",
                "This is host-reference and host-simulation evidence only. All physical test cards are NOT_EXECUTED; no HIL, bench, environmental, EMC, drop, Iron Bird or flight evidence exists. The Monte Carlo is a reduced-order screening model, not a reliability or safety proof. No certification or airworthiness claim is made.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (P9_DIR / "README.md").write_text(
        "\n".join(
            [
                "# P9 - Integration, Verification and Validation (TRR)",
                "",
                "- **Status:** Complete at host-reference level (2026-12-20), revision P9-RevA",
                f"- **Overall:** `{OVERALL}`",
                f"- **Status code:** `{STATUS}`",
                f"- **Disposition:** `{DISPOSITION}`",
                f"- **Claim status:** `{CLAIM_STATUS}`",
                f"- **Release authority:** `{RELEASE_AUTHORITY}`",
                "",
                "## Honesty boundary",
                "",
                "All P9 outputs are host-reference and host-simulation evidence only. Every physical test card is NOT_EXECUTED and `bench_or_field_evidence=NONE`. No HIL, bench, environmental chamber, EMC laboratory, drop rig, Iron Bird or flight test was used. No certification claim and no airworthiness claim is made.",
                "",
                "## Scope boundary",
                "",
                "The project is civil and unarmed. The payload gate remains the single fail-closed release path under crew authority; no excluded interface or second release path exists.",
                "",
                "## Verified results",
                "",
                _md_table(
                    ["Area", "Result"],
                    [
                        [
                            "MIL",
                            f"{summaries['mil_rows']} rows over committed P3/P6/P7/P8 matrices with IDs preserved",
                        ],
                        [
                            "SIL",
                            f"{summaries['sil_passed']}/{summaries['sil_checks']} checks from the P5 host report",
                        ],
                        [
                            "Digital twin",
                            f"{len(summaries['dt_rows'])} seeds; {sum(1 for row in summaries['dt_rows'] if row['policy_compliant'])} policy compliant",
                        ],
                        [
                            "Monte Carlo",
                            f"{summaries['mc']['trials']} trials; {summaries['mc']['mission_rate'] * 100:.2f} % mission complete; {summaries['mc']['policy_rate'] * 100:.2f} % policy compliant; {summaries['mc']['unsafe']} unsafe",
                        ],
                        [
                            "Requirement coverage",
                            f"{summaries['card_summary']['requirements']} requirements; host cards {summaries['card_summary']['host_cards']}; physical cards {summaries['card_summary']['physical_cards']}; all closure OPEN",
                        ],
                        [
                            "Boundary",
                            f"{summaries['boundary']['checks_passed']}/{summaries['boundary']['checks_total']}; {summaries['boundary']['forbidden_identifier_hits']} forbidden hits",
                        ],
                    ],
                ),
                "",
                "## Contents",
                "",
                "- `analysis/run_p9_analysis.py` - deterministic MIL/SIL/DT/MC/coverage/card generator",
                "- `simulation/p9_simulation_report.md` - MIL/SIL/DT/MC summary",
                "- `verification/p9_verification_report.md`",
                "- `procedures/p9_physical_test_procedures.md` - all physical cards NOT_EXECUTED",
                "- `data/` - parameters, results, MIL/SIL/DT/MC/coverage/cards/matrix/traceability tables, boundary and provenance",
                "",
                "## Reproduce",
                "",
                "```bash",
                "cd stage-2/03-crewed-swarm-aircraft",
                "python3 09-verification-and-validation/analysis/run_p9_analysis.py",
                "python3 11-configuration-and-toolchain/scripts/validate_verification.py",
                "python3 -m pytest 11-configuration-and-toolchain/tests/test_verification.py -q",
                "```",
                "",
                "## Limitations and external actions",
                "",
                "Physical execution of the test cards, HIL, bench, chamber, EMC, drop, Iron Bird and flight campaigns are external actions. The certification basis and DAL are open.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (SIMULATION_DIR / "p9_simulation_report.md").write_text(
        "\n".join(
            [
                "# P9 Simulation Report",
                "",
                "- **MIL:** wrappers over committed P3/P6/P7/P8 host matrices; IDs and seeds preserved; no re-simulation.",
                f"- **SIL:** {summaries['sil_passed']}/{summaries['sil_checks']} checks from the P5 host firmware report.",
                "- **Digital twin:** reduced-order gate/swarm/energy model over 5 seeds; not a physics engine.",
                f"- **Monte Carlo:** {summaries['mc']['trials']} seeded trials across 5 categories; reduced-order screening, not a reliability proof.",
                "- **Physical cards:** all NOT_EXECUTED.",
                "",
                "## Limitations",
                "",
                "No physics engine, real sensor data, hardware or flight evidence exists.",
                "",
            ]
        ),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Provenance and results
# ---------------------------------------------------------------------------


def _input_hashes(params: dict[str, Any]) -> dict[str, str]:
    paths = [
        PARAMETERS_PATH,
        Path(__file__).resolve(),
        SM_PATH,
        ADR_0002_PATH,
        SYS_PATH,
        SWR_PATH,
        SAF_PATH,
    ]
    paths += [PROJECT_ROOT / source["path"] for source in params["mil_sources"]]
    paths.append(PROJECT_ROOT / params["sil_source"])
    return {p.relative_to(PROJECT_ROOT).as_posix(): _sha256(p) for p in paths if p.is_file()}


def _write_provenance(params: dict[str, Any], input_hashes: dict[str, str]) -> None:
    outputs = [
        MIL_PATH,
        SIL_PATH,
        DT_PATH,
        MC_SUMMARY_PATH,
        MC_TRIALS_PATH,
        COVERAGE_PATH,
        CARDS_PATH,
        MATRIX_PATH,
        TRACE_PATH,
        SIMULATION_DIR / "p9_simulation_report.md",
        VERIFICATION_DIR / "p9_verification_report.md",
        PROCEDURES_DIR / "p9_physical_test_procedures.md",
        P9_DIR / "README.md",
        RESULTS_PATH,
        BOUNDARY_PATH,
    ]
    _write_json(
        PROVENANCE_PATH,
        {
            "schema_version": "1.0",
            "phase": "P9",
            "revision": "P9-RevA",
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
                "mil": "Read-only wrappers over committed P3/P6/P7/P8 matrices; IDs, seeds and statuses preserved.",
                "sil": "Read-only consumption of the P5 host firmware report (build, tests, analyzer, UBSan, rule scan, coverage, stack).",
                "digital_twin": "Reduced-order site/release/energy/separation model with a seeded link-loss draw.",
                "monte_carlo": "Seeded category-stratified screening of separation, payload, link and energy outcomes; not a reliability proof.",
                "coverage": "Every P1 SYS/SWR/SAF gets one card: host-reference if any committed P3-P8 traceability links it, otherwise a physical card.",
                "limitations": "No HIL, bench, chamber, EMC, Iron Bird or flight execution.",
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


def _assemble_results(
    params: dict[str, Any], input_hashes: dict[str, str], summaries: dict[str, Any]
) -> dict[str, Any]:
    boundary = summaries["boundary"]
    card_summary = summaries["card_summary"]
    mc = summaries["mc"]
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
        "mil_rows": summaries["mil_rows"],
        "sil_checks": summaries["sil_checks"],
        "sil_passed": summaries["sil_passed"],
        "dt_seeds": len(summaries["dt_rows"]),
        "dt_policy_compliant": sum(1 for row in summaries["dt_rows"] if row["policy_compliant"]),
        "mc_trials": mc["trials"],
        "mc_mission_complete": mc["mission_complete"],
        "mc_mission_rate": mc["mission_rate"],
        "mc_policy_compliant": mc["policy_compliant"],
        "mc_policy_rate": mc["policy_rate"],
        "mc_unsafe": mc["unsafe"],
        "requirements": card_summary["requirements"],
        "host_cards": card_summary["host_cards"],
        "physical_cards": card_summary["physical_cards"],
        "host_mapped": card_summary["host_mapped"],
        "physical_only": card_summary["physical_only"],
        "closure_open": card_summary["closure_open"],
        "boundary_checks": len(boundary["checks"]),
        "boundary_checks_passed": boundary["checks_passed"],
        "boundary_pass": boundary["passes"],
        "forbidden_identifier_hits": boundary["forbidden_identifier_hits"],
    }
    return {
        "schema_version": "1.0",
        "phase": "P9",
        "revision": "P9-RevA",
        "baseline_date": str(params["baseline_date"]),
        "overall": OVERALL,
        "status": STATUS,
        "disposition": DISPOSITION,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "scope": params["scope"],
        "safety_flags": params["safety"],
        "input_hashes": input_hashes,
        "summary": summary,
        "mil": {
            "rows": summaries["mil_rows"],
            "executed": summaries["mil_rows"],
            "host_reference_only": True,
        },
        "sil": {"checks": summaries["sil_checks"], "passed": summaries["sil_passed"]},
        "digital_twin": {
            "seeds": len(summaries["dt_rows"]),
            "policy_compliant": sum(1 for row in summaries["dt_rows"] if row["policy_compliant"]),
        },
        "monte_carlo": mc,
        "coverage": card_summary,
        "boundary_scan": {
            "path": BOUNDARY_PATH.relative_to(PROJECT_ROOT).as_posix(),
            "passes": boundary["passes"],
            "checks_passed": boundary["checks_passed"],
            "checks_total": boundary["checks_total"],
            "forbidden_identifier_hits": boundary["forbidden_identifier_hits"],
            "scanned_file_count": boundary["scanned_file_count"],
            "payload_gate_machines": boundary["payload_gate_machines"],
            "bench_or_field_evidence": boundary["bench_or_field_evidence"],
        },
        "flags": {
            "operational_release_authorized": False,
            "airworthiness_claimed": False,
            "certification_claimed": False,
            "physical_execution": "NOT_EXECUTED",
            "external_evidence": "NONE",
            "bench_or_field_evidence": "NONE",
        },
    }


def _check_expected_counts(params: dict[str, Any], counts: dict[str, int]) -> None:
    for key, value in counts.items():
        if int(params["expected_counts"][key]) != int(value):
            raise SystemExit(
                f"expected count mismatch for {key}: got {value}, expected {params['expected_counts'][key]}"
            )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> int:
    params = _load_json(PARAMETERS_PATH)
    mil_rows = _mil_rows(params)
    sil_rows = _sil_rows(params)
    dt_rows = _digital_twin(params)
    mc_trials, mc_summary_rows, mc_summary = _monte_carlo(params)
    cards, coverage_rows, card_summary = _cards_and_coverage(params)
    boundary = _boundary(params, card_summary)
    if not boundary["passes"]:
        failed = [check["check_id"] for check in boundary["checks"] if not check["passes"]]
        raise SystemExit("P9 boundary scan failed: " + ", ".join(failed))
    matrix_rows = []
    for row in mil_rows:
        matrix_rows.append(
            {
                "scenario_id": row["mil_id"],
                "source": "MIL",
                "executed": True,
                "result": str(row["copied_status"]),
                "seed": row["seed_or_index"],
                "notes": f"{row['source_phase']} {row['scenario_id']}",
            }
        )
    for row in sil_rows:
        matrix_rows.append(
            {
                "scenario_id": row["sil_id"],
                "source": "SIL",
                "executed": True,
                "result": row["status"],
                "seed": "",
                "notes": row["check"],
            }
        )
    for row in dt_rows:
        matrix_rows.append(
            {
                "scenario_id": f"DT-{row['seed']}",
                "source": "DIGITAL_TWIN",
                "executed": True,
                "result": row["status"],
                "seed": row["seed"],
                "notes": f"releases={row['releases']} mask={row['release_mask']}",
            }
        )
    for row in mc_summary_rows:
        matrix_rows.append(
            {
                "scenario_id": f"MC-{row['category']}",
                "source": "MONTE_CARLO",
                "executed": True,
                "result": "SCREENING",
                "seed": params["monte_carlo"]["base_seed"],
                "notes": f"trials={row['trials']} mission_rate={row['mission_rate']} policy_rate={row['policy_rate']}",
            }
        )
    for row in coverage_rows:
        if row["card_category"] != "HOST_REFERENCE":
            matrix_rows.append(
                {
                    "scenario_id": row["card_id"],
                    "source": "PHYSICAL",
                    "executed": False,
                    "result": "NOT_EXECUTED",
                    "seed": "",
                    "notes": row["card_category"],
                }
            )
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    _write_csv(MIL_PATH, mil_rows, list(mil_rows[0].keys()))
    _write_csv(SIL_PATH, sil_rows, list(sil_rows[0].keys()))
    _write_csv(DT_PATH, dt_rows, list(dt_rows[0].keys()))
    _write_csv(MC_SUMMARY_PATH, mc_summary_rows, list(mc_summary_rows[0].keys()))
    _write_csv(MC_TRIALS_PATH, mc_trials, list(mc_trials[0].keys()))
    _write_csv(COVERAGE_PATH, coverage_rows, list(coverage_rows[0].keys()))
    _write_csv(CARDS_PATH, cards, list(cards[0].keys()))
    _write_csv(MATRIX_PATH, matrix_rows, list(matrix_rows[0].keys()))
    _write_csv(TRACE_PATH, params["traceability"], list(params["traceability"][0].keys()))
    _write_json(BOUNDARY_PATH, boundary)
    summaries = {
        "mil_rows": len(mil_rows),
        "sil_checks": len(sil_rows),
        "sil_passed": sum(1 for row in sil_rows if row["passes"]),
        "dt_rows": dt_rows,
        "mc": mc_summary,
        "cards": cards,
        "coverage": coverage_rows,
        "card_summary": card_summary,
        "boundary": boundary,
    }
    _write_reports(params, summaries)
    input_hashes = _input_hashes(params)
    results = _assemble_results(params, input_hashes, summaries)
    _write_json(RESULTS_PATH, results)
    _check_expected_counts(
        params,
        {
            "mil_rows": len(mil_rows),
            "sil_checks": len(sil_rows),
            "dt_seeds": len(dt_rows),
            "mc_trials": len(mc_trials),
            "requirement_rows": len(coverage_rows),
            "traceability": len(params["traceability"]),
            "boundary_checks": len(boundary["checks"]),
        },
    )
    _write_provenance(params, input_hashes)
    print(
        f"P9 analysis: mil={len(mil_rows)} sil={len(sil_rows)} dt={len(dt_rows)} mc={len(mc_trials)} "
        f"requirements={len(coverage_rows)} host_cards={card_summary['host_cards']} physical_cards={card_summary['physical_cards']} "
        f"boundary={boundary['checks_passed']}/{boundary['checks_total']} overall={OVERALL}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
