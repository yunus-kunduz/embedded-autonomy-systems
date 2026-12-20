#!/usr/bin/env python3
"""Validate the Project 03 P9 verification and validation baseline."""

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
P9 = Path("09-verification-and-validation")
DATA = P9 / "data"
SIMULATION = P9 / "simulation"
VERIFICATION = P9 / "verification"
PROCEDURES = P9 / "procedures"

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"

REQUIRED_FILES: tuple[str, ...] = (
    f"{P9}/README.md",
    f"{P9}/analysis/run_p9_analysis.py",
    f"{DATA}/p9_parameters.json",
    f"{DATA}/p9_analysis_results.json",
    f"{DATA}/p9_provenance.json",
    f"{DATA}/p9_boundary_scan.json",
    f"{DATA}/p9_mil_results.csv",
    f"{DATA}/p9_sil_results.csv",
    f"{DATA}/p9_digital_twin_results.csv",
    f"{DATA}/p9_monte_carlo_summary.csv",
    f"{DATA}/p9_monte_carlo_trials.csv",
    f"{DATA}/p9_requirement_coverage.csv",
    f"{DATA}/p9_test_cards.csv",
    f"{DATA}/p9_scenario_matrix.csv",
    f"{DATA}/p9_traceability.csv",
    f"{SIMULATION}/p9_simulation_report.md",
    f"{VERIFICATION}/p9_verification_report.md",
    f"{PROCEDURES}/p9_physical_test_procedures.md",
)

REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    f"{P9}/README.md": (
        "## Honesty boundary",
        "## Scope boundary",
        "## Verified results",
        "## Reproduce",
        "## Limitations and external actions",
    ),
    f"{VERIFICATION}/p9_verification_report.md": ("## Summary", "## Honesty statement"),
}

REQUIRED_PHRASES: dict[str, tuple[str, ...]] = {
    f"{P9}/README.md": (
        "not_executed",
        "no certification",
        "no airworthiness",
        "bench_or_field_evidence=none",
        "single fail-closed",
    ),
    f"{VERIFICATION}/p9_verification_report.md": (
        "host-reference",
        "not a reliability or safety proof",
        "no certification or airworthiness claim",
    ),
    f"{PROCEDURES}/p9_physical_test_procedures.md": ("not_executed", "abort criteria", "blank"),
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
SYS_RE = re.compile(r"^\|\s*(SYS-[A-Z]+-\d{3})\s*\|", re.MULTILINE)
SWR_RE = re.compile(r"^\|\s*(SWR-[A-Z]+-\d{3})\s*\|", re.MULTILINE)
SAF_RE = re.compile(r"^\|\s*(SAF-\d{3})\s*\|", re.MULTILINE)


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
            errors.append(f"missing required P9 file: {relative}")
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
    for path in sorted((project_root / P9).rglob("*.md")):
        relative = path.relative_to(project_root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        for token in BACKTICK_RE.findall(text):
            if FORBIDDEN_IDENTIFIER_RE.search(token):
                errors.append(f"{relative}: forbidden identifier token in `{token}`")


def _validate_parameters(params: dict[str, Any], errors: list[str]) -> None:
    _expect(
        errors,
        params.get("schema_version") == "1.0"
        and params.get("phase") == "P9"
        and params.get("revision") == "P9-RevA"
        and params.get("baseline_date") == "2026-12-20",
        "p9_parameters.json: unexpected schema, phase, revision or date",
    )
    _expect(
        errors,
        params.get("status") == "HOST_REFERENCE_ONLY_NOT_BENCH_VERIFIED"
        and params.get("disposition") == "P9_HOST_REFERENCE_BASELINE_COMPLETE_WITH_PHYSICAL_OPEN",
        "p9_parameters.json: unexpected status or disposition",
    )
    safety = params.get("safety")
    _expect(
        errors,
        isinstance(safety, dict) and len(safety) == 10 and all(v is True for v in safety.values()),
        "p9_parameters.json: expected 10 true safety flags",
    )
    scope = params.get("scope")
    _expect(
        errors,
        isinstance(scope, dict)
        and scope.get("release_authority") == RELEASE_AUTHORITY
        and scope.get("certification_claimed") is False
        and scope.get("airworthiness_claimed") is False
        and scope.get("operational_release_authorized") is False,
        "p9_parameters.json: scope honesty fields are wrong",
    )
    physical = params.get("physical_only_requirements")
    _expect(
        errors,
        isinstance(physical, list) and len(physical) == 22,
        "p9_parameters.json: expected 22 physical-only requirements",
    )


def _validate_mil(project_root: Path, params: dict[str, Any], errors: list[str]) -> int | None:
    rows = _read_csv_rows(project_root / DATA / "p9_mil_results.csv", "p9_mil_results.csv", errors)
    if rows is None:
        return None
    expected = sum(
        len(_read_csv_rows(project_root / source["path"], source["path"], errors) or [])
        for source in params["mil_sources"]
    )
    _expect(errors, len(rows) == expected == 48, f"MIL rows {len(rows)} != source rows {expected}")
    _expect(errors, len({row["mil_id"] for row in rows}) == len(rows), "MIL IDs are not unique")
    _expect(
        errors,
        all(row["executed"] == "True" for row in rows),
        "MIL rows must be marked executed on host",
    )
    _expect(
        errors,
        all(row["evidence_level"] == "HOST_REFERENCE_ONLY" for row in rows),
        "MIL rows must stay host-reference",
    )
    return len(rows)


def _validate_sil(project_root: Path, errors: list[str]) -> int | None:
    rows = _read_csv_rows(project_root / DATA / "p9_sil_results.csv", "p9_sil_results.csv", errors)
    if rows is None:
        return None
    _expect(errors, len(rows) == 8, "p9_sil_results.csv: expected 8 checks")
    _expect(errors, all(row["passes"] == "True" for row in rows), "a SIL check failed")
    return sum(1 for row in rows if row["passes"] == "True")


def _validate_dt(project_root: Path, params: dict[str, Any], errors: list[str]) -> int | None:
    rows = _read_csv_rows(
        project_root / DATA / "p9_digital_twin_results.csv", "p9_digital_twin_results.csv", errors
    )
    if rows is None:
        return None
    _expect(errors, len(rows) == 5, "p9_digital_twin_results.csv: expected 5 seeds")
    _expect(
        errors,
        [int(row["seed"]) for row in rows]
        == [int(seed) for seed in params["digital_twin"]["seeds"]],
        "digital-twin seeds differ",
    )
    for row in rows:
        _expect(
            errors,
            bool(row["status"].startswith("PASS")) == (row["policy_compliant"] == "True"),
            "digital twin status inconsistent with policy",
        )
    return len(rows)


def _validate_mc(project_root: Path, errors: list[str]) -> int | None:
    trials = _read_csv_rows(
        project_root / DATA / "p9_monte_carlo_trials.csv", "p9_monte_carlo_trials.csv", errors
    )
    summary = _read_csv_rows(
        project_root / DATA / "p9_monte_carlo_summary.csv", "p9_monte_carlo_summary.csv", errors
    )
    if trials is None or summary is None:
        return None
    _expect(errors, len(trials) == 1000, "Monte Carlo trials: expected 1000")
    _expect(errors, len(summary) == 5, "Monte Carlo summary: expected 5 categories")
    _expect(
        errors,
        sum(int(row["trials"]) for row in summary) == len(trials),
        "Monte Carlo category totals do not sum to trials",
    )
    complete = sum(1 for row in trials if row["mission_complete"] == "True")
    policy = sum(1 for row in trials if row["policy_compliant"] == "True")
    unsafe = sum(1 for row in trials if row["unsafe"] == "True")
    _expect(
        errors,
        complete == sum(int(row["mission_complete"]) for row in summary),
        "Monte Carlo mission totals mismatch",
    )
    _expect(
        errors,
        policy == sum(int(row["policy_compliant"]) for row in summary),
        "Monte Carlo policy totals mismatch",
    )
    _expect(
        errors,
        unsafe == sum(int(row["unsafe"]) for row in summary),
        "Monte Carlo unsafe totals mismatch",
    )
    _expect(errors, unsafe == 0, "Monte Carlo reported an unsafe trial")
    return len(trials)


def _validate_coverage_and_cards(project_root: Path, errors: list[str]) -> dict[str, int] | None:
    coverage = _read_csv_rows(
        project_root / DATA / "p9_requirement_coverage.csv", "p9_requirement_coverage.csv", errors
    )
    cards = _read_csv_rows(project_root / DATA / "p9_test_cards.csv", "p9_test_cards.csv", errors)
    if coverage is None or cards is None:
        return None
    all_reqs = set(
        SYS_RE.findall(
            (project_root / "01-requirements/system-requirements/system_requirements.md").read_text(
                encoding="utf-8"
            )
        )
    )
    all_reqs |= set(
        SWR_RE.findall(
            (
                project_root / "01-requirements/software-requirements/software_requirements.md"
            ).read_text(encoding="utf-8")
        )
    )
    all_reqs |= set(
        SAF_RE.findall(
            (project_root / "01-requirements/safety-requirements/safety_requirements.md").read_text(
                encoding="utf-8"
            )
        )
    )
    _expect(errors, len(all_reqs) == 92, "P1 requirement set is not 92")
    _expect(
        errors,
        {row["requirement_id"] for row in coverage} == all_reqs,
        "coverage does not include every P1 requirement exactly once",
    )
    _expect(errors, len(cards) == len(coverage), "card count differs from coverage")
    card_ids = {row["card_id"] for row in cards}
    _expect(errors, len(card_ids) == len(cards), "duplicate card IDs")
    _expect(
        errors,
        all(row["card_id"] in card_ids for row in coverage),
        "coverage references a missing card",
    )
    physical = [card for card in cards if card["category"] != "HOST_REFERENCE"]
    _expect(
        errors,
        all(card["status"] == "NOT_EXECUTED" for card in physical),
        "a physical card is marked executed",
    )
    _expect(
        errors,
        all(
            not card["executed_date"] and not card["facility"] and not card["operator"]
            for card in physical
        ),
        "physical cards must have blank execution records",
    )
    _expect(
        errors,
        all(
            card["pass_criteria"] and card["abort_criteria"] and int(card["steps_count"]) >= 3
            for card in cards
        ),
        "a card lacks pass/abort criteria or steps",
    )
    _expect(
        errors,
        all(row["verification_closure"] == "OPEN" for row in coverage),
        "coverage closure must be OPEN",
    )
    return {
        "coverage": len(coverage),
        "cards": len(cards),
        "physical": len(physical),
        "host": len(cards) - len(physical),
    }


def _validate_matrix(
    project_root: Path, coverage: dict[str, int] | None, errors: list[str]
) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p9_scenario_matrix.csv", "p9_scenario_matrix.csv", errors
    )
    if rows is None:
        return
    by_source: dict[str, int] = {}
    for row in rows:
        by_source[row["source"]] = by_source.get(row["source"], 0) + 1
    _expect(errors, by_source.get("MIL") == 48, "matrix MIL rows are not 48")
    _expect(errors, by_source.get("SIL") == 8, "matrix SIL rows are not 8")
    _expect(errors, by_source.get("DIGITAL_TWIN") == 5, "matrix digital-twin rows are not 5")
    _expect(errors, by_source.get("MONTE_CARLO") == 5, "matrix Monte Carlo rows are not 5")
    if coverage is not None:
        _expect(
            errors,
            by_source.get("PHYSICAL", 0) == coverage["physical"],
            "matrix physical rows differ from cards",
        )
    _expect(
        errors,
        all(row["executed"] in {"True", "False"} for row in rows),
        "matrix executed field is malformed",
    )


def _validate_traceability(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p9_traceability.csv", "p9_traceability.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 16, "p9_traceability.csv: expected 16 rows")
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
        project_root / DATA / "p9_boundary_scan.json", "p9_boundary_scan.json", errors
    )
    if boundary is None:
        return
    _expect(errors, boundary.get("passes") is True, "p9_boundary_scan.json: did not pass")
    _expect(
        errors,
        boundary.get("forbidden_identifier_hits") == 0,
        "p9_boundary_scan.json: forbidden hits",
    )
    _expect(
        errors,
        boundary.get("payload_gate_machines") == 1,
        "p9_boundary_scan.json: payload gate machines",
    )
    _expect(
        errors,
        boundary.get("bench_or_field_evidence") == "NONE",
        "p9_boundary_scan.json: bench/field evidence",
    )
    checks = boundary.get("checks")
    _expect(
        errors,
        isinstance(checks, list)
        and len(checks) == 8
        and all(c.get("passes") is True for c in checks),
        "p9_boundary_scan.json: expected 8 passing checks",
    )


def _validate_provenance(project_root: Path, errors: list[str]) -> None:
    provenance = _load_json_object(
        project_root / DATA / "p9_provenance.json", "p9_provenance.json", errors
    )
    if provenance is None:
        return
    hashes = provenance.get("hashes")
    if not isinstance(hashes, dict):
        errors.append("p9_provenance.json: missing hashes")
        return
    for key, relative in (
        ("parameters", DATA / "p9_parameters.json"),
        ("analysis_script", P9 / "analysis/run_p9_analysis.py"),
    ):
        entry = hashes.get(key)
        path = project_root / relative
        _expect(
            errors,
            isinstance(entry, dict)
            and entry.get("sha256") == _sha256(path)
            and entry.get("path") == relative.as_posix(),
            f"p9_provenance.json: {key} hash not current",
        )
    for group in ("inputs", "outputs"):
        entries = hashes.get(group)
        _expect(
            errors,
            isinstance(entries, list) and bool(entries),
            f"p9_provenance.json: missing {group}",
        )
        if not isinstance(entries, list):
            continue
        for entry in entries:
            path = project_root / str(entry["path"])
            _expect(
                errors,
                path.is_file() and entry.get("sha256") == _sha256(path),
                f"p9_provenance.json: {group} hash not current for {entry.get('path')}",
            )


def _validate_regeneration(project_root: Path, errors: list[str]) -> None:
    generator_rel = P9 / "analysis/run_p9_analysis.py"
    generator = project_root / generator_rel
    if not generator.is_file():
        errors.append("cannot regenerate: P9 analysis generator is missing")
        return
    with tempfile.TemporaryDirectory(prefix="p9_validate_") as tmp:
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
        committed_root = project_root / P9
        generated_root = tmp_project / P9
        for relative in sorted(set(_tree_files(committed_root)) & set(_tree_files(generated_root))):
            if relative.suffix == ".pyc":
                continue
            if (committed_root / relative).read_bytes() != (generated_root / relative).read_bytes():
                errors.append(f"deterministic regeneration mismatch: {P9}/{relative.as_posix()}")


def validate(project_root: Path) -> list[str]:
    errors: list[str] = []
    _validate_docs(project_root, errors)
    params = _load_json_object(
        project_root / DATA / "p9_parameters.json", "p9_parameters.json", errors
    )
    results = _load_json_object(
        project_root / DATA / "p9_analysis_results.json", "p9_analysis_results.json", errors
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
        results.get("phase") == "P9"
        and results.get("revision") == "P9-RevA"
        and results.get("overall") == OVERALL
        and results.get("claim_status") == CLAIM_STATUS
        and results.get("release_authority") == RELEASE_AUTHORITY,
        "p9_analysis_results.json: unexpected metadata",
    )
    _validate_mil(project_root, params, errors)
    _validate_sil(project_root, errors)
    _validate_dt(project_root, params, errors)
    _validate_mc(project_root, errors)
    coverage = _validate_coverage_and_cards(project_root, errors)
    _validate_matrix(project_root, coverage, errors)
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
    print("Verification and validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
