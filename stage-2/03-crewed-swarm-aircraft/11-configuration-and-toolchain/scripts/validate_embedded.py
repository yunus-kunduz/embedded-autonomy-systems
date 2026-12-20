#!/usr/bin/env python3
"""Validate the Project 03 P5 sensors, avionics and embedded-software baseline."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Sequence

PROJECT_ROOT = Path(__file__).resolve().parents[2]
P5 = Path("05-sensors-and-embedded-software")
DATA = P5 / "data"
ARCH = P5 / "architecture"
ELECTRONICS = P5 / "electronics"
CDR = P5 / "cdr_input"
FIRMWARE = P5 / "firmware"
HOST_REPORT = FIRMWARE / "reports/host_verification.json"

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"

REQUIRED_FILES: tuple[str, ...] = (
    f"{P5}/README.md",
    f"{P5}/analysis/run_p5_analysis.py",
    f"{FIRMWARE}/scripts/run_host_checks.py",
    f"{FIRMWARE}/reports/host_verification.md",
    f"{HOST_REPORT}",
    f"{ARCH}/firmware_architecture.md",
    f"{ARCH}/sensor_suite_and_models.md",
    f"{ARCH}/dual_processor_partition_and_ipc.md",
    f"{ELECTRONICS}/pcb_design_intent.md",
    f"{CDR}/p5_cdr_checklist.md",
    f"{DATA}/p5_parameters.json",
    f"{DATA}/p5_analysis_results.json",
    f"{DATA}/p5_provenance.json",
    f"{DATA}/p5_boundary_scan.json",
    f"{DATA}/p5_task_timing.csv",
    f"{DATA}/p5_ipc_contract.csv",
    f"{DATA}/p5_memory_map.csv",
    f"{DATA}/p5_sensor_suite.csv",
    f"{DATA}/p5_traceability.csv",
)

REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    f"{P5}/README.md": (
        "## Honesty boundary",
        "## Scope boundary",
        "## Verified results",
        "## Reproduce",
        "## Limitations and external actions",
    ),
    f"{ARCH}/firmware_architecture.md": (
        "## Partitions and DAL allocation",
        "## Scheduling",
        "## Fault handling",
        "## Verification",
    ),
    f"{ARCH}/sensor_suite_and_models.md": (
        "## Sensor suite",
        "## Operating states",
        "## Fusion concept (P6)",
    ),
    f"{ARCH}/dual_processor_partition_and_ipc.md": (
        "## Partition",
        "## IPC",
        "## Memory",
        "## Limitations",
    ),
}

REQUIRED_PHRASES: dict[str, tuple[str, ...]] = {
    f"{P5}/README.md": (
        "no certification",
        "no airworthiness",
        "blocked_not_executed",
        "host-reference",
        "single fail-closed",
        "payload gate",
    ),
    f"{ARCH}/firmware_architecture.md": (
        "blocked_not_executed",
        "no certification",
        "payload gate",
        "watchdog",
    ),
    f"{ARCH}/dual_processor_partition_and_ipc.md": (
        "no direct actuator",
        "crc",
        "timeout",
    ),
    f"{ELECTRONICS}/pcb_design_intent.md": (
        "not released for production",
        "no certification",
        "safe/arm",
    ),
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


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _expect(errors: list[str], condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def _load_json_object(path: Path, label: str, errors: list[str]) -> dict[str, Any] | None:
    if not path.is_file():
        errors.append(f"missing {label}")
        return None
    loaded: object = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        errors.append(f"{label}: expected JSON object")
        return None
    return loaded


def _read_csv_rows(path: Path, label: str, errors: list[str]) -> list[dict[str, str]] | None:
    if not path.is_file():
        errors.append(f"missing {label}")
        return None
    with path.open(encoding="utf-8", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def _tree_files(root: Path) -> list[Path]:
    return [
        path.relative_to(root)
        for path in sorted(root.rglob("*"))
        if path.is_file() and "__pycache__" not in path.parts
    ]


# ---------------------------------------------------------------------------
# Documents and hardware report
# ---------------------------------------------------------------------------


def _validate_docs(project_root: Path, errors: list[str]) -> None:
    for relative in REQUIRED_FILES:
        if not (project_root / relative).is_file():
            errors.append(f"missing required P5 file: {relative}")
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
    for path in sorted((project_root / P5).rglob("*")):
        if not path.is_file() or path.suffix not in {".md", ".py", ".c", ".h", ".json", ".csv"}:
            continue
        if "__pycache__" in path.parts or "build" in path.parts:
            continue
        relative = path.relative_to(project_root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        for token in BACKTICK_RE.findall(text):
            if FORBIDDEN_IDENTIFIER_RE.search(token):
                errors.append(f"{relative}: forbidden identifier token in `{token}`")


def _validate_host_report(host: dict[str, Any], errors: list[str]) -> None:
    for key in (
        "build",
        "tests",
        "static_analysis",
        "ubsan",
        "coverage",
        "stack_usage",
        "rule_scan",
        "target_build",
    ):
        _expect(errors, isinstance(host.get(key), dict), f"host report: missing {key}")
    if any(
        not isinstance(host.get(key), dict)
        for key in (
            "build",
            "tests",
            "static_analysis",
            "ubsan",
            "coverage",
            "stack_usage",
            "rule_scan",
            "target_build",
        )
    ):
        return
    _expect(errors, host["build"]["result"] == "PASS", "host build did not pass")
    _expect(errors, host["tests"]["result"] == "PASS", "host tests did not pass")
    _expect(errors, int(host["tests"]["failures"]) == 0, "host tests report failures")
    _expect(errors, int(host["tests"]["checks"]) >= 300, "host check count is too low")
    _expect(errors, host["static_analysis"]["result"] == "PASS", "static analyzer did not pass")
    _expect(errors, host["ubsan"]["result"] == "PASS", "UBSan did not pass")
    _expect(
        errors,
        float(host["coverage"]["line_percent"]) >= 90.0,
        "line coverage below 90 %",
    )
    _expect(
        errors,
        float(host["coverage"]["branch_taken_percent"]) >= 70.0,
        "branch-taken coverage below 70 %",
    )
    _expect(
        errors, int(host["stack_usage"]["max_stack_bytes"]) <= 4096, "host stack exceeds 4096 B"
    )
    _expect(errors, host["rule_scan"]["result"] == "PASS", "rule scan did not pass")
    _expect(
        errors,
        int(host["rule_scan"]["forbidden_identifiers"]) == 0,
        "rule scan found forbidden identifiers",
    )
    _expect(
        errors,
        not host["rule_scan"]["unauthorized_calls"],
        "unauthorized payload energy callers exist",
    )
    _expect(
        errors,
        host["target_build"]["result"] == "BLOCKED_NOT_EXECUTED",
        "target build must remain BLOCKED_NOT_EXECUTED",
    )


def _validate_parameters(params: dict[str, Any], errors: list[str]) -> None:
    _expect(
        errors,
        params.get("schema_version") == "1.0"
        and params.get("phase") == "P5"
        and params.get("revision") == "P5-RevA"
        and params.get("baseline_date") == "2026-12-20",
        "p5_parameters.json: unexpected schema, phase, revision or date",
    )
    _expect(
        errors,
        params.get("status") == "HOST_REFERENCE_FIRMWARE_ONLY_NOT_TARGET_BUILD"
        and params.get("disposition") == "P5_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS",
        "p5_parameters.json: unexpected status or disposition",
    )
    safety = params.get("safety")
    _expect(
        errors,
        isinstance(safety, dict) and len(safety) == 14 and all(v is True for v in safety.values()),
        "p5_parameters.json: expected 14 true safety flags",
    )
    scope = params.get("scope")
    _expect(
        errors,
        isinstance(scope, dict)
        and scope.get("release_authority") == RELEASE_AUTHORITY
        and scope.get("target_build") == "BLOCKED_NOT_EXECUTED"
        and scope.get("certification_claimed") is False
        and scope.get("airworthiness_claimed") is False
        and scope.get("operational_release_authorized") is False,
        "p5_parameters.json: scope honesty fields are wrong",
    )
    expected = params.get("expected_counts")
    _expect(
        errors,
        isinstance(expected, dict)
        and expected
        == {
            "tasks": 8,
            "ipc_messages": 6,
            "memory_regions": 6,
            "sensors": 12,
            "traceability": 12,
        },
        "p5_parameters.json: expected_counts differ",
    )
    dal = params.get("dal_allocation")
    _expect(
        errors,
        isinstance(dal, list)
        and len(dal) == 12
        and {row["dal"] for row in dal} <= {"A", "B", "C", "D"},
        "p5_parameters.json: DAL allocation is invalid",
    )


# ---------------------------------------------------------------------------
# Workstream tables
# ---------------------------------------------------------------------------


def _validate_tasks(project_root: Path, params: dict[str, Any], errors: list[str]) -> None:
    rows = _read_csv_rows(project_root / DATA / "p5_task_timing.csv", "p5_task_timing.csv", errors)
    if rows is None:
        return
    tasks = params["tasks"]
    _expect(errors, len(rows) == 8, "p5_task_timing.csv: expected 8 tasks")
    _expect(
        errors,
        [row["task"] for row in rows] == [task["task"] for task in tasks],
        "p5_task_timing.csv: task order differs from parameters",
    )
    for row, task in zip(rows, tasks):
        period_ms = 1000.0 / float(task["rate_hz"])
        _expect(
            errors,
            abs(float(row["period_ms"]) - period_ms) < 1e-6,
            f"{row['task']}: period mismatch",
        )
        expected = float(task["wcet_us"]) / (period_ms * 1000.0)
        _expect(
            errors,
            abs(float(row["wcet_utilisation"]) - expected) < 1e-4,
            f"{row['task']}: utilisation mismatch",
        )
        _expect(errors, int(row["headroom_us"]) > 0, f"{row['task']}: no headroom")
    total = sum(float(row["wcet_utilisation"]) for row in rows)
    _expect(errors, total < 0.5, "total WCET utilisation is above 50 %")


def _validate_ipc(project_root: Path, params: dict[str, Any], errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p5_ipc_contract.csv", "p5_ipc_contract.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 6, "p5_ipc_contract.csv: expected 6 messages")
    _expect(
        errors,
        [row["message"] for row in rows] == [m["message"] for m in params["ipc_messages"]],
        "p5_ipc_contract.csv: message list differs",
    )
    for row, message in zip(rows, params["ipc_messages"]):
        _expect(
            errors, int(row["bytes"]) == int(message["bytes"]), f"{row['message']}: size mismatch"
        )
        _expect(errors, int(row["timeout_ms"]) > 0, f"{row['message']}: missing timeout")
        expected_bits = int(message["bytes"]) * 8 * int(message["rate_hz"])
        _expect(
            errors,
            int(row["bandwidth_bit_s"]) == expected_bits,
            f"{row['message']}: bandwidth mismatch",
        )


def _validate_memory(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(project_root / DATA / "p5_memory_map.csv", "p5_memory_map.csv", errors)
    if rows is None:
        return
    _expect(errors, len(rows) == 6, "p5_memory_map.csv: expected 6 regions")
    for row in rows:
        _expect(
            errors,
            int(row["used_kib"]) <= int(row["capacity_kib"]),
            f"{row['region']}: does not fit",
        )
        if row["region"] == "HEAP":
            _expect(
                errors, int(row["capacity_kib"]) == 0, "HEAP must be zero (no dynamic allocation)"
            )


def _validate_sensors(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p5_sensor_suite.csv", "p5_sensor_suite.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 12, "p5_sensor_suite.csv: expected 12 sensors")
    _expect(
        errors, len({row["sensor"] for row in rows}) == 12, "p5_sensor_suite.csv: duplicate sensors"
    )
    for row in rows:
        _expect(errors, bool(row["failure_mode"]), f"{row['sensor']}: missing failure mode")
        _expect(errors, bool(row["fusion_role"]), f"{row['sensor']}: missing fusion role")


def _validate_traceability(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p5_traceability.csv", "p5_traceability.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 12, "p5_traceability.csv: expected 12 rows")
    for row in rows:
        _expect(
            errors,
            (project_root / row["source_path"]).is_file(),
            f"missing source {row['source_path']}",
        )
        _expect(
            errors,
            bool(row["sys_ids"]) and bool(row["saf_ids"]),
            f"{row['trace_id']}: missing links",
        )


# ---------------------------------------------------------------------------
# Boundary, provenance and regeneration
# ---------------------------------------------------------------------------


def _validate_boundary(project_root: Path, errors: list[str]) -> None:
    boundary = _load_json_object(
        project_root / DATA / "p5_boundary_scan.json", "p5_boundary_scan.json", errors
    )
    if boundary is None:
        return
    _expect(errors, boundary.get("phase") == "P5", "p5_boundary_scan.json: wrong phase")
    _expect(errors, boundary.get("passes") is True, "p5_boundary_scan.json: did not pass")
    _expect(
        errors,
        boundary.get("forbidden_identifier_hits") == 0,
        "p5_boundary_scan.json: forbidden hits",
    )
    _expect(
        errors,
        boundary.get("payload_gate_machines") == 1,
        "p5_boundary_scan.json: payload gate machines",
    )
    _expect(
        errors,
        boundary.get("target_build_result") == "BLOCKED_NOT_EXECUTED",
        "p5_boundary_scan.json: target build",
    )
    _expect(
        errors,
        boundary.get("bench_or_field_evidence") == "NONE",
        "p5_boundary_scan.json: bench/field evidence",
    )
    checks = boundary.get("checks")
    _expect(
        errors,
        isinstance(checks, list)
        and len(checks) == 10
        and all(c.get("passes") is True for c in checks),
        "p5_boundary_scan.json: expected 10 passing checks",
    )


def _validate_provenance(project_root: Path, errors: list[str]) -> None:
    provenance = _load_json_object(
        project_root / DATA / "p5_provenance.json", "p5_provenance.json", errors
    )
    if provenance is None:
        return
    hashes = provenance.get("hashes")
    if not isinstance(hashes, dict):
        errors.append("p5_provenance.json: missing hashes")
        return
    for key, relative in (
        ("parameters", DATA / "p5_parameters.json"),
        ("analysis_script", P5 / "analysis/run_p5_analysis.py"),
    ):
        entry = hashes.get(key)
        path = project_root / relative
        _expect(
            errors,
            isinstance(entry, dict)
            and entry.get("sha256") == _sha256(path)
            and entry.get("path") == relative.as_posix(),
            f"p5_provenance.json: {key} hash not current",
        )
    for group in ("inputs", "outputs"):
        entries = hashes.get(group)
        _expect(
            errors,
            isinstance(entries, list) and bool(entries),
            f"p5_provenance.json: missing {group}",
        )
        if not isinstance(entries, list):
            continue
        for entry in entries:
            path = project_root / str(entry["path"])
            _expect(
                errors,
                path.is_file() and entry.get("sha256") == _sha256(path),
                f"p5_provenance.json: {group} hash not current for {entry.get('path')}",
            )


def _validate_regeneration(project_root: Path, errors: list[str]) -> None:
    generator_rel = P5 / "analysis/run_p5_analysis.py"
    generator = project_root / generator_rel
    if not generator.is_file():
        errors.append("cannot regenerate: P5 analysis generator is missing")
        return
    with tempfile.TemporaryDirectory(prefix="p5_validate_") as tmp:
        tmp_project = Path(tmp) / "project"
        try:
            shutil.copytree(
                project_root,
                tmp_project,
                ignore=shutil.ignore_patterns(
                    "__pycache__", ".git", ".mypy_cache", ".pytest_cache", ".ruff_cache", "build"
                ),
            )
        except OSError as exc:
            errors.append(f"cannot copy project for regeneration ({exc})")
            return
        try:
            proc = subprocess.run(
                [sys.executable, str(tmp_project / generator_rel)],
                cwd=tmp_project,
                capture_output=True,
                text=True,
                timeout=300,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            errors.append(f"regeneration execution failed ({exc})")
            return
        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout).strip().splitlines()
            errors.append(
                "deterministic regeneration failed: " + (detail[-1] if detail else "no output")
            )
            return
        committed_root = project_root / P5
        generated_root = tmp_project / P5
        for relative in sorted(set(_tree_files(committed_root)) & set(_tree_files(generated_root))):
            if relative.suffix == ".pyc":
                continue
            if (committed_root / relative).read_bytes() != (generated_root / relative).read_bytes():
                errors.append(f"deterministic regeneration mismatch: {P5}/{relative.as_posix()}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def validate(project_root: Path) -> list[str]:
    errors: list[str] = []
    _validate_docs(project_root, errors)
    params = _load_json_object(
        project_root / DATA / "p5_parameters.json", "p5_parameters.json", errors
    )
    results = _load_json_object(
        project_root / DATA / "p5_analysis_results.json", "p5_analysis_results.json", errors
    )
    host = _load_json_object(project_root / HOST_REPORT, "host_verification.json", errors)
    if params is None or host is None:
        _validate_regeneration(project_root, errors)
        return errors
    _validate_parameters(params, errors)
    _validate_host_report(host, errors)
    if results is None:
        _validate_regeneration(project_root, errors)
        return errors
    _expect(
        errors,
        results.get("phase") == "P5"
        and results.get("revision") == "P5-RevA"
        and results.get("overall") == OVERALL
        and results.get("claim_status") == CLAIM_STATUS
        and results.get("release_authority") == RELEASE_AUTHORITY,
        "p5_analysis_results.json: unexpected metadata",
    )
    summary = results.get("summary")
    if isinstance(summary, dict):
        for key in (
            "operational_release_authorized",
            "airworthiness_claimed",
            "certification_claimed",
        ):
            _expect(
                errors, summary.get(key) is False, f"p5_analysis_results.json: {key} must be false"
            )
        _expect(
            errors,
            summary.get("target_build") == "BLOCKED_NOT_EXECUTED",
            "p5_analysis_results.json: target build",
        )
        _expect(
            errors,
            summary.get("bench_or_field_evidence") == "NONE",
            "p5_analysis_results.json: bench/field evidence",
        )
    _validate_tasks(project_root, params, errors)
    _validate_ipc(project_root, params, errors)
    _validate_memory(project_root, errors)
    _validate_sensors(project_root, errors)
    _validate_traceability(project_root, errors)
    _validate_boundary(project_root, errors)
    _validate_provenance(project_root, errors)
    _validate_regeneration(project_root, errors)
    return errors


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project-root", type=Path, default=PROJECT_ROOT, help="Project 03 root directory."
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    errors = validate(args.project_root)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("Embedded control validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
