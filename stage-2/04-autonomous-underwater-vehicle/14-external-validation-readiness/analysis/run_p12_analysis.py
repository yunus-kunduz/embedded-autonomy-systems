#!/usr/bin/env python3
"""P12 external validation readiness for the industrial survey AUV.

Builds the pre-external-execution readiness package from the committed P9 and P10
evidence, read-only:

- a campaign plan for every P9 physical ``NOT_EXECUTED`` card plus external
  facility, security, supplier, authority, insurance and human-factors campaigns,
- a toolchain and qualification plan,
- a security roadmap covering all 18 STRIDE threats plus crypto validation,
  secure boot, SBOM provenance and a penetration test,
- a regulatory tracker covering the 21 P10 compliance items plus partner,
  insurance, authority, legal, operations and independent-review actions,
- ten readiness gates, all ``BLOCKED_EXTERNAL``, with a PRR input document,
- twelve boundary checks and a provenance record.

Every campaign is ``PLANNED_NOT_EXECUTED``: nothing is executed and external
evidence is ``NONE``. Outputs contain no timestamps, hostname, platform or git
state. Standard library only. The process exits non-zero when a check fails.

Civil, unarmed industrial-survey AUV scope: no military content. No certification or
seaworthiness claim is made and release is not authorized.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from pathlib import Path
from typing import Any, cast

MODULE_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = MODULE_DIR.parent
DATA_DIR = MODULE_DIR / "data"
READINESS_DIR = MODULE_DIR / "readiness"
VERIFICATION_DIR = MODULE_DIR / "verification"
PARAMS_PATH = DATA_DIR / "p12_parameters.json"
RESULTS_PATH = DATA_DIR / "p12_results.json"
CAMPAIGN_CSV_PATH = DATA_DIR / "p12_campaign_plan.csv"
TOOLCHAIN_CSV_PATH = DATA_DIR / "p12_toolchain_plan.csv"
SECURITY_CSV_PATH = DATA_DIR / "p12_security_roadmap.csv"
REGULATORY_CSV_PATH = DATA_DIR / "p12_regulatory_tracker.csv"
GATES_CSV_PATH = DATA_DIR / "p12_readiness_gates.csv"
PRR_PATH = READINESS_DIR / "p12_prr_input.md"
REPORT_PATH = VERIFICATION_DIR / "p12_readiness_report.md"
PROVENANCE_PATH = DATA_DIR / "p12_provenance.json"

Row = dict[str, Any]
JsonObject = dict[str, Any]

# Same civil-scope fragment policy as 11-configuration-and-toolchain/scripts/validate_baseline.py.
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

DATE_TOKEN_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{2}:\d{2}:\d{2}\b")

CARD_ORDER: tuple[str, ...] = (
    "HYDROSTATIC_PRESSURE",
    "LEAK",
    "POOL",
    "SEA_TRIAL",
    "EMC",
    "BATTERY_ABUSE",
    "VIBRATION",
    "HIL",
    "LAUNCH_RECOVERY",
)

CARD_BLOCKERS: dict[str, str] = {
    "HYDROSTATIC_PRESSURE": (
        "No pressure chamber is booked, the hull design is not frozen (LIM-MASS-01) and "
        "nonlinear FEA is not done."
    ),
    "LEAK": "No wet leak-test tank exists and no instrumented test article is built.",
    "POOL": "No pool access, ballasted vehicle or safety divers.",
    "SEA_TRIAL": (
        "No range permit or support vessel, and the vehicle has not passed the pressure and "
        "pool campaigns."
    ),
    "EMC": "No EMC laboratory booking and no representative vehicle configuration.",
    "BATTERY_ABUSE": "No battery lot selected, no abuse laboratory and no approved test plan.",
    "VIBRATION": "No shaker time, no flight-like mounts and no approved spectrum.",
    "HIL": "No flight-representative controller boards, safety MCU or HIL plant models.",
    "LAUNCH_RECOVERY": "No rated lifting gear, support vessel or trained recovery crew.",
}

EXTERNAL_CAMPAIGNS: tuple[JsonObject, ...] = (
    {
        "category": "HYDROSTATIC_PRESSURE",
        "title": "Witnessed pressure-chamber campaign at an independent test house",
        "objective": (
            "Run the hydrostatic campaign at an independent test house with witness, "
            "calibration records and the P9 pass criteria."
        ),
        "procedure": "Chamber procedure agreed with the test house, derived from P9 section 4.1",
        "pass": (
            "Chamber calibration valid, no leak alarm, no permanent strain above 0.05 % and a "
            "stable 30 min hold at 125 m equivalent within +/-2 %."
        ),
        "abort": (
            "Chamber fault, leak alarm, strain beyond the yield indication or uncontrolled "
            "pressure loss."
        ),
        "blocking": "No test house contract, chamber slot or released hull design.",
    },
    {
        "category": "POOL",
        "title": "Pool facility qualification and safety support",
        "objective": (
            "Qualify a pool facility with safety divers, tether, emergency ascent arrangement "
            "and communications."
        ),
        "procedure": "Facility safety plan and P9 section 4.3",
        "pass": "Pool depth at least 5 m, rescue plan and communications verified.",
        "abort": "No rescue plan, insufficient depth or unsafe overhead structure.",
        "blocking": "No pool access agreement.",
    },
    {
        "category": "SEA_TRIAL",
        "title": "Sea trial support vessel and range coordination",
        "objective": (
            "Charter a support vessel with recovery gear and crew, and coordinate the trial "
            "range and surface traffic."
        ),
        "procedure": "Trial operations plan derived from P9 section 4.4",
        "pass": "Vessel, recovery gear, crew and permit confirmed for the trial window.",
        "abort": "Weather or current outside limits, no recovery capability or permit refusal.",
        "blocking": "No vessel charter or range permit.",
    },
    {
        "category": "EMC",
        "title": "EMC laboratory campaign",
        "objective": (
            "Book and run emission and immunity testing with marine EMC limits on a "
            "representative vehicle configuration."
        ),
        "procedure": ("EMC test plan per IEC 61000-4-2/3/4/5/6 and IEC 60533 / IEC 60945"),
        "pass": "Emissions below the limits and no unsafe upset in any operating mode.",
        "abort": (
            "Uncommanded actuator output, payload release, safety MCU upset or emissions above "
            "the limit."
        ),
        "blocking": "No EMC laboratory booking or representative configuration.",
    },
    {
        "category": "BATTERY_ABUSE",
        "title": "Battery abuse and thermal propagation campaign",
        "objective": (
            "Run cell and pack abuse and propagation tests with the BMS configured as in the "
            "vehicle."
        ),
        "procedure": "Laboratory plan per IEC 62619 and UN 38.3",
        "pass": (
            "The BMS trips in every abuse case and no propagation occurs beyond the "
            "containment allowance."
        ),
        "abort": "Runaway beyond containment or fire outside the suppression envelope.",
        "blocking": "No cell lot selected and no laboratory contract.",
    },
    {
        "category": "VIBRATION",
        "title": "Vibration and shock campaign",
        "objective": "Run launch, transit and shock spectra on flight-like mounts.",
        "procedure": "Test plan from the approved launch and transit spectrum",
        "pass": ("No structural damage, loose fasteners, harness chafe or functional degradation."),
        "abort": "Cracking, a leak path, a loose mount or a functional failure.",
        "blocking": "No approved spectrum or shaker booking.",
    },
    {
        "category": "HIL",
        "title": "HIL rig integration and qualification",
        "objective": (
            "Build and qualify a HIL rig with plant and sensor models, fault injection and real "
            "controller boards."
        ),
        "procedure": "HIL test plan derived from P9 section 4.8",
        "pass": (
            "Every injected fault handled as specified, payload released at most once and logs "
            "survive reset."
        ),
        "abort": "Unhandled fault, release without interlocks or log loss.",
        "blocking": "No flight-representative boards or plant models.",
    },
    {
        "category": "CRYPTO_VALIDATION",
        "title": "Cryptographic validation",
        "objective": (
            "Validate the acoustic-link authentication and the update-channel cryptography "
            "independently."
        ),
        "procedure": "Validation plan from SWR-SEC-001 and SWR-SEC-002",
        "pass": (
            "MAC, freshness, replay and revocation behave as specified under independent review."
        ),
        "abort": "A forged, replayed or downgraded message is accepted.",
        "blocking": "No vetted crypto design and no accredited laboratory.",
    },
    {
        "category": "SUPPLIER_AUDIT",
        "title": "Supplier audit",
        "objective": (
            "Audit the battery, modem, mission computer and sensor suppliers for provenance, "
            "quality and firmware integrity."
        ),
        "procedure": "Supplier audit checklist and incoming inspection plan",
        "pass": (
            "Provenance records, quality system and firmware hash verification are confirmed."
        ),
        "abort": "Counterfeit or modified module, missing records or a refused audit.",
        "blocking": "No suppliers under contract.",
    },
    {
        "category": "AUTHORITY_CONTACT",
        "title": "Authority engagement",
        "objective": (
            "Engage the port authority, coast guard and permit authority for the survey and "
            "trial areas."
        ),
        "procedure": "Permit application and traffic coordination procedure",
        "pass": "Permit and coordination confirmed in writing.",
        "abort": "Permit refusal or an unresolved traffic conflict.",
        "blocking": "No survey area or trial site defined.",
    },
    {
        "category": "INSURANCE_SURVEY",
        "title": "Insurance survey",
        "objective": "Complete a marine insurance survey for hull, machinery and liability cover.",
        "procedure": "Insurer survey checklist and sea trial evidence",
        "pass": "Survey accepted and cover bound for the planned operations.",
        "abort": "Survey findings unresolved or cover refused.",
        "blocking": "No insurer engaged and no sea trial evidence.",
    },
    {
        "category": "HUMAN_FACTORS",
        "title": "Human factors assessment",
        "objective": (
            "Assess the operator station, procedures and training for the payload approval and "
            "emergency ascent workflow."
        ),
        "procedure": ("Task analysis and operator-in-the-loop evaluation on the reference station"),
        "pass": (
            "Every critical task is unambiguous, the two-step approval works and no single "
            "operator error releases the payload."
        ),
        "abort": "One operator error can release the payload or block ascent.",
        "blocking": "No trained operators and no reference station review.",
    },
)

TOOLCHAIN_ITEMS: tuple[JsonObject, ...] = (
    {
        "id": "TL-01",
        "item": "Pressure chamber",
        "category": "PRESSURE",
        "purpose": "Hydrostatic proof of the hull and penetrators at 1.25 x design pressure",
        "qualification_basis": "Chamber calibration certificate and a qualified operator crew",
        "current_status": "NOT_AVAILABLE",
        "blocking": "No chamber booked; the hull design is not frozen.",
    },
    {
        "id": "TL-02",
        "item": "Pool facility",
        "category": "POOL",
        "purpose": "Shallow-water buoyancy, trim, depth hold and emergency ascent",
        "qualification_basis": "Pool depth, diver or tether support and rescue plan verified",
        "current_status": "NOT_AVAILABLE",
        "blocking": "No pool access agreement.",
    },
    {
        "id": "TL-03",
        "item": "Sea trial support vessel",
        "category": "SEA_TRIAL",
        "purpose": "Open-water trials with recovery and traffic coordination",
        "qualification_basis": "Vessel with recovery gear, crew and range permit",
        "current_status": "NOT_AVAILABLE",
        "blocking": "No vessel charter or range permit.",
    },
    {
        "id": "TL-04",
        "item": "EMC facility",
        "category": "EMC",
        "purpose": "Emission and immunity testing with marine limits",
        "qualification_basis": "Accredited laboratory and an approved test plan",
        "current_status": "NOT_AVAILABLE",
        "blocking": "No laboratory booking.",
    },
    {
        "id": "TL-05",
        "item": "Battery abuse laboratory",
        "category": "BATTERY",
        "purpose": "Overcharge, over-discharge, thermal, short-circuit and crush testing",
        "qualification_basis": "Accredited laboratory, fire suppression and cell samples",
        "current_status": "NOT_AVAILABLE",
        "blocking": "No cell lot selected.",
    },
    {
        "id": "TL-06",
        "item": "Vibration and shock facility",
        "category": "VIBRATION",
        "purpose": "Launch, transit and shock spectra",
        "qualification_basis": (
            "Shaker or shock sled with data acquisition and an approved spectrum"
        ),
        "current_status": "NOT_AVAILABLE",
        "blocking": "No shaker time and no approved spectrum.",
    },
    {
        "id": "TL-07",
        "item": "HIL rig",
        "category": "HIL",
        "purpose": "Controller, safety MCU and payload gate with fault injection",
        "qualification_basis": "Plant and sensor models and a harness built to the ICD",
        "current_status": "NOT_AVAILABLE",
        "blocking": "No flight-representative boards.",
    },
    {
        "id": "TL-08",
        "item": "Target ARM cross toolchain",
        "category": "SOFTWARE",
        "purpose": "Build and flash the STM32H7 and safety MCU firmware",
        "qualification_basis": "Pinned arm-none-eabi toolchain and board support package",
        "current_status": "NOT_INSTALLED",
        "blocking": "Only the host C build exists; no ARM toolchain is installed.",
    },
    {
        "id": "TL-09",
        "item": "Cryptographic validation laboratory",
        "category": "SECURITY",
        "purpose": "Acoustic-link and update-channel crypto validation",
        "qualification_basis": "Accredited laboratory and a vetted crypto design",
        "current_status": "NOT_AVAILABLE",
        "blocking": ("No vetted crypto design exists; the P11 verifier is a stand-in."),
    },
    {
        "id": "TL-10",
        "item": "DO-330 style tool qualification",
        "category": "SOFTWARE",
        "purpose": "Qualify the analysis and code-generation tools",
        "qualification_basis": "Tool qualification plan and an independent assessor",
        "current_status": "NOT_STARTED",
        "blocking": "No tool qualification plan.",
    },
    {
        "id": "TL-11",
        "item": "Nonlinear FEA solver and qualified analyst",
        "category": "ANALYSIS",
        "purpose": "Hull buckling and sealing finite element analysis",
        "qualification_basis": "Solver verification cases and a validated analyst",
        "current_status": "NOT_QUALIFIED",
        "blocking": ("No FEA performed; buckling imperfection sensitivity stays open."),
    },
)

THREAT_DEPENDENCIES: dict[str, str] = {
    "STR-01": "CAM-17",
    "STR-02": "CAM-17",
    "STR-03": "CAM-16;CAM-17",
    "STR-04": "CAM-17",
    "STR-05": "CAM-16",
    "STR-06": "CAM-17",
    "STR-07": "CAM-16;CAM-17",
    "STR-08": "CAM-18",
    "STR-09": "CAM-16",
    "STR-10": "CAM-04;CAM-16",
    "STR-11": "CAM-21",
    "STR-12": "CAM-17",
    "STR-13": "CAM-21",
    "STR-14": "CAM-16",
    "STR-15": "CAM-16",
    "STR-16": "CAM-18",
    "STR-17": "CAM-21",
    "STR-18": "CAM-16",
}

SECURITY_ACTIONS: tuple[JsonObject, ...] = (
    {
        "id": "SEC-19",
        "source": "ACTION-CRYPTO",
        "title": "Cryptographic validation",
        "action": (
            "Validate the acoustic-link authentication and the secure-update cryptography in "
            "an accredited laboratory."
        ),
        "residual_band": "",
        "external_dependency": "CAM-17;TL-09",
        "priority": "P1",
    },
    {
        "id": "SEC-20",
        "source": "ACTION-SECURE-BOOT",
        "title": "Secure boot and signed updates",
        "action": (
            "Implement secure boot and signed updates with rollback protection on the "
            "real-time controller and the safety MCU."
        ),
        "residual_band": "",
        "external_dependency": "TL-08;CAM-17",
        "priority": "P1",
    },
    {
        "id": "SEC-21",
        "source": "ACTION-SBOM",
        "title": "SBOM provenance and vulnerability management",
        "action": (
            "Establish a production SBOM with supplier provenance and continuous vulnerability "
            "scanning."
        ),
        "residual_band": "",
        "external_dependency": "CAM-18",
        "priority": "P2",
    },
    {
        "id": "SEC-22",
        "source": "ACTION-PENTEST",
        "title": "Independent penetration test",
        "action": (
            "Commission an independent penetration test of the vehicle, acoustic link, ground "
            "station and operator procedures."
        ),
        "residual_band": "",
        "external_dependency": "CAM-17;CAM-21",
        "priority": "P1",
    },
)

REGULATORY_ACTIONS: tuple[JsonObject, ...] = (
    {
        "id": "REG-22",
        "source": "ACTION-PARTNER",
        "area": "Commercial partnership",
        "action": (
            "Engage a survey operator as the commercial partner and agree the acceptance process."
        ),
        "external_party": "Survey operator",
        "priority": "P1",
    },
    {
        "id": "REG-23",
        "source": "ACTION-INSURANCE-HM",
        "area": "Insurance (hull and machinery)",
        "action": "Obtain hull and machinery insurance for the vehicle and support equipment.",
        "external_party": "Marine insurer",
        "priority": "P1",
    },
    {
        "id": "REG-24",
        "source": "ACTION-INSURANCE-LIABILITY",
        "area": "Insurance (liability)",
        "action": "Obtain third-party and product liability cover.",
        "external_party": "Marine insurer",
        "priority": "P1",
    },
    {
        "id": "REG-25",
        "source": "ACTION-AUTHORITY-PERMIT",
        "area": "Authority (permit)",
        "action": "Apply for the seabed and underwater works permit.",
        "external_party": "Port authority",
        "priority": "P1",
    },
    {
        "id": "REG-26",
        "source": "ACTION-AUTHORITY-TRAFFIC",
        "area": "Authority (traffic)",
        "action": (
            "Coordinate with the coast guard and the surface traffic authority for the trial areas."
        ),
        "external_party": "Coast guard",
        "priority": "P1",
    },
    {
        "id": "REG-27",
        "source": "ACTION-LEGAL",
        "area": "Legal review",
        "action": (
            "Legal review of liability, data protection and export classification of the "
            "survey payload."
        ),
        "external_party": "Legal counsel",
        "priority": "P2",
    },
    {
        "id": "REG-28",
        "source": "ACTION-OPERATIONS",
        "area": "Operations",
        "action": "Write and validate the surface operations procedure against COLREG 1972.",
        "external_party": "Operations manager",
        "priority": "P2",
    },
    {
        "id": "REG-29",
        "source": "ACTION-INDEPENDENT-REVIEW",
        "area": "Independent review",
        "action": (
            "Commission an independent review of the safety case, FMEA, FTA and STRIDE model."
        ),
        "external_party": "Independent reviewer",
        "priority": "P2",
    },
)

GATE_SPECS: tuple[JsonObject, ...] = (
    {
        "gate_id": "GATE-01",
        "name": "Hull pressure and leak integrity",
        "campaigns": ["CAM-01", "CAM-02", "CAM-10"],
        "actions": ["TL-01", "TL-11"],
    },
    {
        "gate_id": "GATE-02",
        "name": "Pool and shallow-water operation",
        "campaigns": ["CAM-03", "CAM-11"],
        "actions": ["TL-02"],
    },
    {
        "gate_id": "GATE-03",
        "name": "Sea trial, launch and recovery",
        "campaigns": ["CAM-04", "CAM-09", "CAM-12"],
        "actions": ["TL-03"],
    },
    {
        "gate_id": "GATE-04",
        "name": "EMC",
        "campaigns": ["CAM-05", "CAM-13"],
        "actions": ["TL-04"],
    },
    {
        "gate_id": "GATE-05",
        "name": "Battery safety and thermal propagation",
        "campaigns": ["CAM-06", "CAM-14"],
        "actions": ["TL-05"],
    },
    {
        "gate_id": "GATE-06",
        "name": "Vibration and shock",
        "campaigns": ["CAM-07", "CAM-15"],
        "actions": ["TL-06"],
    },
    {
        "gate_id": "GATE-07",
        "name": "HIL and payload gate end-to-end",
        "campaigns": ["CAM-08", "CAM-16"],
        "actions": ["TL-07", "TL-08"],
    },
    {
        "gate_id": "GATE-08",
        "name": "Security validation",
        "campaigns": ["CAM-17"],
        "actions": ["SEC-19", "SEC-20", "SEC-21", "SEC-22", "TL-09"],
    },
    {
        "gate_id": "GATE-09",
        "name": "Supplier, compliance and quality",
        "campaigns": ["CAM-18"],
        "actions": [f"REG-{index:02d}" for index in range(1, 22)] + ["TL-10"],
    },
    {
        "gate_id": "GATE-10",
        "name": "Regulatory, insurance, legal and independent review",
        "campaigns": ["CAM-19", "CAM-20", "CAM-21"],
        "actions": [f"REG-{index:02d}" for index in range(22, 30)],
    },
)


# ---------------------------------------------------------------------------
# Generic helpers
# ---------------------------------------------------------------------------


def _load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _load_json(path: Path) -> JsonObject:
    raw: Any = json.loads(_load_text(path))
    if not isinstance(raw, dict):
        raise SystemExit(f"{path.name} must contain a JSON object")
    return cast(JsonObject, raw)


def _load_params() -> JsonObject:
    return _load_json(PARAMS_PATH)


def _require_object(value: Any, label: str) -> JsonObject:
    if not isinstance(value, dict):
        raise SystemExit(f"{label} must be a JSON object")
    return cast(JsonObject, value)


def _require_list(value: Any, label: str) -> list[Any]:
    if not isinstance(value, list):
        raise SystemExit(f"{label} must be a JSON list")
    return value


def _strings(value: Any, label: str) -> list[str]:
    return [str(item) for item in _require_list(value, label)]


def _sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _sha256_text(text: str) -> str:
    return _sha256_bytes(text.encode("utf-8"))


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _csv_text(rows: list[Row]) -> str:
    buffer = io.StringIO()
    fieldnames = list(rows[0].keys()) if rows else []
    writer = csv.DictWriter(buffer, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _read_csv(path: Path) -> list[Row]:
    rows: list[Row] = []
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for raw in reader:
            rows.append(
                {str(key): ("" if value is None else str(value)) for key, value in raw.items()}
            )
    return rows


def _check(check_id: str, name: str, passes: bool, detail: str) -> Row:
    return {"id": check_id, "name": name, "passes": bool(passes), "detail": detail}


def _json_text(value: Any) -> str:
    return json.dumps(value, indent=2) + "\n"


def _logical_lines(text: str) -> list[tuple[int, str]]:
    """Join wrapped prose lines while keeping headings, bullets, tables and fences separate."""
    blocks: list[tuple[int, str]] = []
    buffer = ""
    start = 0
    for number, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            if buffer:
                blocks.append((start, buffer))
                buffer = ""
            continue
        if stripped[0] in "#|-" or stripped.startswith("```"):
            if buffer:
                blocks.append((start, buffer))
                buffer = ""
            blocks.append((number, stripped))
            continue
        if not buffer:
            buffer = stripped
            start = number
        else:
            buffer = f"{buffer} {stripped}"
    if buffer:
        blocks.append((start, buffer))
    return blocks


def _negation_re(params: JsonObject, key: str) -> re.Pattern[str]:
    markers = _strings(_require_object(params["boundary"], "boundary")[key], key)
    alternation = "|".join(re.escape(marker.strip()) for marker in markers)
    return re.compile(rf"\b({alternation})\b", re.IGNORECASE)


# ---------------------------------------------------------------------------
# Campaign plan
# ---------------------------------------------------------------------------


def _p9_physical_cards(project_root: Path, params: JsonObject) -> dict[str, Row]:
    inputs = _require_object(params["input_files"], "input_files")
    cards = _read_csv(project_root / str(inputs["p9_test_cards"]))
    physical = {str(row["category"]): row for row in cards if str(row["status"]) == "NOT_EXECUTED"}
    if sorted(physical) != sorted(CARD_ORDER):
        raise SystemExit(f"unexpected physical card categories: {sorted(physical)}")
    return physical


def _campaign_rows(project_root: Path, params: JsonObject) -> list[Row]:
    facilities = _require_object(params["facilities"], "facilities")
    cards = _p9_physical_cards(project_root, params)
    rows: list[Row] = []
    for index, category in enumerate(CARD_ORDER, start=1):
        card = cards[category]
        rows.append(
            {
                "campaign_id": f"CAM-{index:02d}",
                "campaign_type": "P9_PHYSICAL_CARD",
                "category": category,
                "source_card": str(card["card_id"]),
                "title": str(card["title"]),
                "objective": (
                    "Execute the P9 physical procedure and record the evidence for "
                    f"{card['card_id']}."
                ),
                "facility": str(facilities[category]),
                "article": "TBD",
                "procedure": (
                    "09-verification-and-validation/procedures/p9_test_procedures.md "
                    f"section {card['procedure_section']}"
                ),
                "pass_criteria": str(card["pass_criteria"]),
                "abort_criteria": str(card["abort_criteria"]),
                "blocking_reason": CARD_BLOCKERS[category],
                "status": "PLANNED_NOT_EXECUTED",
                "executed": "false",
                "evidence": "NONE",
            }
        )
    for offset, entry in enumerate(EXTERNAL_CAMPAIGNS, start=len(rows) + 1):
        category = str(entry["category"])
        rows.append(
            {
                "campaign_id": f"CAM-{offset:02d}",
                "campaign_type": "EXTERNAL_CAMPAIGN",
                "category": category,
                "source_card": "",
                "title": str(entry["title"]),
                "objective": str(entry["objective"]),
                "facility": str(facilities[category]),
                "article": "TBD",
                "procedure": str(entry["procedure"]),
                "pass_criteria": str(entry["pass"]),
                "abort_criteria": str(entry["abort"]),
                "blocking_reason": str(entry["blocking"]),
                "status": "PLANNED_NOT_EXECUTED",
                "executed": "false",
                "evidence": "NONE",
            }
        )
    return rows


def _campaigns_by_category(rows: list[Row]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in rows:
        counts[str(row["category"])] = counts.get(str(row["category"]), 0) + 1
    return counts


# ---------------------------------------------------------------------------
# Toolchain, security and regulatory plans
# ---------------------------------------------------------------------------


def _toolchain_rows() -> list[Row]:
    return [
        {
            "id": str(item["id"]),
            "item": str(item["item"]),
            "category": str(item["category"]),
            "purpose": str(item["purpose"]),
            "qualification_basis": str(item["qualification_basis"]),
            "current_status": str(item["current_status"]),
            "evidence": "NONE",
            "blocking": str(item["blocking"]),
            "external": "true",
        }
        for item in TOOLCHAIN_ITEMS
    ]


def _security_rows(project_root: Path, params: JsonObject) -> list[Row]:
    inputs = _require_object(params["input_files"], "input_files")
    threats = _read_csv(project_root / str(inputs["p10_threat_model"]))
    rows: list[Row] = []
    for index, threat in enumerate(threats, start=1):
        threat_id = str(threat["id"])
        rows.append(
            {
                "id": f"SEC-{index:02d}",
                "source": threat_id,
                "title": str(threat["threat"]),
                "action": (
                    "Verify the documented mitigation externally and test the attack vector "
                    f"({threat['attack_vector']})."
                ),
                "residual_band": str(threat["residual_band"]),
                "external_dependency": THREAT_DEPENDENCIES[threat_id],
                "priority": "P1" if str(threat["residual_band"]) == "HIGH" else "P2",
                "status": "NOT_IMPLEMENTED",
                "implemented": "false",
            }
        )
    for entry in SECURITY_ACTIONS:
        rows.append(
            {
                "id": str(entry["id"]),
                "source": str(entry["source"]),
                "title": str(entry["title"]),
                "action": str(entry["action"]),
                "residual_band": str(entry["residual_band"]),
                "external_dependency": str(entry["external_dependency"]),
                "priority": str(entry["priority"]),
                "status": "NOT_IMPLEMENTED",
                "implemented": "false",
            }
        )
    return rows


def _regulatory_rows(project_root: Path, params: JsonObject) -> list[Row]:
    inputs = _require_object(params["input_files"], "input_files")
    compliance = _read_csv(project_root / str(inputs["p10_compliance_roadmap"]))
    rows: list[Row] = []
    for index, item in enumerate(compliance, start=1):
        rows.append(
            {
                "id": f"REG-{index:02d}",
                "source": str(item["id"]),
                "area": f"{item['standard']} - {item['area']}",
                "action": str(item["next_action"]),
                "external_party": "TBD - accredited body or laboratory",
                "priority": str(item["priority"]),
                "status": "NOT_STARTED",
                "completed": "false",
            }
        )
    for entry in REGULATORY_ACTIONS:
        rows.append(
            {
                "id": str(entry["id"]),
                "source": str(entry["source"]),
                "area": str(entry["area"]),
                "action": str(entry["action"]),
                "external_party": str(entry["external_party"]),
                "priority": str(entry["priority"]),
                "status": "NOT_STARTED",
                "completed": "false",
            }
        )
    return rows


def _gate_rows() -> list[Row]:
    rows: list[Row] = []
    for spec in GATE_SPECS:
        campaigns = _strings(spec["campaigns"], "gate campaigns")
        actions = _strings(spec["actions"], "gate actions")
        rows.append(
            {
                "gate_id": str(spec["gate_id"]),
                "name": str(spec["name"]),
                "required_campaigns": ";".join(campaigns),
                "campaigns_required": len(campaigns),
                "campaigns_executed": 0,
                "required_actions": ";".join(actions),
                "actions_required": len(actions),
                "actions_closed": 0,
                "status": "BLOCKED_EXTERNAL",
                "evidence": "NONE",
            }
        )
    return rows


# ---------------------------------------------------------------------------
# Boundary scan
# ---------------------------------------------------------------------------


def _firmware_texts(project_root: Path, params: JsonObject) -> dict[str, str]:
    inputs = _require_object(params["input_files"], "input_files")
    root = project_root / str(inputs["firmware_root"])
    paths = sorted([*root.rglob("*.c"), *root.rglob("*.h")])
    return {path.relative_to(root).as_posix(): _load_text(path) for path in paths}


def _single_payload_path_check(project_root: Path, params: JsonObject) -> Row:
    texts = _firmware_texts(project_root, params)
    assignments = {
        name: text.count("release_energized = true")
        for name, text in texts.items()
        if "release_energized = true" in text
    }
    step_definitions = sum(
        text.count("void auv_payload_step(")
        for name, text in texts.items()
        if "tests/" not in name and name.endswith(".c")
    )
    gate = _require_object(_require_object(params["boundary"], "boundary")["payload_gate"], "gate")
    machines_text = _load_text(project_root / str(gate["state_machines"]))
    payload_machines = machines_text.count("SM-PAY-001")
    passes = (
        assignments == {"src/payload_gate.c": 1} and step_definitions == 1 and payload_machines == 1
    )
    return _check(
        "P12-BND-06",
        "Single payload path is preserved",
        passes,
        f"release assignments {assignments}; auv_payload_step definitions {step_definitions}; "
        f"SM-PAY-001 count {payload_machines}",
    )


def _release_authority_check(project_root: Path, params: JsonObject) -> Row:
    gate = _require_object(_require_object(params["boundary"], "boundary")["payload_gate"], "gate")
    adapter_text = _load_text(project_root / str(gate["swarm_adapter"]))
    mission_text = _load_text(project_root / str(gate["mission_manager"]))
    authority_match = re.search(r'"release_authority":\s*"([^"]+)"', adapter_text)
    authority = authority_match.group(1) if authority_match else "MISSING"
    passes = (
        authority == str(gate["expected_release_authority"])
        and "release_energized" not in mission_text
        and "release_authority" not in mission_text
    )
    return _check(
        "P12-BND-07",
        "Release authority is local-gate-only",
        passes,
        f"adapter authority {authority}; mission manager release authority references "
        f"{mission_text.count('release_authority')}; expected {gate['expected_release_authority']}",
    )


def _claim_check(texts: dict[str, str], params: JsonObject) -> Row:
    boundary = _require_object(params["boundary"], "boundary")
    tokens = _strings(boundary["claim_tokens"], "claim tokens")
    negation = _negation_re(params, "negation_markers")
    violations: list[str] = []
    for name, text in texts.items():
        for line_number, line in _logical_lines(text):
            lowered = line.lower()
            if any(token in lowered for token in tokens) and not negation.search(line):
                violations.append(f"{name}:{line_number}")
    return _check(
        "P12-BND-05",
        "No certification or seaworthiness claim is made",
        not violations,
        f"{len(texts)} prose documents scanned; un-negated claim lines {len(violations)}",
    )


def _forbidden_check(artifacts: dict[str, str]) -> Row:
    hits: list[str] = []
    for name, text in artifacts.items():
        for match in FORBIDDEN_IDENTIFIER_RE.finditer(text):
            hits.append(f"{name}:{match.group(0)}")
    return _check(
        "P12-BND-11",
        "Zero forbidden identifiers in generated artifacts",
        not hits,
        f"{len(artifacts)} generated artifacts scanned; forbidden identifier hits {len(hits)}",
    )


# ---------------------------------------------------------------------------
# PRR input and report
# ---------------------------------------------------------------------------


def _prr_text(
    campaigns: list[Row],
    gates: list[Row],
    threats: list[Row],
    fmea_high: list[Row],
    recommendation: str,
) -> str:
    by_category = _campaigns_by_category(campaigns)
    lines: list[str] = [
        "# P12 - Preliminary Readiness Review Input",
        "",
        "## Recommendation",
        "",
        f"`{recommendation}`",
        "",
        "The vehicle is not ready for external execution. Every campaign is planned and none "
        "has been executed; external evidence is `NONE`. No certification, class approval, "
        "seaworthiness or operational release is claimed, and release is not authorized.",
        "",
        "## Campaign summary",
        "",
        f"- Campaigns planned: {len(campaigns)}; executed: 0.",
        "- By category: "
        + ", ".join(f"{category} {count}" for category, count in sorted(by_category.items()))
        + ".",
        "",
        "## Readiness gates",
        "",
        "| Gate | Name | Campaigns required | Executed | Actions required | Closed | Status |",
        "| :--- | :--- | ---: | ---: | ---: | ---: | :--- |",
    ]
    for gate in gates:
        lines.append(
            f"| {gate['gate_id']} | {gate['name']} | {gate['campaigns_required']} | "
            f"{gate['campaigns_executed']} | {gate['actions_required']} | "
            f"{gate['actions_closed']} | {gate['status']} |"
        )
    lines.extend(
        [
            "",
            "## Top residual risks",
            "",
            "### Security threats in the residual HIGH band",
            "",
            "| Threat | Title | Residual | Required campaign |",
            "| :--- | :--- | :--- | :--- |",
        ]
    )
    for threat in threats:
        if str(threat["residual_band"]) != "HIGH":
            continue
        lines.append(
            f"| {threat['id']} | {threat['threat']} | {threat['residual_band']} | "
            f"{THREAT_DEPENDENCIES[str(threat['id'])]} |"
        )
    lines.extend(
        [
            "",
            "### FMEA failure modes in the residual HIGH band",
            "",
            "| Mode | Failure mode | Residual RPN | Requirement |",
            "| :--- | :--- | ---: | :--- |",
        ]
    )
    for row in fmea_high:
        lines.append(
            f"| {row['id']} | {row['failure_mode']} | {row['residual_rpn']} | "
            f"{row['requirement_id']} |"
        )
    lines.extend(
        [
            "",
            "## Decision",
            "",
            "- PRR outcome: not ready; external execution is required.",
            "- Release authority: local gate only; release is not authorized.",
            "- Next step: execute the campaign plan in gate order and replace this document "
            "with evidence-backed results.",
            "",
        ]
    )
    return "\n".join(lines)


def _render_report(
    campaigns: list[Row],
    toolchain: list[Row],
    security: list[Row],
    regulatory: list[Row],
    gates: list[Row],
    recommendation: str,
    status: str,
) -> str:
    by_category = _campaigns_by_category(campaigns)
    high = [row for row in security if str(row["residual_band"]) == "HIGH"]
    lines: list[str] = [
        "# P12 - External Validation Readiness Report",
        "",
        "- **Baseline:** P12 over the host-reference P0-P11 baseline of the industrial survey AUV.",
        "- **Scope:** campaign plan, toolchain plan, security roadmap, regulatory tracker, "
        "readiness gates and PRR input.",
        f"- **Status:** `{status}`",
        f"- **PRR recommendation:** `{recommendation}`",
        "- **External evidence:** NONE. Release is not authorized. No certification, class "
        "approval, seaworthiness or operational release is claimed.",
        "",
        "## 1. Campaign plan",
        "",
        f"- Campaigns: {len(campaigns)}; executed: 0; every campaign is "
        "`PLANNED_NOT_EXECUTED` with article `TBD` and evidence `NONE`.",
        "",
        "| Category | Campaigns |",
        "| :--- | ---: |",
    ]
    for category, count in sorted(by_category.items()):
        lines.append(f"| {category} | {count} |")
    lines.extend(
        [
            "",
            "## 2. Toolchain and qualification plan",
            "",
            "| Item | Category | Status |",
            "| :--- | :--- | :--- |",
        ]
    )
    for row in toolchain:
        lines.append(f"| {row['id']} {row['item']} | {row['category']} | {row['current_status']} |")
    lines.extend(
        [
            "",
            "## 3. Security roadmap",
            "",
            f"- Actions: {len(security)} (18 STRIDE threats + crypto validation, secure boot, "
            "SBOM provenance and penetration test); implemented: 0.",
            f"- Residual HIGH threats covered: {len(high)}.",
            "",
            "## 4. Regulatory tracker",
            "",
            f"- Items: {len(regulatory)} (21 P10 compliance items + partner, insurance 2, "
            "authority 2, legal, operations and independent review); completed: 0.",
            "",
            "## 5. Readiness gates",
            "",
            "| Gate | Name | Campaigns | Executed | Actions | Closed | Status |",
            "| :--- | :--- | ---: | ---: | ---: | ---: | :--- |",
        ]
    )
    for gate in gates:
        lines.append(
            f"| {gate['gate_id']} | {gate['name']} | {gate['campaigns_required']} | "
            f"{gate['campaigns_executed']} | {gate['actions_required']} | "
            f"{gate['actions_closed']} | {gate['status']} |"
        )
    lines.extend(
        [
            "",
            "## 6. Boundary scan",
            "",
            "Twelve checks are defined; their final pass/fail status is in "
            "`data/p12_results.json`. They cover card coverage, zero execution, blocked gates, "
            "PRR readiness, claim scope, single payload path, release authority, threat "
            "coverage, compliance coverage, toolchain presence, forbidden identifiers and "
            "external evidence.",
            "",
            "## 7. Provenance",
            "",
            "- Parameters, script, inputs and outputs are hashed in "
            "`data/p12_provenance.json`; no timestamps, hostname, platform or git state are "
            "recorded.",
            "",
            "## 8. Limitations",
            "",
            "- This is a plan: no campaign has been executed and no external evidence exists.",
            "- No certification, class approval, seaworthiness or operational release is "
            "claimed, and release is not authorized.",
            "- Toolchain, laboratory and authority availability are unconfirmed assumptions.",
            "",
        ]
    )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Provenance
# ---------------------------------------------------------------------------


def _input_paths(project_root: Path, params: JsonObject) -> list[str]:
    inputs = _require_object(params["input_files"], "input_files")
    keys = (
        "p9_test_cards",
        "p9_results",
        "p10_threat_model",
        "p10_compliance_roadmap",
        "p10_release_checklist",
        "p10_results",
        "state_machines",
        "swarm_adapter",
        "mission_manager",
    )
    paths = [str(inputs[key]) for key in keys]
    paths.append("10-safety-and-security/data/p10_fmea.csv")
    firmware_root = project_root / str(inputs["firmware_root"])
    paths.extend(
        sorted(
            path.relative_to(project_root).as_posix()
            for path in [*firmware_root.rglob("*.c"), *firmware_root.rglob("*.h")]
        )
    )
    return paths


def _file_entries(project_root: Path, paths: list[str]) -> list[JsonObject]:
    entries: list[JsonObject] = []
    for relative in paths:
        path = project_root / relative
        entries.append(
            {
                "path": relative,
                "sha256": _sha256_file(path),
                "size_bytes": path.stat().st_size,
            }
        )
    return entries


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------


def _build(params: JsonObject) -> JsonObject:
    expected = _require_object(params["expected"], "expected")
    policy = _require_object(params["readiness_policy"], "readiness_policy")
    inputs = _require_object(params["input_files"], "input_files")
    recommendation = str(policy["prr_recommendation"])

    campaigns = _campaign_rows(PROJECT_ROOT, params)
    toolchain = _toolchain_rows()
    security = _security_rows(PROJECT_ROOT, params)
    regulatory = _regulatory_rows(PROJECT_ROOT, params)
    gates = _gate_rows()
    threats = _read_csv(PROJECT_ROOT / str(inputs["p10_threat_model"]))
    fmea = _read_csv(PROJECT_ROOT / "10-safety-and-security/data/p10_fmea.csv")
    fmea_high = [row for row in fmea if str(row["residual_band"]) == "HIGH"]
    recommendation_ok = recommendation == "PRR_NOT_READY_EXTERNAL_EXECUTION_REQUIRED"

    physical_cards = _p9_physical_cards(PROJECT_ROOT, params)
    physical_ids = {str(row["card_id"]) for row in physical_cards.values()}
    campaign_sources = [str(row["source_card"]) for row in campaigns if row["source_card"]]
    card_coverage_ok = (
        len(campaign_sources) == len(set(campaign_sources))
        and set(campaign_sources) == physical_ids
        and len(physical_ids) == int(expected["p9_physical_cards"])
    )
    execution_ok = all(
        row["status"] == "PLANNED_NOT_EXECUTED"
        and row["executed"] == "false"
        and row["evidence"] == "NONE"
        for row in campaigns
    )
    gates_ok = len(gates) == int(expected["gates"]) and all(
        row["status"] == "BLOCKED_EXTERNAL"
        and int(row["campaigns_required"]) > 0
        and int(row["actions_required"]) > 0
        and int(row["campaigns_executed"]) == 0
        and int(row["actions_closed"]) == 0
        for row in gates
    )
    threat_ids = {str(row["id"]) for row in threats}
    security_sources = [
        str(row["source"]) for row in security if str(row["source"]).startswith("STR-")
    ]
    threats_ok = (
        len(security_sources) == len(set(security_sources))
        and set(security_sources) == threat_ids
        and len(threat_ids) == int(expected["p10_threats"])
    )
    compliance = _read_csv(PROJECT_ROOT / str(inputs["p10_compliance_roadmap"]))
    compliance_ids = {str(row["id"]) for row in compliance}
    regulatory_sources = [
        str(row["source"]) for row in regulatory if re.fullmatch(r"CMP-\d{2}", str(row["source"]))
    ]
    compliance_ok = (
        len(regulatory_sources) == len(set(regulatory_sources))
        and set(regulatory_sources) == compliance_ids
        and len(compliance_ids) == int(expected["p10_compliance"])
    )
    external_ok = (
        str(policy["external_evidence_status"]) == "NONE"
        and all(row["evidence"] == "NONE" for row in campaigns)
        and all(row["evidence"] == "NONE" for row in gates)
    )

    gate_campaign_ids = {
        campaign
        for gate in gates
        for campaign in str(gate["required_campaigns"]).split(";")
        if campaign
    }
    gate_action_ids = {
        action for gate in gates for action in str(gate["required_actions"]).split(";") if action
    }
    all_campaign_ids = {str(row["campaign_id"]) for row in campaigns}
    all_action_ids = {str(row["id"]) for row in [*toolchain, *security, *regulatory]}

    data_checks: list[Row] = [
        _check(
            "P12-BND-01",
            "All nine P9 physical cards are covered once",
            card_coverage_ok,
            f"{len(campaign_sources)} card campaigns reference {len(set(campaign_sources))} "
            f"distinct cards of {len(physical_ids)} physical cards",
        ),
        _check(
            "P12-BND-02",
            "Zero campaigns are executed",
            execution_ok,
            f"{len(campaigns)} campaigns; executed "
            f"{sum(1 for row in campaigns if row['executed'] == 'true')}; evidence rows "
            f"{sum(1 for row in campaigns if row['evidence'] != 'NONE')}",
        ),
        _check(
            "P12-BND-03",
            "All readiness gates are blocked externally",
            gates_ok,
            f"{len(gates)} gates; passed "
            f"{sum(1 for row in gates if row['status'] != 'BLOCKED_EXTERNAL')}; every gate "
            "requires campaigns and actions with 0 executed and 0 closed",
        ),
        _check(
            "P12-BND-04",
            "PRR is not ready and release is not authorized",
            recommendation_ok and not bool(policy["release_authorized"]),
            f"PRR recommendation {recommendation}; release_authorized "
            f"{policy['release_authorized']}",
        ),
        _release_authority_check(PROJECT_ROOT, params),
        _single_payload_path_check(PROJECT_ROOT, params),
        _check(
            "P12-BND-08",
            "All 18 STRIDE threats are covered",
            threats_ok,
            f"{len(security_sources)} threat actions cover {len(threat_ids)} P10 threats",
        ),
        _check(
            "P12-BND-09",
            "All 21 P10 compliance items are covered",
            compliance_ok,
            f"{len(regulatory_sources)} tracker rows cover {len(compliance_ids)} P10 items",
        ),
        _check(
            "P12-BND-10",
            "Toolchain plan is non-empty",
            len(toolchain) >= int(expected["toolchain_min"]),
            f"{len(toolchain)} toolchain items (minimum {expected['toolchain_min']})",
        ),
        _check(
            "P12-BND-12",
            "External evidence status is NONE",
            external_ok,
            "policy NONE; campaign evidence NONE; gate evidence NONE",
        ),
    ]

    provenance_inputs = _file_entries(PROJECT_ROOT, _input_paths(PROJECT_ROOT, params))

    campaign_csv = _csv_text(campaigns)
    toolchain_csv = _csv_text(toolchain)
    security_csv = _csv_text(security)
    regulatory_csv = _csv_text(regulatory)
    gates_csv = _csv_text(gates)
    prr_text = _prr_text(campaigns, gates, threats, fmea_high, recommendation)
    status = "READINESS_PLANNED_EXTERNAL_EXECUTION_REQUIRED"
    report_text = _render_report(
        campaigns, toolchain, security, regulatory, gates, recommendation, status
    )

    scanned: dict[str, str] = {
        "readiness/p12_prr_input.md": prr_text,
        "verification/p12_readiness_report.md": report_text,
        "data/p12_campaign_plan.csv": campaign_csv,
        "data/p12_toolchain_plan.csv": toolchain_csv,
        "data/p12_security_roadmap.csv": security_csv,
        "data/p12_regulatory_tracker.csv": regulatory_csv,
        "data/p12_readiness_gates.csv": gates_csv,
    }
    boundary: list[Row] = sorted(
        [*data_checks, _claim_check(scanned, params), _forbidden_check(scanned)],
        key=lambda row: str(row["id"]),
    )

    campaign_fields_ok = all(
        str(row["facility"])
        and str(row["article"]).startswith("TBD")
        and str(row["procedure"])
        and str(row["pass_criteria"])
        and str(row["abort_criteria"])
        and str(row["blocking_reason"])
        for row in campaigns
    )
    toolchain_ok = len(toolchain) >= int(expected["toolchain_min"]) and all(
        str(row["qualification_basis"]) and row["current_status"] != "QUALIFIED"
        for row in toolchain
    )
    security_ok = (
        len(security) == int(expected["security_actions"])
        and sum(1 for row in security if row["implemented"] == "true") == 0
        and sum(1 for row in security if row["residual_band"] == "HIGH")
        == int(expected["p10_residual_high"])
    )
    regulatory_ok = (
        len(regulatory) == int(expected["regulatory_items"])
        and sum(1 for row in regulatory if row["completed"] == "true") == 0
    )
    gate_linkage_ok = (
        all_campaign_ids <= gate_campaign_ids
        and gate_action_ids <= all_action_ids
        and bool(all_campaign_ids)
    )

    output_texts: dict[str, str] = {
        "data/p12_campaign_plan.csv": campaign_csv,
        "data/p12_toolchain_plan.csv": toolchain_csv,
        "data/p12_security_roadmap.csv": security_csv,
        "data/p12_regulatory_tracker.csv": regulatory_csv,
        "data/p12_readiness_gates.csv": gates_csv,
        "readiness/p12_prr_input.md": prr_text,
        "verification/p12_readiness_report.md": report_text,
    }
    date_hits = [name for name, text in output_texts.items() if DATE_TOKEN_RE.search(text)]
    provenance_outputs = [
        {"path": name, "sha256": _sha256_text(text), "size_bytes": len(text.encode("utf-8"))}
        for name, text in output_texts.items()
    ]
    provenance_ok = (
        bool(provenance_inputs)
        and len(provenance_outputs) == 7
        and all(entry["sha256"] for entry in provenance_inputs + provenance_outputs)
        and not date_hits
    )

    phase_checks: list[Row] = [
        _check(
            "P12-CAM-01",
            "Campaign plan has at least the minimum number of campaigns",
            len(campaigns) >= int(expected["campaigns_min"]),
            f"{len(campaigns)} campaigns (minimum {expected['campaigns_min']}) across "
            f"{len(_campaigns_by_category(campaigns))} categories",
        ),
        _check(
            "P12-CAM-02",
            "Every campaign has a facility, TBD article, procedure, pass/abort criteria and "
            "blocking reason",
            campaign_fields_ok,
            f"{len(campaigns)} campaigns complete",
        ),
        _check(
            "P12-TCL-01",
            "Every toolchain item has a qualification basis and none is qualified",
            toolchain_ok,
            f"{len(toolchain)} items; qualified "
            f"{sum(1 for row in toolchain if row['current_status'] == 'QUALIFIED')}",
        ),
        _check(
            "P12-SEC-01",
            "Security roadmap covers 18 threats plus 4 actions with 0 implemented",
            security_ok,
            f"{len(security)} rows; residual HIGH "
            f"{sum(1 for row in security if row['residual_band'] == 'HIGH')}; implemented "
            f"{sum(1 for row in security if row['implemented'] == 'true')}",
        ),
        _check(
            "P12-REG-01",
            "Regulatory tracker has 29 items with 0 completed",
            regulatory_ok,
            f"{len(regulatory)} rows; completed "
            f"{sum(1 for row in regulatory if row['completed'] == 'true')}",
        ),
        _check(
            "P12-GAT-01",
            "Every campaign and gate action is linked to a readiness gate",
            gate_linkage_ok,
            f"{len(all_campaign_ids)} campaigns and {len(all_action_ids)} actions linked; "
            f"gate campaign refs {len(gate_campaign_ids)}; gate action refs {len(gate_action_ids)}",
        ),
        _check(
            "P12-PRV-01",
            "Provenance hashes parameters, script, inputs and outputs",
            provenance_ok,
            f"{len(provenance_inputs)} input files hashed; {len(provenance_outputs)} outputs "
            f"hashed; date/time tokens {len(date_hits)}",
        ),
        _check(
            "P12-DET-01",
            "Generated artifacts contain no wall-clock date or time tokens",
            not date_hits,
            f"{len(output_texts) + 1} generated artifacts scanned; date/time token hits "
            f"{len(date_hits)}",
        ),
    ]
    checks = sorted([*boundary, *phase_checks], key=lambda row: str(row["id"]))
    boundary_passed = sum(1 for row in boundary if bool(row["passes"]))
    checks_passed = sum(1 for row in checks if bool(row["passes"]))

    results: JsonObject = {
        "schema": "p12-auv-external-validation-readiness-results/1.0",
        "module": str(params["module"]),
        "project": str(params["project"]),
        "vehicle": {
            "name": str(_require_object(params["vehicle"], "vehicle")["name"]),
            "scope": str(_require_object(params["vehicle"], "vehicle")["scope"]),
        },
        "readiness": {
            "level": str(policy["level"]),
            "certification_claimed": bool(policy["certification_claimed"]),
            "seaworthiness_claimed": bool(policy["seaworthiness_claimed"]),
            "release_authorized": bool(policy["release_authorized"]),
            "external_evidence_status": str(policy["external_evidence_status"]),
            "prr_recommendation": recommendation,
        },
        "status": status,
        "inputs": {
            "parameters_sha256": _sha256_file(PARAMS_PATH),
            "p9_test_cards_sha256": _sha256_file(PROJECT_ROOT / str(inputs["p9_test_cards"])),
            "p10_threat_model_sha256": _sha256_file(PROJECT_ROOT / str(inputs["p10_threat_model"])),
            "p10_compliance_roadmap_sha256": _sha256_file(
                PROJECT_ROOT / str(inputs["p10_compliance_roadmap"])
            ),
        },
        "campaigns": {
            "total": len(campaigns),
            "executed": sum(1 for row in campaigns if row["executed"] == "true"),
            "planned_not_executed": sum(
                1 for row in campaigns if row["status"] == "PLANNED_NOT_EXECUTED"
            ),
            "by_category": _campaigns_by_category(campaigns),
            "p9_physical_cards_covered": len(set(campaign_sources)),
            "evidence": "NONE",
        },
        "toolchain": {
            "items": len(toolchain),
            "qualified": sum(1 for row in toolchain if row["current_status"] == "QUALIFIED"),
            "statuses": sorted({str(row["current_status"]) for row in toolchain}),
        },
        "security": {
            "actions": len(security),
            "threats_covered": len(set(security_sources)),
            "residual_high_covered": sum(1 for row in security if row["residual_band"] == "HIGH"),
            "implemented": sum(1 for row in security if row["implemented"] == "true"),
        },
        "regulatory": {
            "items": len(regulatory),
            "p10_compliance_items_covered": len(set(regulatory_sources)),
            "completed": sum(1 for row in regulatory if row["completed"] == "true"),
        },
        "gates": {
            "total": len(gates),
            "blocked_external": sum(1 for row in gates if row["status"] == "BLOCKED_EXTERNAL"),
            "passed": sum(1 for row in gates if row["status"] == "PASSED"),
            "campaigns_executed": sum(int(row["campaigns_executed"]) for row in gates),
            "actions_closed": sum(int(row["actions_closed"]) for row in gates),
        },
        "boundary_checks": boundary,
        "provenance": {
            "path": "data/p12_provenance.json",
            "deterministic": True,
            "inputs_hashed": len(provenance_inputs),
            "outputs_hashed": len(provenance_outputs),
            "timestamps": False,
        },
        "checks": checks,
        "summary": {
            "status": status,
            "prr_recommendation": recommendation,
            "release_authorized": bool(policy["release_authorized"]),
            "campaigns_total": len(campaigns),
            "campaigns_executed": 0,
            "toolchain_items": len(toolchain),
            "security_actions": len(security),
            "security_threats_covered": len(set(security_sources)),
            "security_residual_high_covered": sum(
                1 for row in security if row["residual_band"] == "HIGH"
            ),
            "security_implemented": 0,
            "regulatory_items": len(regulatory),
            "regulatory_p10_items_covered": len(set(regulatory_sources)),
            "regulatory_completed": 0,
            "gates_total": len(gates),
            "gates_blocked": sum(1 for row in gates if row["status"] == "BLOCKED_EXTERNAL"),
            "gates_passed": sum(1 for row in gates if row["status"] == "PASSED"),
            "boundary_checks": len(boundary),
            "boundary_passed": boundary_passed,
            "checks_total": len(checks),
            "checks_passed": checks_passed,
            "external_evidence": "NONE",
        },
    }
    results_text = _json_text(results)
    provenance: JsonObject = {
        "schema": "p12-auv-provenance/1.0",
        "module": str(params["module"]),
        "generator": {
            "path": "analysis/run_p12_analysis.py",
            "sha256": _sha256_file(Path(__file__).resolve()),
        },
        "parameters": {"path": "data/p12_parameters.json", "sha256": _sha256_file(PARAMS_PATH)},
        "inputs": provenance_inputs,
        "outputs": [
            *provenance_outputs,
            {
                "path": "data/p12_results.json",
                "sha256": _sha256_text(results_text),
                "size_bytes": len(results_text.encode("utf-8")),
            },
        ],
        "deterministic": True,
        "no_timestamps": True,
        "notes": [
            "Hashes are SHA-256 over the exact file bytes.",
            "The provenance record excludes itself from its output list.",
            "Every campaign is planned only; no external evidence exists.",
        ],
    }
    return {
        "results": results,
        "results_text": results_text,
        "provenance_text": _json_text(provenance),
        "campaign_csv": campaign_csv,
        "toolchain_csv": toolchain_csv,
        "security_csv": security_csv,
        "regulatory_csv": regulatory_csv,
        "gates_csv": gates_csv,
        "prr_text": prr_text,
        "report_text": report_text,
    }


def main() -> int:
    params = _load_params()
    build = _build(params)
    _write_text(CAMPAIGN_CSV_PATH, cast(str, build["campaign_csv"]))
    _write_text(TOOLCHAIN_CSV_PATH, cast(str, build["toolchain_csv"]))
    _write_text(SECURITY_CSV_PATH, cast(str, build["security_csv"]))
    _write_text(REGULATORY_CSV_PATH, cast(str, build["regulatory_csv"]))
    _write_text(GATES_CSV_PATH, cast(str, build["gates_csv"]))
    _write_text(PRR_PATH, cast(str, build["prr_text"]))
    _write_text(REPORT_PATH, cast(str, build["report_text"]))
    _write_text(RESULTS_PATH, cast(str, build["results_text"]))
    _write_text(PROVENANCE_PATH, cast(str, build["provenance_text"]))

    results = cast(JsonObject, build["results"])
    for entry in cast(list[Row], results["checks"]):
        status = "PASS" if bool(entry["passes"]) else "FAIL"
        print(f"[{status}] {entry['id']} {entry['name']}: {entry['detail']}")
    summary = _require_object(results["summary"], "summary")
    print(
        f"summary: campaigns {summary['campaigns_total']} "
        f"(executed {summary['campaigns_executed']}), toolchain {summary['toolchain_items']}, "
        f"security {summary['security_actions']} actions "
        f"({summary['security_threats_covered']} threats, "
        f"{summary['security_residual_high_covered']} residual HIGH, "
        f"{summary['security_implemented']} implemented), "
        f"regulatory {summary['regulatory_items']} items "
        f"({summary['regulatory_completed']} completed), "
        f"gates {summary['gates_blocked']}/{summary['gates_total']} blocked, "
        f"boundary {summary['boundary_passed']}/{summary['boundary_checks']}, "
        f"checks {summary['checks_passed']}/{summary['checks_total']}"
    )
    print(f"PRR recommendation: {summary['prr_recommendation']}")
    print(f"results written to {RESULTS_PATH}")
    return 0 if int(summary["checks_passed"]) == int(summary["checks_total"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
