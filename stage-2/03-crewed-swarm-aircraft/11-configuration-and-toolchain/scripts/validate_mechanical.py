#!/usr/bin/env python3
"""Validate the Project 03 P3 aerodynamics, structures, mass and manufacturing baseline."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any, Sequence

PROJECT_ROOT = Path(__file__).resolve().parents[2]
P3 = Path("03-flight-dynamics-and-aerodynamics")
DATA = P3 / "data"
PLOTS = P3 / "plots"
MANUFACTURING = P3 / "manufacturing"
EXPORTS = P3 / "exports"
PERFORMANCE = P3 / "performance"
STRUCTURAL = P3 / "structural"
MASS = P3 / "mass"

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"
SUMMARY_LINE = (
    "P3 analysis: performance_points=8 load_cases=8 structural=8 mass_items=25 "
    "bom=40 tolerance=5 traceability=16 stl_parts=8 boundary=10/10 "
    "overall=PASS_HOST_REFERENCE"
)
EXPECTED_COUNTS = {
    "performance_points": 8,
    "load_cases": 8,
    "structural_cases": 8,
    "mass_items": 25,
    "bom_rows": 40,
    "tolerance_stacks": 5,
    "traceability_rows": 16,
    "stl_parts": 8,
}

REQUIRED_FILES: tuple[str, ...] = (
    f"{P3}/README.md",
    f"{P3}/analysis/run_p3_analysis.py",
    f"{P3}/cad/generate_stls.py",
    f"{DATA}/p3_parameters.json",
    f"{DATA}/design_parameters.json",
    f"{DATA}/p3_analysis_results.json",
    f"{DATA}/p3_provenance.json",
    f"{DATA}/p3_boundary_scan.json",
    f"{DATA}/p3_atmosphere.csv",
    f"{DATA}/p3_performance.csv",
    f"{DATA}/p3_load_cases.csv",
    f"{DATA}/p3_structural_margins.csv",
    f"{DATA}/p3_mass_cg.csv",
    f"{DATA}/p3_bom.csv",
    f"{DATA}/p3_tolerance_stack.csv",
    f"{DATA}/p3_traceability.csv",
    f"{EXPORTS}/stl_manifest.json",
    f"{MANUFACTURING}/metal_parts_specification.md",
    f"{MANUFACTURING}/print_profiles.csv",
    f"{MANUFACTURING}/dfm_dfa_review.md",
    f"{PERFORMANCE}/performance_report.md",
    f"{STRUCTURAL}/structural_analysis_report.md",
    f"{MASS}/mass_cg_report.md",
    f"{P3}/cdr_input/p3_cdr_checklist.md",
    f"{PLOTS}/p3_drag_polar.svg",
    f"{PLOTS}/p3_vn_diagram.svg",
    f"{PLOTS}/p3_mass_breakdown.svg",
)

REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    f"{P3}/README.md": (
        "## Honesty boundary",
        "## Scope boundary",
        "## Verified results",
        "## Contents",
        "## Reproduce",
        "## Limitations and external actions",
    ),
    f"{PERFORMANCE}/performance_report.md": (
        "## Summary",
        "## Mach sweep at cruise altitude",
        "## Findings",
        "## Limitations",
    ),
    f"{STRUCTURAL}/structural_analysis_report.md": (
        "## Method",
        "## Summary",
        "## Load cases and margins",
        "## Open actions",
        "## Limitations",
    ),
    f"{MASS}/mass_cg_report.md": (
        "## Summary",
        "## Item table",
        "## Limitations",
    ),
}

REQUIRED_PHRASES: dict[str, tuple[str, ...]] = {
    f"{P3}/README.md": (
        "not released for production",
        "no certification",
        "no airworthiness",
        "single payload gate",
        "no weapon",
        "host analytical",
        "oa-06",
        "oa-08",
    ),
    f"{PERFORMANCE}/performance_report.md": (
        "no wind tunnel",
        "no certification",
        "supercruise",
        "open actions",
    ),
    f"{STRUCTURAL}/structural_analysis_report.md": (
        "no fea solver",
        "no certification",
        "payload rail",
        "open actions",
    ),
    f"{MASS}/mass_cg_report.md": (
        "no hardware weighing",
        "iyy",
        "cg",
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


def _read_csv_rows(
    path: Path, label: str, errors: list[str]
) -> list[dict[str, str]] | None:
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


def _split(value: str) -> list[str]:
    return [token.strip() for token in value.split(";") if token.strip()]


# ---------------------------------------------------------------------------
# Documents and parameters
# ---------------------------------------------------------------------------


def _validate_docs(project_root: Path, errors: list[str]) -> None:
    for relative in REQUIRED_FILES:
        if not (project_root / relative).is_file():
            errors.append(f"missing required P3 file: {relative}")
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
    for path in sorted((project_root / P3).rglob("*.md")):
        relative = path.relative_to(project_root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        for token in BACKTICK_RE.findall(text):
            if FORBIDDEN_IDENTIFIER_RE.search(token):
                errors.append(f"{relative}: forbidden identifier token in `{token}`")


def _validate_parameters(params: dict[str, Any], errors: list[str]) -> None:
    _expect(
        errors,
        params.get("schema_version") == "1.0"
        and params.get("phase") == "P3"
        and params.get("revision") == "P3-RevA"
        and params.get("baseline_date") == "2026-12-20",
        "p3_parameters.json: unexpected schema, phase, revision or date",
    )
    _expect(
        errors,
        params.get("status") == "HOST_REFERENCE_ANALYSIS_ONLY_NOT_TESTED"
        and params.get("disposition") == "P3_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS",
        "p3_parameters.json: unexpected status or disposition",
    )
    scope = params.get("scope")
    if not isinstance(scope, dict):
        errors.append("p3_parameters.json: missing scope")
    else:
        _expect(
            errors,
            scope.get("release_authority") == RELEASE_AUTHORITY
            and scope.get("certification_claimed") is False
            and scope.get("airworthiness_claimed") is False
            and scope.get("operational_release_authorized") is False
            and scope.get("physical_execution") == "NOT_EXECUTED"
            and scope.get("bench_or_field_evidence") == "NONE",
            "p3_parameters.json: scope honesty fields are wrong",
        )
    safety = params.get("safety")
    _expect(
        errors,
        isinstance(safety, dict)
        and len(safety) == 14
        and all(value is True for value in safety.values()),
        "p3_parameters.json: expected 14 true safety flags",
    )
    _expect(
        errors,
        params.get("summary_line") == SUMMARY_LINE,
        "p3_parameters.json: summary line mismatch",
    )
    _expect(
        errors,
        params.get("expected_counts") == EXPECTED_COUNTS,
        "p3_parameters.json: expected_counts differ from the P3 contract",
    )


def _validate_design_catalog(design: dict[str, Any], errors: list[str]) -> None:
    materials = design.get("materials")
    _expect(errors, isinstance(materials, dict), "design_parameters.json: missing materials")
    for group, count in (
        ("mass_items", 25),
        ("load_cases", 8),
        ("bom", 40),
        ("tolerance_stack", 5),
        ("traceability", 16),
    ):
        items = design.get(group)
        _expect(
            errors,
            isinstance(items, list) and len(items) == count,
            f"design_parameters.json: expected {count} {group}",
        )
    if isinstance(design.get("bom"), list) and isinstance(materials, dict):
        for row in design["bom"]:
            _expect(
                errors,
                row.get("material") in materials,
                f"design_parameters.json: BOM material {row.get('material')} not declared",
            )


# ---------------------------------------------------------------------------
# Results and analysis
# ---------------------------------------------------------------------------


def _validate_results_meta(results: dict[str, Any], errors: list[str]) -> None:
    _expect(
        errors,
        results.get("phase") == "P3"
        and results.get("revision") == "P3-RevA"
        and results.get("overall") == OVERALL
        and results.get("claim_status") == CLAIM_STATUS
        and results.get("release_authority") == RELEASE_AUTHORITY,
        "p3_analysis_results.json: unexpected metadata",
    )
    summary = results.get("summary")
    if not isinstance(summary, dict):
        errors.append("p3_analysis_results.json: missing summary")
        return
    for key in (
        "operational_release_authorized",
        "airworthiness_claimed",
        "certification_claimed",
    ):
        _expect(
            errors,
            summary.get(key) is False,
            f"p3_analysis_results.json: {key} must be false",
        )
    _expect(
        errors,
        summary.get("physical_execution") == "NOT_EXECUTED"
        and summary.get("external_evidence") == "NONE"
        and summary.get("bench_or_field_evidence") == "NONE",
        "p3_analysis_results.json: honesty fields are wrong",
    )


def _validate_performance(project_root: Path, results: dict[str, Any], errors: list[str]) -> None:
    rows = _read_csv_rows(project_root / DATA / "p3_performance.csv", "p3_performance.csv", errors)
    if rows is None:
        return
    _expect(errors, len(rows) == 8, "p3_performance.csv: expected 8 Mach points")
    machs = [float(row["mach"]) for row in rows]
    _expect(errors, machs == sorted(machs), "p3_performance.csv: Mach values not ascending")
    for row in rows:
        _expect(
            errors,
            float(row["cl_required"]) > 0 and float(row["cd"]) > 0,
            "p3_performance.csv: non-positive CL or CD",
        )
        _expect(
            errors,
            abs(
                float(row["lift_to_drag"])
                - float(row["cl_required"]) / float(row["cd"])
            )
            < 0.02,
            "p3_performance.csv: L/D mismatch",
        )
        _expect(
            errors,
            row["sustained_level_flight"]
            == ("True" if float(row["thrust_available_n"]) >= float(row["drag_n"]) else "False"),
            "p3_performance.csv: sustained flag inconsistent",
        )
    summary = results.get("performance")
    if isinstance(summary, dict):
        _expect(
            errors,
            float(summary["takeoff_distance_m"]) < 1500.0
            and float(summary["landing_distance_m"]) < 1500.0,
            "performance: field-length target not met",
        )
        _expect(
            errors,
            summary["supercruise_achieved"] is False,
            "performance: supercruise must remain an open action at this baseline",
        )
        _expect(
            errors,
            summary["ceiling_target_met"] is False,
            "performance: 55,000 ft ceiling must remain an open action at this baseline",
        )
        _expect(
            errors,
            float(summary["supercruise_deficit_n"]) > 0,
            "performance: supercruise deficit must be positive (thrust shortfall)",
        )


def _validate_vn(project_root: Path, results: dict[str, Any], errors: list[str]) -> None:
    summary = results.get("vn")
    _expect(errors, isinstance(summary, dict), "p3_analysis_results.json: missing vn summary")
    if not isinstance(summary, dict):
        return
    _expect(errors, summary.get("points") == 8, "vn: expected 8 points")
    _expect(
        errors,
        summary.get("n_ultimate_positive") == 13.5
        and summary.get("n_ultimate_negative") == -4.5,
        "vn: ultimate load factors are wrong",
    )
    _expect(
        errors,
        float(summary["speed_corner_m_s"]) > float(summary["speed_stall_1g_m_s"]),
        "vn: corner speed must exceed stall speed",
    )


def _validate_derivatives(results: dict[str, Any], errors: list[str]) -> None:
    derivatives = results.get("derivatives")
    if not isinstance(derivatives, dict):
        errors.append("p3_analysis_results.json: missing derivatives")
        return
    _expect(
        errors,
        derivatives.get("within_limits") is True,
        "derivatives: CG cases outside limits",
    )
    _expect(
        errors,
        float(derivatives["static_margin_mission"]) > 0,
        "derivatives: mission static margin is not positive",
    )
    _expect(
        errors,
        derivatives.get("positive_margin_at_aft_limit") is False,
        "derivatives: aft-limit margin must remain an open action",
    )


def _validate_structures(project_root: Path, results: dict[str, Any], errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p3_structural_margins.csv", "p3_structural_margins.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 8, "p3_structural_margins.csv: expected 8 cases")
    failures = [row["case_id"] for row in rows if row["status"] != "PASS"]
    _expect(
        errors,
        failures == ["LC-05", "LC-06"],
        f"p3_structural_margins.csv: unexpected failure set {failures}",
    )
    for row in rows:
        sf = float(row["sf_ultimate"])
        allowable = float(row["allowable_mpa"])
        stress = float(row["stress_ultimate_mpa"])
        _expect(
            errors,
            abs(sf - allowable / stress) < 0.02 if stress else True,
            f"{row['case_id']}: SF does not equal allowable/stress",
        )
        margin = sf / float(row["required_sf"]) - 1.0
        _expect(
            errors,
            abs(float(row["margin"]) - margin) < 0.02,
            f"{row['case_id']}: margin mismatch",
        )
        _expect(
            errors,
            (row["status"] == "PASS") == (float(row["margin"]) >= 0.0),
            f"{row['case_id']}: status inconsistent with margin",
        )
    summary = results.get("structures")
    if isinstance(summary, dict):
        _expect(
            errors,
            summary.get("passed") == 6 and summary.get("failed") == 2,
            "structures: expected 6 pass / 2 fail",
        )


def _validate_mass(project_root: Path, results: dict[str, Any], errors: list[str]) -> None:
    rows = _read_csv_rows(project_root / DATA / "p3_mass_cg.csv", "p3_mass_cg.csv", errors)
    if rows is None:
        return
    _expect(errors, len(rows) == 25, "p3_mass_cg.csv: expected 25 items")
    total = sum(float(row["mass_kg"]) for row in rows)
    _expect(errors, abs(total - 26000.0) < 1e-6, "p3_mass_cg.csv: mass does not sum to MTOW")
    for row in rows:
        _expect(
            errors,
            abs(float(row["moment_kg_m"]) - float(row["mass_kg"]) * float(row["x_m"])) < 0.01,
            f"{row['item_id']}: moment mismatch",
        )
    summary = results.get("mass")
    if isinstance(summary, dict):
        _expect(errors, summary.get("matches_mtow") is True, "mass: MTOW flag false")
        _expect(errors, summary.get("cg_within_limits") is True, "mass: CG outside limits")
        _expect(errors, float(summary["iyy_kg_m2"]) > 0, "mass: non-positive Iyy")


def _validate_tables(project_root: Path, design: dict[str, Any], errors: list[str]) -> None:
    tolerance = _read_csv_rows(
        project_root / DATA / "p3_tolerance_stack.csv", "p3_tolerance_stack.csv", errors
    )
    if tolerance is not None:
        _expect(errors, len(tolerance) == 5, "tolerance: expected 5 stacks")
        for row in tolerance:
            _expect(
                errors,
                float(row["worst_case_mm"]) <= float(row["limit_mm"])
                and row["status"] == "PASS",
                f"{row['stack_id']}: tolerance stack does not pass",
            )
    bom_rows = _read_csv_rows(project_root / DATA / "p3_bom.csv", "p3_bom.csv", errors)
    if bom_rows is not None:
        _expect(errors, len(bom_rows) == 40, "BOM: expected 40 rows")
        _expect(
            errors,
            len({row["part_id"] for row in bom_rows}) == 40,
            "BOM: duplicate part IDs",
        )
        total = sum(float(row["total_mass_kg"]) for row in bom_rows)
        _expect(errors, total > 0, "BOM: total mass is not positive")
    traces = _read_csv_rows(
        project_root / DATA / "p3_traceability.csv", "p3_traceability.csv", errors
    )
    if traces is not None:
        _expect(errors, len(traces) == 16, "traceability: expected 16 rows")
        for row in traces:
            _expect(
                errors,
                (project_root / row["source_path"]).is_file(),
                f"traceability: missing source path {row['source_path']}",
            )
            _expect(
                errors,
                bool(row["sys_ids"]) and bool(row["saf_ids"]),
                f"traceability: {row['trace_id']} has no SYS/SAF link",
            )
    _expect(
        errors,
        len(design.get("tolerance_stack", [])) == 5,
        "design_parameters.json: tolerance stack count changed",
    )


def _validate_stl(project_root: Path, results: dict[str, Any], errors: list[str]) -> None:
    manifest = _load_json_object(
        project_root / EXPORTS / "stl_manifest.json", "stl_manifest.json", errors
    )
    if manifest is None:
        return
    parts = manifest.get("parts")
    _expect(
        errors,
        isinstance(parts, list) and len(parts) == 8,
        "stl_manifest.json: expected 8 parts",
    )
    if not isinstance(parts, list):
        return
    summary = manifest.get("summary")
    _expect(errors, isinstance(summary, dict), "stl_manifest.json: missing summary")
    if isinstance(summary, dict):
        _expect(
            errors,
            summary.get("all_watertight") is True
            and summary.get("all_manifold") is True
            and summary.get("all_fit_build_volume") is True
            and summary.get("total_quantity_per_aircraft") == 70,
            "stl_manifest.json: summary is not clean",
        )
    for part in parts:
        stl_path = project_root / EXPORTS / str(part["stl_file"])
        _expect(errors, stl_path.is_file(), f"missing STL file {part['stl_file']}")
        if stl_path.is_file():
            _expect(
                errors,
                _sha256(stl_path) == part["stl_sha256"],
                f"{part['stl_file']}: SHA-256 mismatch",
            )
        _expect(
            errors,
            part.get("watertight") is True
            and part.get("manifold") is True
            and part.get("shell_count") == 1
            and part.get("outward_normals") is True,
            f"{part['part_id']}: invalid mesh",
        )


# ---------------------------------------------------------------------------
# Boundary and provenance
# ---------------------------------------------------------------------------


def _validate_boundary(project_root: Path, errors: list[str]) -> None:
    boundary = _load_json_object(
        project_root / DATA / "p3_boundary_scan.json",
        "p3_boundary_scan.json",
        errors,
    )
    if boundary is None:
        return
    if boundary.get("phase") != "P3":
        errors.append("p3_boundary_scan.json: wrong phase")
        return
    _expect(errors, boundary.get("passes") is True, "p3_boundary_scan.json: did not pass")
    _expect(
        errors,
        boundary.get("forbidden_identifier_hits") == 0,
        "p3_boundary_scan.json: forbidden identifier hits are not zero",
    )
    _expect(
        errors,
        boundary.get("payload_gate_machines") == 1,
        "p3_boundary_scan.json: expected exactly one payload gate state machine",
    )
    _expect(
        errors,
        boundary.get("bench_or_field_evidence") == "NONE"
        and boundary.get("physical_execution") == "NOT_EXECUTED",
        "p3_boundary_scan.json: honesty fields are wrong",
    )
    checks = boundary.get("checks")
    _expect(
        errors,
        isinstance(checks, list)
        and len(checks) == 10
        and all(check.get("passes") is True for check in checks),
        "p3_boundary_scan.json: expected 10 passing checks",
    )


def _validate_provenance(project_root: Path, errors: list[str]) -> None:
    provenance = _load_json_object(
        project_root / DATA / "p3_provenance.json", "p3_provenance.json", errors
    )
    if provenance is None:
        return
    hashes = provenance.get("hashes")
    if not isinstance(hashes, dict):
        errors.append("p3_provenance.json: missing hashes")
        return
    for key, relative in (
        ("parameters", DATA / "p3_parameters.json"),
        ("design_catalog", DATA / "design_parameters.json"),
        ("analysis_script", P3 / "analysis/run_p3_analysis.py"),
    ):
        entry = hashes.get(key)
        path = project_root / relative
        _expect(
            errors,
            isinstance(entry, dict)
            and entry.get("sha256") == _sha256(path)
            and entry.get("path") == relative.as_posix(),
            f"p3_provenance.json: {key} hash is not current",
        )
    for group in ("inputs", "outputs"):
        entries = hashes.get(group)
        _expect(
            errors,
            isinstance(entries, list) and bool(entries),
            f"p3_provenance.json: missing {group}",
        )
        if not isinstance(entries, list):
            continue
        for entry in entries:
            path = project_root / str(entry["path"])
            _expect(
                errors,
                path.is_file() and entry.get("sha256") == _sha256(path),
                f"p3_provenance.json: {group} hash is not current for {entry.get('path')}",
            )


# ---------------------------------------------------------------------------
# Deterministic regeneration
# ---------------------------------------------------------------------------


def _validate_regeneration(project_root: Path, errors: list[str]) -> None:
    generator_rel = P3 / "analysis/run_p3_analysis.py"
    generator = project_root / generator_rel
    if not generator.is_file():
        errors.append("cannot regenerate: P3 analysis generator is missing")
        return
    with tempfile.TemporaryDirectory(prefix="p3_validate_") as tmp:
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
                "deterministic regeneration failed: "
                + (detail[-1] if detail else "no output")
            )
            return
        if SUMMARY_LINE not in proc.stdout:
            errors.append("regeneration did not report the expected P3 summary line")
        committed_root = project_root / P3
        generated_root = tmp_project / P3
        committed_files = set(_tree_files(committed_root))
        generated_files = set(_tree_files(generated_root))
        for relative in sorted(committed_files & generated_files):
            if relative.suffix in {".pyc"}:
                continue
            if (committed_root / relative).read_bytes() != (
                generated_root / relative
            ).read_bytes():
                errors.append(
                    f"deterministic regeneration mismatch: {P3}/{relative.as_posix()}"
                )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def validate(project_root: Path) -> list[str]:
    errors: list[str] = []
    _validate_docs(project_root, errors)
    params = _load_json_object(project_root / DATA / "p3_parameters.json", "p3_parameters.json", errors)
    design = _load_json_object(
        project_root / DATA / "design_parameters.json", "design_parameters.json", errors
    )
    results = _load_json_object(
        project_root / DATA / "p3_analysis_results.json", "p3_analysis_results.json", errors
    )
    if params is None or design is None:
        _validate_regeneration(project_root, errors)
        return errors
    _validate_parameters(params, errors)
    _validate_design_catalog(design, errors)
    if results is None:
        _validate_regeneration(project_root, errors)
        return errors
    _validate_results_meta(results, errors)
    _validate_performance(project_root, results, errors)
    _validate_vn(project_root, results, errors)
    _validate_derivatives(results, errors)
    _validate_structures(project_root, results, errors)
    _validate_mass(project_root, results, errors)
    _validate_tables(project_root, design, errors)
    _validate_stl(project_root, results, errors)
    _validate_boundary(project_root, errors)
    _validate_provenance(project_root, errors)
    _validate_regeneration(project_root, errors)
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
    print("Mechanical, aerodynamic and manufacturing validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
