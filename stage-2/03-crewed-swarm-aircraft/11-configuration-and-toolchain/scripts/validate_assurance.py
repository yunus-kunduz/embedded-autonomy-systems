#!/usr/bin/env python3
"""Validate the Project 03 P11 assurance-hardening package."""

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
P11 = Path("13-assurance-hardening")
DATA = P11 / "data"
TRACE = P11 / "traceability"
SECURITY = P11 / "security"
VERIFICATION = P11 / "verification"
RELEASE = P11 / "release"
RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"

REQUIRED_FILES: tuple[str, ...] = (
    f"{P11}/README.md",
    f"{P11}/analysis/run_p11_analysis.py",
    f"{DATA}/p11_parameters.json",
    f"{DATA}/p11_analysis_results.json",
    f"{DATA}/p11_provenance.json",
    f"{DATA}/p11_boundary_scan.json",
    f"{DATA}/p11_traceability_audit.csv",
    f"{DATA}/p11_sbom.csv",
    f"{DATA}/p11_sbom.json",
    f"{DATA}/p11_update_verification.csv",
    f"{DATA}/p11_artifact_index.csv",
    f"{RELEASE}/p11_release_manifest.json",
    f"{TRACE}/p11_traceability_audit.md",
    f"{SECURITY}/p11_security_supply_chain_report.md",
    f"{VERIFICATION}/p11_assurance_report.md",
)

REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    f"{P11}/README.md": (
        "## Honesty boundary",
        "## Scope boundary",
        "## Verified results",
        "## Reproduce",
        "## Limitations and external actions",
    ),
    f"{TRACE}/p11_traceability_audit.md": ("## Dispositions", "## Honesty"),
    f"{SECURITY}/p11_security_supply_chain_report.md": (
        "## Reference SBOM",
        "## Host secure-update verifier",
        "## Limitations and external actions",
    ),
    f"{VERIFICATION}/p11_assurance_report.md": (
        "## Deliverables and computed results",
        "## Honesty statement",
        "## External limitations and next-phase entry",
    ),
}

REQUIRED_PHRASES: dict[str, tuple[str, ...]] = {
    f"{P11}/README.md": (
        "not validated cryptography",
        "no hardware secure-boot",
        "no bench",
        "no certification",
        "no airworthiness",
        "not_executed",
    ),
    f"{SECURITY}/p11_security_supply_chain_report.md": (
        "reference_signature_standin_not_validated",
        "not validated cryptography",
        "no vulnerability scan",
    ),
    f"{VERIFICATION}/p11_assurance_report.md": (
        "host-reference",
        "no target build",
        "no certification",
        "no airworthiness",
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
            errors.append(f"missing required P11 file: {relative}")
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


def _validate_parameters(params: dict[str, Any], errors: list[str]) -> None:
    _expect(
        errors,
        params.get("schema_version") == "1.0"
        and params.get("phase") == "P11"
        and params.get("revision") == "P11-RevA"
        and params.get("baseline_date") == "2026-12-20",
        "p11_parameters.json: unexpected schema, phase, revision or date",
    )
    _expect(
        errors,
        params.get("status") == "HOST_REFERENCE_ASSURANCE_ONLY_NOT_BENCH_VERIFIED"
        and params.get("disposition") == "ASSURANCE_HARDENING_COMPLETE_WITH_EXTERNAL_LIMITATIONS",
        "p11_parameters.json: unexpected status or disposition",
    )
    safety = params.get("safety")
    _expect(
        errors,
        isinstance(safety, dict) and len(safety) == 12 and all(v is True for v in safety.values()),
        "p11_parameters.json: expected 12 true safety flags",
    )
    scope = params.get("scope")
    _expect(
        errors,
        isinstance(scope, dict)
        and scope.get("release_authority") == RELEASE_AUTHORITY
        and scope.get("certification_claimed") is False
        and scope.get("airworthiness_claimed") is False
        and scope.get("operational_release_authorized") is False,
        "p11_parameters.json: scope honesty fields are wrong",
    )


def _validate_trace(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p11_traceability_audit.csv", "p11_traceability_audit.csv", errors
    )
    if rows is None:
        return
    _expect(errors, len(rows) == 92, "traceability: expected 92 rows")
    counts = {
        kind: sum(1 for row in rows if row["req_type"] == kind) for kind in ("SYS", "SWR", "SAF")
    }
    _expect(
        errors,
        counts == {"SYS": 36, "SWR": 33, "SAF": 23},
        f"traceability: unexpected type counts {counts}",
    )
    _expect(
        errors,
        all(row["disposition"] != "UNEXPLAINED_GAP" for row in rows),
        "traceability: unexplained gap present",
    )
    _expect(
        errors, all(row["p9_card"] for row in rows), "traceability: a requirement has no P9 card"
    )
    dispositions = {row["disposition"] for row in rows}
    _expect(
        errors,
        dispositions
        <= {"TRACED_HOST_REFERENCE_PHYSICAL_OPEN", "JUSTIFIED_PHYSICAL_ONLY_NO_HOST_CARD"},
        "traceability: unexpected disposition",
    )


def _validate_sbom(project_root: Path, errors: list[str]) -> None:
    doc = _load_json_object(project_root / DATA / "p11_sbom.json", "p11_sbom.json", errors)
    rows = _read_csv_rows(project_root / DATA / "p11_sbom.csv", "p11_sbom.csv", errors)
    if doc is None or rows is None:
        return
    _expect(errors, len(rows) == 39, "SBOM: expected 39 components")
    _expect(
        errors,
        doc["status"] == "REFERENCE_INVENTORY_ONLY_NOT_SUPPLIER_QUALIFIED",
        "SBOM: unexpected status",
    )
    _expect(
        errors,
        doc["summary"]["supplier_qualified"] is False and doc["summary"]["production_bom"] is False,
        "SBOM: qualification must be false",
    )
    for row in rows:
        if row["sha256"]:
            path = project_root / row["source"]
            _expect(
                errors,
                path.is_file() and _sha256(path) == row["sha256"],
                f"SBOM: hash mismatch for {row['source']}",
            )


def _validate_update(project_root: Path, errors: list[str]) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p11_update_verification.csv", "p11_update_verification.csv", errors
    )
    if rows is None:
        return
    _expect(
        errors,
        {row["envelope_id"] for row in rows} == {f"UP-{index:02d}" for index in range(1, 9)},
        "update: envelope set differs",
    )
    decisions = {(row["envelope_id"], row["check"]): row["decision"] for row in rows}
    _expect(
        errors,
        decisions[("UP-03", "VERSION")] == "ROLLBACK_REJECTED",
        "update: rollback not rejected",
    )
    _expect(
        errors,
        decisions[("UP-04", "HASH")] == "HASH_MISMATCH",
        "update: tampered payload not rejected",
    )
    _expect(
        errors,
        decisions[("UP-05", "KEY")] == "REVOKED_KEY_REJECTED",
        "update: revoked key not rejected",
    )
    _expect(
        errors,
        decisions[("UP-06", "MODE")] == "DEBUG_PATH_REJECTED",
        "update: debug path not rejected",
    )
    _expect(
        errors,
        decisions[("UP-07", "SIGNATURE")] == "UNSIGNED_IMAGE_REJECTED",
        "update: unsigned image not rejected",
    )
    _expect(
        errors,
        decisions[("UP-08", "SIGNATURE")] == "INVALID_SIGNATURE",
        "update: bad signature not rejected",
    )
    _expect(
        errors,
        decisions[("UP-01", "SIGNATURE")] == "ACCEPTED"
        and decisions[("UP-01", "VERSION")] == "ACCEPTED"
        and decisions[("UP-01", "HASH")] == "ACCEPTED",
        "update: valid update rejected",
    )
    _expect(errors, decisions[("UP-02", "MODE")] == "ACCEPTED", "update: signed recovery rejected")


def _validate_index_and_manifest(
    project_root: Path, params: dict[str, Any], errors: list[str]
) -> None:
    rows = _read_csv_rows(
        project_root / DATA / "p11_artifact_index.csv", "p11_artifact_index.csv", errors
    )
    manifest = _load_json_object(
        project_root / RELEASE / "p11_release_manifest.json", "p11_release_manifest.json", errors
    )
    if rows is None or manifest is None:
        return
    cfg = params["artifact_index"]
    phases = [str(item) for item in cfg["phases"]]
    extensions = {str(item) for item in cfg["allowed_extensions"]}
    excluded = [str(item) for item in cfg["excluded_path_parts"]]
    recomputed = []
    for phase in phases:
        root = project_root / phase
        if not root.is_dir():
            continue
        for path in sorted(root.rglob("*")):
            if (
                path.is_file()
                and path.suffix in extensions
                and not any(part in path.parts for part in excluded)
            ):
                recomputed.append(
                    {
                        "phase": phase,
                        "path": path.relative_to(project_root).as_posix(),
                        "sha256": _sha256(path),
                        "bytes": str(path.stat().st_size),
                    }
                )
    recomputed.sort(key=lambda row: row["path"])
    _expect(
        errors, rows == recomputed, "artifact index does not match an independent recomputation"
    )
    source = "\n".join(f"{row['path']}|{row['sha256']}|{row['bytes']}" for row in rows)
    digest = hashlib.sha256(source.encode()).hexdigest()
    _expect(
        errors,
        manifest["artifact_index"]["index_digest_sha256"] == digest,
        "manifest index digest is not current",
    )
    _expect(
        errors,
        manifest["artifact_index"]["entry_count"] == len(rows),
        "manifest entry count is not current",
    )
    flags = manifest["flags"]
    for key in (
        "operational_release_authorized",
        "release_approved",
        "certification_claimed",
        "airworthiness_claimed",
        "compliance_claimed",
        "crypto_validation",
        "hardware_secure_boot_verified",
        "boot_time_measured",
    ):
        _expect(errors, flags[key] is False, f"manifest: {key} must be false")


def _validate_boundary_and_provenance(project_root: Path, errors: list[str]) -> None:
    boundary = _load_json_object(
        project_root / DATA / "p11_boundary_scan.json", "p11_boundary_scan.json", errors
    )
    if boundary is not None:
        _expect(errors, boundary.get("passes") is True, "p11_boundary_scan.json: did not pass")
        _expect(
            errors,
            boundary.get("forbidden_identifier_hits") == 0,
            "p11_boundary_scan.json: forbidden hits",
        )
        _expect(
            errors,
            boundary.get("payload_gate_machines") == 1,
            "p11_boundary_scan.json: payload gate machines",
        )
        _expect(
            errors,
            boundary.get("bench_or_field_evidence") == "NONE",
            "p11_boundary_scan.json: bench/field evidence",
        )
        checks = boundary.get("checks")
        _expect(
            errors,
            isinstance(checks, list)
            and len(checks) == 10
            and all(c.get("passes") is True for c in checks),
            "p11_boundary_scan.json: expected 10 passing checks",
        )
    provenance = _load_json_object(
        project_root / DATA / "p11_provenance.json", "p11_provenance.json", errors
    )
    if provenance is None:
        return
    hashes = provenance.get("hashes")
    if not isinstance(hashes, dict):
        errors.append("p11_provenance.json: missing hashes")
        return
    for key, relative in (
        ("parameters", DATA / "p11_parameters.json"),
        ("analysis_script", P11 / "analysis/run_p11_analysis.py"),
    ):
        entry = hashes.get(key)
        path = project_root / relative
        _expect(
            errors,
            isinstance(entry, dict)
            and entry.get("sha256") == _sha256(path)
            and entry.get("path") == relative.as_posix(),
            f"p11_provenance.json: {key} hash not current",
        )
    for group in ("inputs", "outputs"):
        entries = hashes.get(group)
        _expect(
            errors,
            isinstance(entries, list) and bool(entries),
            f"p11_provenance.json: missing {group}",
        )
        if not isinstance(entries, list):
            continue
        for entry in entries:
            path = project_root / str(entry["path"])
            _expect(
                errors,
                path.is_file() and entry.get("sha256") == _sha256(path),
                f"p11_provenance.json: {group} hash not current for {entry.get('path')}",
            )


def _validate_regeneration(project_root: Path, errors: list[str]) -> None:
    generator_rel = P11 / "analysis/run_p11_analysis.py"
    generator = project_root / generator_rel
    if not generator.is_file():
        errors.append("cannot regenerate: P11 analysis generator is missing")
        return
    with tempfile.TemporaryDirectory(prefix="p11_validate_") as tmp:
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
        committed_root = project_root / P11
        generated_root = tmp_project / P11
        for relative in sorted(set(_tree_files(committed_root)) & set(_tree_files(generated_root))):
            if relative.suffix == ".pyc":
                continue
            if (committed_root / relative).read_bytes() != (generated_root / relative).read_bytes():
                errors.append(f"deterministic regeneration mismatch: {P11}/{relative.as_posix()}")


def validate(project_root: Path) -> list[str]:
    errors: list[str] = []
    _validate_docs(project_root, errors)
    params = _load_json_object(
        project_root / DATA / "p11_parameters.json", "p11_parameters.json", errors
    )
    results = _load_json_object(
        project_root / DATA / "p11_analysis_results.json", "p11_analysis_results.json", errors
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
        results.get("phase") == "P11"
        and results.get("revision") == "P11-RevA"
        and results.get("overall") == OVERALL
        and results.get("claim_status") == CLAIM_STATUS
        and results.get("release_authority") == RELEASE_AUTHORITY,
        "p11_analysis_results.json: unexpected metadata",
    )
    _validate_trace(project_root, errors)
    _validate_sbom(project_root, errors)
    _validate_update(project_root, errors)
    _validate_index_and_manifest(project_root, params, errors)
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
    print("Assurance hardening validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
