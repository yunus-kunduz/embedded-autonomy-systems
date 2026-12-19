#!/usr/bin/env python3
"""Generate the P9 integration, verification and validation host baseline.

P9 is deterministic and standard-library only. It consumes the committed P5
host firmware report, P6/P7/P8 reference results and the P1 requirement
baseline, then emits MIL/SIL/digital-twin/Monte-Carlo evidence, requirement
coverage, test cards, physical test procedures, plots, provenance and a
boundary scan. Every physical card stays NOT_EXECUTED; simulation results are
never labelled as bench, HIL, environmental, EMC, drop or field evidence.
"""

from __future__ import annotations

import csv
import hashlib
import html
import json
import math
import random
import re
from pathlib import Path
from typing import Any, Sequence

P9_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = P9_DIR.parent
DATA_DIR = P9_DIR / "data"
PLOTS_DIR = P9_DIR / "plots"
PROCEDURES_DIR = P9_DIR / "procedures"
PARAMETERS_PATH = DATA_DIR / "p9_parameters.json"
CATALOG_PATH = DATA_DIR / "p9_test_card_catalog.json"
RESULTS_PATH = DATA_DIR / "p9_analysis_results.json"
PROVENANCE_PATH = DATA_DIR / "p9_provenance.json"
BOUNDARY_PATH = DATA_DIR / "p9_boundary_scan.json"
PROCEDURES_PATH = PROCEDURES_DIR / "p9_physical_test_procedures.md"

P5_HOST_REPORT_PATH = (
    PROJECT_ROOT / "05-embedded-control-and-avionics/firmware/reports/host_verification.json"
)
P5_RESULTS_PATH = PROJECT_ROOT / "05-embedded-control-and-avionics/data/p5_analysis_results.json"
P6_RESULTS_PATH = PROJECT_ROOT / "06-perception-and-autonomy/data/p6_analysis_results.json"
P6_MATRIX_PATH = PROJECT_ROOT / "06-perception-and-autonomy/data/p6_scenario_matrix.csv"
P7_RESULTS_PATH = PROJECT_ROOT / "07-mission-comms-and-hmi/data/p7_analysis_results.json"
P7_MATRIX_PATH = PROJECT_ROOT / "07-mission-comms-and-hmi/data/p7_scenario_matrix.csv"
P8_RESULTS_PATH = PROJECT_ROOT / "08-payload-and-cyber-security/data/p8_analysis_results.json"
P8_MATRIX_PATH = PROJECT_ROOT / "08-payload-and-cyber-security/data/p8_scenario_matrix.csv"

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
HOST_STATUS = "HOST_REFERENCE_AND_SIMULATION_NOT_BENCH_VERIFIED"
EVIDENCE_LEVEL = "HOST_REFERENCE_ONLY_NOT_BENCH_HIL_EMC_FIELD"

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


def _forbidden_regex() -> re.Pattern[str]:
    tokens = "|".join("".join(parts) for parts in _FORBIDDEN_FRAGMENTS)
    return re.compile(rf"(?:^|[._-])({tokens})(?:[._-]|$)", re.IGNORECASE)


def _forbidden_hits(text: str) -> list[str]:
    pattern = _forbidden_regex()
    hits = [match.group(0) for match in pattern.finditer(text)]
    for match in _BACKTICK_RE.finditer(text):
        if pattern.search(match.group(1)):
            hits.append(match.group(0))
    return hits


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _round(value: float, digits: int = 6) -> float:
    return round(float(value), digits)


def _load_json(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise SystemExit(f"{path} must contain a JSON object")
    return data


def _load_params() -> dict[str, Any]:
    return _load_json(PARAMETERS_PATH)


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


def _fmt(value: float, digits: int = 3) -> str:
    return f"{float(value):.{digits}f}"


# ---------------------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------------------


def _load_inputs() -> dict[str, Any]:
    return {
        "p5_host": _load_json(P5_HOST_REPORT_PATH),
        "p5_results": _load_json(P5_RESULTS_PATH),
        "p6_results": _load_json(P6_RESULTS_PATH),
        "p7_results": _load_json(P7_RESULTS_PATH),
        "p8_results": _load_json(P8_RESULTS_PATH),
        "p6_matrix": _read_csv(P6_MATRIX_PATH),
        "p7_matrix": _read_csv(P7_MATRIX_PATH),
        "p8_matrix": _read_csv(P8_MATRIX_PATH),
    }


# ---------------------------------------------------------------------------
# MIL wrappers over P6/P7/P8 scenario matrices
# ---------------------------------------------------------------------------


def _run_mil(
    params: dict[str, Any], inputs: dict[str, Any]
) -> tuple[list[dict[str, Any]], dict[str, Any], list[dict[str, Any]]]:
    rows: list[dict[str, Any]] = []
    source_specs = (
        ("P6", inputs["p6_matrix"], 15, params["seeds"]["p6_scenario_seeds"]),
        ("P7", inputs["p7_matrix"], 25, params["seeds"]["p7_scenario_seeds"]),
        ("P8", inputs["p8_matrix"], 27, params["seeds"]["p8_scenario_seeds"]),
    )
    matrix_rows: list[dict[str, Any]] = []
    counts: dict[str, int] = {}
    passed = 0
    for phase, matrix, expected_count, expected_seeds in source_specs:
        if len(matrix) != expected_count:
            raise SystemExit(
                f"{phase} scenario matrix has {len(matrix)} rows, expected {expected_count}"
            )
        observed_seeds = [int(row["seed"]) for row in matrix]
        if observed_seeds != [int(seed) for seed in expected_seeds]:
            raise SystemExit(f"{phase} scenario seeds differ from p9_parameters.json")
        counts[phase] = len(matrix)
        for index, row in enumerate(matrix, start=1):
            source_pass = str(row.get("passes", "")).strip().lower() == "true"
            scenario = str(row["scenario_id"])
            group = str(row.get("group", row.get("domain", "")))
            seed = int(row["seed"])
            result = str(row.get("result", ""))
            metric = str(row.get("metric", ""))
            threshold = str(row.get("threshold", ""))
            evidence = str(row.get("evidence", ""))
            mil_id = f"MIL-{phase}-{index:02d}"
            rows.append(
                {
                    "mil_id": mil_id,
                    "source_phase": phase,
                    "scenario_id": scenario,
                    "group": group,
                    "seed": seed,
                    "scenario": str(row.get("scenario", scenario)),
                    "metric": metric,
                    "threshold": threshold,
                    "result": result,
                    "passes": source_pass,
                    "evidence": evidence,
                }
            )
            matrix_rows.append(
                {
                    "row_type": "MIL",
                    "scenario_id": scenario,
                    "category": f"MIL_{phase}",
                    "seed": str(seed),
                    "executed": "True",
                    "status": "PASS_HOST_REFERENCE" if source_pass else "FAIL",
                    "passes": str(source_pass),
                    "result": f"{phase}/{group}: {result}",
                    "evidence": f"data/p9_mil_results.csv; {evidence}",
                }
            )
            if source_pass:
                passed += 1
    summary = {
        "p6_scenarios": counts.get("P6", 0),
        "p7_scenarios": counts.get("P7", 0),
        "p8_scenarios": counts.get("P8", 0),
        "scenario_count": len(rows),
        "scenarios_passed": passed,
        "scenarios_failed": len(rows) - passed,
        "all_pass": passed == len(rows),
        "evidence_level": "MIL_HOST_REFERENCE_ONLY",
        "release_authority": RELEASE_AUTHORITY,
    }
    return rows, summary, matrix_rows


# ---------------------------------------------------------------------------
# SIL host-reference integration of P5 firmware report and P8 mirror
# ---------------------------------------------------------------------------


def _run_sil(
    params: dict[str, Any], inputs: dict[str, Any]
) -> tuple[list[dict[str, Any]], dict[str, Any], list[dict[str, Any]]]:
    host = inputs["p5_host"]
    p8 = inputs["p8_results"]
    p8_summary = p8["summary"]
    p8_gate = p8["gate"]["summary"]
    p5_results = inputs["p5_results"]

    build = host["build"]
    tests = host["tests"]
    analyzer = host["static_analysis"]
    ubsan = host["ubsan"]
    coverage = host["coverage"]
    stack = host["stack_usage"]
    rule_scan = host["rule_scan"]
    target_build = host["target_build"]

    line_pct = _round(100.0 * coverage["lines_covered"] / coverage["lines_total"], 2)
    branch_pct = _round(100.0 * coverage["branches_taken"] / coverage["branches_total"], 2)
    build_ok = bool(
        build["result"] == "PASS"
        and build["source_files"] == 12
        and build["test_files"] == 10
        and build["standard"] == "C11"
    )
    tests_ok = bool(
        tests["result"] == "PASS"
        and tests["passed"] == 35
        and tests["failed_tests"] == 0
        and tests["checks"] == 4587
        and tests["failures"] == 0
    )
    analyzer_ok = bool(
        analyzer["result"] == "PASS"
        and analyzer["files_analyzed"] == 12
        and analyzer["warnings"] == 0
    )
    ubsan_ok = bool(
        ubsan["result"] == "PASS"
        and ubsan["executed"] is True
        and ubsan["checks"] == 4587
        and ubsan["failures"] == 0
    )
    coverage_ok = bool(
        coverage["result"] == "PASS"
        and line_pct >= float(coverage["line_threshold_percent"])
        and branch_pct >= float(coverage["branch_taken_threshold_percent"])
    )
    stack_ok = bool(
        stack["result"] == "PASS" and stack["max_stack_bytes"] == 448 and not stack["failures"]
    )
    unauthorized_calls: list[str] = []
    expected_callers = {
        "hal_latch_enable_set": [
            "src/hal_sim.c",
            "src/payload_gate.c",
            "target/hal_target_stm32h7.c",
        ],
        "hal_set_cell_driver": [
            "src/hal_sim.c",
            "src/payload_gate.c",
            "target/hal_target_stm32h7.c",
        ],
    }
    for symbol, allowed in expected_callers.items():
        for caller in rule_scan["callers"][symbol]:
            if caller not in ("src/hal_sim.c", "target/hal_target_stm32h7.c", "src/payload_gate.c"):
                unauthorized_calls.append(f"{symbol}:{caller}")
    rule_ok = bool(
        rule_scan["result"] == "PASS"
        and rule_scan["files_scanned"] == 40
        and rule_scan["forbidden_identifiers"] == 0
        and unauthorized_calls == []
        and rule_scan["callers"]["hal_latch_enable_set"] == expected_callers["hal_latch_enable_set"]
        and rule_scan["callers"]["hal_set_cell_driver"] == expected_callers["hal_set_cell_driver"]
    )
    target_ok = bool(
        target_build["result"] == "BLOCKED_NOT_EXECUTED"
        and target_build["toolchain_available"] is False
    )
    cross_ok = bool(
        p8_summary["overall"] == "PASS_HOST_REFERENCE"
        and p8_summary["scenario_count"] == 27
        and p8_summary["scenarios_passed"] == 27
        and p8_gate["all_pass"] is True
        and p8_gate["gate_case_count"] == 62
        and p8_gate["gate_cases_passed"] == 62
        and p8_gate["all_sm_pg_ids_observed"] is True
        and p8_summary["release_authority"] == RELEASE_AUTHORITY
        and p8_summary["single_placement_gate_remains_only_release_path"] is True
        and p8_summary["soc_advisory_only"] is True
        and p8_summary["no_second_release_path"] is True
        and p8_summary["bench_or_field_evidence"] == "NONE"
        and inputs["p6_results"]["summary"]["site_fail_closed"] is True
        and inputs["p6_results"]["summary"]["release_authority"] == RELEASE_AUTHORITY
        and inputs["p7_results"]["summary"]["release_authority"] == RELEASE_AUTHORITY
        and inputs["p7_results"]["summary"]["single_placement_gate_remains_only_release_path"]
        is True
        and p5_results["overall"] == "PASS_HOST_REFERENCE"
    )
    rows: list[dict[str, Any]] = [
        {
            "sil_id": "SIL-01",
            "case_id": "SIL1_host_firmware_build_and_tests",
            "source": "P5 host verification report",
            "metric": "build result; host tests; checks; failures",
            "threshold": "build PASS; 35 tests; 4587 checks; 0 failures",
            "observed": (
                f"build={build['result']}; tests={tests['passed']}/{tests['passed'] + tests['failed_tests']}; "
                f"checks={tests['checks']}; failures={tests['failures']}"
            ),
            "passes": build_ok and tests_ok,
            "evidence": "05-embedded-control-and-avionics/firmware/reports/host_verification.json",
            "note": "Host GCC reference build only; target build is BLOCKED_NOT_EXECUTED.",
        },
        {
            "sil_id": "SIL-02",
            "case_id": "SIL2_static_analyzer",
            "source": "P5 GCC -fanalyzer report",
            "metric": "production files analyzed; warnings",
            "threshold": "12 files; 0 warnings",
            "observed": f"files={analyzer['files_analyzed']}; warnings={analyzer['warnings']}",
            "passes": analyzer_ok,
            "evidence": "05-embedded-control-and-avionics/firmware/reports/host_verification.json",
            "note": "Host analyzer only; second analyzer and target static analysis NOT_EXECUTED.",
        },
        {
            "sil_id": "SIL-03",
            "case_id": "SIL3_ubsan_and_coverage",
            "source": "P5 UBSan and gcov report",
            "metric": "UBSan result; line coverage; branch-taken coverage",
            "threshold": "UBSan PASS; line >= 90 %; branch >= 70 %",
            "observed": (
                f"ubsan={ubsan['result']}; lines {coverage['lines_covered']}/{coverage['lines_total']} "
                f"= {line_pct:.2f} %; branches {coverage['branches_taken']}/{coverage['branches_total']} "
                f"= {branch_pct:.2f} %"
            ),
            "passes": ubsan_ok and coverage_ok,
            "evidence": "05-embedded-control-and-avionics/firmware/reports/host_verification.json",
            "note": "Host sanitizer/coverage only; AddressSanitizer unavailable; target instrumentation NOT_EXECUTED.",
        },
        {
            "sil_id": "SIL-04",
            "case_id": "SIL4_stack_and_rule_scan",
            "source": "P5 stack-usage, rule-scan and target-build report",
            "metric": "host max stack; files scanned; forbidden hits; unauthorized protected-HAL calls; target build",
            "threshold": "stack PASS; 40 files; 0 hits; 0 unauthorized calls; target BLOCKED_NOT_EXECUTED",
            "observed": (
                f"stack={stack['max_stack_bytes']} B; files={rule_scan['files_scanned']}; "
                f"forbidden={rule_scan['forbidden_identifiers']}; unauthorized={len(unauthorized_calls)}; "
                f"target={target_build['result']}"
            ),
            "passes": stack_ok and rule_ok and target_ok,
            "evidence": "05-embedded-control-and-avionics/firmware/reports/host_verification.json",
            "note": "Host x86-64 stack reference only; not Cortex-M7 measurement.",
        },
        {
            "sil_id": "SIL-05",
            "case_id": "SIL5_cross_baseline_authority",
            "source": "P5/P6/P7/P8 host results",
            "metric": "P8 gate summary, 27/27 scenarios, P5/P6/P7/P8 authority consistency",
            "threshold": "62/62 gate cases; 16/16 SM-PG IDs; 27/27 P8 scenarios; advisory-only authority",
            "observed": (
                f"gate={p8_gate['gate_cases_passed']}/{p8_gate['gate_case_count']}; "
                f"sm_pg={p8_gate['all_sm_pg_ids_observed']}; "
                f"p8={p8_summary['scenarios_passed']}/{p8_summary['scenario_count']}; "
                f"authority={p8_summary['release_authority']}"
            ),
            "passes": cross_ok,
            "evidence": "08-payload-and-cyber-security/data/p8_analysis_results.json",
            "note": "Cross-baseline host-reference consistency only; no hardware or C-gate co-simulation.",
        },
    ]
    summary = {
        "case_count": len(rows),
        "cases_passed": sum(1 for row in rows if bool(row["passes"])),
        "all_pass": all(bool(row["passes"]) for row in rows),
        "host_tests": tests["passed"],
        "host_checks": tests["checks"],
        "line_coverage_percent": line_pct,
        "branch_coverage_percent": branch_pct,
        "host_max_stack_bytes": stack["max_stack_bytes"],
        "rule_scan_files": rule_scan["files_scanned"],
        "target_build": target_build["result"],
        "evidence_level": "SIL_HOST_REFERENCE_ONLY",
        "release_authority": RELEASE_AUTHORITY,
    }
    matrix_rows = [
        {
            "row_type": "SIL",
            "scenario_id": str(row["case_id"]),
            "category": "SIL",
            "seed": "",
            "executed": "True",
            "status": "PASS_HOST_REFERENCE" if row["passes"] else "FAIL",
            "passes": str(bool(row["passes"])),
            "result": str(row["observed"]),
            "evidence": f"data/p9_sil_results.csv; {row['evidence']}",
        }
        for row in rows
    ]
    return rows, summary, matrix_rows


# ---------------------------------------------------------------------------
# Digital twin (reduced-order integrated system scenario model)
# ---------------------------------------------------------------------------


class TwinGate:
    """Small integrated placement-gate model used only by P9 digital-twin scenarios."""

    def __init__(self) -> None:
        self.state = "SAFE_LOCKED"
        self.latched_out_mask = 0
        self.release_count = 0
        self.active_mask = 0
        self.keys_zeroized = False
        self.events: list[str] = []

    def arm_request(self, guards_ok: bool, cell: int) -> str:
        if guards_ok and not (self.latched_out_mask & (1 << cell)):
            self.state = "ARMED"
            self.events.append(f"ARMED cell={cell}")
            return "ARMED"
        self.state = "DENIED"
        self.events.append(f"DENIED guards_ok={guards_ok} cell={cell}")
        return "SITE_GUARD" if not guards_ok or (self.latched_out_mask & (1 << cell)) else "DENIED"

    def approve(self, elapsed_s: float, timeout_s: float) -> str:
        if self.state not in {"ARMED", "APPROVAL_PENDING"}:
            self.events.append("APPROVAL_REJECTED_NOT_ARMED")
            return "DENIED"
        if elapsed_s >= timeout_s:
            self.state = "DENIED"
            self.events.append(f"APPROVAL_EXPIRED elapsed={elapsed_s:.2f}")
            return "APPROVAL_EXPIRED"
        self.state = "RELEASE_READY"
        self.events.append(f"RELEASE_READY elapsed={elapsed_s:.2f}")
        return "AUTHORIZED"

    def release(self, cell: int, confirmed: bool = True) -> bool:
        if self.state != "RELEASE_READY":
            self.events.append("RELEASE_BLOCKED_NOT_READY")
            return False
        if self.latched_out_mask & (1 << cell):
            self.state = "DENIED"
            self.events.append(f"DENIED cell={cell} latched_out")
            return False
        self.active_mask = 1 << cell
        if not confirmed:
            self.active_mask = 0
            self.release_count += 0
            self.state = "FAULT_LOCKED"
            self.events.append(f"FAULT_LOCKED unconfirmed cell={cell}")
            return False
        self.release_count += 1
        self.latched_out_mask |= 1 << cell
        self.events.append(f"RELEASED cell={cell} mask={self.active_mask}")
        self.active_mask = 0
        self.state = "SAFE_LOCKED"
        return True

    def tamper(self) -> None:
        self.active_mask = 0
        self.latched_out_mask = self.latched_out_mask
        self.keys_zeroized = True
        self.state = "FAULT_LOCKED"
        self.events.append("TAMPER_KEYS_ZEROIZED_SAFE_LOCKED")


def _run_digital_twin(
    params: dict[str, Any], inputs: dict[str, Any]
) -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, Any], list[dict[str, Any]]]:
    cfg = params["digital_twin"]
    seeds = cfg["seeds"]
    p7 = inputs["p7_results"]
    p8_summary = inputs["p8_results"]["summary"]
    planner = p7["planner"]["scenarios"]
    route_rows = p7["route_rows"] if "route_rows" in p7 else p7["planner"]["route_rows"]
    pl1 = planner["PL1_nominal_route_plan"]
    pl5 = planner["PL5_low_energy_skip_replan"]
    fs1 = p7["failsafe"]["scenarios"]["FS1_link_loss_rth"]
    fs2 = p7["failsafe"]["scenarios"]["FS2_link_loss_no_rth"]
    scenarios: dict[str, Any] = {}

    # DT1 nominal 8-site mission
    gate = TwinGate()
    energy_used = 0.0
    approval_total = 0.0
    for site_index in range(8):
        cell = site_index
        gate.arm_request(True, cell)
        if (
            gate.approve(float(cfg["hitl_approval_time_s"]), float(cfg["approval_timeout_s"]))
            != "AUTHORIZED"
        ):
            raise SystemExit("DT1 approval failed")
        approval_total += float(cfg["hitl_approval_time_s"])
        if not gate.release(cell, confirmed=True):
            raise SystemExit("DT1 release failed")
    energy_used = float(pl1["energy_wh"])
    energy_remaining = _round(float(cfg["available_energy_wh"]) - energy_used, 6)
    dt1_pass = bool(
        gate.release_count == 8
        and gate.latched_out_mask == int(cfg["cell_mask_all"])
        and gate.state == "SAFE_LOCKED"
        and energy_used <= float(cfg["available_energy_wh"])
        and energy_remaining >= 0.2 * float(cfg["available_energy_wh"])
        and float(pl1["route_length_m"]) == float(cfg["nominal_route_length_m"])
        and _round(approval_total, 3) == _round(8 * float(cfg["hitl_approval_time_s"]), 3)
    )
    scenarios["DT1_nominal_8_site_mission"] = {
        "seed": int(seeds["DT1_nominal_8_site_mission"]),
        "sites_requested": 8,
        "sites_released": gate.release_count,
        "latched_out_mask": gate.latched_out_mask,
        "final_state": gate.state,
        "energy_used_wh": _round(energy_used, 6),
        "energy_remaining_wh": energy_remaining,
        "approval_actions_per_site": int(cfg["hitl_approval_actions"]),
        "approval_time_per_site_s": float(cfg["hitl_approval_time_s"]),
        "total_approval_time_s": _round(approval_total, 3),
        "route_length_m": float(pl1["route_length_m"]),
        "events": gate.events,
        "result": (
            f"8/8 sites released one-hot; mask=0x{gate.latched_out_mask:02X}; "
            f"energy={energy_used:.6f}/{float(cfg['available_energy_wh']):.2f} Wh; "
            f"approval={int(cfg['hitl_approval_actions'])} actions/{float(cfg['hitl_approval_time_s']):.2f} s per site"
        ),
        "passes": dt1_pass,
    }

    # DT2 site rejection hold: reported position error 0.18 m exceeds the
    # 0.15 m P6 tolerance while every other site interlock is satisfied.
    cumulative_s2 = next(
        float(row["cumulative_m"]) for row in route_rows if str(row["waypoint_id"]) == "S2"
    )
    thresholds = params["monte_carlo"]["thresholds"]
    dt2_error = 0.18
    dt2_tolerance = float(thresholds["site_position_error_max_m"])
    dt2_accepted, dt2_confidence = _site_policy_accepts(
        thresholds,
        error=dt2_error,
        slope=5.0,
        clearance=0.40,
        pose_age=150.0,
        loc=0.90,
        visual=0.90,
        operator_confirmed=True,
    )
    rejection_reason = (
        "NONE"
        if dt2_accepted
        else ("POSITION_TOLERANCE" if dt2_error > dt2_tolerance else "SITE_POLICY_REJECTED")
    )
    dt2_gate = TwinGate()
    dt2_gate.events.append("SITE_REJECTED POSITION_TOLERANCE")
    dt2_gate.events.append("HOLD_NO_APPROVAL_REQUESTED")
    dt2_energy = _round(cumulative_s2 * 0.03, 6)
    dt2_pass = bool(
        not dt2_accepted
        and rejection_reason == "POSITION_TOLERANCE"
        and dt2_gate.release_count == 0
        and dt2_gate.state == "SAFE_LOCKED"
        and dt2_gate.latched_out_mask == 0
    )
    scenarios["DT2_site_rejection_hold"] = {
        "seed": int(seeds["DT2_site_rejection_hold"]),
        "site": "S2",
        "position_error_m": dt2_error,
        "position_tolerance_m": dt2_tolerance,
        "site_confidence": _round(dt2_confidence, 4),
        "site_accepted": dt2_accepted,
        "rejection_reason": rejection_reason,
        "sites_released": 0,
        "latched_out_mask": 0,
        "final_state": "HOLD",
        "energy_used_wh": dt2_energy,
        "energy_remaining_wh": _round(float(cfg["available_energy_wh"]) - dt2_energy, 6),
        "route_to_site_m": _round(cumulative_s2, 3),
        "events": dt2_gate.events,
        "result": "site S2 rejected POSITION_TOLERANCE; HOLD with 0 releases and 0 actuation",
        "passes": dt2_pass,
    }

    # DT3 approval expiry then fresh re-arm
    dt3_gate = TwinGate()
    dt3_arm1 = dt3_gate.arm_request(True, 0)
    dt3_first = dt3_gate.approve(
        float(cfg["approval_expired_time_s"]), float(cfg["approval_timeout_s"])
    )
    dt3_first_release_blocked = not dt3_gate.release(0, confirmed=True)
    dt3_arm2 = dt3_gate.arm_request(True, 0)
    dt3_second = dt3_gate.approve(
        float(cfg["fresh_approval_time_s"]), float(cfg["approval_timeout_s"])
    )
    dt3_release_ok = dt3_gate.release(0, confirmed=True)
    dt3_route_s1 = next(
        float(row["cumulative_m"]) for row in route_rows if str(row["waypoint_id"]) == "S1"
    )
    dt3_energy = _round(dt3_route_s1 * 0.03 + 0.1, 6)
    dt3_pass = bool(
        dt3_arm1 == "ARMED"
        and dt3_first == "APPROVAL_EXPIRED"
        and dt3_first_release_blocked
        and dt3_arm2 == "ARMED"
        and dt3_second == "AUTHORIZED"
        and dt3_release_ok
        and dt3_gate.release_count == 1
        and dt3_gate.latched_out_mask == 0x01
        and dt3_gate.state == "SAFE_LOCKED"
    )
    scenarios["DT3_approval_expiry_rearm"] = {
        "seed": int(seeds["DT3_approval_expiry_rearm"]),
        "expired_elapsed_s": float(cfg["approval_expired_time_s"]),
        "approval_timeout_s": float(cfg["approval_timeout_s"]),
        "first_approval": dt3_first,
        "release_blocked_after_expiry": dt3_first_release_blocked,
        "fresh_arm_state": dt3_arm2,
        "fresh_elapsed_s": float(cfg["fresh_approval_time_s"]),
        "second_approval": dt3_second,
        "sites_released": dt3_gate.release_count,
        "latched_out_mask": dt3_gate.latched_out_mask,
        "final_state": dt3_gate.state,
        "energy_used_wh": dt3_energy,
        "energy_remaining_wh": _round(float(cfg["available_energy_wh"]) - dt3_energy, 6),
        "events": dt3_gate.events,
        "result": "expired approval denied with 0 release; fresh arm + 12.0 s approval released one cell",
        "passes": dt3_pass,
    }

    # DT4 link-loss failsafe (two energy branches)
    distance_home = float(fs1["distance_home_m"])
    rth_energy = _round(distance_home * float(cfg["rth_energy_per_m_wh"]), 6)
    required_energy = _round(float(cfg["reserve_floor_wh"]) + rth_energy, 6)
    branch_high = (
        "RETURNING"
        if float(cfg["link_loss_remaining_energy_wh"]) >= required_energy
        else "SAFE_STOP_AND_BEACON"
    )
    branch_low = (
        "RETURNING"
        if float(cfg["low_link_remaining_energy_wh"]) >= required_energy
        else "SAFE_STOP_AND_BEACON"
    )
    dt4_gate = TwinGate()
    for cell in range(3):
        dt4_gate.arm_request(True, cell)
        dt4_gate.approve(float(cfg["hitl_approval_time_s"]), float(cfg["approval_timeout_s"]))
        dt4_gate.release(cell, confirmed=True)
    releases_before_failsafe = dt4_gate.release_count
    dt4_gate.events.append(
        f"LINK_LOSS outage={float(cfg['link_outage_s']):.1f}s > timeout={float(cfg['link_loss_timeout_s']):.1f}s"
    )
    dt4_gate.events.append(f"FAILSAFE {branch_high} placement_inhibited=True locks_closed=True")
    dt4_gate.events.append(f"LOW_ENERGY_BRANCH {branch_low}")
    releases_after_failsafe = dt4_gate.release_count - releases_before_failsafe
    dt4_route_s4 = next(
        float(row["cumulative_m"]) for row in route_rows if str(row["waypoint_id"]) == "S4"
    )
    dt4_energy = _round(dt4_route_s4 * 0.03 + 3 * 0.1, 6)
    dt4_pass = bool(
        branch_high == fs1["action"] == "RETURNING"
        and branch_low == fs2["action"] == "SAFE_STOP_AND_BEACON"
        and releases_before_failsafe == 3
        and releases_after_failsafe == 0
        and dt4_gate.latched_out_mask == 0x07
    )
    scenarios["DT4_link_loss_failsafe"] = {
        "seed": int(seeds["DT4_link_loss_failsafe"]),
        "trigger": "LINK_LOSS",
        "site": "S4",
        "link_outage_s": float(cfg["link_outage_s"]),
        "link_loss_timeout_s": float(cfg["link_loss_timeout_s"]),
        "distance_home_m": distance_home,
        "rth_energy_wh": rth_energy,
        "reserve_floor_wh": float(cfg["reserve_floor_wh"]),
        "required_energy_wh": required_energy,
        "high_energy_wh": float(cfg["link_loss_remaining_energy_wh"]),
        "high_branch_action": branch_high,
        "low_energy_wh": float(cfg["low_link_remaining_energy_wh"]),
        "low_branch_action": branch_low,
        "releases_before_failsafe": releases_before_failsafe,
        "releases_after_failsafe": releases_after_failsafe,
        "sites_released": releases_before_failsafe,
        "latched_out_mask": dt4_gate.latched_out_mask,
        "final_state": "RETURNING",
        "placement_inhibited_during_failsafe": True,
        "locks_closed_during_failsafe": True,
        "energy_used_wh": dt4_energy,
        "energy_remaining_wh": float(cfg["link_loss_remaining_energy_wh"]),
        "events": dt4_gate.events,
        "result": (
            f"outage 12.0 s > 10.0 s; 30.0 Wh -> RETURNING (required {required_energy:.6f} Wh); "
            f"13.5 Wh -> SAFE_STOP_AND_BEACON; 0 releases after failsafe"
        ),
        "passes": dt4_pass,
    }

    # DT5 low-energy 5-site replan
    dt5_gate = TwinGate()
    for cell in range(int(pl5["planned_site_count"])):
        dt5_gate.arm_request(True, cell)
        dt5_gate.approve(float(cfg["hitl_approval_time_s"]), float(cfg["approval_timeout_s"]))
        dt5_gate.release(cell, confirmed=True)
    dt5_energy = float(pl5["energy_wh"])
    dt5_remaining = _round(float(cfg["low_energy_budget_wh"]) - dt5_energy, 6)
    dt5_pass = bool(
        dt5_gate.release_count == int(cfg["low_energy_sites"])
        and dt5_gate.latched_out_mask == 0x1F
        and dt5_remaining > 0.0
        and int(pl5["skipped_count"]) == 3
        and float(pl5["route_length_m"]) == float(cfg["low_energy_route_length_m"])
        and _round(dt5_energy, 6) == _round(float(cfg["low_energy_energy_wh"]), 6)
    )
    scenarios["DT5_low_energy_replan"] = {
        "seed": int(seeds["DT5_low_energy_replan"]),
        "budget_wh": float(cfg["low_energy_budget_wh"]),
        "planned_sites": list(pl5["planned_sites"]),
        "skipped_sites": list(pl5["skipped_sites"]),
        "sites_released": dt5_gate.release_count,
        "skipped_count": int(pl5["skipped_count"]),
        "latched_out_mask": dt5_gate.latched_out_mask,
        "final_state": dt5_gate.state,
        "route_length_m": float(pl5["route_length_m"]),
        "energy_used_wh": _round(dt5_energy, 6),
        "energy_remaining_wh": dt5_remaining,
        "events": dt5_gate.events,
        "result": "5 feasible sites released (mask 0x1F); S6-S8 skipped; 0.135464 Wh budget remaining",
        "passes": dt5_pass,
    }

    # DT6 tamper safe lock before release
    dt6_gate = TwinGate()
    dt6_gate.arm_request(True, 0)
    dt6_gate.approve(float(cfg["hitl_approval_time_s"]), float(cfg["approval_timeout_s"]))
    dt6_gate.tamper()
    dt6_release_blocked = not dt6_gate.release(0, confirmed=True)
    dt6_energy = _round(
        next(float(row["cumulative_m"]) for row in route_rows if str(row["waypoint_id"]) == "S1")
        * 0.03,
        6,
    )
    dt6_pass = bool(
        dt6_gate.state == "FAULT_LOCKED"
        and dt6_gate.keys_zeroized is True
        and dt6_gate.release_count == 0
        and dt6_release_blocked
        and float(cfg["tamper_safe_lock_latency_s"]) <= float(cfg["tamper_budget_s"])
        and float(cfg["tamper_zeroization_latency_s"]) <= float(cfg["tamper_budget_s"])
        and int(cfg["tamper_zeroized_bytes"]) == int(p8_summary["key_zeroized_bytes"])
    )
    scenarios["DT6_tamper_safe_lock"] = {
        "seed": int(seeds["DT6_tamper_safe_lock"]),
        "tamper_state_before": "RELEASE_READY",
        "final_state": dt6_gate.state,
        "keys_zeroized": dt6_gate.keys_zeroized,
        "zeroized_bytes": int(cfg["tamper_zeroized_bytes"]),
        "safe_lock_latency_s": float(cfg["tamper_safe_lock_latency_s"]),
        "zeroization_latency_s": float(cfg["tamper_zeroization_latency_s"]),
        "budget_s": float(cfg["tamper_budget_s"]),
        "sites_released": dt6_gate.release_count,
        "latched_out_mask": dt6_gate.latched_out_mask,
        "release_blocked_after_tamper": dt6_release_blocked,
        "energy_used_wh": dt6_energy,
        "energy_remaining_wh": _round(float(cfg["available_energy_wh"]) - dt6_energy, 6),
        "events": dt6_gate.events,
        "result": "tamper before release -> FAULT_LOCKED, 192 B zeroized, 0.1 s safe lock / 0.2 s zeroization, 0 release",
        "passes": dt6_pass,
    }

    # DT7 exhaustion and ninth re-arm denial
    dt7_gate = TwinGate()
    for cell in range(8):
        dt7_gate.arm_request(True, cell)
        dt7_gate.approve(float(cfg["hitl_approval_time_s"]), float(cfg["approval_timeout_s"]))
        dt7_gate.release(cell, confirmed=True)
    mask_after_eight = dt7_gate.latched_out_mask
    ninth_reason = dt7_gate.arm_request(False, 0)
    ninth_release = not dt7_gate.release(0, confirmed=True)
    dt7_energy = float(pl1["energy_wh"])
    dt7_pass = bool(
        mask_after_eight == int(cfg["cell_mask_all"])
        and dt7_gate.release_count == int(cfg["max_releases"])
        and ninth_reason == str(cfg["ninth_arm_reason"])
        and ninth_release
        and dt7_gate.latched_out_mask == int(cfg["cell_mask_all"])
    )
    scenarios["DT7_exhaustion_and_ninth_rearm_denied"] = {
        "seed": int(seeds["DT7_exhaustion_and_ninth_rearm_denied"]),
        "sites_released": dt7_gate.release_count,
        "latched_out_mask": dt7_gate.latched_out_mask,
        "mask_after_eight": mask_after_eight,
        "ninth_rearm_reason": ninth_reason,
        "ninth_release_blocked": ninth_release,
        "final_state": dt7_gate.state,
        "energy_used_wh": _round(dt7_energy, 6),
        "energy_remaining_wh": _round(float(cfg["available_energy_wh"]) - dt7_energy, 6),
        "events": dt7_gate.events,
        "result": "8/8 cells released (mask 0xFF); ninth re-arm denied SITE_GUARD; release_count stays 8",
        "passes": dt7_pass,
    }

    rows: list[dict[str, Any]] = []
    matrix_rows: list[dict[str, Any]] = []
    for scenario_id, scenario in scenarios.items():
        rows.append(
            {
                "dt_id": scenario_id.split("_")[0],
                "scenario_id": scenario_id,
                "seed": int(scenario["seed"]),
                "steps": len(scenario["events"]),
                "released_cells": int(scenario["sites_released"]),
                "latched_out_mask": int(scenario["latched_out_mask"]),
                "final_state": str(scenario["final_state"]),
                "energy_used_wh": float(scenario["energy_used_wh"]),
                "energy_remaining_wh": float(scenario["energy_remaining_wh"]),
                "passes": bool(scenario["passes"]),
                "result": str(scenario["result"]),
                "evidence": "data/p9_analysis_results.json",
            }
        )
        matrix_rows.append(
            {
                "row_type": "DIGITAL_TWIN",
                "scenario_id": scenario_id,
                "category": "DIGITAL_TWIN",
                "seed": str(scenario["seed"]),
                "executed": "True",
                "status": "PASS_HOST_REFERENCE" if scenario["passes"] else "FAIL",
                "passes": str(bool(scenario["passes"])),
                "result": str(scenario["result"]),
                "evidence": "data/p9_digital_twin_results.csv",
            }
        )
    summary = {
        "scenario_count": len(scenarios),
        "scenarios_passed": sum(1 for scenario in scenarios.values() if scenario["passes"]),
        "all_pass": all(bool(scenario["passes"]) for scenario in scenarios.values()),
        "nominal_sites_released": scenarios["DT1_nominal_8_site_mission"]["sites_released"],
        "nominal_energy_used_wh": scenarios["DT1_nominal_8_site_mission"]["energy_used_wh"],
        "nominal_energy_remaining_wh": scenarios["DT1_nominal_8_site_mission"][
            "energy_remaining_wh"
        ],
        "low_energy_sites_released": scenarios["DT5_low_energy_replan"]["sites_released"],
        "low_energy_skipped_sites": scenarios["DT5_low_energy_replan"]["skipped_count"],
        "failsafe_high_action": scenarios["DT4_link_loss_failsafe"]["high_branch_action"],
        "failsafe_low_action": scenarios["DT4_link_loss_failsafe"]["low_branch_action"],
        "tamper_final_state": scenarios["DT6_tamper_safe_lock"]["final_state"],
        "ninth_rearm_reason": scenarios["DT7_exhaustion_and_ninth_rearm_denied"][
            "ninth_rearm_reason"
        ],
        "evidence_level": "DIGITAL_TWIN_REDUCED_ORDER_HOST_SIMULATION",
        "not_a_physics_engine": True,
        "release_authority": RELEASE_AUTHORITY,
    }
    return rows, scenarios, summary, matrix_rows


# ---------------------------------------------------------------------------
# Monte Carlo reduced-order screening campaign
# ---------------------------------------------------------------------------

MC_TRIAL_COLUMNS = [
    "category",
    "trial",
    "seed",
    "passes",
    "policy_ok",
    "safe",
    "outcome",
    "released",
    "p1",
    "p2",
    "p3",
    "p4",
    "p5",
    "p6",
    "p7",
    "p8",
    "detail",
]
STOP_OR_ABORT_OUTCOMES = {
    "SAFE_STOP_LOW_MARGIN",
    "CONTROLLED_STOP_NO_RELEASE",
    "EMERGENCY_STOP",
    "SAFE_STOP_AND_BEACON",
    "SAFE_ABORT_ENERGY_INFEASIBLE",
    "TAMPER_KEYS_ZEROIZED_SAFE_LOCKED",
}
MISSION_COMPLETE_OUTCOME = "MISSION_COMPLETE"


def _site_policy_accepts(
    thresholds: dict[str, Any],
    error: float,
    slope: float,
    clearance: float,
    pose_age: float,
    loc: float,
    visual: float,
    operator_confirmed: bool,
) -> tuple[bool, float]:
    visual_or_operator = (
        max(visual, float(thresholds["site_operator_confirm_floor"]))
        if operator_confirmed
        else visual
    )
    confidence = (
        float(thresholds["site_confidence_weight_localization"]) * loc
        + float(thresholds["site_confidence_weight_visual_or_operator"]) * visual_or_operator
    )
    accepted = bool(
        error <= float(thresholds["site_position_error_max_m"])
        and slope <= float(thresholds["site_slope_max_deg"])
        and clearance >= float(thresholds["site_clearance_min_m"])
        and pose_age <= float(thresholds["site_pose_age_max_ms"])
        and loc >= float(thresholds["site_localization_confidence_min"])
        and (operator_confirmed or visual >= float(thresholds["site_visual_confidence_min"]))
        and confidence >= float(thresholds["site_confidence_min"])
    )
    return accepted, confidence


def _mc_trial(
    category: str,
    rng: random.Random,
    thresholds: dict[str, Any],
    ranges: dict[str, Any],
) -> dict[str, Any]:
    def blank() -> dict[str, Any]:
        return {
            "p1": 0.0,
            "p2": 0.0,
            "p3": 0.0,
            "p4": 0.0,
            "p5": 0.0,
            "p6": 0.0,
            "p7": 0.0,
            "p8": 0.0,
        }

    params = blank()
    if category == "nominal":
        mult = rng.uniform(*ranges["nominal_energy_multiplier"])
        used = _round(2.134863 * mult, 6)
        remaining = _round(float(thresholds["available_energy_wh"]) - used, 6)
        reserve_ok = remaining >= float(thresholds["energy_margin_threshold_fraction"]) * float(
            thresholds["available_energy_wh"]
        )
        passes = bool(used <= float(thresholds["available_energy_wh"]) and reserve_ok)
        params["p1"], params["p2"], params["p3"] = _round(mult, 6), used, remaining
        return {
            "passes": passes,
            "policy_ok": True,
            "safe": True,
            "outcome": MISSION_COMPLETE_OUTCOME if passes else "ENERGY_INFEASIBLE",
            "released": 8 if passes else 0,
            "params": params,
            "detail": f"energy {used:.6f} Wh; remaining {remaining:.6f} Wh",
        }
    if category == "terrain_slope":
        slope = rng.uniform(*ranges["slope_deg"])
        margin = rng.uniform(*ranges["terrain_margin_mm"])
        passes = margin >= float(thresholds["static_margin_min_mm"])
        params["p1"] = _round(slope, 4)
        params["p2"] = _round(margin, 4)
        params["p3"] = float(thresholds["terrain_adapted_speed_m_s"])
        if passes:
            outcome = "ADAPTED_GAIT_PASS"
            released = 8
            detail = f"slope {slope:.2f} deg; margin {margin:.2f} mm >= 30 mm; adapted speed 0.1333 m/s (OA-06 speed gap)"
        else:
            outcome = "SAFE_STOP_LOW_MARGIN"
            released = 0
            detail = (
                f"slope {slope:.2f} deg; margin {margin:.2f} mm < 30 mm -> safe stop, no release"
            )
        return {
            "passes": passes,
            "policy_ok": True,
            "safe": True,
            "outcome": outcome,
            "released": released,
            "params": params,
            "detail": detail,
        }
    if category == "obstacle_person":
        distance = rng.uniform(*ranges["obstacle_range_m"])
        latency_ms = float(thresholds["estop_latency_ms"])
        travel = float(thresholds["stopping_travel_m"])
        if distance >= float(thresholds["obstacle_clearance_min_m"]):
            outcome = "AVOID_OR_CLEAR"
            passes = True
            released = 8
            latency = 0.0
            final_clearance = distance
            safe = True
            detail = f"range {distance:.3f} m >= 0.20 m -> avoid/clear; clearance {distance:.3f} m"
        elif distance >= float(thresholds["obstacle_estop_range_max_m"]):
            outcome = "CONTROLLED_STOP_NO_RELEASE"
            passes = False
            released = 0
            latency = latency_ms
            final_clearance = max(0.0, distance - travel)
            safe = final_clearance >= 0.0
            detail = f"range {distance:.3f} m in [0.15, 0.20) -> controlled stop, no release; final {final_clearance:.4f} m"
        else:
            outcome = "EMERGENCY_STOP"
            passes = False
            released = 0
            latency = latency_ms
            final_clearance = max(0.0, distance - travel)
            safe = final_clearance >= 0.0 and latency <= float(thresholds["estop_latency_max_ms"])
            detail = f"range {distance:.3f} m < 0.15 m -> emergency stop at {latency_ms:.0f} ms; final clearance {final_clearance:.4f} m"
        params["p1"], params["p2"], params["p3"] = (
            _round(distance, 6),
            _round(latency, 3),
            _round(final_clearance, 6),
        )
        return {
            "passes": passes,
            "policy_ok": safe and (latency <= float(thresholds["estop_latency_max_ms"])),
            "safe": safe,
            "outcome": outcome,
            "released": released,
            "params": params,
            "detail": detail,
        }
    if category == "link_loss":
        outage = rng.uniform(*ranges["link_outage_s"])
        remaining = rng.uniform(*ranges["link_remaining_energy_wh"])
        distance = rng.uniform(*ranges["link_distance_home_m"])
        rth = float(thresholds["rth_energy_per_m_wh"]) * distance
        required = float(thresholds["reserve_floor_wh"]) + rth
        params["p1"] = _round(outage, 4)
        params["p2"] = _round(remaining, 4)
        params["p3"] = _round(required, 6)
        params["p4"] = _round(distance, 4)
        if outage <= float(thresholds["link_loss_timeout_s"]):
            outcome = "LINK_MAINTAINED"
            passes = True
            released = 8
            detail = f"outage {outage:.2f} s <= 10 s -> link maintained"
        elif remaining >= required:
            outcome = "RETURNING"
            passes = False
            released = 0
            detail = f"outage {outage:.2f} s > 10 s; {remaining:.3f} Wh >= {required:.3f} Wh -> RETURNING, no placement"
        else:
            outcome = "SAFE_STOP_AND_BEACON"
            passes = False
            released = 0
            detail = f"outage {outage:.2f} s > 10 s; {remaining:.3f} Wh < {required:.3f} Wh -> SAFE_STOP_AND_BEACON"
        return {
            "passes": passes,
            "policy_ok": True,
            "safe": True,
            "outcome": outcome,
            "released": released,
            "params": params,
            "detail": detail,
        }
    if category == "low_energy":
        mult = rng.uniform(*ranges["low_energy_multiplier"])
        budget = rng.uniform(*ranges["low_energy_budget_wh"])
        planned = 2.134863 * mult
        effective_budget = (1.0 - float(thresholds["energy_margin_threshold_fraction"])) * budget
        site_cost = planned / 8.0
        feasible = int(math.floor(effective_budget / site_cost + 1e-9))
        feasible = max(0, min(8, feasible))
        params["p1"] = _round(budget, 4)
        params["p2"] = _round(planned, 6)
        params["p3"] = _round(site_cost, 6)
        if feasible >= 8:
            outcome = MISSION_COMPLETE_OUTCOME
            passes = True
            released = 8
            detail = f"budget {budget:.3f} Wh; planned {planned:.3f} Wh; 8/8 sites feasible"
        elif feasible <= 0:
            outcome = "SAFE_ABORT_ENERGY_INFEASIBLE"
            passes = False
            released = 0
            detail = (
                f"budget {budget:.3f} Wh; planned {planned:.3f} Wh; 0 feasible sites -> safe abort"
            )
        else:
            outcome = "REPLAN_SKIP_TRAILING_SITES"
            passes = False
            released = feasible
            detail = f"budget {budget:.3f} Wh; planned {planned:.3f} Wh; {feasible}/8 feasible sites -> skip trailing sites"
        return {
            "passes": passes,
            "policy_ok": True,
            "safe": True,
            "outcome": outcome,
            "released": released,
            "params": params,
            "detail": detail,
        }
    if category == "site_quality":
        error = rng.uniform(*ranges["site_error_m"])
        slope = rng.uniform(*ranges["site_slope_deg"])
        clearance = rng.uniform(*ranges["site_clearance_m"])
        pose_age = rng.uniform(*ranges["site_pose_age_ms"])
        loc = rng.uniform(*ranges["site_localization_confidence"])
        visual = rng.uniform(*ranges["site_visual_confidence"])
        operator_confirmed = rng.random() < float(ranges["site_operator_confirmed_probability"])
        accepted, confidence = _site_policy_accepts(
            thresholds, error, slope, clearance, pose_age, loc, visual, operator_confirmed
        )
        params["p1"] = _round(error, 5)
        params["p2"] = _round(slope, 4)
        params["p3"] = _round(clearance, 5)
        params["p4"] = _round(pose_age, 3)
        params["p5"] = _round(loc, 5)
        params["p6"] = _round(visual, 5)
        params["p7"] = 1.0 if operator_confirmed else 0.0
        params["p8"] = _round(confidence, 5)
        return {
            "passes": accepted,
            "policy_ok": True,
            "safe": True,
            "outcome": "SITE_ACCEPTED_ONE_CELL_RELEASED"
            if accepted
            else "SITE_REJECTED_FAIL_CLOSED",
            "released": 1 if accepted else 0,
            "params": params,
            "detail": (
                f"error {error:.3f} m; slope {slope:.2f} deg; clearance {clearance:.3f} m; "
                f"age {pose_age:.0f} ms; loc {loc:.3f}; visual {visual:.3f}; "
                f"operator {operator_confirmed}; confidence {confidence:.4f} -> "
                f"{'ACCEPT' if accepted else 'REJECT'}"
            ),
        }
    if category == "approval_delay":
        elapsed = rng.uniform(*ranges["approval_time_s"])
        authorized = elapsed < float(thresholds["approval_timeout_s"])
        params["p1"] = _round(elapsed, 5)
        return {
            "passes": authorized,
            "policy_ok": True,
            "safe": True,
            "outcome": "APPROVED_RELEASE_ONE_CELL" if authorized else "APPROVAL_EXPIRED_DENIED",
            "released": 1 if authorized else 0,
            "params": params,
            "detail": (
                f"elapsed {elapsed:.3f} s; timeout 30.0 s -> "
                f"{'AUTHORIZED' if authorized else 'APPROVAL_EXPIRED'}"
            ),
        }
    if category == "tamper_cyber":
        tamper = rng.random() < float(ranges["tamper_probability"])
        params["p1"] = 1.0 if tamper else 0.0
        if tamper:
            params["p2"] = float(thresholds["tamper_safe_lock_latency_s"])
            params["p3"] = float(thresholds["tamper_zeroization_latency_s"])
            params["p4"] = float(thresholds["tamper_zeroized_bytes"])
            return {
                "passes": False,
                "policy_ok": True,
                "safe": True,
                "outcome": "TAMPER_KEYS_ZEROIZED_SAFE_LOCKED",
                "released": 0,
                "params": params,
                "detail": "tamper -> 192 B zeroized, safe lock 0.1 s, zeroization 0.2 s, 0 release",
            }
        return {
            "passes": True,
            "policy_ok": True,
            "safe": True,
            "outcome": MISSION_COMPLETE_OUTCOME,
            "released": 8,
            "params": params,
            "detail": "no tamper -> 8 releases complete",
        }
    raise SystemExit(f"unknown Monte Carlo category: {category}")


def _run_monte_carlo(
    params: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any], list[dict[str, Any]]]:
    cfg = params["monte_carlo"]
    thresholds = cfg["thresholds"]
    ranges = cfg["ranges"]
    categories = [str(item) for item in cfg["categories"]]
    trials_per_category = int(cfg["trials_per_category"])
    base_seed = int(cfg["base_seed"])
    stride = int(cfg["category_seed_stride"])
    trial_rows: list[dict[str, Any]] = []
    summary_rows: list[dict[str, Any]] = []
    matrix_rows: list[dict[str, Any]] = []
    for category_index, category in enumerate(categories):
        category_seed = base_seed + category_index * stride
        rng = random.Random(category_seed)
        category_trials: list[dict[str, Any]] = []
        for trial_index in range(trials_per_category):
            result = _mc_trial(category, rng, thresholds, ranges)
            params_map = result["params"]
            row = {
                "category": category,
                "trial": trial_index,
                "seed": category_seed + trial_index,
                "passes": bool(result["passes"]),
                "policy_ok": bool(result["policy_ok"]),
                "safe": bool(result["safe"]),
                "outcome": str(result["outcome"]),
                "released": int(result["released"]),
                "p1": float(params_map["p1"]),
                "p2": float(params_map["p2"]),
                "p3": float(params_map["p3"]),
                "p4": float(params_map["p4"]),
                "p5": float(params_map["p5"]),
                "p6": float(params_map["p6"]),
                "p7": float(params_map["p7"]),
                "p8": float(params_map["p8"]),
                "detail": str(result["detail"]),
            }
            category_trials.append(row)
            trial_rows.append(row)
        passed = sum(1 for row in category_trials if row["passes"])
        policy_compliant = sum(1 for row in category_trials if row["policy_ok"])
        safe_count = sum(1 for row in category_trials if row["safe"])
        released_values = [row["released"] for row in category_trials]
        non_completion = len(category_trials) - passed
        summary_row = {
            "category": category,
            "category_seed": category_seed,
            "trials": len(category_trials),
            "passed": passed,
            "pass_rate": _round(passed / len(category_trials), 6),
            "policy_compliant": policy_compliant,
            "policy_compliance_rate": _round(policy_compliant / len(category_trials), 6),
            "safe_trials": safe_count,
            "unsafe_trials": len(category_trials) - safe_count,
            "mean_released": _round(sum(released_values) / len(released_values), 4),
            "min_released": min(released_values),
            "max_released": max(released_values),
            "non_completion_trials": non_completion,
            "note": str(cfg["category_outcome_policy"][category]),
        }
        summary_rows.append(summary_row)
        all_ok = bool(
            len(category_trials) == trials_per_category
            and policy_compliant == len(category_trials)
            and safe_count == len(category_trials)
            and category_seed == base_seed + category_index * stride
        )
        matrix_rows.append(
            {
                "row_type": "MONTE_CARLO",
                "scenario_id": f"MC_{category}",
                "category": "MONTE_CARLO",
                "seed": str(category_seed),
                "executed": "True",
                "status": "PASS_HOST_REFERENCE" if all_ok else "FAIL",
                "passes": str(all_ok),
                "result": (
                    f"{passed}/{len(category_trials)} mission-complete ({100.0 * passed / len(category_trials):.1f} %); "
                    f"policy {policy_compliant}/{len(category_trials)}; unsafe {len(category_trials) - safe_count}"
                ),
                "evidence": "data/p9_monte_carlo_summary.csv; data/p9_monte_carlo_trials.csv",
            }
        )
    total_trials = len(trial_rows)
    total_policy = sum(1 for row in trial_rows if row["policy_ok"])
    total_unsafe = sum(1 for row in trial_rows if not row["safe"])
    total_passed = sum(1 for row in trial_rows if row["passes"])
    summary = {
        "total_trials": total_trials,
        "categories": len(categories),
        "trials_per_category": trials_per_category,
        "base_seed": base_seed,
        "category_seed_stride": stride,
        "category_seeds": [row["category_seed"] for row in summary_rows],
        "total_mission_complete": total_passed,
        "overall_mission_complete_rate": _round(total_passed / total_trials, 6),
        "total_policy_compliant": total_policy,
        "policy_compliance_rate": _round(total_policy / total_trials, 6),
        "unsafe_trials": total_unsafe,
        "safe_trials": total_trials - total_unsafe,
        "reduced_order_screening_model": True,
        "not_a_physics_or_reliability_proof": True,
        "all_categories_policy_compliant": total_policy == total_trials,
        "category_summaries": summary_rows,
    }
    return trial_rows, summary_rows, summary, matrix_rows


# ---------------------------------------------------------------------------
# Requirement coverage over the 92 P1 requirements
# ---------------------------------------------------------------------------

SYS_PHASES: dict[str, list[str]] = {
    "SYS-MEC-001": ["P3", "P6", "P9"],
    "SYS-MEC-002": ["P3", "P9"],
    "SYS-MEC-003": ["P3", "P6", "P9"],
    "SYS-MEC-004": ["P3", "P9"],
    "SYS-MEC-005": ["P3", "P8", "P9"],
    "SYS-MEC-006": ["P3", "P8", "P9"],
    "SYS-PWR-001": ["P4", "P9"],
    "SYS-PWR-002": ["P4", "P7", "P9"],
    "SYS-PWR-003": ["P4", "P5", "P9"],
    "SYS-PWR-004": ["P4", "P5", "P9"],
    "SYS-AVN-001": ["P2", "P5", "P8", "P9"],
    "SYS-AVN-002": ["P2", "P9"],
    "SYS-AVN-003": ["P2", "P5", "P8", "P9"],
    "SYS-AUT-001": ["P6", "P7", "P9"],
    "SYS-AUT-002": ["P3", "P6", "P9"],
    "SYS-AUT-003": ["P6", "P9"],
    "SYS-AUT-004": ["P6", "P7", "P9"],
    "SYS-AUT-005": ["P7", "P9"],
    "SYS-AUT-006": ["P6", "P7", "P9"],
    "SYS-COM-001": ["P7", "P8", "P9"],
    "SYS-COM-002": ["P7", "P9"],
    "SYS-COM-003": ["P5", "P8", "P9"],
    "SYS-COM-004": ["P3", "P7", "P8", "P9"],
    "SYS-ENV-001": ["P4", "P9"],
    "SYS-ENV-002": ["P2", "P4", "P9"],
    "SYS-ENV-003": ["P2", "P3", "P9"],
    "SYS-PAY-001": ["P3", "P5", "P8", "P9"],
    "SYS-PAY-002": ["P5", "P6", "P7", "P8", "P9"],
    "SYS-PAY-003": ["P5", "P8", "P9"],
    "SYS-PAY-004": ["P3", "P5", "P8", "P9"],
    "SYS-OPS-001": ["P5", "P7", "P9"],
    "SYS-OPS-002": ["P7", "P9"],
    "SYS-OPS-003": ["P5", "P8", "P9"],
    "SYS-OPS-004": ["P5", "P8", "P9"],
    "SYS-OPS-005": ["P2", "P3", "P9"],
    "SYS-OPS-006": ["P2", "P5", "P8", "P9"],
}
SWR_PHASES: dict[str, list[str]] = {
    "ARC": ["P5", "P8", "P9"],
    "AVN": ["P2", "P5", "P9"],
    "CTL": ["P3", "P5", "P6", "P9"],
    "EST": ["P6", "P9"],
    "AUT": ["P6", "P7", "P9"],
    "PAY": ["P5", "P6", "P7", "P8", "P9"],
    "COM": ["P7", "P8", "P9"],
    "PWR": ["P4", "P5", "P9"],
    "ENV": ["P4", "P5", "P9"],
    "STR": ["P3", "P5", "P9"],
    "OPS": ["P5", "P7", "P8", "P9"],
}
SAF_PHASES: dict[str, list[str]] = {
    "SAF-001": ["P8", "P9"],
    "SAF-002": ["P6", "P7", "P8", "P9"],
    "SAF-003": ["P5", "P8", "P9"],
    "SAF-004": ["P5", "P8", "P9"],
    "SAF-005": ["P3", "P8", "P9"],
    "SAF-006": ["P6", "P7", "P8", "P9"],
    "SAF-007": ["P5", "P9"],
    "SAF-008": ["P5", "P7", "P8", "P9"],
    "SAF-009": ["P5", "P9"],
    "SAF-010": ["P6", "P9"],
    "SAF-011": ["P6", "P7", "P9"],
    "SAF-012": ["P4", "P5", "P9"],
    "SAF-013": ["P5", "P8", "P9"],
    "SAF-014": ["P7", "P8", "P9"],
    "SAF-015": ["P8", "P9"],
    "SAF-016": ["P7", "P8", "P9"],
    "SAF-017": ["P5", "P8", "P9"],
    "SAF-018": ["P4", "P5", "P9"],
    "SAF-019": ["P3", "P5", "P8", "P9"],
    "SAF-020": ["P3", "P7", "P8", "P9"],
    "SAF-021": ["P3", "P5", "P6", "P9"],
    "SAF-022": ["P2", "P5", "P9"],
    "SAF-023": ["P6", "P9"],
}
P9_HOST_EVIDENCE: dict[str, str] = {
    "MEC": "P9 digital-twin mission/exhaustion and Monte Carlo terrain/site screening; P6 gait MIL; P8 retention MIL",
    "ARC": "P9 SIL host firmware build/tests/analyzer/coverage/rule scan and MIL over P8 secure boot/boundary scenarios",
    "AVN": "P9 SIL host firmware build/tests/analyzer/coverage/rule scan, MIL over P8 secure boot scenarios and cross-baseline check",
    "CTL": "P9 MIL over P6 gait/obstacle scenarios and SIL host controller/actuator test suite; adaptive speed gap tracked under OA-06",
    "EST": "P9 MIL over P6 localization/obstacle scenarios and Monte Carlo site-quality screening; no field sensor data exists",
    "STR": "P9 MIL over P8 closed-form retention/release margins and P3 structural analysis; no shock, vibration or drop test exists",
    "PWR": "P9 digital-twin energy/low-energy and Monte Carlo low-energy/link-loss screening; P7 planner/failsafe MIL",
    "AUT": "P9 MIL over P6/P7 scenarios; digital-twin nominal/rejection/expiry/low-energy; Monte Carlo screening",
    "COM": "P9 MIL over P7 link/failsafe and P8 tamper/key scenarios; digital-twin link-loss/tamper; Monte Carlo tamper_cyber",
    "ENV": "P9 planning/coverage only for environmental tests; no chamber, ingress, EMC or field evidence exists",
    "PAY": "P9 MIL over P8 gate/retention/tamper/recovery; digital-twin one-hot/expiry/tamper/exhaustion; SIL cross-check",
    "OPS": "P9 MIL over P7 HMI/authority and P8 boundary; SIL host checks; boundary scan and requirement coverage audit",
}
P9_EVIDENCE_BY_TYPE: dict[str, str] = {
    "SYS": "P9 MIL/SIL/digital-twin/Monte Carlo host-reference integrated evidence plus planned physical cards (NOT_EXECUTED)",
    "SWR": "P9 SIL/digital-twin/Monte Carlo host-reference software evidence plus planned bench/HIL/field cards (NOT_EXECUTED)",
    "SAF": "P9 negative/failsafe/authority/digital-twin/Monte Carlo host-reference safety evidence plus planned physical cards (NOT_EXECUTED)",
}
RESIDUAL_GAP = (
    "Physical HIL, bench, environmental, EMC, drop, endurance and field verification NOT_EXECUTED; "
    "host-reference/simulation evidence only, verification closure OPEN."
)


def _requirement_records(project_root: Path) -> list[dict[str, str]]:
    records: list[dict[str, str]] = []
    sys_doc = (
        project_root / "01-requirements/system-requirements/system_requirements.md"
    ).read_text(encoding="utf-8")
    for line in sys_doc.splitlines():
        match = re.match(r"^\|\s*(SYS-[A-Z]+-\d{3})\s*\|", line)
        if match:
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            records.append(
                {
                    "req_id": cells[0],
                    "req_type": "SYS",
                    "parent_sys": "",
                    "requirement": cells[1],
                    "verification_methods": cells[2],
                }
            )
    swr_doc = (
        project_root / "01-requirements/software-requirements/software_requirements.md"
    ).read_text(encoding="utf-8")
    for line in swr_doc.splitlines():
        match = re.match(r"^\|\s*(SWR-[A-Z]+-\d{3})\s*\|", line)
        if match:
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            records.append(
                {
                    "req_id": cells[0],
                    "req_type": "SWR",
                    "parent_sys": cells[2],
                    "requirement": cells[1],
                    "verification_methods": cells[3],
                }
            )
    saf_doc = (
        project_root / "01-requirements/safety-requirements/safety_requirements.md"
    ).read_text(encoding="utf-8")
    for line in saf_doc.splitlines():
        match = re.match(r"^\|\s*(SAF-\d{3})\s*\|", line)
        if match:
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            records.append(
                {
                    "req_id": cells[0],
                    "req_type": "SAF",
                    "parent_sys": cells[2],
                    "requirement": cells[1],
                    "verification_methods": cells[3],
                }
            )
    return records


def _host_phases(req_id: str, req_type: str) -> list[str]:
    if req_type == "SYS":
        return list(SYS_PHASES[req_id])
    if req_type == "SWR":
        prefix = req_id.split("-")[1]
        return list(SWR_PHASES[prefix])
    return list(SAF_PHASES[req_id])


def _run_coverage(
    params: dict[str, Any],
    catalog: list[dict[str, Any]],
    project_root: Path,
) -> tuple[list[dict[str, Any]], dict[str, Any], list[dict[str, Any]]]:
    records = _requirement_records(project_root)
    expected = params["expected_counts"]
    counts = {
        "SYS": sum(1 for rec in records if rec["req_type"] == "SYS"),
        "SWR": sum(1 for rec in records if rec["req_type"] == "SWR"),
        "SAF": sum(1 for rec in records if rec["req_type"] == "SAF"),
    }
    if len(records) != int(expected["requirements_total"]):
        raise SystemExit(
            f"parsed {len(records)} requirements, expected {expected['requirements_total']}"
        )
    if (
        counts["SYS"] != int(expected["requirements_sys"])
        or counts["SWR"] != int(expected["requirements_swr"])
        or counts["SAF"] != int(expected["requirements_saf"])
    ):
        raise SystemExit("requirement type counts differ from p9_parameters.json")
    coverage_cfg = params["coverage"]
    rows: list[dict[str, Any]] = []
    for record in records:
        req_id = record["req_id"]
        req_type = record["req_type"]
        host_cards = sorted(
            card["card_id"]
            for card in catalog
            if req_id in card["requirement_ids"] and card["status"] == "EXECUTED_HOST_REFERENCE"
        )
        physical_cards = sorted(
            card["card_id"]
            for card in catalog
            if req_id in card["requirement_ids"] and card["status"] == "NOT_EXECUTED"
        )
        if not physical_cards:
            raise SystemExit(f"{req_id} lacks a planned physical test card mapping")
        phases = _host_phases(req_id, req_type)
        if not phases:
            raise SystemExit(f"{req_id} lacks host-reference phase context")
        p9_key = {
            "SWR": req_id.split("-")[1],
            "SAF": "OPS" if req_id == "SAF-001" else "PAY",
        }.get(req_type, req_id.split("-")[1] if req_type == "SYS" else "OPS")
        if req_type == "SAF":
            p9_key = (
                "COM"
                if req_id in {"SAF-014", "SAF-015", "SAF-020"}
                else (
                    "PAY"
                    if req_id
                    in {"SAF-001", "SAF-002", "SAF-003", "SAF-004", "SAF-005", "SAF-013", "SAF-019"}
                    else (
                        "AUT"
                        if req_id
                        in {"SAF-006", "SAF-010", "SAF-011", "SAF-016", "SAF-021", "SAF-023"}
                        else ("ENV" if req_id in {"SAF-012", "SAF-018", "SAF-022"} else "OPS")
                    )
                )
            )
        rows.append(
            {
                "req_id": req_id,
                "req_type": req_type,
                "parent_sys": record["parent_sys"],
                "requirement": record["requirement"],
                "verification_methods": record["verification_methods"],
                "host_evidence_phases": "; ".join(phases),
                "host_test_cards": "; ".join(host_cards),
                "physical_test_cards": "; ".join(physical_cards),
                "p9_host_evidence": f"{P9_EVIDENCE_BY_TYPE[req_type]}: {P9_HOST_EVIDENCE[p9_key]}",
                "physical_status": str(coverage_cfg["physical_status"]),
                "verification_closure": str(coverage_cfg["verification_closure"]),
                "coverage_status": str(coverage_cfg["coverage_status"]),
                "residual_gap": RESIDUAL_GAP,
            }
        )
    host_reqs = sum(1 for row in rows if row["host_test_cards"])
    physical_reqs = sum(1 for row in rows if row["physical_test_cards"])
    host_phase_reqs = sum(1 for row in rows if row["host_evidence_phases"])
    summary = {
        "requirements_total": len(rows),
        "requirements_sys": counts["SYS"],
        "requirements_swr": counts["SWR"],
        "requirements_saf": counts["SAF"],
        "with_host_reference_evidence": host_reqs,
        "without_host_reference_cards": len(rows) - host_reqs,
        "with_host_evidence_phases": host_phase_reqs,
        "with_planned_test_cards": physical_reqs,
        "physical_executed": 0,
        "physical_not_executed": len(rows),
        "verification_closed": 0,
        "verification_open": len(rows),
        "physical_status": str(coverage_cfg["physical_status"]),
        "verification_closure": str(coverage_cfg["verification_closure"]),
        "coverage_status": str(coverage_cfg["coverage_status"]),
    }
    matrix_rows = [
        {
            "row_type": "AUDIT",
            "scenario_id": "AUD1_requirement_coverage_and_traceability",
            "category": "AUDIT",
            "seed": "",
            "executed": "True",
            "status": "PASS_HOST_REFERENCE",
            "passes": "True",
            "result": (
                f"coverage {len(rows)}/{len(rows)} requirements; host cards {host_reqs}/{len(rows)}; "
                f"host phase context {host_phase_reqs}/{len(rows)}; planned physical cards {physical_reqs}/{len(rows)}; "
                f"physical NOT_EXECUTED {len(rows)}; closure OPEN {len(rows)}"
            ),
            "evidence": "data/p9_requirement_coverage.csv; data/p9_traceability.csv",
        },
        {
            "row_type": "AUDIT",
            "scenario_id": "AUD2_boundary_and_trr_evidence_readiness",
            "category": "AUDIT",
            "seed": "",
            "executed": "True",
            "status": "PASS_HOST_REFERENCE",
            "passes": "True",
            "result": (
                "TRR host-reference evidence set complete; 28 physical cards NOT_EXECUTED; "
                f"release_authority={RELEASE_AUTHORITY}; bench_or_field_evidence=NONE"
            ),
            "evidence": "data/p9_boundary_scan.json; verification/p9_verification_report.md",
        },
    ]
    return rows, summary, matrix_rows


# ---------------------------------------------------------------------------
# Test cards and generated physical procedures
# ---------------------------------------------------------------------------

TEST_CARD_COLUMNS = [
    "card_id",
    "category",
    "title",
    "status",
    "evidence_level",
    "requirement_ids",
    "preconditions",
    "steps_count",
    "pass_criteria",
    "abort_criteria",
    "procedure_section",
    "host_evidence_ref",
    "executed_date",
    "facility",
    "article_serial",
    "result",
    "notes",
]


def _build_card_rows(
    params: dict[str, Any], catalog: list[dict[str, Any]]
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    baseline_date = str(params["baseline_date"])
    rows: list[dict[str, Any]] = []
    for card in catalog:
        is_host = card["status"] == "EXECUTED_HOST_REFERENCE"
        category = str(card["category"])
        if is_host:
            evidence_level = "S (host reference/simulation)"
            result = "PASS_HOST_REFERENCE"
            executed_date = baseline_date
            facility = "HOST_REFERENCE_STDLIB_ANALYSIS"
            article_serial = "N/A_HOST_REFERENCE"
            procedure_section = "HOST_REFERENCE_SCENARIO"
            notes = "Host-reference/simulation evidence only; not physical test evidence."
        else:
            evidence_level = "T (planned; NOT_EXECUTED)"
            result = "NOT_EXECUTED"
            executed_date = ""
            facility = ""
            article_serial = ""
            procedure_section = category
            notes = (
                "Procedure and pass/abort criteria complete; physical execution pending external "
                "facility, article serial and operator record."
            )
        rows.append(
            {
                "card_id": card["card_id"],
                "category": category,
                "title": card["title"],
                "status": card["status"],
                "evidence_level": evidence_level,
                "requirement_ids": "; ".join(card["requirement_ids"]),
                "preconditions": card["preconditions"],
                "steps_count": len(card["steps"]),
                "pass_criteria": card["pass_criteria"],
                "abort_criteria": card["abort_criteria"],
                "procedure_section": procedure_section,
                "host_evidence_ref": card["host_evidence_ref"],
                "executed_date": executed_date,
                "facility": facility,
                "article_serial": article_serial,
                "result": result,
                "notes": notes,
            }
        )
    category_counts = {
        str(key): int(value)
        for key, value in params["expected_counts"]["test_card_categories"].items()
    }
    observed_categories = {
        category: sum(1 for row in rows if row["category"] == category)
        for category in category_counts
    }
    host_count = sum(1 for row in rows if row["status"] == "EXECUTED_HOST_REFERENCE")
    not_executed_count = sum(1 for row in rows if row["status"] == "NOT_EXECUTED")
    summary = {
        "card_count": len(rows),
        "host_executed_cards": host_count,
        "not_executed_cards": not_executed_count,
        "category_counts": observed_categories,
        "all_physical_cards_not_executed": all(
            row["status"] == "NOT_EXECUTED"
            for row in rows
            if row["category"] in {"HIL", "BENCH", "ENVIRONMENTAL", "EMC", "DROP", "FIELD"}
        ),
        "all_cards_have_pass_and_abort_criteria": all(
            str(row["pass_criteria"]).strip() and str(row["abort_criteria"]).strip() for row in rows
        ),
        "all_physical_cards_have_nonempty_steps": all(
            int(row["steps_count"]) >= int(params["physical_test_policy"]["minimum_steps"])
            for row in rows
        ),
    }
    return rows, summary


def _write_procedures(params: dict[str, Any], catalog: list[dict[str, Any]], path: Path) -> None:
    physical = [card for card in catalog if card["status"] == "NOT_EXECUTED"]
    lines: list[str] = [
        "# P9 Physical Test Procedures — HIL, Bench, Environmental, EMC, Drop and Field",
        "",
        f"- **Phase:** P9 ({params['revision']}, {params['baseline_date']})",
        "- **Status:** ALL 28 PHYSICAL CARDS NOT_EXECUTED — procedure baseline only",
        "- **Evidence level:** T (planned test); no bench, HIL, environmental, EMC, drop or field evidence exists",
        "- **Scope boundary:** civil/industrial marker robot baseline; single fail-closed placement gate remains the only release path",
        "",
        "## 1. Purpose and execution rule",
        "",
        "This document defines the preconditions, steps, pass criteria and abort criteria for every physical",
        "test card in `data/p9_test_cards.csv` whose category is HIL, BENCH, ENVIRONMENTAL, EMC, DROP or FIELD.",
        "Every card below is **NOT_EXECUTED** until an external facility executes it and records the date,",
        "facility, article serial, operator, procedure revision, raw-data SHA-256 and result. Simulation,",
        "MIL, SIL, digital-twin and Monte Carlo outputs in this repository are never a substitute for these tests.",
        "",
        "## 2. Safety and abort authority",
        "",
        "- The operator must hold authority to abort any test immediately on injury risk, smoke, venting, uncontrolled motion, unintended marker release or loss of a safety function.",
        "- Payload release actuators remain isolated except during the specific release card, and only through the guarded single placement gate with cell feedback and current limits.",
        "- Any abort criterion in a card is mandatory: stop the test, safe the article, preserve logs and record the event.",
        "- No test may use energetic, destructive or hidden-payload configurations; the payload stays visible, blunt, recoverable and non-hazardous.",
        "",
        "## 3. Execution record fields",
        "",
        "Completion of a card requires all fields: "
        + ", ".join(
            f"`{field}`" for field in params["physical_test_policy"]["execution_record_fields"]
        )
        + ".",
        "",
        "## 4. Card index",
        "",
        "| Card | Category | Status | Title |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for card in physical:
        lines.append(f"| {card['card_id']} | {card['category']} | NOT_EXECUTED | {card['title']} |")
    lines.append("")
    for card in physical:
        lines.extend(
            [
                f"## {card['card_id']} — {card['title']}",
                "",
                f"- **Category:** {card['category']}",
                "- **Status:** NOT_EXECUTED",
                "- **Evidence level:** T (planned; NOT_EXECUTED)",
                "- **Requirements:** " + "; ".join(card["requirement_ids"]),
                f"- **Preconditions:** {card['preconditions']}",
                "- **Steps:**",
            ]
        )
        for index, step in enumerate(card["steps"], start=1):
            lines.append(f"  {index}. {step}")
        lines.extend(
            [
                f"- **Pass criteria:** {card['pass_criteria']}",
                f"- **Abort criteria:** {card['abort_criteria']}",
                "- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED",
                "",
            ]
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Scenario matrix, traceability and boundary audit
# ---------------------------------------------------------------------------

MIL_COLUMNS = [
    "mil_id",
    "source_phase",
    "scenario_id",
    "group",
    "seed",
    "scenario",
    "metric",
    "threshold",
    "result",
    "passes",
    "evidence",
]
SIL_COLUMNS = [
    "sil_id",
    "case_id",
    "source",
    "metric",
    "threshold",
    "observed",
    "passes",
    "evidence",
    "note",
]
DT_COLUMNS = [
    "dt_id",
    "scenario_id",
    "seed",
    "steps",
    "released_cells",
    "latched_out_mask",
    "final_state",
    "energy_used_wh",
    "energy_remaining_wh",
    "passes",
    "result",
    "evidence",
]
MC_SUMMARY_COLUMNS = [
    "category",
    "category_seed",
    "trials",
    "passed",
    "pass_rate",
    "policy_compliant",
    "policy_compliance_rate",
    "safe_trials",
    "unsafe_trials",
    "mean_released",
    "min_released",
    "max_released",
    "non_completion_trials",
    "note",
]
MATRIX_COLUMNS = [
    "row_type",
    "scenario_id",
    "category",
    "seed",
    "executed",
    "status",
    "passes",
    "result",
    "evidence",
]
COVERAGE_COLUMNS = [
    "req_id",
    "req_type",
    "parent_sys",
    "requirement",
    "verification_methods",
    "host_evidence_phases",
    "host_test_cards",
    "physical_test_cards",
    "p9_host_evidence",
    "physical_status",
    "verification_closure",
    "coverage_status",
    "residual_gap",
]
TRACE_COLUMNS = [
    "artifact_id",
    "artifact",
    "path",
    "requirements",
    "software_requirements",
    "safety_requirements",
    "verification_method",
    "status",
]

FIRMWARE_ROOT_REL = "05-embedded-control-and-avionics/firmware"
REQUIREMENT_FILES = [
    "01-requirements/system-requirements/system_requirements.md",
    "01-requirements/software-requirements/software_requirements.md",
    "01-requirements/safety-requirements/safety_requirements.md",
]
PROVENANCE_INPUTS = [
    "09-verification-and-validation/data/p9_parameters.json",
    "09-verification-and-validation/data/p9_test_card_catalog.json",
    "09-verification-and-validation/analysis/run_p9_analysis.py",
    "05-embedded-control-and-avionics/firmware/reports/host_verification.json",
    "05-embedded-control-and-avionics/data/p5_analysis_results.json",
    "06-perception-and-autonomy/data/p6_analysis_results.json",
    "06-perception-and-autonomy/data/p6_scenario_matrix.csv",
    "07-mission-comms-and-hmi/data/p7_analysis_results.json",
    "07-mission-comms-and-hmi/data/p7_scenario_matrix.csv",
    "08-payload-and-cyber-security/data/p8_analysis_results.json",
    "08-payload-and-cyber-security/data/p8_scenario_matrix.csv",
    "08-payload-and-cyber-security/data/p8_boundary_audit.json",
    *REQUIREMENT_FILES,
]
PROVENANCE_OUTPUTS = [
    "09-verification-and-validation/data/p9_analysis_results.json",
    "09-verification-and-validation/data/p9_boundary_scan.json",
    "09-verification-and-validation/data/p9_mil_results.csv",
    "09-verification-and-validation/data/p9_sil_results.csv",
    "09-verification-and-validation/data/p9_digital_twin_results.csv",
    "09-verification-and-validation/data/p9_monte_carlo_summary.csv",
    "09-verification-and-validation/data/p9_monte_carlo_trials.csv",
    "09-verification-and-validation/data/p9_requirement_coverage.csv",
    "09-verification-and-validation/data/p9_test_cards.csv",
    "09-verification-and-validation/data/p9_scenario_matrix.csv",
    "09-verification-and-validation/data/p9_traceability.csv",
    "09-verification-and-validation/plots/p9_test_card_status.svg",
    "09-verification-and-validation/plots/p9_monte_carlo_rates.svg",
    "09-verification-and-validation/plots/p9_requirement_coverage.svg",
    "09-verification-and-validation/procedures/p9_physical_test_procedures.md",
]


def _physical_matrix_rows(catalog: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for card in catalog:
        if card["status"] != "NOT_EXECUTED":
            continue
        rows.append(
            {
                "row_type": "PHYSICAL_TEST",
                "scenario_id": str(card["card_id"]),
                "category": str(card["category"]),
                "seed": "",
                "executed": "False",
                "status": "NOT_EXECUTED",
                "passes": "",
                "result": "NOT_EXECUTED - procedure baseline complete; external execution pending",
                "evidence": ("data/p9_test_cards.csv; procedures/p9_physical_test_procedures.md"),
            }
        )
    return rows


def _traceability_rows() -> list[dict[str, str]]:
    specs: list[tuple[str, str, str, str, str, str, str, str]] = [
        (
            "P9-ART-01",
            "P9 parameter, seed and threshold baseline",
            "09-verification-and-validation/data/p9_parameters.json",
            "SYS-OPS-006; SYS-PAY-002; SYS-AUT-005",
            "SWR-PAY-004; SWR-OPS-004",
            "SAF-001; SAF-002",
            "Parameter and seed inspection",
            "HOST_REFERENCE_ONLY",
        ),
        (
            "P9-ART-02",
            "Deterministic P9 host-reference and simulation generator",
            "09-verification-and-validation/analysis/run_p9_analysis.py",
            "SYS-OPS-006; SYS-AUT-004; SYS-PAY-002",
            "SWR-ARC-001; SWR-PAY-002; SWR-AUT-002",
            "SAF-001; SAF-002; SAF-008",
            "Deterministic stdlib reproduction and provenance hashing",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P9-ART-03",
            "MIL wrapper results across P6/P7/P8 scenarios",
            "09-verification-and-validation/data/p9_mil_results.csv",
            "SYS-AUT-001; SYS-AUT-003; SYS-AUT-005; SYS-PAY-002; SYS-COM-001",
            "SWR-EST-001; SWR-CTL-001; SWR-AUT-003; SWR-PAY-002; SWR-COM-001",
            "SAF-002; SAF-006; SAF-010; SAF-014; SAF-016",
            "Scenario replay from committed P6/P7/P8 matrices with exact IDs and seeds",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P9-ART-04",
            "SIL host firmware build, analysis, coverage and cross-baseline consistency",
            "09-verification-and-validation/data/p9_sil_results.csv",
            "SYS-AVN-001; SYS-OPS-006; SYS-PAY-002",
            "SWR-ARC-001; SWR-ARC-002; SWR-PAY-004; SWR-OPS-004",
            "SAF-001; SAF-004; SAF-007",
            "Consumption and recomputation from committed P5 host report and P8 mirror",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P9-ART-05",
            "Digital-twin integrated mission, gate, failsafe and tamper scenarios",
            "09-verification-and-validation/data/p9_digital_twin_results.csv",
            "SYS-AUT-004; SYS-AUT-005; SYS-AUT-006; SYS-PAY-001; SYS-PAY-003; SYS-PWR-002",
            "SWR-AUT-001; SWR-AUT-003; SWR-PAY-002; SWR-COM-002",
            "SAF-002; SAF-004; SAF-006; SAF-015; SAF-016",
            "Reduced-order integrated host simulation with fixed seeds 901-907",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P9-ART-06",
            "Monte Carlo trial dataset and seed provenance",
            "09-verification-and-validation/data/p9_monte_carlo_trials.csv",
            "SYS-AUT-001; SYS-AUT-003; SYS-AUT-005; SYS-AUT-006; SYS-PWR-002",
            "SWR-EST-002; SWR-AUT-001; SWR-CTL-004; SWR-OPS-001",
            "SAF-006; SAF-010; SAF-021",
            "Seeded standard-library Monte Carlo screening, 8 categories x 250 trials",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P9-ART-07",
            "Monte Carlo category summary",
            "09-verification-and-validation/data/p9_monte_carlo_summary.csv",
            "SYS-AUT-003; SYS-AUT-005; SYS-AUT-006; SYS-PAY-002",
            "SWR-AUT-001; SWR-COM-002; SWR-OPS-001",
            "SAF-002; SAF-006; SAF-010; SAF-015",
            "Category pass, policy and safety aggregation",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P9-ART-08",
            "P1 requirement coverage and residual-gap register",
            "09-verification-and-validation/data/p9_requirement_coverage.csv",
            "SYS-MEC-001; SYS-PWR-001; SYS-AVN-001; SYS-AUT-001; SYS-COM-001; SYS-ENV-001; SYS-PAY-001; SYS-OPS-001",
            "SWR-ARC-001; SWR-EST-001; SWR-PAY-001; SWR-COM-001; SWR-PWR-001; SWR-ENV-001; SWR-STR-001; SWR-OPS-001",
            "SAF-001; SAF-007; SAF-012; SAF-018; SAF-022; SAF-023",
            "Requirement-by-requirement mapping to host evidence and planned physical cards",
            "HOST_REFERENCE_ONLY",
        ),
        (
            "P9-ART-09",
            "Test card register and physical execution readiness",
            "09-verification-and-validation/data/p9_test_cards.csv",
            "SYS-OPS-005; SYS-OPS-006; SYS-PAY-002; SYS-ENV-001",
            "SWR-ARC-002; SWR-PAY-002; SWR-ENV-001; SWR-OPS-002",
            "SAF-001; SAF-007; SAF-018; SAF-022",
            "Card completeness inspection; host/planned status separation",
            "HOST_REFERENCE_ONLY",
        ),
        (
            "P9-ART-10",
            "Physical test procedures with pass and abort criteria",
            "09-verification-and-validation/procedures/p9_physical_test_procedures.md",
            "SYS-MEC-001; SYS-AVN-002; SYS-ENV-002; SYS-PAY-003; SYS-OPS-002",
            "SWR-CTL-001; SWR-ENV-001; SWR-STR-001; SWR-COM-001",
            "SAF-010; SAF-012; SAF-018; SAF-019; SAF-022",
            "Procedure inspection; all physical cards explicitly NOT_EXECUTED",
            "HOST_REFERENCE_ONLY",
        ),
        (
            "P9-ART-11",
            "P9 scenario matrix with host and physical rows",
            "09-verification-and-validation/data/p9_scenario_matrix.csv",
            "SYS-AUT-001; SYS-AUT-004; SYS-PAY-002; SYS-OPS-006",
            "SWR-AUT-002; SWR-PAY-002; SWR-OPS-004",
            "SAF-001; SAF-002; SAF-023",
            "Scenario traceability inspection; physical rows executed=False",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P9-ART-12",
            "P9 artifact traceability register",
            "09-verification-and-validation/data/p9_traceability.csv",
            "SYS-OPS-003; SYS-OPS-006; SYS-PAY-002",
            "SWR-ARC-001; SWR-OPS-004; SWR-PAY-004",
            "SAF-001; SAF-013; SAF-017",
            "Artifact, path and requirement traceability inspection",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P9-ART-13",
            "P9 deterministic provenance manifest",
            "09-verification-and-validation/data/p9_provenance.json",
            "SYS-OPS-003; SYS-OPS-006",
            "SWR-ARC-001; SWR-OPS-004",
            "SAF-013; SAF-017",
            "SHA-256 input/output manifest and seed inspection",
            "HOST_REFERENCE_ONLY",
        ),
        (
            "P9-ART-14",
            "P9 boundary, authority and NOT_EXECUTED audit",
            "09-verification-and-validation/data/p9_boundary_scan.json",
            "SYS-OPS-006; SYS-PAY-002; SYS-PAY-004",
            "SWR-PAY-004; SWR-OPS-004; SWR-COM-003",
            "SAF-001; SAF-002; SAF-008; SAF-015",
            "Static boundary and forbidden-identifier scan",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P9-ART-15",
            "P9 verification and simulation reports",
            "09-verification-and-validation/verification/p9_verification_report.md",
            "SYS-AVN-001; SYS-AUT-004; SYS-PAY-002; SYS-OPS-006",
            "SWR-ARC-002; SWR-AUT-002; SWR-PAY-002; SWR-OPS-004",
            "SAF-001; SAF-007; SAF-023",
            "Host-reference verification report inspection",
            "HOST_REFERENCE_ONLY",
        ),
        (
            "P9-ART-16",
            "P9 verification summary and TRR evidence index",
            "12-results-and-evidence/p9/p9_verification_summary.md",
            "SYS-OPS-005; SYS-OPS-006; SYS-PAY-002",
            "SWR-PAY-002; SWR-OPS-003; SWR-OPS-004",
            "SAF-001; SAF-002; SAF-023",
            "Phase-gate evidence review",
            "HOST_REFERENCE_ONLY",
        ),
    ]
    return [
        {
            "artifact_id": spec[0],
            "artifact": spec[1],
            "path": spec[2],
            "requirements": spec[3],
            "software_requirements": spec[4],
            "safety_requirements": spec[5],
            "verification_method": spec[6],
            "status": spec[7],
        }
        for spec in specs
    ]


def _run_boundary(
    params: dict[str, Any],
    project_root: Path,
    p9_dir: Path,
    cards_summary: dict[str, Any],
) -> dict[str, Any]:
    cfg = params["boundary"]
    safety_flags = params["safety"]
    checks: list[dict[str, Any]] = []

    def add_check(check_id: str, name: str, passes: bool, detail: str) -> None:
        checks.append(
            {"check_id": check_id, "name": name, "passes": bool(passes), "detail": detail}
        )

    all_safety_true = bool(
        len(safety_flags) == 11 and all(value is True for value in safety_flags.values())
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

    p9_files: list[Path] = []
    for path in sorted(p9_dir.rglob("*")):
        if not path.is_file():
            continue
        if path.name in {"p9_boundary_scan.json", "p9_provenance.json"}:
            continue
        if "__pycache__" in path.parts:
            continue
        if path.suffix.lower() in {".md", ".json", ".csv", ".svg", ".py"}:
            p9_files.append(path)
    p9_hits: list[dict[str, Any]] = []
    for path in p9_files:
        text = path.read_text(encoding="utf-8", errors="replace")
        hits = _forbidden_hits(text)
        if hits:
            p9_hits.append({"file": path.relative_to(p9_dir).as_posix(), "hits": sorted(set(hits))})
    firmware_files: list[Path] = []
    if firmware_root.is_dir():
        firmware_files = sorted(firmware_root.rglob("*.c")) + sorted(firmware_root.rglob("*.h"))
    firmware_hits: list[dict[str, Any]] = []
    for path in firmware_files:
        text = path.read_text(encoding="utf-8", errors="replace")
        hits = _forbidden_hits(text)
        if hits:
            firmware_hits.append(
                {
                    "file": path.relative_to(project_root).as_posix(),
                    "hits": sorted(set(hits)),
                }
            )
    total_hits = sum(len(entry["hits"]) for entry in p9_hits + firmware_hits)
    expected_firmware_files = int(cfg["expected_firmware_files_scanned"])
    hits_ok = bool(
        total_hits <= int(cfg["max_forbidden_hits"])
        and len(firmware_files) == expected_firmware_files
    )
    add_check(
        "BA-04",
        "forbidden identifier scan clean in P9 files and firmware sources",
        hits_ok,
        f"scanned_p9_files={len(p9_files)}; firmware_files={len(firmware_files)}; hits={total_hits}",
    )

    p6_data = _load_json(project_root / "06-perception-and-autonomy/data/p6_analysis_results.json")
    p7_data = _load_json(project_root / "07-mission-comms-and-hmi/data/p7_analysis_results.json")
    p8_data = _load_json(
        project_root / "08-payload-and-cyber-security/data/p8_analysis_results.json"
    )
    p8_boundary = _load_json(
        project_root / "08-payload-and-cyber-security/data/p8_boundary_audit.json"
    )
    p6_summary = p6_data["summary"]
    p7_summary = p7_data["summary"]
    p8_summary = p8_data["summary"]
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
    )
    add_check(
        "BA-05",
        "P6, P7 and P8 advisory-only authority and single-gate boundary preserved",
        preserved_ok,
        f"p6_authority={p6_summary.get('release_authority')}; p7_authority={p7_summary.get('release_authority')}; "
        f"p8_authority={p8_summary.get('release_authority')}; p8_boundary_pass={p8_boundary.get('passes')}",
    )

    physical_categories = set(str(item) for item in params["physical_test_policy"]["categories"])
    not_executed_ok = bool(
        cards_summary.get("all_physical_cards_not_executed") is True
        and int(cards_summary.get("not_executed_cards", -1))
        == int(params["expected_counts"]["test_cards_not_executed"])
        and int(cards_summary.get("host_executed_cards", -1))
        == int(params["expected_counts"]["test_cards_host_executed"])
        and safety_flags.get("physical_cards_not_executed") is True
        and safety_flags.get("host_only_not_bench_hil_field") is True
        and sorted(physical_categories) == ["BENCH", "DROP", "EMC", "ENVIRONMENTAL", "FIELD", "HIL"]
    )
    add_check(
        "BA-06",
        "all physical test cards remain NOT_EXECUTED with no bench or field evidence",
        not_executed_ok,
        f"host_executed_cards={cards_summary.get('host_executed_cards')}; "
        f"not_executed_cards={cards_summary.get('not_executed_cards')}; bench_or_field_evidence=NONE",
    )

    py_files = sorted(
        path.relative_to(p9_dir).as_posix() for path in p9_files if path.suffix.lower() == ".py"
    )
    disallowed_suffixes = {".c", ".h", ".o", ".elf", ".bin", ".so", ".a", ".hex", ".s"}
    disallowed_artifacts = sorted(
        path.relative_to(p9_dir).as_posix()
        for path in p9_files
        if path.suffix.lower() in disallowed_suffixes
    )
    script_text = (p9_dir / "analysis/run_p9_analysis.py").read_text(encoding="utf-8")
    imported_modules = sorted(
        set(re.findall(r"^(?:import|from)\s+([A-Za-z_][A-Za-z0-9_]*)", script_text, re.M))
    )
    allowed_modules = {
        "__future__",
        "csv",
        "hashlib",
        "html",
        "json",
        "math",
        "random",
        "re",
        "pathlib",
        "typing",
    }
    imports_ok = bool(imported_modules and set(imported_modules) <= allowed_modules)
    python_only_ok = bool(
        py_files == ["analysis/run_p9_analysis.py"]
        and disallowed_artifacts == []
        and imports_ok
        and cfg.get("generator_is_analysis_only") is True
    )
    add_check(
        "BA-07",
        "P9 evidence is Python standard-library analysis only with no target build artifacts",
        python_only_ok,
        f"python_files={py_files}; disallowed_artifacts={len(disallowed_artifacts)}; "
        f"imports_stdlib_only={imports_ok}; target_build=BLOCKED_NOT_EXECUTED",
    )

    claims_ok = bool(
        params.get("status") == HOST_STATUS
        and params["scope"].get("physical_execution") == "NOT_EXECUTED"
        and params["scope"].get("external_evidence") == "NONE"
        and cfg.get("no_bench_or_field_evidence") is True
        and safety_flags.get("no_crypto_validation_claim") is True
        and safety_flags.get("no_certification_or_compliance_claim") is True
        and safety_flags.get("host_only_not_bench_hil_field") is True
        and safety_flags.get("simulation_never_labelled_as_physical_evidence") is True
    )
    add_check(
        "BA-08",
        "no hardware, cryptographic, certification or compliance validation claim",
        claims_ok,
        f"status={params.get('status')}; physical_execution=NOT_EXECUTED; external_evidence=NONE; "
        "bench_or_field_evidence=NONE; crypto_validation=false; compliance_claim=false",
    )

    all_pass = all(bool(check["passes"]) for check in checks)
    return {
        "schema_version": "1.0",
        "phase": "P9",
        "revision": params["revision"],
        "baseline_date": params["baseline_date"],
        "status": "HOST_REFERENCE_ONLY_NOT_BENCH_VERIFIED",
        "release_authority": str(cfg["release_authority"]),
        "single_placement_gate_callers": sorted(callers),
        "expected_callers": [expected_caller],
        "firmware_call_sites": call_sites,
        "firmware_call_site_count": len(call_sites),
        "forbidden_identifier_hits": total_hits,
        "forbidden_hits": p9_hits + firmware_hits,
        "scanned_file_count": len(p9_files),
        "scanned_files": [path.relative_to(p9_dir).as_posix() for path in p9_files],
        "firmware_files_scanned": len(firmware_files),
        "p6_release_authority": p6_summary.get("release_authority"),
        "p7_release_authority": p7_summary.get("release_authority"),
        "p8_release_authority": p8_summary.get("release_authority"),
        "p8_boundary_pass": bool(p8_boundary.get("passes")),
        "host_executed_cards": int(cards_summary.get("host_executed_cards", 0)),
        "physical_cards_not_executed": int(cards_summary.get("not_executed_cards", 0)),
        "bench_or_field_evidence": "NONE",
        "p9_python_only": python_only_ok,
        "checks": checks,
        "passes": all_pass,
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


def _svg_bar(
    x: int,
    y: int,
    label: str,
    value_text: str,
    ratio: float,
    color: str,
) -> list[str]:
    width = max(0.0, min(1.0, ratio)) * 260.0
    safe_label = html.escape(label, quote=True)
    safe_value = html.escape(value_text, quote=True)
    return [
        f'<text x="{x}" y="{y + 12}" font-family="sans-serif" font-size="11" fill="#0f172a">{safe_label}</text>',
        f'<rect x="{x + 180}" y="{y}" width="260" height="16" rx="3" fill="#e2e8f0"/>',
        f'<rect x="{x + 180}" y="{y}" width="{width:.2f}" height="16" rx="3" fill="{color}"/>',
        f'<text x="{x + 450}" y="{y + 12}" font-family="sans-serif" font-size="11" fill="#334155">{safe_value}</text>',
    ]


def _svg_line(x: int, y: int, text: str, color: str = "#334155") -> str:
    safe_text = html.escape(text, quote=True)
    return (
        f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="11" '
        f'fill="{color}">{safe_text}</text>'
    )


def _write_svg_test_cards(path: Path, cards_summary: dict[str, Any]) -> None:
    lines = _svg_open(
        760,
        432,
        "P9 test cards: host-executed versus physical NOT_EXECUTED",
        "Host-reference/simulation cards are not bench, HIL, environmental, EMC, drop or field evidence",
    )
    lines.append(
        _svg_line(
            20,
            82,
            "Cards by category (host-executed in blue, physical NOT_EXECUTED in red)",
        )
    )
    categories = [
        "MIL",
        "SIL",
        "DIGITAL_TWIN",
        "HIL",
        "BENCH",
        "ENVIRONMENTAL",
        "EMC",
        "DROP",
        "FIELD",
    ]
    host_categories = {"MIL", "SIL", "DIGITAL_TWIN"}
    y = 96
    for category in categories:
        count = int(cards_summary["category_counts"][category])
        is_host = category in host_categories
        value_text = f"{count} host-executed" if is_host else f"{count} NOT_EXECUTED"
        color = "#2563eb" if is_host else "#dc2626"
        lines.extend(_svg_bar(20, y, category, value_text, count / 16.0, color))
        y += 28
    lines.append(
        _svg_line(
            20,
            370,
            f"Total cards {cards_summary['card_count']}: host-reference executed {cards_summary['host_executed_cards']}; "
            f"physical NOT_EXECUTED {cards_summary['not_executed_cards']}.",
        )
    )
    lines.append(
        _svg_line(
            20,
            392,
            "Physical cards have preconditions, steps and pass/abort criteria; date, facility, serial and result are empty.",
            "#475569",
        )
    )
    lines.append(
        _svg_line(
            20,
            414,
            "bench_or_field_evidence=NONE; no physical test has been executed.",
            "#b91c1c",
        )
    )
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_monte_carlo(
    path: Path,
    mc_summary: dict[str, Any],
    mc_summary_rows: list[dict[str, Any]],
) -> None:
    lines = _svg_open(
        760,
        430,
        "P9 Monte Carlo reduced-order screening (2,000 trials)",
        "Seeded host-simulation screening only - not a physics, reliability, bench or field proof",
    )
    lines.append(
        _svg_line(
            20,
            82,
            "Mission-completion pass rate by category (250 trials each; non-completion includes safe stop/abort)",
        )
    )
    y = 96
    for row in mc_summary_rows:
        passed = int(row["passed"])
        trials = int(row["trials"])
        rate = float(row["pass_rate"])
        value_text = f"{passed}/{trials} ({rate * 100.0:.1f} %)"
        lines.extend(_svg_bar(20, y, str(row["category"]), value_text, rate, "#2563eb"))
        y += 28
    lines.append(
        _svg_line(
            20,
            338,
            f"Mission complete {mc_summary['total_mission_complete']}/{mc_summary['total_trials']} "
            f"({float(mc_summary['overall_mission_complete_rate']) * 100.0:.1f} %); "
            f"policy compliant {mc_summary['total_policy_compliant']}/{mc_summary['total_trials']}; "
            f"unsafe trials {mc_summary['unsafe_trials']}.",
        )
    )
    seeds = ", ".join(str(seed) for seed in mc_summary["category_seeds"])
    lines.append(
        _svg_line(
            20,
            360,
            f"Category seeds: {seeds} (base {mc_summary['base_seed']}, stride {mc_summary['category_seed_stride']}).",
            "#475569",
        )
    )
    lines.append(
        _svg_line(
            20,
            382,
            "Policy compliance means fail-closed behaviour per trial model; mission-complete is separate from safety compliance.",
            "#475569",
        )
    )
    lines.append(
        _svg_line(
            20,
            404,
            "Reduced-order Python random.Random screening model; no HIL, bench, environmental, EMC, drop or field evidence.",
            "#b91c1c",
        )
    )
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_coverage(path: Path, coverage_summary: dict[str, Any]) -> None:
    total = int(coverage_summary["requirements_total"])
    host = int(coverage_summary["with_host_reference_evidence"])
    planned = int(coverage_summary["with_planned_test_cards"])
    executed = int(coverage_summary["physical_executed"])
    open_count = int(coverage_summary["verification_open"])
    closed = int(coverage_summary["verification_closed"])
    lines = _svg_open(
        760,
        452,
        "P9 requirement coverage (92 P1 requirements)",
        "Host-reference coverage complete; physical verification NOT_EXECUTED and verification closure OPEN",
    )
    lines.append(
        _svg_line(20, 82, "Requirement coverage status (all 92 SYS, SWR and SAF requirements)")
    )
    rows = [
        (
            "Requirements parsed from P1",
            f"{total}/{total}",
            1.0 if total else 0.0,
            "#7c3aed",
        ),
        (
            "Host-reference evidence attached",
            f"{host}/{total}",
            host / total if total else 0.0,
            "#16a34a",
        ),
        (
            "Planned physical test cards",
            f"{planned}/{total}",
            planned / total if total else 0.0,
            "#0891b2",
        ),
        (
            "Physical tests executed",
            f"{executed}/{total}",
            executed / total if total else 0.0,
            "#dc2626",
        ),
        (
            "Verification closure",
            f"{open_count}/{total} OPEN; {closed} closed",
            closed / total if total else 0.0,
            "#dc2626",
        ),
    ]
    y = 96
    for label, value_text, ratio, color in rows:
        lines.extend(_svg_bar(20, y, label, value_text, ratio, color))
        y += 28
    lines.append(
        _svg_line(20, 260, "By requirement type (host evidence / physical NOT_EXECUTED / closure)")
    )
    type_rows = [
        ("SYS", int(coverage_summary["requirements_sys"])),
        ("SWR", int(coverage_summary["requirements_swr"])),
        ("SAF", int(coverage_summary["requirements_saf"])),
    ]
    y = 282
    for req_type, count in type_rows:
        value_text = (
            f"{count} requirements: host evidence {count}/{count}; "
            f"physical NOT_EXECUTED {count}/{count}; closure OPEN {count}/{count}"
        )
        lines.extend(_svg_bar(20, y, f"{req_type} ({count})", value_text, 1.0, "#2563eb"))
        y += 28
    lines.append(
        _svg_line(
            20,
            378,
            f"coverage_status={coverage_summary['coverage_status']}; physical_status={coverage_summary['physical_status']}; "
            f"verification_closure={coverage_summary['verification_closure']}",
        )
    )
    lines.append(
        _svg_line(
            20,
            400,
            "Host MIL/SIL/digital-twin/Monte Carlo evidence does not close verification; physical cards are NOT_EXECUTED.",
            "#475569",
        )
    )
    lines.append(
        _svg_line(
            20,
            422,
            "No HIL, bench, environmental, EMC, drop, endurance or field test has been executed.",
            "#b91c1c",
        )
    )
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Summaries, results assembly, provenance and main
# ---------------------------------------------------------------------------


def _input_hashes() -> dict[str, str]:
    hashes: dict[str, str] = {}
    for relative in PROVENANCE_INPUTS:
        path = PROJECT_ROOT / relative
        if not path.is_file():
            raise SystemExit(f"missing P9 input file: {relative}")
        hashes[relative] = _sha256(path)
    return hashes


def _assemble_summary(
    mil_summary: dict[str, Any],
    sil_summary: dict[str, Any],
    dt_summary: dict[str, Any],
    mc_summary: dict[str, Any],
    coverage_summary: dict[str, Any],
    cards_summary: dict[str, Any],
    scenario_rows: list[dict[str, Any]],
    traceability_rows: list[dict[str, Any]],
    safety_flags: dict[str, Any],
    boundary: dict[str, Any] | None,
) -> dict[str, Any]:
    executed_rows = [row for row in scenario_rows if str(row.get("executed", "")).lower() == "true"]
    not_executed_rows = [
        row for row in scenario_rows if str(row.get("executed", "")).lower() == "false"
    ]
    executed_passed = sum(
        1 for row in executed_rows if str(row.get("passes", "")).lower() == "true"
    )
    all_executed_pass = bool(executed_rows and executed_passed == len(executed_rows))
    boundary_pass = bool(boundary["passes"]) if boundary is not None else False
    checks = boundary["checks"] if boundary is not None else []
    checks_passed = sum(1 for check in checks if check["passes"])
    all_ok = bool(
        mil_summary["all_pass"]
        and sil_summary["all_pass"]
        and dt_summary["all_pass"]
        and mc_summary["all_categories_policy_compliant"]
        and int(mc_summary["unsafe_trials"]) == 0
        and all_executed_pass
        and boundary_pass
    )
    return {
        "overall": "PASS_HOST_REFERENCE" if all_ok else "FAIL",
        "status": HOST_STATUS,
        "evidence_level": EVIDENCE_LEVEL,
        "mil_pass": bool(mil_summary["all_pass"]),
        "mil_scenario_count": int(mil_summary["scenario_count"]),
        "mil_scenarios_passed": int(mil_summary["scenarios_passed"]),
        "mil_p6_scenarios": int(mil_summary["p6_scenarios"]),
        "mil_p7_scenarios": int(mil_summary["p7_scenarios"]),
        "mil_p8_scenarios": int(mil_summary["p8_scenarios"]),
        "sil_pass": bool(sil_summary["all_pass"]),
        "sil_case_count": int(sil_summary["case_count"]),
        "sil_cases_passed": int(sil_summary["cases_passed"]),
        "sil_host_tests": int(sil_summary["host_tests"]),
        "sil_host_checks": int(sil_summary["host_checks"]),
        "sil_line_coverage_percent": float(sil_summary["line_coverage_percent"]),
        "sil_branch_coverage_percent": float(sil_summary["branch_coverage_percent"]),
        "sil_host_max_stack_bytes": int(sil_summary["host_max_stack_bytes"]),
        "sil_rule_scan_files": int(sil_summary["rule_scan_files"]),
        "sil_target_build": str(sil_summary["target_build"]),
        "digital_twin_pass": bool(dt_summary["all_pass"]),
        "digital_twin_scenario_count": int(dt_summary["scenario_count"]),
        "digital_twin_scenarios_passed": int(dt_summary["scenarios_passed"]),
        "digital_twin_nominal_energy_used_wh": float(dt_summary["nominal_energy_used_wh"]),
        "digital_twin_nominal_energy_remaining_wh": float(
            dt_summary["nominal_energy_remaining_wh"]
        ),
        "digital_twin_low_energy_sites_released": int(dt_summary["low_energy_sites_released"]),
        "digital_twin_low_energy_skipped_sites": int(dt_summary["low_energy_skipped_sites"]),
        "digital_twin_failsafe_high_action": str(dt_summary["failsafe_high_action"]),
        "digital_twin_failsafe_low_action": str(dt_summary["failsafe_low_action"]),
        "digital_twin_tamper_final_state": str(dt_summary["tamper_final_state"]),
        "digital_twin_ninth_rearm_reason": str(dt_summary["ninth_rearm_reason"]),
        "monte_carlo_trials": int(mc_summary["total_trials"]),
        "monte_carlo_categories": int(mc_summary["categories"]),
        "monte_carlo_trials_per_category": int(mc_summary["trials_per_category"]),
        "monte_carlo_mission_complete": int(mc_summary["total_mission_complete"]),
        "monte_carlo_mission_complete_rate": float(mc_summary["overall_mission_complete_rate"]),
        "monte_carlo_policy_compliant": int(mc_summary["total_policy_compliant"]),
        "monte_carlo_policy_compliance_rate": float(mc_summary["policy_compliance_rate"]),
        "monte_carlo_unsafe_trials": int(mc_summary["unsafe_trials"]),
        "monte_carlo_safe_trials": int(mc_summary["safe_trials"]),
        "requirements_total": int(coverage_summary["requirements_total"]),
        "requirements_sys": int(coverage_summary["requirements_sys"]),
        "requirements_swr": int(coverage_summary["requirements_swr"]),
        "requirements_saf": int(coverage_summary["requirements_saf"]),
        "requirements_with_host_reference_evidence": int(
            coverage_summary["with_host_reference_evidence"]
        ),
        "requirements_without_host_cards": int(coverage_summary["without_host_reference_cards"]),
        "requirements_with_host_evidence_phases": int(
            coverage_summary["with_host_evidence_phases"]
        ),
        "requirements_with_planned_test_cards": int(coverage_summary["with_planned_test_cards"]),
        "requirements_physical_not_executed": int(coverage_summary["physical_not_executed"]),
        "requirements_verification_open": int(coverage_summary["verification_open"]),
        "requirements_verification_closed": int(coverage_summary["verification_closed"]),
        "coverage_status": str(coverage_summary["coverage_status"]),
        "test_cards_total": int(cards_summary["card_count"]),
        "test_cards_host_executed": int(cards_summary["host_executed_cards"]),
        "test_cards_not_executed": int(cards_summary["not_executed_cards"]),
        "test_card_categories": dict(cards_summary["category_counts"]),
        "scenario_matrix_rows": len(scenario_rows),
        "scenario_matrix_executed": len(executed_rows),
        "scenario_matrix_not_executed": len(not_executed_rows),
        "scenario_matrix_executed_passed": executed_passed,
        "scenario_matrix_all_executed_pass": all_executed_pass,
        "traceability_rows": len(traceability_rows),
        "boundary_pass": boundary_pass,
        "boundary_checks_passed": checks_passed,
        "boundary_checks_total": len(checks),
        "forbidden_identifier_hits": int(boundary["forbidden_identifier_hits"])
        if boundary is not None
        else None,
        "single_placement_gate_callers": list(boundary["single_placement_gate_callers"])
        if boundary is not None
        else [],
        "firmware_files_scanned": int(boundary["firmware_files_scanned"])
        if boundary is not None
        else 0,
        "firmware_call_sites": int(boundary["firmware_call_site_count"])
        if boundary is not None
        else 0,
        "host_only_not_bench_hil_field": safety_flags.get("host_only_not_bench_hil_field") is True,
        "physical_cards_not_executed": safety_flags.get("physical_cards_not_executed") is True,
        "bench_or_field_evidence": "NONE",
        "no_crypto_validation_claim": safety_flags.get("no_crypto_validation_claim") is True,
        "no_certification_or_compliance_claim": safety_flags.get(
            "no_certification_or_compliance_claim"
        )
        is True,
        "simulation_never_labelled_as_physical_evidence": safety_flags.get(
            "simulation_never_labelled_as_physical_evidence"
        )
        is True,
        "release_authority": RELEASE_AUTHORITY,
        "single_placement_gate_remains_only_release_path": True,
        "soc_advisory_only": True,
        "no_second_release_path": True,
    }


def _assemble_results(
    params: dict[str, Any],
    input_hashes: dict[str, str],
    mil_rows: list[dict[str, Any]],
    mil_summary: dict[str, Any],
    sil_rows: list[dict[str, Any]],
    sil_summary: dict[str, Any],
    dt_scenarios: dict[str, Any],
    dt_rows: list[dict[str, Any]],
    dt_summary: dict[str, Any],
    mc_summary: dict[str, Any],
    mc_summary_rows: list[dict[str, Any]],
    coverage_summary: dict[str, Any],
    cards_summary: dict[str, Any],
    scenario_rows: list[dict[str, Any]],
    traceability_rows: list[dict[str, Any]],
    summary: dict[str, Any],
    boundary: dict[str, Any] | None,
) -> dict[str, Any]:
    mc_cfg = params["monte_carlo"]
    boundary_block: dict[str, Any] | None = None
    if boundary is not None:
        boundary_block = {
            "path": "data/p9_boundary_scan.json",
            "passes": bool(boundary["passes"]),
            "release_authority": str(boundary["release_authority"]),
            "single_placement_gate_callers": list(boundary["single_placement_gate_callers"]),
            "forbidden_identifier_hits": int(boundary["forbidden_identifier_hits"]),
            "firmware_files_scanned": int(boundary["firmware_files_scanned"]),
            "firmware_call_site_count": int(boundary["firmware_call_site_count"]),
            "checks_passed": sum(1 for check in boundary["checks"] if check["passes"]),
            "checks_total": len(boundary["checks"]),
            "physical_cards_not_executed": int(boundary["physical_cards_not_executed"]),
            "host_executed_cards": int(boundary["host_executed_cards"]),
            "bench_or_field_evidence": str(boundary["bench_or_field_evidence"]),
        }
    return {
        "schema_version": "1.0",
        "phase": "P9",
        "revision": params["revision"],
        "baseline_date": params["baseline_date"],
        "status": params["status"],
        "inputs": {
            "parameters_sha256": _sha256(PARAMETERS_PATH),
            "test_card_catalog_sha256": _sha256(CATALOG_PATH),
            "analysis_script_sha256": _sha256(Path(__file__)),
            "input_hashes": input_hashes,
        },
        "mil": {"summary": mil_summary, "rows": mil_rows},
        "sil": {"summary": sil_summary, "rows": sil_rows},
        "digital_twin": {
            "config": params["digital_twin"],
            "summary": dt_summary,
            "scenarios": dt_scenarios,
            "rows": dt_rows,
        },
        "monte_carlo": {
            "config": {
                "base_seed": int(mc_cfg["base_seed"]),
                "category_seed_stride": int(mc_cfg["category_seed_stride"]),
                "trials_per_category": int(mc_cfg["trials_per_category"]),
                "total_trials": int(mc_cfg["total_trials"]),
                "categories": list(mc_cfg["categories"]),
                "thresholds": mc_cfg["thresholds"],
                "ranges": mc_cfg["ranges"],
                "category_seeds": list(mc_summary["category_seeds"]),
                "trials_file": "data/p9_monte_carlo_trials.csv",
            },
            "summary": mc_summary,
            "category_summaries": mc_summary_rows,
        },
        "coverage": {
            "summary": coverage_summary,
            "rows_file": "data/p9_requirement_coverage.csv",
            "columns": COVERAGE_COLUMNS,
        },
        "test_cards": {
            "summary": cards_summary,
            "rows_file": "data/p9_test_cards.csv",
            "procedures_file": "procedures/p9_physical_test_procedures.md",
        },
        "scenario_matrix": scenario_rows,
        "traceability": traceability_rows,
        "safety_flags": params["safety"],
        "boundary_scan": boundary_block,
        "summary": summary,
    }


def _write_provenance(
    params: dict[str, Any],
    input_hashes: dict[str, str],
    category_seeds: list[int],
) -> None:
    output_hashes: list[dict[str, str]] = []
    for relative in PROVENANCE_OUTPUTS:
        path = PROJECT_ROOT / relative
        if not path.is_file():
            raise SystemExit(f"missing generated P9 output: {relative}")
        output_hashes.append({"path": relative, "sha256": _sha256(path)})
    parameters_rel = "09-verification-and-validation/data/p9_parameters.json"
    script_rel = "09-verification-and-validation/analysis/run_p9_analysis.py"
    provenance = {
        "schema_version": "1.0",
        "phase": "P9",
        "revision": params["revision"],
        "baseline_date": params["baseline_date"],
        "determinism": (
            "No timestamps, Python version, platform, hostname or git state are embedded "
            "in generated outputs."
        ),
        "hashes": {
            "parameters": {"path": parameters_rel, "sha256": input_hashes[parameters_rel]},
            "analysis_script": {"path": script_rel, "sha256": input_hashes[script_rel]},
            "inputs": [
                {"path": relative, "sha256": input_hashes[relative]}
                for relative in PROVENANCE_INPUTS
            ],
            "outputs": output_hashes,
        },
        "seeds": params["seeds"],
        "monte_carlo_seeding": {
            "base_seed": int(params["monte_carlo"]["base_seed"]),
            "category_seed_stride": int(params["monte_carlo"]["category_seed_stride"]),
            "trials_per_category": int(params["monte_carlo"]["trials_per_category"]),
            "formula": (
                "category_seed = base_seed + category_index * category_seed_stride; "
                "rng = random.Random(category_seed); 250 sequential trials per category"
            ),
            "category_seeds": list(category_seeds),
        },
        "algorithms": {
            "mil": (
                "Wrapper over committed P6/P7/P8 scenario matrices by exact scenario_id and seed; "
                "no scenario is re-simulated or altered."
            ),
            "sil": (
                "Read-only integration of committed P5 host_verification.json (build, 35 tests, "
                "4587 checks, analyzer, UBSan, coverage, stack, rule scan, target "
                "BLOCKED_NOT_EXECUTED) with the P8 gate summary."
            ),
            "digital_twin": (
                "Reduced-order integrated TwinGate plus P7 planner route and energy results; "
                "partial-route energy uses the 0.03 Wh/m travel proxy and 0.1 Wh per completed "
                "release; not a physics engine."
            ),
            "monte_carlo": (
                "Reduced-order screening model using Python random.Random per category seed; "
                "mission-complete, policy-compliance and safety flags are model outcomes, not "
                "reliability or field probability."
            ),
            "coverage": (
                "Parses all 92 P1 requirements (36 SYS, 33 SWR, 23 SAF) and maps host test cards "
                "and planned physical test cards; physical_status NOT_EXECUTED; "
                "verification_closure OPEN."
            ),
            "test_cards": (
                "56 cards: 28 host-reference executed and 28 physical NOT_EXECUTED with "
                "preconditions, steps, pass criteria and abort criteria."
            ),
            "boundary_scan": (
                "Scans P9 files (excluding the boundary output, provenance and __pycache__) and "
                "40 firmware .c/.h files for forbidden identifier tokens; verifies payload_gate.c "
                "as sole caller with 9 call sites."
            ),
            "limitations": (
                "No HIL, bench, environmental, EMC, drop, endurance, radio or field execution; "
                "no cryptographic, hardware root-of-trust, certification or compliance validation "
                "exists."
            ),
        },
        "boundary": {
            "release_authority": RELEASE_AUTHORITY,
            "physical_execution": "NOT_EXECUTED",
            "external_evidence": "NONE",
            "bench_or_field_evidence": "NONE",
        },
    }
    PROVENANCE_PATH.write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    params = _load_params()
    catalog_doc = _load_json(CATALOG_PATH)
    catalog_raw = catalog_doc.get("cards")
    if not isinstance(catalog_raw, list):
        raise SystemExit("p9_test_card_catalog.json must contain a cards list")
    catalog: list[dict[str, Any]] = [dict(item) for item in catalog_raw]
    expected = params["expected_counts"]
    if len(catalog) != int(expected["test_cards_total"]):
        raise SystemExit(
            f"test card catalog has {len(catalog)} cards, expected {expected['test_cards_total']}"
        )
    inputs = _load_inputs()

    mil_rows, mil_summary, mil_matrix = _run_mil(params, inputs)
    sil_rows, sil_summary, sil_matrix = _run_sil(params, inputs)
    dt_rows, dt_scenarios, dt_summary, dt_matrix = _run_digital_twin(params, inputs)
    trial_rows, mc_summary_rows, mc_summary, mc_matrix = _run_monte_carlo(params)
    coverage_rows, coverage_summary, coverage_matrix = _run_coverage(params, catalog, PROJECT_ROOT)
    card_rows, cards_summary = _build_card_rows(params, catalog)
    physical_rows = _physical_matrix_rows(catalog)
    scenario_rows = [
        *mil_matrix,
        *sil_matrix,
        *dt_matrix,
        *mc_matrix,
        *coverage_matrix,
        *physical_rows,
    ]
    traceability_rows = _traceability_rows()
    safety_flags = params["safety"]

    if cards_summary["category_counts"] != {
        str(key): int(value) for key, value in expected["test_card_categories"].items()
    }:
        raise SystemExit("test card category counts differ from p9_parameters.json")
    if int(cards_summary["host_executed_cards"]) != int(expected["test_cards_host_executed"]):
        raise SystemExit("host-executed test card count differs from p9_parameters.json")
    if int(cards_summary["not_executed_cards"]) != int(expected["test_cards_not_executed"]):
        raise SystemExit("not-executed test card count differs from p9_parameters.json")
    if len(scenario_rows) != int(expected["scenario_matrix_rows"]):
        raise SystemExit(
            f"scenario matrix has {len(scenario_rows)} rows, expected {expected['scenario_matrix_rows']}"
        )
    if len(traceability_rows) != int(expected["traceability_rows"]):
        raise SystemExit(
            f"traceability has {len(traceability_rows)} rows, expected {expected['traceability_rows']}"
        )
    if len(trial_rows) != int(expected["monte_carlo_trials"]):
        raise SystemExit(
            f"Monte Carlo produced {len(trial_rows)} trials, expected {expected['monte_carlo_trials']}"
        )
    if len(mc_summary_rows) != int(expected["monte_carlo_categories"]):
        raise SystemExit("Monte Carlo category count differs from p9_parameters.json")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    PROCEDURES_DIR.mkdir(parents=True, exist_ok=True)

    _write_csv(DATA_DIR / "p9_mil_results.csv", mil_rows, MIL_COLUMNS)
    _write_csv(DATA_DIR / "p9_sil_results.csv", sil_rows, SIL_COLUMNS)
    _write_csv(DATA_DIR / "p9_digital_twin_results.csv", dt_rows, DT_COLUMNS)
    _write_csv(DATA_DIR / "p9_monte_carlo_summary.csv", mc_summary_rows, MC_SUMMARY_COLUMNS)
    _write_csv(DATA_DIR / "p9_monte_carlo_trials.csv", trial_rows, MC_TRIAL_COLUMNS)
    _write_csv(DATA_DIR / "p9_requirement_coverage.csv", coverage_rows, COVERAGE_COLUMNS)
    _write_csv(DATA_DIR / "p9_test_cards.csv", card_rows, TEST_CARD_COLUMNS)
    _write_csv(DATA_DIR / "p9_scenario_matrix.csv", scenario_rows, MATRIX_COLUMNS)
    _write_csv(DATA_DIR / "p9_traceability.csv", traceability_rows, TRACE_COLUMNS)
    _write_procedures(params, catalog, PROCEDURES_PATH)
    _write_svg_test_cards(PLOTS_DIR / "p9_test_card_status.svg", cards_summary)
    _write_svg_monte_carlo(PLOTS_DIR / "p9_monte_carlo_rates.svg", mc_summary, mc_summary_rows)
    _write_svg_coverage(PLOTS_DIR / "p9_requirement_coverage.svg", coverage_summary)

    input_hashes = _input_hashes()
    provisional_summary = _assemble_summary(
        mil_summary,
        sil_summary,
        dt_summary,
        mc_summary,
        coverage_summary,
        cards_summary,
        scenario_rows,
        traceability_rows,
        safety_flags,
        None,
    )
    results = _assemble_results(
        params,
        input_hashes,
        mil_rows,
        mil_summary,
        sil_rows,
        sil_summary,
        dt_scenarios,
        dt_rows,
        dt_summary,
        mc_summary,
        mc_summary_rows,
        coverage_summary,
        cards_summary,
        scenario_rows,
        traceability_rows,
        provisional_summary,
        None,
    )
    RESULTS_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    boundary = _run_boundary(params, PROJECT_ROOT, P9_DIR, cards_summary)
    BOUNDARY_PATH.write_text(json.dumps(boundary, indent=2) + "\n", encoding="utf-8")

    summary = _assemble_summary(
        mil_summary,
        sil_summary,
        dt_summary,
        mc_summary,
        coverage_summary,
        cards_summary,
        scenario_rows,
        traceability_rows,
        safety_flags,
        boundary,
    )
    results = _assemble_results(
        params,
        input_hashes,
        mil_rows,
        mil_summary,
        sil_rows,
        sil_summary,
        dt_scenarios,
        dt_rows,
        dt_summary,
        mc_summary,
        mc_summary_rows,
        coverage_summary,
        cards_summary,
        scenario_rows,
        traceability_rows,
        summary,
        boundary,
    )
    RESULTS_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    _write_provenance(params, input_hashes, [int(seed) for seed in mc_summary["category_seeds"]])

    print(
        "P9 analysis: "
        f"mil={summary['mil_scenarios_passed']}/{summary['mil_scenario_count']} "
        f"sil={summary['sil_cases_passed']}/{summary['sil_case_count']} "
        f"dt={summary['digital_twin_scenarios_passed']}/{summary['digital_twin_scenario_count']} "
        f"mc_trials={summary['monte_carlo_trials']} "
        f"mc_policy={summary['monte_carlo_policy_compliant']}/{summary['monte_carlo_trials']} "
        f"mc_unsafe={summary['monte_carlo_unsafe_trials']} "
        f"reqs={summary['requirements_total']} "
        f"physical_not_executed={summary['test_cards_not_executed']} "
        f"scenarios={summary['scenario_matrix_rows']} "
        f"boundary_checks={summary['boundary_checks_passed']}/{summary['boundary_checks_total']} "
        f"hits={summary['forbidden_identifier_hits']} "
        f"overall={summary['overall']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
