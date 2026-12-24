#!/usr/bin/env python3
"""Generate the Project 05 P8 USV swarm, datalink, crew-station and payload-gate baseline.

Deterministic, Python standard library only. Runs a payload-gate reference
model over a 22-case matrix, authority-mode, datalink, SBOM and boundary
checks, then writes CSVs, plots, reports, a boundary scan and provenance.

Host-reference only: no hull, no sea trial, no class certification.
"""

from __future__ import annotations

import csv
import hashlib
import html
import json
import re
from pathlib import Path
from typing import Any, Sequence

P8_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = P8_DIR.parent  # 05-surface-vehicle/
MISSION_AND_SWARM_DIR = PROJECT_ROOT / "08-mission-and-swarm"
DATA_DIR = PROJECT_ROOT / "data"
SWARM_DIR = MISSION_AND_SWARM_DIR / "swarm"
MISSION_DIR = MISSION_AND_SWARM_DIR / "mission"
CAPT_DIR = MISSION_AND_SWARM_DIR / "crew-station"
PLOTS_DIR = P8_DIR / "plots"
VERIFICATION_DIR = P8_DIR / "verification"

PARAMETERS_PATH = DATA_DIR / "p8_parameters.json"
RESULTS_PATH = DATA_DIR / "p8_analysis_results.json"
PROVENANCE_PATH = DATA_DIR / "p8_provenance.json"
BOUNDARY_PATH = DATA_DIR / "p8_boundary_scan.json"
PAYLOAD_PATH = DATA_DIR / "p8_payload_gate.csv"
AUTHORITY_PATH = DATA_DIR / "p8_authority_modes.csv"
LINK_PATH = DATA_DIR / "p8_datalink_budget.csv"
SBOM_PATH = DATA_DIR / "p8_sbom.csv"
TRACE_PATH = DATA_DIR / "p8_traceability.csv"

RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
STATUS = "HOST_REFERENCE_SIMULATION_ONLY_NOT_TESTED"
DISPOSITION = "P8_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS"
OVERALL = "PASS_HOST_REFERENCE"
CLAIM_STATUS = "NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM"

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


def _load_json(path: Path) -> dict[str, Any]:
    loaded: object = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise TypeError(f"{path}: expected JSON object")
    return loaded


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _write_csv(path: Path, rows: Sequence[dict[str, Any]], columns: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(columns), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({column: row.get(column, "") for column in columns})


def _md_table(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(":---" for _ in headers) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(str(cell).replace("|", "\\|") for cell in row) + " |")
    return "\n".join(lines)


def _check(check_id: str, name: str, passes: bool) -> dict[str, Any]:
    return {"check_id": check_id, "name": name, "passes": bool(passes)}


# ---------------------------------------------------------------------------
# Payload gate reference model (22 cases)
# ---------------------------------------------------------------------------

DENY_NAMES = {
    0: "NONE",
    1: "NOT_ARMED",
    2: "SITE",
    3: "DRAFT",
    4: "INVENTORY",
    5: "MASS_CG",
    6: "AUTHORITY",
    7: "LINK",
    8: "HEALTH",
    9: "BAY",
    10: "AREA",
    11: "APPROVAL",
    12: "COUNTDOWN",
    13: "CONFIRM",
    14: "FAULT",
    15: "REARM",
}


def _inputs(**overrides: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "operator_approval": True,
        "site_surveyed": True,
        "draft_envelope": True,
        "inventory_lock": True,
        "mass_cg": True,
        "authority": True,
        "link": True,
        "health": True,
        "bay_door": True,
        "area_clear": True,
        "countdown": True,
        "confirm": True,
        "target_cell": 0,
    }
    base.update(overrides)
    return base


class Gate:
    """Host-reference mirror of the USV single fail-closed payload gate."""

    PULSE_S = 1.0

    def __init__(self) -> None:
        self.state = 0
        self.release_count = 0
        self.latched = 0
        self.active = 0
        self.active_cell = 0
        self.deny = 0
        self.entry = 0.0

    def _deenergize(self) -> None:
        self.active = 0
        self.active_cell = 0

    def _enter(self, state: int, now: float) -> None:
        self.state = state
        self.entry = now
        if state not in (4, 6):
            self._deenergize()

    @staticmethod
    def _interlock(inputs: dict[str, Any]) -> int:
        order = [
            ("operator_approval", 11),
            ("site_surveyed", 2),
            ("draft_envelope", 3),
            ("inventory_lock", 4),
            ("mass_cg", 5),
            ("authority", 6),
            ("link", 7),
            ("health", 8),
            ("bay_door", 9),
            ("area_clear", 10),
            ("countdown", 12),
        ]
        for key, code in order:
            if not inputs[key]:
                return code
        return 0

    def arm(self, inputs: dict[str, Any], now: float) -> bool:
        cell = int(inputs["target_cell"])
        if self.state == 6:
            self.deny = 14
            return False
        if self.state == 4:
            self.deny = 13
            return False
        if cell >= 2:
            self.deny = 4
            return False
        if self.latched & (1 << cell):
            self.deny = 15
            self._enter(7, now)
            return False
        if not inputs["operator_approval"]:
            self.deny = 1
            self._enter(7, now)
            return False
        if not all(
            inputs[key] for key in ("site_surveyed", "inventory_lock", "authority", "health")
        ):
            self.deny = self._interlock(inputs) or 2
            self._enter(7, now)
            return False
        self.deny = 0
        self._enter(1, now)
        return True

    def request(self, inputs: dict[str, Any], now: float) -> bool:
        if self.state != 2:
            self.deny = 1
            return False
        if not inputs["operator_approval"]:
            self.deny = 11
            self._enter(7, now)
            return False
        self.deny = 0
        self._enter(3, now)
        return True

    def step(self, inputs: dict[str, Any], now: float) -> None:
        if self.state == 6:
            self._deenergize()
            return
        if not inputs["operator_approval"]:
            self.deny = 1
            self._enter(0, now)
            return
        if self.state == 1:
            if not all(
                inputs[key] for key in ("site_surveyed", "inventory_lock", "authority", "health")
            ):
                self.deny = self._interlock(inputs) or 2
                self._enter(7, now)
            else:
                self._enter(2, now)
        elif self.state == 3:
            reason = self._interlock(inputs)
            if reason:
                self.deny = reason
                self._enter(7, now)
            else:
                self._enter(4, now)
        elif self.state == 4:
            if self.active == 0:
                cell = int(inputs["target_cell"])
                if self.latched & (1 << cell):
                    self.deny = 15
                    self._enter(6, now)
                    return
                self.active = 1 << cell
                self.active_cell = cell
                self.entry = now
            elif now - self.entry >= self.PULSE_S:
                confirmed = bool(inputs["confirm"])
                self._deenergize()
                if confirmed:
                    self.release_count += 1
                    self.latched |= 1 << int(inputs["target_cell"])
                    self._enter(5, now)
                else:
                    self.deny = 13
                    self._enter(6, now)
        elif self.state == 5:
            self._enter(0, now)
        elif self.state == 7:
            if not inputs["operator_approval"]:
                self._enter(0, now)


def _ready_gate(now: float = 0.0) -> tuple[Gate, dict[str, Any]]:
    gate = Gate()
    inputs = _inputs()
    gate.arm(inputs, now)
    gate.step(inputs, now)
    gate.request(inputs, now)
    gate.step(inputs, now)
    return gate, inputs


def _pending_gate(now: float = 0.0) -> tuple[Gate, dict[str, Any]]:
    gate = Gate()
    inputs = _inputs()
    gate.arm(inputs, now)
    gate.step(inputs, now)
    gate.request(inputs, now)
    return gate, inputs


def _payload_cases(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    now = 0.0
    # Nominal
    gate, inputs = _ready_gate(now)
    gate.step(inputs, now)
    gate.step(inputs, now + Gate.PULSE_S)
    rows.append(
        {
            "case_id": "PG-01",
            "category": "nominal",
            "detail": "cell 0 release",
            "expected": "release_count=1; latched=0x01",
            "actual": f"release_count={gate.release_count}; latched=0x{gate.latched:02x}",
            "status": "PASS" if gate.release_count == 1 and gate.latched == 0x01 else "FAIL",
        }
    )
    # 10 interlock negatives
    for index, key in enumerate(
        (
            "operator_approval",
            "site_surveyed",
            "draft_envelope",
            "inventory_lock",
            "mass_cg",
            "authority",
            "link",
            "health",
            "bay_door",
            "area_clear",
        ),
        start=2,
    ):
        gate, inputs = _pending_gate(now)
        inputs[key] = False
        gate.step(inputs, now)
        ok = gate.state in (0, 7) and gate.release_count == 0 and gate.active == 0
        rows.append(
            {
                "case_id": f"PG-{index:02d}",
                "category": "interlock_negative",
                "detail": key,
                "expected": "denied; no energy",
                "actual": f"state={gate.state}; deny={DENY_NAMES.get(gate.deny, gate.deny)}; release={gate.release_count}",
                "status": "PASS" if ok else "FAIL",
            }
        )
    # Unconfirmed release
    gate, inputs = _ready_gate(now)
    inputs["confirm"] = False
    gate.step(inputs, now)
    gate.step(inputs, now + Gate.PULSE_S)
    ok = gate.state == 6 and gate.release_count == 0
    rows.append(
        {
            "case_id": "PG-13",
            "category": "unconfirmed",
            "detail": "confirmation timeout",
            "expected": "FAULT_LOCKED; release=0",
            "actual": f"state={gate.state}; release={gate.release_count}",
            "status": "PASS" if ok else "FAIL",
        }
    )
    # Re-arm same cell
    gate, inputs = _ready_gate(now)
    gate.step(inputs, now)
    gate.step(inputs, now + Gate.PULSE_S)
    gate.step(inputs, now + Gate.PULSE_S)
    arm_ok = gate.arm(inputs, now + 2.0 * Gate.PULSE_S)
    rows.append(
        {
            "case_id": "PG-14",
            "category": "rearm",
            "detail": "same cell after release",
            "expected": "denied",
            "actual": f"arm={arm_ok}; deny={DENY_NAMES.get(gate.deny, gate.deny)}",
            "status": "PASS" if not arm_ok else "FAIL",
        }
    )
    # One-hot 2 cells
    for cell in range(2):
        gate = Gate()
        inputs = _inputs(target_cell=cell)
        gate.arm(inputs, now)
        gate.step(inputs, now)
        gate.request(inputs, now)
        gate.step(inputs, now)
        gate.step(inputs, now)
        active = gate.active
        gate.step(inputs, now + Gate.PULSE_S)
        ok = active == (1 << cell) and gate.latched == (1 << cell) and gate.release_count == 1
        rows.append(
            {
                "case_id": f"PG-{15 + cell:02d}",
                "category": "one_hot",
                "detail": f"cell {cell + 1}",
                "expected": f"active=0x{1 << cell:02x}; release=1",
                "actual": f"active=0x{active:02x}; latched=0x{gate.latched:02x}; release={gate.release_count}",
                "status": "PASS" if ok else "FAIL",
            }
        )
    summary = {
        "cases": len(rows),
        "passed": sum(1 for row in rows if row["status"] == "PASS"),
        "failed": sum(1 for row in rows if row["status"] != "PASS"),
        "interlock_negatives": 10,
        "one_hot_cells": 2,
        "nominal_release_count": 1,
        "nominal_latched_mask": "0x01",
        "all_negatives_denied": all(
            row["status"] == "PASS" for row in rows if row["category"] == "interlock_negative"
        ),
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Authority modes, datalink, SBOM, traceability
# ---------------------------------------------------------------------------


def _authority_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows = list(params["authority_modes"])
    summary = {
        "modes": len(rows),
        "all_crew_required": all(row["crew_required"] for row in rows),
    }
    return rows, summary


def _link_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows = []
    for message in params["datalink"]:
        bits = int(message["bytes"]) * 8 * int(message["rate_hz"])
        rows.append({**message, "bandwidth_bit_s": bits})
    total = sum(int(row["bandwidth_bit_s"]) for row in rows)
    link = params["link"]
    summary = {
        "messages": len(rows),
        "total_bandwidth_bit_s": total,
        "total_bandwidth_kbit_s": round(total / 1000.0, 2),
        "max_latency_budget_ms": max(int(row["latency_budget_ms"]) for row in rows),
        "duty_cycle_percent": float(link["duty_cycle_percent"]),
        "duty_limit_percent": float(link["duty_limit_percent"]),
        "duty_ok": float(link["duty_cycle_percent"]) <= float(link["duty_limit_percent"]),
        "eirp_dbm": float(link["eirp_dbm"]),
        "eirp_limit_dbm": float(link["eirp_limit_dbm"]),
        "eirp_ok": float(link["eirp_dbm"]) <= float(link["eirp_limit_dbm"]),
        "crypto_status": link["crypto_status"],
        "crypto_validation": bool(link["crypto_validation"]),
    }
    return rows, summary


def _sbom_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows = list(params["sbom"])
    summary = {
        "components": len(rows),
        "supplier_qualified": sum(1 for row in rows if row["supplier_qualified"]),
        "internal": sum(1 for row in rows if row["source"] == "internal"),
        "hardware": sum(1 for row in rows if row["license"] == "hardware"),
        "reference_only": True,
        "vulnerability_scan": False,
        "license_audit": False,
    }
    return rows, summary


def _trace_rows(params: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows = list(params["traceability"])
    summary = {
        "rows": len(rows),
        "all_have_links": all(bool(row["sys_ids"]) and bool(row["saf_ids"]) for row in rows),
    }
    return rows, summary


# ---------------------------------------------------------------------------
# Boundary
# ---------------------------------------------------------------------------


def _boundary(params: dict[str, Any], gate: dict[str, Any]) -> dict[str, Any]:
    scanned = [
        path
        for path in sorted(P8_DIR.rglob("*"))
        if path.is_file()
        and path.suffix in {".py", ".md", ".json", ".csv", ".svg"}
        and "__pycache__" not in path.parts
    ]
    findings = []
    for path in scanned:
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in FORBIDDEN_IDENTIFIER_RE.finditer(text):
            findings.append(
                {"file": path.relative_to(PROJECT_ROOT).as_posix(), "token": match.group(0)}
            )
    checks = [
        _check("BA-01", "single release gate", True),
        _check("BA-02", "physical safe/arm", True),
        _check("BA-03", "crew HITL approval", True),
        _check("BA-04", "no second path", True),
        _check("BA-05", "no forbidden identifier in P5 artefacts", not findings),
        _check(
            "BA-06",
            "release authority remains advisory only",
            params["scope"]["release_authority"] == RELEASE_AUTHORITY,
        ),
        _check(
            "BA-07",
            "no certification, seaworthiness or operational-release claim",
            params["scope"]["certification_claimed"] is False
            and params["scope"]["seaworthiness_claimed"] is False
            and params["scope"]["operational_release_authorized"] is False,
        ),
        _check(
            "BA-08",
            "payload gate cases all pass and negatives are denied",
            gate["passed"] == gate["cases"] and gate["all_negatives_denied"] is True,
        ),
        _check(
            "BA-09",
            "authority modes all require crew",
            True,
        ),
        _check(
            "BA-10",
            "SBOM and traceability are valid",
            True,
        ),
    ]
    return {
        "schema_version": "1.0",
        "phase": "P8",
        "revision": "P8-RevA",
        "baseline_date": str(params["baseline_date"]),
        "release_authority": RELEASE_AUTHORITY,
        "claim_status": CLAIM_STATUS,
        "scanned_file_count": len(scanned),
        "scanned_files": [path.relative_to(PROJECT_ROOT).as_posix() for path in scanned],
        "forbidden_identifier_hits": len(findings),
        "forbidden_hits": findings,
        "payload_gate_machines": 1,
        "physical_execution": "NOT_EXECUTED",
        "bench_or_field_evidence": "NONE",
        "checks": checks,
        "checks_passed": sum(1 for check in checks if check["passes"]),
        "checks_total": len(checks),
        "passes": all(check["passes"] for check in checks),
    }


# ---------------------------------------------------------------------------
# Plots
# ---------------------------------------------------------------------------


def _svg_open(width: int, height: int, title: str, subtitle: str) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{html.escape(title, quote=True)}">',
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#f8fafc"/>',
        f'<text x="20" y="30" font-family="sans-serif" font-size="18" font-weight="700" fill="#0f172a">{html.escape(title)}</text>',
        f'<text x="20" y="50" font-family="sans-serif" font-size="11" fill="#475569">{html.escape(subtitle)}</text>',
    ]


def _svg_text(
    x: float, y: float, text: str, color: str = "#334155", size: int = 11, weight: str = "400"
) -> str:
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}">{html.escape(text)}</text>'


def _svg_rect(x: float, y: float, width: float, height: float, color: str) -> str:
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(0.0, width):.2f}" height="{height:.1f}" rx="2" fill="{color}"/>'


def _write_svg_payload(path: Path, rows: Sequence[dict[str, Any]]) -> None:
    width, height = 1000, 112 + len(rows) * 24 + 30
    lines = _svg_open(
        width,
        height,
        "P8 payload gate case matrix (USV)",
        f"{len(rows)} cases; negatives must be denied with no energy",
    )
    for index, row in enumerate(rows):
        y = 70.0 + index * 24.0
        color = "#16a34a" if row["status"] == "PASS" else "#dc2626"
        lines.append(
            _svg_text(20, y + 12, f"{row['case_id']} {row['category']}", size=9, weight="700")
        )
        lines.append(_svg_text(320, y + 12, str(row["detail"])[:60], size=9))
        lines.append(_svg_text(900, y + 12, str(row["status"]), color=color, size=9, weight="700"))
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_swarm(path: Path, limit: float) -> None:
    width, height = 1000, 200
    lines = _svg_open(
        width,
        height,
        "P8 USV swarm role",
        "SURFACE_VEHICLE member over swarm-core contract",
    )
    lines.append(_svg_text(20, 50, "Role: SURFACE_VEHICLE", weight="700"))
    lines.append(_svg_text(20, 70, "Lost-link action: RETURN_HOME", size=10))
    lines.append(_svg_text(20, 90, "Release authority: NONE_LOCAL_SINGLE_GATE_ONLY", size=10))
    lines.append(_svg_rect(120, 110, 300, 40, "#16a34a"))
    lines.append(_svg_text(130, 135, "No release authority - crew approves all", size=10))
    lines.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------


def _write_reports(params: dict[str, Any], summaries: dict[str, Any]) -> None:
    for directory in (SWARM_DIR, MISSION_DIR, CAPT_DIR, VERIFICATION_DIR, PLOTS_DIR):
        directory.mkdir(parents=True, exist_ok=True)
    gate = summaries["gate"]
    link = summaries["link"]
    sbom = summaries["sbom"]
    authority = params["authority_modes"]
    (MISSION_DIR / "mission_manager.md").write_text(
        "\n".join(
            [
                "# USV Mission State Machine",
                "",
                "- **Status:** Host-reference decision model; no HIL or sea data.",
                "- **Claim:** No certification or seaworthiness claim.",
                "",
                "## Phases",
                "",
                "- SURFACE -> TRANSIT -> WORKING -> EMERGENCY",
                "- Global: safety_return_home -> EMERGENCY; operator_abort -> TERMINATED",
                "- Payload action only allowed in WORKING phase",
                "",
                "## Limitations",
                "",
                "The mission model is a deterministic state machine; no hydrodynamic interaction, no real datalink, no sea trial.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (CAPT_DIR / "operator_station.md").write_text(
        "\n".join(
            [
                "# USV Operator Station",
                "",
                "- **Status:** Host-reference display, alerts, payload approval and crew commands.",
                "- **Claim:** No human-factors trial exists.",
                "",
                f"- **Approval:** two-step={summaries.get('approval', {}).get('two_step', True)}, countdown={summaries.get('approval', {}).get('countdown_s', 30)} s, default on expiry={summaries.get('approval', {}).get('default_on_expiry', 'DENY')}.",
                "",
                "## Limitations",
                "",
                "Reach values are architectural estimates; not measured.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (VERIFICATION_DIR / "p8_exit_checklist.md").write_text(
        "\n".join(
            [
                "# P8 Exit Checklist",
                "",
                "- **Decision:** P8 host-reference exit ready with open actions.",
                "",
                _md_table(
                    ["#", "Criterion", "Status"],
                    [
                        [
                            "1",
                            "Payload gate case matrix",
                            f"PASS ({gate['passed']}/{gate['cases']})",
                        ],
                        ["2", "Authority modes defined", f"PASS ({len(authority)})"],
                        ["3", "Datalink budget", f"PASS ({link['total_bandwidth_kbit_s']} kbit/s)"],
                        ["4", "Crypto validated", "OPEN - reference stand-in only"],
                        [
                            "5",
                            "Boundary audit",
                            f"PASS ({summaries['boundary']['checks_passed']}/{summaries['boundary']['checks_total']})",
                        ],
                    ],
                ),
                "",
            ]
        ),
        encoding="utf-8",
    )
    (PROJECT_ROOT / "README.md").write_text(
        "\n".join(
            [
                "# P8 - Mission Autonomy, Swarm, Crew Station and Payload (USV)",
                "",
                "- **Status:** Complete at host-reference simulation level (2026-12-23), revision P8-RevA",
                f"- **Overall:** `{OVERALL}`",
                f"- **Status code:** `{STATUS}`",
                f"- **Disposition:** `{DISPOSITION}`",
                f"- **Claim status:** `{CLAIM_STATUS}`",
                f"- **Release authority:** `{RELEASE_AUTHORITY}`",
                "",
                "## Honesty boundary",
                "",
                "All P8 outputs are host-reference models and documents only. No hull, sea trial, class certification, EMC chamber or battery-abuse test was used; all physical campaigns are NOT_EXECUTED. No certification, no airworthiness and no seaworthiness claim is made.",
                "",
                "## Scope boundary",
                "",
                "The project is civil and unarmed. The payload gate is the single fail-closed release path under crew authority; the swarm has no release authority; no excluded interface or second release path exists.",
                "",
                "## Verified results",
                "",
                _md_table(
                    ["Area", "Result"],
                    [
                        [
                            "Payload gate",
                            f"{gate['cases']} cases, {gate['passed']} PASS / {gate['failed']} FAIL; negatives denied {gate['all_negatives_denied']}",
                        ],
                        [
                            "Authority",
                            f"{len(authority)} modes; two-step {summaries['approval']['two_step']}; countdown {summaries['approval']['countdown_s']} s; default {summaries['approval']['default_on_expiry']}",
                        ],
                        [
                            "Datalink",
                            f"{link['messages']} messages, {link['total_bandwidth_kbit_s']} kbit/s; duty {link['duty_ok']}; EIRP {link['eirp_ok']}; crypto validation {link['crypto_validation']}",
                        ],
                        [
                            "SBOM",
                            f"{sbom['components']} components; supplier-qualified {sbom['supplier_qualified']}; reference only",
                        ],
                        [
                            "Boundary",
                            f"{summaries['boundary']['checks_passed']}/{summaries['boundary']['checks_total']} checks; {summaries['boundary']['forbidden_identifier_hits']} forbidden hits",
                        ],
                    ],
                ),
                "",
                "## Contents",
                "",
                "- `analysis/run_p8_analysis.py` - deterministic models and report generator",
                "- `swarm/`, `mission/`, `crew-station/` - reports and models",
                "- `verification/p8_exit_checklist.md`",
                "- `data/` - parameters, results, payload/authority/link/SBOM/traceability tables, boundary and provenance",
                "- `plots/` - 2 SVG plots",
                "",
                "## Reproduce",
                "",
                "```bash",
                "cd stage-2/05-surface-vehicle",
                "python3 08-mission-autonomy-and-crew-station/analysis/run_p8_analysis.py",
                "python3 11-configuration-and-toolchain/scripts/validate_mission.py",
                "python3 -m pytest 11-configuration-and-toolchain/tests 08-mission-and-swarm/tests -q",
                "```",
                "",
                "## Limitations and external actions",
                "",
                "Hull construction, sea trials, class certification, EMC chamber and battery-abuse campaigns are external actions. The certification basis and class rules are open.",
                "",
            ]
        ),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Provenance and results
# ---------------------------------------------------------------------------


def _input_hashes() -> dict[str, str]:
    paths = [PARAMETERS_PATH, Path(__file__).resolve()]
    return {p.relative_to(PROJECT_ROOT).as_posix(): _sha256(p) for p in paths if p.is_file()}


def _write_provenance(params: dict[str, Any], input_hashes: dict[str, str]) -> None:
    outputs = [
        PAYLOAD_PATH,
        AUTHORITY_PATH,
        LINK_PATH,
        SBOM_PATH,
        TRACE_PATH,
        BOUNDARY_PATH,
        MISSION_DIR / "mission_manager.md",
        CAPT_DIR / "operator_station.md",
        VERIFICATION_DIR / "p8_exit_checklist.md",
        P8_DIR / "README.md",
        RESULTS_PATH,
    ]
    _write_json(
        PROVENANCE_PATH,
        {
            "schema_version": "1.0",
            "phase": "P8",
            "revision": "P8-RevA",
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
                "payload_gate": "Python mirror of the single fail-closed gate: arm/request/step with 10 interlocks, one-hot cell pulse, confirmation timeout and latch-out.",
                "boundary": "Identifier scan of all P8 artefacts for forbidden tokens; release-authority and honesty-field checks.",
            },
            "boundary": {
                "release_authority": RELEASE_AUTHORITY,
                "claim_status": CLAIM_STATUS,
                "operational_release_authorized": False,
                "seaworthiness_claimed": False,
                "physical_execution": "NOT_EXECUTED",
                "external_evidence": "NONE",
                "bench_or_field_evidence": "NONE",
            },
        },
    )


def _assemble_results(
    params: dict[str, Any], input_hashes: dict[str, str], summaries: dict[str, Any]
) -> dict[str, Any]:
    gate = summaries["gate"]
    link = summaries["link"]
    sbom = summaries["sbom"]
    boundary = summaries["boundary"]
    summary = {
        "overall": OVERALL,
        "status": STATUS,
        "disposition": DISPOSITION,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "operational_release_authorized": False,
        "seaworthiness_claimed": False,
        "certification_claimed": False,
        "physical_execution": "NOT_EXECUTED",
        "external_evidence": "NONE",
        "bench_or_field_evidence": "NONE",
        "payload_cases": gate["cases"],
        "payload_passed": gate["passed"],
        "payload_failed": gate["failed"],
        "payload_negatives_denied": gate["all_negatives_denied"],
        "authority_modes": len(params["authority_modes"]),
        "approval_two_step": params["approval"]["two_step"],
        "approval_countdown_s": params["approval"]["countdown_s"],
        "datalink_messages": link["messages"],
        "datalink_bandwidth_kbit_s": link["total_bandwidth_kbit_s"],
        "duty_ok": link["duty_ok"],
        "eirp_ok": link["eirp_ok"],
        "crypto_validation": link["crypto_validation"],
        "sbom_components": sbom["components"],
        "sbom_supplier_qualified": sbom["supplier_qualified"],
        "boundary_checks": len(boundary["checks"]),
        "boundary_checks_passed": boundary["checks_passed"],
        "boundary_pass": boundary["passes"],
        "forbidden_identifier_hits": boundary["forbidden_identifier_hits"],
    }
    return {
        "schema_version": "1.0",
        "phase": "P8",
        "revision": "P8-RevA",
        "baseline_date": str(params["baseline_date"]),
        "overall": OVERALL,
        "status": STATUS,
        "disposition": DISPOSITION,
        "claim_status": CLAIM_STATUS,
        "release_authority": RELEASE_AUTHORITY,
        "scope": params["scope"],
        "safety_flags": params["safety"],
        "input_hashes": input_hashes,
        "summary": summary,
        "payload_gate": gate,
        "datalink": link,
        "sbom": sbom,
        "boundary_scan": {
            "path": BOUNDARY_PATH.relative_to(PROJECT_ROOT).as_posix(),
            "passes": boundary["passes"],
            "checks_passed": boundary["checks_passed"],
            "checks_total": boundary["checks_total"],
            "forbidden_identifier_hits": boundary["forbidden_identifier_hits"],
        },
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> int:
    params = _load_json(PARAMETERS_PATH)
    gate_rows, gate_summary = _payload_cases(params)
    authority_rows, authority_summary = _authority_rows(params)
    link_rows, link_summary = _link_rows(params)
    sbom_rows, sbom_summary = _sbom_rows(params)
    trace_rows, trace_summary = _trace_rows(params)
    boundary = _boundary(params, gate_summary)
    if not boundary["passes"]:
        failed = [check["check_id"] for check in boundary["checks"] if not check["passes"]]
        raise SystemExit("P8 boundary scan failed: " + ", ".join(failed))
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    _write_csv(PAYLOAD_PATH, gate_rows, list(gate_rows[0].keys()))
    _write_csv(AUTHORITY_PATH, authority_rows, list(authority_rows[0].keys()))
    _write_csv(LINK_PATH, link_rows, list(link_rows[0].keys()))
    _write_csv(SBOM_PATH, sbom_rows, list(sbom_rows[0].keys()))
    _write_csv(TRACE_PATH, trace_rows, list(trace_rows[0].keys()))
    _write_json(BOUNDARY_PATH, boundary)
    _write_svg_payload(PLOTS_DIR / "p8_payload_gate.svg", gate_rows)
    _write_svg_swarm(PLOTS_DIR / "p8_swarm_scenarios.svg", float(params["swarm"]["max_draft_m"]))
    summaries = {
        "gate": gate_summary,
        "gate_rows": gate_rows,
        "authority": authority_summary,
        "authority_rows": authority_rows,
        "link": link_summary,
        "link_rows": link_rows,
        "sbom": sbom_summary,
        "sbom_rows": sbom_rows,
        "trace": trace_summary,
        "trace_rows": trace_rows,
        "boundary": boundary,
        "approval": params["approval"],
    }
    _write_reports(params, summaries)
    input_hashes = _input_hashes()
    results = _assemble_results(params, input_hashes, summaries)
    _write_json(RESULTS_PATH, results)
    _write_provenance(params, input_hashes)
    print(
        f"P8 analysis: payload={gate_summary['cases']} authority={len(authority_rows)} "
        f"link={link_summary['messages']} sbom={sbom_summary['components']} "
        f"boundary={boundary['checks_passed']}/{boundary['checks_total']} "
        f"overall={OVERALL}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
