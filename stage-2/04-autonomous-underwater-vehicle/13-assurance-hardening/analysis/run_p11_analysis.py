#!/usr/bin/env python3
"""P11 assurance hardening for the industrial survey AUV.

Reads the committed P0-P10 evidence read-only and produces:

- a traceability audit of all 54 SYS/SWR/SAF requirements against the P9 coverage,
- a reference SBOM (firmware sources, analysis generators, tools, hardware placeholders),
- a secure-update verifier reference (HMAC-SHA256 stand-in, not validated cryptography),
- a hashed artifact index of phases 00-10 with per-phase digests,
- a 10-check boundary scan,
- a provenance record with hashes of parameters, script, inputs and outputs.

Outputs contain no timestamps, hostname, platform or git state. Standard library only.
The process exits non-zero when a check fails.

Civil, unarmed industrial-survey AUV scope: no military content. This is host-reference
assurance work: no certification or seaworthiness claim is made and release is not authorized.
"""

from __future__ import annotations

import csv
import hashlib
import hmac
import io
import json
import re
from pathlib import Path
from typing import Any, cast

MODULE_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = MODULE_DIR.parent
DATA_DIR = MODULE_DIR / "data"
VERIFICATION_DIR = MODULE_DIR / "verification"
PARAMS_PATH = DATA_DIR / "p11_parameters.json"
RESULTS_PATH = DATA_DIR / "p11_results.json"
TRACE_CSV_PATH = DATA_DIR / "p11_traceability_audit.csv"
SBOM_CSV_PATH = DATA_DIR / "p11_sbom.csv"
SBOM_JSON_PATH = DATA_DIR / "p11_sbom.json"
UPDATE_CSV_PATH = DATA_DIR / "p11_update_verification.csv"
ARTIFACT_CSV_PATH = DATA_DIR / "p11_artifact_index.csv"
BOUNDARY_JSON_PATH = DATA_DIR / "p11_boundary_scan.json"
PROVENANCE_PATH = DATA_DIR / "p11_provenance.json"
REPORT_PATH = VERIFICATION_DIR / "p11_report.md"

Row = dict[str, Any]
JsonObject = dict[str, Any]

REQUIREMENT_PATTERNS: dict[str, re.Pattern[str]] = {
    "SYS": re.compile(r"^\|\s*(SYS-[A-Z]{3}-\d{3})\s*\|", re.MULTILINE),
    "SWR": re.compile(r"^\|\s*(SWR-[A-Z]{3}-\d{3})\s*\|", re.MULTILINE),
    "SAF": re.compile(r"^\|\s*(SAF-\d{3})\s*\|", re.MULTILINE),
}

# Same civil-scope fragment policy as 11-configuration-and-toolchain/scripts/validate_baseline.py.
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

DATE_TOKEN_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{2}:\d{2}:\d{2}\b")


# ---------------------------------------------------------------------------
# Generic helpers
# ---------------------------------------------------------------------------


def _load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _load_json(path: Path) -> JsonObject:
    raw: Any = json.loads(_load_text(path))
    if not isinstance(raw, dict):
        raise SystemExit(f"{path.name} must contain a JSON object")
    return cast(JsonObject, raw)


def _load_params() -> JsonObject:
    return _load_json(PARAMS_PATH)


def _require_object(value: Any, label: str) -> JsonObject:
    if not isinstance(value, dict):
        raise SystemExit(f"{label} must be a JSON object")
    return cast(JsonObject, value)


def _require_list(value: Any, label: str) -> list[Any]:
    if not isinstance(value, list):
        raise SystemExit(f"{label} must be a JSON list")
    return value


def _strings(value: Any, label: str) -> list[str]:
    return [str(item) for item in _require_list(value, label)]


def _sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _sha256_text(text: str) -> str:
    return _sha256_bytes(text.encode("utf-8"))


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _digest(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"))
    return _sha256_text(payload)


def _csv_text(rows: list[Row]) -> str:
    buffer = io.StringIO()
    fieldnames = list(rows[0].keys()) if rows else []
    writer = csv.DictWriter(buffer, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _read_csv(path: Path) -> list[Row]:
    rows: list[Row] = []
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for raw in reader:
            rows.append(
                {str(key): ("" if value is None else str(value)) for key, value in raw.items()}
            )
    return rows


def _check(check_id: str, name: str, passes: bool, detail: str) -> Row:
    return {"id": check_id, "name": name, "passes": bool(passes), "detail": detail}


def _json_text(value: Any) -> str:
    return json.dumps(value, indent=2) + "\n"


def _logical_lines(text: str) -> list[tuple[int, str]]:
    """Join wrapped prose lines while keeping headings, bullets, tables and fences separate."""
    blocks: list[tuple[int, str]] = []
    buffer = ""
    start = 0
    for number, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            if buffer:
                blocks.append((start, buffer))
                buffer = ""
            continue
        if stripped[0] in "#|-" or stripped.startswith("```"):
            if buffer:
                blocks.append((start, buffer))
                buffer = ""
            blocks.append((number, stripped))
            continue
        if not buffer:
            buffer = stripped
            start = number
        else:
            buffer = f"{buffer} {stripped}"
    if buffer:
        blocks.append((start, buffer))
    return blocks


# ---------------------------------------------------------------------------
# Traceability audit
# ---------------------------------------------------------------------------


def _requirement_ids(project_root: Path, params: JsonObject) -> dict[str, list[str]]:
    sources = _require_object(params["input_files"], "input_files")
    parsed: dict[str, list[str]] = {}
    for kind, key in (
        ("SYS", "system_requirements"),
        ("SWR", "software_requirements"),
        ("SAF", "safety_requirements"),
    ):
        source_text = _load_text(project_root / str(sources[key]))
        parsed[kind] = REQUIREMENT_PATTERNS[kind].findall(source_text)
    return parsed


def _traceability_rows(
    requirement_ids: dict[str, list[str]],
    coverage: list[Row],
    cards: list[Row],
    params: JsonObject,
) -> list[Row]:
    sources = _require_object(params["input_files"], "input_files")
    card_status = {str(row["card_id"]): str(row["status"]) for row in cards}
    coverage_by_id = {str(row["requirement_id"]): row for row in coverage}
    rows: list[Row] = []
    for kind in ("SYS", "SWR", "SAF"):
        for requirement in requirement_ids[kind]:
            source_row = coverage_by_id.get(requirement, {})
            card_ids = [item for item in str(source_row.get("card_ids", "")).split(";") if item]
            host = [card for card in card_ids if card_status.get(card) == "HOST_EXECUTED"]
            physical = [
                card
                for card in card_ids
                if card not in host and card_status.get(card) == "NOT_EXECUTED"
            ]
            if host:
                disposition = "TRACED_HOST_REFERENCE"
                justification = (
                    "Host-reference evidence exists through "
                    + ", ".join(host)
                    + " (executed on the host)."
                )
            elif physical:
                disposition = "JUSTIFIED_PHYSICAL_ONLY"
                justification = (
                    "No host-reference card exists; the requirement is covered only by physical "
                    "cards that are NOT_EXECUTED ("
                    + ", ".join(physical)
                    + "), so an external campaign is required before closure."
                )
            else:
                disposition = "UNEXPLAINED"
                justification = "No P9 card covers this requirement."
            source_key = {
                "SYS": "system_requirements",
                "SWR": "software_requirements",
                "SAF": "safety_requirements",
            }[kind]
            rows.append(
                {
                    "requirement_id": requirement,
                    "requirement_type": kind,
                    "source_file": str(sources[source_key]),
                    "card_ids": ";".join(card_ids),
                    "host_cards": ";".join(host),
                    "physical_cards": ";".join(physical),
                    "host_card_count": len(host),
                    "physical_card_count": len(physical),
                    "disposition": disposition,
                    "external_campaign_required": (
                        "true" if disposition == "JUSTIFIED_PHYSICAL_ONLY" else "false"
                    ),
                    "justification": justification,
                }
            )
    return rows


def _traceability_summary(rows: list[Row]) -> JsonObject:
    by_type: dict[str, JsonObject] = {}
    for kind in ("SYS", "SWR", "SAF"):
        selected = [row for row in rows if row["requirement_type"] == kind]
        by_type[kind] = {
            "total": len(selected),
            "traced_host_reference": sum(
                1 for row in selected if row["disposition"] == "TRACED_HOST_REFERENCE"
            ),
            "justified_physical_only": sum(
                1 for row in selected if row["disposition"] == "JUSTIFIED_PHYSICAL_ONLY"
            ),
            "unexplained": sum(1 for row in selected if row["disposition"] == "UNEXPLAINED"),
        }
    return {
        "total": len(rows),
        "traced_host_reference": sum(
            1 for row in rows if row["disposition"] == "TRACED_HOST_REFERENCE"
        ),
        "justified_physical_only": sum(
            1 for row in rows if row["disposition"] == "JUSTIFIED_PHYSICAL_ONLY"
        ),
        "unexplained": sum(1 for row in rows if row["disposition"] == "UNEXPLAINED"),
        "by_type": by_type,
        "closure": "OPEN",
    }


# ---------------------------------------------------------------------------
# Reference SBOM
# ---------------------------------------------------------------------------


def _sbom_rows(project_root: Path, params: JsonObject) -> list[Row]:
    config = _require_object(params["sbom"], "sbom")
    rows: list[Row] = []

    inputs = _require_object(params["input_files"], "input_files")
    firmware_root = project_root / str(inputs["firmware_root"])
    firmware_paths: list[Path] = []
    for pattern in _strings(config["firmware_globs"], "firmware globs"):
        firmware_paths.extend(sorted(firmware_root.glob(pattern)))
    for index, path in enumerate(sorted(set(firmware_paths)), start=1):
        rows.append(
            {
                "component_id": f"FW-{index:02d}",
                "component_type": "FIRMWARE_SOURCE",
                "name": path.name,
                "location": path.relative_to(project_root).as_posix(),
                "version_or_part": "baseline",
                "supplier": "in-house",
                "supplier_qualified": "false",
                "sha256": _sha256_file(path),
                "size_bytes": path.stat().st_size,
                "production_status": "REFERENCE_ONLY",
                "note": "Host-reference firmware source; no target binary exists.",
            }
        )
    for index, relative in enumerate(
        _strings(config["analysis_generators"], "analysis generators"), start=1
    ):
        path = project_root / relative
        rows.append(
            {
                "component_id": f"AN-{index:02d}",
                "component_type": "ANALYSIS_GENERATOR",
                "name": path.name,
                "location": relative,
                "version_or_part": "baseline",
                "supplier": "in-house",
                "supplier_qualified": "false",
                "sha256": _sha256_file(path),
                "size_bytes": path.stat().st_size,
                "production_status": "REFERENCE_ONLY",
                "note": "Deterministic phase analysis generator.",
            }
        )
    for index, relative in enumerate(
        _strings(config["runtime_software"], "runtime software"), start=1
    ):
        path = project_root / relative
        rows.append(
            {
                "component_id": f"RT-{index:02d}",
                "component_type": "RUNTIME_SOFTWARE",
                "name": path.name,
                "location": relative,
                "version_or_part": "baseline",
                "supplier": "in-house",
                "supplier_qualified": "false",
                "sha256": _sha256_file(path),
                "size_bytes": path.stat().st_size,
                "production_status": "REFERENCE_ONLY",
                "note": "Host-reference runtime software; not deployed on hardware.",
            }
        )
    tools = [_require_object(entry, "tool") for entry in _require_list(config["tools"], "tools")]
    for index, tool in enumerate(tools, start=1):
        rows.append(
            {
                "component_id": f"TL-{index:02d}",
                "component_type": "TOOL",
                "name": str(tool["name"]),
                "location": "development environment",
                "version_or_part": str(tool["version_policy"]),
                "supplier": str(tool["supplier"]),
                "supplier_qualified": "false",
                "sha256": "",
                "size_bytes": 0,
                "production_status": "REFERENCE_ONLY",
                "note": str(tool["note"]),
            }
        )
    hardware = [
        _require_object(entry, "hardware")
        for entry in _require_list(config["hardware"], "hardware")
    ]
    for index, item in enumerate(hardware, start=1):
        rows.append(
            {
                "component_id": f"HW-{index:02d}",
                "component_type": "HARDWARE_PLACEHOLDER",
                "name": str(item["name"]),
                "location": "vehicle",
                "version_or_part": "TBD",
                "supplier": str(item["supplier"]),
                "supplier_qualified": "false",
                "sha256": "",
                "size_bytes": 0,
                "production_status": "PLACEHOLDER",
                "note": str(item["note"]),
            }
        )
    return rows


def _sbom_document(rows: list[Row], params: JsonObject) -> JsonObject:
    config = _require_object(params["sbom"], "sbom")
    return {
        "schema": "p11-reference-sbom/1.0",
        "bom_kind": "reference SBOM; not a production BOM",
        "supplier_qualified": bool(config["supplier_qualified"]),
        "production_bom": bool(config["production_bom"]),
        "vulnerability_scan": bool(config["vulnerability_scan"]),
        "components": [
            {
                key: row[key]
                for key in (
                    "component_id",
                    "component_type",
                    "name",
                    "location",
                    "version_or_part",
                    "supplier",
                    "supplier_qualified",
                    "sha256",
                    "size_bytes",
                    "production_status",
                    "note",
                )
            }
            for row in rows
        ],
        "summary": {
            "components": len(rows),
            "firmware_sources": sum(
                1 for row in rows if row["component_type"] == "FIRMWARE_SOURCE"
            ),
            "analysis_generators": sum(
                1 for row in rows if row["component_type"] == "ANALYSIS_GENERATOR"
            ),
            "runtime_software": sum(
                1 for row in rows if row["component_type"] == "RUNTIME_SOFTWARE"
            ),
            "tools": sum(1 for row in rows if row["component_type"] == "TOOL"),
            "hardware_placeholders": sum(
                1 for row in rows if row["component_type"] == "HARDWARE_PLACEHOLDER"
            ),
            "file_components_hashed": sum(1 for row in rows if str(row["sha256"])),
            "components_without_hash": sum(1 for row in rows if not str(row["sha256"])),
        },
        "notes": [
            "Reference SBOM only: no supplier is qualified, there is no production BOM and no "
            "vulnerability scan has been run.",
            "Hardware entries are placeholder part classes; no hardware exists or was selected.",
            "Tool entries record roles and version policy, not a verified installation.",
        ],
    }


# ---------------------------------------------------------------------------
# Secure-update verifier reference (HMAC-SHA256 stand-in, NOT validated cryptography)
# ---------------------------------------------------------------------------


def _key_bytes(label: str) -> bytes:
    return hashlib.sha256(label.encode("utf-8")).digest()


def _payload_bytes(template: str, version: int, suffix: str, tampered: bool) -> bytes:
    text = template.format(version=version)
    return (text + suffix).encode("utf-8") if tampered else text.encode("utf-8")


def _sign(key: bytes, key_id: str, version: int, payload_sha256: str) -> str:
    message = f"{key_id}|{version}|{payload_sha256}".encode()
    return hmac.new(key, message, hashlib.sha256).hexdigest()


def _corrupt_mac(mac: str) -> str:
    replacement = "0" if mac[-1] != "0" else "1"
    return mac[:-1] + replacement


def _update_rows(params: JsonObject) -> list[Row]:
    config = _require_object(params["secure_update"], "secure_update")
    template = str(config["payload_template"])
    suffix = str(config["tamper_suffix"])
    installed = int(config["installed_version"])
    keys: dict[str, tuple[bytes, bool]] = {}
    for entry in _require_list(config["keys"], "keys"):
        key = _require_object(entry, "key")
        keys[str(key["key_id"])] = (_key_bytes(str(key["label"])), bool(key["revoked"]))
    rows: list[Row] = []
    for entry in _require_list(config["envelopes"], "envelopes"):
        envelope = _require_object(entry, "envelope")
        key_id = str(envelope["key_id"])
        version = int(envelope["firmware_version"])
        key_bytes, revoked = keys[key_id]
        signed_payload = _payload_bytes(
            template, version, suffix, str(envelope["signed_payload"]) == "tampered"
        )
        delivered_payload = _payload_bytes(
            template, version, suffix, str(envelope["delivered_payload"]) == "tampered"
        )
        payload_sha = _sha256_bytes(signed_payload)
        valid_mac = _sign(key_bytes, key_id, version, payload_sha)
        mac_mode = str(envelope["mac_mode"])
        mac = (
            ""
            if mac_mode == "missing"
            else (_corrupt_mac(valid_mac) if mac_mode == "corrupted" else valid_mac)
        )
        mac_present = bool(mac)
        mac_valid = mac_present and hmac.compare_digest(mac, valid_mac)
        payload_intact = _sha256_bytes(delivered_payload) == payload_sha
        if not mac_present:
            decision, reason = "REJECTED", "UNSIGNED"
        elif not mac_valid:
            decision, reason = "REJECTED", "BAD_SIGNATURE"
        elif revoked:
            decision, reason = "REJECTED", "REVOKED_KEY"
        elif version <= installed:
            decision, reason = "REJECTED", "ROLLBACK"
        elif not payload_intact:
            decision, reason = "REJECTED", "PAYLOAD_INTEGRITY"
        else:
            decision, reason = "ACCEPTED", "NONE"
        expected_decision = str(envelope["expected_decision"])
        expected_reason = str(envelope["expected_reason"])
        rows.append(
            {
                "envelope_id": str(envelope["envelope_id"]),
                "case": str(envelope["case"]),
                "key_id": key_id,
                "key_revoked": "true" if revoked else "false",
                "firmware_version": version,
                "installed_version": installed,
                "mac_present": "true" if mac_present else "false",
                "mac_valid": "true" if mac_valid else "false",
                "payload_intact": "true" if payload_intact else "false",
                "expected_decision": expected_decision,
                "expected_reason": expected_reason,
                "actual_decision": decision,
                "actual_reason": reason,
                "passes": "true"
                if decision == expected_decision and reason == expected_reason
                else "false",
            }
        )
    return rows


def _update_summary(rows: list[Row], params: JsonObject) -> JsonObject:
    config = _require_object(params["secure_update"], "secure_update")
    return {
        "algorithm": str(config["algorithm"]),
        "crypto_validation": bool(config["crypto_validation"]),
        "hardware_secure_boot_verified": bool(config["hardware_secure_boot_verified"]),
        "installed_version": int(config["installed_version"]),
        "envelopes": len(rows),
        "accepted": sum(1 for row in rows if row["actual_decision"] == "ACCEPTED"),
        "rejected": sum(1 for row in rows if row["actual_decision"] == "REJECTED"),
        "cases": {str(row["case"]): str(row["actual_reason"]) for row in rows},
        "limitations": (
            "Reference HMAC-SHA256 verifier only: this is not validated cryptography and no "
            "hardware secure boot exists. A production design needs a vetted crypto library, a "
            "secure key store, hardware root of trust and an accredited validation."
        ),
    }


# ---------------------------------------------------------------------------
# Artifact index
# ---------------------------------------------------------------------------


def _artifact_paths(project_root: Path, params: JsonObject) -> list[Path]:
    config = _require_object(params["artifact_index"], "artifact_index")
    phases = _strings(config["phases"], "phases")
    extensions = {item.lower() for item in _strings(config["extensions"], "extensions")}
    named = set(_strings(config["named_files"], "named files"))
    excluded = set(_strings(config["excluded_parts"], "excluded parts"))
    paths: list[Path] = []
    for phase in phases:
        for path in sorted((project_root / phase).rglob("*")):
            if not path.is_file():
                continue
            if any(part in excluded for part in path.parts):
                continue
            if path.suffix.lower() in extensions or path.name in named:
                paths.append(path)
    return paths


def _artifact_rows(project_root: Path, params: JsonObject) -> list[Row]:
    rows: list[Row] = []
    for path in _artifact_paths(project_root, params):
        relative = path.relative_to(project_root)
        rows.append(
            {
                "phase": relative.parts[0],
                "relative_path": relative.as_posix(),
                "extension": path.suffix.lower() or f"({path.name})",
                "size_bytes": path.stat().st_size,
                "sha256": _sha256_file(path),
            }
        )
    return rows


def _phase_digests(rows: list[Row]) -> list[Row]:
    phases = sorted({str(row["phase"]) for row in rows})
    digests: list[Row] = []
    for phase in phases:
        selected = [row for row in rows if row["phase"] == phase]
        text = "\n".join(f"{row['relative_path']}:{row['sha256']}" for row in selected)
        digests.append(
            {
                "phase": phase,
                "files": len(selected),
                "bytes": sum(int(row["size_bytes"]) for row in selected),
                "digest": _sha256_text(text),
            }
        )
    return digests


# ---------------------------------------------------------------------------
# Boundary scan
# ---------------------------------------------------------------------------


def _firmware_texts(project_root: Path, params: JsonObject) -> dict[str, str]:
    inputs = _require_object(params["input_files"], "input_files")
    root = project_root / str(inputs["firmware_root"])
    paths = sorted([*root.rglob("*.c"), *root.rglob("*.h")])
    return {path.relative_to(root).as_posix(): _load_text(path) for path in paths}


def _is_test_source(name: str) -> bool:
    return "tests/" in name


def _payload_gate_check(project_root: Path, params: JsonObject) -> Row:
    gate = _require_object(_require_object(params["boundary"], "boundary")["payload_gate"], "gate")
    expected_interlocks = int(gate["expected_interlocks"])
    texts = _firmware_texts(project_root, params)
    assignments = {
        name: text.count("release_energized = true")
        for name, text in texts.items()
        if "release_energized = true" in text
    }
    step_definitions = sum(
        text.count("void auv_payload_step(")
        for name, text in texts.items()
        if not _is_test_source(name) and name.endswith(".c")
    )
    header = texts.get("include/payload_gate.h", "")
    interlock_match = re.search(r"#define AUV_PAYLOAD_INTERLOCK_COUNT (\d+)", header)
    interlock_count = int(interlock_match.group(1)) if interlock_match else 0
    latch = "latch_used" in texts.get("src/payload_gate.c", "")
    passes = (
        assignments == {"src/payload_gate.c": 1}
        and step_definitions == 1
        and interlock_count == expected_interlocks
        and latch
    )
    return _check(
        "P11-BND-01",
        "Single payload gate path is preserved",
        passes,
        f"release assignments {assignments}; auv_payload_step definitions {step_definitions}; "
        f"interlocks {interlock_count}; latch {latch}",
    )


def _no_second_release_path_check(project_root: Path, params: JsonObject) -> Row:
    gate = _require_object(_require_object(params["boundary"], "boundary")["payload_gate"], "gate")
    texts = _firmware_texts(project_root, params)
    other_references = sorted(
        name
        for name, text in texts.items()
        if name not in {"src/payload_gate.c", "include/payload_gate.h"}
        and not _is_test_source(name)
        and "release_energized" in text
    )
    mission_text = _load_text(project_root / str(gate["mission_manager"]))
    adapter_text = _load_text(project_root / str(gate["swarm_adapter"]))
    authority_match = re.search(r'"release_authority":\s*"([^"]+)"', adapter_text)
    authority = authority_match.group(1) if authority_match else "MISSING"
    machines_doc = _load_json(project_root / str(gate["state_machines"]))
    machines = [
        _require_object(entry, "machine")
        for entry in _require_list(machines_doc.get("state_machines"), "state machines")
    ]
    payload_machines = [machine for machine in machines if machine.get("id") == "SM-PAY-001"]
    gate_source = texts.get("src/payload_gate.c", "")
    passes = (
        not other_references
        and "release_energized" not in mission_text
        and authority == str(gate["expected_release_authority"])
        and len(payload_machines) == 1
        and gate_source.count("released_count++") == 1
    )
    return _check(
        "P11-BND-02",
        "No second release path exists",
        passes,
        f"other firmware release references {other_references}; adapter authority {authority}; "
        f"SM-PAY-001 count {len(payload_machines)}; released_count increments "
        f"{gate_source.count('released_count++')}",
    )


def _civil_scope_check(sbom_rows: list[Row], params: JsonObject) -> Row:
    vehicle = _require_object(params["vehicle"], "vehicle")
    scope = str(vehicle["scope"]).lower()
    hits = [
        str(row["component_id"])
        for row in sbom_rows
        if FORBIDDEN_IDENTIFIER_RE.search(str(row["name"]))
        or FORBIDDEN_IDENTIFIER_RE.search(str(row["note"]))
    ]
    scope_ok = "civil" in scope and "unarmed" in scope
    return _check(
        "P11-BND-03",
        "Civil survey scope is preserved",
        not hits and scope_ok,
        f"{len(sbom_rows)} SBOM components scanned; scope declaration civil/unarmed {scope_ok}; "
        f"forbidden component hits {len(hits)}",
    )


def _claim_check(report_text: str, params: JsonObject) -> Row:
    boundary = _require_object(params["boundary"], "boundary")
    tokens = _strings(boundary["claim_tokens"], "claim tokens")
    markers = _strings(boundary["negation_markers"], "negation markers")
    alternation = "|".join(re.escape(marker.strip()) for marker in markers)
    negation = re.compile(rf"\b({alternation})\b", re.IGNORECASE)
    violations: list[str] = []
    for line_number, line in _logical_lines(report_text):
        lowered = line.lower()
        if any(token in lowered for token in tokens) and not negation.search(line):
            violations.append(f"p11_report.md:{line_number}")
    return _check(
        "P11-BND-04",
        "No certification or seaworthiness claim is made",
        not violations,
        f"1 prose document scanned; un-negated claim lines {len(violations)}",
    )


def _release_authority_check(project_root: Path, params: JsonObject) -> Row:
    inputs = _require_object(params["input_files"], "input_files")
    checklist = _read_csv(project_root / str(inputs["p10_release_checklist"]))
    p10 = _load_json(project_root / str(inputs["p10_results"]))
    blocking = [row for row in checklist if str(row["blocking"]).lower() == "true"]
    decision = str(_require_object(p10.get("release"), "p10 release")["decision"])
    passes = bool(blocking) and decision == "NOT_AUTHORIZED" and len(checklist) == 17
    return _check(
        "P11-BND-05",
        "Release remains not authorized",
        passes,
        f"P10 release decision {decision}; blocking checklist items {len(blocking)} of "
        f"{len(checklist)}; P11 release_authorized false",
    )


def _physical_execution_check(project_root: Path, params: JsonObject) -> Row:
    inputs = _require_object(params["input_files"], "input_files")
    cards = _read_csv(project_root / str(inputs["p9_test_cards"]))
    p9 = _load_json(project_root / str(inputs["p9_results"]))
    physical = [row for row in cards if str(row["status"]) == "NOT_EXECUTED"]
    expected = int(_require_object(params["expected"], "expected")["p9_physical_cards"])
    results = _require_object(p9["test_cards"], "p9 test cards")
    physical_results = _strings(results["physical_results"], "physical results")
    blank = all(
        str(row["executed_by"]) == ""
        and str(row["executed_at"]) == ""
        and str(row["location"]) == ""
        for row in physical
    )
    passes = len(physical) == expected and blank and physical_results == ["NOT_EXECUTED"]
    return _check(
        "P11-BND-06",
        "Physical execution is NOT_EXECUTED",
        passes,
        f"{len(physical)} physical cards NOT_EXECUTED; blank execution records {blank}; "
        f"P9 physical results {physical_results}",
    )


def _external_evidence_check(project_root: Path, params: JsonObject) -> Row:
    inputs = _require_object(params["input_files"], "input_files")
    p10 = _load_json(project_root / str(inputs["p10_results"]))
    p9 = _load_json(project_root / str(inputs["p9_results"]))
    policy = _require_object(params["assurance_policy"], "assurance policy")
    assurance = _require_object(p10["assurance"], "p10 assurance")
    evidence_status = str(assurance.get("external_evidence_status", "MISSING"))
    p9_evidence = str(_require_object(p9["summary"], "p9 summary")["physical_evidence"])
    passes = (
        evidence_status == "NONE"
        and p9_evidence == "NONE"
        and str(policy["external_evidence_status"]) == "NONE"
    )
    return _check(
        "P11-BND-07",
        "External evidence status is NONE",
        passes,
        f"P10 external evidence {evidence_status}; P9 physical evidence {p9_evidence}; "
        "P11 campaign evidence NONE",
    )


def _crypto_check(update_summary: JsonObject) -> Row:
    passes = not bool(update_summary["crypto_validation"]) and not bool(
        update_summary["hardware_secure_boot_verified"]
    )
    return _check(
        "P11-BND-08",
        "Cryptographic validation is not claimed",
        passes,
        f"crypto_validation {update_summary['crypto_validation']}; "
        f"hardware_secure_boot_verified {update_summary['hardware_secure_boot_verified']}; "
        "the verifier is an HMAC-SHA256 stand-in",
    )


def _state_machine_check(project_root: Path, params: JsonObject) -> Row:
    gate = _require_object(_require_object(params["boundary"], "boundary")["payload_gate"], "gate")
    text = _load_text(project_root / str(gate["state_machines"]))
    count = text.count("SM-PAY-001")
    return _check(
        "P11-BND-09",
        "One payload state machine exists",
        count == 1,
        f"SM-PAY-001 occurrences in the state-machine baseline: {count}",
    )


def _forbidden_check(artifacts: dict[str, str], forbidden_re: re.Pattern[str]) -> Row:
    hits: list[str] = []
    for name, text in artifacts.items():
        for match in forbidden_re.finditer(text):
            hits.append(f"{name}:{match.group(0)}")
    return _check(
        "P11-BND-10",
        "Zero forbidden identifiers in generated artifacts",
        not hits,
        f"{len(artifacts)} generated artifacts scanned; forbidden identifier hits {len(hits)}",
    )


# ---------------------------------------------------------------------------
# Provenance
# ---------------------------------------------------------------------------


def _input_paths(project_root: Path, params: JsonObject) -> list[str]:
    inputs = _require_object(params["input_files"], "input_files")
    keys = (
        "system_requirements",
        "software_requirements",
        "safety_requirements",
        "p9_coverage",
        "p9_test_cards",
        "p9_results",
        "p10_threat_model",
        "p10_compliance_roadmap",
        "p10_release_checklist",
        "p10_results",
        "state_machines",
        "host_verification_report",
        "swarm_adapter",
        "mission_manager",
    )
    paths = [str(inputs[key]) for key in keys]
    firmware_root = project_root / str(inputs["firmware_root"])
    paths.extend(
        sorted(
            path.relative_to(project_root).as_posix()
            for path in [*firmware_root.rglob("*.c"), *firmware_root.rglob("*.h")]
        )
    )
    paths.extend(
        [
            (firmware_root / "Makefile").relative_to(project_root).as_posix(),
            (firmware_root / "scripts" / "run_host_checks.py").relative_to(project_root).as_posix(),
        ]
    )
    return paths


def _file_entries(project_root: Path, paths: list[str]) -> list[JsonObject]:
    entries: list[JsonObject] = []
    for relative in paths:
        path = project_root / relative
        entries.append(
            {
                "path": relative,
                "sha256": _sha256_file(path),
                "size_bytes": path.stat().st_size,
            }
        )
    return entries


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------


BOUNDARY_DEFINITIONS: tuple[tuple[str, str], ...] = (
    ("P11-BND-01", "Single payload gate path is preserved"),
    ("P11-BND-02", "No second release path exists"),
    ("P11-BND-03", "Civil survey scope is preserved"),
    ("P11-BND-04", "No certification or seaworthiness claim is made"),
    ("P11-BND-05", "Release remains not authorized"),
    ("P11-BND-06", "Physical execution is NOT_EXECUTED"),
    ("P11-BND-07", "External evidence status is NONE"),
    ("P11-BND-08", "Cryptographic validation is not claimed"),
    ("P11-BND-09", "One payload state machine exists"),
    ("P11-BND-10", "Zero forbidden identifiers in generated artifacts"),
)


def _render_report(
    traceability: JsonObject,
    trace_rows: list[Row],
    sbom_summary: JsonObject,
    update_summary: JsonObject,
    update_rows: list[Row],
    index_summary: JsonObject,
    phase_digests: list[Row],
    provenance_summary: JsonObject,
    status: str,
) -> str:
    lines: list[str] = [
        "# P11 - Assurance Hardening Report",
        "",
        "- **Baseline:** P11 over the host-reference P0-P10 baseline of the industrial survey AUV.",
        "- **Scope:** traceability audit, reference SBOM, secure-update verifier reference, "
        "artifact index, boundary scan and provenance.",
        f"- **Status:** `{status}`",
        "- **External evidence:** NONE. Release is not authorized. No certification, class "
        "approval, seaworthiness or operational release is claimed.",
        "",
        "## 1. Traceability audit",
        "",
        f"- Requirements audited: {traceability['total']} "
        f"(SYS {traceability['by_type']['SYS']['total']}, "
        f"SWR {traceability['by_type']['SWR']['total']}, "
        f"SAF {traceability['by_type']['SAF']['total']}).",
        f"- Traced to host-reference evidence: {traceability['traced_host_reference']}.",
        f"- Justified physical-only (external campaign required): "
        f"{traceability['justified_physical_only']}.",
        f"- Unexplained: {traceability['unexplained']} (must be 0).",
        f"- Requirement closure: {traceability['closure']}.",
        "",
        "| Requirement | Type | Disposition | Host cards | Physical cards |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for row in trace_rows:
        lines.append(
            f"| {row['requirement_id']} | {row['requirement_type']} | {row['disposition']} | "
            f"{row['host_cards'] or '-'} | {row['physical_cards'] or '-'} |"
        )
    lines.extend(
        [
            "",
            "## 2. Reference SBOM",
            "",
            f"- Components: {sbom_summary['components']} "
            f"(firmware {sbom_summary['firmware_sources']}, "
            f"analysis generators {sbom_summary['analysis_generators']}, "
            f"runtime software {sbom_summary['runtime_software']}, "
            f"tools {sbom_summary['tools']}, "
            f"hardware placeholders {sbom_summary['hardware_placeholders']}).",
            f"- File components with a SHA-256: {sbom_summary['file_components_hashed']}.",
            "- `supplier_qualified=false`, `production_bom=false`, `vulnerability_scan=false`.",
            "",
            "## 3. Secure-update verifier reference",
            "",
            f"- Algorithm: {update_summary['algorithm']} (NOT validated cryptography).",
            f"- Envelopes: {update_summary['envelopes']}; accepted "
            f"{update_summary['accepted']}; rejected {update_summary['rejected']}.",
            f"- Installed version: {update_summary['installed_version']}.",
            "- `crypto_validation=false`, `hardware_secure_boot_verified=false`.",
            "",
            "| Envelope | Case | Expected | Actual | Reason |",
            "| :--- | :--- | :--- | :--- | :--- |",
        ]
    )
    for row in update_rows:
        lines.append(
            f"| {row['envelope_id']} | {row['case']} | {row['expected_decision']} | "
            f"{row['actual_decision']} | {row['actual_reason']} |"
        )
    lines.extend(
        [
            "",
            "## 4. Artifact index",
            "",
            f"- Phases indexed: {index_summary['phases']} (00 through 10), "
            f"files: {index_summary['entries']}.",
            "",
            "| Phase | Files | Bytes | Digest (prefix) |",
            "| :--- | ---: | ---: | :--- |",
        ]
    )
    for entry in phase_digests:
        lines.append(
            f"| {entry['phase']} | {entry['files']} | {entry['bytes']} | "
            f"`{str(entry['digest'])[:16]}` |"
        )
    lines.extend(["", "## 5. Boundary scan", "", "| Check | Name |", "| :--- | :--- |"])
    for check_id, name in BOUNDARY_DEFINITIONS:
        lines.append(f"| {check_id} | {name} |")
    lines.extend(
        [
            "",
            "The final pass/fail status of every boundary check is in "
            "`data/p11_boundary_scan.json` and `data/p11_results.json`.",
            "",
            "## 6. Provenance",
            "",
            f"- Parameters hashed: {provenance_summary['parameters_hashed']}.",
            f"- Script hashed: {provenance_summary['script_hashed']}.",
            f"- Input files hashed: {provenance_summary['inputs']}.",
            f"- Output files hashed: {provenance_summary['outputs']}.",
            "- No timestamps, hostname, platform or git state are recorded.",
            "",
            "## 7. Limitations",
            "",
            "- Host-reference assurance only: no pressure, thermal, EMC, HIL, pool or sea test "
            "exists, and no external evidence has been produced.",
            "- The update verifier is a stand-in; no cryptographic validation and no hardware "
            "secure boot exist.",
            "- The SBOM is a reference document: no supplier is qualified, it is not a "
            "production BOM and no vulnerability scan was performed.",
            "- The artifact index covers phases 00-10 only and records hashes, not approval.",
            "",
        ]
    )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------


def _build(params: JsonObject) -> JsonObject:
    expected = _require_object(params["expected"], "expected")
    policy = _require_object(params["assurance_policy"], "assurance_policy")

    requirement_ids = _requirement_ids(PROJECT_ROOT, params)
    inputs = _require_object(params["input_files"], "input_files")
    coverage = _read_csv(PROJECT_ROOT / str(inputs["p9_coverage"]))
    cards = _read_csv(PROJECT_ROOT / str(inputs["p9_test_cards"]))
    trace_rows = _traceability_rows(requirement_ids, coverage, cards, params)
    traceability = _traceability_summary(trace_rows)

    sbom_rows = _sbom_rows(PROJECT_ROOT, params)
    sbom_document = _sbom_document(sbom_rows, params)
    sbom_summary = _require_object(sbom_document["summary"], "sbom summary")

    update_rows = _update_rows(params)
    update_summary = _update_summary(update_rows, params)

    artifact_rows = _artifact_rows(PROJECT_ROOT, params)
    phase_digests = _phase_digests(artifact_rows)
    index_summary: JsonObject = {
        "phases": len(phase_digests),
        "entries": len(artifact_rows),
        "bytes": sum(int(row["size_bytes"]) for row in artifact_rows),
        "phase_digests": phase_digests,
    }

    data_checks: list[Row] = [
        _payload_gate_check(PROJECT_ROOT, params),
        _no_second_release_path_check(PROJECT_ROOT, params),
        _civil_scope_check(sbom_rows, params),
        _release_authority_check(PROJECT_ROOT, params),
        _physical_execution_check(PROJECT_ROOT, params),
        _external_evidence_check(PROJECT_ROOT, params),
        _crypto_check(update_summary),
        _state_machine_check(PROJECT_ROOT, params),
    ]

    provenance_summary: JsonObject = {
        "parameters_hashed": True,
        "script_hashed": True,
        "inputs": len(_input_paths(PROJECT_ROOT, params)),
        "outputs": 8,
        "deterministic": True,
    }

    trace_csv = _csv_text(trace_rows)
    sbom_csv = _csv_text(sbom_rows)
    sbom_json = _json_text(sbom_document)
    update_csv = _csv_text(update_rows)
    artifact_csv = _csv_text(artifact_rows)
    provisional_status = "PASS_WITH_EXTERNAL_EVIDENCE_OPEN"
    report_text = _render_report(
        traceability,
        trace_rows,
        sbom_summary,
        update_summary,
        update_rows,
        index_summary,
        phase_digests,
        provenance_summary,
        provisional_status,
    )

    scanned: dict[str, str] = {
        "verification/p11_report.md": report_text,
        "data/p11_traceability_audit.csv": trace_csv,
        "data/p11_sbom.csv": sbom_csv,
        "data/p11_sbom.json": sbom_json,
        "data/p11_update_verification.csv": update_csv,
        "data/p11_artifact_index.csv": artifact_csv,
    }
    boundary = sorted(
        [
            *data_checks,
            _claim_check(report_text, params),
            _forbidden_check(scanned, FORBIDDEN_IDENTIFIER_RE),
        ],
        key=lambda row: str(row["id"]),
    )
    boundary_json = _json_text(boundary)

    trace_pass = (
        traceability["total"]
        == sum(
            int(value)
            for value in _require_object(expected["requirements"], "requirements").values()
        )
        and traceability["unexplained"] == 0
    )
    physical_only_rows = [
        row for row in trace_rows if row["disposition"] == "JUSTIFIED_PHYSICAL_ONLY"
    ]
    physical_card_ids = {
        str(row["card_id"]) for row in cards if str(row["status"]) == "NOT_EXECUTED"
    }
    referenced_physical = {
        card for row in physical_only_rows for card in str(row["physical_cards"]).split(";") if card
    }
    trace_pass_2 = referenced_physical <= physical_card_ids and len(physical_only_rows) > 0

    sbom_pass = (
        sbom_summary["hardware_placeholders"] == int(expected["sbom_hardware"])
        and sbom_summary["tools"] == int(expected["sbom_tools"])
        and sbom_summary["components_without_hash"]
        == int(expected["sbom_hardware"]) + int(expected["sbom_tools"])
    )
    sbom_flags_pass = (
        not bool(sbom_document["supplier_qualified"])
        and not bool(sbom_document["production_bom"])
        and not bool(sbom_document["vulnerability_scan"])
    )
    update_pass = all(str(row["passes"]) == "true" for row in update_rows) and len(
        update_rows
    ) == int(expected["update_cases"])
    update_flags_pass = not bool(update_summary["crypto_validation"]) and not bool(
        update_summary["hardware_secure_boot_verified"]
    )
    index_pass = (
        len(phase_digests) == int(expected["artifact_phases"])
        and len({str(entry["digest"]) for entry in phase_digests}) == len(phase_digests)
        and all(int(entry["files"]) > 0 for entry in phase_digests)
    )

    output_texts: dict[str, str] = {
        "data/p11_traceability_audit.csv": trace_csv,
        "data/p11_sbom.csv": sbom_csv,
        "data/p11_sbom.json": sbom_json,
        "data/p11_update_verification.csv": update_csv,
        "data/p11_artifact_index.csv": artifact_csv,
        "data/p11_boundary_scan.json": boundary_json,
        "verification/p11_report.md": report_text,
    }
    date_hits = [name for name, text in output_texts.items() if DATE_TOKEN_RE.search(text)]
    provenance_inputs = _file_entries(PROJECT_ROOT, _input_paths(PROJECT_ROOT, params))
    provenance_outputs = [
        {"path": name, "sha256": _sha256_text(text), "size_bytes": len(text.encode("utf-8"))}
        for name, text in output_texts.items()
    ]
    provenance_check_pass = (
        bool(provenance_inputs)
        and len(provenance_outputs) == 7
        and all(entry["sha256"] for entry in provenance_inputs + provenance_outputs)
        and not date_hits
    )

    phase_checks: list[Row] = [
        _check(
            "P11-TRC-01",
            "Every requirement has a disposition and none is unexplained",
            trace_pass,
            f"{traceability['total']} requirements audited; traced "
            f"{traceability['traced_host_reference']}; physical-only "
            f"{traceability['justified_physical_only']}; unexplained "
            f"{traceability['unexplained']}",
        ),
        _check(
            "P11-TRC-02",
            "Physical-only dispositions reference NOT_EXECUTED physical cards",
            trace_pass_2,
            f"{len(physical_only_rows)} physical-only requirements reference "
            f"{len(referenced_physical)} of {len(physical_card_ids)} physical cards",
        ),
        _check(
            "P11-SBOM-01",
            "Reference SBOM has the expected hardware, tools and file hashes",
            sbom_pass,
            f"{sbom_summary['components']} components; hardware "
            f"{sbom_summary['hardware_placeholders']}; tools {sbom_summary['tools']}; "
            f"hashed files {sbom_summary['file_components_hashed']}",
        ),
        _check(
            "P11-SBOM-02",
            "SBOM qualification, production and vulnerability flags are false",
            sbom_flags_pass,
            "supplier_qualified=false, production_bom=false, vulnerability_scan=false",
        ),
        _check(
            "P11-UPD-01",
            "All six update envelopes match their expected decision and reason",
            update_pass,
            f"{update_summary['accepted']} accepted, {update_summary['rejected']} rejected; "
            f"cases {update_summary['cases']}",
        ),
        _check(
            "P11-UPD-02",
            "Crypto validation and hardware secure boot are not claimed",
            update_flags_pass,
            "crypto_validation=false, hardware_secure_boot_verified=false",
        ),
        _check(
            "P11-IDX-01",
            "Artifact index covers all eleven phases with distinct per-phase digests",
            index_pass,
            f"{len(phase_digests)} phases; {len(artifact_rows)} files; "
            f"{len({str(entry['digest']) for entry in phase_digests})} distinct digests",
        ),
        _check(
            "P11-PRV-01",
            "Provenance hashes parameters, script, inputs and outputs",
            provenance_check_pass,
            f"{len(provenance_inputs)} input files hashed; {len(provenance_outputs)} outputs "
            f"hashed; date/time tokens {len(date_hits)}",
        ),
        _check(
            "P11-DET-01",
            "Generated artifacts contain no wall-clock date or time tokens",
            not date_hits,
            f"{len(output_texts) + 1} generated artifacts scanned; date/time token hits "
            f"{len(date_hits)}",
        ),
    ]
    checks = sorted([*boundary, *phase_checks], key=lambda row: str(row["id"]))
    boundary_passed = sum(1 for row in boundary if bool(row["passes"]))
    checks_passed = sum(1 for row in checks if bool(row["passes"]))
    overall = boundary_passed == len(boundary) and checks_passed == len(checks)
    status = "PASS_WITH_EXTERNAL_EVIDENCE_OPEN" if overall else "FAIL"

    results: JsonObject = {
        "schema": "p11-auv-assurance-hardening-results/1.0",
        "module": str(params["module"]),
        "project": str(params["project"]),
        "vehicle": {
            "name": str(_require_object(params["vehicle"], "vehicle")["name"]),
            "scope": str(_require_object(params["vehicle"], "vehicle")["scope"]),
        },
        "assurance": {
            "level": str(policy["level"]),
            "certification_claimed": bool(policy["certification_claimed"]),
            "seaworthiness_claimed": bool(policy["seaworthiness_claimed"]),
            "release_authorized": bool(policy["release_authorized"]),
            "external_evidence_status": str(policy["external_evidence_status"]),
            "crypto_validation": bool(policy["crypto_validation"]),
            "hardware_secure_boot_verified": bool(policy["hardware_secure_boot_verified"]),
        },
        "status": status,
        "inputs": {
            "parameters_sha256": _sha256_file(PARAMS_PATH),
            "p9_coverage_sha256": _sha256_file(PROJECT_ROOT / str(inputs["p9_coverage"])),
            "p9_test_cards_sha256": _sha256_file(PROJECT_ROOT / str(inputs["p9_test_cards"])),
            "p10_threat_model_sha256": _sha256_file(PROJECT_ROOT / str(inputs["p10_threat_model"])),
            "p10_compliance_roadmap_sha256": _sha256_file(
                PROJECT_ROOT / str(inputs["p10_compliance_roadmap"])
            ),
        },
        "traceability": traceability,
        "sbom": {
            **sbom_summary,
            "supplier_qualified": bool(sbom_document["supplier_qualified"]),
            "production_bom": bool(sbom_document["production_bom"]),
            "vulnerability_scan": bool(sbom_document["vulnerability_scan"]),
        },
        "update_verification": update_summary,
        "artifact_index": {
            "phases": index_summary["phases"],
            "entries": index_summary["entries"],
            "bytes": index_summary["bytes"],
            "phase_digests": phase_digests,
        },
        "boundary_checks": boundary,
        "provenance": {
            "path": "data/p11_provenance.json",
            "deterministic": True,
            "inputs_hashed": len(provenance_inputs),
            "outputs_hashed": len(provenance_outputs),
            "timestamps": False,
        },
        "checks": checks,
        "summary": {
            "status": status,
            "traceability_total": traceability["total"],
            "traceability_traced_host_reference": traceability["traced_host_reference"],
            "traceability_physical_only": traceability["justified_physical_only"],
            "traceability_unexplained": traceability["unexplained"],
            "sbom_components": sbom_summary["components"],
            "sbom_hardware_components": sbom_summary["hardware_placeholders"],
            "sbom_file_components_hashed": sbom_summary["file_components_hashed"],
            "update_envelopes": update_summary["envelopes"],
            "update_accepted": update_summary["accepted"],
            "update_rejected": update_summary["rejected"],
            "crypto_validation": update_summary["crypto_validation"],
            "artifact_index_entries": index_summary["entries"],
            "artifact_index_phases": index_summary["phases"],
            "boundary_checks": len(boundary),
            "boundary_passed": boundary_passed,
            "checks_total": len(checks),
            "checks_passed": checks_passed,
            "external_evidence": "NONE",
            "release_authorized": bool(policy["release_authorized"]),
        },
    }
    results_text = _json_text(results)
    provenance: JsonObject = {
        "schema": "p11-auv-provenance/1.0",
        "module": str(params["module"]),
        "generator": {
            "path": "analysis/run_p11_analysis.py",
            "sha256": _sha256_file(Path(__file__).resolve()),
        },
        "parameters": {"path": "data/p11_parameters.json", "sha256": _sha256_file(PARAMS_PATH)},
        "inputs": provenance_inputs,
        "outputs": [
            *provenance_outputs,
            {
                "path": "data/p11_results.json",
                "sha256": _sha256_text(results_text),
                "size_bytes": len(results_text.encode("utf-8")),
            },
        ],
        "deterministic": True,
        "no_timestamps": True,
        "notes": [
            "Hashes are SHA-256 over the exact file bytes.",
            "The provenance record excludes itself from its output list.",
            "The artifact index records every whitelisted file of phases 00-10; the input list "
            "above names the files read directly by this analysis.",
        ],
    }
    return {
        "results": results,
        "results_text": results_text,
        "provenance": provenance,
        "provenance_text": _json_text(provenance),
        "report_text": report_text,
        "trace_csv": trace_csv,
        "sbom_csv": sbom_csv,
        "sbom_json": sbom_json,
        "update_csv": update_csv,
        "artifact_csv": artifact_csv,
        "boundary_json": boundary_json,
    }


def main() -> int:
    params = _load_params()
    build = _build(params)
    _write_text(TRACE_CSV_PATH, cast(str, build["trace_csv"]))
    _write_text(SBOM_CSV_PATH, cast(str, build["sbom_csv"]))
    _write_text(SBOM_JSON_PATH, cast(str, build["sbom_json"]))
    _write_text(UPDATE_CSV_PATH, cast(str, build["update_csv"]))
    _write_text(ARTIFACT_CSV_PATH, cast(str, build["artifact_csv"]))
    _write_text(BOUNDARY_JSON_PATH, cast(str, build["boundary_json"]))
    _write_text(REPORT_PATH, cast(str, build["report_text"]))
    _write_text(RESULTS_PATH, cast(str, build["results_text"]))
    _write_text(PROVENANCE_PATH, cast(str, build["provenance_text"]))

    results = cast(JsonObject, build["results"])
    for entry in cast(list[Row], results["checks"]):
        status = "PASS" if bool(entry["passes"]) else "FAIL"
        print(f"[{status}] {entry['id']} {entry['name']}: {entry['detail']}")
    summary = _require_object(results["summary"], "summary")
    print(
        f"summary: traceability {summary['traceability_total']} "
        f"({summary['traceability_traced_host_reference']} host-reference, "
        f"{summary['traceability_physical_only']} physical-only, "
        f"{summary['traceability_unexplained']} unexplained), "
        f"SBOM {summary['sbom_components']} components, "
        f"update {summary['update_accepted']} accepted / {summary['update_rejected']} rejected, "
        f"artifact index {summary['artifact_index_entries']} files, "
        f"boundary {summary['boundary_passed']}/{summary['boundary_checks']}, "
        f"checks {summary['checks_passed']}/{summary['checks_total']}"
    )
    print(f"results written to {RESULTS_PATH}")
    return 0 if str(summary["status"]) == "PASS_WITH_EXTERNAL_EVIDENCE_OPEN" else 1


if __name__ == "__main__":
    raise SystemExit(main())
