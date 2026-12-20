#!/usr/bin/env python3
"""Generate the Project 03 P11 assurance-hardening package.

Deterministic, Python standard library only. Emits an end-to-end traceability
audit, a reference SBOM, a host secure-update envelope verifier (HMAC-SHA256
reference stand-in, not validated cryptography), a boundary audit, a P0-P10
artifact index and an all-false release manifest.

Host-reference assurance only: no target build, hardware secure boot, HIL,
bench, chamber, EMC or flight evidence is claimed.
"""

from __future__ import annotations

import csv
import hashlib
import hmac
import json
import re
from pathlib import Path
from typing import Any, Sequence

P11_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = P11_DIR.parent
DATA_DIR = P11_DIR / "data"
TRACE_DIR = P11_DIR / "traceability"
SECURITY_DIR = P11_DIR / "security"
VERIFICATION_DIR = P11_DIR / "verification"
RELEASE_DIR = P11_DIR / "release"
PARAMETERS_PATH = DATA_DIR / "p11_parameters.json"
RESULTS_PATH = DATA_DIR / "p11_analysis_results.json"
PROVENANCE_PATH = DATA_DIR / "p11_provenance.json"
BOUNDARY_PATH = DATA_DIR / "p11_boundary_scan.json"
TRACE_PATH = DATA_DIR / "p11_traceability_audit.csv"
SBOM_CSV_PATH = DATA_DIR / "p11_sbom.csv"
SBOM_JSON_PATH = DATA_DIR / "p11_sbom.json"
UPDATE_PATH = DATA_DIR / "p11_update_verification.csv"
ARTIFACT_PATH = DATA_DIR / "p11_artifact_index.csv"
MANIFEST_PATH = RELEASE_DIR / "p11_release_manifest.json"
COVERAGE_PATH = PROJECT_ROOT / "09-verification-and-validation/data/p9_requirement_coverage.csv"
SYS_PATH = PROJECT_ROOT / "01-requirements/system-requirements/system_requirements.md"
SWR_PATH = PROJECT_ROOT / "01-requirements/software-requirements/software_requirements.md"
SAF_PATH = PROJECT_ROOT / "01-requirements/safety-requirements/safety_requirements.md"
SM_PATH = PROJECT_ROOT / "02-architecture/state-machines/state_machines.json"

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
STATUS = "HOST_REFERENCE_ASSURANCE_ONLY_NOT_BENCH_VERIFIED"
DISPOSITION = "ASSURANCE_HARDENING_COMPLETE_WITH_EXTERNAL_LIMITATIONS"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"
SIGNATURE_REFERENCE = "REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED"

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
SYS_RE = re.compile(r"^\|\s*(SYS-[A-Z]+-\d{3})\s*\|", re.MULTILINE)
SWR_RE = re.compile(r"^\|\s*(SWR-[A-Z]+-\d{3})\s*\|", re.MULTILINE)
SAF_RE = re.compile(r"^\|\s*(SAF-\d{3})\s*\|", re.MULTILINE)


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


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def _md_table(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(":---" for _ in headers) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(str(cell).replace("|", "\\|") for cell in row) + " |")
    return "\n".join(lines)


def _check(check_id: str, name: str, passes: bool) -> dict[str, Any]:
    return {"check_id": check_id, "name": name, "passes": bool(passes)}


def _requirements() -> dict[str, str]:
    result: dict[str, str] = {}
    for path, pattern, kind in (
        (SYS_PATH, SYS_RE, "SYS"),
        (SWR_PATH, SWR_RE, "SWR"),
        (SAF_PATH, SAF_RE, "SAF"),
    ):
        for req in pattern.findall(path.read_text(encoding="utf-8")):
            result[req] = kind
    return result


# ---------------------------------------------------------------------------
# Traceability audit
# ---------------------------------------------------------------------------


def _traceability(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    requirements = _requirements()
    coverage = {row["requirement_id"]: row for row in _read_csv(COVERAGE_PATH)}
    rows = []
    for req in sorted(requirements):
        row = coverage.get(req)
        if row is None:
            disposition = "UNEXPLAINED_GAP"
        elif row["host_mapped"] == "True":
            disposition = "TRACED_HOST_REFERENCE_PHYSICAL_OPEN"
        elif row["physical_only"] == "True":
            disposition = "JUSTIFIED_PHYSICAL_ONLY_NO_HOST_CARD"
        else:
            disposition = "UNEXPLAINED_GAP"
        rows.append(
            {
                "req_id": req,
                "req_type": requirements[req],
                "p9_card": row["card_id"] if row else "",
                "p9_card_category": row["card_category"] if row else "",
                "host_mapped": row["host_mapped"] if row else "False",
                "physical_only": row["physical_only"] if row else "False",
                "verification_closure": row["verification_closure"] if row else "OPEN",
                "disposition": disposition,
            }
        )
    counts = {
        kind: sum(1 for row in rows if row["req_type"] == kind) for kind in ("SYS", "SWR", "SAF")
    }
    dispositions: dict[str, int] = {}
    for row in rows:
        dispositions[row["disposition"]] = dispositions.get(row["disposition"], 0) + 1
    summary = {
        "requirements": len(rows),
        "sys": counts["SYS"],
        "swr": counts["SWR"],
        "saf": counts["SAF"],
        "host_mapped": sum(
            1 for row in rows if row["disposition"] == "TRACED_HOST_REFERENCE_PHYSICAL_OPEN"
        ),
        "physical_only": sum(
            1 for row in rows if row["disposition"] == "JUSTIFIED_PHYSICAL_ONLY_NO_HOST_CARD"
        ),
        "unexplained": sum(1 for row in rows if row["disposition"] == "UNEXPLAINED_GAP"),
        "dispositions": dispositions,
        "zero_unexplained": all(row["disposition"] != "UNEXPLAINED_GAP" for row in rows),
        "closure_open": sum(1 for row in rows if row["verification_closure"] == "OPEN"),
    }
    return rows, summary


# ---------------------------------------------------------------------------
# SBOM
# ---------------------------------------------------------------------------


def _sbom(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    components: list[dict[str, Any]] = []
    firmware = PROJECT_ROOT / "05-sensors-and-embedded-software/firmware"
    for path in sorted((firmware / "src").glob("*.c")) + sorted((firmware / "include").glob("*.h")):
        components.append(
            {
                "component_id": f"CMP-FW-{len(components) + 1:02d}",
                "name": path.name,
                "category": "firmware_source",
                "version": "P5-RevA",
                "supplier": "internal",
                "license": "project",
                "source": path.relative_to(PROJECT_ROOT).as_posix(),
                "status": "host_reference_source",
                "sha256": _sha256(path),
            }
        )
    for path in sorted(PROJECT_ROOT.glob("0[3-9]-*/analysis/run_p*_analysis.py")) + sorted(
        PROJECT_ROOT.glob("10-*/analysis/run_p10_analysis.py")
    ):
        components.append(
            {
                "component_id": f"CMP-GEN-{len(components) + 1:02d}",
                "name": path.name,
                "category": "generator",
                "version": "P3-P10",
                "supplier": "internal",
                "license": "project",
                "source": path.relative_to(PROJECT_ROOT).as_posix(),
                "status": "host_reference_source",
                "sha256": _sha256(path),
            }
        )
    for entry in params["sbom_extra_components"]:
        components.append({**entry, "sha256": ""})
    by_category: dict[str, int] = {}
    for component in components:
        by_category[component["category"]] = by_category.get(component["category"], 0) + 1
    summary = {
        "components": len(components),
        "hashed": sum(1 for component in components if component["sha256"]),
        "by_category": dict(sorted(by_category.items())),
        "supplier_qualified": False,
        "production_bom": False,
        "vulnerability_scan": False,
        "license_audit": False,
        "crypto_validation": False,
    }
    return components, summary


# ---------------------------------------------------------------------------
# Update verifier
# ---------------------------------------------------------------------------


def _canonical(data: dict[str, Any]) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _reference_key(key_id: str) -> bytes:
    return hashlib.sha256(f"reference-key::{key_id}".encode("utf-8")).digest()


def _envelopes(params: dict[str, Any]) -> list[dict[str, Any]]:
    update = params["update"]
    envelopes = []
    for spec in update["envelopes"]:
        header = {
            "envelope_id": spec["envelope_id"],
            "key_id": spec["key_id"],
            "version": spec["version"],
            "mode": spec["mode"],
            "payload_sha256": hashlib.sha256(spec["payload"].encode("utf-8")).hexdigest(),
        }
        signature = hmac.new(
            _reference_key(spec["key_id"]), _canonical(header), hashlib.sha256
        ).hexdigest()
        if spec.get("tamper"):
            header["payload_sha256"] = hashlib.sha256(b"tampered").hexdigest()
        if spec.get("bad_signature"):
            signature = "0" * 64
        envelopes.append(
            {
                **header,
                "signature": signature if not spec.get("unsigned") else "",
                "payload": spec["payload"],
            }
        )
    return envelopes


def _verify(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    update = params["update"]
    rows = []
    accepted = 0
    rejected = 0
    for envelope, spec in zip(_envelopes(params), update["envelopes"]):
        header = {
            key: envelope[key]
            for key in ("envelope_id", "key_id", "version", "mode", "payload_sha256")
        }
        checks = [
            (
                "SIGNATURE",
                bool(envelope["signature"])
                and hmac.compare_digest(
                    envelope["signature"],
                    hmac.new(
                        _reference_key(str(envelope["key_id"])), _canonical(header), hashlib.sha256
                    ).hexdigest(),
                ),
                "INVALID_SIGNATURE" if envelope["signature"] else "UNSIGNED_IMAGE_REJECTED",
            ),
            (
                "VERSION",
                int(envelope["version"]) >= int(update["rollback_floor"]),
                "ROLLBACK_REJECTED",
            ),
            ("KEY", envelope["key_id"] not in update["revoked_keys"], "REVOKED_KEY_REJECTED"),
            (
                "MODE",
                envelope["mode"] != "debug" or bool(spec.get("recovery_state")),
                "DEBUG_PATH_REJECTED",
            ),
            (
                "HASH",
                envelope["payload_sha256"]
                == hashlib.sha256(str(envelope["payload"]).encode("utf-8")).hexdigest(),
                "HASH_MISMATCH",
            ),
        ]
        accepted_this = True
        for check, passes, reason in checks:
            decision = "ACCEPTED" if passes else reason
            if not passes:
                accepted_this = False
            rows.append(
                {
                    "envelope_id": envelope["envelope_id"],
                    "check": check,
                    "passes": passes,
                    "decision": decision,
                    "version": envelope["version"],
                    "key_id": envelope["key_id"],
                    "mode": envelope["mode"],
                }
            )
        if accepted_this:
            accepted += 1
        else:
            rejected += 1
    summary = {
        "envelopes": len(update["envelopes"]),
        "verification_rows": len(rows),
        "accepted_envelopes": accepted,
        "rejected_envelopes": rejected,
        "accepted_rows": sum(1 for row in rows if row["decision"] == "ACCEPTED"),
        "rejected_rows": sum(1 for row in rows if row["decision"] != "ACCEPTED"),
        "signature_reference": SIGNATURE_REFERENCE,
        "crypto_validation": False,
        "hardware_secure_boot_verified": False,
        "boot_time_measured": False,
        "reason_counts": dict(
            sorted(
                {
                    reason: sum(1 for row in rows if row["decision"] == reason)
                    for reason in {row["decision"] for row in rows}
                }.items()
            )
        ),
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Artifact index and manifest
# ---------------------------------------------------------------------------


def _artifact_index(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cfg = params["artifact_index"]
    phases = [str(item) for item in cfg["phases"]]
    extensions = {str(item) for item in cfg["allowed_extensions"]}
    excluded = [str(item) for item in cfg["excluded_path_parts"]]
    rows: list[dict[str, Any]] = []
    for phase in phases:
        root = PROJECT_ROOT / phase
        if not root.is_dir():
            continue
        for path in sorted(root.rglob("*")):
            if not path.is_file() or path.suffix not in extensions:
                continue
            if any(part in path.parts for part in excluded):
                continue
            rows.append(
                {
                    "phase": phase,
                    "path": path.relative_to(PROJECT_ROOT).as_posix(),
                    "sha256": _sha256(path),
                    "bytes": path.stat().st_size,
                }
            )
    rows.sort(key=lambda row: str(row["path"]))
    phase_digests: list[dict[str, Any]] = []
    for phase in phases:
        subset = [row for row in rows if row["phase"] == phase]
        source = "\n".join(f"{row['path']}|{row['sha256']}|{row['bytes']}" for row in subset)
        phase_digests.append(
            {
                "phase": phase,
                "entries": len(subset),
                "total_bytes": sum(int(row["bytes"]) for row in subset),
                "digest_sha256": hashlib.sha256(source.encode()).hexdigest(),
            }
        )
    source = "\n".join(f"{row['path']}|{row['sha256']}|{row['bytes']}" for row in rows)
    summary = {
        "entries": len(rows),
        "total_bytes": sum(int(row["bytes"]) for row in rows),
        "by_phase": {phase: sum(1 for row in rows if row["phase"] == phase) for phase in phases},
        "phase_digests": phase_digests,
        "index_digest_sha256": hashlib.sha256(source.encode()).hexdigest(),
        "phases": phases,
        "allowed_extensions": sorted(extensions),
        "excluded_path_parts": excluded,
        "hash_algorithm": "SHA-256",
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Boundary
# ---------------------------------------------------------------------------


def _boundary(
    params: dict[str, Any], trace: dict[str, Any], update: dict[str, Any], sbom: dict[str, Any]
) -> dict[str, Any]:
    scanned = [
        path
        for path in sorted(P11_DIR.rglob("*"))
        if path.is_file()
        and path.suffix in {".py", ".md", ".json", ".csv"}
        and "__pycache__" not in path.parts
    ]
    findings = []
    for path in scanned:
        for match in FORBIDDEN_IDENTIFIER_RE.finditer(
            path.read_text(encoding="utf-8", errors="replace")
        ):
            findings.append(
                {"file": path.relative_to(PROJECT_ROOT).as_posix(), "token": match.group(0)}
            )
    machines = [item for item in _load_json(SM_PATH)["state_machines"] if isinstance(item, dict)]
    gate = [item for item in machines if item.get("id") == "SM-PG-001"]
    scope = params["scope"]
    checks = [
        _check("BA-01", "traceability has zero unexplained gaps", trace["unexplained"] == 0),
        _check("BA-02", "all 92 requirements audited", trace["requirements"] == 92),
        _check(
            "BA-03",
            "SBOM is a reference inventory only",
            sbom["supplier_qualified"] is False and sbom["production_bom"] is False,
        ),
        _check("BA-04", "crypto validation is not claimed", update["crypto_validation"] is False),
        _check(
            "BA-05",
            "hardware secure boot is not claimed",
            update["hardware_secure_boot_verified"] is False,
        ),
        _check(
            "BA-06",
            "payload gate remains single",
            len(gate) == 1 and len(gate[0]["release_interlocks"]) == 11,
        ),
        _check(
            "BA-07",
            "release authority is advisory only",
            scope["release_authority"] == RELEASE_AUTHORITY,
        ),
        _check(
            "BA-08",
            "no certification, airworthiness or operational-release claim",
            scope["certification_claimed"] is False
            and scope["airworthiness_claimed"] is False
            and scope["operational_release_authorized"] is False,
        ),
        _check("BA-09", "zero forbidden identifiers in P11 artefacts", not findings),
        _check(
            "BA-10",
            "physical execution and external evidence remain none",
            scope["physical_execution"] == "NOT_EXECUTED"
            and scope["bench_or_field_evidence"] == "NONE",
        ),
    ]
    return {
        "schema_version": "1.0",
        "phase": "P11",
        "revision": "P11-RevA",
        "baseline_date": str(params["baseline_date"]),
        "release_authority": RELEASE_AUTHORITY,
        "claim_status": CLAIM_STATUS,
        "scanned_file_count": len(scanned),
        "scanned_files": [path.relative_to(PROJECT_ROOT).as_posix() for path in scanned],
        "forbidden_identifier_hits": len(findings),
        "forbidden_hits": findings,
        "payload_gate_machines": len(gate),
        "physical_execution": "NOT_EXECUTED",
        "bench_or_field_evidence": "NONE",
        "checks": checks,
        "checks_passed": sum(1 for check in checks if check["passes"]),
        "checks_total": len(checks),
        "passes": all(check["passes"] for check in checks),
    }


# ---------------------------------------------------------------------------
# Reports, provenance and results
# ---------------------------------------------------------------------------


def _write_reports(
    params: dict[str, Any],
    trace: dict[str, Any],
    sbom: dict[str, Any],
    update: dict[str, Any],
    boundary: dict[str, Any],
) -> None:
    for directory in (TRACE_DIR, SECURITY_DIR, VERIFICATION_DIR):
        directory.mkdir(parents=True, exist_ok=True)
    (TRACE_DIR / "p11_traceability_audit.md").write_text(
        "\n".join(
            [
                "# P11 Traceability Audit",
                "",
                f"- Requirements audited: **{trace['requirements']}** ({trace['sys']} SYS, {trace['swr']} SWR, {trace['saf']} SAF)",
                f"- Host-mapped: **{trace['host_mapped']}**; justified physical-only: **{trace['physical_only']}**; unexplained gaps: **{trace['unexplained']}**",
                f"- Verification closure OPEN: **{trace['closure_open']}**",
                "",
                "## Dispositions",
                "",
                _md_table(
                    ["Disposition", "Count"],
                    [[key, value] for key, value in trace["dispositions"].items()],
                ),
                "",
                "## Honesty",
                "",
                "Host-reference traceability audit only. All physical verification remains NOT_EXECUTED and every closure is OPEN. No certification or airworthiness claim is made.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (SECURITY_DIR / "p11_security_supply_chain_report.md").write_text(
        "\n".join(
            [
                "# P11 Security and Supply-Chain Report",
                "",
                f"- **Signature reference:** `{SIGNATURE_REFERENCE}`",
                f"- **Crypto validation:** {update['crypto_validation']}; hardware secure boot: {update['hardware_secure_boot_verified']}; boot time measured: {update['boot_time_measured']}",
                "",
                "## Reference SBOM",
                "",
                _md_table(
                    ["Category", "Components"],
                    [[key, value] for key, value in sbom["by_category"].items()],
                ),
                "",
                f"Components: **{sbom['components']}**; hashed: **{sbom['hashed']}**. Reference inventory only - not supplier-qualified, not a production BOM, no vulnerability scan or licence audit.",
                "",
                "## Host secure-update verifier",
                "",
                f"Envelopes: **{update['envelopes']}**; verification rows: **{update['verification_rows']}**; accepted envelopes: **{update['accepted_envelopes']}**; rejected: **{update['rejected_envelopes']}**.",
                "",
                _md_table(
                    ["Decision", "Rows"],
                    [[key, value] for key, value in update["reason_counts"].items()],
                ),
                "",
                "The verifier uses HMAC-SHA256 reference stand-in signatures over public test material. It is not validated cryptography and does not boot anything.",
                "",
                "## Limitations and external actions",
                "",
                "Target secure boot, hardware key storage, boot-time measurement, cryptographic validation, signed SBOM provenance, supplier qualification and penetration testing are external actions.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (VERIFICATION_DIR / "p11_assurance_report.md").write_text(
        "\n".join(
            [
                "# P11 Assurance Report",
                "",
                f"- **Overall:** `{OVERALL}`",
                f"- **Status:** `{STATUS}`",
                f"- **Disposition:** `{DISPOSITION}`",
                f"- **Claim status:** `{CLAIM_STATUS}`",
                f"- **Release authority:** `{RELEASE_AUTHORITY}`",
                "",
                "## Deliverables and computed results",
                "",
                _md_table(
                    ["Area", "Result"],
                    [
                        [
                            "Traceability",
                            f"{trace['requirements']} requirements, {trace['host_mapped']} host-mapped, {trace['physical_only']} physical-only, {trace['unexplained']} unexplained",
                        ],
                        [
                            "SBOM",
                            f"{sbom['components']} reference components, {sbom['hashed']} hashed",
                        ],
                        [
                            "Update verifier",
                            f"{update['envelopes']} envelopes, {update['verification_rows']} rows, {update['accepted_envelopes']} accepted / {update['rejected_envelopes']} rejected",
                        ],
                        [
                            "Boundary audit",
                            f"{boundary['checks_passed']}/{boundary['checks_total']}, {boundary['forbidden_identifier_hits']} forbidden hits",
                        ],
                    ],
                ),
                "",
                "## Honesty statement",
                "",
                "Host-reference assurance only. No target build, hardware secure boot, boot-time measurement, cryptographic validation, HIL, bench, chamber, EMC or flight evidence exists. No certification claim and no airworthiness claim is made. Physical execution is NOT_EXECUTED.",
                "",
                "## External limitations and next-phase entry",
                "",
                "P12 external-validation readiness is the next phase. Crypto/SBOM/supplier/appliance validation and independent review remain open external actions.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (P11_DIR / "README.md").write_text(
        "\n".join(
            [
                "# P11 - Assurance Hardening",
                "",
                "- **Status:** Complete at host-reference assurance level (2026-12-20), revision P11-RevA",
                f"- **Overall:** `{OVERALL}`",
                f"- **Status code:** `{STATUS}`",
                f"- **Disposition:** `{DISPOSITION}`",
                f"- **Claim status:** `{CLAIM_STATUS}`",
                f"- **Release authority:** `{RELEASE_AUTHORITY}`",
                "",
                "## Honesty boundary",
                "",
                "All P11 outputs are host-reference assurance only. The update verifier uses HMAC-SHA256 stand-in signatures - not validated cryptography - and makes no hardware secure-boot or boot-time claim. No bench, HIL, chamber, EMC or flight evidence exists. No certification claim and no airworthiness claim is made.",
                "",
                "## Scope boundary",
                "",
                "The project is civil and unarmed. The single payload gate and crew authority are preserved; no excluded interface or second release path exists.",
                "",
                "## Verified results",
                "",
                _md_table(
                    ["Area", "Result"],
                    [
                        [
                            "Traceability",
                            f"{trace['requirements']} requirements ({trace['sys']}/{trace['swr']}/{trace['saf']}), {trace['unexplained']} unexplained gaps",
                        ],
                        [
                            "SBOM",
                            f"{sbom['components']} components, {sbom['hashed']} SHA-256 hashes",
                        ],
                        [
                            "Update verifier",
                            f"{update['accepted_envelopes']} accepted / {update['rejected_envelopes']} rejected, crypto_validation=false",
                        ],
                        [
                            "Boundary",
                            f"{boundary['checks_passed']}/{boundary['checks_total']}, {boundary['forbidden_identifier_hits']} forbidden hits",
                        ],
                    ],
                ),
                "",
                "## Reproduce",
                "",
                "```bash",
                "cd stage-2/03-crewed-swarm-aircraft",
                "python3 13-assurance-hardening/analysis/run_p11_analysis.py",
                "python3 11-configuration-and-toolchain/scripts/validate_assurance.py",
                "python3 -m pytest 11-configuration-and-toolchain/tests/test_assurance.py -q",
                "```",
                "",
                "## Limitations and external actions",
                "",
                "Target secure boot, cryptographic validation, signed SBOM provenance, supplier qualification, independent review and physical campaigns remain external. All 22 physical P9 cards are NOT_EXECUTED.",
                "",
            ]
        ),
        encoding="utf-8",
    )


def _input_hashes() -> dict[str, str]:
    paths = [PARAMETERS_PATH, Path(__file__).resolve(), COVERAGE_PATH, SM_PATH]
    return {p.relative_to(PROJECT_ROOT).as_posix(): _sha256(p) for p in paths if p.is_file()}


def _write_provenance(params: dict[str, Any], input_hashes: dict[str, str]) -> None:
    outputs = [
        TRACE_PATH,
        SBOM_CSV_PATH,
        SBOM_JSON_PATH,
        UPDATE_PATH,
        ARTIFACT_PATH,
        MANIFEST_PATH,
        TRACE_DIR / "p11_traceability_audit.md",
        SECURITY_DIR / "p11_security_supply_chain_report.md",
        VERIFICATION_DIR / "p11_assurance_report.md",
        P11_DIR / "README.md",
        RESULTS_PATH,
        BOUNDARY_PATH,
    ]
    _write_json(
        PROVENANCE_PATH,
        {
            "schema_version": "1.0",
            "phase": "P11",
            "revision": "P11-RevA",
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
                "traceability": "P1 requirement set joined to P9 coverage; host-mapped, justified physical-only or unexplained.",
                "sbom": "Firmware sources, analysis generators and host/dev/hardware entries with SHA-256 where a file exists.",
                "update_verifier": "HMAC-SHA256 reference stand-in over canonical headers; signature, version, key, mode and hash checks.",
                "artifact_index": "P0-P10 phase files with whitelist extensions and exclusions, per-phase and overall SHA-256 digests.",
                "boundary": "Forbidden-token scan plus traceability, SBOM, crypto-claim, payload-gate and no-claim checks.",
                "limitations": "No target build, hardware secure boot, crypto validation, HIL, bench, chamber, EMC or flight.",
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


def main() -> int:
    params = _load_json(PARAMETERS_PATH)
    trace_rows, trace_summary = _traceability(params)
    sbom_rows, sbom_summary = _sbom(params)
    update_rows, update_summary = _verify(params)
    artifact_rows, artifact_summary = _artifact_index(params)
    boundary = _boundary(params, trace_summary, update_summary, sbom_summary)
    if not boundary["passes"]:
        raise SystemExit("P11 boundary scan failed")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    _write_csv(TRACE_PATH, trace_rows, list(trace_rows[0].keys()))
    _write_csv(SBOM_CSV_PATH, sbom_rows, list(sbom_rows[0].keys()))
    _write_json(
        SBOM_JSON_PATH,
        {
            "schema_version": "1.0",
            "phase": "P11",
            "revision": "P11-RevA",
            "status": "REFERENCE_INVENTORY_ONLY_NOT_SUPPLIER_QUALIFIED",
            "summary": sbom_summary,
            "components": sbom_rows,
        },
    )
    _write_csv(UPDATE_PATH, update_rows, list(update_rows[0].keys()))
    _write_csv(ARTIFACT_PATH, artifact_rows, ["phase", "path", "sha256", "bytes"])
    _write_json(BOUNDARY_PATH, boundary)
    manifest = {
        "schema_version": "1.0",
        "phase": "P11",
        "revision": "P11-RevA",
        "baseline_date": str(params["baseline_date"]),
        "status": STATUS,
        "disposition": DISPOSITION,
        "overall": OVERALL,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "flags": {
            "operational_release_authorized": False,
            "release_approved": False,
            "certification_claimed": False,
            "airworthiness_claimed": False,
            "compliance_claimed": False,
            "crypto_validation": False,
            "hardware_secure_boot_verified": False,
            "boot_time_measured": False,
            "physical_execution": "NOT_EXECUTED",
            "external_evidence": "NONE",
            "bench_or_field_evidence": "NONE",
        },
        "artifact_index": {
            "path": ARTIFACT_PATH.relative_to(PROJECT_ROOT).as_posix(),
            "sha256": _sha256(ARTIFACT_PATH),
            "entry_count": artifact_summary["entries"],
            "total_bytes": artifact_summary["total_bytes"],
            "index_digest_sha256": artifact_summary["index_digest_sha256"],
            "phase_digests": artifact_summary["phase_digests"],
            "phases": artifact_summary["phases"],
        },
        "summary": {
            "traceability_requirements": trace_summary["requirements"],
            "traceability_unexplained": trace_summary["unexplained"],
            "sbom_components": sbom_summary["components"],
            "update_envelopes": update_summary["envelopes"],
            "update_verification_rows": update_summary["verification_rows"],
            "artifact_index_entries": artifact_summary["entries"],
            "boundary_checks": boundary["checks_total"],
        },
    }
    _write_json(MANIFEST_PATH, manifest)
    _write_reports(params, trace_summary, sbom_summary, update_summary, boundary)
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
        "traceability_requirements": trace_summary["requirements"],
        "traceability_sys": trace_summary["sys"],
        "traceability_swr": trace_summary["swr"],
        "traceability_saf": trace_summary["saf"],
        "traceability_host_mapped": trace_summary["host_mapped"],
        "traceability_physical_only": trace_summary["physical_only"],
        "traceability_unexplained": trace_summary["unexplained"],
        "sbom_components": sbom_summary["components"],
        "sbom_hashed": sbom_summary["hashed"],
        "update_envelopes": update_summary["envelopes"],
        "update_verification_rows": update_summary["verification_rows"],
        "update_accepted_envelopes": update_summary["accepted_envelopes"],
        "update_rejected_envelopes": update_summary["rejected_envelopes"],
        "artifact_index_entries": artifact_summary["entries"],
        "artifact_index_total_bytes": artifact_summary["total_bytes"],
        "boundary_checks": len(boundary["checks"]),
        "boundary_checks_passed": boundary["checks_passed"],
        "boundary_pass": boundary["passes"],
        "forbidden_identifier_hits": boundary["forbidden_identifier_hits"],
    }
    results = {
        "schema_version": "1.0",
        "phase": "P11",
        "revision": "P11-RevA",
        "baseline_date": str(params["baseline_date"]),
        "overall": OVERALL,
        "status": STATUS,
        "disposition": DISPOSITION,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "scope": params["scope"],
        "safety_flags": params["safety"],
        "input_hashes": _input_hashes(),
        "summary": summary,
        "traceability": trace_summary,
        "sbom": sbom_summary,
        "update_verification": update_summary,
        "artifact_index": {
            key: artifact_summary[key]
            for key in (
                "entries",
                "total_bytes",
                "by_phase",
                "phase_digests",
                "index_digest_sha256",
            )
        },
        "release_manifest": {
            "path": MANIFEST_PATH.relative_to(PROJECT_ROOT).as_posix(),
            "sha256": _sha256(MANIFEST_PATH),
        },
        "boundary_scan": {
            "path": BOUNDARY_PATH.relative_to(PROJECT_ROOT).as_posix(),
            "passes": boundary["passes"],
            "checks_passed": boundary["checks_passed"],
            "checks_total": boundary["checks_total"],
            "forbidden_identifier_hits": boundary["forbidden_identifier_hits"],
            "payload_gate_machines": boundary["payload_gate_machines"],
            "bench_or_field_evidence": boundary["bench_or_field_evidence"],
        },
        "flags": {
            "operational_release_authorized": False,
            "airworthiness_claimed": False,
            "certification_claimed": False,
            "compliance_claimed": False,
            "crypto_validation": False,
            "hardware_secure_boot_verified": False,
            "boot_time_measured": False,
            "physical_execution": "NOT_EXECUTED",
            "external_evidence": "NONE",
            "bench_or_field_evidence": "NONE",
        },
    }
    _write_json(RESULTS_PATH, results)
    expected = params["expected_counts"]
    actual = {
        "traceability_requirements": trace_summary["requirements"],
        "sbom_components": sbom_summary["components"],
        "update_envelopes": update_summary["envelopes"],
        "boundary_checks": len(boundary["checks"]),
    }
    for key, value in actual.items():
        if int(expected[key]) != int(value):
            raise SystemExit(
                f"expected count mismatch for {key}: got {value}, expected {expected[key]}"
            )
    _write_provenance(params, _input_hashes())
    print(
        f"P11 analysis: traceability={trace_summary['requirements']} unexplained={trace_summary['unexplained']} sbom={sbom_summary['components']} update_envelopes={update_summary['envelopes']} update_rows={update_summary['verification_rows']} boundary={boundary['checks_passed']}/{boundary['checks_total']} overall={OVERALL}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
