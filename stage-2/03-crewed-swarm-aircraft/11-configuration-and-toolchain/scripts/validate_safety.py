#!/usr/bin/env python3
"""Validate the Project 03 P10 safety, security, compliance and release baseline."""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Sequence

PROJECT_ROOT = Path(__file__).resolve().parents[2]
P10 = Path("10-safety-and-security")
DATA = P10 / "data"
SAFETY = P10 / "safety"
COMPLIANCE = P10 / "compliance"
RELEASE = P10 / "release"
VERIFICATION = P10 / "verification"
RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"

REQUIRED_FILES: tuple[str, ...] = (
    f"{P10}/README.md",
    f"{P10}/analysis/run_p10_analysis.py",
    f"{DATA}/p10_parameters.json",
    f"{DATA}/p10_analysis_results.json",
    f"{DATA}/p10_provenance.json",
    f"{DATA}/p10_boundary_scan.json",
    f"{DATA}/p10_fmea.csv",
    f"{DATA}/p10_fta_summary.csv",
    f"{DATA}/p10_threat_model.csv",
    f"{DATA}/p10_compliance_roadmap.csv",
    f"{DATA}/p10_release_checklist.csv",
    f"{DATA}/p10_risk_escalation.csv",
    f"{DATA}/p10_traceability.csv",
    f"{SAFETY}/p10_safety_and_security_case.md",
    f"{COMPLIANCE}/p10_compliance_roadmap.md",
    f"{RELEASE}/p10_release_checklist.md",
    f"{RELEASE}/p10_release_manifest.json",
    f"{VERIFICATION}/p10_assurance_report.md",
)

REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    f"{P10}/README.md": (
        "## Honesty boundary",
        "## Scope boundary",
        "## Verified results",
        "## Reproduce",
        "## Limitations and external actions",
    ),
    f"{VERIFICATION}/p10_assurance_report.md": ("## Results", "## Honesty statement"),
}

REQUIRED_PHRASES: dict[str, tuple[str, ...]] = {
    f"{P10}/README.md": (
        "no certification",
        "no airworthiness",
        "single payload gate",
        "not_executed",
    ),
    f"{VERIFICATION}/p10_assurance_report.md": (
        "host-reference",
        "no certification",
        "no airworthiness",
    ),
    f"{SAFETY}/p10_safety_and_security_case.md": (
        "no_certification_or_airworthiness_claim",
        "residual risk",
    ),
    f"{COMPLIANCE}/p10_compliance_roadmap.md": ("0 certification or compliance claims",),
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


def _band(score: int, bands: dict[str, int]) -> str:
    for name in ("CRITICAL", "HIGH", "MEDIUM", "LOW"):
        if score >= int(bands[name]):
            return name
    return "LOW"


def _validate_docs(project_root: Path, errors: list[str]) -> None:
    for relative in REQUIRED_FILES:
        if not (project_root / relative).is_file():
            errors.append(f"missing required P10 file: {relative}")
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
    for path in sorted((project_root / P10).rglob("*.md")):
        relative = path.relative_to(project_root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        for token in BACKTICK_RE.findall(text):
            if FORBIDDEN_IDENTIFIER_RE.search(token):
                errors.append(f"{relative}: forbidden identifier token in `{token}`")


def _validate_parameters(params: dict[str, Any], errors: list[str]) -> None:
    _expect(
        errors,
        params.get("schema_version") == "1.0"
        and params.get("phase") == "P10"
        and params.get("revision") == "P10-RevA"
        and params.get("baseline_date") == "2026-12-20",
        "p10_parameters.json: unexpected schema, phase, revision or date",
    )
    _expect(
        errors,
        params.get("status") == "HOST_REFERENCE_ASSURANCE_ONLY_NOT_BENCH_CERTIFIED"
        and params.get("disposition") == "REFERENCE_BASELINE_COMPLETE_WITH_EXTERNAL_GAPS",
        "p10_parameters.json: unexpected status or disposition",
    )
    safety = params.get("safety")
    _expect(
        errors,
        isinstance(safety, dict) and len(safety) == 12 and all(v is True for v in safety.values()),
        "p10_parameters.json: expected 12 true safety flags",
    )
    scope = params.get("scope")
    _expect(
        errors,
        isinstance(scope, dict)
        and scope.get("release_authority") == RELEASE_AUTHORITY
        and scope.get("certification_claimed") is False
        and scope.get("airworthiness_claimed") is False
        and scope.get("operational_release_authorized") is False,
        "p10_parameters.json: scope honesty fields are wrong",
    )
    _expect(
        errors,
        isinstance(params.get("risk_bands"), dict)
        and set(params["risk_bands"]) == {"CRITICAL", "HIGH", "MEDIUM", "LOW"},
        "p10_parameters.json: risk bands are wrong",
    )


def _validate_fmea(project_root: Path, params: dict[str, Any], errors: list[str]) -> None:
    rows = _read_csv_rows(project_root / DATA / "p10_fmea.csv", "p10_fmea.csv", errors)
    if rows is None:
        return
    saf_ids = set(
        SAF_RE.findall(
            (project_root / "01-requirements/safety-requirements/safety_requirements.md").read_text(
                encoding="utf-8"
            )
        )
    )
    _expect(errors, len(rows) == 23, "p10_fmea.csv: expected 23 modes")
    _expect(
        errors,
        {row["saf_id"] for row in rows} == saf_ids,
        "FMEA does not cover each SAF exactly once",
    )
    bands = {str(k): int(v) for k, v in params["risk_bands"].items()}
    for row in rows:
        rpn = int(row["severity"]) * int(row["occurrence"]) * int(row["detection"])
        residual = (
            int(row["severity"]) * int(row["residual_occurrence"]) * int(row["residual_detection"])
        )
        _expect(errors, rpn == int(row["rpn"]), f"{row['fm_id']}: RPN mismatch")
        _expect(
            errors, residual == int(row["residual_rpn"]), f"{row['fm_id']}: residual RPN mismatch"
        )
        _expect(
            errors,
            row["initial_band"] == _band(rpn, bands),
            f"{row['fm_id']}: initial band mismatch",
        )
        _expect(
            errors,
            row["residual_band"] == _band(residual, bands),
            f"{row['fm_id']}: residual band mismatch",
        )
        escalation = _band(residual, bands) in {"HIGH", "CRITICAL"}
        _expect(
            errors,
            row["escalation_required"] == str(escalation),
            f"{row['fm_id']}: escalation flag mismatch",
        )


def _validate_fta(project_root: Path, params: dict[str, Any], errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p10_fta_summary.csv", "p10_fta_summary.csv", errors
    )
    if rows is None:
        return
    allocations = {str(k): float(v) for k, v in params["fta_allocations_per_hour"].items()}
    events = sorted(allocations)
    _expect(errors, len(events) == 13, "FTA: expected 13 basic events")
    _expect(errors, len(rows) == 9, "FTA: expected 9 cut-set rows")
    for tree_name, cut_sets in params["fta_trees"].items():
        tree_rows = [row for row in rows if row["tree"] == tree_name]
        _expect(
            errors,
            [row["cut_set"] for row in tree_rows] == [";".join(cut) for cut in cut_sets],
            f"{tree_name}: cut sets differ",
        )
        _expect(
            errors,
            all(row["minimal"] == "True" for row in tree_rows),
            f"{tree_name}: a cut set is not minimal",
        )
        probability = 0.0
        for combination in itertools.product([False, True], repeat=len(events)):
            assignment = dict(zip(events, combination))
            if any(all(assignment[event] for event in cut_set) for cut_set in cut_sets):
                weight = math.prod(
                    allocations[event] if assignment[event] else 1.0 - allocations[event]
                    for event in events
                )
                probability += weight
        results = _load_json_object(
            project_root / DATA / "p10_analysis_results.json", "p10_analysis_results.json", errors
        )
        if results and isinstance(results.get("fta"), dict):
            recorded = float(results["fta"]["top_probabilities"][tree_name])
            _expect(
                errors, abs(recorded - probability) < 1e-12, f"{tree_name}: probability mismatch"
            )
    _expect(
        errors,
        sum(1 for row in rows if int(row["order"]) == 1) == 0,
        "FTA: single-order cut set present",
    )


def _validate_threats(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p10_threat_model.csv", "p10_threat_model.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 18, "p10_threat_model.csv: expected 18 threats")
    categories: dict[str, int] = {}
    for row in rows:
        categories[row["stride_category"]] = categories.get(row["stride_category"], 0) + 1
        _expect(
            errors,
            int(row["initial_score"])
            == int(row["initial_likelihood"]) * int(row["initial_impact"]),
            f"{row['threat_id']}: initial score mismatch",
        )
        _expect(
            errors,
            int(row["residual_score"])
            == int(row["residual_likelihood"]) * int(row["residual_impact"]),
            f"{row['threat_id']}: residual score mismatch",
        )
        _expect(
            errors,
            row["external_validation_required"] == "True",
            f"{row['threat_id']}: external validation must be required",
        )
    _expect(
        errors,
        len(categories) == 6 and set(categories.values()) == {3},
        "STRIDE: expected 6 categories × 3",
    )
    _expect(
        errors,
        sum(1 for row in rows if row["residual_band"] == "HIGH") == 5,
        "STRIDE: expected 5 residual HIGH",
    )


def _validate_release(project_root: Path, errors: list[str]) -> None:
    compliance = _read_csv_rows(
        project_root / DATA / "p10_compliance_roadmap.csv", "p10_compliance_roadmap.csv", errors
    )
    checklist = _read_csv_rows(
        project_root / DATA / "p10_release_checklist.csv", "p10_release_checklist.csv", errors
    )
    if compliance is None or checklist is None:
        return
    _expect(errors, len(compliance) == 20, "compliance: expected 20 items")
    _expect(
        errors,
        all(row["certification_or_compliance_claim"] == "False" for row in compliance),
        "compliance: a claim flag is not false",
    )
    _expect(
        errors,
        all(row["execution_status"] == "NOT_EXECUTED" for row in compliance),
        "compliance: an item is marked executed",
    )
    _expect(errors, len(checklist) == 12, "release checklist: expected 12 items")
    allowed = {
        "PASS_HOST_REFERENCE",
        "PASS_WITH_LIMITATION",
        "EXTERNAL_ACTION_REQUIRED",
        "BLOCKED_NOT_EXECUTED",
    }
    _expect(
        errors,
        all(row["status"] in allowed for row in checklist),
        "release checklist: invalid status",
    )
    _expect(
        errors,
        sum(1 for row in checklist if row["blocking_for_operational_release"] == "True") == 7,
        "release checklist: expected 7 blocking items",
    )
    manifest = _load_json_object(
        project_root / RELEASE / "p10_release_manifest.json", "p10_release_manifest.json", errors
    )
    if manifest:
        flags = manifest.get("flags", {})
        for key in (
            "operational_release_authorized",
            "release_approved",
            "certification_claimed",
            "airworthiness_claimed",
            "compliance_claimed",
        ):
            _expect(errors, flags.get(key) is False, f"manifest: {key} must be false")


def _validate_escalations_and_trace(project_root: Path, errors: list[str]) -> None:
    fmea = _read_csv_rows(project_root / DATA / "p10_fmea.csv", "p10_fmea.csv", errors) or []
    threats = (
        _read_csv_rows(project_root / DATA / "p10_threat_model.csv", "p10_threat_model.csv", errors)
        or []
    )
    escalations = _read_csv_rows(
        project_root / DATA / "p10_risk_escalation.csv", "p10_risk_escalation.csv", errors
    )
    if escalations is None:
        return
    expected = sum(1 for row in fmea if row["residual_band"] in {"HIGH", "CRITICAL"}) + sum(
        1 for row in threats if row["residual_band"] == "HIGH"
    )
    _expect(
        errors,
        len(escalations) == expected,
        f"escalations: expected {expected}, found {len(escalations)}",
    )
    _expect(
        errors,
        all(
            row["disposition"] == "ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED"
            for row in escalations
        ),
        "escalations: disposition must stay escalated/not closed",
    )
    traces = _read_csv_rows(
        project_root / DATA / "p10_traceability.csv", "p10_traceability.csv", errors
    )
    if traces is not None:
        _expect(errors, len(traces) == 10, "traceability: expected 10 rows")
        for row in traces:
            _expect(
                errors,
                (project_root / row["source_path"]).is_file(),
                f"missing source {row['source_path']}",
            )


def _validate_boundary_and_provenance(project_root: Path, errors: list[str]) -> None:
    boundary = _load_json_object(
        project_root / DATA / "p10_boundary_scan.json", "p10_boundary_scan.json", errors
    )
    if boundary is not None:
        _expect(errors, boundary.get("passes") is True, "p10_boundary_scan.json: did not pass")
        _expect(
            errors,
            boundary.get("forbidden_identifier_hits") == 0,
            "p10_boundary_scan.json: forbidden hits",
        )
        _expect(
            errors,
            boundary.get("payload_gate_machines") == 1,
            "p10_boundary_scan.json: payload gate machines",
        )
        _expect(
            errors,
            boundary.get("bench_or_field_evidence") == "NONE",
            "p10_boundary_scan.json: bench/field evidence",
        )
        checks = boundary.get("checks")
        _expect(
            errors,
            isinstance(checks, list)
            and len(checks) == 8
            and all(c.get("passes") is True for c in checks),
            "p10_boundary_scan.json: expected 8 passing checks",
        )
    provenance = _load_json_object(
        project_root / DATA / "p10_provenance.json", "p10_provenance.json", errors
    )
    if provenance is None:
        return
    hashes = provenance.get("hashes")
    if not isinstance(hashes, dict):
        errors.append("p10_provenance.json: missing hashes")
        return
    for key, relative in (
        ("parameters", DATA / "p10_parameters.json"),
        ("analysis_script", P10 / "analysis/run_p10_analysis.py"),
    ):
        entry = hashes.get(key)
        path = project_root / relative
        _expect(
            errors,
            isinstance(entry, dict)
            and entry.get("sha256") == _sha256(path)
            and entry.get("path") == relative.as_posix(),
            f"p10_provenance.json: {key} hash not current",
        )
    for group in ("inputs", "outputs"):
        entries = hashes.get(group)
        _expect(
            errors,
            isinstance(entries, list) and bool(entries),
            f"p10_provenance.json: missing {group}",
        )
        if not isinstance(entries, list):
            continue
        for entry in entries:
            path = project_root / str(entry["path"])
            _expect(
                errors,
                path.is_file() and entry.get("sha256") == _sha256(path),
                f"p10_provenance.json: {group} hash not current for {entry.get('path')}",
            )


def _validate_regeneration(project_root: Path, errors: list[str]) -> None:
    generator_rel = P10 / "analysis/run_p10_analysis.py"
    generator = project_root / generator_rel
    if not generator.is_file():
        errors.append("cannot regenerate: P10 analysis generator is missing")
        return
    with tempfile.TemporaryDirectory(prefix="p10_validate_") as tmp:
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
        committed_root = project_root / P10
        generated_root = tmp_project / P10
        for relative in sorted(set(_tree_files(committed_root)) & set(_tree_files(generated_root))):
            if relative.suffix == ".pyc":
                continue
            if (committed_root / relative).read_bytes() != (generated_root / relative).read_bytes():
                errors.append(f"deterministic regeneration mismatch: {P10}/{relative.as_posix()}")


def validate(project_root: Path) -> list[str]:
    errors: list[str] = []
    _validate_docs(project_root, errors)
    params = _load_json_object(
        project_root / DATA / "p10_parameters.json", "p10_parameters.json", errors
    )
    results = _load_json_object(
        project_root / DATA / "p10_analysis_results.json", "p10_analysis_results.json", errors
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
        results.get("phase") == "P10"
        and results.get("revision") == "P10-RevA"
        and results.get("overall") == OVERALL
        and results.get("claim_status") == CLAIM_STATUS
        and results.get("release_authority") == RELEASE_AUTHORITY,
        "p10_analysis_results.json: unexpected metadata",
    )
    _validate_fmea(project_root, params, errors)
    _validate_fta(project_root, params, errors)
    _validate_threats(project_root, errors)
    _validate_release(project_root, errors)
    _validate_escalations_and_trace(project_root, errors)
    _validate_boundary_and_provenance(project_root, errors)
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
    print("Safety, security and compliance validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
