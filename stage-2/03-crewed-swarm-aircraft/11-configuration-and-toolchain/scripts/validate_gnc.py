#!/usr/bin/env python3
"""Validate the Project 03 P7 fly-by-wire and GNC baseline."""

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
P7 = Path("07-guidance-navigation-control")
DATA = P7 / "data"
CONTROL = P7 / "control"
MATLAB = P7 / "matlab"
PLOTS = P7 / "plots"
VERIFICATION = P7 / "verification"

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"

REQUIRED_FILES: tuple[str, ...] = (
    f"{P7}/README.md",
    f"{P7}/analysis/run_p7_analysis.py",
    f"{DATA}/p7_parameters.json",
    f"{DATA}/p7_analysis_results.json",
    f"{DATA}/p7_provenance.json",
    f"{DATA}/p7_boundary_scan.json",
    f"{DATA}/p7_stability_margins.csv",
    f"{DATA}/p7_autopilot_modes.csv",
    f"{DATA}/p7_mode_transitions.csv",
    f"{DATA}/p7_envelope_protection.csv",
    f"{DATA}/p7_takeover_latency.csv",
    f"{DATA}/p7_pil_hil_scenarios.csv",
    f"{DATA}/p7_traceability.csv",
    f"{CONTROL}/control_law_report.md",
    f"{CONTROL}/stability_margins_report.md",
    f"{CONTROL}/autopilot_modes_report.md",
    f"{CONTROL}/crew_takeover_report.md",
    f"{MATLAB}/short_period.m",
    f"{MATLAB}/roll_mode.m",
    f"{MATLAB}/README.md",
    f"{MATLAB}/octave_output.txt",
    f"{VERIFICATION}/p7_exit_checklist.md",
    f"{PLOTS}/p7_stability_margins.svg",
    f"{PLOTS}/p7_takeover_latency.svg",
    f"{PLOTS}/p7_mode_matrix.svg",
)

REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    f"{P7}/README.md": (
        "## Honesty boundary",
        "## Scope boundary",
        "## Verified results",
        "## Contents",
        "## Reproduce",
        "## Limitations and external actions",
    ),
    f"{CONTROL}/control_law_report.md": (
        "## Structure",
        "## Modes",
        "## Gains and limits",
        "## Envelope protection",
        "## Limitations",
    ),
    f"{CONTROL}/crew_takeover_report.md": (
        "## Finding",
        "## Limitations",
    ),
}

REQUIRED_PHRASES: dict[str, tuple[str, ...]] = {
    f"{P7}/README.md": (
        "no certification",
        "no airworthiness",
        "host-reference",
        "single fail-closed",
        "not_executed",
    ),
    f"{CONTROL}/control_law_report.md": (
        "direct law",
        "envelope limiter",
        "no h",
    ),
    f"{CONTROL}/crew_takeover_report.md": (
        "not waived",
        "open action",
        "0.30 s",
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
        p.relative_to(root)
        for p in sorted(root.rglob("*"))
        if p.is_file() and "__pycache__" not in p.parts
    ]


def _validate_docs(project_root: Path, errors: list[str]) -> None:
    for relative in REQUIRED_FILES:
        if not (project_root / relative).is_file():
            errors.append(f"missing required P7 file: {relative}")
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
    for path in sorted((project_root / P7).rglob("*.md")):
        relative = path.relative_to(project_root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        for token in BACKTICK_RE.findall(text):
            if FORBIDDEN_IDENTIFIER_RE.search(token):
                errors.append(f"{relative}: forbidden identifier token in `{token}`")


def _validate_parameters(params: dict[str, Any], errors: list[str]) -> None:
    _expect(
        errors,
        params.get("schema_version") == "1.0"
        and params.get("phase") == "P7"
        and params.get("revision") == "P7-RevA"
        and params.get("baseline_date") == "2026-12-20",
        "p7_parameters.json: unexpected schema, phase, revision or date",
    )
    _expect(
        errors,
        params.get("status") == "HOST_REFERENCE_SIMULATION_ONLY_NOT_TESTED"
        and params.get("disposition") == "P7_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS",
        "p7_parameters.json: unexpected status or disposition",
    )
    safety = params.get("safety")
    _expect(
        errors,
        isinstance(safety, dict) and len(safety) == 15 and all(v is True for v in safety.values()),
        "p7_parameters.json: expected 15 true safety flags",
    )
    scope = params.get("scope")
    _expect(
        errors,
        isinstance(scope, dict)
        and scope.get("release_authority") == RELEASE_AUTHORITY
        and scope.get("certification_claimed") is False
        and scope.get("airworthiness_claimed") is False
        and scope.get("operational_release_authorized") is False,
        "p7_parameters.json: scope honesty fields are wrong",
    )
    expected = params.get("expected_counts")
    _expect(
        errors,
        isinstance(expected, dict)
        and expected
        == {
            "flight_conditions": 3,
            "stability_rows": 6,
            "autopilot_modes": 9,
            "mode_transition_rows": 16,
            "takeover_rows": 4,
            "pil_hil_scenarios": 6,
            "traceability": 12,
            "boundary_checks": 10,
        },
        "p7_parameters.json: expected_counts differ",
    )


def _validate_margins(project_root: Path, params: dict[str, Any], errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p7_stability_margins.csv", "p7_stability_margins.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 6, "p7_stability_margins.csv: expected 6 rows")
    expected = [(c["id"], axis) for c in params["flight_conditions"] for axis in ("pitch", "roll")]
    _expect(
        errors,
        [(row["condition_id"], row["axis"]) for row in rows] == expected,
        "p7_stability_margins.csv: condition/axis set differs",
    )
    for row in rows:
        gm = float(row["gain_margin_db"])
        pm = float(row["phase_margin_deg"])
        _expect(
            errors,
            row["gm_pass"] == str(gm >= 6.0),
            f"{row['condition_id']}/{row['axis']}: GM flag inconsistent",
        )
        _expect(
            errors,
            row["pm_pass"] == str(pm >= 45.0),
            f"{row['condition_id']}/{row['axis']}: PM flag inconsistent",
        )
        expected_status = "PASS" if gm >= 6.0 and pm >= 45.0 else "FAIL_OPEN_ACTION"
        _expect(
            errors,
            row["status"] == expected_status,
            f"{row['condition_id']}/{row['axis']}: status inconsistent",
        )
    failures = [f"{row['condition_id']}/{row['axis']}" for row in rows if row["status"] != "PASS"]
    _expect(errors, failures == ["FC-03/roll"], f"unexpected failing loops {failures}")


def _validate_protection(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p7_envelope_protection.csv", "p7_envelope_protection.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 6, "p7_envelope_protection.csv: expected 6 rows")
    for row in rows:
        command = float(row["command"])
        limit = float(row["limit"])
        protected = float(row["protected_command"])
        if row["unit"] == "m/s" and command < limit:
            expected = limit
        else:
            expected = min(command, limit)
        _expect(
            errors, abs(protected - expected) < 1e-9, f"{row['id']}: protected command is wrong"
        )
        _expect(
            errors,
            row["status"] == ("LIMITED" if abs(command - protected) > 1e-9 else "NOT_LIMITED"),
            f"{row['id']}: status inconsistent",
        )


def _validate_modes(project_root: Path, params: dict[str, Any], errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p7_autopilot_modes.csv", "p7_autopilot_modes.csv", errors
    )
    transitions = _read_csv_rows(
        project_root / DATA / "p7_mode_transitions.csv", "p7_mode_transitions.csv", errors
    )
    if rows is None or transitions is None:
        return
    _expect(errors, len(rows) == 9, "p7_autopilot_modes.csv: expected 9 modes")
    _expect(
        errors,
        [row["mode"] for row in rows] == [m["mode"] for m in params["autopilot_modes"]],
        "p7_autopilot_modes.csv: mode list differs",
    )
    _expect(
        errors,
        all(row["requires_crew"] == "True" for row in rows),
        "every mode must require crew engagement",
    )
    _expect(errors, len(transitions) == 16, "p7_mode_transitions.csv: expected 16 rows")
    names = {row["mode"] for row in rows}
    _expect(
        errors,
        all(row["from_mode"] in names and row["to_mode"] in names for row in transitions),
        "mode transition references an unknown mode",
    )
    _expect(
        errors,
        sum(1 for row in transitions if row["status"] == "ALLOWED") == 12,
        "expected 12 allowed transitions",
    )
    _expect(
        errors,
        sum(1 for row in transitions if row["status"] == "DENIED") == 4,
        "expected 4 denied transitions",
    )


def _validate_takeover(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p7_takeover_latency.csv", "p7_takeover_latency.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 4, "p7_takeover_latency.csv: expected 4 rows")
    by_id = {row["id"]: row for row in rows}
    for row in rows:
        total = float(row["sensing_s"]) + float(row["compute_s"]) + float(row["surface_rate_s"])
        _expect(errors, abs(float(row["total_s"]) - total) < 1e-9, f"{row['id']}: total mismatch")
        _expect(
            errors,
            row["status"]
            == ("PASS" if total <= float(row["requirement_s"]) else "FAIL_OPEN_ACTION"),
            f"{row['id']}: status inconsistent",
        )
    _expect(
        errors, by_id["TO-03"]["status"] == "FAIL_OPEN_ACTION", "TO-03 must remain an open action"
    )
    _expect(
        errors, max(float(row["total_s"]) for row in rows) <= 0.35, "takeover hard bound exceeded"
    )


def _validate_hil(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p7_pil_hil_scenarios.csv", "p7_pil_hil_scenarios.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 6, "p7_pil_hil_scenarios.csv: expected 6 rows")
    _expect(
        errors,
        all(row["status"] == "NOT_EXECUTED" for row in rows),
        "PIL/HIL scenarios must remain NOT_EXECUTED",
    )


def _validate_octave(project_root: Path, errors: list[str]) -> None:
    path = project_root / MATLAB / "octave_output.txt"
    if not path.is_file():
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    _expect(errors, "short_period wn=" in text, "octave output missing short-period result")
    _expect(errors, "roll_mode tau=" in text, "octave output missing roll-mode result")


def _validate_traceability(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p7_traceability.csv", "p7_traceability.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 12, "p7_traceability.csv: expected 12 rows")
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


def _validate_boundary(project_root: Path, errors: list[str]) -> None:
    boundary = _load_json_object(
        project_root / DATA / "p7_boundary_scan.json", "p7_boundary_scan.json", errors
    )
    if boundary is None:
        return
    _expect(errors, boundary.get("passes") is True, "p7_boundary_scan.json: did not pass")
    _expect(
        errors,
        boundary.get("forbidden_identifier_hits") == 0,
        "p7_boundary_scan.json: forbidden hits",
    )
    _expect(
        errors,
        boundary.get("payload_gate_machines") == 1,
        "p7_boundary_scan.json: payload gate machines",
    )
    _expect(
        errors,
        boundary.get("bench_or_field_evidence") == "NONE",
        "p7_boundary_scan.json: bench/field evidence",
    )
    checks = boundary.get("checks")
    _expect(
        errors,
        isinstance(checks, list)
        and len(checks) == 10
        and all(c.get("passes") is True for c in checks),
        "p7_boundary_scan.json: expected 10 passing checks",
    )


def _validate_provenance(project_root: Path, errors: list[str]) -> None:
    provenance = _load_json_object(
        project_root / DATA / "p7_provenance.json", "p7_provenance.json", errors
    )
    if provenance is None:
        return
    hashes = provenance.get("hashes")
    if not isinstance(hashes, dict):
        errors.append("p7_provenance.json: missing hashes")
        return
    for key, relative in (
        ("parameters", DATA / "p7_parameters.json"),
        ("analysis_script", P7 / "analysis/run_p7_analysis.py"),
    ):
        entry = hashes.get(key)
        path = project_root / relative
        _expect(
            errors,
            isinstance(entry, dict)
            and entry.get("sha256") == _sha256(path)
            and entry.get("path") == relative.as_posix(),
            f"p7_provenance.json: {key} hash not current",
        )
    for group in ("inputs", "outputs"):
        entries = hashes.get(group)
        _expect(
            errors,
            isinstance(entries, list) and bool(entries),
            f"p7_provenance.json: missing {group}",
        )
        if not isinstance(entries, list):
            continue
        for entry in entries:
            path = project_root / str(entry["path"])
            _expect(
                errors,
                path.is_file() and entry.get("sha256") == _sha256(path),
                f"p7_provenance.json: {group} hash not current for {entry.get('path')}",
            )


def _validate_regeneration(project_root: Path, errors: list[str]) -> None:
    generator_rel = P7 / "analysis/run_p7_analysis.py"
    generator = project_root / generator_rel
    if not generator.is_file():
        errors.append("cannot regenerate: P7 analysis generator is missing")
        return
    with tempfile.TemporaryDirectory(prefix="p7_validate_") as tmp:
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
        committed_root = project_root / P7
        generated_root = tmp_project / P7
        for relative in sorted(set(_tree_files(committed_root)) & set(_tree_files(generated_root))):
            if relative.suffix == ".pyc":
                continue
            if (committed_root / relative).read_bytes() != (generated_root / relative).read_bytes():
                errors.append(f"deterministic regeneration mismatch: {P7}/{relative.as_posix()}")


def validate(project_root: Path) -> list[str]:
    errors: list[str] = []
    _validate_docs(project_root, errors)
    params = _load_json_object(
        project_root / DATA / "p7_parameters.json", "p7_parameters.json", errors
    )
    results = _load_json_object(
        project_root / DATA / "p7_analysis_results.json", "p7_analysis_results.json", errors
    )
    if params is None:
        _validate_regeneration(project_root, errors)
        return errors
    _validate_parameters(params, errors)
    if results is None:
        _validate_regeneration(project_root, errors)
        return errors
    _expect(
        errors,
        results.get("phase") == "P7"
        and results.get("revision") == "P7-RevA"
        and results.get("overall") == OVERALL
        and results.get("claim_status") == CLAIM_STATUS
        and results.get("release_authority") == RELEASE_AUTHORITY,
        "p7_analysis_results.json: unexpected metadata",
    )
    _validate_margins(project_root, params, errors)
    _validate_protection(project_root, errors)
    _validate_modes(project_root, params, errors)
    _validate_takeover(project_root, errors)
    _validate_hil(project_root, errors)
    _validate_octave(project_root, errors)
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
    print("GNC and fly-by-wire validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
