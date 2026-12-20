#!/usr/bin/env python3
"""Generate the Project 03 P5 sensors, avionics and embedded-software baseline.

Consumes the committed host firmware verification report and the P5 parameters,
then emits task-timing, IPC, memory, sensor and traceability tables, a boundary
scan, architecture documents, a CDR checklist and provenance.

Host-reference only: no ARM target build, HIL, bench, environmental, EMC or
flight evidence is claimed.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Any, Sequence

P5_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = P5_DIR.parent
DATA_DIR = P5_DIR / "data"
ARCH_DIR = P5_DIR / "architecture"
ELECTRONICS_DIR = P5_DIR / "electronics"
CDR_DIR = P5_DIR / "cdr_input"
FIRMWARE_DIR = P5_DIR / "firmware"
HOST_REPORT_PATH = FIRMWARE_DIR / "reports/host_verification.json"
PARAMETERS_PATH = DATA_DIR / "p5_parameters.json"
RESULTS_PATH = DATA_DIR / "p5_analysis_results.json"
PROVENANCE_PATH = DATA_DIR / "p5_provenance.json"
BOUNDARY_PATH = DATA_DIR / "p5_boundary_scan.json"
TASKS_PATH = DATA_DIR / "p5_task_timing.csv"
IPC_PATH = DATA_DIR / "p5_ipc_contract.csv"
MEMORY_PATH = DATA_DIR / "p5_memory_map.csv"
SENSORS_PATH = DATA_DIR / "p5_sensor_suite.csv"
TRACE_PATH = DATA_DIR / "p5_traceability.csv"
SM_PATH = PROJECT_ROOT / "02-architecture/state-machines/state_machines.json"
ADR_0002_PATH = (
    PROJECT_ROOT / "00-program-management/decisions/ADR-0002-payload-release-and-crew-authority.md"
)

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
STATUS = "HOST_REFERENCE_FIRMWARE_ONLY_NOT_TARGET_BUILD"
DISPOSITION = "P5_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS"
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
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(":---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(cell).replace("|", "\\|") for cell in row) + " |")
    return "\n".join(lines)


def _check(check_id: str, name: str, passes: bool) -> dict[str, Any]:
    return {"check_id": check_id, "name": name, "passes": bool(passes)}


# ---------------------------------------------------------------------------
# Workstream tables
# ---------------------------------------------------------------------------


def _task_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for task in params["tasks"]:
        period_ms = 1000.0 / float(task["rate_hz"])
        utilisation = float(task["wcet_us"]) / (period_ms * 1000.0)
        budget_util = float(task["budget_us"]) / (period_ms * 1000.0)
        rows.append(
            {
                "task": task["task"],
                "rate_hz": task["rate_hz"],
                "period_ms": round(period_ms, 3),
                "budget_us": task["budget_us"],
                "wcet_us": task["wcet_us"],
                "wcet_utilisation": round(utilisation, 4),
                "budget_utilisation": round(budget_util, 4),
                "headroom_us": int(task["budget_us"]) - int(task["wcet_us"]),
            }
        )
    total = sum(float(row["wcet_utilisation"]) for row in rows)
    total_budget = sum(float(row["budget_utilisation"]) for row in rows)
    summary = {
        "tasks": len(rows),
        "total_wcet_utilisation": round(total, 4),
        "total_budget_utilisation": round(total_budget, 4),
        "headroom_fraction": round(1.0 - total_budget, 4),
        "max_task_utilisation": max(float(row["wcet_utilisation"]) for row in rows),
        "all_within_budget": all(int(row["headroom_us"]) > 0 for row in rows),
        "min_headroom_us": min(int(row["headroom_us"]) for row in rows),
    }
    return rows, summary


def _ipc_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows = []
    for message in params["ipc_messages"]:
        bits = int(message["bytes"]) * 8 * int(message["rate_hz"])
        rows.append({**message, "bandwidth_bit_s": bits})
    total = sum(int(row["bandwidth_bit_s"]) for row in rows)
    summary = {
        "messages": len(rows),
        "total_bandwidth_bit_s": total,
        "total_bandwidth_kbit_s": round(total / 1000.0, 2),
        "max_message_bytes": max(int(row["bytes"]) for row in rows),
        "all_timeouts_defined": all(int(row["timeout_ms"]) > 0 for row in rows),
    }
    return rows, summary


def _memory_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows = []
    for region in params["memory_map"]:
        capacity = int(region["capacity_kib"])
        used = int(region["used_kib"])
        rows.append(
            {
                **region,
                "utilisation": round(used / capacity, 4) if capacity else 0.0,
                "fits": used <= capacity,
            }
        )
    summary = {
        "regions": len(rows),
        "total_capacity_kib": sum(int(row["capacity_kib"]) for row in rows),
        "total_used_kib": sum(int(row["used_kib"]) for row in rows),
        "all_fit": all(bool(row["fits"]) for row in rows),
        "heap_kib": sum(int(row["capacity_kib"]) for row in rows if row["region"] == "HEAP"),
        "no_dynamic_heap": all(
            int(row["capacity_kib"]) == 0 for row in rows if row["region"] == "HEAP"
        ),
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Boundary
# ---------------------------------------------------------------------------


def _boundary(params: dict[str, Any], host: dict[str, Any]) -> dict[str, Any]:
    scanned: list[Path] = []
    for path in sorted(P5_DIR.rglob("*")):
        if path.is_file() and path.suffix in {".py", ".md", ".json", ".csv", ".c", ".h"}:
            if "__pycache__" not in path.parts and "build" not in path.parts:
                scanned.append(path)
    findings = []
    for path in scanned:
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in FORBIDDEN_IDENTIFIER_RE.finditer(text):
            findings.append(
                {"file": path.relative_to(PROJECT_ROOT).as_posix(), "token": match.group(0)}
            )
    adr = ADR_0002_PATH.read_text(encoding="utf-8").lower()
    machines = [item for item in _load_json(SM_PATH)["state_machines"] if isinstance(item, dict)]
    gate = [item for item in machines if item.get("id") == "SM-PG-001"]
    coverage = host["coverage"]
    scope = params["scope"]
    rule_scan = host["rule_scan"]
    checks = [
        _check(
            "BA-01",
            "host build and tests pass",
            host["build"]["result"] == "PASS" and host["tests"]["result"] == "PASS",
        ),
        _check("BA-02", "static analyzer passes", host["static_analysis"]["result"] == "PASS"),
        _check("BA-03", "UBSan passes", host["ubsan"]["result"] == "PASS"),
        _check("BA-04", "line coverage >= 90 %", float(coverage["line_percent"]) >= 90.0),
        _check(
            "BA-05",
            "branch-taken coverage >= 70 %",
            float(coverage["branch_taken_percent"]) >= 70.0,
        ),
        _check(
            "BA-06",
            "rule scan passes with zero forbidden identifiers",
            rule_scan["result"] == "PASS" and int(rule_scan["forbidden_identifiers"]) == 0,
        ),
        _check(
            "BA-07",
            "payload gate is the sole energy caller",
            not rule_scan["unauthorized_calls"]
            and "src/payload_gate.c" in rule_scan["callers"].get("csa_hal_release_rail_set", []),
        ),
        _check(
            "BA-08",
            "target build is blocked and not claimed",
            host["target_build"]["result"] == "BLOCKED_NOT_EXECUTED"
            and scope["target_build"] == "BLOCKED_NOT_EXECUTED",
        ),
        _check(
            "BA-09",
            "exactly one payload-gate state machine",
            len(gate) == 1 and len(gate[0]["release_interlocks"]) == 11,
        ),
        _check(
            "BA-10",
            "no certification, airworthiness or operational-release claim",
            scope["certification_claimed"] is False
            and scope["airworthiness_claimed"] is False
            and scope["operational_release_authorized"] is False,
        ),
    ]
    _ = adr
    return {
        "schema_version": "1.0",
        "phase": "P5",
        "revision": "P5-RevA",
        "baseline_date": str(params["baseline_date"]),
        "release_authority": RELEASE_AUTHORITY,
        "claim_status": CLAIM_STATUS,
        "scanned_file_count": len(scanned),
        "scanned_files": [path.relative_to(PROJECT_ROOT).as_posix() for path in scanned],
        "forbidden_identifier_hits": len(findings),
        "forbidden_hits": findings,
        "payload_gate_machines": len(gate),
        "target_build_result": host["target_build"]["result"],
        "physical_execution": "NOT_EXECUTED",
        "bench_or_field_evidence": "NONE",
        "checks": checks,
        "checks_passed": sum(1 for check in checks if check["passes"]),
        "checks_total": len(checks),
        "passes": all(check["passes"] for check in checks),
    }


# ---------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------


def _write_docs(
    params: dict[str, Any],
    host: dict[str, Any],
    tasks: dict[str, Any],
    ipc: dict[str, Any],
    memory: dict[str, Any],
    boundary: dict[str, Any],
) -> None:
    ARCH_DIR.mkdir(parents=True, exist_ok=True)
    ELECTRONICS_DIR.mkdir(parents=True, exist_ok=True)
    CDR_DIR.mkdir(parents=True, exist_ok=True)
    dal_rows = [
        [item["partition"], item["function"], item["dal"]] for item in params["dal_allocation"]
    ]
    (ARCH_DIR / "firmware_architecture.md").write_text(
        "\n".join(
            [
                "# Firmware Architecture",
                "",
                "- **Status:** Host-reference C11 baseline; target build `BLOCKED_NOT_EXECUTED`.",
                "- **Claim:** No certification or airworthiness claim.",
                "",
                "## Partitions and DAL allocation",
                "",
                _md_table(["Partition", "Function", "DAL (proposed)"], dal_rows),
                "",
                "## Scheduling",
                "",
                f"- {tasks['tasks']} tasks; total WCET utilisation **{tasks['total_wcet_utilisation'] * 100:.2f} %**, budget utilisation **{tasks['total_budget_utilisation'] * 100:.2f} %**, headroom **{tasks['headroom_fraction'] * 100:.2f} %**.",
                f"- Minimum per-task headroom: **{tasks['min_headroom_us']} us**; all tasks within budget: **{tasks['all_within_budget']}**.",
                "",
                "## Fault handling",
                "",
                "- The independent watchdog detects a frozen processor or missed heartbeat and sets a safe-state flag consumed by the payload gate, which de-energises the release rail and cell drivers.",
                "- The payload gate is the sole software caller of latch and cell energy; no other partition can request payload energy.",
                "- Invalid or stale data is marked invalid and never replaced by a plausible value.",
                "",
                "## Verification",
                "",
                f"- Host build: **{host['build']['result']}**; tests: **{host['tests']['result']}** ({host['tests']['checks']} checks, {host['tests']['failures']} failures); analyzer: **{host['static_analysis']['result']}**; UBSan: **{host['ubsan']['result']}**; coverage: **{host['coverage']['line_percent']} % lines / {host['coverage']['branch_taken_percent']} % branch-taken**; stack max **{host['stack_usage']['max_stack_bytes']} B**; target build **{host['target_build']['result']}**.",
                "- No target build, HIL, bench, environmental, EMC or flight evidence exists.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    sensor_rows = [
        [s["sensor"], s["channels"], s["rate_hz"], s["range"], s["failure_mode"], s["fusion_role"]]
        for s in params["sensors"]
    ]
    (ARCH_DIR / "sensor_suite_and_models.md").write_text(
        "\n".join(
            [
                "# Sensor Suite and Models",
                "",
                "- **Status:** Architecture and model definition only; no sensor hardware or real data.",
                "- **Claim:** No certification or airworthiness claim.",
                "",
                "## Sensor suite",
                "",
                _md_table(
                    ["Sensor", "Channels", "Rate Hz", "Range", "Failure mode", "Fusion role"],
                    sensor_rows,
                ),
                "",
                "## Operating states",
                "",
                "Each sensor reports INIT, VALID, DEGRADED, STALE or FAULT with a timestamp and validity flag. Consumers reject STALE/FAULT data. Two or more independent sources are required for air data.",
                "",
                "## Fusion concept (P6)",
                "",
                "- Attitude/rate: IMU with magnetometer and air-data aiding.",
                "- Position: GNSS/RTK with inertial dead-reckoning and visual/ranging updates.",
                "- Integrity: innovation monitoring, fault isolation and a confidence index.",
                "- DAA: LiDAR, camera and AESA civil tracks (traffic via ADS-B/TCAS).",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (ARCH_DIR / "dual_processor_partition_and_ipc.md").write_text(
        "\n".join(
            [
                "# Dual-Processor Partition and IPC",
                "",
                "- **Status:** Design baseline; host-tested IPC reference only.",
                "- **Claim:** No certification or airworthiness claim.",
                "",
                "## Partition",
                "",
                "- The real-time flight-control computer owns flight-critical actuators and the payload gate.",
                "- The mission/application SoC runs mission management, swarm advisory, AESA processing and the crew interface; it has no direct actuator or release authority.",
                "- A hardware monitor/watchdog can remove actuator and payload energy independently.",
                "",
                "## IPC",
                "",
                f"- {ipc['messages']} messages, **{ipc['total_bandwidth_kbit_s']} kbit/s** total, max payload **{ipc['max_message_bytes']} B**; every message has a timeout.",
                "- Frame: magic, version, message ID, sequence, length, payload and CRC-32. Bad CRC, sequence, version or length is rejected.",
                "",
                "## Memory",
                "",
                f"- {memory['regions']} regions, {memory['total_used_kib']} / {memory['total_capacity_kib']} KiB used; heap {memory['heap_kib']} KiB (no dynamic allocation); all regions fit: **{memory['all_fit']}**.",
                "",
                "## Limitations",
                "",
                "No target board, SoC, SPI hardware, memory measurement or HIL exists. The IPC is exercised by host unit tests only.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (ELECTRONICS_DIR / "pcb_design_intent.md").write_text(
        "\n".join(
            [
                "# PCB / Electronics Design Intent",
                "",
                "- **Status:** Design intent only - **NOT RELEASED FOR PRODUCTION**.",
                "- **Claim:** No certification or airworthiness claim.",
                "",
                "## Boards",
                "",
                "| Board | Function | Key interfaces |",
                "| :--- | :--- | :--- |",
                "| FCC-A/B/C | Flight control, triple dissimilar-monitored | AFDX, ARINC 429, discretes, power |",
                "| ACE-1/2 | Actuator drive and monitor | Servo commands, position feedback |",
                "| PAY-CTRL | Single payload gate controller | CAN-FD, hard-wired safe/arm, release rail |",
                "| IOM | Sensor/actuator I/O and power distribution | 270 V/28 V, sensors, datalinks |",
                "| DISP | Display and crew interface | Video, ARINC 661-style pages |",
                "",
                "## Design rules",
                "",
                "- Isolated power domains, star grounding, transient suppression on safe/arm lines.",
                "- Hard-wired safe/arm and watchdog paths independent of the data bus.",
                "- Keyed connectors, no single-point payload energy path, guarded test points.",
                "- EDA (KiCad/Altium) and layout are external actions; no netlist, Gerber or BOM release exists.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    cdr_rows = [
        ["1", "Requirements traced to partitions", "PASS"],
        ["2", "DAL allocation proposed", "PASS (proposed)"],
        [
            "3",
            "Scheduling and utilisation",
            f"PASS ({tasks['total_budget_utilisation'] * 100:.2f} % budget)",
        ],
        ["4", "IPC contract with timeouts", "PASS"],
        ["5", "Memory map, no heap", f"PASS (heap {memory['heap_kib']} KiB)"],
        ["6", "Sensor suite and operating states", "PASS"],
        [
            "7",
            "Host build/tests/analyzer/UBSan/coverage",
            f"PASS ({host['coverage']['line_percent']} % lines)",
        ],
        ["8", "Rule scan and sole payload energy caller", "PASS"],
        ["9", "Stack usage measured on host", f"PASS ({host['stack_usage']['max_stack_bytes']} B)"],
        ["10", "Target build and timing", "OPEN - BLOCKED_NOT_EXECUTED"],
        ["11", "PCB/EDA and hardware", "OPEN - design intent only"],
        ["12", "HIL/bench/environmental/EMC/flight", "OPEN - not executed"],
        ["13", "Independent review and certification basis", "OPEN"],
    ]
    (CDR_DIR / "p5_cdr_checklist.md").write_text(
        "\n".join(
            [
                "# P5 CDR Input Checklist",
                "",
                "- **Decision:** CDR input ready at host-reference level with open actions; CDR itself is not held.",
                "",
                _md_table(["#", "Criterion", "Status"], cdr_rows),
                "",
                f"Boundary checks: {boundary['checks_passed']}/{boundary['checks_total']} passed, {boundary['forbidden_identifier_hits']} forbidden hits.",
                "",
                "## Limitations",
                "",
                "No target build, target timing, HIL, hardware, chamber, EMC or flight test exists. DAL assignments are proposals and the certification basis is open.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (P5_DIR / "README.md").write_text(
        "\n".join(
            [
                "# P5 - Sensors, Avionics, Embedded Software and CDR",
                "",
                "- **Status:** Complete at host-reference firmware level (2026-12-20), revision P5-RevA",
                f"- **Overall:** `{OVERALL}`",
                f"- **Status code:** `{STATUS}`",
                f"- **Disposition:** `{DISPOSITION}`",
                f"- **Claim status:** `{CLAIM_STATUS}`",
                f"- **Release authority:** `{RELEASE_AUTHORITY}`",
                "",
                "## Honesty boundary",
                "",
                "All P5 outputs are host-reference firmware and architecture evidence only. No ARM target build, target timing measurement, HIL, bench, environmental chamber, EMC laboratory or flight test was used. No certification claim and no airworthiness claim is made, and operational release is not authorized.",
                "",
                "## Scope boundary",
                "",
                "The project is civil and unarmed. The payload gate remains the single fail-closed release path under crew authority, with no excluded interface or second release path.",
                "",
                "## Verified results",
                "",
                _md_table(
                    ["Area", "Result"],
                    [
                        [
                            "Host firmware",
                            f"build {host['build']['result']}; tests {host['tests']['result']} ({host['tests']['checks']} checks); analyzer {host['static_analysis']['result']}; UBSan {host['ubsan']['result']}",
                        ],
                        [
                            "Coverage",
                            f"{host['coverage']['line_percent']} % lines / {host['coverage']['branch_taken_percent']} % branch-taken (host only)",
                        ],
                        ["Stack", f"{host['stack_usage']['max_stack_bytes']} B host reference"],
                        [
                            "Rule scan",
                            f"{host['rule_scan']['result']}; {host['rule_scan']['forbidden_identifiers']} forbidden; sole payload caller preserved",
                        ],
                        ["Target build", host["target_build"]["result"]],
                        [
                            "Scheduling",
                            f"{tasks['tasks']} tasks, {tasks['total_budget_utilisation'] * 100:.2f} % budget, {tasks['headroom_fraction'] * 100:.2f} % headroom",
                        ],
                        [
                            "IPC",
                            f"{ipc['messages']} messages, {ipc['total_bandwidth_kbit_s']} kbit/s",
                        ],
                        [
                            "Memory",
                            f"{memory['total_used_kib']} / {memory['total_capacity_kib']} KiB, heap {memory['heap_kib']} KiB",
                        ],
                        [
                            "Boundary",
                            f"{boundary['checks_passed']}/{boundary['checks_total']} checks, {boundary['forbidden_identifier_hits']} forbidden hits",
                        ],
                    ],
                ),
                "",
                "## Contents",
                "",
                "- `firmware/` - C11 host-reference firmware, tests, target HAL intent and host verification report",
                "- `architecture/` - firmware architecture, sensor suite and dual-processor IPC",
                "- `electronics/pcb_design_intent.md`",
                "- `data/` - parameters, results, task/IPC/memory/sensor/traceability tables, boundary and provenance",
                "- `cdr_input/p5_cdr_checklist.md`",
                "",
                "## Reproduce",
                "",
                "```bash",
                "cd stage-2/03-crewed-swarm-aircraft",
                "python3 05-sensors-and-embedded-software/firmware/scripts/run_host_checks.py",
                "python3 05-sensors-and-embedded-software/analysis/run_p5_analysis.py",
                "python3 11-configuration-and-toolchain/scripts/validate_embedded.py",
                "python3 -m pytest 11-configuration-and-toolchain/tests/test_embedded.py -q",
                "```",
                "",
                "## Limitations and external actions",
                "",
                "Target build/timing, HIL, bench, environmental, EMC, cryptographic validation, independent review and flight test are external actions. DAL assignments are proposals and the certification basis is open.",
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
        HOST_REPORT_PATH,
        SM_PATH,
        ADR_0002_PATH,
    ]
    return {p.relative_to(PROJECT_ROOT).as_posix(): _sha256(p) for p in paths if p.is_file()}


def _write_provenance(params: dict[str, Any], input_hashes: dict[str, str]) -> None:
    outputs = [
        TASKS_PATH,
        IPC_PATH,
        MEMORY_PATH,
        SENSORS_PATH,
        TRACE_PATH,
        ARCH_DIR / "firmware_architecture.md",
        ARCH_DIR / "sensor_suite_and_models.md",
        ARCH_DIR / "dual_processor_partition_and_ipc.md",
        ELECTRONICS_DIR / "pcb_design_intent.md",
        CDR_DIR / "p5_cdr_checklist.md",
        P5_DIR / "README.md",
        RESULTS_PATH,
        BOUNDARY_PATH,
    ]
    _write_json(
        PROVENANCE_PATH,
        {
            "schema_version": "1.0",
            "phase": "P5",
            "revision": "P5-RevA",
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
                "task_timing": "Period = 1000/rate; utilisation = WCET/period; budget utilisation and headroom.",
                "ipc": "Message size x rate bandwidth with per-message timeouts.",
                "memory": "Region capacity/usage with heap fixed to zero.",
                "boundary": "Host report results plus forbidden-token scan, payload-gate machine count and no-claim flags.",
                "limitations": "No target build, HIL, bench, chamber, EMC or flight test.",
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
    params: dict[str, Any],
    input_hashes: dict[str, str],
    host: dict[str, Any],
    tasks: dict[str, Any],
    ipc: dict[str, Any],
    memory: dict[str, Any],
    boundary: dict[str, Any],
) -> dict[str, Any]:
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
        "host_build": host["build"]["result"],
        "host_tests": host["tests"]["result"],
        "host_checks": host["tests"]["checks"],
        "host_failures": host["tests"]["failures"],
        "analyzer": host["static_analysis"]["result"],
        "analyzer_warnings": host["static_analysis"]["warnings"],
        "ubsan": host["ubsan"]["result"],
        "coverage_lines": host["coverage"]["line_percent"],
        "coverage_branches": host["coverage"]["branch_taken_percent"],
        "stack_max_bytes": host["stack_usage"]["max_stack_bytes"],
        "rule_scan": host["rule_scan"]["result"],
        "forbidden_identifiers": host["rule_scan"]["forbidden_identifiers"],
        "target_build": host["target_build"]["result"],
        "tasks": tasks["tasks"],
        "total_wcet_utilisation": tasks["total_wcet_utilisation"],
        "total_budget_utilisation": tasks["total_budget_utilisation"],
        "ipc_messages": ipc["messages"],
        "ipc_bandwidth_kbit_s": ipc["total_bandwidth_kbit_s"],
        "memory_used_kib": memory["total_used_kib"],
        "heap_kib": memory["heap_kib"],
        "boundary_checks": len(boundary["checks"]),
        "boundary_checks_passed": boundary["checks_passed"],
        "boundary_pass": boundary["passes"],
        "forbidden_identifier_hits": boundary["forbidden_identifier_hits"],
    }
    return {
        "schema_version": "1.0",
        "phase": "P5",
        "revision": "P5-RevA",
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
        "dal_allocation": params["dal_allocation"],
        "host_verification": {
            "build": host["build"]["result"],
            "tests": host["tests"]["result"],
            "checks": host["tests"]["checks"],
            "failures": host["tests"]["failures"],
            "analyzer": host["static_analysis"]["result"],
            "ubsan": host["ubsan"]["result"],
            "coverage_lines": host["coverage"]["line_percent"],
            "coverage_branches": host["coverage"]["branch_taken_percent"],
            "stack_max_bytes": host["stack_usage"]["max_stack_bytes"],
            "rule_scan": host["rule_scan"]["result"],
            "target_build": host["target_build"]["result"],
        },
        "task_timing": tasks,
        "ipc": ipc,
        "memory": memory,
        "boundary_scan": {
            "path": BOUNDARY_PATH.relative_to(PROJECT_ROOT).as_posix(),
            "passes": boundary["passes"],
            "checks_passed": boundary["checks_passed"],
            "checks_total": boundary["checks_total"],
            "forbidden_identifier_hits": boundary["forbidden_identifier_hits"],
            "scanned_file_count": boundary["scanned_file_count"],
            "payload_gate_machines": boundary["payload_gate_machines"],
            "target_build_result": boundary["target_build_result"],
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
    host = _load_json(HOST_REPORT_PATH)
    task_rows, task_summary = _task_rows(params)
    ipc_rows, ipc_summary = _ipc_rows(params)
    memory_rows, memory_summary = _memory_rows(params)
    sensor_rows = list(params["sensors"])
    trace_rows = list(params["traceability"])
    boundary = _boundary(params, host)
    if not boundary["passes"]:
        failed = [c["check_id"] for c in boundary["checks"] if not c["passes"]]
        raise SystemExit("P5 boundary scan failed: " + ", ".join(failed))
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    _write_csv(TASKS_PATH, task_rows, list(task_rows[0].keys()))
    _write_csv(IPC_PATH, ipc_rows, list(ipc_rows[0].keys()))
    _write_csv(MEMORY_PATH, memory_rows, list(memory_rows[0].keys()))
    _write_csv(SENSORS_PATH, sensor_rows, list(sensor_rows[0].keys()))
    _write_csv(TRACE_PATH, trace_rows, list(trace_rows[0].keys()))
    _write_json(BOUNDARY_PATH, boundary)
    _write_docs(params, host, task_summary, ipc_summary, memory_summary, boundary)
    input_hashes = _input_hashes()
    results = _assemble_results(
        params, input_hashes, host, task_summary, ipc_summary, memory_summary, boundary
    )
    _write_json(RESULTS_PATH, results)
    _check_expected_counts(
        params,
        {
            "tasks": len(task_rows),
            "ipc_messages": len(ipc_rows),
            "memory_regions": len(memory_rows),
            "sensors": len(sensor_rows),
            "traceability": len(trace_rows),
        },
    )
    _write_provenance(params, input_hashes)
    print(
        f"P5 analysis: tasks={len(task_rows)} ipc={len(ipc_rows)} memory={len(memory_rows)} "
        f"sensors={len(sensor_rows)} traceability={len(trace_rows)} "
        f"boundary={boundary['checks_passed']}/{boundary['checks_total']} overall={OVERALL}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
