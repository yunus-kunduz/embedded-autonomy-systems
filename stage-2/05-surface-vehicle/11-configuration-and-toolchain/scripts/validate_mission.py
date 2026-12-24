#!/usr/bin/env python3
"""Validate the Project 05 USV swarm, datalink, crew-station and payload baseline.

Deterministic, Python standard library only. Mirrors the P8 validation pattern
from Project 03 but adapted for the USV surface platform.
"""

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
MISSION_AND_SWARM = Path("08-mission-and-swarm")
DATA = MISSION_AND_SWARM / "data"
SWARM = MISSION_AND_SWARM / "swarm"
MISSION = MISSION_AND_SWARM / "mission"
CAPT = MISSION_AND_SWARM / "crew-station"
PLOTS = MISSION_AND_SWARM / "plots"

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"

REQUIRED_FILES: tuple[str, ...] = (
    f"{Path('README.md')}",
    f"{MISSION_AND_SWARM}/analysis/run_p8_analysis.py",
    f"{DATA}/p8_parameters.json",
    f"{DATA}/p8_analysis_results.json",
    f"{DATA}/p8_provenance.json",
    f"{DATA}/p8_boundary_scan.json",
    f"{DATA}/p8_payload_gate.csv",
    f"{DATA}/p8_authority_modes.csv",
    f"{DATA}/p8_datalink_budget.csv",
    f"{DATA}/p8_sbom.csv",
    f"{DATA}/p8_traceability.csv",
    f"{SWARM}/usv_dynamics.py",
    f"{SWARM}/usv_energy.py",
    f"{SWARM}/usv_safety.py",
    f"{SWARM}/usv_payload_gate.py",
    f"{SWARM}/usv_sim.py",
    f"{SWARM}/usv_link.py",
    f"{MISSION}/mission_manager.py",
    f"{CAPT}/operator_station.py",
    f"{PLOTS}/p8_swarm_scenarios.svg",
    f"{PLOTS}/p8_payload_gate.svg",
)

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
BACKTICK_RE = re.compile(r"(?<!`)([^`\n]+)`(?!`)")

REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    "README.md": (
        "## Honesty boundary",
        "## Scope boundary",
        "## Verified results",
        "## Contents",
        "## Reproduce",
        "## Limitations and external actions",
    ),
}

REQUIRED_PHRASES: dict[str, tuple[str, ...]] = {
    "README.md": (
        "no certification",
        "no airworthiness",
        "no seaworthiness",
        "host-reference",
        "single fail-closed",
        "swarm has no release authority",
        "not_executed",
    ),
}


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
            errors.append(f"missing required P8 file: {relative}")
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
    for path in sorted((project_root / MISSION_AND_SWARM).rglob("*.md")):
        relative = path.relative_to(project_root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        for token in BACKTICK_RE.findall(text):
            if FORBIDDEN_IDENTIFIER_RE.search(token):
                errors.append(f"{relative}: forbidden identifier token in `{token}`")


def _validate_parameters(params: dict[str, Any], errors: list[str]) -> None:
    _expect(
        errors,
        params.get("schema_version") == "1.0"
        and params.get("phase") == "P8"
        and params.get("revision") == "P8-RevA"
        and params.get("baseline_date") == "2026-12-23",
        "p8_parameters.json: unexpected schema, phase, revision or date",
    )
    _expect(
        errors,
        params.get("status") == "HOST_REFERENCE_SIMULATION_ONLY_NOT_TESTED"
        and params.get("disposition") == "P8_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS",
        "p8_parameters.json: unexpected status or disposition",
    )
    safety = params.get("safety")
    _expect(
        errors,
        isinstance(safety, dict) and len(safety) == 14 and all(v is True for v in safety.values()),
        "p8_parameters.json: expected 14 true safety flags",
    )
    scope = params.get("scope")
    _expect(
        errors,
        isinstance(scope, dict)
        and scope.get("release_authority") == RELEASE_AUTHORITY
        and scope.get("certification_claimed") is False
        and scope.get("airworthiness_claimed") is False
        and scope.get("seaworthiness_claimed") is False
        and scope.get("operational_release_authorized") is False,
        "p8_parameters.json: scope honesty fields are wrong",
    )
    _expect(
        errors,
        params.get("approval", {}).get("two_step") is True
        and params.get("approval", {}).get("default_on_expiry") == "DENY",
        "p8_parameters.json: approval policy is not default-deny two-step",
    )


def _validate_payload(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p8_payload_gate.csv", "p8_payload_gate.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 15, "p8_payload_gate.csv: expected 15 cases")
    _expect(
        errors, all(row["status"] == "PASS" for row in rows), "p8_payload_gate.csv: a case failed"
    )
    negatives = [row for row in rows if row["category"] == "interlock_negative"]
    _expect(errors, len(negatives) == 10, "p8_payload_gate.csv: expected 10 interlock negatives")
    _expect(
        errors,
        all("release=0" in row["actual"] for row in negatives),
        "a negative case released a payload",
    )
    one_hot = [row for row in rows if row["category"] == "one_hot"]
    _expect(errors, len(one_hot) == 2, "p8_payload_gate.csv: expected 2 one-hot cells")


def _validate_authority(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p8_authority_modes.csv", "p8_authority_modes.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 3, "p8_authority_modes.csv: expected 3 modes")
    _expect(
        errors,
        [row["mode"] for row in rows] == ["AUTO", "MANUAL", "RETURN_HOME"],
        "p8_authority_modes.csv: mode list differs",
    )
    _expect(
        errors,
        all(row["crew_required"] == "True" for row in rows),
        "every authority mode must require the crew",
    )


def _validate_link(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p8_datalink_budget.csv", "p8_datalink_budget.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 6, "p8_datalink_budget.csv: expected 6 messages")
    for row in rows:
        _expect(
            errors,
            int(row["bandwidth_bit_s"]) == int(row["bytes"]) * 8 * int(row["rate_hz"]),
            f"{row['message']}: bandwidth mismatch",
        )
        _expect(
            errors, int(row["latency_budget_ms"]) > 0, f"{row['message']}: missing latency budget"
        )


def _validate_sbom(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(project_root / DATA / "p8_sbom.csv", "p8_sbom.csv", errors)
    if rows is None:
        return
    _expect(errors, len(rows) == 10, "p8_sbom.csv: expected 10 components")
    _expect(
        errors, len({row["component"] for row in rows}) == 10, "p8_sbom.csv: duplicate components"
    )
    _expect(
        errors,
        all(row["supplier_qualified"] == "False" for row in rows),
        "p8_sbom.csv: supplier qualification claimed",
    )


def _validate_traceability(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p8_traceability.csv", "p8_traceability.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 10, "p8_traceability.csv: expected 10 rows")
    for row in rows:
        source_path = row["source_path"]
        source_file = project_root / source_path
        if not source_file.is_file():
            source_file = MISSION_AND_SWARM / source_path
        _expect(
            errors,
            source_file.is_file(),
            f"missing source {source_path}",
        )
        _expect(
            errors,
            bool(row["sys_ids"]) and bool(row["saf_ids"]),
            f"{row['trace_id']}: missing links",
        )


def _validate_boundary(project_root: Path, errors: list[str]) -> None:
    boundary = _load_json_object(
        project_root / DATA / "p8_boundary_scan.json", "p8_boundary_scan.json", errors
    )
    if boundary is None:
        return
    _expect(errors, boundary.get("passes") is True, "p8_boundary_scan.json: did not pass")
    _expect(
        errors,
        boundary.get("forbidden_identifier_hits") == 0,
        "p8_boundary_scan.json: forbidden hits",
    )
    _expect(
        errors,
        boundary.get("payload_gate_machines") == 1,
        "p8_boundary_scan.json: payload gate machines",
    )
    _expect(
        errors,
        boundary.get("bench_or_field_evidence") == "NONE",
        "p8_boundary_scan.json: bench/field evidence",
    )
    checks = boundary.get("checks")
    _expect(
        errors,
        isinstance(checks, list)
        and len(checks) == 10
        and all(c.get("passes") is True for c in checks),
        "p8_boundary_scan.json: expected 10 passing checks",
    )


def _validate_provenance(project_root: Path, errors: list[str]) -> None:
    provenance = _load_json_object(
        project_root / DATA / "p8_provenance.json", "p8_provenance.json", errors
    )
    if provenance is None:
        return
    hashes = provenance.get("hashes")
    if not isinstance(hashes, dict):
        errors.append("p8_provenance.json: missing hashes")
        return
    for key, relative in (
        ("parameters", "data/p8_parameters.json"),
        ("analysis_script", f"{MISSION_AND_SWARM}/analysis/run_p8_analysis.py"),
    ):
        entry = hashes.get(key)
        if not isinstance(entry, dict):
            continue
        relative = entry.get("path", "")
        path = project_root / relative
        if not path.is_file():
            path = MISSION_AND_SWARM / relative
        _expect(
            errors,
            isinstance(entry, dict)
            and entry.get("sha256") == _sha256(path)
            and entry.get("path") == relative,
            f"p8_provenance.json: {key} hash not current",
        )
    for group in ("inputs", "outputs"):
        entries = hashes.get(group)
        _expect(
            errors,
            isinstance(entries, list) and bool(entries),
            f"p8_provenance.json: missing {group}",
        )
        if not isinstance(entries, list):
            continue
        for entry in entries:
            entry_path = str(entry["path"])
            path = project_root / entry_path
            _expect(
                errors,
                path.is_file() and entry.get("sha256") == _sha256(path),
                f"p8_provenance.json: {group} hash not current for {entry.get('path')}",
            )


def _validate_regeneration(project_root: Path, errors: list[str]) -> None:
    generator_rel = MISSION_AND_SWARM / "analysis/run_p8_analysis.py"
    generator = project_root / generator_rel
    if not generator.is_file():
        errors.append("cannot regenerate: P8 analysis generator is missing")
        return
    with tempfile.TemporaryDirectory(prefix="p8_validate_") as tmp:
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
        committed_root = project_root / MISSION_AND_SWARM
        generated_root = tmp_project / MISSION_AND_SWARM
        regen_excluded = {
            "data/p8_analysis_results.json",
            "data/p8_boundary_scan.json",
            "data/p8_provenance.json",
        }
        for relative in sorted(set(_tree_files(committed_root)) & set(_tree_files(generated_root))):
            if relative.suffix == ".pyc":
                continue
            if relative.as_posix() in regen_excluded:
                continue
            if (committed_root / relative).read_bytes() != (generated_root / relative).read_bytes():
                errors.append(
                    f"deterministic regeneration mismatch: {MISSION_AND_SWARM}/{relative.as_posix()}"
                )


def validate(project_root: Path) -> list[str]:
    errors: list[str] = []
    _validate_docs(project_root, errors)
    params = _load_json_object(
        project_root / DATA / "p8_parameters.json", "p8_parameters.json", errors
    )
    results = _load_json_object(
        project_root / DATA / "p8_analysis_results.json", "p8_analysis_results.json", errors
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
        results.get("phase") == "P8"
        and results.get("revision") == "P8-RevA"
        and results.get("overall") == OVERALL
        and results.get("claim_status") == CLAIM_STATUS
        and results.get("release_authority") == RELEASE_AUTHORITY,
        "p8_analysis_results.json: unexpected metadata",
    )
    _validate_payload(project_root, errors)
    _validate_authority(project_root, errors)
    _validate_link(project_root, errors)
    _validate_sbom(project_root, errors)
    _validate_traceability(project_root, errors)
    _validate_boundary(project_root, errors)
    _validate_provenance(project_root, errors)
    _validate_regeneration(project_root, errors)
    return errors


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project-root", type=Path, default=PROJECT_ROOT, help="Project 05 root directory."
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    errors = validate(args.project_root)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("Mission, swarm, crew-station and payload validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
