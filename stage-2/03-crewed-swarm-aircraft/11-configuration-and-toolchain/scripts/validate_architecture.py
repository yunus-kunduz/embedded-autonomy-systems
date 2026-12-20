#!/usr/bin/env python3
"""Validate the P2 architecture baseline for Project 03."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any, Sequence

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ARCH = Path("02-architecture")

REQUIRED_FILES: tuple[str, ...] = (
    f"{ARCH}/README.md",
    f"{ARCH}/system-architecture/system_architecture.md",
    f"{ARCH}/airframe-architecture/airframe_architecture.md",
    f"{ARCH}/power-and-propulsion-architecture/power_propulsion_architecture.md",
    f"{ARCH}/avionics-architecture/avionics_architecture.md",
    f"{ARCH}/software-architecture/software_architecture.md",
    f"{ARCH}/crew-station-architecture/crew_station_architecture.md",
    f"{ARCH}/icd/icd.md",
    f"{ARCH}/icd/icd_signals.csv",
    f"{ARCH}/state-machines/state-machines.md",
    f"{ARCH}/state-machines/state_machines.json",
    f"{ARCH}/emc/emc_applicability_matrix.md",
    f"{ARCH}/emc/emc_applicability_matrix.csv",
    f"{ARCH}/standards/standards_baseline.md",
    f"{ARCH}/budgets/preliminary_budgets.md",
    f"{ARCH}/budgets/preliminary_budgets.json",
    f"{ARCH}/dfm-dfa/dfm_dfa_plan.md",
    f"{ARCH}/trade-studies/platform_configuration_trade_study.md",
    f"{ARCH}/traceability/architecture_traceability.md",
    f"{ARCH}/traceability/component_traceability.csv",
    f"{ARCH}/pdr/pdr_checklist.md",
)

REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    f"{ARCH}/README.md": (
        "## Honesty boundary",
        "## Scope boundary",
        "## Contents",
        "## Verified results",
        "## Reproduce",
        "## Limitations and external actions",
    ),
    f"{ARCH}/system-architecture/system_architecture.md": (
        "## 1. Reference configuration",
        "## 2. Operational view",
        "## 3. Functional view",
        "## 4. Logical architecture",
        "## 5. Safety partitioning and assurance allocation",
        "## 6. Redundancy and failure concept",
        "## 7. Architecture principles",
        "## 8. Limitations",
    ),
    f"{ARCH}/icd/icd.md": (
        "## 1. Purpose and rules",
        "## 2. Signal groups",
        "## 3. Critical interface rules",
        "## 4. Data-bus allocation",
        "## 5. Configuration and verification",
        "## 6. Limitations",
    ),
    f"{ARCH}/crew-station-architecture/crew_station_architecture.md": (
        "## 1. Layout concept",
        "## 2. Controls and displays",
        "## 3. Human engineering standards",
        "## 4. Alerting",
        "## 5. Crew workload and authority",
        "## 6. Egress and survivability",
        "## 7. Limitations",
    ),
}

REQUIRED_PHRASES: dict[str, tuple[str, ...]] = {
    f"{ARCH}/README.md": (
        "not_design_released",
        "no certification",
        "no airworthiness",
        "single fail-closed",
        "not_executed",
        "36/36 sys",
        "33/33 swr",
        "23/23 saf",
    ),
    f"{ARCH}/system-architecture/system_architecture.md": (
        "unarmed",
        "no weapon",
        "single fail-closed",
        "crew",
        "dal",
        "not a certification claim",
    ),
    f"{ARCH}/crew-station-architecture/crew_station_architecture.md": (
        "mil-std-1472h",
        "mil-std-3009",
        "guarded",
        "two-action",
        "no cockpit mock-up",
    ),
}

COMPONENT_COLUMNS = [
    "component_id",
    "name",
    "type",
    "description",
    "dal",
    "sys_ids",
    "swr_ids",
    "saf_ids",
    "status",
]
ICD_COLUMNS = [
    "signal_id",
    "name",
    "source",
    "destination",
    "type",
    "units",
    "range",
    "rate_hz",
    "timeout_ms",
    "fail_safe",
    "safety_class",
]
EMC_COLUMNS = [
    "method_id",
    "name",
    "frequency_range",
    "applicability",
    "rationale",
    "project_status",
    "planned_verification",
]

KNOWN_ENDPOINTS: set[str] = {
    "IMU-1/2",
    "ADC-1/2",
    "GNSS-1/2",
    "RADALT-1/2",
    "LIDAR-1",
    "CAM-EO/IR",
    "AESA-1",
    "TCAS/ADSB-1",
    "DL-SWM",
    "GCS",
    "FCC-A",
    "FCC-B",
    "FCC-C",
    "FCC-A/B/C",
    "FCC-A/B",
    "SOC-MSN",
    "ACE-1",
    "ACE-2",
    "ACE-1/2",
    "FADEC-L/R",
    "FUEL-1",
    "ISG-L/R",
    "ELEC-270",
    "ELEC-28",
    "BATT-EMER",
    "WATCHDOG",
    "SW-PANEL",
    "PAY-CTRL",
    "PAY-GATE",
    "PAY-CELL",
    "BAY-DOOR",
    "HOTAS-F/R",
    "DISP-F/R",
    "SOC-HMI",
    "HMDS",
    "SURF-L/R",
    "GEAR",
    "BRAKE",
    "PTP-GM",
    "TAMPER",
    "SEC",
    "HMI",
    "ALL-AFDX-USERS",
    "ALL-UNITS",
}
SAFETY_CLASSES = {"CRITICAL", "SAFETY", "MISSION"}
EMC_STATUSES = {
    "PLANNED_NOT_EXECUTED",
    "NOT_APPLICABLE_TAILORED_OUT",
    "EXECUTED",
}
DAL_VALUES = {"A", "B", "C", "D"}

EXPECTED_STATE_MACHINES: dict[str, tuple[int, int, int, int]] = {
    "SM-AUTH-001": (7, 14, 2, 0),
    "SM-FBW-001": (6, 12, 2, 0),
    "SM-PG-001": (8, 13, 3, 11),
    "SM-SWM-001": (7, 12, 2, 0),
}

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
BACKTICK_RE = re.compile(r"(?<!`)`([^`\n]+)`(?!`)")
SYS_DEF_RE = re.compile(r"^\|\s*(SYS-[A-Z]+-\d{3})\s*\|", re.MULTILINE)
SWR_DEF_RE = re.compile(r"^\|\s*(SWR-[A-Z]+-\d{3})\s*\|", re.MULTILINE)
SAF_DEF_RE = re.compile(r"^\|\s*(SAF-\d{3})\s*\|", re.MULTILINE)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _read_csv(path: Path, label: str, errors: list[str]) -> list[dict[str, str]] | None:
    if not path.is_file():
        errors.append(f"missing {label}")
        return None
    with path.open(encoding="utf-8", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def _load_json(path: Path, label: str, errors: list[str]) -> dict[str, Any] | None:
    if not path.is_file():
        errors.append(f"missing {label}")
        return None
    loaded: object = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        errors.append(f"{label}: expected JSON object")
        return None
    return loaded


def _split(value: str) -> list[str]:
    return [token.strip() for token in value.split(";") if token.strip()]


def _expect(errors: list[str], condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def _validate_docs(project_root: Path, errors: list[str]) -> None:
    for relative in REQUIRED_FILES:
        if not (project_root / relative).is_file():
            errors.append(f"missing required P2 file: {relative}")
    for relative, headings in REQUIRED_HEADINGS.items():
        path = project_root / relative
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for heading in headings:
            if heading not in text:
                errors.append(f"{relative}: missing heading '{heading}'")
    for relative, phrases in REQUIRED_PHRASES.items():
        path = project_root / relative
        if not path.is_file():
            continue
        lowered = path.read_text(encoding="utf-8", errors="replace").lower()
        for phrase in phrases:
            if phrase.lower() not in lowered:
                errors.append(f"{relative}: missing required phrase '{phrase}'")


def _validate_boundary_scan(project_root: Path, errors: list[str]) -> None:
    for path in sorted((project_root / ARCH).rglob("*.md")):
        text = path.read_text(encoding="utf-8", errors="replace")
        relative = path.relative_to(project_root).as_posix()
        for token in BACKTICK_RE.findall(text):
            if FORBIDDEN_IDENTIFIER_RE.search(token):
                errors.append(f"{relative}: forbidden identifier token in `{token}`")


def _validate_components(project_root: Path, errors: list[str]) -> dict[str, int] | None:
    rows = _read_csv(
        project_root / ARCH / "traceability/component_traceability.csv",
        "component_traceability.csv",
        errors,
    )
    if rows is None:
        return None
    if rows and list(rows[0].keys()) != COMPONENT_COLUMNS:
        errors.append("component_traceability.csv: unexpected columns")
        return None
    _expect(errors, len(rows) == 36, "component_traceability.csv: expected 36 components")
    ids = [row["component_id"] for row in rows]
    _expect(errors, len(set(ids)) == len(ids), "component_traceability.csv: duplicate IDs")
    sys_doc = (
        project_root / "01-requirements/system-requirements/system_requirements.md"
    ).read_text(encoding="utf-8")
    swr_doc = (
        project_root / "01-requirements/software-requirements/software_requirements.md"
    ).read_text(encoding="utf-8")
    saf_doc = (
        project_root / "01-requirements/safety-requirements/safety_requirements.md"
    ).read_text(encoding="utf-8")
    sys_ids = set(SYS_DEF_RE.findall(sys_doc))
    swr_ids = set(SWR_DEF_RE.findall(swr_doc))
    saf_ids = set(SAF_DEF_RE.findall(saf_doc))
    covered_sys: set[str] = set()
    covered_swr: set[str] = set()
    covered_saf: set[str] = set()
    for row in rows:
        component = row["component_id"]
        _expect(errors, row["dal"] in DAL_VALUES, f"{component}: invalid DAL")
        _expect(
            errors,
            row["status"] == "ARCHITECTURE_BASELINE_NOT_IMPLEMENTED",
            f"{component}: unexpected status",
        )
        row_sys = set(_split(row["sys_ids"]))
        unknown = row_sys - sys_ids
        _expect(errors, not unknown, f"{component}: unknown SYS {sorted(unknown)}")
        covered_sys |= row_sys
        covered_swr |= set(_split(row["swr_ids"]))
        covered_saf |= set(_split(row["saf_ids"]))
    _expect(errors, covered_sys == sys_ids, "component traceability does not cover all 36 SYS")
    _expect(errors, covered_swr == swr_ids, "component traceability does not cover all 33 SWR")
    _expect(errors, covered_saf == saf_ids, "component traceability does not cover all 23 SAF")
    dal_counts = {value: sum(1 for row in rows if row["dal"] == value) for value in "ABC"}
    return {
        "components": len(rows),
        "sys": len(covered_sys),
        "swr": len(covered_swr),
        "saf": len(covered_saf),
        **{f"dal_{key}": value for key, value in dal_counts.items()},
    }


def _validate_icd(project_root: Path, errors: list[str]) -> int | None:
    rows = _read_csv(project_root / ARCH / "icd/icd_signals.csv", "icd_signals.csv", errors)
    if rows is None:
        return None
    if rows and list(rows[0].keys()) != ICD_COLUMNS:
        errors.append("icd_signals.csv: unexpected columns")
        return None
    _expect(errors, len(rows) == 49, "icd_signals.csv: expected 49 signals")
    ids = [row["signal_id"] for row in rows]
    _expect(errors, len(set(ids)) == len(ids), "icd_signals.csv: duplicate signal IDs")
    for row in rows:
        signal = row["signal_id"]
        for key in ("name", "type", "units", "range", "fail_safe"):
            _expect(errors, bool(row[key].strip()), f"{signal}: empty {key}")
        _expect(
            errors,
            row["safety_class"] in SAFETY_CLASSES,
            f"{signal}: invalid safety class",
        )
        endpoints = _split(row["source"]) + _split(row["destination"])
        unknown = [endpoint for endpoint in endpoints if endpoint not in KNOWN_ENDPOINTS]
        _expect(errors, not unknown, f"{signal}: unknown endpoints {unknown}")
        try:
            timeout = int(row["timeout_ms"])
        except ValueError:
            errors.append(f"{signal}: timeout_ms is not an integer")
            continue
        _expect(errors, timeout >= 0, f"{signal}: negative timeout")
        if row["rate_hz"] != "0":
            _expect(errors, timeout > 0, f"{signal}: periodic signal without timeout")
    by_id = {row["signal_id"]: row for row in rows}
    _expect(
        errors,
        by_id["SIG-030"]["type"].startswith("Hard-wired")
        and by_id["SIG-031"]["type"].startswith("Hard-wired")
        and by_id["SIG-029"]["type"].startswith("Hard-wired"),
        "safe/arm, inhibit and watchdog discretes must be hard-wired",
    )
    return len(rows)


def _validate_state_machines(project_root: Path, errors: list[str]) -> dict[str, int] | None:
    doc = _load_json(
        project_root / ARCH / "state-machines/state_machines.json",
        "state_machines.json",
        errors,
    )
    if doc is None:
        return None
    machines = doc.get("state_machines")
    if not isinstance(machines, list):
        errors.append("state_machines.json: missing state_machines list")
        return None
    _expect(errors, len(machines) == 4, "state_machines.json: expected 4 machines")
    seen: dict[str, tuple[int, int, int, int]] = {}
    for machine in machines:
        if not isinstance(machine, dict):
            errors.append("state_machines.json: machine is not an object")
            continue
        machine_id = str(machine.get("id", ""))
        states = machine.get("states")
        transitions = machine.get("transitions")
        globals_ = machine.get("global_transitions")
        interlocks = machine.get("release_interlocks")
        if not (
            isinstance(states, list)
            and isinstance(transitions, list)
            and isinstance(globals_, list)
            and isinstance(interlocks, list)
        ):
            errors.append(f"{machine_id}: malformed state machine")
            continue
        state_ids = [int(item["id"]) for item in states]
        _expect(
            errors,
            len(state_ids) == len(set(state_ids)),
            f"{machine_id}: duplicate state IDs",
        )
        for transition in transitions:
            _expect(
                errors,
                int(transition["from"]) in state_ids and int(transition["to"]) in state_ids,
                f"{machine_id}: transition references unknown state",
            )
        for transition in globals_:
            _expect(
                errors,
                int(transition["to"]) in state_ids,
                f"{machine_id}: global transition references unknown state",
            )
        seen[machine_id] = (
            len(states),
            len(transitions),
            len(globals_),
            len(interlocks),
        )
    _expect(
        errors,
        seen == EXPECTED_STATE_MACHINES,
        f"state machine counts differ: {seen}",
    )
    return {machine: counts[0] for machine, counts in seen.items()}


def _validate_emc(project_root: Path, errors: list[str]) -> dict[str, int] | None:
    rows = _read_csv(
        project_root / ARCH / "emc/emc_applicability_matrix.csv",
        "emc_applicability_matrix.csv",
        errors,
    )
    if rows is None:
        return None
    if rows and list(rows[0].keys()) != EMC_COLUMNS:
        errors.append("emc_applicability_matrix.csv: unexpected columns")
        return None
    _expect(errors, len(rows) == 13, "emc_applicability_matrix.csv: expected 13 methods")
    _expect(
        errors,
        len({row["method_id"] for row in rows}) == 13,
        "emc_applicability_matrix.csv: duplicate method IDs",
    )
    statuses = {row["method_id"]: row["project_status"] for row in rows}
    _expect(
        errors,
        statuses.get("RS105") == "NOT_APPLICABLE_TAILORED_OUT",
        "RS105 must remain tailored out with a documented rationale",
    )
    planned = sum(1 for value in statuses.values() if value == "PLANNED_NOT_EXECUTED")
    _expect(errors, planned == 12, "expected 12 planned EMC methods")
    for row in rows:
        _expect(
            errors,
            row["project_status"] in EMC_STATUSES,
            f"{row['method_id']}: invalid status",
        )
        _expect(
            errors,
            row["applicability"] in {"Applicable", "Tailored"},
            f"{row['method_id']}: applicability",
        )
    md = (project_root / ARCH / "emc/emc_applicability_matrix.md").read_text(encoding="utf-8")
    _expect(errors, "No EMC compliance is claimed" in md, "EMC matrix must not claim compliance")
    return {"methods": len(rows), "planned": planned}


def _validate_budgets(project_root: Path, errors: list[str]) -> dict[str, float] | None:
    doc = _load_json(
        project_root / ARCH / "budgets/preliminary_budgets.json",
        "preliminary_budgets.json",
        errors,
    )
    if doc is None:
        return None
    mtow = float(doc["reference_mtow_kg"])
    mass = doc["mass_breakdown_kg"]
    if not isinstance(mass, dict):
        errors.append("budgets: missing mass breakdown")
        return None
    total = sum(float(value) for value in mass.values())
    derived = doc["derived"]
    _expect(errors, abs(total - mtow) < 1e-6, "budgets: mass breakdown does not sum to MTOW")
    _expect(errors, derived["mtow_matches_sum"] is True, "budgets: MTOW flag is false")
    _expect(
        errors,
        abs(float(derived["payload_fraction"]) - float(mass["payload"]) / mtow) < 1e-9,
        "budgets: payload fraction mismatch",
    )
    electrical = doc["electrical"]
    generation = float(electrical["generation_kw"])
    continuous = float(electrical["continuous_load_kw"])
    peak = float(electrical["peak_load_kw"])
    _expect(errors, generation == 180.0, "budgets: expected 180 kW generation")
    _expect(errors, continuous == 142.0, "budgets: expected 142 kW continuous load")
    _expect(errors, peak == 172.0, "budgets: expected 172 kW peak load")
    _expect(
        errors, generation > continuous and generation > peak, "budgets: electrical margin negative"
    )
    return {"mtow": mtow, "payload": float(mass["payload"]), "generation_kw": generation}


def _validate_pdr(project_root: Path, errors: list[str]) -> None:
    text = (project_root / ARCH / "pdr/pdr_checklist.md").read_text(encoding="utf-8")
    rows = [line for line in text.splitlines() if re.match(r"^\| \d+ \|", line)]
    _expect(errors, len(rows) == 20, "PDR checklist: expected 20 criteria")
    passed = sum(1 for line in rows if "| PASS" in line)
    _expect(errors, passed == 20, f"PDR checklist: expected 20 PASS, found {passed}")
    _expect(errors, text.count("| OA-") == 5, "PDR checklist: expected 5 open actions")
    _expect(
        errors,
        "PASS with open actions" in text,
        "PDR checklist: decision statement missing",
    )


def _validate_cross_docs(project_root: Path, errors: list[str]) -> None:
    trade = (project_root / ARCH / "trade-studies/platform_configuration_trade_study.md").read_text(
        encoding="utf-8"
    )
    for decision in (
        "Tandem 2 crew",
        "twin low-bypass turbofan",
        "blended wing-body",
        "internal centre-fuselage bay",
        "Side stick + HOTAS",
        "Certification basis unresolved",
    ):
        _expect(
            errors, decision.lower() in trade.lower(), f"trade study missing decision: {decision}"
        )
    allocation = project_root / "00-program-management/engineering-plan/discipline_allocation.md"
    _expect(errors, allocation.is_file(), "missing discipline allocation")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def validate(project_root: Path) -> list[str]:
    errors: list[str] = []
    _validate_docs(project_root, errors)
    _validate_boundary_scan(project_root, errors)
    _validate_components(project_root, errors)
    _validate_icd(project_root, errors)
    _validate_state_machines(project_root, errors)
    _validate_emc(project_root, errors)
    _validate_budgets(project_root, errors)
    _validate_pdr(project_root, errors)
    _validate_cross_docs(project_root, errors)
    return errors


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project-root",
        type=Path,
        default=PROJECT_ROOT,
        help="Project 03 root directory (defaults to the path derived from this script).",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    errors = validate(args.project_root)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("Architecture validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
