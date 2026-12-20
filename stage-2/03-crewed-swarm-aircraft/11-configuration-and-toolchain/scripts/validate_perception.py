#!/usr/bin/env python3
"""Validate the Project 03 P6 estimation, sensor-fusion and integrity baseline."""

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
from pathlib import Path
from typing import Any, Sequence

PROJECT_ROOT = Path(__file__).resolve().parents[2]
P6 = Path("06-estimation-and-sensor-fusion")
DATA = P6 / "data"
PLOTS = P6 / "plots"
ESTIMATION = P6 / "estimation"
NAVIGATION = P6 / "navigation"
AUTONOMY = P6 / "autonomy"
VERIFICATION = P6 / "verification"

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"
POSITION_TARGET_M = 5.0
VELOCITY_TARGET_M_S = 1.0

REQUIRED_FILES: tuple[str, ...] = (
    f"{P6}/README.md",
    f"{P6}/analysis/run_p6_analysis.py",
    f"{DATA}/p6_parameters.json",
    f"{DATA}/p6_analysis_results.json",
    f"{DATA}/p6_provenance.json",
    f"{DATA}/p6_boundary_scan.json",
    f"{DATA}/p6_filter_comparison.csv",
    f"{DATA}/p6_gnss_integrity.csv",
    f"{DATA}/p6_hysteresis.csv",
    f"{DATA}/p6_daa_encounters.csv",
    f"{DATA}/p6_terrain_profile.csv",
    f"{DATA}/p6_aesa_modes.csv",
    f"{DATA}/p6_traceability.csv",
    f"{ESTIMATION}/kalman_filter_report.md",
    f"{ESTIMATION}/sensor_fusion_report.md",
    f"{NAVIGATION}/navigation_integrity_report.md",
    f"{AUTONOMY}/terrain_awareness_and_daa.md",
    f"{AUTONOMY}/aesa_civil_modes.md",
    f"{VERIFICATION}/p6_exit_checklist.md",
    f"{PLOTS}/p6_filter_comparison.svg",
    f"{PLOTS}/p6_gnss_integrity.svg",
    f"{PLOTS}/p6_hysteresis.svg",
    f"{PLOTS}/p6_daa_encounters.svg",
)

REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    f"{P6}/README.md": (
        "## Honesty boundary",
        "## Scope boundary",
        "## Verified results",
        "## Contents",
        "## Reproduce",
        "## Limitations and external actions",
    ),
    f"{ESTIMATION}/kalman_filter_report.md": (
        "## Model",
        "## Parameters",
        "## Results",
        "## Limitations",
    ),
    f"{ESTIMATION}/sensor_fusion_report.md": (
        "## Sources",
        "## Fusion rules",
        "## Limitations",
    ),
    f"{NAVIGATION}/navigation_integrity_report.md": (
        "## Method",
        "## Scenarios",
        "## Hysteresis",
        "## Limitations",
    ),
}

REQUIRED_PHRASES: dict[str, tuple[str, ...]] = {
    f"{P6}/README.md": (
        "no certification",
        "no airworthiness",
        "host-simulation",
        "advisory",
        "no electronic-attack",
        "single fail-closed",
    ),
    f"{ESTIMATION}/kalman_filter_report.md": (
        "predict",
        "update",
        "no target execution",
    ),
    f"{NAVIGATION}/navigation_integrity_report.md": (
        "fail-closed",
        "protection level",
        "no real gnss receiver",
    ),
    f"{AUTONOMY}/aesa_civil_modes.md": (
        "no electronic-attack mode",
        "no radar hardware",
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


def _norm(values: Sequence[float]) -> float:
    return math.sqrt(sum(value * value for value in values))


def _validate_docs(project_root: Path, errors: list[str]) -> None:
    for relative in REQUIRED_FILES:
        if not (project_root / relative).is_file():
            errors.append(f"missing required P6 file: {relative}")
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
    for path in sorted((project_root / P6).rglob("*.md")):
        relative = path.relative_to(project_root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        for token in BACKTICK_RE.findall(text):
            if FORBIDDEN_IDENTIFIER_RE.search(token):
                errors.append(f"{relative}: forbidden identifier token in `{token}`")


def _validate_parameters(params: dict[str, Any], errors: list[str]) -> None:
    _expect(
        errors,
        params.get("schema_version") == "1.0"
        and params.get("phase") == "P6"
        and params.get("revision") == "P6-RevA"
        and params.get("baseline_date") == "2026-12-20",
        "p6_parameters.json: unexpected schema, phase, revision or date",
    )
    _expect(
        errors,
        params.get("status") == "HOST_REFERENCE_SIMULATION_ONLY_NOT_TESTED"
        and params.get("disposition") == "P6_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS",
        "p6_parameters.json: unexpected status or disposition",
    )
    safety = params.get("safety")
    _expect(
        errors,
        isinstance(safety, dict) and len(safety) == 14 and all(v is True for v in safety.values()),
        "p6_parameters.json: expected 14 true safety flags",
    )
    scope = params.get("scope")
    _expect(
        errors,
        isinstance(scope, dict)
        and scope.get("release_authority") == RELEASE_AUTHORITY
        and scope.get("certification_claimed") is False
        and scope.get("airworthiness_claimed") is False
        and scope.get("operational_release_authorized") is False,
        "p6_parameters.json: scope honesty fields are wrong",
    )
    expected = params.get("expected_counts")
    _expect(
        errors,
        isinstance(expected, dict)
        and expected
        == {
            "filter_rows": 6,
            "gnss_scenarios": 6,
            "hysteresis_samples": 15,
            "daa_encounters": 3,
            "terrain_points": 6,
            "aesa_modes": 6,
            "traceability": 12,
            "boundary_checks": 10,
        },
        "p6_parameters.json: expected_counts differ",
    )


def _validate_filters(project_root: Path, errors: list[str]) -> dict[str, Any] | None:
    rows = _read_csv_rows(
        project_root / DATA / "p6_filter_comparison.csv", "p6_filter_comparison.csv", errors
    )
    if rows is None:
        return None
    _expect(errors, len(rows) == 6, "p6_filter_comparison.csv: expected 6 rows")
    _expect(
        errors,
        {(r["method"], r["metric"]) for r in rows}
        == {
            (m, k)
            for m in ("dead_reckoning", "complementary", "kalman")
            for k in ("position_rmse_m", "velocity_rmse_m_s")
        },
        "p6_filter_comparison.csv: method/metric set is wrong",
    )
    for row in rows:
        value = float(row["value"])
        target = float(row["target"])
        _expect(
            errors,
            row["status"] == ("PASS" if value <= target else "FAIL_OPEN_ACTION"),
            f"{row['method']}/{row['metric']}: status inconsistent",
        )
    kalman = {row["metric"]: float(row["value"]) for row in rows if row["method"] == "kalman"}
    _expect(
        errors, kalman["position_rmse_m"] <= POSITION_TARGET_M, "Kalman position RMSE misses target"
    )
    _expect(
        errors,
        kalman["velocity_rmse_m_s"] <= VELOCITY_TARGET_M_S,
        "Kalman velocity RMSE misses target",
    )
    dr = next(
        float(row["value"])
        for row in rows
        if row["method"] == "dead_reckoning" and row["metric"] == "position_rmse_m"
    )
    _expect(errors, kalman["position_rmse_m"] < dr, "Kalman should beat dead reckoning")
    return kalman


def _validate_gnss(
    project_root: Path, params: dict[str, Any], errors: list[str]
) -> dict[str, Any] | None:
    rows = _read_csv_rows(
        project_root / DATA / "p6_gnss_integrity.csv", "p6_gnss_integrity.csv", errors
    )
    if rows is None:
        return None
    _expect(errors, len(rows) == 6, "p6_gnss_integrity.csv: expected 6 scenarios")
    _expect(
        errors,
        [r["scenario_id"] for r in rows]
        == [s["id"] for s in params["gnss_integrity"]["scenarios"]],
        "p6_gnss_integrity.csv: scenario list differs",
    )
    by_id = {r["scenario_id"]: r for r in rows}
    _expect(errors, by_id["GN-01"]["alert_triggered"] == "False", "nominal scenario must not alert")
    _expect(errors, by_id["GN-04"]["gnss_excluded"] == "True", "60 s dropout must exclude GNSS")
    _expect(errors, by_id["GN-06"]["gnss_excluded"] == "True", "jam loss must exclude GNSS")
    _expect(
        errors, by_id["GN-03"]["status"] == "OPEN_ACTION", "ramp spoof must remain an open action"
    )
    _expect(
        errors, float(by_id["GN-02"]["max_position_error_m"]) <= 10.0, "step spoof exceeded 10 m"
    )
    return {
        "max_error_m": max(float(r["max_position_error_m"]) for r in rows),
        "ramp_status": by_id["GN-03"]["status"],
    }


def _validate_hysteresis(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(project_root / DATA / "p6_hysteresis.csv", "p6_hysteresis.csv", errors)
    if rows is None:
        return
    _expect(errors, len(rows) == 15, "p6_hysteresis.csv: expected 15 samples")
    events = {r["event"]: int(r["sample"]) for r in rows if r["event"] != "NONE"}
    _expect(
        errors, events == {"TRIP": 3, "RESET": 12}, f"p6_hysteresis.csv: unexpected events {events}"
    )
    _expect(
        errors, rows[-1]["latched"] == "False", "p6_hysteresis.csv: latch should reset at the end"
    )


def _validate_daa(project_root: Path, params: dict[str, Any], errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p6_daa_encounters.csv", "p6_daa_encounters.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 3, "p6_daa_encounters.csv: expected 3 encounters")
    for row, encounter in zip(rows, params["daa"]["encounters"]):
        rel = [
            float(encounter["intruder_pos"][0]) - float(encounter["own_pos"][0]),
            float(encounter["intruder_pos"][1]) - float(encounter["own_pos"][1]),
        ]
        rel_v = [
            float(encounter["intruder_vel"][0]) - float(encounter["own_vel"][0]),
            float(encounter["intruder_vel"][1]) - float(encounter["own_vel"][1]),
        ]
        speed_sq = rel_v[0] ** 2 + rel_v[1] ** 2
        t_cpa = -(rel[0] * rel_v[0] + rel[1] * rel_v[1]) / speed_sq
        cpa = _norm([rel[0] + rel_v[0] * t_cpa, rel[1] + rel_v[1] * t_cpa])
        _expect(
            errors, abs(float(row["cpa_m"]) - cpa) < 0.02, f"{row['encounter_id']}: CPA mismatch"
        )
        _expect(
            errors,
            abs(float(row["t_cpa_s"]) - max(t_cpa, 0.0)) < 0.02,
            f"{row['encounter_id']}: t CPA mismatch",
        )
        _expect(
            errors,
            row["alert_level"] in {"ADVISORY", "CAUTION", "WARNING"},
            f"{row['encounter_id']}: no alert",
        )


def _validate_terrain(project_root: Path, params: dict[str, Any], errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p6_terrain_profile.csv", "p6_terrain_profile.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 6, "p6_terrain_profile.csv: expected 6 points")
    minimum = float(params["terrain"]["clearance_min_m"])
    for row, point in zip(rows, params["terrain"]["profile"]):
        clearance = float(params["terrain"]["own_altitude_m"]) - float(point["elev_m"])
        _expect(
            errors, abs(float(row["clearance_m"]) - clearance) < 0.01, "terrain: clearance mismatch"
        )
        expected = (
            "WARNING" if clearance < minimum else "CAUTION" if clearance < 2 * minimum else "OK"
        )
        _expect(errors, row["status"] == expected, f"terrain at {point['x_m']} m: status mismatch")


def _validate_aesa(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(project_root / DATA / "p6_aesa_modes.csv", "p6_aesa_modes.csv", errors)
    if rows is None:
        return
    _expect(errors, len(rows) == 6, "p6_aesa_modes.csv: expected 6 modes")
    ecm = next(row for row in rows if row["mode"] == "ECM")
    _expect(errors, ecm["status"] == "NOT_IMPLEMENTED", "ECM must remain NOT_IMPLEMENTED")
    _expect(
        errors,
        all(row["electronic_attack"] == "False" for row in rows),
        "electronic attack must be false",
    )


def _validate_boundary(project_root: Path, errors: list[str]) -> None:
    boundary = _load_json_object(
        project_root / DATA / "p6_boundary_scan.json", "p6_boundary_scan.json", errors
    )
    if boundary is None:
        return
    _expect(errors, boundary.get("passes") is True, "p6_boundary_scan.json: did not pass")
    _expect(
        errors,
        boundary.get("forbidden_identifier_hits") == 0,
        "p6_boundary_scan.json: forbidden hits",
    )
    _expect(
        errors,
        boundary.get("payload_gate_machines") == 1,
        "p6_boundary_scan.json: payload gate machines",
    )
    _expect(
        errors,
        boundary.get("bench_or_field_evidence") == "NONE",
        "p6_boundary_scan.json: bench/field evidence",
    )
    checks = boundary.get("checks")
    _expect(
        errors,
        isinstance(checks, list)
        and len(checks) == 10
        and all(c.get("passes") is True for c in checks),
        "p6_boundary_scan.json: expected 10 passing checks",
    )


def _validate_traceability(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p6_traceability.csv", "p6_traceability.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 12, "p6_traceability.csv: expected 12 rows")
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


def _validate_provenance(project_root: Path, errors: list[str]) -> None:
    provenance = _load_json_object(
        project_root / DATA / "p6_provenance.json", "p6_provenance.json", errors
    )
    if provenance is None:
        return
    hashes = provenance.get("hashes")
    if not isinstance(hashes, dict):
        errors.append("p6_provenance.json: missing hashes")
        return
    for key, relative in (
        ("parameters", DATA / "p6_parameters.json"),
        ("analysis_script", P6 / "analysis/run_p6_analysis.py"),
    ):
        entry = hashes.get(key)
        path = project_root / relative
        _expect(
            errors,
            isinstance(entry, dict)
            and entry.get("sha256") == _sha256(path)
            and entry.get("path") == relative.as_posix(),
            f"p6_provenance.json: {key} hash not current",
        )
    for group in ("inputs", "outputs"):
        entries = hashes.get(group)
        _expect(
            errors,
            isinstance(entries, list) and bool(entries),
            f"p6_provenance.json: missing {group}",
        )
        if not isinstance(entries, list):
            continue
        for entry in entries:
            path = project_root / str(entry["path"])
            _expect(
                errors,
                path.is_file() and entry.get("sha256") == _sha256(path),
                f"p6_provenance.json: {group} hash not current for {entry.get('path')}",
            )


def _validate_regeneration(project_root: Path, errors: list[str]) -> None:
    generator_rel = P6 / "analysis/run_p6_analysis.py"
    generator = project_root / generator_rel
    if not generator.is_file():
        errors.append("cannot regenerate: P6 analysis generator is missing")
        return
    with tempfile.TemporaryDirectory(prefix="p6_validate_") as tmp:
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
        committed_root = project_root / P6
        generated_root = tmp_project / P6
        for relative in sorted(set(_tree_files(committed_root)) & set(_tree_files(generated_root))):
            if relative.suffix == ".pyc":
                continue
            if (committed_root / relative).read_bytes() != (generated_root / relative).read_bytes():
                errors.append(f"deterministic regeneration mismatch: {P6}/{relative.as_posix()}")


def validate(project_root: Path) -> list[str]:
    errors: list[str] = []
    _validate_docs(project_root, errors)
    params = _load_json_object(
        project_root / DATA / "p6_parameters.json", "p6_parameters.json", errors
    )
    results = _load_json_object(
        project_root / DATA / "p6_analysis_results.json", "p6_analysis_results.json", errors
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
        results.get("phase") == "P6"
        and results.get("revision") == "P6-RevA"
        and results.get("overall") == OVERALL
        and results.get("claim_status") == CLAIM_STATUS
        and results.get("release_authority") == RELEASE_AUTHORITY,
        "p6_analysis_results.json: unexpected metadata",
    )
    _validate_filters(project_root, errors)
    _validate_gnss(project_root, params, errors)
    _validate_hysteresis(project_root, errors)
    _validate_daa(project_root, params, errors)
    _validate_terrain(project_root, params, errors)
    _validate_aesa(project_root, errors)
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
    print("Perception and autonomy validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
