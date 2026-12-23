#!/usr/bin/env python3
"""P10 safety and security analysis for the industrial survey AUV.

Deterministic, standard-library-only reference analysis. It reads
``data/p10_parameters.json`` and the SAF requirements baseline, then writes the
P10 CSV tables, ``data/p10_results.json``, ``analysis/p10_safety_case.md`` and
``verification/p10_report.md``. The process exits non-zero when a check fails.

This is host-reference assurance work only: no certification, class approval or
seaworthiness claim is made, and release is not authorized.
"""

from __future__ import annotations

import csv
import hashlib
import io
import itertools
import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

MODULE_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = MODULE_DIR.parent
DATA_DIR = MODULE_DIR / "data"
ANALYSIS_DIR = MODULE_DIR / "analysis"
VERIFICATION_DIR = MODULE_DIR / "verification"
PARAMS_PATH = DATA_DIR / "p10_parameters.json"
RESULTS_PATH = DATA_DIR / "p10_results.json"
FMEA_CSV = DATA_DIR / "p10_fmea.csv"
FTA_CSV = DATA_DIR / "p10_fta_summary.csv"
THREAT_CSV = DATA_DIR / "p10_threat_model.csv"
COMPLIANCE_CSV = DATA_DIR / "p10_compliance_roadmap.csv"
CHECKLIST_CSV = DATA_DIR / "p10_release_checklist.csv"
SAFETY_CASE_PATH = ANALYSIS_DIR / "p10_safety_case.md"
REPORT_PATH = VERIFICATION_DIR / "p10_report.md"
SAFETY_REQS_PATH = (
    PROJECT_DIR / "01-requirements" / "safety-requirements" / "safety_requirements.md"
)

SUBSYSTEMS: tuple[str, ...] = (
    "01-mechanical",
    "02-hydrodynamics",
    "03-pressure-sealing",
    "04-propulsion",
    "05-power",
    "06-electronics",
    "07-embedded-software",
    "08-navigation",
    "09-guidance-control",
    "10-autonomy",
    "11-communication",
    "12-safety-verification",
)

FMEA_COLUMNS: tuple[str, ...] = (
    "id",
    "subsystem",
    "failure_mode",
    "effect",
    "severity",
    "occurrence",
    "detection",
    "rpn",
    "mitigation",
    "residual_severity",
    "residual_occurrence",
    "residual_detection",
    "residual_rpn",
    "residual_band",
    "requirement_id",
    "external_validation_required",
)

FTA_COLUMNS: tuple[str, ...] = (
    "tree_id",
    "top_event",
    "rank",
    "cut_set",
    "order",
    "cut_set_probability",
    "tree_top_probability",
    "tree_rare_event_approximation",
    "tree_order_1_count",
    "tree_min_order",
)

THREAT_COLUMNS: tuple[str, ...] = (
    "id",
    "stride_category",
    "threat",
    "asset",
    "attack_vector",
    "initial_band",
    "mitigation",
    "residual_band",
    "external_validation_required",
    "related_requirement",
)

COMPLIANCE_COLUMNS: tuple[str, ...] = (
    "id",
    "standard",
    "area",
    "applicability",
    "status",
    "evidence",
    "external_gap",
    "certification_claim",
    "next_action",
    "priority",
)

CHECKLIST_COLUMNS: tuple[str, ...] = (
    "id",
    "item",
    "category",
    "status",
    "evidence",
    "blocking",
    "note",
)

SAF_RE = re.compile(r"SAF-\d{3}")
EXPR_TOKEN_RE = re.compile(r"\s*([A-Za-z][A-Za-z0-9_-]*|[()&|])")

HONESTY_SENTENCE = (
    "No certification, class approval or seaworthiness claim is made; release is not authorized."
)


# ---------------------------------------------------------------------------
# Generic helpers
# ---------------------------------------------------------------------------


def _round(value: float, digits: int = 3) -> float:
    return round(float(value), digits)


def _fmt(value: float, digits: int = 2) -> str:
    return f"{value:.{digits}f}"


def _sci(value: float) -> str:
    return f"{value:.3e}"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _check(check_id: str, name: str, passes: bool, detail: str) -> dict[str, Any]:
    return {
        "id": check_id,
        "name": name,
        "passes": bool(passes),
        "required": True,
        "detail": detail,
    }


def _table(headers: list[str], rows: list[list[str]]) -> list[str]:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(":---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    return lines


def _load_params() -> dict[str, Any]:
    raw: object = json.loads(PARAMS_PATH.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise SystemExit(f"{PARAMS_PATH} must contain a JSON object")
    return raw


def _as_dict(params: dict[str, Any], key: str) -> dict[str, Any]:
    value: object = params[key]
    if not isinstance(value, dict):
        raise SystemExit(f"{key} must be a JSON object")
    return value


def _as_list(params: dict[str, Any], key: str) -> list[dict[str, Any]]:
    value: object = params[key]
    if not isinstance(value, list) or not value:
        raise SystemExit(f"{key} must be a non-empty list")
    rows: list[dict[str, Any]] = []
    for item in value:
        if not isinstance(item, dict):
            raise SystemExit(f"each {key} item must be a JSON object")
        rows.append(item)
    return rows


def _csv_text(columns: tuple[str, ...], rows: list[dict[str, Any]]) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=list(columns), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({column: row.get(column, "") for column in columns})
    return buffer.getvalue()


def _write_csv(path: Path, columns: tuple[str, ...], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_csv_text(columns, rows), encoding="utf-8")


def _parse_csv_rows(text: str) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for raw in csv.DictReader(io.StringIO(text)):
        rows.append({key: "" if value is None else str(value) for key, value in raw.items()})
    return rows


# ---------------------------------------------------------------------------
# SAF baseline
# ---------------------------------------------------------------------------


def _parse_saf_requirements(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        raise SystemExit(f"safety requirements file not found: {path}")
    rows: list[dict[str, str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if len(cells) < 4 or SAF_RE.fullmatch(cells[0]) is None:
            continue
        rows.append(
            {
                "id": cells[0],
                "requirement": cells[1],
                "category": cells[2],
                "verification": cells[3],
            }
        )
    if not rows:
        raise SystemExit(f"no SAF requirements parsed from {path}")
    return rows


# ---------------------------------------------------------------------------
# FMEA
# ---------------------------------------------------------------------------


def _rpn_bands(params: dict[str, Any]) -> list[dict[str, Any]]:
    bands = _as_dict(params, "bands")
    raw: object = bands["rpn"]
    if not isinstance(raw, list) or not raw:
        raise SystemExit("bands.rpn must be a non-empty list")
    rows: list[dict[str, Any]] = []
    for item in raw:
        if not isinstance(item, dict):
            raise SystemExit("each bands.rpn item must be a JSON object")
        rows.append(item)
    return sorted(rows, key=lambda item: int(item["max"]))


def _threat_bands(params: dict[str, Any]) -> list[str]:
    bands = _as_dict(params, "bands")
    raw: object = bands["threat"]
    if not isinstance(raw, list) or not raw:
        raise SystemExit("bands.threat must be a non-empty list")
    return [str(item) for item in raw]


def _band_for(value: int, bands: list[dict[str, Any]]) -> str:
    for band in bands:
        if value <= int(band["max"]):
            return str(band["band"])
    return str(bands[-1]["band"])


def _build_fmea(params: dict[str, Any], bands: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for raw in _as_list(params, "fmea"):
        severity = int(raw["severity"])
        occurrence = int(raw["occurrence"])
        detection = int(raw["detection"])
        residual_severity = int(raw["residual_severity"])
        residual_occurrence = int(raw["residual_occurrence"])
        residual_detection = int(raw["residual_detection"])
        rpn = severity * occurrence * detection
        residual_rpn = residual_severity * residual_occurrence * residual_detection
        rows.append(
            {
                "id": str(raw["id"]),
                "subsystem": str(raw["subsystem"]),
                "failure_mode": str(raw["failure_mode"]),
                "failure_mode_key": str(raw["failure_mode_key"]),
                "effect": str(raw["effect"]),
                "severity": severity,
                "occurrence": occurrence,
                "detection": detection,
                "rpn": rpn,
                "mitigation": str(raw["mitigation"]),
                "residual_severity": residual_severity,
                "residual_occurrence": residual_occurrence,
                "residual_detection": residual_detection,
                "residual_rpn": residual_rpn,
                "residual_band": _band_for(residual_rpn, bands),
                "requirement_id": str(raw["requirement_id"]),
                "external_validation_required": bool(raw["external_validation_required"]),
            }
        )
    return rows


def _fmea_summary(rows: list[dict[str, Any]], bands: list[dict[str, Any]]) -> dict[str, Any]:
    initial_bands = [_band_for(int(row["rpn"]), bands) for row in rows]
    residual_bands = [str(row["residual_band"]) for row in rows]
    band_names = [str(band["band"]) for band in bands]
    return {
        "rows": len(rows),
        "subsystems": len({str(row["subsystem"]) for row in rows}),
        "requirements": len({str(row["requirement_id"]) for row in rows}),
        "initial_band_counts": {name: initial_bands.count(name) for name in band_names},
        "residual_band_counts": {name: residual_bands.count(name) for name in band_names},
        "initial_critical": initial_bands.count("CRITICAL"),
        "residual_high": residual_bands.count("HIGH"),
        "residual_critical": residual_bands.count("CRITICAL"),
        "max_initial_rpn": max(int(row["rpn"]) for row in rows),
        "max_residual_rpn": max(int(row["residual_rpn"]) for row in rows),
        "external_validation_required": sum(
            1 for row in rows if bool(row["external_validation_required"])
        ),
    }


def _fmea_coverage(rows: list[dict[str, Any]], saf_ids: list[str]) -> dict[str, Any]:
    by_requirement: dict[str, list[str]] = {saf_id: [] for saf_id in saf_ids}
    by_subsystem: dict[str, list[str]] = {subsystem: [] for subsystem in SUBSYSTEMS}
    for row in rows:
        requirement = str(row["requirement_id"])
        subsystem = str(row["subsystem"])
        by_requirement.setdefault(requirement, []).append(str(row["id"]))
        by_subsystem.setdefault(subsystem, []).append(str(row["id"]))
    return {
        "by_requirement": {key: by_requirement[key] for key in sorted(by_requirement)},
        "by_subsystem": {key: by_subsystem[key] for key in sorted(by_subsystem)},
    }


# ---------------------------------------------------------------------------
# Fault-tree model: boolean expression, exact cut sets, exact probability
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Expr:
    """Boolean fault-tree expression node."""

    op: str
    name: str = ""
    left: Expr | None = None
    right: Expr | None = None


def _event(name: str) -> Expr:
    return Expr(op="event", name=name)


def _const(value: bool) -> Expr:
    return Expr(op="const", name="TRUE" if value else "FALSE")


def _true() -> Expr:
    return _const(True)


def _false() -> Expr:
    return _const(False)


def _left(expr: Expr) -> Expr:
    if expr.left is None:
        raise SystemExit("malformed expression: missing left operand")
    return expr.left


def _right(expr: Expr) -> Expr:
    if expr.right is None:
        raise SystemExit("malformed expression: missing right operand")
    return expr.right


def _and(left: Expr, right: Expr) -> Expr:
    if left.op == "const":
        return right if left.name == "TRUE" else _false()
    if right.op == "const":
        return left if right.name == "TRUE" else _false()
    return Expr(op="and", left=left, right=right)


def _or(left: Expr, right: Expr) -> Expr:
    if left.op == "const":
        return _true() if left.name == "TRUE" else right
    if right.op == "const":
        return _true() if right.name == "TRUE" else left
    return Expr(op="or", left=left, right=right)


def _tokenize(text: str) -> list[str]:
    tokens: list[str] = []
    position = 0
    stripped = text.strip()
    while position < len(stripped):
        match = EXPR_TOKEN_RE.match(stripped, position)
        if match is None:
            raise SystemExit(f"invalid FTA expression near {stripped[position : position + 20]!r}")
        tokens.append(match.group(1))
        position = match.end()
    if not tokens:
        raise SystemExit("empty FTA expression")
    return tokens


class _ExpressionParser:
    def __init__(self, tokens: list[str]) -> None:
        self._tokens = tokens
        self._position = 0

    def parse(self) -> Expr:
        expr = self._parse_or()
        if self._position != len(self._tokens):
            raise SystemExit(f"unexpected token {self._tokens[self._position]!r}")
        return expr

    def _peek(self) -> str | None:
        if self._position < len(self._tokens):
            return self._tokens[self._position]
        return None

    def _parse_or(self) -> Expr:
        expr = self._parse_and()
        while self._peek() == "|":
            self._position += 1
            expr = _or(expr, self._parse_and())
        return expr

    def _parse_and(self) -> Expr:
        expr = self._parse_atom()
        while self._peek() == "&":
            self._position += 1
            expr = _and(expr, self._parse_atom())
        return expr

    def _parse_atom(self) -> Expr:
        token = self._peek()
        if token is None:
            raise SystemExit("unexpected end of FTA expression")
        if token == "(":
            self._position += 1
            expr = self._parse_or()
            if self._peek() != ")":
                raise SystemExit("missing closing parenthesis in FTA expression")
            self._position += 1
            return expr
        if re.match(r"[A-Za-z]", token):
            self._position += 1
            return _event(token)
        raise SystemExit(f"unexpected token {token!r} in FTA expression")


def _parse_expression(text: str) -> Expr:
    return _ExpressionParser(_tokenize(text)).parse()


def _eval(expr: Expr, failed: frozenset[str]) -> bool:
    if expr.op == "const":
        return expr.name == "TRUE"
    if expr.op == "event":
        return expr.name in failed
    left = _left(expr)
    right = _right(expr)
    if expr.op == "and":
        return _eval(left, failed) and _eval(right, failed)
    return _eval(left, failed) or _eval(right, failed)


def _events(expr: Expr) -> frozenset[str]:
    if expr.op == "event":
        return frozenset({expr.name})
    if expr.op == "const":
        return frozenset()
    return _events(_left(expr)) | _events(_right(expr))


def _substitute(expr: Expr, event: str, value: bool) -> Expr:
    if expr.op == "event":
        if expr.name == event:
            return _const(value)
        return expr
    if expr.op == "const":
        return expr
    left = _substitute(_left(expr), event, value)
    right = _substitute(_right(expr), event, value)
    if expr.op == "and":
        return _and(left, right)
    return _or(left, right)


def _probability(expr: Expr, probabilities: dict[str, float], cache: dict[Expr, float]) -> float:
    if expr.op == "const":
        return 1.0 if expr.name == "TRUE" else 0.0
    if expr.op == "event":
        return probabilities[expr.name]
    if expr in cache:
        return cache[expr]
    variable = sorted(_events(expr))[0]
    with_event = _probability(_substitute(expr, variable, True), probabilities, cache)
    without_event = _probability(_substitute(expr, variable, False), probabilities, cache)
    value = probabilities[variable] * with_event + (1.0 - probabilities[variable]) * without_event
    cache[expr] = value
    return value


def _minimal_cut_sets(expr: Expr) -> list[frozenset[str]]:
    event_names = sorted(_events(expr))
    cuts: list[frozenset[str]] = []
    for order in range(1, len(event_names) + 1):
        for combination in itertools.combinations(event_names, order):
            candidate = frozenset(combination)
            if any(found <= candidate for found in cuts):
                continue
            if _eval(expr, candidate):
                cuts.append(candidate)
    return cuts


def _cut_set_is_minimal(expr: Expr, cut: frozenset[str]) -> bool:
    if not _eval(expr, cut):
        return False
    return all(not _eval(expr, cut - {event}) for event in cut)


def _event_probabilities(events: list[dict[str, Any]], default_exposure: float) -> dict[str, float]:
    probabilities: dict[str, float] = {}
    for event in events:
        rate = float(event["rate_per_hour"])
        exposure = float(event.get("exposure_h", default_exposure))
        probabilities[str(event["id"])] = 1.0 - math.exp(-rate * exposure)
    return probabilities


def _build_fta(params: dict[str, Any]) -> dict[str, Any]:
    raw = _as_dict(params, "fta")
    exposure = float(raw["exposure_h"])
    events = _as_list(raw, "basic_events")
    probabilities = _event_probabilities(events, exposure)
    event_rows: list[dict[str, Any]] = []
    for event in events:
        event_id = str(event["id"])
        event_rows.append(
            {
                "id": event_id,
                "name": str(event["name"]),
                "description": str(event["description"]),
                "rate_per_hour": _round(float(event["rate_per_hour"]), 9),
                "exposure_h": _round(float(event.get("exposure_h", exposure)), 3),
                "probability": _round(probabilities[event_id], 12),
                "external_validation_required": bool(event["external_validation_required"]),
            }
        )
    trees: list[dict[str, Any]] = []
    for raw_tree in _as_list(raw, "trees"):
        tree_id = str(raw_tree["id"])
        expression = _parse_expression(str(raw_tree["expression"]))
        unknown = sorted(_events(expression) - set(probabilities))
        if unknown:
            raise SystemExit(f"{tree_id} references unknown basic events: {', '.join(unknown)}")
        cuts = _minimal_cut_sets(expression)
        cut_rows: list[dict[str, Any]] = []
        for cut in cuts:
            probability = 1.0
            for event_name in sorted(cut):
                probability *= probabilities[event_name]
            cut_rows.append(
                {
                    "basic_events": sorted(cut),
                    "order": len(cut),
                    "probability": probability,
                }
            )
        cut_rows.sort(
            key=lambda row: (
                -float(row["probability"]),
                tuple(str(item) for item in row["basic_events"]),
            )
        )
        for rank, cut_row in enumerate(cut_rows, start=1):
            cut_row["rank"] = rank
        top_probability = _probability(expression, probabilities, {})
        rare_event = sum(float(row["probability"]) for row in cut_rows)
        orders = [int(row["order"]) for row in cut_rows]
        trees.append(
            {
                "id": tree_id,
                "top_id": str(raw_tree["top_id"]),
                "top_event": str(raw_tree["top_event"]),
                "expression": str(raw_tree["expression"]),
                "description": str(raw_tree["description"]),
                "basic_events": sorted(_events(expression)),
                "event_count": len(_events(expression)),
                "minimal_cut_sets": cut_rows,
                "cut_set_count": len(cut_rows),
                "order_1_cut_sets": [
                    list(row["basic_events"]) for row in cut_rows if int(row["order"]) == 1
                ],
                "order_1_count": sum(1 for row in cut_rows if int(row["order"]) == 1),
                "min_order": min(orders) if orders else 0,
                "max_order": max(orders) if orders else 0,
                "top_event_probability": top_probability,
                "rare_event_approximation": rare_event,
                "required_order_1_zero": bool(raw_tree["required_order_1_zero"]),
            }
        )
    return {
        "exposure_h": _round(exposure, 3),
        "prob_basis": str(raw["prob_basis"]),
        "events": event_rows,
        "trees": trees,
    }


def _fta_summary(fta: dict[str, Any]) -> dict[str, Any]:
    trees = fta["trees"]
    cut_sets = sum(int(tree["cut_set_count"]) for tree in trees)
    order_1 = sum(int(tree["order_1_count"]) for tree in trees)
    return {
        "trees": len(trees),
        "basic_events": len(fta["events"]),
        "cut_sets": cut_sets,
        "order_1_cut_sets": order_1,
        "payload_order_1_cut_sets": sum(
            int(tree["order_1_count"]) for tree in trees if bool(tree["required_order_1_zero"])
        ),
    }


def _fta_csv_rows(fta: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for tree in fta["trees"]:
        tree_id = str(tree["id"])
        top_event = str(tree["top_event"])
        top_probability = _sci(float(tree["top_event_probability"]))
        rare_event = _sci(float(tree["rare_event_approximation"]))
        order_1_count = int(tree["order_1_count"])
        min_order = int(tree["min_order"])
        for cut in tree["minimal_cut_sets"]:
            cut_set = " & ".join(str(item) for item in cut["basic_events"])
            rows.append(
                {
                    "tree_id": tree_id,
                    "top_event": top_event,
                    "rank": int(cut["rank"]),
                    "cut_set": cut_set,
                    "order": int(cut["order"]),
                    "cut_set_probability": _sci(float(cut["probability"])),
                    "tree_top_probability": top_probability,
                    "tree_rare_event_approximation": rare_event,
                    "tree_order_1_count": order_1_count,
                    "tree_min_order": min_order,
                }
            )
    return rows


# ---------------------------------------------------------------------------
# STRIDE, compliance and release records
# ---------------------------------------------------------------------------


def _build_records(params: dict[str, Any], key: str) -> list[dict[str, Any]]:
    return [dict(raw) for raw in _as_list(params, key)]


def _stride_summary(rows: list[dict[str, Any]], bands: list[str]) -> dict[str, Any]:
    initial = [str(row["initial_band"]) for row in rows]
    residual = [str(row["residual_band"]) for row in rows]
    categories = sorted({str(row["stride_category"]) for row in rows})
    return {
        "threats": len(rows),
        "categories": categories,
        "initial_band_counts": {band: initial.count(band) for band in bands},
        "residual_band_counts": {band: residual.count(band) for band in bands},
        "residual_high": residual.count("HIGH"),
        "residual_critical": residual.count("CRITICAL"),
        "external_validation_required": sum(
            1 for row in rows if bool(row["external_validation_required"])
        ),
    }


def _compliance_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "items": len(rows),
        "not_executed": sum(1 for row in rows if str(row["status"]) == "NOT_EXECUTED"),
        "external_gap": sum(1 for row in rows if bool(row["external_gap"])),
        "certification_claims": sum(1 for row in rows if bool(row["certification_claim"])),
        "standards": [str(row["standard"]) for row in rows],
        "priorities": {
            priority: sum(1 for row in rows if str(row["priority"]) == priority)
            for priority in ("P1", "P2", "P3")
        },
    }


def _release_summary(checklist: list[dict[str, Any]]) -> dict[str, Any]:
    statuses = [str(row["status"]) for row in checklist]
    blocking = [str(row["id"]) for row in checklist if bool(row["blocking"])]
    return {
        "decision": "NOT_AUTHORIZED",
        "authorized": False,
        "basis": "Blocking checklist items remain open and external evidence is NONE.",
        "blocking_items": blocking,
        "passing_items": [
            str(row["id"]) for row in checklist if str(row["status"]) == "PASS_HOST_REFERENCE"
        ],
        "summary": {
            "total": len(checklist),
            "pass_host_reference": statuses.count("PASS_HOST_REFERENCE"),
            "limitation": statuses.count("LIMITATION"),
            "external": statuses.count("EXTERNAL"),
            "blocked": statuses.count("BLOCKED"),
            "blocking": len(blocking),
        },
    }


# ---------------------------------------------------------------------------
# Token scan for the boundary checks
# ---------------------------------------------------------------------------


def _scan_tokens(
    artifacts: dict[str, str], tokens: list[str], negations: list[str]
) -> list[dict[str, str]]:
    patterns = [(token, re.compile(rf"\b{re.escape(token)}\b", re.IGNORECASE)) for token in tokens]
    violations: list[dict[str, str]] = []
    for name in sorted(artifacts):
        for line_number, line in enumerate(artifacts[name].splitlines(), start=1):
            lowered = line.lower()
            if any(marker in lowered for marker in negations):
                continue
            for token, pattern in patterns:
                if pattern.search(line):
                    violations.append(
                        {
                            "artifact": name,
                            "line": str(line_number),
                            "token": token,
                            "text": line.strip()[:120],
                        }
                    )
    return violations


def _token_check(
    check_id: str,
    name: str,
    artifacts: dict[str, str],
    tokens: list[str],
    negations: list[str],
) -> dict[str, Any]:
    violations = _scan_tokens(artifacts, tokens, negations)
    detail = f"{len(violations)} affirmative occurrences across {len(artifacts)} artifacts"
    if violations:
        first = violations[0]
        detail += f"; first: {first['token']} in {first['artifact']} line {first['line']}"
    return _check(check_id, name, not violations, detail)


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------


def _build_checks(
    params: dict[str, Any],
    saf: list[dict[str, str]],
    fmea: list[dict[str, Any]],
    fta: dict[str, Any],
    stride: list[dict[str, Any]],
    compliance: list[dict[str, Any]],
    checklist: list[dict[str, Any]],
    release: dict[str, Any],
    artifacts: dict[str, str],
    threat_bands: list[str],
    rpn_bands: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    checks: list[dict[str, Any]] = []
    boundary: list[dict[str, Any]] = []
    saf_ids = {row["id"] for row in saf}
    mapped_ids = {str(row["requirement_id"]) for row in fmea}

    checks.append(
        _check(
            "CHK-01",
            "SAF requirements parsed from the requirements baseline",
            len(saf) == 12,
            f"{len(saf)} SAF requirements: {', '.join(sorted(saf_ids))}",
        )
    )
    checks.append(
        _check(
            "CHK-02",
            "FMEA has at least 22 failure modes",
            len(fmea) >= 22,
            f"{len(fmea)} failure modes >= 22",
        )
    )
    missing_saf = sorted(saf_ids - mapped_ids)
    checks.append(
        _check(
            "CHK-03",
            "Every SAF requirement is covered by at least one FMEA row",
            not missing_saf,
            f"{len(saf_ids) - len(missing_saf)}/{len(saf_ids)} covered; missing: "
            f"{', '.join(missing_saf) if missing_saf else 'none'}",
        )
    )
    unknown_saf = sorted(mapped_ids - saf_ids)
    checks.append(
        _check(
            "CHK-04",
            "Every FMEA requirement mapping is a parsed SAF ID",
            not unknown_saf,
            f"unknown: {', '.join(unknown_saf) if unknown_saf else 'none'}",
        )
    )
    used_subsystems = {str(row["subsystem"]) for row in fmea}
    unknown_subsystems = sorted(used_subsystems - set(SUBSYSTEMS))
    missing_subsystems = sorted(set(SUBSYSTEMS) - used_subsystems)
    checks.append(
        _check(
            "CHK-05",
            "FMEA uses the 12-subsystem taxonomy and covers every subsystem",
            not unknown_subsystems and not missing_subsystems,
            f"{len(used_subsystems)}/{len(SUBSYSTEMS)} subsystems used; unknown: "
            f"{', '.join(unknown_subsystems) if unknown_subsystems else 'none'}; missing: "
            f"{', '.join(missing_subsystems) if missing_subsystems else 'none'}",
        )
    )
    required_keys = [str(key) for key in params["required_failure_mode_keys"]]
    covered_keys = {str(row["failure_mode_key"]) for row in fmea}
    missing_keys = sorted(set(required_keys) - covered_keys)
    checks.append(
        _check(
            "CHK-06",
            "FMEA covers the required failure-mode set",
            not missing_keys,
            f"{len(required_keys) - len(missing_keys)}/{len(required_keys)} required keys; "
            f"missing: {', '.join(missing_keys) if missing_keys else 'none'}",
        )
    )
    ratings_ok = all(
        1 <= int(row[key]) <= 10
        for row in fmea
        for key in (
            "severity",
            "occurrence",
            "detection",
            "residual_severity",
            "residual_occurrence",
            "residual_detection",
        )
    )
    checks.append(
        _check(
            "CHK-07",
            "Initial and residual ratings are within 1..10",
            ratings_ok,
            f"{len(fmea)} rows x 6 ratings",
        )
    )
    arithmetic_ok = all(
        int(row["rpn"]) == int(row["severity"]) * int(row["occurrence"]) * int(row["detection"])
        and int(row["residual_rpn"])
        == int(row["residual_severity"])
        * int(row["residual_occurrence"])
        * int(row["residual_detection"])
        for row in fmea
    )
    checks.append(
        _check(
            "CHK-08",
            "RPN and residual RPN arithmetic is correct",
            arithmetic_ok,
            f"{len(fmea)}/{len(fmea)} rows recomputed" if arithmetic_ok else "mismatch",
        )
    )
    not_reduced = [str(row["id"]) for row in fmea if int(row["residual_rpn"]) >= int(row["rpn"])]
    checks.append(
        _check(
            "CHK-09",
            "Every mitigation reduces the RPN",
            not not_reduced,
            f"not reduced: {', '.join(not_reduced) if not_reduced else 'none'}",
        )
    )
    residual_critical = [str(row["id"]) for row in fmea if str(row["residual_band"]) == "CRITICAL"]
    max_residual = max(int(row["residual_rpn"]) for row in fmea)
    checks.append(
        _check(
            "CHK-10",
            "No residual RPN is in the CRITICAL band",
            not residual_critical,
            f"max residual RPN {max_residual}; critical rows: "
            f"{', '.join(residual_critical) if residual_critical else 'none'}",
        )
    )
    checks.append(
        _check(
            "CHK-11",
            "At least two FTA top events are analysed",
            len(fta["trees"]) >= 2,
            f"{len(fta['trees'])} trees: {', '.join(str(tree['id']) for tree in fta['trees'])}",
        )
    )
    cut_total = 0
    cut_minimal = 0
    for tree in fta["trees"]:
        expression = _parse_expression(str(tree["expression"]))
        seen: list[frozenset[str]] = []
        for cut in tree["minimal_cut_sets"]:
            cut_total += 1
            events = frozenset(str(item) for item in cut["basic_events"])
            if _cut_set_is_minimal(expression, events) and not any(
                found <= events for found in seen
            ):
                cut_minimal += 1
            seen.append(events)
    checks.append(
        _check(
            "CHK-12",
            "Every reported cut set is valid and minimal",
            cut_total == cut_minimal and cut_total > 0,
            f"{cut_minimal}/{cut_total} cut sets re-verified",
        )
    )
    payload_trees = [tree for tree in fta["trees"] if bool(tree["required_order_1_zero"])]
    payload_order_1 = sum(int(tree["order_1_count"]) for tree in payload_trees)
    checks.append(
        _check(
            "CHK-13",
            "Payload fault tree has zero order-1 cut sets",
            bool(payload_trees) and payload_order_1 == 0,
            f"{len(payload_trees)} protected tree(s); order-1 cut sets: {payload_order_1}",
        )
    )
    checks.append(
        _check(
            "CHK-14",
            "STRIDE model has at least 14 threats",
            len(stride) >= 14,
            f"{len(stride)} threats >= 14",
        )
    )
    residual_high = [str(row["id"]) for row in stride if str(row["residual_band"]) == "HIGH"]
    checks.append(
        _check(
            "CHK-15",
            "At least four threats retain a residual HIGH band",
            len(residual_high) >= 4,
            f"{len(residual_high)} residual HIGH: {', '.join(residual_high)}",
        )
    )
    invalid_bands = [
        str(row["id"])
        for row in stride
        if str(row["initial_band"]) not in threat_bands
        or str(row["residual_band"]) not in threat_bands
    ]
    checks.append(
        _check(
            "CHK-16",
            "Every threat has valid initial and residual bands",
            not invalid_bands,
            f"invalid: {', '.join(invalid_bands) if invalid_bands else 'none'}",
        )
    )
    checks.append(
        _check(
            "CHK-17",
            "Compliance roadmap has at least 18 items",
            len(compliance) >= 18,
            f"{len(compliance)} items >= 18",
        )
    )
    dishonest = [
        str(row["id"])
        for row in compliance
        if str(row["status"]) != "NOT_EXECUTED"
        or not bool(row["external_gap"])
        or bool(row["certification_claim"])
    ]
    checks.append(
        _check(
            "CHK-18",
            "Every compliance item is NOT_EXECUTED with an external gap and no claim",
            not dishonest,
            f"non-conforming: {', '.join(dishonest) if dishonest else 'none'}",
        )
    )
    checks.append(
        _check(
            "CHK-19",
            "Release checklist has at least 10 items",
            len(checklist) >= 10,
            f"{len(checklist)} items >= 10",
        )
    )
    checks.append(
        _check(
            "CHK-20",
            "Release is not authorized",
            not bool(release["authorized"]) and str(release["decision"]) == "NOT_AUTHORIZED",
            f"decision {release['decision']}; authorized {release['authorized']}",
        )
    )
    prob_ok = True
    for tree in fta["trees"]:
        top = float(tree["top_event_probability"])
        rare = float(tree["rare_event_approximation"])
        if not (math.isfinite(top) and 0.0 <= top <= 1.0):
            prob_ok = False
        if not (math.isfinite(rare) and 0.0 <= rare <= 1.0):
            prob_ok = False
    checks.append(
        _check(
            "CHK-21",
            "FTA probabilities are finite and within [0, 1]",
            prob_ok,
            f"{len(fta['trees'])} trees",
        )
    )
    band_mismatch = [
        str(row["id"])
        for row in fmea
        if str(row["residual_band"]) != _band_for(int(row["residual_rpn"]), rpn_bands)
    ]
    checks.append(
        _check(
            "CHK-22",
            "Residual band matches the residual RPN",
            not band_mismatch,
            f"mismatch: {', '.join(band_mismatch) if band_mismatch else 'none'}",
        )
    )

    boundary_params = _as_dict(params, "boundary")
    paths = [str(item) for item in boundary_params["payload_release_paths"]]
    boundary.append(
        _check(
            "BND-01",
            "Exactly one payload release path is declared",
            len(paths) == 1,
            f"{len(paths)} path(s): {paths[0] if paths else 'none'}",
        )
    )
    hidden = int(boundary_params["hidden_release_actuators"])
    second_path_events = [
        str(event["id"])
        for event in fta["events"]
        if "SECOND" in str(event["name"]).upper() or "HIDDEN" in str(event["name"]).upper()
    ]
    boundary.append(
        _check(
            "BND-02",
            "No second release path or hidden actuator exists",
            hidden == 0 and not second_path_events,
            f"hidden actuators {hidden}; second-path basic events: "
            f"{', '.join(second_path_events) if second_path_events else 'none'}",
        )
    )
    boundary.append(
        _check(
            "BND-04",
            "Release is not authorized",
            not bool(release["authorized"]) and str(release["decision"]) == "NOT_AUTHORIZED",
            f"authorized {release['authorized']}; decision {release['decision']}",
        )
    )
    fmea_artifact = _parse_csv_rows(artifacts["p10_fmea.csv"])
    artifact_saf = {row["requirement_id"] for row in fmea_artifact if row["requirement_id"]}
    artifact_missing = sorted(saf_ids - artifact_saf)
    boundary.append(
        _check(
            "BND-05",
            "Every SAF requirement appears in the generated FMEA artifact",
            not artifact_missing,
            f"{len(saf_ids) - len(artifact_missing)}/{len(saf_ids)} in p10_fmea.csv; "
            f"missing: {', '.join(artifact_missing) if artifact_missing else 'none'}",
        )
    )
    threat_artifact = _parse_csv_rows(artifacts["p10_threat_model.csv"])
    no_band = [
        row["id"]
        for row in threat_artifact
        if not row["residual_band"] or row["residual_band"] not in threat_bands
    ]
    boundary.append(
        _check(
            "BND-06",
            "Every threat in the generated artifact has a residual band",
            not no_band and len(threat_artifact) == len(stride),
            f"{len(threat_artifact)} threats; without a valid band: "
            f"{', '.join(no_band) if no_band else 'none'}",
        )
    )
    external = boundary_params["external_evidence"]
    external_status = str(external["status"]) if isinstance(external, dict) else ""
    compliance_artifact = _parse_csv_rows(artifacts["p10_compliance_roadmap.csv"])
    non_none = [row["id"] for row in compliance_artifact if row["evidence"] != "NONE"]
    boundary.append(
        _check(
            "BND-08",
            "External evidence is NONE",
            external_status == "NONE" and not non_none,
            f"external evidence {external_status}; compliance items with evidence: "
            f"{', '.join(non_none) if non_none else 'none'}",
        )
    )
    return checks, boundary


# ---------------------------------------------------------------------------
# Safety case
# ---------------------------------------------------------------------------


def _render_safety_case(data: dict[str, Any]) -> str:
    vehicle = data["vehicle"]
    assurance = data["assurance"]
    fmea = data["fmea"]
    fta = data["fta"]
    stride = data["stride"]
    compliance = data["compliance"]
    release = data["release"]
    case = data["case"]

    vehicle_name = str(vehicle["name"])
    vehicle_scope = str(vehicle["scope"])
    depth = _fmt(float(vehicle["operating_depth_m"]), 0)
    depth_limit = _fmt(float(vehicle["depth_limit_m"]), 0)
    level = str(assurance["level"])
    external = str(assurance["external_evidence_status"])
    fmea_summary = fmea["summary"]
    stride_summary = stride["summary"]
    compliance_summary = compliance["summary"]
    release_summary = release["summary"]
    decision = str(release["decision"])
    blocking = [str(item) for item in release["blocking_items"]]

    lines: list[str] = [
        "# P10 Safety Case - Industrial Survey AUV",
        "",
        f"- **Vehicle:** {vehicle_name} ({vehicle_scope})",
        f"- **Design point:** {depth} m operating depth, {depth_limit} m depth limit, 4 h mission",
        f"- **Assurance level:** `{level}`",
        f"- **Case status:** INCOMPLETE for release - release decision `{decision}`",
        f"- **External evidence:** `{external}`",
        "",
        "## 1. Purpose and scope",
        "",
        "This document records what is argued about the safety of the civil unarmed industrial "
        "survey AUV, on what evidence, and what remains open. It is a host-reference assurance "
        "argument built from deterministic analysis artifacts. It is not a certification "
        "package, a class submission or a seaworthiness assessment.",
        "",
        "## 2. Claims",
        "",
    ]
    claim_rows: list[list[str]] = []
    argument_by_claim: dict[str, list[str]] = {}
    for step in case["argument"]:
        for claim_id in step["supports"]:
            argument_by_claim.setdefault(str(claim_id), []).append(str(step["id"]))
    for claim in case["claims"]:
        claim_id = str(claim["id"])
        claim_rows.append(
            [
                claim_id,
                str(claim["text"]),
                ", ".join(argument_by_claim.get(claim_id, [])),
                "host-reference only" if claim_id != "C-06" else "asserted and supported",
            ]
        )
    lines += _table(["ID", "Claim", "Argument", "Evidence status"], claim_rows)
    lines += [
        "",
        "## 3. Argument",
        "",
    ]
    for step in case["argument"]:
        supports = ", ".join(str(item) for item in step["supports"])
        lines.append(f"- **{step['id']}** (supports {supports}): {step['text']}")
    lines += [
        "",
        "## 4. Evidence",
        "",
    ]
    evidence_rows: list[list[str]] = []
    for evidence in case["evidence"]:
        evidence_rows.append(
            [
                str(evidence["id"]),
                str(evidence["title"]),
                str(evidence["artifact"]),
                str(evidence["nature"]),
            ]
        )
    lines += _table(["ID", "Evidence", "Artifact", "Nature"], evidence_rows)
    lines += [
        "",
        f"- FMEA: {int(fmea_summary['rows'])} failure modes, {int(fmea_summary['residual_high'])} "
        f"residual HIGH, {int(fmea_summary['residual_critical'])} residual CRITICAL.",
        f"- FTA: {len(fta['trees'])} top events, {_fta_summary(fta)['cut_sets']} minimal cut sets, "
        f"{_fta_summary(fta)['order_1_cut_sets']} order-1 cut sets.",
        f"- STRIDE: {int(stride_summary['threats'])} threats, "
        f"{int(stride_summary['residual_high'])} residual HIGH, "
        f"{int(stride_summary['residual_critical'])} residual CRITICAL.",
        f"- Compliance roadmap: {int(compliance_summary['items'])} items, all NOT_EXECUTED.",
        f"- Release checklist: {int(release_summary['total'])} items, "
        f"{int(release_summary['blocking'])} blocking.",
        "- External evidence: NONE.",
        "",
        "## 5. Residual risks",
        "",
        "### 5.1 FMEA residual HIGH",
        "",
    ]
    fmea_high = [row for row in fmea["rows"] if str(row["residual_band"]) == "HIGH"]
    fmea_high_rows: list[list[str]] = []
    for row in fmea_high:
        fmea_high_rows.append(
            [
                str(row["id"]),
                str(row["subsystem"]),
                str(row["failure_mode"]),
                str(row["residual_rpn"]),
                str(row["requirement_id"]),
            ]
        )
    lines += _table(
        ["ID", "Subsystem", "Failure mode", "Residual RPN", "Requirement"],
        fmea_high_rows,
    )
    lines += [
        "",
        "### 5.2 STRIDE residual HIGH",
        "",
    ]
    stride_high = [row for row in stride["rows"] if str(row["residual_band"]) == "HIGH"]
    stride_high_rows: list[list[str]] = []
    for row in stride_high:
        stride_high_rows.append(
            [
                str(row["id"]),
                str(row["stride_category"]),
                str(row["threat"]),
                str(row["related_requirement"]),
            ]
        )
    lines += _table(["ID", "STRIDE", "Threat", "Requirement"], stride_high_rows)
    lines += [
        "",
        "Every residual HIGH item is accepted only as an open item: it needs an external "
        "test, penetration test or crypto validation before the band can be lowered.",
        "",
        "## 6. External gaps",
        "",
        f"- Compliance roadmap: {int(compliance_summary['items'])} items, "
        f"{int(compliance_summary['not_executed'])} NOT_EXECUTED, "
        f"{int(compliance_summary['certification_claims'])} certification claims.",
    ]
    for row in compliance["rows"]:
        standard = str(row["standard"])
        priority = str(row["priority"])
        lines.append(f"  - {row['id']} [{priority}] {standard}: NOT_EXECUTED, evidence NONE.")
    lines += [
        f"- Release blocking items ({len(blocking)}): {', '.join(blocking)}.",
        "- External evidence is NONE: no pressure test, battery abuse test, EMC test, pool or "
        "sea trial, HIL test, penetration test, class approval or permit exists.",
        "",
        "## 7. Limitations",
        "",
        "- Host-reference assurance only: the analysis was executed on a workstation, not on "
        "vehicle hardware.",
        "- FMEA severity, occurrence and detection ratings are engineering judgement without "
        "field data.",
        "- FTA basic-event rates are preliminary assumptions, not reliability data; only the "
        "cut-set structure is exact under the stated boolean model.",
        "- Threat bands are engineering judgement; no penetration test was performed.",
        "- No pressure-chamber, leak, thermal, EMC, vibration or environmental test exists.",
        "- No hardware-in-the-loop, pool or sea trial exists; emergency ascent is not "
        "demonstrated.",
        "- No certification, class approval or seaworthiness assessment exists.",
        "- The single payload path claim is architectural and needs a hardware end-to-end test.",
        "",
        "## 8. Conclusion",
        "",
        "The safety case supports the host-reference claims C-01 to C-05 at analysis level only. "
        "Claim C-06 is supported: the case is incomplete for release because external evidence is "
        "NONE and blocking checklist items remain open. Release is not authorized.",
        "",
        HONESTY_SENTENCE,
        "",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Verification report
# ---------------------------------------------------------------------------


def _render_report(results: dict[str, Any]) -> str:
    vehicle = results["vehicle"]
    assurance = results["assurance"]
    inputs = results["inputs"]
    status = str(results["status"])
    saf = results["saf_requirements"]
    fmea = results["fmea"]
    fta = results["fta"]
    stride = results["stride"]
    compliance = results["compliance"]
    release = results["release"]
    summary = results["summary"]
    boundary = results["boundary_checks"]
    checks = results["checks"]

    vehicle_name = str(vehicle["name"])
    vehicle_scope = str(vehicle["scope"])
    depth = _fmt(float(vehicle["operating_depth_m"]), 0)
    duration = _fmt(float(vehicle["mission_duration_h"]), 1)
    level = str(assurance["level"])
    param_hash = str(inputs["parameters_sha256"])
    req_hash = str(inputs["safety_requirements_sha256"])
    fmea_summary = fmea["summary"]
    fta_summary = _fta_summary(fta)
    stride_summary = stride["summary"]
    compliance_summary = compliance["summary"]
    release_summary = release["summary"]
    release_decision = str(release["decision"])

    lines: list[str] = [
        "# P10 Safety and Security Analysis Report - Industrial Survey AUV",
        "",
        f"- **Vehicle:** {vehicle_name} ({vehicle_scope})",
        f"- **Design point:** {depth} m operating depth, {duration} h mission",
        f"- **Assurance level:** `{level}`",
        f"- **Status:** `{status}` - host-reference assurance only",
        f"- **Release:** `{release_decision}`",
        f"- **Parameters SHA-256:** `{param_hash}`",
        f"- **SAF baseline SHA-256:** `{req_hash}`",
        "",
        "## 1. Purpose",
        "",
        "This report covers the P10 safety and security work for the civil unarmed industrial "
        "survey AUV: an FMEA over the 12 subsystems mapped to the SAF requirements, fault-tree "
        "analysis of unintended payload release and loss of emergency ascent, a STRIDE threat "
        "model, a standards compliance roadmap and a release checklist.",
        "",
        "## 2. Inputs",
        "",
        "- SAF requirements: 12 entries parsed from `01-requirements/safety-requirements/"
        "safety_requirements.md`.",
        "- All FMEA, FTA, threat, compliance and checklist content: `data/p10_parameters.json`.",
        "- No external test report, supplier data, trial or audit is used.",
        "",
        "## 3. Method",
        "",
        "`analysis/run_p10_analysis.py` (Python standard library) parses the SAF baseline, "
        "computes the FMEA risk numbers and residual bands, parses each fault-tree boolean "
        "expression, enumerates minimal cut sets exactly over the basic-event power set, "
        "computes the exact top-event probability for independent events, assembles the STRIDE "
        "model, the compliance roadmap and the release checklist, runs the checks and writes "
        "the artifacts. It exits non-zero when a check fails.",
        "",
        "## 4. SAF requirements baseline",
        "",
    ]
    saf_rows: list[list[str]] = []
    for row in saf:
        saf_rows.append(
            [
                str(row["id"]),
                str(row["requirement"]),
                str(row["category"]),
                str(row["verification"]),
            ]
        )
    lines += _table(["ID", "Requirement", "Category", "Verification"], saf_rows)
    lines += [
        "",
        "## 5. FMEA",
        "",
        f"- Failure modes: **{int(fmea_summary['rows'])}** across "
        f"{int(fmea_summary['subsystems'])} subsystems and "
        f"{int(fmea_summary['requirements'])} SAF requirements.",
        f"- Initial bands: {json.dumps(fmea_summary['initial_band_counts'], sort_keys=True)}.",
        f"- Residual bands: {json.dumps(fmea_summary['residual_band_counts'], sort_keys=True)}.",
        f"- Max initial RPN {int(fmea_summary['max_initial_rpn'])}; max residual RPN "
        f"{int(fmea_summary['max_residual_rpn'])}.",
        f"- Residual HIGH: **{int(fmea_summary['residual_high'])}**; residual CRITICAL: "
        f"{int(fmea_summary['residual_critical'])}.",
        "",
        "### 5.1 Residual HIGH failure modes",
        "",
    ]
    residual_high_rows: list[list[str]] = []
    for row in fmea["rows"]:
        if str(row["residual_band"]) != "HIGH":
            continue
        residual_high_rows.append(
            [
                str(row["id"]),
                str(row["subsystem"]),
                str(row["failure_mode"]),
                str(row["residual_rpn"]),
                str(row["requirement_id"]),
            ]
        )
    lines += _table(
        ["ID", "Subsystem", "Failure mode", "Residual RPN", "Requirement"], residual_high_rows
    )
    lines += [
        "",
        "## 6. Fault-tree analysis",
        "",
        f"- Top events: **{int(fta_summary['trees'])}**; basic events: "
        f"{int(fta_summary['basic_events'])}; minimal cut sets: **{int(fta_summary['cut_sets'])}**; "
        f"order-1 cut sets: **{int(fta_summary['order_1_cut_sets'])}**.",
        f"- Protected (payload) tree order-1 cut sets: "
        f"**{int(fta_summary['payload_order_1_cut_sets'])}** (must be zero).",
        f"- Event-rate basis: {fta['prob_basis']}",
        "",
    ]
    for tree in fta["trees"]:
        tree_id = str(tree["id"])
        top_event = str(tree["top_event"])
        top_id = str(tree["top_id"])
        expression = str(tree["expression"])
        cut_count = int(tree["cut_set_count"])
        order_1 = int(tree["order_1_count"])
        min_order = int(tree["min_order"])
        max_order = int(tree["max_order"])
        top_probability = _sci(float(tree["top_event_probability"]))
        rare = _sci(float(tree["rare_event_approximation"]))
        lines += [
            f"### {tree_id} - {top_event} ({top_id})",
            "",
            f"- Expression: `{expression}`",
            f"- Basic events: {int(tree['event_count'])}; minimal cut sets: {cut_count}; "
            f"order-1 cut sets: {order_1}; order range: {min_order}..{max_order}.",
            f"- Exact top-event probability per {_fmt(float(fta['exposure_h']), 1)} h exposure "
            f"(independent, unvalidated rates): {top_probability}; rare-event approximation: "
            f"{rare}.",
            f"- Description: {tree['description']}",
            "",
        ]
        cut_rows: list[list[str]] = []
        for cut in tree["minimal_cut_sets"]:
            cut_rows.append(
                [
                    str(cut["rank"]),
                    " & ".join(str(item) for item in cut["basic_events"]),
                    str(cut["order"]),
                    _sci(float(cut["probability"])),
                ]
            )
        lines += _table(["Rank", "Cut set", "Order", "Probability"], cut_rows)
        lines.append("")
    lines += [
        "## 7. STRIDE threat model",
        "",
        f"- Threats: **{int(stride_summary['threats'])}** across "
        f"{len(stride_summary['categories'])} STRIDE categories.",
        f"- Initial bands: {json.dumps(stride_summary['initial_band_counts'], sort_keys=True)}.",
        f"- Residual bands: {json.dumps(stride_summary['residual_band_counts'], sort_keys=True)}.",
        f"- Residual HIGH: **{int(stride_summary['residual_high'])}**; residual CRITICAL: "
        f"{int(stride_summary['residual_critical'])}.",
        "",
        "### 7.1 Residual HIGH threats",
        "",
    ]
    stride_high_rows: list[list[str]] = []
    for row in stride["rows"]:
        if str(row["residual_band"]) != "HIGH":
            continue
        stride_high_rows.append(
            [
                str(row["id"]),
                str(row["stride_category"]),
                str(row["threat"]),
                str(row["related_requirement"]),
            ]
        )
    lines += _table(["ID", "STRIDE", "Threat", "Requirement"], stride_high_rows)
    lines += [
        "",
        "## 8. Compliance roadmap",
        "",
        f"- Items: **{int(compliance_summary['items'])}**; NOT_EXECUTED: "
        f"{int(compliance_summary['not_executed'])}; external gaps: "
        f"{int(compliance_summary['external_gap'])}; certification claims: "
        f"{int(compliance_summary['certification_claims'])}.",
        f"- Priorities: {json.dumps(compliance_summary['priorities'], sort_keys=True)}.",
        "",
        "## 9. Release checklist",
        "",
        f"- Items: **{int(release_summary['total'])}**: "
        f"{int(release_summary['pass_host_reference'])} host-reference pass, "
        f"{int(release_summary['limitation'])} limitation, "
        f"{int(release_summary['external'])} external, "
        f"{int(release_summary['blocked'])} blocked.",
        f"- Blocking items ({int(release_summary['blocking'])}): "
        f"{', '.join(str(item) for item in release['blocking_items'])}.",
        f"- Decision: **{release_decision}**.",
        "",
        "## 10. Boundary checks",
        "",
    ]
    boundary_rows: list[list[str]] = []
    for check in boundary:
        boundary_rows.append(
            [
                str(check["id"]),
                str(check["name"]),
                "PASS" if bool(check["passes"]) else "FAIL",
                str(check["detail"]),
            ]
        )
    lines += _table(["ID", "Boundary check", "Result", "Detail"], boundary_rows)
    lines += [
        "",
        "## 11. Checks",
        "",
    ]
    check_rows: list[list[str]] = []
    for check in checks:
        check_rows.append(
            [
                str(check["id"]),
                str(check["name"]),
                "PASS" if bool(check["passes"]) else "FAIL",
                str(check["detail"]),
            ]
        )
    lines += _table(["ID", "Check", "Result", "Detail"], check_rows)
    lines += [
        "",
        f"- Checks: **{int(summary['checks_passed'])}/{int(summary['checks_total'])}** passed.",
        f"- Required checks failed: "
        f"{', '.join(str(item) for item in summary['required_checks_failed']) or 'none'}.",
        "",
        "## 12. Limitations and honesty",
        "",
        "- Host-reference assurance only: this is workstation analysis, not vehicle testing.",
        "- FMEA ratings are engineering judgement; no field failure data exists.",
        "- FTA rates are preliminary assumptions; the cut-set enumeration is exact for the "
        "stated boolean model but the model itself is unvalidated.",
        "- Threat bands are engineering judgement; no penetration test was performed.",
        "- No pressure-chamber, leak, thermal, EMC or environmental test exists.",
        "- No HIL, pool or sea trial exists; emergency ascent has never been demonstrated.",
        "- The standards list is an applicability roadmap, not compliance.",
        "",
        "No certification, class approval or seaworthiness claim is made; release is not "
        "authorized.",
        "",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> int:
    params = _load_params()
    vehicle_raw = _as_dict(params, "vehicle")
    assurance_raw = _as_dict(params, "assurance_policy")
    rpn_bands = _rpn_bands(params)
    threat_bands = _threat_bands(params)

    saf = _parse_saf_requirements(SAFETY_REQS_PATH)
    fmea = _build_fmea(params, rpn_bands)
    fta = _build_fta(params)
    stride = _build_records(params, "stride")
    compliance = _build_records(params, "compliance")
    checklist = _build_records(params, "release_checklist")

    release = _release_summary(checklist)
    fmea_summary = _fmea_summary(fmea, rpn_bands)
    stride_summary = _stride_summary(stride, threat_bands)
    compliance_summary = _compliance_summary(compliance)

    vehicle = {
        "name": str(vehicle_raw["name"]),
        "scope": str(vehicle_raw["scope"]),
        "operating_depth_m": _round(float(vehicle_raw["operating_depth_m"])),
        "depth_limit_m": _round(float(vehicle_raw["depth_limit_m"])),
        "mission_duration_h": _round(float(vehicle_raw["mission_duration_h"])),
    }
    assurance = {
        "level": str(assurance_raw["level"]),
        "certification_claimed": bool(assurance_raw["certification_claimed"]),
        "seaworthiness_claimed": bool(assurance_raw["seaworthiness_claimed"]),
        "release_authorized": bool(assurance_raw["release_authorized"]),
        "external_evidence_status": str(assurance_raw["external_evidence_status"]),
        "basis": str(assurance_raw["basis"]),
    }
    sections: dict[str, Any] = {
        "vehicle": vehicle,
        "assurance": assurance,
        "saf_requirements": saf,
        "fmea": {
            "columns": list(FMEA_COLUMNS),
            "rows": fmea,
            "summary": fmea_summary,
            "coverage": _fmea_coverage(fmea, [row["id"] for row in saf]),
        },
        "fta": fta,
        "stride": {"columns": list(THREAT_COLUMNS), "rows": stride, "summary": stride_summary},
        "compliance": {
            "columns": list(COMPLIANCE_COLUMNS),
            "rows": compliance,
            "summary": compliance_summary,
        },
        "release": {
            "columns": list(CHECKLIST_COLUMNS),
            "checklist": checklist,
            **release,
        },
    }

    artifacts: dict[str, str] = {
        "p10_fmea.csv": _csv_text(FMEA_COLUMNS, fmea),
        "p10_fta_summary.csv": _csv_text(FTA_COLUMNS, _fta_csv_rows(fta)),
        "p10_threat_model.csv": _csv_text(THREAT_COLUMNS, stride),
        "p10_compliance_roadmap.csv": _csv_text(COMPLIANCE_COLUMNS, compliance),
        "p10_release_checklist.csv": _csv_text(CHECKLIST_COLUMNS, checklist),
    }
    case_data = dict(sections)
    case_data["case"] = _as_dict(params, "safety_case")
    safety_case_text = _render_safety_case(case_data)
    artifacts["p10_safety_case.md"] = safety_case_text

    checks, boundary = _build_checks(
        params,
        saf,
        fmea,
        fta,
        stride,
        compliance,
        checklist,
        release,
        artifacts,
        threat_bands,
        rpn_bands,
    )

    def _assemble(
        final_checks: list[dict[str, Any]], final_boundary: list[dict[str, Any]]
    ) -> dict[str, Any]:
        all_checks = final_checks + final_boundary
        required_failed = [
            str(check["id"])
            for check in all_checks
            if bool(check["required"]) and not bool(check["passes"])
        ]
        overall_pass = not required_failed
        overall_status = "PASS_WITH_LIMITATION" if overall_pass else "FAIL"
        check_summary: dict[str, Any] = {
            "status": overall_status,
            "overall_pass": overall_pass,
            "checks_total": len(all_checks),
            "checks_passed": sum(1 for check in all_checks if bool(check["passes"])),
            "required_checks_failed": required_failed,
            "boundary_checks_total": len(final_boundary),
            "boundary_checks_passed": sum(1 for check in final_boundary if bool(check["passes"])),
            "fmea_rows": len(fmea),
            "fmea_residual_high": int(fmea_summary["residual_high"]),
            "fta_trees": len(fta["trees"]),
            "fta_cut_sets": _fta_summary(fta)["cut_sets"],
            "fta_order_1_cut_sets": _fta_summary(fta)["order_1_cut_sets"],
            "stride_threats": len(stride),
            "stride_residual_high": int(stride_summary["residual_high"]),
            "compliance_items": len(compliance),
            "release_items": len(checklist),
            "release_blocking": len(release["blocking_items"]),
            "release_decision": str(release["decision"]),
        }
        assembled = dict(sections)
        assembled.update(
            {
                "schema": "p10-auv-safety-security-results/1.0",
                "module": str(params["module"]),
                "status": overall_status,
                "inputs": {
                    "parameters_sha256": _sha256(PARAMS_PATH),
                    "safety_requirements_sha256": _sha256(SAFETY_REQS_PATH),
                    "safety_requirements_source": (
                        "01-requirements/safety-requirements/safety_requirements.md"
                    ),
                },
                "boundary_checks": final_boundary,
                "checks": all_checks,
                "summary": check_summary,
                "limitations": [
                    "Host-reference assurance only: no certification, class approval, "
                    "seaworthiness or operational release is claimed.",
                    "FMEA ratings and FTA rates are engineering judgement without field data.",
                    "Threat bands are engineering judgement; no penetration test exists.",
                    "No pressure, thermal, EMC, HIL, pool or sea test exists.",
                ],
            }
        )
        return assembled

    partial = _assemble(checks, boundary)
    scan_artifacts = dict(artifacts)
    scan_artifacts["p10_report.md"] = _render_report(partial)
    boundary_params = _as_dict(params, "boundary")
    token_checks = [
        _token_check(
            "BND-03",
            "No certification or seaworthiness claim appears affirmatively",
            scan_artifacts,
            [str(token) for token in boundary_params["claim_tokens"]],
            [str(marker) for marker in boundary_params["negation_markers"]],
        ),
        _token_check(
            "BND-07",
            "Civil scope tokens are clean",
            scan_artifacts,
            [str(token) for token in boundary_params["effector_tokens"]],
            [str(marker) for marker in boundary_params["negation_markers"]],
        ),
    ]
    boundary = sorted(boundary + token_checks, key=lambda check: str(check["id"]))
    results = _assemble(checks, boundary)

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    _write_csv(FMEA_CSV, FMEA_COLUMNS, fmea)
    _write_csv(FTA_CSV, FTA_COLUMNS, _fta_csv_rows(fta))
    _write_csv(THREAT_CSV, THREAT_COLUMNS, stride)
    _write_csv(COMPLIANCE_CSV, COMPLIANCE_COLUMNS, compliance)
    _write_csv(CHECKLIST_CSV, CHECKLIST_COLUMNS, checklist)
    SAFETY_CASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    SAFETY_CASE_PATH.write_text(safety_case_text, encoding="utf-8")
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(_render_report(results), encoding="utf-8")

    summary = results["summary"]
    fta_summary = _fta_summary(fta)
    print(f"P10 AUV safety and security: {results['status']}")
    print(f"  SAF requirements: {len(saf)}")
    print(
        f"  FMEA: {len(fmea)} failure modes, {fmea_summary['residual_high']} residual HIGH, "
        f"{fmea_summary['residual_critical']} residual CRITICAL"
    )
    print(
        f"  FTA: {len(fta['trees'])} trees, {fta_summary['cut_sets']} cut sets, "
        f"{fta_summary['order_1_cut_sets']} order-1 "
        f"(payload {fta_summary['payload_order_1_cut_sets']})"
    )
    print(f"  STRIDE: {len(stride)} threats, {stride_summary['residual_high']} residual HIGH")
    print(
        f"  Compliance: {len(compliance)} items, all NOT_EXECUTED; "
        f"release {release['decision']} with {len(release['blocking_items'])} blocking items"
    )
    print(
        f"  Checks: {summary['checks_passed']}/{summary['checks_total']} passed "
        f"({summary['boundary_checks_passed']}/{summary['boundary_checks_total']} boundary)"
    )
    return 0 if bool(summary["overall_pass"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
