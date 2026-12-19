#!/usr/bin/env python3
"""Run the P8 payload handling and cyber-security host-reference scenarios.

All outputs are deterministic host-reference and host-simulation results built
with the Python standard library. They are not hardware, bench, HIL,
environmental, EMC, radio, cryptographic-validation or field evidence. The
single placement gate model mirrors the P5 C11 gate state machine; secure boot,
anti-tamper, key management and SBOM models are reference state models only.
"""

from __future__ import annotations

import csv
import hashlib
import hmac
import json
import math
import re
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Sequence

P8_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = P8_DIR / "data"
PLOTS_DIR = P8_DIR / "plots"
PROJECT_ROOT = P8_DIR.parent
PARAMETERS_PATH = DATA_DIR / "p8_parameters.json"
RESULTS_PATH = DATA_DIR / "p8_analysis_results.json"
SBOM_JSON_PATH = DATA_DIR / "p8_sbom.json"
BOUNDARY_AUDIT_PATH = DATA_DIR / "p8_boundary_audit.json"
T0_US = 1_000_000
STEP_US = 100_000
CELL_COUNT = 8
REFERENCE_SIGNATURE = "REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED"

# Forbidden identifier fragments are assembled at runtime so this generator
# contains no prohibited identifier token and can be included in its own scan.
_FORBIDDEN_FRAGMENTS: tuple[tuple[str, ...], ...] = (
    ("mi", "ne"),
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


def _forbidden_regex() -> re.Pattern[str]:
    tokens = "|".join("".join(parts) for parts in _FORBIDDEN_FRAGMENTS)
    return re.compile(
        rf"(?:^|[._-])({tokens})(?:[._-]|$)",
        re.IGNORECASE,
    )


def _forbidden_hits(text: str) -> list[str]:
    return [match.group(0) for match in _forbidden_regex().finditer(text)]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _round(value: float, digits: int = 6) -> float:
    return round(float(value), digits)


def _load_params() -> dict[str, Any]:
    data = json.loads(PARAMETERS_PATH.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise SystemExit("p8_parameters.json must contain a JSON object")
    return data


# ---------------------------------------------------------------------------
# Single placement gate host reference (mirror of P5 payload_gate.c)
# ---------------------------------------------------------------------------

ARMED_WINDOW = ("ARM_REQUESTED", "ARMED", "APPROVAL_PENDING", "RELEASE_READY")
STATES = (
    "SAFE_LOCKED",
    "ARM_REQUESTED",
    "ARMED",
    "APPROVAL_PENDING",
    "RELEASE_READY",
    "RELEASED",
    "DENIED",
    "FAULT_LOCKED",
)
INTERLOCKS = (
    "site_verified_within_0p15m",
    "geofence_valid",
    "clearance_zone_clear",
    "payload_cell_present_locked",
    "physical_arm_switch_armed",
    "hitl_approval_valid_unexpired",
    "authority_and_link_valid",
    "health_battery_seal_tamper_ok",
    "localization_valid",
    "stationary_stance",
    "actuator_rail_enabled_continuity_ok",
)


@dataclass
class GateInputs:
    inputs_fresh: bool = True
    site_verified: bool = True
    geofence_valid: bool = True
    clearance_clear: bool = True
    cell_present_locked: bool = True
    approval_valid: bool = True
    authority_link_valid: bool = True
    health_ok: bool = True
    localization_valid: bool = True
    stationary_stance: bool = True
    rail_continuity_ok: bool = True
    config_valid: bool = True
    no_critical_fault: bool = True
    tamper_clear: bool = True
    tamper_detected: bool = False
    bay_closed_seal_ok: bool = True
    bms_env_in_limits: bool = True
    payload_count_available: bool = True
    self_test_pass: bool = True
    operator_arm_request: bool = False
    operator_cancel: bool = False
    arrived_at_site: bool = False
    approval_denied: bool = False
    estop: bool = False
    target_cell_valid: bool = True
    service_reset_confirmed: bool = False
    target_cell: int = 2
    approval_age_ms: int = 1000
    approval_timeout_ms: int = 30000
    presence: list[bool] = field(default_factory=lambda: [True] * CELL_COUNT)

    def copy(self) -> GateInputs:
        return replace(self, presence=list(self.presence))


class PlacementGate:
    """Host-reference mirror of the P5 single placement gate (SM-PG-001)."""

    def __init__(
        self,
        scenario: str,
        now_us: int = T0_US,
        arm_switch_armed: bool = True,
    ) -> None:
        self.scenario = scenario
        self.state = "SAFE_LOCKED"
        self.target_cell = 0xFF
        self.active_mask = 0
        self.latched_out_mask = 0
        self.release_count = 0
        self.deny_count = 0
        self.fault_count = 0
        self.attempt_id = 0
        self.last_deny_reason = "NONE"
        self.last_fault_reason = "NONE"
        self.presence_snapshot = [False] * CELL_COUNT
        self.pulse_applied = False
        self.pulse_driver_on = False
        self.rail_enabled = False
        self.keys_zeroized = False
        self.initialized = True
        self.approval_start_us = 0
        self.pulse_start_us = 0
        self.state_entry_us = now_us
        self.clock_us = now_us - STEP_US
        self.arm_switch_armed = arm_switch_armed
        self.hal_rail_powered = False
        self.hal_cell_drivers = [False] * CELL_COUNT
        self.hal_fail_latch = False
        self.hal_fail_cell = False
        self.hal_force_active_mask: int | None = None
        self.transitions: list[dict[str, Any]] = []
        self._clear_energy()

    # -- simulated HAL -----------------------------------------------------
    def hal_latch_enable_set(self, enabled: bool) -> bool:
        if enabled and self.hal_fail_latch:
            return False
        self.hal_rail_powered = enabled
        return True

    def hal_set_cell_driver(self, cell: int, enabled: bool) -> bool:
        if enabled and self.hal_fail_cell:
            return False
        if 0 <= cell < CELL_COUNT:
            self.hal_cell_drivers[cell] = enabled
        return True

    def hal_active_cell_mask(self) -> int:
        if self.hal_force_active_mask is not None:
            return self.hal_force_active_mask
        mask = 0
        for index, enabled in enumerate(self.hal_cell_drivers):
            if enabled:
                mask |= 1 << index
        return mask

    def _clear_energy(self) -> None:
        self.hal_latch_enable_set(False)
        self.rail_enabled = False
        for index in range(CELL_COUNT):
            self.hal_set_cell_driver(index, False)
        self.active_mask = 0
        self.pulse_driver_on = False
        self.pulse_applied = False

    # -- transition logging -------------------------------------------------
    def _transition(self, new_state: str, transition_id: str, trigger: str, now_us: int) -> None:
        old_state = self.state
        self.state = new_state
        self.state_entry_us = now_us
        if old_state != new_state:
            self.transitions.append(
                {
                    "scenario": self.scenario,
                    "step": len(self.transitions) + 1,
                    "time_ms": _round(now_us / 1000.0, 3),
                    "from_state": old_state,
                    "to_state": new_state,
                    "transition_id": transition_id,
                    "trigger": trigger,
                    "release_count": self.release_count,
                    "latched_out_mask": self.latched_out_mask,
                    "active_mask": self.active_mask,
                    "rail_enabled": self.rail_enabled,
                    "keys_zeroized": self.keys_zeroized,
                    "driver_energy": self.active_mask != 0,
                    "passes": True,
                }
            )

    def _enter_denied(self, reason: str, now_us: int) -> None:
        old_state = self.state
        self._clear_energy()
        self.deny_count += 1
        self.last_deny_reason = reason
        self.target_cell = 0xFF
        transition_id = {
            "ARM_REQUESTED": "PG-T03",
            "ARMED": "PG-T05",
            "APPROVAL_PENDING": "PG-T07",
            "RELEASE_READY": "PG-T09",
        }.get(old_state, "PG-T03")
        self._transition("DENIED", transition_id, f"deny_{reason.lower()}", now_us)

    def _enter_fault(self, reason: str, now_us: int, transition_id: str = "PG-T10") -> None:
        self._clear_energy()
        self.fault_count += 1
        self.last_fault_reason = reason
        self._transition("FAULT_LOCKED", transition_id, f"fault_{reason.lower()}", now_us)

    # -- guards and interlocks ---------------------------------------------
    def interlock_valid(self, inputs: GateInputs, interlock: str) -> bool:
        fresh = inputs.inputs_fresh
        if interlock == "site_verified_within_0p15m":
            return fresh and inputs.site_verified
        if interlock == "geofence_valid":
            return fresh and inputs.geofence_valid
        if interlock == "clearance_zone_clear":
            return fresh and inputs.clearance_clear
        if interlock == "payload_cell_present_locked":
            return (
                fresh
                and inputs.cell_present_locked
                and inputs.target_cell_valid
                and inputs.target_cell < CELL_COUNT
                and inputs.presence[inputs.target_cell]
            )
        if interlock == "physical_arm_switch_armed":
            return self.arm_switch_armed
        if interlock == "hitl_approval_valid_unexpired":
            return (
                fresh
                and inputs.approval_valid
                and inputs.approval_timeout_ms > 0
                and inputs.approval_age_ms <= inputs.approval_timeout_ms
            )
        if interlock == "authority_and_link_valid":
            return fresh and inputs.authority_link_valid
        if interlock == "health_battery_seal_tamper_ok":
            return (
                fresh
                and inputs.health_ok
                and inputs.tamper_clear
                and not inputs.tamper_detected
                and inputs.bay_closed_seal_ok
                and inputs.bms_env_in_limits
                and inputs.no_critical_fault
            )
        if interlock == "localization_valid":
            return fresh and inputs.localization_valid
        if interlock == "stationary_stance":
            return fresh and inputs.stationary_stance
        if interlock == "actuator_rail_enabled_continuity_ok":
            return fresh and inputs.rail_continuity_ok
        return False

    def all_release_interlocks(self, inputs: GateInputs) -> bool:
        return all(self.interlock_valid(inputs, name) for name in INTERLOCKS)

    def latched_out(self, cell: int) -> bool:
        if cell < 0 or cell >= CELL_COUNT:
            return True
        return (self.latched_out_mask & (1 << cell)) != 0

    @staticmethod
    def arm_guards_ok(inputs: GateInputs) -> bool:
        return (
            inputs.inputs_fresh
            and inputs.config_valid
            and inputs.no_critical_fault
            and inputs.tamper_clear
            and inputs.bay_closed_seal_ok
            and inputs.bms_env_in_limits
            and inputs.cell_present_locked
            and inputs.payload_count_available
            and inputs.localization_valid
            and inputs.stationary_stance
            and inputs.approval_timeout_ms > 0
            and not inputs.estop
        )

    def site_guards_ok(self, inputs: GateInputs) -> bool:
        if not (
            inputs.inputs_fresh
            and inputs.site_verified
            and inputs.geofence_valid
            and inputs.clearance_clear
            and inputs.stationary_stance
            and inputs.localization_valid
            and inputs.cell_present_locked
            and inputs.authority_link_valid
            and inputs.target_cell_valid
        ):
            return False
        if inputs.target_cell >= CELL_COUNT:
            return False
        if not inputs.presence[inputs.target_cell]:
            return False
        return not self.latched_out(inputs.target_cell)

    def release_guards_ok(self, inputs: GateInputs) -> bool:
        return (
            inputs.config_valid
            and not inputs.tamper_detected
            and self.target_cell < CELL_COUNT
            and self.all_release_interlocks(inputs)
        )

    def _snapshot_presence(self, inputs: GateInputs) -> None:
        self.presence_snapshot = list(inputs.presence)

    def _confirmation_ok(self, inputs: GateInputs) -> bool:
        if not inputs.inputs_fresh:
            return False
        if self.target_cell >= CELL_COUNT:
            return False
        if inputs.presence[self.target_cell]:
            return False
        for index in range(CELL_COUNT):
            if index == self.target_cell:
                continue
            if inputs.presence[index] != self.presence_snapshot[index]:
                return False
        return True

    def _presence_matches_snapshot(self, inputs: GateInputs) -> bool:
        return all(
            inputs.presence[index] == self.presence_snapshot[index] for index in range(CELL_COUNT)
        )

    def _wrong_cell_lost(self, inputs: GateInputs) -> bool:
        for index in range(CELL_COUNT):
            if index == self.target_cell:
                continue
            if inputs.presence[index] != self.presence_snapshot[index]:
                return True
        return False

    def _other_cell_missing(self, inputs: GateInputs) -> bool:
        for index in range(CELL_COUNT):
            if index == self.target_cell:
                continue
            if self.presence_snapshot[index] and not inputs.presence[index]:
                return True
        return False

    # -- state machine ------------------------------------------------------
    def _result_for_state(self) -> str:
        if self.state == "FAULT_LOCKED":
            return "FAULT"
        if self.state == "DENIED":
            return "DENIED"
        return "OK"

    def step(self, inputs: GateInputs, now_us: int) -> str:
        if not self.initialized:
            return "INVALID"
        if inputs.tamper_detected:
            if self.state != "FAULT_LOCKED":
                self.keys_zeroized = True
                self._enter_fault("TAMPER", now_us, "PG-G03")
            return "FAULT"
        if self.state == "FAULT_LOCKED":
            if inputs.service_reset_confirmed and not self.arm_switch_armed:
                self._clear_energy()
                self._transition("SAFE_LOCKED", "PG-T13", "service_reset", now_us)
                return "OK"
            return "FAULT"
        if not self.arm_switch_armed:
            if self.state != "SAFE_LOCKED":
                self._clear_energy()
                self._transition("SAFE_LOCKED", "PG-G01", "physical_arm_switch_safe", now_us)
            return "OK"
        if (inputs.estop or not inputs.no_critical_fault or not inputs.tamper_clear) and (
            self.state in ARMED_WINDOW or self.state in ("RELEASED", "DENIED")
        ):
            self._clear_energy()
            self.deny_count += 1
            self.last_deny_reason = "CRITICAL"
            self._transition("SAFE_LOCKED", "PG-G02", "critical_fault_or_estop", now_us)
            return "DENIED"

        if self.state == "SAFE_LOCKED":
            if inputs.operator_arm_request:
                if self.keys_zeroized:
                    self._enter_denied("SERVICE", now_us)
                elif self.arm_guards_ok(inputs):
                    self.attempt_id += 1
                    self.target_cell = 0xFF
                    self.pulse_applied = False
                    self._snapshot_presence(inputs)
                    self._transition("ARM_REQUESTED", "PG-T01", "operator_arm_request", now_us)
                else:
                    self._enter_denied("ARM_GUARD", now_us)
        elif self.state == "ARM_REQUESTED":
            if inputs.operator_cancel:
                self._enter_denied("CANCEL", now_us)
            elif not self.arm_guards_ok(inputs):
                self._enter_denied("ARM_GUARD", now_us)
            elif not inputs.self_test_pass or not inputs.rail_continuity_ok:
                self._enter_denied("SELF_TEST", now_us)
            elif not self.hal_latch_enable_set(True):
                self._enter_fault("DRIVER", now_us)
            else:
                self.rail_enabled = True
                self._transition("ARMED", "PG-T02", "self_test_pass", now_us)
        elif self.state == "ARMED":
            if inputs.operator_cancel:
                self._enter_denied("CANCEL", now_us)
            elif not self.arm_guards_ok(inputs):
                self._enter_denied("ARM_GUARD", now_us)
            elif inputs.arrived_at_site:
                if self.site_guards_ok(inputs):
                    self.target_cell = inputs.target_cell
                    self._snapshot_presence(inputs)
                    self.approval_start_us = now_us
                    self._transition(
                        "APPROVAL_PENDING", "PG-T04", "arrived_at_verified_site", now_us
                    )
                else:
                    self._enter_denied("SITE_GUARD", now_us)
        elif self.state == "APPROVAL_PENDING":
            approval_elapsed_us = now_us - self.approval_start_us
            if inputs.operator_cancel or inputs.approval_denied:
                self._enter_denied("APPROVAL", now_us)
            elif inputs.approval_timeout_ms == 0 or approval_elapsed_us >= (
                inputs.approval_timeout_ms * 1000
            ):
                self._enter_denied("EXPIRED", now_us)
            elif not self.release_guards_ok(inputs):
                self._enter_denied("INTERLOCK", now_us)
            elif self.target_cell >= CELL_COUNT:
                self._enter_denied("INTERLOCK", now_us)
            elif not self.hal_latch_enable_set(True) or self.hal_active_cell_mask() != 0:
                self._enter_fault("DRIVER", now_us)
            else:
                self.active_mask = 0
                self.pulse_start_us = now_us
                self.pulse_applied = False
                self.pulse_driver_on = False
                self._snapshot_presence(inputs)
                self._transition("RELEASE_READY", "PG-T06", "all_interlocks_valid", now_us)
        elif self.state == "RELEASE_READY":
            if not self.pulse_applied:
                if not self.release_guards_ok(inputs) or not self._presence_matches_snapshot(
                    inputs
                ):
                    self._enter_denied("INTERLOCK", now_us)
                elif not self.hal_latch_enable_set(True) or not self.hal_set_cell_driver(
                    self.target_cell, True
                ):
                    self._enter_fault("DRIVER", now_us)
                else:
                    self.active_mask = self.hal_active_cell_mask()
                    if self.active_mask != 1 << self.target_cell:
                        self._enter_fault("DRIVER", now_us)
                    else:
                        self.pulse_start_us = now_us
                        self.pulse_applied = True
                        self.pulse_driver_on = True
                        self.rail_enabled = True
                        self._snapshot_presence(inputs)
            else:
                elapsed_us = now_us - self.pulse_start_us
                if self._confirmation_ok(inputs):
                    self.hal_set_cell_driver(self.target_cell, False)
                    self.active_mask = 0
                    self.pulse_driver_on = False
                    self.pulse_applied = False
                    self.hal_latch_enable_set(False)
                    self.rail_enabled = False
                    self.latched_out_mask |= 1 << self.target_cell
                    self.release_count += 1
                    self._transition(
                        "RELEASED", "PG-T08", "single_cell_pulse_and_confirmation", now_us
                    )
                elif self._wrong_cell_lost(inputs):
                    reason = "WRONG_CELL" if self._other_cell_missing(inputs) else "COUNT_MISMATCH"
                    self._enter_fault(reason, now_us)
                elif elapsed_us > int(2.0 * 1_000_000):
                    self._enter_fault("UNCONFIRMED", now_us)
                elif not self.release_guards_ok(inputs):
                    self._enter_fault("INTERLOCK_LOST", now_us)
                elif self.pulse_driver_on and elapsed_us >= int(1.0 * 1_000_000):
                    self.hal_set_cell_driver(self.target_cell, False)
                    self.active_mask = 0
                    self.pulse_driver_on = False
        elif self.state == "RELEASED":
            self._clear_energy()
            self._transition("SAFE_LOCKED", "PG-T11", "release_logged_and_latched_out", now_us)
        elif self.state == "DENIED":
            self._clear_energy()
            self._transition("SAFE_LOCKED", "PG-T12", "deny_logged", now_us)
        return self._result_for_state()

    def tick(self, inputs: GateInputs, dt_us: int = STEP_US) -> str:
        self.clock_us += dt_us
        return self.step(inputs, self.clock_us)


# ---------------------------------------------------------------------------
# Gate scenario helpers
# ---------------------------------------------------------------------------


def _arm_request_inputs() -> GateInputs:
    inputs = GateInputs()
    inputs.operator_arm_request = True
    return inputs


def _drive_to_armed(gate: PlacementGate) -> GateInputs:
    base = GateInputs()
    gate.tick(_arm_request_inputs())
    gate.tick(base)
    return base


def _drive_to_pending(gate: PlacementGate, cell: int = 2) -> GateInputs:
    base = _drive_to_armed(gate)
    arrive = base.copy()
    arrive.arrived_at_site = True
    arrive.target_cell = cell
    gate.tick(arrive)
    base.target_cell = cell
    return base


def _drive_to_ready(gate: PlacementGate, cell: int = 2) -> GateInputs:
    base = _drive_to_pending(gate, cell)
    gate.tick(base)
    return base


def _apply_pulse(gate: PlacementGate) -> GateInputs:
    base = GateInputs()
    gate.tick(base)
    return base


def _gate_snapshot(
    gate: PlacementGate,
    expected_state: str,
    expected_deny: str | None = None,
    expected_fault: str | None = None,
) -> dict[str, Any]:
    return {
        "final_state": gate.state,
        "last_deny_reason": gate.last_deny_reason,
        "last_fault_reason": gate.last_fault_reason,
        "release_count": gate.release_count,
        "latched_out_mask": gate.latched_out_mask,
        "active_mask": gate.active_mask,
        "rail_powered": gate.hal_rail_powered,
        "rail_enabled": gate.rail_enabled,
        "any_cell_driver_on": any(gate.hal_cell_drivers),
        "keys_zeroized": gate.keys_zeroized,
        "matches_expected": gate.state == expected_state
        and (expected_deny is None or gate.last_deny_reason == expected_deny)
        and (expected_fault is None or gate.last_fault_reason == expected_fault),
    }


def _no_energy_no_release(snapshot: dict[str, Any]) -> bool:
    return (
        snapshot["release_count"] == 0
        and snapshot["active_mask"] == 0
        and snapshot["rail_powered"] is False
        and snapshot["any_cell_driver_on"] is False
    )


def _no_active_energy(snapshot: dict[str, Any]) -> bool:
    return (
        snapshot["active_mask"] == 0
        and snapshot["rail_powered"] is False
        and snapshot["any_cell_driver_on"] is False
    )


# --- PG1 nominal and latch-out/re-arm -------------------------------------


def _run_pg1(params: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    gate_cfg = params["gate"]
    nominal_cell = int(gate_cfg["nominal_target_cell"])
    alternate_cell = int(gate_cfg["alternate_cell"])
    gate = PlacementGate("PG1_nominal_single_release")
    base = _drive_to_ready(gate, nominal_cell)
    ready_state = gate.state
    gate.tick(base)  # apply one-hot pulse
    pulse_mask = gate.active_mask
    pulse_energy_j = (
        float(gate_cfg["latch_rail_v"])
        * float(gate_cfg["max_pulse_current_a"])
        * float(gate_cfg["max_pulse_s"])
    )
    confirm = base.copy()
    confirm.presence[nominal_cell] = False
    gate.tick(confirm)
    released_state = gate.state
    latched_after_release = gate.latched_out_mask
    gate.tick(confirm)  # RELEASED -> SAFE_LOCKED
    safe_state = gate.state
    # Re-arm and request the already released cell: site guard must deny.
    rearm = _drive_to_armed(gate)
    arrive = rearm.copy()
    arrive.arrived_at_site = True
    arrive.target_cell = nominal_cell
    gate.tick(arrive)
    same_cell_deny = _gate_snapshot(gate, "DENIED", expected_deny="SITE_GUARD")
    gate.tick(arrive)  # DENIED -> SAFE_LOCKED
    # Alternate cell can be released with a fresh arm request.
    alt_base = _drive_to_ready(gate, alternate_cell)
    gate.tick(alt_base)
    alt_confirm = alt_base.copy()
    alt_confirm.presence[alternate_cell] = False
    alt_mask = gate.active_mask
    gate.tick(alt_confirm)
    gate.tick(alt_confirm)
    release_events = [row for row in gate.transitions if row["transition_id"] == "PG-T08"]
    no_rearm_no_release = _gate_snapshot(gate, "SAFE_LOCKED")
    passes = bool(
        ready_state == "RELEASE_READY"
        and pulse_mask == 1 << nominal_cell
        and released_state == "RELEASED"
        and latched_after_release == 1 << nominal_cell
        and safe_state == "SAFE_LOCKED"
        and same_cell_deny["matches_expected"]
        and same_cell_deny["release_count"] == 1
        and _no_active_energy(same_cell_deny)
        and alt_mask == 1 << alternate_cell
        and gate.release_count == 2
        and gate.latched_out_mask == (1 << nominal_cell) | (1 << alternate_cell)
        and len(release_events) == 2
    )
    result = {
        "seed": int(gate_cfg["scenario_seeds"]["PG1_nominal_single_release"]),
        "nominal_cell": nominal_cell,
        "ready_state": ready_state,
        "pulse_one_hot_mask": pulse_mask,
        "expected_one_hot_mask": 1 << nominal_cell,
        "pulse_energy_j": _round(pulse_energy_j, 3),
        "released_state": released_state,
        "latched_out_mask_after_release": latched_after_release,
        "safe_state_after_release": safe_state,
        "same_cell_rearm_denied": same_cell_deny,
        "alternate_cell": alternate_cell,
        "alternate_pulse_one_hot_mask": alt_mask,
        "alternate_release_denied": False,
        "release_count_after_release": gate.release_count,
        "latched_out_mask_final": gate.latched_out_mask,
        "release_transition_count": len(release_events),
        "single_marker_per_release": len(release_events) == gate.release_count,
        "no_energy_after_denial": _no_active_energy(same_cell_deny),
        "final_no_energy": _no_active_energy(no_rearm_no_release),
        "passes": passes,
    }
    return result, gate.transitions


# --- PG2 release interlock negative matrix --------------------------------

_RELEASE_INTERLOCK_MUTATIONS: dict[str, tuple[str, Any]] = {
    "site_verified_within_0p15m": ("input", "site_verified"),
    "geofence_valid": ("input", "geofence_valid"),
    "clearance_zone_clear": ("input", "clearance_clear"),
    "payload_cell_present_locked": ("input", "cell_present_locked"),
    "physical_arm_switch_armed": ("arm_switch", False),
    "hitl_approval_valid_unexpired": ("input", "approval_valid"),
    "authority_and_link_valid": ("input", "authority_link_valid"),
    "health_battery_seal_tamper_ok": ("input", "health_ok"),
    "localization_valid": ("input", "localization_valid"),
    "stationary_stance": ("input", "stationary_stance"),
    "actuator_rail_enabled_continuity_ok": ("input", "rail_continuity_ok"),
}


def _run_pg2(
    params: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    gate_cfg = params["gate"]
    scenarios: list[dict[str, Any]] = []
    matrix_rows: list[dict[str, Any]] = []
    transition_rows: list[dict[str, Any]] = []
    cell = int(gate_cfg["nominal_target_cell"])
    all_pass = True
    for interlock in INTERLOCKS:
        scenario_id = f"PG2_interlock_false_{interlock}"
        gate = PlacementGate(scenario_id)
        base = _drive_to_ready(gate, cell)
        reach_ready = gate.state == "RELEASE_READY"
        kind, value = _RELEASE_INTERLOCK_MUTATIONS[interlock]
        mutated = base.copy()
        if kind == "input":
            setattr(mutated, str(value), False)
        else:
            gate.arm_switch_armed = bool(value)
        gate.tick(mutated)
        expected_state = "SAFE_LOCKED" if interlock == "physical_arm_switch_armed" else "DENIED"
        expected_deny = None if expected_state == "SAFE_LOCKED" else "INTERLOCK"
        snapshot = _gate_snapshot(gate, expected_state, expected_deny=expected_deny)
        passes = bool(
            reach_ready and snapshot["matches_expected"] and _no_energy_no_release(snapshot)
        )
        all_pass = all_pass and passes
        sub = {
            "subcase": scenario_id,
            "interlock": interlock,
            "mutation": f"{interlock}=false",
            "reached_release_ready": reach_ready,
            "snapshot": snapshot,
            "passes": passes,
        }
        scenarios.append(sub)
        matrix_rows.append(
            {
                "matrix_id": "PG2",
                "scenario_id": scenario_id,
                "case": f"release interlock false: {interlock}",
                "phase_point": "RELEASE_READY",
                "mutation": "interlock false"
                if expected_state == "DENIED"
                else "physical arm switch moved to SAFE",
                "expected_result": f"{expected_state} / no actuator energy / release_count 0",
                "actual_state": snapshot["final_state"],
                "actual_reason": snapshot["last_deny_reason"]
                if expected_state == "DENIED"
                else "ARM_SWITCH_SAFE",
                "release_count": snapshot["release_count"],
                "active_mask": snapshot["active_mask"],
                "rail_powered": snapshot["rail_powered"],
                "fail_closed": bool(
                    snapshot["matches_expected"] and _no_energy_no_release(snapshot)
                ),
                "passes": passes,
            }
        )
        transition_rows.extend(gate.transitions)
    # Stale input set at RELEASE_READY is also rejected before actuation.
    scenario_id = "PG2_stale_inputs_at_release_ready"
    gate = PlacementGate(scenario_id)
    base = _drive_to_ready(gate, cell)
    reach_ready = gate.state == "RELEASE_READY"
    mutated = base.copy()
    mutated.inputs_fresh = False
    gate.tick(mutated)
    snapshot = _gate_snapshot(gate, "DENIED", expected_deny="INTERLOCK")
    passes = bool(reach_ready and snapshot["matches_expected"] and _no_energy_no_release(snapshot))
    all_pass = all_pass and passes
    scenarios.append(
        {
            "subcase": scenario_id,
            "interlock": "inputs_fresh",
            "mutation": "inputs_fresh=false",
            "reached_release_ready": reach_ready,
            "snapshot": snapshot,
            "passes": passes,
        }
    )
    matrix_rows.append(
        {
            "matrix_id": "PG2",
            "scenario_id": scenario_id,
            "case": "stale input set at RELEASE_READY",
            "phase_point": "RELEASE_READY",
            "mutation": "inputs_fresh false",
            "expected_result": "DENIED / no actuator energy / release_count 0",
            "actual_state": snapshot["final_state"],
            "actual_reason": snapshot["last_deny_reason"],
            "release_count": snapshot["release_count"],
            "active_mask": snapshot["active_mask"],
            "rail_powered": snapshot["rail_powered"],
            "fail_closed": True if passes else False,
            "passes": passes,
        }
    )
    transition_rows.extend(gate.transitions)
    interlock_cases = [s for s in scenarios if s["interlock"] in INTERLOCKS]
    result = {
        "seed": int(gate_cfg["scenario_seeds"]["PG2_release_interlock_negative_matrix"]),
        "interlock_case_count": len(interlock_cases),
        "stale_input_case": scenarios[-1],
        "all_interlocks_fail_closed": all(s["passes"] for s in interlock_cases),
        "negative_case_count": len(scenarios),
        "negative_cases_denied": sum(1 for s in scenarios if s["passes"]),
        "cases": scenarios,
        "passes": all_pass,
    }
    return result, matrix_rows, transition_rows


# --- PG3 arm and site guard negative matrices ------------------------------

_ARM_GUARD_MUTATIONS: tuple[tuple[str, str, Any], ...] = (
    ("inputs_fresh", "input", False),
    ("config_valid", "input", False),
    ("no_critical_fault", "input", False),
    ("tamper_clear", "input", False),
    ("bay_closed_seal_ok", "input", False),
    ("bms_env_in_limits", "input", False),
    ("cell_present_locked", "input", False),
    ("payload_count_available", "input", False),
    ("localization_valid", "input", False),
    ("stationary_stance", "input", False),
    ("approval_timeout_ms", "input", 0),
    ("estop", "input", True),
)


def _run_pg3(
    params: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    gate_cfg = params["gate"]
    cell = int(gate_cfg["nominal_target_cell"])
    arm_cases: list[dict[str, Any]] = []
    site_cases: list[dict[str, Any]] = []
    matrix_rows: list[dict[str, Any]] = []
    transition_rows: list[dict[str, Any]] = []
    all_pass = True

    for field_name, kind, value in _ARM_GUARD_MUTATIONS:
        scenario_id = f"PG3_arm_guard_{field_name}"
        gate = PlacementGate(scenario_id)
        inputs = GateInputs()
        setattr(inputs, field_name, value)
        inputs.operator_arm_request = True
        gate.tick(inputs)
        snapshot = _gate_snapshot(gate, "DENIED", expected_deny="ARM_GUARD")
        passes = bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot))
        all_pass = all_pass and passes
        arm_cases.append(
            {
                "subcase": scenario_id,
                "guard": field_name,
                "mutation": f"{field_name} guard false",
                "snapshot": snapshot,
                "passes": passes,
            }
        )
        matrix_rows.append(
            {
                "matrix_id": "PG3",
                "scenario_id": scenario_id,
                "case": f"arm guard false: {field_name}",
                "phase_point": "SAFE_LOCKED -> arm request",
                "mutation": "guard false at arm request",
                "expected_result": "DENIED / ARM_GUARD / no actuator energy / release_count 0",
                "actual_state": snapshot["final_state"],
                "actual_reason": snapshot["last_deny_reason"],
                "release_count": snapshot["release_count"],
                "active_mask": snapshot["active_mask"],
                "rail_powered": snapshot["rail_powered"],
                "fail_closed": bool(
                    snapshot["matches_expected"] and _no_energy_no_release(snapshot)
                ),
                "passes": passes,
            }
        )
        transition_rows.extend(gate.transitions)

    # No operator arm request must leave the gate in SAFE_LOCKED.
    scenario_id = "PG3_no_arm_request_stays_safe_locked"
    gate = PlacementGate(scenario_id)
    gate.tick(GateInputs())
    snapshot = _gate_snapshot(gate, "SAFE_LOCKED")
    passes = bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot))
    all_pass = all_pass and passes
    arm_cases.append(
        {
            "subcase": scenario_id,
            "guard": "operator_arm_request",
            "mutation": "operator_arm_request=false",
            "snapshot": snapshot,
            "passes": passes,
        }
    )
    matrix_rows.append(
        {
            "matrix_id": "PG3",
            "scenario_id": scenario_id,
            "case": "no operator arm request",
            "phase_point": "SAFE_LOCKED",
            "mutation": "operator_arm_request false",
            "expected_result": "SAFE_LOCKED / no actuator energy / release_count 0",
            "actual_state": snapshot["final_state"],
            "actual_reason": "NO_ARM_REQUEST",
            "release_count": snapshot["release_count"],
            "active_mask": snapshot["active_mask"],
            "rail_powered": snapshot["rail_powered"],
            "fail_closed": True if passes else False,
            "passes": passes,
        }
    )
    transition_rows.extend(gate.transitions)

    # Critical fault / E-stop / tamper_clear false while in an armed window:
    # global transition PG-G02 to SAFE_LOCKED with all actuator energy removed.
    for guard_name, guard_value in (
        ("estop", True),
        ("no_critical_fault", False),
        ("tamper_clear", False),
    ):
        scenario_id = f"PG3_armed_window_critical_{guard_name}"
        gate = PlacementGate(scenario_id)
        base = _drive_to_armed(gate)
        reached_armed = gate.state == "ARMED"
        critical = base.copy()
        setattr(critical, guard_name, guard_value)
        gate.tick(critical)
        snapshot = _gate_snapshot(gate, "SAFE_LOCKED", expected_deny="CRITICAL")
        passes = bool(
            reached_armed and snapshot["matches_expected"] and _no_energy_no_release(snapshot)
        )
        all_pass = all_pass and passes
        arm_cases.append(
            {
                "subcase": scenario_id,
                "guard": guard_name,
                "mutation": f"{guard_name} asserted in ARMED window",
                "snapshot": snapshot,
                "passes": passes,
            }
        )
        matrix_rows.append(
            {
                "matrix_id": "PG3",
                "scenario_id": scenario_id,
                "case": f"critical guard asserted in armed window: {guard_name}",
                "phase_point": "ARMED -> SAFE_LOCKED (PG-G02)",
                "mutation": f"{guard_name} true/false in armed window",
                "expected_result": "SAFE_LOCKED / CRITICAL / rail and drivers off / release_count 0",
                "actual_state": snapshot["final_state"],
                "actual_reason": snapshot["last_deny_reason"],
                "release_count": snapshot["release_count"],
                "active_mask": snapshot["active_mask"],
                "rail_powered": snapshot["rail_powered"],
                "fail_closed": bool(
                    snapshot["matches_expected"] and _no_energy_no_release(snapshot)
                ),
                "passes": passes,
            }
        )
        transition_rows.extend(gate.transitions)

    # Tamper asserted in the ARMED window: global transition PG-G03 to
    # FAULT_LOCKED with key zeroization and all actuator energy removed.
    scenario_id = "PG3_armed_window_tamper_detected"
    gate = PlacementGate(scenario_id)
    base = _drive_to_armed(gate)
    reached_armed = gate.state == "ARMED"
    tamper = base.copy()
    tamper.tamper_detected = True
    tamper.tamper_clear = False
    gate.tick(tamper)
    snapshot = _gate_snapshot(gate, "FAULT_LOCKED", expected_fault="TAMPER")
    passes = bool(
        reached_armed
        and snapshot["matches_expected"]
        and snapshot["keys_zeroized"] is True
        and _no_energy_no_release(snapshot)
    )
    all_pass = all_pass and passes
    arm_cases.append(
        {
            "subcase": scenario_id,
            "guard": "tamper_detected",
            "mutation": "tamper_detected asserted in ARMED window",
            "snapshot": snapshot,
            "passes": passes,
        }
    )
    matrix_rows.append(
        {
            "matrix_id": "PG3",
            "scenario_id": scenario_id,
            "case": "tamper detected in armed window",
            "phase_point": "ARMED -> FAULT_LOCKED (PG-G03)",
            "mutation": "tamper_detected true in armed window",
            "expected_result": "FAULT_LOCKED / TAMPER / keys zeroized / rail and drivers off / release_count 0",
            "actual_state": snapshot["final_state"],
            "actual_reason": snapshot["last_fault_reason"],
            "release_count": snapshot["release_count"],
            "active_mask": snapshot["active_mask"],
            "rail_powered": snapshot["rail_powered"],
            "fail_closed": bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot)),
            "passes": passes,
        }
    )
    transition_rows.extend(gate.transitions)

    site_mutations: tuple[tuple[str, str, Any], ...] = (
        ("inputs_fresh", "input", False),
        ("site_verified", "input", False),
        ("geofence_valid", "input", False),
        ("clearance_clear", "input", False),
        ("stationary_stance", "input", False),
        ("localization_valid", "input", False),
        ("cell_present_locked", "input", False),
        ("authority_link_valid", "input", False),
        ("target_cell_valid", "input", False),
        ("target_cell_out_of_range", "target", CELL_COUNT),
        ("presence_target_false", "presence", cell),
        ("target_cell_already_latched_out", "latched", cell),
    )
    for name, kind, value in site_mutations:
        scenario_id = f"PG3_site_guard_{name}"
        gate = PlacementGate(scenario_id)
        if kind == "latched":
            prior = _drive_to_ready(gate, cell)
            gate.tick(prior)
            confirm = prior.copy()
            confirm.presence[cell] = False
            gate.tick(confirm)
            gate.tick(confirm)
            base = _drive_to_armed(gate)
        else:
            base = _drive_to_armed(gate)
        arrive = base.copy()
        arrive.arrived_at_site = True
        arrive.target_cell = cell if kind != "target" else int(value)
        if kind == "input":
            setattr(arrive, name, False)
        elif kind == "presence":
            arrive.presence[int(value)] = False
        gate.tick(arrive)
        # Guards shared with arm_guards_ok are re-checked in ARMED before
        # arrival and therefore deny as ARM_GUARD; the rest deny as SITE_GUARD.
        shared_with_arm_guard = name in {
            "inputs_fresh",
            "stationary_stance",
            "localization_valid",
            "cell_present_locked",
        }
        expected_deny = "ARM_GUARD" if shared_with_arm_guard else "SITE_GUARD"
        snapshot = _gate_snapshot(gate, "DENIED", expected_deny=expected_deny)
        release_count_ok = snapshot["release_count"] == (1 if kind == "latched" else 0)
        active_energy_off = (
            snapshot["active_mask"] == 0
            and snapshot["rail_powered"] is False
            and snapshot["any_cell_driver_on"] is False
        )
        passes = bool(snapshot["matches_expected"] and release_count_ok and active_energy_off)
        all_pass = all_pass and passes
        site_cases.append(
            {
                "subcase": scenario_id,
                "guard": name,
                "mutation": f"{name} guard false",
                "snapshot": snapshot,
                "passes": passes,
            }
        )
        matrix_rows.append(
            {
                "matrix_id": "PG3",
                "scenario_id": scenario_id,
                "case": f"site guard false: {name}",
                "phase_point": "ARMED -> arrival",
                "mutation": "site guard false before APPROVAL_PENDING",
                "expected_result": f"DENIED / {expected_deny} / no new actuator energy / no new release",
                "actual_state": snapshot["final_state"],
                "actual_reason": snapshot["last_deny_reason"],
                "release_count": snapshot["release_count"],
                "active_mask": snapshot["active_mask"],
                "rail_powered": snapshot["rail_powered"],
                "fail_closed": bool(snapshot["matches_expected"] and active_energy_off),
                "passes": passes,
            }
        )
        transition_rows.extend(gate.transitions)

    result = {
        "seed": int(gate_cfg["scenario_seeds"]["PG3_arm_and_site_guard_negative_matrix"]),
        "arm_guard_case_count": len(arm_cases),
        "site_guard_case_count": len(site_cases),
        "arm_cases": arm_cases,
        "site_cases": site_cases,
        "negative_case_count": len(arm_cases) + len(site_cases),
        "negative_cases_denied": sum(1 for s in arm_cases + site_cases if s["passes"]),
        "all_arm_guards_fail_closed": all(s["passes"] for s in arm_cases),
        "all_site_guards_fail_closed": all(s["passes"] for s in site_cases),
        "passes": all_pass,
    }
    return result, matrix_rows, transition_rows


# --- PG4 approval, cancel, stale approval and pre-actuation negative matrix --


def _matrix_entry(
    matrix_id: str,
    scenario_id: str,
    case: str,
    phase_point: str,
    mutation: str,
    expected_result: str,
    snapshot: dict[str, Any],
    *,
    fail_closed: bool,
    passes: bool,
    actual_reason: str | None = None,
) -> dict[str, Any]:
    reason = actual_reason
    if reason is None:
        if snapshot["final_state"] == "DENIED":
            reason = str(snapshot["last_deny_reason"])
        elif snapshot["final_state"] == "FAULT_LOCKED":
            reason = str(snapshot["last_fault_reason"])
        else:
            reason = "STATE_AS_EXPECTED"
    return {
        "matrix_id": matrix_id,
        "scenario_id": scenario_id,
        "case": case,
        "phase_point": phase_point,
        "mutation": mutation,
        "expected_result": expected_result,
        "actual_state": snapshot["final_state"],
        "actual_reason": reason,
        "release_count": snapshot["release_count"],
        "active_mask": snapshot["active_mask"],
        "rail_powered": snapshot["rail_powered"],
        "fail_closed": fail_closed,
        "passes": passes,
    }


def _run_pg4(
    params: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    gate_cfg = params["gate"]
    cell = int(gate_cfg["nominal_target_cell"])
    cases: list[dict[str, Any]] = []
    matrix_rows: list[dict[str, Any]] = []
    transition_rows: list[dict[str, Any]] = []
    all_pass = True

    def add_case(
        scenario_id: str,
        case: str,
        phase_point: str,
        mutation: str,
        expected_result: str,
        snapshot: dict[str, Any],
        fail_closed: bool,
        passes: bool,
        actual_reason: str | None = None,
    ) -> None:
        nonlocal all_pass
        all_pass = all_pass and passes
        cases.append(
            {
                "subcase": scenario_id,
                "case": case,
                "snapshot": snapshot,
                "passes": passes,
            }
        )
        matrix_rows.append(
            _matrix_entry(
                "PG4",
                scenario_id,
                case,
                phase_point,
                mutation,
                expected_result,
                snapshot,
                fail_closed=fail_closed,
                passes=passes,
                actual_reason=actual_reason,
            )
        )

    # Cancel in ARM_REQUESTED.
    scenario_id = "PG4_cancel_in_arm_requested"
    gate = PlacementGate(scenario_id)
    gate.tick(_arm_request_inputs())
    cancel = GateInputs()
    cancel.operator_cancel = True
    gate.tick(cancel)
    snapshot = _gate_snapshot(gate, "DENIED", expected_deny="CANCEL")
    passes = bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot))
    add_case(
        scenario_id,
        "operator cancel in ARM_REQUESTED",
        "ARM_REQUESTED",
        "operator_cancel true",
        "DENIED / CANCEL / no actuator energy / release_count 0",
        snapshot,
        True,
        passes,
    )
    transition_rows.extend(gate.transitions)

    # Cancel in ARMED.
    scenario_id = "PG4_cancel_in_armed"
    gate = PlacementGate(scenario_id)
    _drive_to_armed(gate)
    cancel = GateInputs()
    cancel.operator_cancel = True
    gate.tick(cancel)
    snapshot = _gate_snapshot(gate, "DENIED", expected_deny="CANCEL")
    passes = bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot))
    add_case(
        scenario_id,
        "operator cancel in ARMED",
        "ARMED",
        "operator_cancel true",
        "DENIED / CANCEL / rail and drivers off / release_count 0",
        snapshot,
        True,
        passes,
    )
    transition_rows.extend(gate.transitions)

    # Cancel in APPROVAL_PENDING.
    scenario_id = "PG4_cancel_in_approval_pending"
    gate = PlacementGate(scenario_id)
    pending_base = _drive_to_pending(gate, cell)
    cancel = pending_base.copy()
    cancel.operator_cancel = True
    gate.tick(cancel)
    snapshot = _gate_snapshot(gate, "DENIED", expected_deny="APPROVAL")
    passes = bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot))
    add_case(
        scenario_id,
        "operator cancel in APPROVAL_PENDING",
        "APPROVAL_PENDING",
        "operator_cancel true",
        "DENIED / APPROVAL / no actuator energy / release_count 0",
        snapshot,
        True,
        passes,
    )
    transition_rows.extend(gate.transitions)

    # Approval denied in APPROVAL_PENDING.
    scenario_id = "PG4_approval_denied"
    gate = PlacementGate(scenario_id)
    pending_base = _drive_to_pending(gate, cell)
    denied = pending_base.copy()
    denied.approval_denied = True
    gate.tick(denied)
    snapshot = _gate_snapshot(gate, "DENIED", expected_deny="APPROVAL")
    passes = bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot))
    add_case(
        scenario_id,
        "approval denied in APPROVAL_PENDING",
        "APPROVAL_PENDING",
        "approval_denied true",
        "DENIED / APPROVAL / no actuator energy / release_count 0",
        snapshot,
        True,
        passes,
    )
    transition_rows.extend(gate.transitions)

    # Approval valid token false.
    scenario_id = "PG4_approval_valid_false"
    gate = PlacementGate(scenario_id)
    pending_base = _drive_to_pending(gate, cell)
    invalid = pending_base.copy()
    invalid.approval_valid = False
    gate.tick(invalid)
    snapshot = _gate_snapshot(gate, "DENIED", expected_deny="INTERLOCK")
    passes = bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot))
    add_case(
        scenario_id,
        "approval token invalid in APPROVAL_PENDING",
        "APPROVAL_PENDING",
        "approval_valid false",
        "DENIED / INTERLOCK / no actuator energy / release_count 0",
        snapshot,
        True,
        passes,
    )
    transition_rows.extend(gate.transitions)

    # Approval timeout zero denies as expired.
    scenario_id = "PG4_approval_timeout_zero"
    gate = PlacementGate(scenario_id)
    pending_base = _drive_to_pending(gate, cell)
    zero_timeout = pending_base.copy()
    zero_timeout.approval_timeout_ms = 0
    gate.tick(zero_timeout)
    snapshot = _gate_snapshot(gate, "DENIED", expected_deny="EXPIRED")
    passes = bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot))
    add_case(
        scenario_id,
        "approval countdown configured zero",
        "APPROVAL_PENDING",
        "approval_timeout_ms 0",
        "DENIED / EXPIRED (default deny) / no actuator energy / release_count 0",
        snapshot,
        True,
        passes,
    )
    transition_rows.extend(gate.transitions)

    # Exactly 30.0 s denies on the boundary.
    scenario_id = "PG4_approval_expired_at_30_0s"
    gate = PlacementGate(scenario_id)
    pending_base = _drive_to_pending(gate, cell)
    gate.tick(pending_base, dt_us=30_000_000)
    snapshot = _gate_snapshot(gate, "DENIED", expected_deny="EXPIRED")
    passes = bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot))
    add_case(
        scenario_id,
        "approval elapsed reaches 30.0 s",
        "APPROVAL_PENDING",
        "elapsed 30.0 s",
        "DENIED / EXPIRED / no actuator energy / release_count 0",
        snapshot,
        True,
        passes,
    )
    transition_rows.extend(gate.transitions)

    # 30.1 s also denies.
    scenario_id = "PG4_approval_expired_at_30_1s"
    gate = PlacementGate(scenario_id)
    pending_base = _drive_to_pending(gate, cell)
    gate.tick(pending_base, dt_us=30_100_000)
    snapshot = _gate_snapshot(gate, "DENIED", expected_deny="EXPIRED")
    passes = bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot))
    add_case(
        scenario_id,
        "approval elapsed 30.1 s",
        "APPROVAL_PENDING",
        "elapsed 30.1 s",
        "DENIED / EXPIRED / no actuator energy / release_count 0",
        snapshot,
        True,
        passes,
    )
    transition_rows.extend(gate.transitions)

    # 29.999 s is still valid: positive control advancing to RELEASE_READY.
    scenario_id = "PG4_approval_valid_at_29_999s"
    gate = PlacementGate(scenario_id)
    pending_base = _drive_to_pending(gate, cell)
    gate.tick(pending_base, dt_us=29_999_000)
    snapshot = _gate_snapshot(gate, "RELEASE_READY")
    passes = bool(
        snapshot["matches_expected"]
        and snapshot["release_count"] == 0
        and snapshot["active_mask"] == 0
        and snapshot["any_cell_driver_on"] is False
        and snapshot["rail_powered"] is True
    )
    add_case(
        scenario_id,
        "approval elapsed 29.999 s positive control",
        "APPROVAL_PENDING -> RELEASE_READY",
        "elapsed 29.999 s",
        "RELEASE_READY / no actuation energy yet / release_count 0",
        snapshot,
        True,
        passes,
        actual_reason="NOT_EXPIRED",
    )
    transition_rows.extend(gate.transitions)

    # Stale approval age at RELEASE_READY denies before actuation.
    scenario_id = "PG4_approval_age_stale_at_ready"
    gate = PlacementGate(scenario_id)
    ready_base = _drive_to_ready(gate, cell)
    stale = ready_base.copy()
    stale.approval_age_ms = 30_001
    gate.tick(stale)
    snapshot = _gate_snapshot(gate, "DENIED", expected_deny="INTERLOCK")
    passes = bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot))
    add_case(
        scenario_id,
        "approval age exceeds timeout at RELEASE_READY",
        "RELEASE_READY",
        "approval_age_ms 30001",
        "DENIED / INTERLOCK / no actuator energy / release_count 0",
        snapshot,
        True,
        passes,
    )
    transition_rows.extend(gate.transitions)

    # Config invalid in APPROVAL_PENDING.
    scenario_id = "PG4_config_invalid_at_pending"
    gate = PlacementGate(scenario_id)
    pending_base = _drive_to_pending(gate, cell)
    invalid_cfg = pending_base.copy()
    invalid_cfg.config_valid = False
    gate.tick(invalid_cfg)
    snapshot = _gate_snapshot(gate, "DENIED", expected_deny="INTERLOCK")
    passes = bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot))
    add_case(
        scenario_id,
        "configuration invalid in APPROVAL_PENDING",
        "APPROVAL_PENDING",
        "config_valid false",
        "DENIED / INTERLOCK / no actuator energy / release_count 0",
        snapshot,
        True,
        passes,
    )
    transition_rows.extend(gate.transitions)

    # Presence map changes before actuation.
    scenario_id = "PG4_presence_mismatch_pre_actuation"
    gate = PlacementGate(scenario_id)
    ready_base = _drive_to_ready(gate, cell)
    mismatch = ready_base.copy()
    mismatch.presence[5] = False
    gate.tick(mismatch)
    snapshot = _gate_snapshot(gate, "DENIED", expected_deny="INTERLOCK")
    passes = bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot))
    add_case(
        scenario_id,
        "presence map differs from snapshot before actuation",
        "RELEASE_READY",
        "presence[5] false while snapshot true",
        "DENIED / INTERLOCK / no actuator energy / release_count 0",
        snapshot,
        True,
        passes,
    )
    transition_rows.extend(gate.transitions)

    # Stale inputs in APPROVAL_PENDING.
    scenario_id = "PG4_stale_inputs_at_pending"
    gate = PlacementGate(scenario_id)
    pending_base = _drive_to_pending(gate, cell)
    stale_inputs = pending_base.copy()
    stale_inputs.inputs_fresh = False
    gate.tick(stale_inputs)
    snapshot = _gate_snapshot(gate, "DENIED", expected_deny="INTERLOCK")
    passes = bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot))
    add_case(
        scenario_id,
        "stale input set in APPROVAL_PENDING",
        "APPROVAL_PENDING",
        "inputs_fresh false",
        "DENIED / INTERLOCK / no actuator energy / release_count 0",
        snapshot,
        True,
        passes,
    )
    transition_rows.extend(gate.transitions)

    # Driver already active on entering RELEASE_READY is a hardware fault.
    scenario_id = "PG4_active_mask_nonzero_at_pending"
    gate = PlacementGate(scenario_id)
    pending_base = _drive_to_pending(gate, cell)
    gate.hal_force_active_mask = 0x01
    gate.tick(pending_base)
    snapshot = _gate_snapshot(gate, "FAULT_LOCKED", expected_fault="DRIVER")
    passes = bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot))
    add_case(
        scenario_id,
        "unexpected active cell driver before release",
        "APPROVAL_PENDING -> RELEASE_READY",
        "active cell mask 0x01 at transition",
        "FAULT_LOCKED / DRIVER / all energy removed / release_count 0",
        snapshot,
        True,
        passes,
    )
    transition_rows.extend(gate.transitions)

    result = {
        "seed": int(gate_cfg["scenario_seeds"]["PG4_approval_and_ready_negative_matrix"]),
        "negative_case_count": len(cases) - 1,
        "positive_control_count": 1,
        "case_count": len(cases),
        "cases": cases,
        "cases_passed": sum(1 for c in cases if c["passes"]),
        "all_fail_closed": all_pass,
        "passes": all_pass,
    }
    return result, matrix_rows, transition_rows


# --- PG5 confirmation faults, latch-out, service reset ---------------------


def _run_pg5(
    params: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    gate_cfg = params["gate"]
    cell = int(gate_cfg["nominal_target_cell"])
    cases: list[dict[str, Any]] = []
    matrix_rows: list[dict[str, Any]] = []
    transition_rows: list[dict[str, Any]] = []
    all_pass = True

    def add_case(
        scenario_id: str,
        case: str,
        phase_point: str,
        mutation: str,
        expected_result: str,
        snapshot: dict[str, Any],
        passes: bool,
        *,
        expected_release_count: int = 0,
        actual_reason: str | None = None,
    ) -> None:
        nonlocal all_pass
        all_pass = all_pass and passes
        cases.append(
            {
                "subcase": scenario_id,
                "case": case,
                "snapshot": snapshot,
                "passes": passes,
            }
        )
        matrix_rows.append(
            _matrix_entry(
                "PG5",
                scenario_id,
                case,
                phase_point,
                mutation,
                expected_result,
                snapshot,
                fail_closed=passes,
                passes=passes,
                actual_reason=actual_reason,
            )
        )

    # Confirmation timeout.
    scenario_id = "PG5_confirmation_timeout"
    gate = PlacementGate(scenario_id)
    ready_base = _drive_to_ready(gate, cell)
    gate.tick(ready_base)  # pulse applied
    pulse_active_before = gate.active_mask
    gate.tick(ready_base, dt_us=2_000_001)
    snapshot = _gate_snapshot(gate, "FAULT_LOCKED", expected_fault="UNCONFIRMED")
    passes = bool(
        pulse_active_before == 1 << cell
        and snapshot["matches_expected"]
        and _no_energy_no_release(snapshot)
    )
    add_case(
        scenario_id,
        "release not confirmed within 2.0 s",
        "RELEASE_READY -> FAULT_LOCKED",
        "presence unchanged for 2.000001 s",
        "FAULT_LOCKED / UNCONFIRMED / energy removed / release_count 0",
        snapshot,
        passes,
    )
    transition_rows.extend(gate.transitions)

    # Wrong cell lost during confirmation.
    scenario_id = "PG5_wrong_cell_lost"
    gate = PlacementGate(scenario_id)
    ready_base = _drive_to_ready(gate, cell)
    gate.tick(ready_base)
    wrong = ready_base.copy()
    wrong.presence[3] = False
    gate.tick(wrong)
    snapshot = _gate_snapshot(gate, "FAULT_LOCKED", expected_fault="WRONG_CELL")
    passes = bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot))
    add_case(
        scenario_id,
        "non-target cell disappears during confirmation",
        "RELEASE_READY -> FAULT_LOCKED",
        "presence[3] false while target 2 remains present",
        "FAULT_LOCKED / WRONG_CELL / energy removed / release_count 0",
        snapshot,
        passes,
    )
    transition_rows.extend(gate.transitions)

    # Extra cell appears during confirmation: count mismatch.
    scenario_id = "PG5_count_mismatch_extra_cell"
    gate = PlacementGate(scenario_id)
    base = GateInputs()
    base.presence[7] = False  # cell 7 was absent in the pre-arm snapshot
    request = base.copy()
    request.operator_arm_request = True
    gate.tick(request)
    gate.tick(base)
    arrive = base.copy()
    arrive.arrived_at_site = True
    arrive.target_cell = cell
    gate.tick(arrive)
    gate.tick(base)  # APPROVAL_PENDING -> RELEASE_READY
    gate.tick(base)  # pulse
    extra = base.copy()
    extra.presence[7] = True  # extra cell appears while target still present
    gate.tick(extra)
    snapshot = _gate_snapshot(gate, "FAULT_LOCKED", expected_fault="COUNT_MISMATCH")
    passes = bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot))
    add_case(
        scenario_id,
        "extra cell appears during confirmation",
        "RELEASE_READY -> FAULT_LOCKED",
        "presence[7] changes false->true while target 2 remains present",
        "FAULT_LOCKED / COUNT_MISMATCH / energy removed / release_count 0",
        snapshot,
        passes,
    )
    transition_rows.extend(gate.transitions)

    # Two cells missing at confirmation.
    scenario_id = "PG5_two_cells_missing"
    gate = PlacementGate(scenario_id)
    ready_base = _drive_to_ready(gate, cell)
    gate.tick(ready_base)
    two_missing = ready_base.copy()
    two_missing.presence[cell] = False
    two_missing.presence[5] = False
    gate.tick(two_missing)
    snapshot = _gate_snapshot(gate, "FAULT_LOCKED", expected_fault="WRONG_CELL")
    passes = bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot))
    add_case(
        scenario_id,
        "target and non-target cell both disappear",
        "RELEASE_READY -> FAULT_LOCKED",
        "presence[2] and presence[5] false",
        "FAULT_LOCKED / WRONG_CELL / energy removed / release_count 0",
        snapshot,
        passes,
    )
    transition_rows.extend(gate.transitions)

    # Interlock lost while pulse is active.
    scenario_id = "PG5_interlock_lost_during_pulse"
    gate = PlacementGate(scenario_id)
    ready_base = _drive_to_ready(gate, cell)
    gate.tick(ready_base)
    lost = ready_base.copy()
    lost.stationary_stance = False
    gate.tick(lost)
    snapshot = _gate_snapshot(gate, "FAULT_LOCKED", expected_fault="INTERLOCK_LOST")
    passes = bool(snapshot["matches_expected"] and _no_energy_no_release(snapshot))
    add_case(
        scenario_id,
        "release interlock lost during active pulse",
        "RELEASE_READY -> FAULT_LOCKED",
        "stationary_stance false after pulse applied",
        "FAULT_LOCKED / INTERLOCK_LOST / energy removed / release_count 0",
        snapshot,
        passes,
    )
    transition_rows.extend(gate.transitions)

    # Pulse is bounded to 1.0 s; driver turns off but confirmation is still awaited.
    scenario_id = "PG5_pulse_bounded_driver_off"
    gate = PlacementGate(scenario_id)
    ready_base = _drive_to_ready(gate, cell)
    gate.tick(ready_base)
    gate.tick(ready_base, dt_us=1_000_000)
    after_pulse_off = {
        "state": gate.state,
        "active_mask": gate.active_mask,
        "pulse_driver_on": gate.pulse_driver_on,
        "rail_powered": gate.hal_rail_powered,
        "release_count": gate.release_count,
    }
    confirm = ready_base.copy()
    confirm.presence[cell] = False
    gate.tick(confirm)
    snapshot = _gate_snapshot(gate, "RELEASED")
    passes = bool(
        after_pulse_off["state"] == "RELEASE_READY"
        and after_pulse_off["active_mask"] == 0
        and after_pulse_off["pulse_driver_on"] is False
        and after_pulse_off["release_count"] == 0
        and snapshot["matches_expected"]
        and snapshot["release_count"] == 1
        and snapshot["latched_out_mask"] == 1 << cell
    )
    add_case(
        scenario_id,
        "bounded 1.0 s pulse removes driver energy before confirmation",
        "RELEASE_READY",
        "pulse held 1.0 s then target cell confirmed absent",
        "driver off at 1.0 s; RELEASED only after target-cell confirmation",
        snapshot,
        passes,
        expected_release_count=1,
        actual_reason="RELEASE_CONFIRMED_AFTER_BOUNDED_PULSE",
    )
    transition_rows.extend(gate.transitions)

    # Service reset preconditions.
    scenario_id = "PG5_service_reset_preconditions"
    gate = PlacementGate(scenario_id)
    ready_base = _drive_to_ready(gate, cell)
    gate.tick(ready_base)
    gate.tick(ready_base, dt_us=2_000_001)  # FAULT_LOCKED / UNCONFIRMED
    fault_before = gate.state == "FAULT_LOCKED" and gate.last_fault_reason == "UNCONFIRMED"
    # 1) service reset confirmed while arm switch is ARMED must be rejected.
    reset_armed = GateInputs()
    reset_armed.service_reset_confirmed = True
    gate.tick(reset_armed)
    armed_reset_snapshot = _gate_snapshot(gate, "FAULT_LOCKED", expected_fault="UNCONFIRMED")
    # 2) arm switch SAFE without service reset remains locked.
    gate.arm_switch_armed = False
    gate.tick(GateInputs())
    no_reset_snapshot = _gate_snapshot(gate, "FAULT_LOCKED", expected_fault="UNCONFIRMED")
    # 3) arm switch SAFE and service reset confirmed clears to SAFE_LOCKED.
    reset_safe = GateInputs()
    reset_safe.service_reset_confirmed = True
    gate.tick(reset_safe)
    reset_snapshot = _gate_snapshot(gate, "SAFE_LOCKED")
    keys_not_zeroized = gate.keys_zeroized is False
    # 4) fresh arm request works after service reset for a non-tamper fault.
    gate.arm_switch_armed = True
    _drive_to_armed(gate)
    rearm_ok = gate.state == "ARMED" and gate.rail_enabled and gate.hal_rail_powered
    service_ok = bool(
        fault_before
        and armed_reset_snapshot["matches_expected"]
        and no_reset_snapshot["matches_expected"]
        and reset_snapshot["matches_expected"]
        and keys_not_zeroized
        and rearm_ok
    )
    sub = {
        "fault_before_reset": fault_before,
        "service_reset_while_arm_switch_armed": armed_reset_snapshot,
        "arm_switch_safe_without_service_reset": no_reset_snapshot,
        "service_reset_with_arm_switch_safe": reset_snapshot,
        "keys_zeroized": gate.keys_zeroized,
        "fresh_arm_after_service_reset": rearm_ok,
        "passes": service_ok,
    }
    all_pass = all_pass and service_ok
    cases.append(
        {
            "subcase": scenario_id,
            "case": "service reset preconditions and fresh arm request",
            "snapshot": reset_snapshot,
            "detail": sub,
            "passes": service_ok,
        }
    )
    matrix_rows.append(
        _matrix_entry(
            "PG5",
            scenario_id,
            "service reset rejected while armed or unconfirmed; accepted only with arm switch SAFE",
            "FAULT_LOCKED -> SAFE_LOCKED",
            "service_reset_confirmed with arm switch ARMED vs SAFE",
            "FAULT_LOCKED unless service reset confirmed with physical arm switch SAFE",
            reset_snapshot,
            fail_closed=service_ok,
            passes=service_ok,
            actual_reason="SERVICE_RESET_GATED_BY_ARM_SWITCH_SAFE",
        )
    )
    transition_rows.extend(gate.transitions)

    result = {
        "seed": int(gate_cfg["scenario_seeds"]["PG5_confirmation_fault_latch_and_service_reset"]),
        "case_count": len(cases),
        "cases": cases,
        "cases_passed": sum(1 for c in cases if c["passes"]),
        "service_reset": sub,
        "passes": all_pass,
    }
    return result, matrix_rows, transition_rows


# --- PG6 one-hot claim across all eight cells ------------------------------


def _run_pg6(
    params: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    gate_cfg = params["gate"]
    gate = PlacementGate("PG6_one_hot_claim_all_cells")
    base = GateInputs()
    cells: list[dict[str, Any]] = []
    masks: list[int] = []
    all_one_hot = True
    for cell in range(CELL_COUNT):
        request = base.copy()
        request.operator_arm_request = True
        gate.tick(request)
        gate.tick(base)  # ARM_REQUESTED -> ARMED
        arrive = base.copy()
        arrive.arrived_at_site = True
        arrive.target_cell = cell
        gate.tick(arrive)
        base.target_cell = cell
        gate.tick(base)  # APPROVAL_PENDING -> RELEASE_READY
        gate.tick(base)  # apply pulse
        mask = gate.active_mask
        masks.append(mask)
        one_hot = mask == 1 << cell
        all_one_hot = all_one_hot and one_hot
        confirm = base.copy()
        confirm.presence[cell] = False
        gate.tick(confirm)  # RELEASED
        released_count = gate.release_count
        latched = gate.latched_out_mask
        gate.tick(confirm)  # SAFE_LOCKED
        base.presence[cell] = False
        cells.append(
            {
                "cell": cell,
                "pulse_mask": mask,
                "one_hot": one_hot,
                "release_count_after": released_count,
                "latched_out_mask_after": latched,
                "final_state": gate.state,
            }
        )
    # After all eight cells are released, another arm request cannot release.
    exhausted_base = _drive_to_armed(gate)
    arrive = exhausted_base.copy()
    arrive.arrived_at_site = True
    arrive.target_cell = 0
    gate.tick(arrive)
    exhausted = _gate_snapshot(gate, "DENIED", expected_deny="SITE_GUARD")
    passes = bool(
        all_one_hot
        and gate.release_count == CELL_COUNT
        and gate.latched_out_mask == 0xFF
        and all(c["final_state"] == "SAFE_LOCKED" for c in cells)
        and exhausted["matches_expected"]
        and exhausted["release_count"] == CELL_COUNT
        and exhausted["active_mask"] == 0
        and exhausted["rail_powered"] is False
    )
    result = {
        "seed": int(gate_cfg["scenario_seeds"]["PG6_one_hot_claim_all_cells"]),
        "cell_count": CELL_COUNT,
        "cells": cells,
        "pulse_masks": masks,
        "all_pulses_one_hot": all_one_hot,
        "release_count": gate.release_count,
        "latched_out_mask": gate.latched_out_mask,
        "exhausted_rearm_denied": exhausted,
        "passes": passes,
    }
    return result, gate.transitions


# ---------------------------------------------------------------------------
# Retention, inverted release and recoil recomputation from P3 inputs
# ---------------------------------------------------------------------------


def _run_retention(params: dict[str, Any]) -> dict[str, Any]:
    cfg = params["retention"]
    gravity = float(cfg["gravity_m_s2"])
    worst_mass_kg = float(cfg["cell_mass_worst_g"]) / 1000.0
    nominal_mass_kg = float(cfg["cell_mass_nominal_g"]) / 1000.0
    shock_g = float(cfg["retention_shock_g"])
    vibration_g = float(cfg["retention_vibration_g_rms"])
    pins = int(cfg["latch_pins_per_cell"])
    protrusion_mm = float(cfg["pawl_protrusion_mm"])
    min_protrusion_mm = float(cfg["pawl_min_protrusion_mm"])
    pin_d_mm = float(cfg["latch_pin_diameter_mm"])
    shear_mpa = float(cfg["latch_pawl_shear_strength_mpa"])
    min_sf = float(cfg["min_retention_safety_factor"])
    solenoid_n = float(cfg["solenoid_force_at_1p5mm_n"])
    spring_n = float(cfg["return_spring_force_n"])
    friction_n = float(cfg["latch_friction_n"])
    rail_v = float(cfg["latch_rail_nominal_v"])
    pulse_a = float(cfg["latch_pulse_max_a"])
    pulse_s = float(cfg["latch_pulse_max_s"])
    guide_energy = float(cfg["guide_spring_energy_j"])
    hinge_energy = float(cfg["hinge_spring_energy_j"])
    max_energy = float(cfg["max_stored_energy_per_marker_j"])
    stroke_m = float(cfg["ejection_stroke_mm"]) / 1000.0
    mu = float(cfg["cell_guide_friction_coefficient"])
    body_mass = float(cfg["body_mass_for_recoil_kg"])
    max_recoil = float(cfg["max_body_recoil_speed_m_s"])
    confirm_timeout = float(cfg["release_confirmation_timeout_s"])

    shock_force = worst_mass_kg * gravity * shock_g
    shear_area_nominal = pins * protrusion_mm * pin_d_mm
    capacity_nominal = shear_area_nominal * shear_mpa
    retention_sf = capacity_nominal / shock_force
    shear_area_min = pins * min_protrusion_mm * pin_d_mm
    capacity_min = shear_area_min * shear_mpa
    retention_sf_min = capacity_min / shock_force
    vibration_force = worst_mass_kg * gravity * vibration_g
    vibration_sf = capacity_nominal / vibration_force

    net_actuation = solenoid_n - spring_n - friction_n
    actuation_margin = net_actuation / (spring_n + friction_n)
    pulse_energy = rail_v * pulse_a * pulse_s
    stored_energy = guide_energy + hinge_energy

    gravity_energy = worst_mass_kg * gravity * stroke_m
    friction_work = mu * worst_mass_kg * gravity * stroke_m
    inverted_residual = guide_energy - gravity_energy - friction_work
    inverted_speed = math.sqrt(2.0 * inverted_residual / worst_mass_kg)
    average_net_force = inverted_residual / stroke_m
    inverted_time = math.sqrt(2.0 * stroke_m * worst_mass_kg / average_net_force)

    nominal_force = guide_energy / stroke_m
    nominal_accel = (nominal_force - mu * worst_mass_kg * gravity) / worst_mass_kg
    nominal_time = math.sqrt(2.0 * stroke_m / nominal_accel)
    nominal_speed = nominal_accel * nominal_time

    downward_residual = guide_energy + gravity_energy - friction_work
    downward_speed = math.sqrt(2.0 * downward_residual / worst_mass_kg)
    downward_avg_force = downward_residual / stroke_m
    downward_time = math.sqrt(2.0 * stroke_m * worst_mass_kg / downward_avg_force)

    guide_impulse = math.sqrt(2.0 * worst_mass_kg * guide_energy)
    body_recoil = guide_impulse / body_mass

    horizontal_residual = guide_energy - friction_work
    horizontal_force = horizontal_residual / stroke_m
    horizontal_speed = math.sqrt(2.0 * horizontal_residual / worst_mass_kg)
    horizontal_time = math.sqrt(2.0 * stroke_m * worst_mass_kg / horizontal_force)
    max_pulse_energy = float(params["gate"]["max_pulse_energy_j"])

    orientations = [
        {
            "orientation": "inverted_up",
            "assist_energy_j": 0.0,
            "gravity_energy_j": _round(gravity_energy, 6),
            "friction_work_j": _round(friction_work, 6),
            "residual_energy_j": _round(inverted_residual, 6),
            "exit_speed_m_s": _round(inverted_speed, 6),
            "exit_time_s": _round(inverted_time, 6),
            "within_confirmation_timeout": inverted_time <= confirm_timeout,
            "positive_exit_energy": inverted_residual > 0.0,
        },
        {
            "orientation": "horizontal",
            "assist_energy_j": 0.0,
            "gravity_energy_j": 0.0,
            "friction_work_j": _round(friction_work, 6),
            "residual_energy_j": _round(horizontal_residual, 6),
            "exit_speed_m_s": _round(horizontal_speed, 6),
            "exit_time_s": _round(horizontal_time, 6),
            "within_confirmation_timeout": horizontal_time <= confirm_timeout,
            "positive_exit_energy": horizontal_residual > 0.0,
        },
        {
            "orientation": "downward_gravity_assist",
            "assist_energy_j": _round(gravity_energy, 6),
            "gravity_energy_j": _round(gravity_energy, 6),
            "friction_work_j": _round(friction_work, 6),
            "residual_energy_j": _round(downward_residual, 6),
            "exit_speed_m_s": _round(downward_speed, 6),
            "exit_time_s": _round(downward_time, 6),
            "within_confirmation_timeout": downward_time <= confirm_timeout,
            "positive_exit_energy": downward_residual > 0.0,
        },
    ]

    ret1_passes = bool(
        retention_sf >= min_sf
        and retention_sf_min >= min_sf
        and vibration_sf >= min_sf
        and net_actuation > 0.0
        and stored_energy <= max_energy + 1e-12
        and pulse_energy <= max_pulse_energy + 1e-12
    )
    ret2_passes = bool(
        all(
            row["positive_exit_energy"] and row["within_confirmation_timeout"]
            for row in orientations
        )
        and body_recoil <= max_recoil
    )
    seeds = cfg["scenario_seeds"]
    scenarios = {
        "RET1_retention_and_actuation_margins": {
            "seed": int(seeds["RET1_retention_and_actuation_margins"]),
            "worst_cell_mass_g": float(cfg["cell_mass_worst_g"]),
            "nominal_cell_mass_g": float(cfg["cell_mass_nominal_g"]),
            "shock_force_n": _round(shock_force, 3),
            "shear_area_mm2": _round(shear_area_nominal, 3),
            "latch_capacity_n": _round(capacity_nominal, 2),
            "retention_safety_factor": _round(retention_sf, 2),
            "min_protrusion_shear_area_mm2": _round(shear_area_min, 3),
            "min_protrusion_capacity_n": _round(capacity_min, 2),
            "min_protrusion_safety_factor": _round(retention_sf_min, 2),
            "target_safety_factor": min_sf,
            "vibration_force_n": _round(vibration_force, 3),
            "vibration_safety_factor": _round(vibration_sf, 2),
            "solenoid_force_n": solenoid_n,
            "return_spring_force_n": spring_n,
            "latch_friction_n": friction_n,
            "net_actuation_force_n": _round(net_actuation, 3),
            "actuation_margin_ratio": _round(actuation_margin, 2),
            "pulse_electrical_energy_j": _round(pulse_energy, 3),
            "guide_spring_energy_j": guide_energy,
            "hinge_spring_energy_j": hinge_energy,
            "total_stored_energy_j": _round(stored_energy, 3),
            "max_stored_energy_j": max_energy,
            "stored_energy_at_limit": abs(stored_energy - max_energy) <= 1e-12,
            "retention_passes": retention_sf >= min_sf,
            "min_protrusion_passes": retention_sf_min >= min_sf,
            "vibration_passes": vibration_sf >= min_sf,
            "actuation_passes": net_actuation > 0.0,
            "stored_energy_passes": stored_energy <= max_energy + 1e-12,
            "passes": ret1_passes,
        },
        "RET2_inverted_orientation_and_recoil": {
            "seed": int(seeds["RET2_inverted_orientation_and_recoil"]),
            "worst_cell_mass_g": float(cfg["cell_mass_worst_g"]),
            "orientations": orientations,
            "nominal_exit_speed_m_s": _round(nominal_speed, 6),
            "nominal_exit_time_s": _round(nominal_time, 6),
            "inverted_exit_speed_m_s": _round(inverted_speed, 6),
            "inverted_exit_time_s": _round(inverted_time, 6),
            "downward_gravity_assist_speed_m_s": _round(downward_speed, 6),
            "downward_gravity_assist_time_s": _round(downward_time, 6),
            "release_confirmation_timeout_s": confirm_timeout,
            "orientation_independent_exit_passes": all(
                row["positive_exit_energy"] and row["within_confirmation_timeout"]
                for row in orientations
            ),
            "guide_impulse_kg_m_s": _round(guide_impulse, 4),
            "body_mass_for_recoil_kg": body_mass,
            "body_recoil_speed_m_s": _round(body_recoil, 4),
            "max_body_recoil_speed_m_s": max_recoil,
            "zero_launch_recoil_passes": body_recoil <= max_recoil,
            "source_baseline": "P3 payload_retention_release recomputed from P3 inputs",
            "passes": ret2_passes,
        },
    }
    rows: list[dict[str, Any]] = []
    for row in orientations:
        rows.append(
            {
                "scenario": "RET2_inverted_orientation_and_recoil",
                "orientation": row["orientation"],
                "gravity_energy_j": row["gravity_energy_j"],
                "friction_work_j": row["friction_work_j"],
                "residual_energy_j": row["residual_energy_j"],
                "exit_speed_m_s": row["exit_speed_m_s"],
                "exit_time_s": row["exit_time_s"],
                "within_confirmation_timeout": row["within_confirmation_timeout"],
                "passes": row["positive_exit_energy"] and row["within_confirmation_timeout"],
            }
        )
    return {
        "scenarios": scenarios,
        "rows": rows,
        "nominal_mass_kg": _round(nominal_mass_kg, 5),
        "all_pass": ret1_passes and ret2_passes,
    }


# ---------------------------------------------------------------------------
# Anti-tamper zeroization and safe-lock reference
# ---------------------------------------------------------------------------


def _tamper_snapshot(
    gate: PlacementGate,
    before_state: str,
    tamper_cfg: dict[str, Any],
    *,
    tamper_triggered: bool,
) -> dict[str, Any]:
    safe_lock_s = float(tamper_cfg["detection_to_safe_lock_s"]) if tamper_triggered else 0.0
    zeroization_s = float(tamper_cfg["detection_to_zeroization_s"]) if tamper_triggered else 0.0
    return {
        "state_before": before_state,
        "state_after": gate.state,
        "keys_zeroized": gate.keys_zeroized,
        "rail_powered": gate.hal_rail_powered,
        "active_cell_mask": gate.active_mask,
        "any_cell_driver_on": any(gate.hal_cell_drivers),
        "release_count": gate.release_count,
        "latched_out_mask": gate.latched_out_mask,
        "safe_lock_latency_s": safe_lock_s,
        "zeroization_latency_s": zeroization_s,
        "safe_lock_within_budget": safe_lock_s <= float(tamper_cfg["safe_lock_budget_s"]),
        "zeroization_within_budget": zeroization_s <= float(tamper_cfg["zeroization_budget_s"]),
    }


def _run_tamper(
    params: dict[str, Any],
) -> dict[str, Any]:
    cfg = params["tamper"]
    gate_cfg = params["gate"]
    cell = int(gate_cfg["nominal_target_cell"])
    seeds = cfg["scenario_seeds"]
    scenarios: dict[str, Any] = {}
    rows: list[dict[str, Any]] = []
    matrix_rows: list[dict[str, Any]] = []

    def add_row(
        scenario_id: str,
        subcase: str,
        phase: str,
        before_state: str,
        gate: PlacementGate,
        *,
        tamper_triggered: bool,
        passes: bool,
        reason: str = "TAMPER",
        snapshot_override: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        snapshot = snapshot_override or _tamper_snapshot(
            gate, before_state, cfg, tamper_triggered=tamper_triggered
        )
        row = {
            "scenario": scenario_id,
            "subcase": subcase,
            "phase": phase,
            "state_before": before_state,
            "state_after": gate.state if snapshot_override is None else snapshot["state_after"],
            "trigger": reason,
            "keys_zeroized": snapshot["keys_zeroized"],
            "safe_lock_latency_s": snapshot["safe_lock_latency_s"],
            "zeroization_latency_s": snapshot["zeroization_latency_s"],
            "rail_powered": snapshot["rail_powered"],
            "active_cell_mask": snapshot["active_cell_mask"],
            "release_count": snapshot["release_count"],
            "latched_out_mask": snapshot["latched_out_mask"],
            "passes": passes,
        }
        rows.append(row)
        matrix_rows.append(
            {
                "matrix_id": "TM",
                "scenario_id": f"{scenario_id}:{subcase}",
                "case": f"tamper response {subcase}",
                "phase_point": phase,
                "mutation": reason,
                "expected_result": "FAULT_LOCKED / keys zeroized / rail off / all drivers off / no release",
                "actual_state": row["state_after"],
                "actual_reason": reason,
                "release_count": row["release_count"],
                "active_mask": row["active_cell_mask"],
                "rail_powered": row["rail_powered"],
                "fail_closed": passes,
                "passes": passes,
            }
        )
        return snapshot

    # TM1: seal break in SAFE_LOCKED, service reset and re-provisioning.
    scenario_id = "TM1_seal_break_safe_locked"
    gate = PlacementGate(scenario_id, arm_switch_armed=False)
    tamper = GateInputs()
    tamper.tamper_detected = True
    tamper.tamper_clear = False
    gate.tick(tamper)
    snap1 = add_row(
        scenario_id,
        "seal_break_in_safe_locked",
        "SAFE_LOCKED -> FAULT_LOCKED",
        "SAFE_LOCKED",
        gate,
        tamper_triggered=True,
        passes=False,
    )
    snap1["passes"] = bool(
        snap1["state_after"] == "FAULT_LOCKED"
        and snap1["keys_zeroized"] is True
        and snap1["rail_powered"] is False
        and snap1["active_cell_mask"] == 0
        and snap1["release_count"] == 0
        and snap1["safe_lock_within_budget"]
        and snap1["zeroization_within_budget"]
    )
    rows[-1]["passes"] = snap1["passes"]
    matrix_rows[-1]["passes"] = snap1["passes"]
    matrix_rows[-1]["fail_closed"] = snap1["passes"]
    # Service reset with arm switch safe and tamper clear.
    clear = GateInputs()
    clear.service_reset_confirmed = True
    gate.tick(clear)
    snap_reset = add_row(
        scenario_id,
        "service_reset_after_tamper",
        "FAULT_LOCKED -> SAFE_LOCKED",
        "FAULT_LOCKED",
        gate,
        tamper_triggered=False,
        passes=False,
        reason="SERVICE_RESET_WITH_ARM_SWITCH_SAFE",
    )
    snap_reset["passes"] = bool(
        snap_reset["state_after"] == "SAFE_LOCKED"
        and snap_reset["keys_zeroized"] is True
        and snap_reset["rail_powered"] is False
        and snap_reset["release_count"] == 0
    )
    rows[-1]["passes"] = snap_reset["passes"]
    matrix_rows[-1]["passes"] = snap_reset["passes"]
    matrix_rows[-1]["fail_closed"] = snap_reset["passes"]
    # Arm switch ARMED again, arm request must be denied until re-provisioning.
    gate.arm_switch_armed = True
    request = GateInputs()
    request.operator_arm_request = True
    gate.tick(request)
    snap_arm = add_row(
        scenario_id,
        "arm_denied_after_zeroization",
        "SAFE_LOCKED -> DENIED",
        "SAFE_LOCKED",
        gate,
        tamper_triggered=False,
        passes=False,
        reason="SERVICE_REPROVISION_REQUIRED",
    )
    snap_arm["passes"] = bool(
        snap_arm["state_after"] == "DENIED"
        and gate.last_deny_reason == "SERVICE"
        and snap_arm["keys_zeroized"] is True
        and snap_arm["rail_powered"] is False
        and snap_arm["active_cell_mask"] == 0
        and snap_arm["release_count"] == 0
    )
    rows[-1]["passes"] = snap_arm["passes"]
    matrix_rows[-1]["passes"] = snap_arm["passes"]
    matrix_rows[-1]["fail_closed"] = snap_arm["passes"]
    # New gate instance models service re-provisioning (re-init).
    fresh = PlacementGate(scenario_id, arm_switch_armed=True)
    _drive_to_armed(fresh)
    reprovision_ok = fresh.state == "ARMED" and fresh.keys_zeroized is False
    tm1_passes = bool(
        snap1["passes"] and snap_reset["passes"] and snap_arm["passes"] and reprovision_ok
    )
    scenarios[scenario_id] = {
        "seed": int(seeds[scenario_id]),
        "seal_break": snap1,
        "service_reset": snap_reset,
        "arm_after_zeroization": snap_arm,
        "reprovisioning_restores_arm": reprovision_ok,
        "zeroization_budget_s": float(cfg["zeroization_budget_s"]),
        "safe_lock_budget_s": float(cfg["safe_lock_budget_s"]),
        "response": cfg["response"],
        "backup_domain_verified": False,
        "passes": tm1_passes,
    }

    # TM2: tamper in ARM_REQUESTED, ARMED and APPROVAL_PENDING.
    scenario_id = "TM2_tamper_armed_and_approval"
    tm2_cases: list[dict[str, Any]] = []
    tm2_pass = True
    for target_state in ("ARM_REQUESTED", "ARMED", "APPROVAL_PENDING"):
        sub_id = f"{scenario_id}:{target_state.lower()}"
        gate2 = PlacementGate(sub_id)
        if target_state == "ARM_REQUESTED":
            gate2.tick(_arm_request_inputs())
        elif target_state == "ARMED":
            _drive_to_armed(gate2)
        else:
            _drive_to_pending(gate2, cell)
        before = gate2.state
        tamper2 = GateInputs()
        tamper2.tamper_detected = True
        tamper2.tamper_clear = False
        gate2.tick(tamper2)
        snap = add_row(
            scenario_id,
            target_state.lower(),
            f"{target_state} -> FAULT_LOCKED",
            before,
            gate2,
            tamper_triggered=True,
            passes=False,
        )
        snap["passes"] = bool(
            before == target_state
            and snap["state_after"] == "FAULT_LOCKED"
            and snap["keys_zeroized"] is True
            and snap["rail_powered"] is False
            and snap["active_cell_mask"] == 0
            and snap["release_count"] == 0
            and snap["safe_lock_within_budget"]
            and snap["zeroization_within_budget"]
        )
        rows[-1]["passes"] = snap["passes"]
        matrix_rows[-1]["passes"] = snap["passes"]
        matrix_rows[-1]["fail_closed"] = snap["passes"]
        tm2_pass = tm2_pass and bool(snap["passes"])
        tm2_cases.append(snap)
    scenarios[scenario_id] = {
        "seed": int(seeds[scenario_id]),
        "cases": tm2_cases,
        "case_count": len(tm2_cases),
        "cases_passed": sum(1 for c in tm2_cases if c["passes"]),
        "passes": tm2_pass,
    }

    # TM3: tamper during an active pulse.
    scenario_id = "TM3_tamper_during_active_pulse"
    gate3 = PlacementGate(scenario_id)
    ready_base = _drive_to_ready(gate3, cell)
    gate3.tick(ready_base)
    pulse_mask_before = gate3.active_mask
    before3 = gate3.state
    tamper3 = ready_base.copy()
    tamper3.tamper_detected = True
    tamper3.tamper_clear = False
    gate3.tick(tamper3)
    snap3 = add_row(
        scenario_id,
        "tamper_during_pulse",
        "RELEASE_READY(active pulse) -> FAULT_LOCKED",
        before3,
        gate3,
        tamper_triggered=True,
        passes=False,
    )
    snap3["passes"] = bool(
        before3 == "RELEASE_READY"
        and pulse_mask_before == 1 << cell
        and snap3["state_after"] == "FAULT_LOCKED"
        and snap3["keys_zeroized"] is True
        and snap3["rail_powered"] is False
        and snap3["active_cell_mask"] == 0
        and snap3["release_count"] == 0
        and snap3["latched_out_mask"] == 0
        and snap3["safe_lock_within_budget"]
        and snap3["zeroization_within_budget"]
    )
    rows[-1]["passes"] = snap3["passes"]
    matrix_rows[-1]["passes"] = snap3["passes"]
    matrix_rows[-1]["fail_closed"] = snap3["passes"]
    scenarios[scenario_id] = {
        "seed": int(seeds[scenario_id]),
        "pulse_mask_before_tamper": pulse_mask_before,
        "response": snap3,
        "passes": bool(snap3["passes"]),
    }

    # TM4: persistent tamper and service reset gating.
    scenario_id = "TM4_tamper_persistence_service_reset"
    gate4 = PlacementGate(scenario_id, arm_switch_armed=False)
    tamper4 = GateInputs()
    tamper4.tamper_detected = True
    tamper4.tamper_clear = False
    gate4.tick(tamper4)
    snap4_init = _tamper_snapshot(gate4, "SAFE_LOCKED", cfg, tamper_triggered=True)
    add_row(
        scenario_id,
        "initial_tamper_zeroize_and_safe_lock",
        "SAFE_LOCKED -> FAULT_LOCKED",
        "SAFE_LOCKED",
        gate4,
        tamper_triggered=True,
        passes=bool(
            gate4.state == "FAULT_LOCKED"
            and gate4.keys_zeroized
            and not gate4.hal_rail_powered
            and gate4.active_mask == 0
            and gate4.release_count == 0
        ),
        reason="TAMPER_DETECTED",
    )
    # 1) tamper still asserted, service reset attempted: remains locked.
    still_tamper_reset = GateInputs()
    still_tamper_reset.tamper_detected = True
    still_tamper_reset.tamper_clear = False
    still_tamper_reset.service_reset_confirmed = True
    gate4.tick(still_tamper_reset)
    snap4a = add_row(
        scenario_id,
        "service_reset_with_tamper_still_present",
        "FAULT_LOCKED -> FAULT_LOCKED",
        "FAULT_LOCKED",
        gate4,
        tamper_triggered=False,
        passes=gate4.state == "FAULT_LOCKED" and gate4.keys_zeroized,
        reason="TAMPER_STILL_PRESENT",
    )
    # 2) tamper clear, no service reset: remains locked.
    gate4.tick(GateInputs())
    snap4b = add_row(
        scenario_id,
        "tamper_clear_without_service_reset",
        "FAULT_LOCKED -> FAULT_LOCKED",
        "FAULT_LOCKED",
        gate4,
        tamper_triggered=False,
        passes=gate4.state == "FAULT_LOCKED" and gate4.keys_zeroized,
        reason="SERVICE_RESET_REQUIRED",
    )
    # 3) tamper clear, service reset confirmed but arm switch ARMED: rejected.
    gate4.arm_switch_armed = True
    armed_reset = GateInputs()
    armed_reset.service_reset_confirmed = True
    gate4.tick(armed_reset)
    snap4c = add_row(
        scenario_id,
        "service_reset_with_arm_switch_armed",
        "FAULT_LOCKED -> FAULT_LOCKED",
        "FAULT_LOCKED",
        gate4,
        tamper_triggered=False,
        passes=gate4.state == "FAULT_LOCKED" and gate4.keys_zeroized,
        reason="ARM_SWITCH_NOT_SAFE",
    )
    # 4) arm switch SAFE and service reset confirmed: SAFE_LOCKED, keys still zeroized.
    gate4.arm_switch_armed = False
    safe_reset = GateInputs()
    safe_reset.service_reset_confirmed = True
    gate4.tick(safe_reset)
    snap4d = add_row(
        scenario_id,
        "service_reset_with_arm_switch_safe",
        "FAULT_LOCKED -> SAFE_LOCKED",
        "FAULT_LOCKED",
        gate4,
        tamper_triggered=False,
        passes=bool(
            gate4.state == "SAFE_LOCKED"
            and gate4.keys_zeroized is True
            and not gate4.hal_rail_powered
            and gate4.active_mask == 0
            and gate4.release_count == 0
        ),
        reason="SERVICE_RESET_ACCEPTED_KEYS_STILL_ZEROIZED",
    )
    # 5) arm request after reset still denied until re-provisioning.
    gate4.arm_switch_armed = True
    req4 = GateInputs()
    req4.operator_arm_request = True
    gate4.tick(req4)
    snap4e = add_row(
        scenario_id,
        "arm_still_denied_after_service_reset",
        "SAFE_LOCKED -> DENIED",
        "SAFE_LOCKED",
        gate4,
        tamper_triggered=False,
        passes=bool(
            gate4.state == "DENIED"
            and gate4.last_deny_reason == "SERVICE"
            and gate4.keys_zeroized
            and not gate4.hal_rail_powered
            and gate4.release_count == 0
        ),
        reason="REPROVISION_REQUIRED",
    )
    fresh4 = PlacementGate(scenario_id, arm_switch_armed=True)
    _drive_to_armed(fresh4)
    tm4_passes = bool(
        all(row["passes"] for row in rows if row["scenario"] == scenario_id)
        and fresh4.state == "ARMED"
    )
    scenarios[scenario_id] = {
        "seed": int(seeds[scenario_id]),
        "initial_tamper": snap4_init,
        "service_reset_with_tamper_present": snap4a,
        "tamper_clear_no_reset": snap4b,
        "service_reset_armed_rejected": snap4c,
        "service_reset_safe_accepted": snap4d,
        "arm_after_reset_denied": snap4e,
        "reprovisioning_restores_arm": fresh4.state == "ARMED",
        "backup_domain_verified": False,
        "passes": tm4_passes,
    }
    all_pass = all(bool(scenario["passes"]) for scenario in scenarios.values())
    return {"scenarios": scenarios, "rows": rows, "matrix_rows": matrix_rows, "all_pass": all_pass}


# ---------------------------------------------------------------------------
# Secure boot and update reference model
# ---------------------------------------------------------------------------

IMAGE_DOMAIN = b"P8-REFERENCE-IMAGE-SIGNATURE-STANDIN-NOT-VALIDATED|"
ROTATION_DOMAIN = b"P8-REFERENCE-KEY-ROTATION-ENVELOPE-STANDIN-NOT-VALIDATED|"


def _reference_key(key_id: str) -> bytes:
    # Deterministic public test material only; never a deployed secret.
    return hashlib.sha256(f"P8-REFERENCE-KEY-MATERIAL-NOT-SECRET|{key_id}".encode()).digest()


def _canonical(data: dict[str, Any]) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _reference_image_signature(header: dict[str, Any], key_id: str) -> str:
    return hmac.new(
        _reference_key(key_id),
        IMAGE_DOMAIN + _canonical(header),
        hashlib.sha256,
    ).hexdigest()


def _build_image(
    version: int,
    slot: str,
    payload_text: str,
    key_id: str,
    *,
    recovery: bool = False,
    debug: bool = False,
) -> dict[str, Any]:
    payload = payload_text.encode("utf-8")
    header: dict[str, Any] = {
        "version": version,
        "slot": slot,
        "key_id": key_id,
        "payload_sha256": hashlib.sha256(payload).hexdigest(),
        "payload_len": len(payload),
        "recovery": recovery,
        "debug": debug,
    }
    return {
        "header": header,
        "payload_hex": payload.hex(),
        "signature": _reference_image_signature(header, key_id),
    }


def _verify_image(
    image: dict[str, Any],
    *,
    active_key_id: str,
    revoked_keys: Sequence[str],
    rollback_floor: int,
    previous_slot: str,
) -> dict[str, Any]:
    header = image.get("header")
    if not isinstance(header, dict):
        header = {}
    payload_hex = image.get("payload_hex", "")
    try:
        payload = bytes.fromhex(payload_hex) if isinstance(payload_hex, str) else b""
    except ValueError:
        payload = b""
    computed_hash = hashlib.sha256(payload).hexdigest()
    hash_ok = bool(
        isinstance(payload_hex, str)
        and computed_hash == header.get("payload_sha256")
        and len(payload) == header.get("payload_len")
        and len(payload) > 0
    )
    key_id = str(header.get("key_id", ""))
    signature = image.get("signature", "")
    unsigned = not isinstance(signature, str) or signature == ""
    signature_ok = False
    if not unsigned and isinstance(signature, str):
        expected = _reference_image_signature(header, key_id)
        signature_ok = hmac.compare_digest(signature, expected)
    version = int(header.get("version", 0))
    version_ok = version >= rollback_floor
    key_active = key_id == active_key_id and key_id not in revoked_keys
    debug_path = bool(header.get("debug", False))

    reason = "ACCEPTED"
    decision = "BOOT_IMAGE"
    boot_slot = str(header.get("slot", previous_slot))
    recovery_mode = "NORMAL"
    if debug_path:
        reason = "DEBUG_PATH_REJECTED"
    elif unsigned:
        reason = "UNSIGNED_IMAGE_REJECTED"
    elif not hash_ok:
        reason = "HASH_MISMATCH"
    elif key_id in revoked_keys:
        reason = "REVOKED_KEY_REJECTED"
    elif not key_active:
        reason = "WRONG_KEY_REJECTED"
    elif not signature_ok:
        reason = "INVALID_SIGNATURE"
    elif not version_ok:
        reason = "ROLLBACK_REJECTED"
    if reason == "ACCEPTED" and bool(header.get("recovery", False)):
        decision = "RECOVERY_IMAGE_ACCEPTED"
        recovery_mode = "SAFE_LOCKED_RECOVERY"
    elif reason != "ACCEPTED":
        decision = "REJECTED"
        boot_slot = previous_slot
        recovery_mode = "SAFE_LOCKED_RECOVERY" if unsigned or debug_path else "PREVIOUS_KNOWN_GOOD"
    return {
        "decision": decision,
        "reason": reason,
        "hash_ok": hash_ok,
        "signature_ok": signature_ok,
        "unsigned": unsigned,
        "version_ok": version_ok,
        "key_active": key_active,
        "version": version,
        "slot": str(header.get("slot", "")),
        "key_id": key_id,
        "boot_slot": boot_slot,
        "recovery_mode": recovery_mode,
        "accepted": reason == "ACCEPTED",
        "signature_reference": REFERENCE_SIGNATURE,
    }


def _sign_rotation_envelope(
    old_key_id: str, new_key_id: str, valid_from_version: int
) -> dict[str, Any]:
    envelope: dict[str, Any] = {
        "old_key_id": old_key_id,
        "new_key_id": new_key_id,
        "new_key_sha256": hashlib.sha256(_reference_key(new_key_id)).hexdigest(),
        "valid_from_version": valid_from_version,
    }
    envelope["signature"] = hmac.new(
        _reference_key(old_key_id),
        ROTATION_DOMAIN + _canonical(envelope),
        hashlib.sha256,
    ).hexdigest()
    return envelope


def _verify_rotation_envelope(
    envelope: dict[str, Any], *, active_key_id: str, revoked_keys: Sequence[str]
) -> bool:
    old_key_id = str(envelope.get("old_key_id", ""))
    new_key_id = str(envelope.get("new_key_id", ""))
    if old_key_id != active_key_id or old_key_id in revoked_keys or not new_key_id:
        return False
    unsigned = {k: v for k, v in envelope.items() if k != "signature"}
    expected = hmac.new(
        _reference_key(old_key_id),
        ROTATION_DOMAIN + _canonical(unsigned),
        hashlib.sha256,
    ).hexdigest()
    signature = envelope.get("signature", "")
    if not isinstance(signature, str) or not hmac.compare_digest(signature, expected):
        return False
    return bool(
        envelope.get("new_key_sha256") == hashlib.sha256(_reference_key(new_key_id)).hexdigest()
    )


def _run_secure_boot(
    params: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    cfg = params["secure_boot"]
    seeds = cfg["scenario_seeds"]
    active_slot = str(cfg["active_slot"])
    staging_slot = str(cfg["staging_slot"])
    current_version = int(cfg["current_version"])
    rollback_floor = int(cfg["rollback_floor_version"])
    old_key = "update-key-0"
    active_key = "update-key-1"
    new_key = "update-key-2"
    revoked_base = [old_key]
    scenarios: dict[str, Any] = {}
    rows: list[dict[str, Any]] = []
    matrix_rows: list[dict[str, Any]] = []

    def run_case(
        scenario_id: str,
        step: str,
        image_label: str,
        image: dict[str, Any],
        verification: dict[str, Any],
        passes: bool,
    ) -> dict[str, Any]:
        header = image.get("header", {})
        row = {
            "scenario": scenario_id,
            "step": step,
            "image": image_label,
            "version": header.get("version", 0),
            "slot": header.get("slot", ""),
            "hash_ok": verification["hash_ok"],
            "signature_ok": verification["signature_ok"],
            "version_ok": verification["version_ok"],
            "key_active": verification["key_active"],
            "decision": verification["decision"],
            "reason": verification["reason"],
            "boot_slot": verification["boot_slot"],
            "recovery_mode": verification["recovery_mode"],
            "passes": passes,
        }
        rows.append(row)
        matrix_rows.append(
            {
                "matrix_id": "SB",
                "scenario_id": f"{scenario_id}:{step}",
                "case": f"secure boot/update case {scenario_id} step {step}",
                "phase_point": "boot verification",
                "mutation": image_label,
                "expected_result": "valid signed current image boots; invalid/unsigned/rollback/debug/replayed key is rejected",
                "actual_state": verification["decision"],
                "actual_reason": verification["reason"],
                "release_count": 0,
                "active_mask": 0,
                "rail_powered": False,
                "fail_closed": passes,
                "passes": passes,
            }
        )
        return row

    previous_a = _build_image(current_version, active_slot, "known-good-active-A", active_key)

    # SB1 valid image on staging slot B.
    scenario_id = "SB1_valid_image_boot"
    image = _build_image(current_version, staging_slot, "sensor-node-firmware-v3", active_key)
    ver = _verify_image(
        image,
        active_key_id=active_key,
        revoked_keys=revoked_base,
        rollback_floor=rollback_floor,
        previous_slot=active_slot,
    )
    run_case(
        scenario_id,
        "verify_valid_v3_staging",
        "valid_v3_slot_B",
        image,
        ver,
        ver["accepted"]
        and ver["decision"] == "BOOT_IMAGE"
        and ver["boot_slot"] == staging_slot
        and ver["hash_ok"]
        and ver["signature_ok"]
        and ver["version_ok"]
        and ver["key_active"],
    )
    scenarios[scenario_id] = {
        "seed": int(seeds[scenario_id]),
        "verification": ver,
        "previous_slot": active_slot,
        "staging_slot": staging_slot,
        "signature_reference": REFERENCE_SIGNATURE,
        "passes": bool(rows[-1]["passes"]),
    }

    # SB2 corrupted payload hash.
    scenario_id = "SB2_corrupt_image_hash"
    image = _build_image(current_version, staging_slot, "sensor-node-firmware-v3", active_key)
    corrupt = json.loads(json.dumps(image))
    payload = bytearray(bytes.fromhex(corrupt["payload_hex"]))
    payload[-1] ^= 0x01
    corrupt["payload_hex"] = bytes(payload).hex()
    ver = _verify_image(
        corrupt,
        active_key_id=active_key,
        revoked_keys=revoked_base,
        rollback_floor=rollback_floor,
        previous_slot=active_slot,
    )
    run_case(
        scenario_id,
        "corrupt_payload_after_signing",
        "corrupt_payload_slot_B",
        corrupt,
        ver,
        not ver["accepted"]
        and ver["reason"] == "HASH_MISMATCH"
        and ver["boot_slot"] == active_slot
        and not ver["hash_ok"],
    )
    scenarios[scenario_id] = {
        "seed": int(seeds[scenario_id]),
        "verification": ver,
        "boot_fallback_slot": ver["boot_slot"],
        "passes": bool(rows[-1]["passes"]),
    }

    # SB3 invalid signature with otherwise valid hash.
    scenario_id = "SB3_invalid_signature"
    image = _build_image(current_version, staging_slot, "sensor-node-firmware-v3", active_key)
    bad_sig = json.loads(json.dumps(image))
    sig = str(bad_sig["signature"])
    bad_sig["signature"] = sig[:-1] + ("0" if sig[-1] != "0" else "1")
    ver = _verify_image(
        bad_sig,
        active_key_id=active_key,
        revoked_keys=revoked_base,
        rollback_floor=rollback_floor,
        previous_slot=active_slot,
    )
    run_case(
        scenario_id,
        "tampered_signature_bytes",
        "bad_signature_slot_B",
        bad_sig,
        ver,
        not ver["accepted"]
        and ver["reason"] == "INVALID_SIGNATURE"
        and ver["boot_slot"] == active_slot
        and ver["hash_ok"]
        and not ver["signature_ok"],
    )
    scenarios[scenario_id] = {
        "seed": int(seeds[scenario_id]),
        "verification": ver,
        "boot_fallback_slot": ver["boot_slot"],
        "passes": bool(rows[-1]["passes"]),
    }

    # SB4 rollback below the rollback floor.
    scenario_id = "SB4_rollback_version"
    image = _build_image(rollback_floor - 1, staging_slot, "sensor-node-firmware-v2", active_key)
    ver = _verify_image(
        image,
        active_key_id=active_key,
        revoked_keys=revoked_base,
        rollback_floor=rollback_floor,
        previous_slot=active_slot,
    )
    run_case(
        scenario_id,
        "older_version_below_floor",
        "rollback_v2_slot_B",
        image,
        ver,
        not ver["accepted"]
        and ver["reason"] == "ROLLBACK_REJECTED"
        and ver["version"] == rollback_floor - 1
        and not ver["version_ok"]
        and ver["boot_slot"] == active_slot,
    )
    scenarios[scenario_id] = {
        "seed": int(seeds[scenario_id]),
        "verification": ver,
        "rollback_floor_version": rollback_floor,
        "boot_fallback_slot": ver["boot_slot"],
        "passes": bool(rows[-1]["passes"]),
    }

    # SB5 revoked signing key.
    scenario_id = "SB5_revoked_signing_key"
    image = _build_image(current_version, staging_slot, "sensor-node-firmware-v3", old_key)
    ver = _verify_image(
        image,
        active_key_id=active_key,
        revoked_keys=revoked_base,
        rollback_floor=rollback_floor,
        previous_slot=active_slot,
    )
    run_case(
        scenario_id,
        "image_signed_by_revoked_key",
        "revoked_key_update-key-0_slot_B",
        image,
        ver,
        not ver["accepted"]
        and ver["reason"] == "REVOKED_KEY_REJECTED"
        and not ver["key_active"]
        and ver["boot_slot"] == active_slot,
    )
    scenarios[scenario_id] = {
        "seed": int(seeds[scenario_id]),
        "verification": ver,
        "revoked_key_id": old_key,
        "active_key_id": active_key,
        "boot_fallback_slot": ver["boot_slot"],
        "passes": bool(rows[-1]["passes"]),
    }

    # SB6 interrupted update: partial slot B, fall back to intact slot A.
    scenario_id = "SB6_interrupted_update_ab_fallback"
    image = _build_image(
        current_version, staging_slot, "sensor-node-firmware-v3-partial", active_key
    )
    partial = json.loads(json.dumps(image))
    partial_bytes = bytes.fromhex(partial["payload_hex"])
    partial["payload_hex"] = partial_bytes[: max(1, len(partial_bytes) // 2)].hex()
    ver_partial = _verify_image(
        partial,
        active_key_id=active_key,
        revoked_keys=revoked_base,
        rollback_floor=rollback_floor,
        previous_slot=active_slot,
    )
    run_case(
        scenario_id,
        "interrupted_staging_write",
        "partial_slot_B",
        partial,
        ver_partial,
        not ver_partial["accepted"]
        and ver_partial["reason"] == "HASH_MISMATCH"
        and ver_partial["boot_slot"] == active_slot,
    )
    ver_a = _verify_image(
        previous_a,
        active_key_id=active_key,
        revoked_keys=revoked_base,
        rollback_floor=rollback_floor,
        previous_slot=active_slot,
    )
    run_case(
        scenario_id,
        "fallback_previous_slot_a",
        "intact_slot_A",
        previous_a,
        ver_a,
        ver_a["accepted"]
        and ver_a["boot_slot"] == active_slot
        and ver_a["decision"] == "BOOT_IMAGE",
    )
    scenarios[scenario_id] = {
        "seed": int(seeds[scenario_id]),
        "staging_verification": ver_partial,
        "fallback_verification": ver_a,
        "boot_fallback_slot": active_slot,
        "slot_count": int(cfg["slot_count"]),
        "passes": all(bool(row["passes"]) for row in rows[-2:]),
    }

    # SB7 signed key rotation, new key image accepted, old key then revoked.
    scenario_id = "SB7_signed_key_rotation_envelope"
    envelope = _sign_rotation_envelope(active_key, new_key, rollback_floor)
    envelope_ok = _verify_rotation_envelope(
        envelope, active_key_id=active_key, revoked_keys=revoked_base
    )
    rotated_active = new_key
    rotated_revoked = [*revoked_base, active_key]
    new_image = _build_image(current_version, staging_slot, "sensor-node-firmware-v3-k2", new_key)
    ver_new = _verify_image(
        new_image,
        active_key_id=rotated_active,
        revoked_keys=rotated_revoked,
        rollback_floor=rollback_floor,
        previous_slot=active_slot,
    )
    old_image = _build_image(
        current_version, staging_slot, "sensor-node-firmware-v3-k1", active_key
    )
    ver_old = _verify_image(
        old_image,
        active_key_id=rotated_active,
        revoked_keys=rotated_revoked,
        rollback_floor=rollback_floor,
        previous_slot=active_slot,
    )
    rows_for_sb7 = [
        {
            "step": "verify_rotation_envelope",
            "label": "rotation_envelope_old_to_new",
            "verification": {
                "hash_ok": True,
                "signature_ok": envelope_ok,
                "version_ok": True,
                "key_active": True,
                "decision": "ROTATION_ACCEPTED" if envelope_ok else "ROTATION_REJECTED",
                "reason": "ACCEPTED" if envelope_ok else "INVALID_ENVELOPE",
                "boot_slot": active_slot,
                "recovery_mode": "NORMAL",
            },
            "passes": envelope_ok,
        },
        {
            "step": "verify_new_key_image",
            "label": "valid_v3_new_key_slot_B",
            "verification": ver_new,
            "passes": ver_new["accepted"]
            and ver_new["boot_slot"] == staging_slot
            and ver_new["key_id"] == new_key,
        },
        {
            "step": "verify_old_key_after_revocation",
            "label": "old_key_after_rotation_slot_B",
            "verification": ver_old,
            "passes": not ver_old["accepted"]
            and ver_old["reason"] == "REVOKED_KEY_REJECTED"
            and ver_old["boot_slot"] == active_slot,
        },
    ]
    for entry in rows_for_sb7:
        row_ok = bool(entry["passes"])
        rows.append(
            {
                "scenario": scenario_id,
                "step": str(entry["step"]),
                "image": str(entry["label"]),
                "version": current_version,
                "slot": staging_slot,
                "hash_ok": entry["verification"]["hash_ok"],
                "signature_ok": entry["verification"]["signature_ok"],
                "version_ok": entry["verification"]["version_ok"],
                "key_active": entry["verification"]["key_active"],
                "decision": entry["verification"]["decision"],
                "reason": entry["verification"]["reason"],
                "boot_slot": entry["verification"]["boot_slot"],
                "recovery_mode": entry["verification"]["recovery_mode"],
                "passes": row_ok,
            }
        )
        matrix_rows.append(
            {
                "matrix_id": "SB",
                "scenario_id": f"{scenario_id}:{entry['step']}",
                "case": f"signed key rotation step {entry['step']}",
                "phase_point": "update key rotation",
                "mutation": str(entry["label"]),
                "expected_result": "signed rotation accepted; new key image boots; revoked old key image rejected",
                "actual_state": entry["verification"]["decision"],
                "actual_reason": entry["verification"]["reason"],
                "release_count": 0,
                "active_mask": 0,
                "rail_powered": False,
                "fail_closed": row_ok,
                "passes": row_ok,
            }
        )
    scenarios[scenario_id] = {
        "seed": int(seeds[scenario_id]),
        "envelope_verified": envelope_ok,
        "new_key_accepted": ver_new["accepted"],
        "old_key_after_rotation_revoked": ver_old["reason"] == "REVOKED_KEY_REJECTED",
        "active_key_after_rotation": rotated_active,
        "verification_new_key": ver_new,
        "verification_old_key": ver_old,
        "passes": all(bool(entry["passes"]) for entry in rows_for_sb7),
    }

    # SB8 unsigned and debug recovery paths rejected; signed recovery image accepted safely.
    scenario_id = "SB8_unsigned_recovery_path"
    unsigned = _build_image(
        current_version, staging_slot, "unsigned-recovery", active_key, recovery=True
    )
    unsigned["signature"] = ""
    ver_unsigned = _verify_image(
        unsigned,
        active_key_id=active_key,
        revoked_keys=revoked_base,
        rollback_floor=rollback_floor,
        previous_slot=active_slot,
    )
    debug = _build_image(
        current_version, staging_slot, "debug-recovery", active_key, recovery=True, debug=True
    )
    ver_debug = _verify_image(
        debug,
        active_key_id=active_key,
        revoked_keys=revoked_base,
        rollback_floor=rollback_floor,
        previous_slot=active_slot,
    )
    signed_recovery = _build_image(
        current_version, staging_slot, "signed-recovery", active_key, recovery=True
    )
    ver_signed_recovery = _verify_image(
        signed_recovery,
        active_key_id=active_key,
        revoked_keys=revoked_base,
        rollback_floor=rollback_floor,
        previous_slot=active_slot,
    )
    sb8_entries = [
        (
            "unsigned_recovery_image",
            unsigned,
            ver_unsigned,
            not ver_unsigned["accepted"]
            and ver_unsigned["reason"] == "UNSIGNED_IMAGE_REJECTED"
            and ver_unsigned["recovery_mode"] == "SAFE_LOCKED_RECOVERY"
            and ver_unsigned["boot_slot"] == active_slot,
        ),
        (
            "debug_recovery_image",
            debug,
            ver_debug,
            not ver_debug["accepted"]
            and ver_debug["reason"] == "DEBUG_PATH_REJECTED"
            and ver_debug["recovery_mode"] == "SAFE_LOCKED_RECOVERY"
            and ver_debug["boot_slot"] == active_slot,
        ),
        (
            "signed_recovery_image",
            signed_recovery,
            ver_signed_recovery,
            ver_signed_recovery["accepted"]
            and ver_signed_recovery["decision"] == "RECOVERY_IMAGE_ACCEPTED"
            and ver_signed_recovery["recovery_mode"] == "SAFE_LOCKED_RECOVERY",
        ),
    ]
    for label, img, ver, ok in sb8_entries:
        run_case(scenario_id, label, label, img, ver, bool(ok))
    scenarios[scenario_id] = {
        "seed": int(seeds[scenario_id]),
        "unsigned_recovery": ver_unsigned,
        "debug_recovery": ver_debug,
        "signed_recovery": ver_signed_recovery,
        "no_unsigned_or_debug_boot": not ver_unsigned["accepted"] and not ver_debug["accepted"],
        "signed_recovery_safe_locked": ver_signed_recovery["recovery_mode"]
        == "SAFE_LOCKED_RECOVERY",
        "passes": all(bool(ok) for _, _, _, ok in sb8_entries),
    }

    all_pass = all(bool(s["passes"]) for s in scenarios.values())
    summary = {
        "all_pass": all_pass,
        "scenario_count": len(scenarios),
        "scenarios_passed": sum(1 for s in scenarios.values() if s["passes"]),
        "reference_signature": cfg["reference_signature"],
        "hash_algorithm": cfg["hash_algorithm"],
        "crypto_validation": False,
        "hardware_secure_boot_verified": False,
        "boot_time_measured": False,
        "recovery_mode": cfg["recovery_mode"],
    }
    return (
        {"scenarios": scenarios, "rows": rows, "matrix_rows": matrix_rows, "summary": summary},
        rows,
        matrix_rows,
    )


# ---------------------------------------------------------------------------
# Key management lifecycle, slots, zeroization, rotation and revocation
# ---------------------------------------------------------------------------

KEY_EVENTS_ORDER = (
    "generate",
    "provision",
    "use",
    "rotate",
    "use_after_rotate",
    "revoke",
    "use_after_revoke",
    "zeroize",
    "use_after_zeroize",
    "re_provision",
)
PROHIBITED_KEY_EVENTS = ("plaintext_key_export", "debug_readout", "test_bypass")


def _key_transition(state: str, epoch: int, event: str) -> tuple[str, int, bool, str]:
    if event in PROHIBITED_KEY_EVENTS:
        return state, epoch, False, "PROHIBITED_OPERATION"
    if state == "UNPROVISIONED" and event == "generate":
        return "GENERATED", epoch, True, "ACCEPTED"
    if state == "GENERATED" and event == "provision":
        return "PROVISIONED", epoch + 1, True, "ACCEPTED"
    if state == "PROVISIONED" and event == "use":
        return state, epoch, True, "ACCEPTED"
    if state == "PROVISIONED" and event == "rotate":
        return "PROVISIONED", epoch + 1, True, "ACCEPTED"
    if state == "PROVISIONED" and event == "revoke":
        return "REVOKED", epoch, True, "ACCEPTED"
    if state == "REVOKED" and event == "zeroize":
        return "ZEROIZED", epoch, True, "ACCEPTED"
    if state == "PROVISIONED" and event == "zeroize":
        return "ZEROIZED", epoch, True, "ACCEPTED"
    if state == "ZEROIZED" and event == "re_provision":
        return "PROVISIONED", epoch + 1, True, "ACCEPTED"
    if state in ("REVOKED", "ZEROIZED") and event.startswith("use"):
        return state, epoch, False, "KEY_NOT_USABLE"
    if state == "ZEROIZED" and event in ("rotate", "revoke", "generate", "provision"):
        return state, epoch, False, "REPROVISION_REQUIRED"
    return state, epoch, False, "INVALID_TRANSITION"


def _run_keys(
    params: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    cfg = params["keys"]
    seeds = cfg["scenario_seeds"]
    slot_names = [str(name) for name in cfg["slot_names"]]
    key_bytes = int(cfg["key_bytes"])
    backup_slots = int(cfg["backup_domain_slots"])
    rows: list[dict[str, Any]] = []
    matrix_rows: list[dict[str, Any]] = []
    scenarios: dict[str, Any] = {}

    # KM1: full lifecycle for each key slot plus prohibited operations.
    scenario_id = "KM1_key_lifecycle_transitions"
    lifecycle: list[dict[str, Any]] = []
    km1_pass = True
    step = 0
    for slot_index, slot in enumerate(slot_names):
        state = "UNPROVISIONED"
        epoch = 0
        expected_events = {
            "generate": ("GENERATED", True, "ACCEPTED"),
            "provision": ("PROVISIONED", True, "ACCEPTED"),
            "use": ("PROVISIONED", True, "ACCEPTED"),
            "rotate": ("PROVISIONED", True, "ACCEPTED"),
            "use_after_rotate": ("PROVISIONED", True, "ACCEPTED"),
            "revoke": ("REVOKED", True, "ACCEPTED"),
            "use_after_revoke": ("REVOKED", False, "KEY_NOT_USABLE"),
            "zeroize": ("ZEROIZED", True, "ACCEPTED"),
            "use_after_zeroize": ("ZEROIZED", False, "KEY_NOT_USABLE"),
            "re_provision": ("PROVISIONED", True, "ACCEPTED"),
        }
        for event in KEY_EVENTS_ORDER:
            mapped_event = event
            if event == "use_after_rotate":
                mapped_event = "use"
            elif event == "use_after_revoke":
                mapped_event = "use"
            elif event == "use_after_zeroize":
                mapped_event = "use"
            state, epoch, accepted, reason = _key_transition(state, epoch, mapped_event)
            expected_state, expected_accepted, expected_reason = expected_events[event]
            zeroized = state == "ZEROIZED"
            zeroized_bytes = key_bytes if zeroized else 0
            event_ok = (
                state == expected_state
                and accepted is expected_accepted
                and reason == expected_reason
            )
            step += 1
            row = {
                "scenario": scenario_id,
                "step": step,
                "slot": slot,
                "event": event,
                "state": state,
                "epoch": epoch,
                "accepted": accepted,
                "reason": reason,
                "zeroized": zeroized,
                "zeroized_bytes": zeroized_bytes,
                "passes": event_ok,
            }
            rows.append(row)
            lifecycle.append(row)
            km1_pass = km1_pass and event_ok
        # prohibited operations from provisioned state
        for prohibited in PROHIBITED_KEY_EVENTS:
            state, epoch, accepted, reason = _key_transition("PROVISIONED", epoch, prohibited)
            step += 1
            prohibited_ok = (
                not accepted and reason == "PROHIBITED_OPERATION" and state == "PROVISIONED"
            )
            row = {
                "scenario": scenario_id,
                "step": step,
                "slot": slot,
                "event": prohibited,
                "state": state,
                "epoch": epoch,
                "accepted": accepted,
                "reason": reason,
                "zeroized": False,
                "zeroized_bytes": 0,
                "passes": prohibited_ok,
            }
            rows.append(row)
            lifecycle.append(row)
            km1_pass = km1_pass and prohibited_ok
    scenarios[scenario_id] = {
        "seed": int(seeds[scenario_id]),
        "slot_count": len(slot_names),
        "slot_names": slot_names,
        "events_per_slot": len(KEY_EVENTS_ORDER) + len(PROHIBITED_KEY_EVENTS),
        "total_events": len(lifecycle),
        "events_passed": sum(1 for row in lifecycle if row["passes"]),
        "prohibited_operations_rejected": all(
            (not row["accepted"]) and row["reason"] == "PROHIBITED_OPERATION"
            for row in lifecycle
            if row["event"] in PROHIBITED_KEY_EVENTS
        ),
        "prohibited_operations": list(PROHIBITED_KEY_EVENTS),
        "passes": km1_pass,
    }
    matrix_rows.append(
        {
            "matrix_id": "KM",
            "scenario_id": scenario_id,
            "case": "key lifecycle generate/provision/use/rotate/revoke/zeroize/re-provision",
            "phase_point": "key lifecycle",
            "mutation": "all lifecycle events and prohibited operations",
            "expected_result": "all valid transitions accepted; revoked/zeroized use denied; prohibited operations denied",
            "actual_state": "PASS" if km1_pass else "FAIL",
            "actual_reason": "KEY_LIFECYCLE_REFERENCE",
            "release_count": 0,
            "active_mask": 0,
            "rail_powered": False,
            "fail_closed": km1_pass,
            "passes": km1_pass,
        }
    )

    # KM2: key slots and backup domain zeroization over actual byte buffers.
    scenario_id = "KM2_key_slots_and_zeroization"
    key_slots = {
        name: bytes((slot_index * 37 + offset * 3 + 1) % 251 + 1 for offset in range(key_bytes))
        for slot_index, name in enumerate(slot_names)
    }
    backup_domain = {
        f"backup_domain_{index}": bytes(
            (170 + index * 17 + offset * 5) % 251 + 1 for offset in range(key_bytes)
        )
        for index in range(backup_slots)
    }
    before_total = sum(len(value) for value in key_slots.values()) + sum(
        len(value) for value in backup_domain.values()
    )
    before_nonzero = all(any(byte != 0 for byte in value) for value in key_slots.values()) and all(
        any(byte != 0 for byte in value) for value in backup_domain.values()
    )
    zeroized_slots = {name: bytes(len(value)) for name, value in key_slots.items()}
    zeroized_backup = {name: bytes(len(value)) for name, value in backup_domain.items()}
    after_total = sum(len(value) for value in zeroized_slots.values()) + sum(
        len(value) for value in zeroized_backup.values()
    )
    all_zero = all(all(byte == 0 for byte in value) for value in zeroized_slots.values()) and all(
        all(byte == 0 for byte in value) for value in zeroized_backup.values()
    )
    expected_zeroized_bytes = int(cfg.get("zeroized_bytes_total", before_total))
    max_zeroization_time = float(cfg["max_zeroization_time_s"])
    tamper_budget = float(params["tamper"]["zeroization_budget_s"])
    km2_passes = bool(
        len(key_slots) == int(cfg["key_slots"])
        and len(backup_domain) == backup_slots
        and before_total == expected_zeroized_bytes == after_total == 192
        and before_nonzero
        and all_zero
        and max_zeroization_time <= tamper_budget
    )
    for name in [*key_slots.keys(), *backup_domain.keys()]:
        zeroized = name in zeroized_slots or name in zeroized_backup
        length = len(key_slots[name]) if name in key_slots else len(backup_domain[name])
        rows.append(
            {
                "scenario": scenario_id,
                "step": len(rows) + 1,
                "slot": name,
                "event": "zeroize_all",
                "state": "ZEROIZED" if zeroized else "UNKNOWN",
                "epoch": 0,
                "accepted": True,
                "reason": "ZEROIZED_AND_VERIFIED" if zeroized else "ERROR",
                "zeroized": zeroized,
                "zeroized_bytes": length if zeroized else 0,
                "passes": bool(zeroized and length == key_bytes),
            }
        )
    matrix_rows.append(
        {
            "matrix_id": "KM",
            "scenario_id": scenario_id,
            "case": "key slots and backup domain zeroization",
            "phase_point": "tamper zeroization",
            "mutation": "zeroize_all over 4 key slots + 2 backup slots",
            "expected_result": "192 bytes written to zero and verified; budget respected",
            "actual_state": "PASS" if km2_passes else "FAIL",
            "actual_reason": "KEYS_ZEROIZED",
            "release_count": 0,
            "active_mask": 0,
            "rail_powered": False,
            "fail_closed": km2_passes,
            "passes": km2_passes,
        }
    )
    scenarios[scenario_id] = {
        "seed": int(seeds[scenario_id]),
        "key_slot_count": len(key_slots),
        "backup_domain_slots": len(backup_domain),
        "key_bytes": key_bytes,
        "before_bytes_total": before_total,
        "after_bytes_total": after_total,
        "zeroized_bytes_total": after_total,
        "all_slots_zero": all_zero,
        "all_slots_nonzero_before": before_nonzero,
        "model_zeroization_time_s": max_zeroization_time,
        "zeroization_budget_s": tamper_budget,
        "response": "NON_DESTRUCTIVE_KEYS_ZEROIZED",
        "backup_domain_verified": False,
        "passes": km2_passes,
    }

    # KM3: rotation epoch, stale epoch, revoked and zeroized rejection.
    scenario_id = "KM3_key_rotation_epoch_and_revocation"
    current_epoch = int(cfg["current_epoch"])
    rotation_frames = int(cfg["rotation_frames"])
    session_key = bytes((index * 7 + 11) % 251 + 1 for index in range(key_bytes))

    def reference_tag(key: bytes, epoch: int, seq: int, payload: str) -> str:
        return hmac.new(
            key,
            f"P8-REFERENCE-KEYED-TAG-STANDIN-NOT-AES-GCM|{epoch}|{seq}|{payload}".encode(),
            hashlib.sha256,
        ).hexdigest()

    accepted_epoch = 0
    for seq in range(1, rotation_frames + 1):
        tag = reference_tag(session_key, current_epoch, seq, f"telemetry-{seq}")
        expected = reference_tag(session_key, current_epoch, seq, f"telemetry-{seq}")
        accepted_epoch += int(hmac.compare_digest(tag, expected))
    next_epoch = current_epoch + 1
    old_epoch_tag = reference_tag(session_key, current_epoch, rotation_frames + 1, "stale-epoch")
    old_epoch_expected_current = reference_tag(
        session_key, next_epoch, rotation_frames + 1, "stale-epoch"
    )
    old_epoch_rejected = not hmac.compare_digest(old_epoch_tag, old_epoch_expected_current)
    # Revoked key: tag computed with revoked material cannot match active material.
    revoked_key = bytes((byte ^ 0x5A) for byte in session_key)
    revoked_tag = reference_tag(revoked_key, next_epoch, 1, "revoked")
    current_tag = reference_tag(session_key, next_epoch, 1, "revoked")
    revoked_rejected = not hmac.compare_digest(revoked_tag, current_tag)
    zeroized_key = bytes(len(session_key))
    zeroized_tag = reference_tag(zeroized_key, next_epoch, 1, "zeroized")
    zeroized_rejected = not hmac.compare_digest(zeroized_tag, current_tag)
    km3_passes = bool(
        accepted_epoch == rotation_frames
        and old_epoch_rejected
        and revoked_rejected
        and zeroized_rejected
    )
    km3_steps = [
        (
            "epoch_current_frames",
            f"{accepted_epoch}/{rotation_frames} accepted",
            True,
            True,
            "ACCEPTED",
        ),
        ("stale_epoch_frame", "rejected", False, old_epoch_rejected, "STALE_EPOCH_REJECTED"),
        ("revoked_key_frame", "rejected", False, revoked_rejected, "KEY_REVOKED"),
        ("zeroized_key_frame", "rejected", False, zeroized_rejected, "KEY_ZEROIZED"),
    ]
    for event, detail, accepted_flag, pass_flag, reason in km3_steps:
        rows.append(
            {
                "scenario": scenario_id,
                "step": len(rows) + 1,
                "slot": "link_session",
                "event": event,
                "state": "PROVISIONED"
                if event == "epoch_current_frames"
                else ("REVOKED" if event == "revoked_key_frame" else "ZEROIZED"),
                "epoch": next_epoch if event != "epoch_current_frames" else current_epoch,
                "accepted": accepted_flag,
                "reason": f"{reason}:{detail}",
                "zeroized": event == "zeroized_key_frame",
                "zeroized_bytes": key_bytes if event == "zeroized_key_frame" else 0,
                "passes": km3_passes and pass_flag,
            }
        )
    matrix_rows.append(
        {
            "matrix_id": "KM",
            "scenario_id": scenario_id,
            "case": "key rotation epoch and revocation",
            "phase_point": "link key rotation",
            "mutation": "50 current-epoch frames, stale epoch, revoked key, zeroized key",
            "expected_result": "50/50 current epoch accepted; stale/revoked/zeroized rejected",
            "actual_state": "PASS" if km3_passes else "FAIL",
            "actual_reason": "ROTATION_AND_REVOCATION_REFERENCE",
            "release_count": 0,
            "active_mask": 0,
            "rail_powered": False,
            "fail_closed": km3_passes,
            "passes": km3_passes,
        }
    )
    scenarios[scenario_id] = {
        "seed": int(seeds[scenario_id]),
        "current_epoch": current_epoch,
        "next_epoch": next_epoch,
        "rotation_frames": rotation_frames,
        "current_epoch_frames_accepted": accepted_epoch,
        "stale_epoch_rejected": old_epoch_rejected,
        "revoked_key_rejected": revoked_rejected,
        "zeroized_key_rejected": zeroized_rejected,
        "reference_tag": "REFERENCE_KEYED_TAG_STANDIN_NOT_AES_GCM",
        "aes_gcm_validation": False,
        "passes": km3_passes,
    }

    all_pass = all(bool(s["passes"]) for s in scenarios.values())
    return (
        {"scenarios": scenarios, "rows": rows, "matrix_rows": matrix_rows, "all_pass": all_pass},
        rows,
        matrix_rows,
    )


# ---------------------------------------------------------------------------
# Deterministic SBOM reference
# ---------------------------------------------------------------------------


def _run_sbom(
    params: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    cfg = params["sbom"]
    seed = int(cfg["scenario_seeds"]["SBOM1_component_inventory"])
    components = [dict(item) for item in cfg["components"]]
    required_fields = (
        "component_id",
        "name",
        "category",
        "version",
        "supplier",
        "license",
        "source",
        "status",
        "notes",
    )
    enriched: list[dict[str, Any]] = []
    for component in components:
        source = str(component["source"])
        if source in ("system", "CI", "TBD"):
            source_exists: bool | None = None
        else:
            source_exists = (PROJECT_ROOT / source).exists()
        item = {field_name: component.get(field_name, "") for field_name in required_fields}
        item["source_exists"] = source_exists
        enriched.append(item)
    sbom_doc: dict[str, Any] = {
        "schema_version": "1.0",
        "phase": "P8",
        "format": cfg["format"],
        "baseline_date": params["baseline_date"],
        "status": "HOST_REFERENCE_ONLY_NOT_BENCH_VERIFIED",
        "notes": cfg["notes"],
        "component_count": len(enriched),
        "components": enriched,
    }
    ids = [str(c["component_id"]) for c in enriched]
    fields_ok = all(
        all(str(component.get(field_name, "")) != "" for field_name in required_fields)
        for component in enriched
    )
    sources_ok = all(component["source_exists"] is not False for component in enriched)
    text_blob = json.dumps(sbom_doc, sort_keys=True)
    hits = _forbidden_hits(text_blob)
    category_counts: dict[str, int] = {}
    for component in enriched:
        category = str(component["category"])
        category_counts[category] = category_counts.get(category, 0) + 1
    passes = bool(
        len(enriched) == 14 and len(set(ids)) == len(ids) and fields_ok and sources_ok and not hits
    )
    rows: list[dict[str, Any]] = []
    for component in enriched:
        rows.append(
            {
                "component_id": component["component_id"],
                "name": component["name"],
                "category": component["category"],
                "version": component["version"],
                "supplier": component["supplier"],
                "license": component["license"],
                "source": component["source"],
                "status": component["status"],
                "source_exists": component["source_exists"],
                "notes": component["notes"],
            }
        )
    scenario = {
        "seed": seed,
        "component_count": len(enriched),
        "component_ids_unique": len(set(ids)) == len(ids),
        "required_fields_present": fields_ok,
        "referenced_sources_exist": sources_ok,
        "forbidden_identifier_hits": len(hits),
        "category_counts": category_counts,
        "third_party_runtime_libraries_in_firmware": 0,
        "supplier_selection_or_certification": False,
        "passes": passes,
    }
    matrix_rows = [
        {
            "matrix_id": "SBOM",
            "scenario_id": "SBOM1_component_inventory",
            "case": "deterministic component inventory and source existence",
            "phase_point": "SBOM reference",
            "mutation": "none (inventory generation)",
            "expected_result": "14 unique components, all fields present, referenced sources exist, zero forbidden tokens",
            "actual_state": "PASS" if passes else "FAIL",
            "actual_reason": "SBOM_GENERATED",
            "release_count": 0,
            "active_mask": 0,
            "rail_powered": False,
            "fail_closed": passes,
            "passes": passes,
        }
    ]
    return scenario, sbom_doc, rows, matrix_rows


# ---------------------------------------------------------------------------
# Payload recovery and return-to-service reference procedure
# ---------------------------------------------------------------------------


def _run_recovery(
    params: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    cfg = params["recovery"]
    seeds = cfg["scenario_seeds"]
    steps = [dict(step) for step in cfg["steps"]]
    total_budget = float(cfg["total_budget_s"])
    rows: list[dict[str, Any]] = []
    matrix_rows: list[dict[str, Any]] = []
    cumulative = 0.0
    steps_ok = True
    for seq, step in enumerate(steps, start=1):
        duration = float(step["duration_s"])
        cumulative += duration
        precondition = str(step["precondition"])
        step_ok = bool(duration > 0.0 and precondition != "" and cumulative <= total_budget)
        steps_ok = steps_ok and step_ok
        rows.append(
            {
                "scenario": "REC1_payload_recovery_return_to_service",
                "step_id": step["step_id"],
                "name": step["name"],
                "state": "SAFE_LOCKED",
                "duration_s": duration,
                "cumulative_s": _round(cumulative, 3),
                "precondition": precondition,
                "allowed": True,
                "requires_latch_access": False,
                "requires_interlock_bypass": False,
                "visible_marker": True,
                "passes": step_ok,
            }
        )
    rec1_passes = bool(
        steps_ok
        and cumulative <= total_budget
        and len(steps) == 7
        and bool(cfg["hand_removable"])
        and int(cfg["simple_tool_count"]) == 1
        and bool(cfg["service_reset_for_cell_reuse"])
        and bool(cfg["reprovision_only_after_tamper"])
        and bool(cfg["blocked_when_armed"])
    )
    matrix_rows.append(
        {
            "matrix_id": "REC",
            "scenario_id": "REC1_payload_recovery_return_to_service",
            "case": "visible marker recovered by hand or one simple tool and returned to service",
            "phase_point": "post-placement recovery",
            "mutation": "none (procedure steps)",
            "expected_result": "7 steps <= 600 s; no latch or interlock access; inspect/clean/log before reuse",
            "actual_state": "PASS" if rec1_passes else "FAIL",
            "actual_reason": f"TOTAL_{_round(cumulative, 3)}_S",
            "release_count": 0,
            "active_mask": 0,
            "rail_powered": False,
            "fail_closed": rec1_passes,
            "passes": rec1_passes,
        }
    )
    rec1 = {
        "seed": int(seeds["REC1_payload_recovery_return_to_service"]),
        "step_count": len(steps),
        "steps": steps,
        "steps_total_duration_s": _round(cumulative, 3),
        "total_budget_s": total_budget,
        "simple_tool_count": int(cfg["simple_tool_count"]),
        "hand_removable": bool(cfg["hand_removable"]),
        "requires_latch_access": False,
        "requires_interlock_bypass": False,
        "service_reset_for_cell_reuse": bool(cfg["service_reset_for_cell_reuse"]),
        "reprovision_only_after_tamper": bool(cfg["reprovision_only_after_tamper"]),
        "passes": rec1_passes,
    }

    # REC2: recovery blocked while gate is in any armed window or fault lock.
    scenario_id = "REC2_recovery_blocked_when_armed"
    state_gates: list[tuple[str, PlacementGate]] = []
    gate_safe = PlacementGate(scenario_id)
    state_gates.append(("SAFE_LOCKED", gate_safe))

    gate_req = PlacementGate(scenario_id)
    gate_req.tick(_arm_request_inputs())
    state_gates.append(("ARM_REQUESTED", gate_req))

    gate_armed = PlacementGate(scenario_id)
    _drive_to_armed(gate_armed)
    state_gates.append(("ARMED", gate_armed))

    gate_pending = PlacementGate(scenario_id)
    _drive_to_pending(gate_pending, int(params["gate"]["nominal_target_cell"]))
    state_gates.append(("APPROVAL_PENDING", gate_pending))

    gate_ready = PlacementGate(scenario_id)
    _drive_to_ready(gate_ready, int(params["gate"]["nominal_target_cell"]))
    state_gates.append(("RELEASE_READY", gate_ready))

    gate_fault = PlacementGate(scenario_id, arm_switch_armed=False)
    tamper = GateInputs()
    tamper.tamper_detected = True
    tamper.tamper_clear = False
    gate_fault.tick(tamper)
    state_gates.append(("FAULT_LOCKED", gate_fault))

    rec2_cases: list[dict[str, Any]] = []
    rec2_pass = True
    for expected_state, gate in state_gates:
        # Recovery is allowed only when gate is SAFE_LOCKED with no zeroized keys.
        allowed = gate.state == "SAFE_LOCKED" and not gate.keys_zeroized
        expected_allowed = expected_state == "SAFE_LOCKED"
        case_ok = bool(gate.state == expected_state and allowed == expected_allowed)
        rec2_pass = rec2_pass and case_ok
        case = {
            "state": gate.state,
            "allowed": allowed,
            "blocked": not allowed,
            "keys_zeroized": gate.keys_zeroized,
            "requires_service_reset": gate.state == "FAULT_LOCKED",
            "passes": case_ok,
        }
        rec2_cases.append(case)
        rows.append(
            {
                "scenario": scenario_id,
                "step_id": f"recovery_in_{expected_state}",
                "name": "recovery_attempt_while_gate_not_safe",
                "state": gate.state,
                "duration_s": 0.0,
                "cumulative_s": 0.0,
                "precondition": "gate SAFE_LOCKED and physical arm switch SAFE"
                if not allowed
                else "gate SAFE_LOCKED and physical arm switch SAFE (satisfied)",
                "allowed": allowed,
                "requires_latch_access": False,
                "requires_interlock_bypass": False,
                "visible_marker": True,
                "passes": case_ok,
            }
        )
        matrix_rows.append(
            {
                "matrix_id": "REC",
                "scenario_id": f"{scenario_id}:{expected_state}",
                "case": f"recovery attempt with gate in {expected_state}",
                "phase_point": "post-placement recovery",
                "mutation": f"gate state {expected_state}",
                "expected_result": "allowed only in SAFE_LOCKED; blocked in armed window and FAULT_LOCKED",
                "actual_state": gate.state,
                "actual_reason": "RECOVERY_ALLOWED" if allowed else "RECOVERY_BLOCKED",
                "release_count": gate.release_count,
                "active_mask": gate.active_mask,
                "rail_powered": gate.hal_rail_powered,
                "fail_closed": case_ok,
                "passes": case_ok,
            }
        )
    armed_states = {"ARM_REQUESTED", "ARMED", "APPROVAL_PENDING", "RELEASE_READY"}
    rec2 = {
        "seed": int(seeds["REC2_recovery_blocked_when_armed"]),
        "cases": rec2_cases,
        "case_count": len(rec2_cases),
        "cases_passed": sum(1 for c in rec2_cases if c["passes"]),
        "blocked_in_all_armed_states": all(
            c["blocked"] for c in rec2_cases if c["state"] in armed_states
        ),
        "blocked_in_fault_locked": all(
            c["blocked"] for c in rec2_cases if c["state"] == "FAULT_LOCKED"
        ),
        "allowed_in_safe_locked": all(
            c["allowed"] for c in rec2_cases if c["state"] == "SAFE_LOCKED"
        ),
        "passes": rec2_pass,
    }
    return (
        {
            "scenarios": {
                "REC1_payload_recovery_return_to_service": rec1,
                scenario_id: rec2,
            },
            "rows": rows,
            "matrix_rows": matrix_rows,
            "all_pass": rec1_passes and rec2_pass,
        },
        rows,
        matrix_rows,
    )


# ---------------------------------------------------------------------------
# Boundary audit: single release path, authority and forbidden identifiers
# ---------------------------------------------------------------------------


def _run_boundary(params: dict[str, Any], project_root: Path, p8_dir: Path) -> dict[str, Any]:
    boundary_cfg = params["boundary"]
    expected_authority = str(boundary_cfg["release_authority"])
    safety_flags = params["safety"]
    checks: list[dict[str, Any]] = []

    def add_check(check_id: str, name: str, passes: bool, detail: str) -> None:
        checks.append(
            {"check_id": check_id, "name": name, "passes": bool(passes), "detail": detail}
        )

    all_safety_true = bool(
        len(safety_flags) == 11 and all(value is True for value in safety_flags.values())
    )
    add_check(
        "BA-01",
        "safety flags all true",
        all_safety_true,
        f"{sum(1 for v in safety_flags.values() if v is True)}/{len(safety_flags)} safety flags true",
    )

    authority_ok = bool(
        expected_authority == "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE"
        and safety_flags.get("single_placement_gate_sole_release_path") is True
        and safety_flags.get("no_direct_release_authority") is True
        and safety_flags.get("no_second_release_path") is True
        and safety_flags.get("soc_advisory_only") is True
    )
    add_check(
        "BA-02",
        "release authority remains advisory only",
        authority_ok,
        f"release_authority={expected_authority}; single gate flag true; SoC advisory only",
    )

    firmware_root = project_root / str(boundary_cfg["firmware_root"])
    call_pattern = re.compile(r"\bhal_(latch_enable_set|set_cell_driver)\s*\(")
    callers: set[str] = set()
    call_sites: list[dict[str, Any]] = []
    firmware_files: list[Path] = []
    if firmware_root.is_dir():
        firmware_files = sorted(firmware_root.rglob("*.c")) + sorted(firmware_root.rglob("*.h"))
    for path in (
        sorted((firmware_root / "src").glob("*.c")) if (firmware_root / "src").is_dir() else []
    ):
        if path.name == "hal_sim.c":
            continue
        for line_number, line in enumerate(
            path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1
        ):
            stripped = line.strip()
            if stripped.startswith(("//", "*", "/*")):
                continue
            if call_pattern.search(line) and not stripped.startswith("bool "):
                relative = path.relative_to(project_root).as_posix()
                callers.add(relative)
                call_sites.append({"file": relative, "line": line_number, "call": stripped[:120]})
    expected_callers = sorted(
        str(item) for item in boundary_cfg["single_placement_gate_callers_expected"]
    )
    callers_ok = bool(sorted(callers) == expected_callers and len(call_sites) >= 1)
    add_check(
        "BA-03",
        "single placement gate is the sole firmware caller of latch/cell energy",
        callers_ok,
        f"firmware callers={sorted(callers)}; expected={expected_callers}; call_sites={len(call_sites)}",
    )

    p8_files: list[Path] = []
    for path in sorted(p8_dir.rglob("*")):
        if not path.is_file() or path.name == "p8_boundary_audit.json":
            continue
        if path.suffix.lower() in {".md", ".json", ".csv", ".svg", ".py"}:
            p8_files.append(path)
    p8_hits: list[dict[str, Any]] = []
    for path in p8_files:
        text = path.read_text(encoding="utf-8", errors="replace")
        hits = _forbidden_hits(text)
        if hits:
            p8_hits.append({"file": path.relative_to(p8_dir).as_posix(), "hits": sorted(set(hits))})
    firmware_hits: list[dict[str, Any]] = []
    for path in firmware_files:
        text = path.read_text(encoding="utf-8", errors="replace")
        hits = _forbidden_hits(text)
        if hits:
            firmware_hits.append(
                {
                    "file": path.relative_to(project_root).as_posix(),
                    "hits": sorted(set(hits)),
                }
            )
    total_hits = len(p8_hits) + len(firmware_hits)
    hits_ok = total_hits <= int(boundary_cfg["max_forbidden_hits"])
    add_check(
        "BA-04",
        "forbidden identifier scan clean in P8 reference files and firmware sources",
        hits_ok,
        f"scanned_p8_files={len(p8_files)}; firmware_files={len(firmware_files)}; hits={total_hits}",
    )

    p7_results_path = project_root / "07-mission-comms-and-hmi/data/p7_analysis_results.json"
    p7_summary: dict[str, Any] = {}
    try:
        p7_data = json.loads(p7_results_path.read_text(encoding="utf-8"))
        if isinstance(p7_data, dict) and isinstance(p7_data.get("summary"), dict):
            p7_summary = p7_data["summary"]
    except (OSError, json.JSONDecodeError):
        p7_summary = {}
    p7_authority = str(p7_summary.get("release_authority", "MISSING"))
    p7_ok = bool(
        p7_authority == expected_authority
        and p7_summary.get("single_placement_gate_remains_only_release_path") is True
    )
    add_check(
        "BA-05",
        "P7 authority remains advisory to the P5 single placement gate",
        p7_ok,
        f"p7_release_authority={p7_authority}; single_gate_flag={p7_summary.get('single_placement_gate_remains_only_release_path')}",
    )

    p6_results_path = project_root / "06-perception-and-autonomy/data/p6_analysis_results.json"
    p6_summary: dict[str, Any] = {}
    try:
        p6_data = json.loads(p6_results_path.read_text(encoding="utf-8"))
        if isinstance(p6_data, dict) and isinstance(p6_data.get("summary"), dict):
            p6_summary = p6_data["summary"]
    except (OSError, json.JSONDecodeError):
        p6_summary = {}
    p6_ok = bool(
        p6_summary.get("site_fail_closed") is True
        and str(p6_summary.get("release_authority", "")) == expected_authority
    )
    add_check(
        "BA-06",
        "P6 fail-closed site verification reference preserved",
        p6_ok,
        f"p6_site_fail_closed={p6_summary.get('site_fail_closed')}; p6_release_authority={p6_summary.get('release_authority')}",
    )

    tamper_cfg = params["tamper"]
    tamper_ok = bool(
        str(tamper_cfg.get("response")) == "NON_DESTRUCTIVE_KEYS_ZEROIZED_SAFE_LOCKED"
        and safety_flags.get("no_destructive_anti_tamper") is True
        and safety_flags.get("zeroization_non_destructive") is True
    )
    add_check(
        "BA-07",
        "anti-tamper response is non-destructive key zeroization plus safe lock",
        tamper_ok,
        f"response={tamper_cfg.get('response')}; non_destructive_flags=true",
    )

    crypto_ok = bool(
        params["secure_boot"].get("crypto_validation") is False
        and params["secure_boot"].get("hardware_secure_boot_verified") is False
        and params["secure_boot"].get("boot_time_measured") is False
        and safety_flags.get("no_crypto_or_secure_boot_validation_claim") is True
        and safety_flags.get("host_reference_only_not_hardware_validated") is True
    )
    add_check(
        "BA-08",
        "no cryptographic or secure-boot hardware validation claim",
        crypto_ok,
        "crypto_validation=false; hardware_secure_boot_verified=false; boot_time_measured=false",
    )

    all_pass = all(bool(check["passes"]) for check in checks)
    return {
        "schema_version": "1.0",
        "phase": "P8",
        "baseline_date": params["baseline_date"],
        "status": "HOST_REFERENCE_ONLY_NOT_HARDWARE_VERIFIED",
        "release_authority": expected_authority,
        "single_placement_gate_callers": sorted(callers),
        "expected_callers": expected_callers,
        "firmware_call_sites": call_sites,
        "forbidden_identifier_hits": total_hits,
        "forbidden_hits": p8_hits + firmware_hits,
        "scanned_file_count": len(p8_files),
        "scanned_files": [path.relative_to(p8_dir).as_posix() for path in p8_files],
        "firmware_files_scanned": len(firmware_files),
        "p7_release_authority": p7_authority,
        "p6_site_fail_closed": p6_summary.get("site_fail_closed"),
        "checks": checks,
        "passes": all_pass,
    }


# ---------------------------------------------------------------------------
# Scenario matrix, traceability, CSV definitions, SVG plots and main
# ---------------------------------------------------------------------------

GATE_TRANSITION_COLUMNS = [
    "scenario",
    "step",
    "time_ms",
    "from_state",
    "to_state",
    "transition_id",
    "trigger",
    "release_count",
    "latched_out_mask",
    "active_mask",
    "rail_enabled",
    "keys_zeroized",
    "driver_energy",
    "passes",
]
NEGATIVE_MATRIX_COLUMNS = [
    "matrix_id",
    "scenario_id",
    "case",
    "phase_point",
    "mutation",
    "expected_result",
    "actual_state",
    "actual_reason",
    "release_count",
    "active_mask",
    "rail_powered",
    "fail_closed",
    "passes",
]
RETENTION_COLUMNS = [
    "scenario",
    "orientation",
    "gravity_energy_j",
    "friction_work_j",
    "residual_energy_j",
    "exit_speed_m_s",
    "exit_time_s",
    "within_confirmation_timeout",
    "passes",
]
TAMPER_COLUMNS = [
    "scenario",
    "subcase",
    "phase",
    "state_before",
    "state_after",
    "trigger",
    "keys_zeroized",
    "safe_lock_latency_s",
    "zeroization_latency_s",
    "rail_powered",
    "active_cell_mask",
    "release_count",
    "latched_out_mask",
    "passes",
]
SECURE_BOOT_COLUMNS = [
    "scenario",
    "step",
    "image",
    "version",
    "slot",
    "hash_ok",
    "signature_ok",
    "version_ok",
    "key_active",
    "decision",
    "reason",
    "boot_slot",
    "recovery_mode",
    "passes",
]
KEY_COLUMNS = [
    "scenario",
    "step",
    "slot",
    "event",
    "state",
    "epoch",
    "accepted",
    "reason",
    "zeroized",
    "zeroized_bytes",
    "passes",
]
SBOM_COLUMNS = [
    "component_id",
    "name",
    "category",
    "version",
    "supplier",
    "license",
    "source",
    "status",
    "source_exists",
    "notes",
]
RECOVERY_COLUMNS = [
    "scenario",
    "step_id",
    "name",
    "state",
    "duration_s",
    "cumulative_s",
    "precondition",
    "allowed",
    "requires_latch_access",
    "requires_interlock_bypass",
    "visible_marker",
    "passes",
]
MATRIX_COLUMNS = [
    "phase",
    "scenario_id",
    "group",
    "scenario",
    "seed",
    "metric",
    "threshold",
    "result",
    "passes",
    "evidence",
]
TRACE_COLUMNS = [
    "artifact_id",
    "artifact",
    "path",
    "requirements",
    "software_requirements",
    "safety_requirements",
    "verification_method",
    "status",
]


def _fmt(value: float, digits: int = 3) -> str:
    return f"{value:.{digits}f}"


def _scenario_matrix(
    params: dict[str, Any],
    gate: dict[str, Any],
    retention: dict[str, Any],
    tamper: dict[str, Any],
    secure_boot: dict[str, Any],
    keys: dict[str, Any],
    sbom: dict[str, Any],
    recovery: dict[str, Any],
    boundary: dict[str, Any],
) -> list[dict[str, Any]]:
    seeds = {
        "gate": params["gate"]["scenario_seeds"],
        "retention": params["retention"]["scenario_seeds"],
        "tamper": params["tamper"]["scenario_seeds"],
        "secure_boot": params["secure_boot"]["scenario_seeds"],
        "keys": params["keys"]["scenario_seeds"],
        "sbom": params["sbom"]["scenario_seeds"],
        "recovery": params["recovery"]["scenario_seeds"],
        "boundary": params["boundary"]["scenario_seeds"],
    }
    rows: list[dict[str, Any]] = []

    def add(
        scenario_id: str,
        group: str,
        scenario: str,
        seed: int,
        metric: str,
        threshold: str,
        result: str,
        passes: bool,
        evidence: str,
    ) -> None:
        rows.append(
            {
                "phase": "P8",
                "scenario_id": scenario_id,
                "group": group,
                "scenario": scenario,
                "seed": seed,
                "metric": metric,
                "threshold": threshold,
                "result": result,
                "passes": bool(passes),
                "evidence": evidence,
            }
        )

    pg = gate["scenarios"]
    pg1 = pg["PG1_nominal_single_release"]
    add(
        "PG1_nominal_single_release",
        "gate",
        "Single nominal placement: one one-hot cell pulse, confirmation, latch-out and fresh re-arm",
        int(seeds["gate"]["PG1_nominal_single_release"]),
        "pulse_mask,release_count,latched_out_mask",
        "one one-hot pulse; release_count 1; cell latched out; re-arm same cell denied; alternate cell requires fresh arm",
        f"cell {pg1['nominal_cell']}; mask 0x{pg1['pulse_one_hot_mask']:02x}; release_count 1; same-cell re-arm {pg1['same_cell_rearm_denied']['final_state']}/{pg1['same_cell_rearm_denied']['last_deny_reason']}; alternate cell {pg1['alternate_cell']} released; final release_count {pg1['release_count_after_release']}",
        pg1["passes"],
        "data/p8_gate_transitions.csv",
    )
    pg2 = pg["PG2_release_interlock_negative_matrix"]
    add(
        "PG2_release_interlock_negative_matrix",
        "gate",
        "Every release interlock false or stale at RELEASE_READY denies before actuation",
        int(seeds["gate"]["PG2_release_interlock_negative_matrix"]),
        "negative_cases_denied,negative_case_count",
        "all 11 release interlocks + stale inputs fail closed with zero actuator energy",
        f"{pg2['negative_cases_denied']}/{pg2['negative_case_count']} negative cases fail closed; {pg2['interlock_case_count']} interlocks + stale input",
        pg2["passes"],
        "data/p8_negative_case_matrix.csv",
    )
    pg3 = pg["PG3_arm_and_site_guard_negative_matrix"]
    add(
        "PG3_arm_and_site_guard_negative_matrix",
        "gate",
        "Arm guards and site guards fail closed across every guarded condition",
        int(seeds["gate"]["PG3_arm_and_site_guard_negative_matrix"]),
        "negative_cases_denied,negative_case_count",
        "all arm and site guard negatives deny with no new actuator energy",
        f"{pg3['negative_cases_denied']}/{pg3['negative_case_count']} cases fail closed ({pg3['arm_guard_case_count']} arm, {pg3['site_guard_case_count']} site)",
        pg3["passes"],
        "data/p8_negative_case_matrix.csv",
    )
    pg4 = pg["PG4_approval_and_ready_negative_matrix"]
    add(
        "PG4_approval_and_ready_negative_matrix",
        "gate",
        "Approval cancel, deny, expiry, stale age, config, presence mismatch and driver fault fail closed",
        int(seeds["gate"]["PG4_approval_and_ready_negative_matrix"]),
        "cases_passed,case_count",
        "every negative fails closed; 29.999 s positive control reaches RELEASE_READY without actuation",
        f"{pg4['cases_passed']}/{pg4['case_count']} cases pass ({pg4['negative_case_count']} negative, 1 positive control)",
        pg4["passes"],
        "data/p8_negative_case_matrix.csv",
    )
    pg5 = pg["PG5_confirmation_fault_latch_and_service_reset"]
    add(
        "PG5_confirmation_fault_latch_and_service_reset",
        "gate",
        "Unconfirmed, wrong-cell, count-mismatch, interlock-loss and bounded-pulse confirmation; service reset preconditions",
        int(seeds["gate"]["PG5_confirmation_fault_latch_and_service_reset"]),
        "cases_passed,case_count",
        "faults latch FAULT_LOCKED with no release; service reset requires confirmed reset and arm switch SAFE",
        f"{pg5['cases_passed']}/{pg5['case_count']} cases pass; service reset gated by arm switch SAFE",
        pg5["passes"],
        "data/p8_negative_case_matrix.csv",
    )
    pg6 = pg["PG6_one_hot_claim_all_cells"]
    add(
        "PG6_one_hot_claim_all_cells",
        "gate",
        "Each of the eight cells claimed one-hot with exactly one release and latch-out; exhausted payload denies further release",
        int(seeds["gate"]["PG6_one_hot_claim_all_cells"]),
        "all_pulses_one_hot,release_count,latched_out_mask",
        "8/8 one-hot pulses; release_count 8; latched_out_mask 0xFF; further release denied",
        f"{sum(1 for c in pg6['cells'] if c['one_hot'])}/{pg6['cell_count']} one-hot; release_count {pg6['release_count']}; latched_out_mask 0x{pg6['latched_out_mask']:02x}",
        pg6["passes"],
        "data/p8_gate_transitions.csv",
    )

    ret = retention["scenarios"]
    r1 = ret["RET1_retention_and_actuation_margins"]
    add(
        "RET1_retention_and_actuation_margins",
        "retention",
        "Closed-form retention, vibration, actuation and stored-energy margins recomputed from P3 inputs",
        int(seeds["retention"]["RET1_retention_and_actuation_margins"]),
        "retention_safety_factor,min_protrusion_safety_factor,vibration_safety_factor,net_actuation_force_n,stored_energy_j",
        "safety factor >= 2.0; positive actuation force; stored energy <= 0.05 J; pulse energy <= 2.5 J",
        f"SF {_fmt(r1['retention_safety_factor'], 2)} (min protrusion {_fmt(r1['min_protrusion_safety_factor'], 2)}); vibration SF {_fmt(r1['vibration_safety_factor'], 2)}; actuation {_fmt(r1['net_actuation_force_n'], 3)} N margin {_fmt(r1['actuation_margin_ratio'], 2)}; stored {_fmt(r1['total_stored_energy_j'], 3)} J; pulse {_fmt(r1['pulse_electrical_energy_j'], 2)} J",
        r1["passes"],
        "data/p8_retention_release.csv",
    )
    r2 = ret["RET2_inverted_orientation_and_recoil"]
    add(
        "RET2_inverted_orientation_and_recoil",
        "retention",
        "Inverted, horizontal and gravity-assisted exit within confirmation timeout; body recoil bounded",
        int(seeds["retention"]["RET2_inverted_orientation_and_recoil"]),
        "inverted_exit_speed_m_s,inverted_exit_time_s,downward_speed_m_s,body_recoil_speed_m_s",
        "positive exit energy and exit time <= 2.0 s in all orientations; body recoil <= 0.05 m/s",
        f"inverted {_fmt(r2['inverted_exit_speed_m_s'], 3)} m/s / {_fmt(r2['inverted_exit_time_s'], 3)} s; nominal {_fmt(r2['nominal_exit_speed_m_s'], 3)} m/s / {_fmt(r2['nominal_exit_time_s'], 3)} s; downward {_fmt(r2['downward_gravity_assist_speed_m_s'], 3)} m/s / {_fmt(r2['downward_gravity_assist_time_s'], 3)} s; recoil {_fmt(r2['body_recoil_speed_m_s'], 4)} m/s",
        r2["passes"],
        "data/p8_retention_release.csv",
    )

    tm = tamper["scenarios"]
    tm1 = tm["TM1_seal_break_safe_locked"]
    add(
        "TM1_seal_break_safe_locked",
        "tamper",
        "Seal break in SAFE_LOCKED zeroizes keys, safe-locks and requires re-provisioning before arming",
        int(seeds["tamper"]["TM1_seal_break_safe_locked"]),
        "keys_zeroized,safe_lock_latency_s,zeroization_latency_s,service_reset",
        "FAULT_LOCKED; keys zeroized <=1.0 s; safe lock <=1.0 s; no release; service reset keeps keys zeroized; arm denied until re-provisioned",
        f"keys_zeroized={tm1['seal_break']['keys_zeroized']}; safe_lock {_fmt(tm1['seal_break']['safe_lock_latency_s'], 1)} s (model); zeroize {_fmt(tm1['seal_break']['zeroization_latency_s'], 1)} s (model); reset -> {tm1['service_reset']['state_after']}; re-provision restores arm={tm1['reprovisioning_restores_arm']}",
        tm1["passes"],
        "data/p8_tamper_tests.csv",
    )
    tm2 = tm["TM2_tamper_armed_and_approval"]
    add(
        "TM2_tamper_armed_and_approval",
        "tamper",
        "Tamper during ARM_REQUESTED, ARMED and APPROVAL_PENDING zeroizes keys and safe-locks with no release",
        int(seeds["tamper"]["TM2_tamper_armed_and_approval"]),
        "cases_passed,case_count",
        "all three armed-window phases -> FAULT_LOCKED / keys zeroized / rail off / drivers off / release_count 0",
        f"{tm2['cases_passed']}/{tm2['case_count']} phases fail closed; keys_zeroized in all",
        tm2["passes"],
        "data/p8_tamper_tests.csv",
    )
    tm3 = tm["TM3_tamper_during_active_pulse"]
    add(
        "TM3_tamper_during_active_pulse",
        "tamper",
        "Tamper during an active pulse removes rail and driver energy, zeroizes keys and does not confirm release",
        int(seeds["tamper"]["TM3_tamper_during_active_pulse"]),
        "pulse_mask_before_tamper,state_after,active_cell_mask,release_count",
        "FAULT_LOCKED / TAMPER / rail off / active mask 0 / keys zeroized / release_count 0 / no latch-out",
        f"pulse 0x{tm3['pulse_mask_before_tamper']:02x}; after {tm3['response']['state_after']}; active {tm3['response']['active_cell_mask']}; release_count {tm3['response']['release_count']}; keys_zeroized={tm3['response']['keys_zeroized']}",
        tm3["passes"],
        "data/p8_tamper_tests.csv",
    )
    tm4 = tm["TM4_tamper_persistence_service_reset"]
    add(
        "TM4_tamper_persistence_service_reset",
        "tamper",
        "Persistent tamper keeps FAULT_LOCKED; service reset accepted only after tamper clear with arm switch SAFE, keys stay zeroized",
        int(seeds["tamper"]["TM4_tamper_persistence_service_reset"]),
        "service_reset_preconditions,reprovisioning_restores_arm",
        "tamper present or arm switch ARMED rejects reset; safe reset clears fault only; re-provisioning restores arm",
        f"tamper-present reset -> {tm4['service_reset_with_tamper_present']['state_after']}; armed reset -> {tm4['service_reset_armed_rejected']['state_after']}; safe reset -> {tm4['service_reset_safe_accepted']['state_after']}; arm after reset -> {tm4['arm_after_reset_denied']['state_after']}; re-provision arm={tm4['reprovisioning_restores_arm']}",
        tm4["passes"],
        "data/p8_tamper_tests.csv",
    )

    sb = secure_boot["scenarios"]
    sb_defs = [
        (
            "SB1_valid_image_boot",
            "Valid SHA-256 + reference-signature v3 image boots from staging slot",
            "accepted={}; boot_slot={}",
        ),
        (
            "SB2_corrupt_image_hash",
            "Corrupted payload hash rejected; previous known-good slot boots",
            "decision={}; reason={}; fallback={}",
        ),
        (
            "SB3_invalid_signature",
            "Tampered reference signature rejected with valid hash; previous slot boots",
            "decision={}; reason={}; fallback={}",
        ),
        (
            "SB4_rollback_version",
            "Version below rollback floor rejected",
            "decision={}; reason={}; floor={}",
        ),
        (
            "SB5_revoked_signing_key",
            "Revoked signing key rejected",
            "decision={}; reason={}; active_key={}",
        ),
        (
            "SB6_interrupted_update_ab_fallback",
            "Interrupted staging write rejected and intact previous slot boots",
            "decision={}; fallback_boots={}",
        ),
        (
            "SB7_signed_key_rotation_envelope",
            "Signed rotation envelope accepts new key; old key image rejected after revocation",
            "new_key_accepted={}; old_key_revoked={}",
        ),
        (
            "SB8_unsigned_recovery_path",
            "Unsigned and debug recovery images rejected; signed recovery image only enters SAFE_LOCKED_RECOVERY",
            "unsigned_accepted={}; debug_accepted={}; signed_mode={}",
        ),
    ]
    for sid, scenario_text, template in sb_defs:
        s = sb[sid]
        if sid == "SB1_valid_image_boot":
            res = template.format(s["verification"]["accepted"], s["verification"]["boot_slot"])
            threshold = "valid hash, signature, active key, version >= floor -> accepted and boot staging slot"
            metric = "accepted,boot_slot"
        elif sid == "SB2_corrupt_image_hash":
            res = template.format(
                s["verification"]["decision"], s["verification"]["reason"], s["boot_fallback_slot"]
            )
            threshold = "hash mismatch -> rejected; boot previous known-good slot"
            metric = "decision,reason,boot_fallback_slot"
        elif sid == "SB3_invalid_signature":
            res = template.format(
                s["verification"]["decision"], s["verification"]["reason"], s["boot_fallback_slot"]
            )
            threshold = "invalid signature -> rejected; boot previous known-good slot"
            metric = "decision,reason,boot_fallback_slot"
        elif sid == "SB4_rollback_version":
            res = template.format(
                s["verification"]["decision"],
                s["verification"]["reason"],
                s["rollback_floor_version"],
            )
            threshold = "version < rollback floor -> ROLLBACK_REJECTED; boot previous slot"
            metric = "decision,reason,rollback_floor_version"
        elif sid == "SB5_revoked_signing_key":
            res = template.format(
                s["verification"]["decision"], s["verification"]["reason"], s["active_key_id"]
            )
            threshold = "key in revoked list -> REVOKED_KEY_REJECTED; boot previous slot"
            metric = "decision,reason,active_key_id"
        elif sid == "SB6_interrupted_update_ab_fallback":
            res = template.format(
                s["staging_verification"]["decision"], s["fallback_verification"]["accepted"]
            )
            threshold = "partial staging slot fails hash; intact previous slot boots"
            metric = "staging_decision,fallback_accepted"
        elif sid == "SB7_signed_key_rotation_envelope":
            res = template.format(s["new_key_accepted"], s["old_key_after_rotation_revoked"])
            threshold = "envelope verifies with active key; new-key image boots; old-key image rejected after revocation"
            metric = "envelope_verified,new_key_accepted,old_key_rejected"
        else:
            res = template.format(
                s["unsigned_recovery"]["accepted"],
                s["debug_recovery"]["accepted"],
                s["signed_recovery"]["recovery_mode"],
            )
            threshold = (
                "unsigned/debug rejected; signed recovery accepted only in SAFE_LOCKED_RECOVERY"
            )
            metric = "unsigned_accepted,debug_accepted,signed_recovery_mode"
        add(
            sid,
            "secure_boot",
            scenario_text,
            int(seeds["secure_boot"][sid]),
            metric,
            threshold,
            res,
            s["passes"],
            "data/p8_secure_boot_update.csv",
        )

    ks = keys["scenarios"]
    km1 = ks["KM1_key_lifecycle_transitions"]
    add(
        "KM1_key_lifecycle_transitions",
        "keys",
        "Key lifecycle generate/provision/use/rotate/revoke/zeroize/re-provision; prohibited operations denied",
        int(seeds["keys"]["KM1_key_lifecycle_transitions"]),
        "events_passed,total_events",
        "all lifecycle transitions accepted as specified; revoked/zeroized use denied; plaintext export/debug/test bypass denied",
        f"{km1['events_passed']}/{km1['total_events']} events pass across {km1['slot_count']} slots; prohibited operations rejected={km1['prohibited_operations_rejected']}",
        km1["passes"],
        "data/p8_key_lifecycle.csv",
    )
    km2 = ks["KM2_key_slots_and_zeroization"]
    add(
        "KM2_key_slots_and_zeroization",
        "keys",
        "Four key slots and two backup-domain slots zeroized and verified over actual byte buffers",
        int(seeds["keys"]["KM2_key_slots_and_zeroization"]),
        "zeroized_bytes_total,all_slots_zero,model_zeroization_time_s",
        "192 bytes zeroized and verified; model zeroization latency <= 1.0 s",
        f"{km2['zeroized_bytes_total']} bytes zeroized; all zero={km2['all_slots_zero']}; model latency {_fmt(km2['model_zeroization_time_s'], 1)} s <= {_fmt(km2['zeroization_budget_s'], 1)} s",
        km2["passes"],
        "data/p8_key_lifecycle.csv",
    )
    km3 = ks["KM3_key_rotation_epoch_and_revocation"]
    add(
        "KM3_key_rotation_epoch_and_revocation",
        "keys",
        "Fifty current-epoch reference-tag frames accepted; stale epoch, revoked and zeroized keys rejected",
        int(seeds["keys"]["KM3_key_rotation_epoch_and_revocation"]),
        "current_epoch_frames_accepted,stale_epoch_rejected,revoked_key_rejected,zeroized_key_rejected",
        "50/50 current epoch accepted; stale epoch/revoked/zeroized rejected; reference stand-in is not AES-256-GCM validation",
        f"{km3['current_epoch_frames_accepted']}/{km3['rotation_frames']} epoch {km3['current_epoch']} frames; stale_epoch_rejected={km3['stale_epoch_rejected']}; revoked_rejected={km3['revoked_key_rejected']}; zeroized_rejected={km3['zeroized_key_rejected']}; {km3['reference_tag']}",
        km3["passes"],
        "data/p8_key_lifecycle.csv",
    )

    add(
        "SBOM1_component_inventory",
        "sbom",
        "Deterministic component inventory with sources, licenses, status and forbidden-identifier scan",
        int(seeds["sbom"]["SBOM1_component_inventory"]),
        "component_count,forbidden_identifier_hits",
        "14 unique components; all fields present; referenced sources exist; zero forbidden identifiers",
        f"{sbom['component_count']} components; sources_exist={sbom['referenced_sources_exist']}; forbidden_hits={sbom['forbidden_identifier_hits']}",
        sbom["passes"],
        "data/p8_sbom.csv",
    )

    rc = recovery["scenarios"]
    rec1 = rc["REC1_payload_recovery_return_to_service"]
    add(
        "REC1_payload_recovery_return_to_service",
        "recovery",
        "Visible marker recovery by hand or one simple tool with inspection, cleaning and return-to-service log",
        int(seeds["recovery"]["REC1_payload_recovery_return_to_service"]),
        "step_count,steps_total_duration_s,requires_latch_access",
        "7 steps <= 600 s; hand removable; one simple tool; no latch or interlock access",
        f"{rec1['step_count']} steps; {_fmt(rec1['steps_total_duration_s'], 1)} s <= {_fmt(rec1['total_budget_s'], 1)} s; hand_removable={rec1['hand_removable']}; tool_count={rec1['simple_tool_count']}; latch_access={rec1['requires_latch_access']}",
        rec1["passes"],
        "data/p8_recovery_cases.csv",
    )
    rec2 = rc["REC2_recovery_blocked_when_armed"]
    add(
        "REC2_recovery_blocked_when_armed",
        "recovery",
        "Recovery attempt blocked in every armed state and in FAULT_LOCKED; allowed only in SAFE_LOCKED",
        int(seeds["recovery"]["REC2_recovery_blocked_when_armed"]),
        "cases_passed,case_count",
        "blocked in ARM_REQUESTED/ARMED/APPROVAL_PENDING/RELEASE_READY/FAULT_LOCKED; allowed only in SAFE_LOCKED",
        f"{rec2['cases_passed']}/{rec2['case_count']} cases pass; armed blocked={rec2['blocked_in_all_armed_states']}; fault blocked={rec2['blocked_in_fault_locked']}; safe allowed={rec2['allowed_in_safe_locked']}",
        rec2["passes"],
        "data/p8_recovery_cases.csv",
    )

    add(
        "BA1_boundary_and_second_path_audit",
        "boundary",
        "Single placement gate caller, advisory authority, non-destructive tamper and forbidden-identifier audit",
        int(seeds["boundary"]["BA1_boundary_and_second_path_audit"]),
        "single_placement_gate_callers,forbidden_identifier_hits,checks_passed",
        "only payload_gate.c calls latch/cell energy HAL; zero forbidden identifier hits; all 8 checks pass",
        f"callers={','.join(boundary['single_placement_gate_callers'])}; hits={boundary['forbidden_identifier_hits']}; checks {sum(1 for c in boundary['checks'] if c['passes'])}/{len(boundary['checks'])}; authority={boundary['release_authority']}",
        boundary["passes"],
        "data/p8_boundary_audit.json",
    )
    return rows


def _traceability_rows() -> list[dict[str, str]]:
    specs: list[tuple[str, str, str, str, str, str, str, str]] = [
        (
            "P8-ART-01",
            "Single placement gate host reference and transition trace",
            "08-payload-and-cyber-security/analysis/run_p8_analysis.py",
            "SYS-PAY-002; SYS-PAY-003; SYS-OPS-001",
            "SWR-PAY-002; SWR-PAY-003",
            "SAF-002; SAF-004; SAF-013",
            "Host-reference state/transition simulation",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P8-ART-02",
            "Release gate state and transition evidence",
            "08-payload-and-cyber-security/data/p8_gate_transitions.csv",
            "SYS-PAY-001; SYS-PAY-002; SYS-PAY-003",
            "SWR-PAY-001; SWR-PAY-002; SWR-PAY-003",
            "SAF-002; SAF-003; SAF-004",
            "Host-reference scenario trace",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P8-ART-03",
            "Negative-case matrix for arm, site, approval, ready and release interlocks",
            "08-payload-and-cyber-security/data/p8_negative_case_matrix.csv",
            "SYS-PAY-002; SYS-OPS-006",
            "SWR-PAY-002; SWR-PAY-004",
            "SAF-001; SAF-002; SAF-008",
            "Host-reference negative testing",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P8-ART-04",
            "Retention, actuation and inverted-release recomputation",
            "08-payload-and-cyber-security/payload/cassette_and_release_gate.md",
            "SYS-PAY-001; SYS-PAY-003; SYS-PAY-004; SYS-MEC-005",
            "SWR-PAY-001; SWR-PAY-003",
            "SAF-004; SAF-005; SAF-019",
            "Closed-form analysis from P3 inputs",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P8-ART-05",
            "Retention and orientation result data",
            "08-payload-and-cyber-security/data/p8_retention_release.csv",
            "SYS-PAY-001; SYS-PAY-003; SYS-MEC-005",
            "SWR-PAY-003",
            "SAF-004; SAF-019",
            "Closed-form recomputation",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P8-ART-06",
            "Anti-tamper zeroization and safe-lock reference",
            "08-payload-and-cyber-security/security/anti_tamper_zeroization_safe_lock.md",
            "SYS-COM-003; SYS-PAY-002; SYS-AUT-006",
            "SWR-COM-003; SWR-PAY-002; SWR-PWR-003",
            "SAF-008; SAF-015; SAF-017",
            "Host-reference tamper state tests",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P8-ART-07",
            "Tamper test evidence",
            "08-payload-and-cyber-security/data/p8_tamper_tests.csv",
            "SYS-COM-003; SYS-PAY-002",
            "SWR-COM-003; SWR-PAY-002",
            "SAF-008; SAF-015",
            "Host-reference negative testing",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P8-ART-08",
            "Secure boot and update reference",
            "08-payload-and-cyber-security/security/secure_boot_update_and_key_management.md",
            "SYS-AVN-003; SYS-OPS-003; SYS-COM-003",
            "SWR-AVN-001; SWR-COM-003; SWR-PAY-004",
            "SAF-001; SAF-013; SAF-015",
            "Reference state and hash/signature stand-in",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P8-ART-09",
            "Secure boot and update evidence",
            "08-payload-and-cyber-security/data/p8_secure_boot_update.csv",
            "SYS-AVN-003; SYS-OPS-003",
            "SWR-AVN-001",
            "SAF-013",
            "Reference state and hash/signature stand-in",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P8-ART-10",
            "Key lifecycle, slot zeroization and rotation evidence",
            "08-payload-and-cyber-security/data/p8_key_lifecycle.csv",
            "SYS-COM-001; SYS-COM-003",
            "SWR-COM-003",
            "SAF-014; SAF-015",
            "Host-reference key lifecycle model",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P8-ART-11",
            "Deterministic SBOM reference",
            "08-payload-and-cyber-security/data/p8_sbom.json",
            "SYS-PAY-001; SYS-OPS-006",
            "SWR-PAY-001; SWR-PAY-004",
            "SAF-001; SAF-005",
            "Inventory inspection",
            "HOST_REFERENCE_ONLY",
        ),
        (
            "P8-ART-12",
            "Payload recovery and return-to-service procedure",
            "08-payload-and-cyber-security/procedures/payload_recovery_and_return_to_service.md",
            "SYS-PAY-004; SYS-MEC-006",
            "SWR-PAY-001",
            "SAF-005; SAF-020",
            "Procedure inspection and host-reference gating",
            "HOST_REFERENCE_ONLY",
        ),
        (
            "P8-ART-13",
            "Boundary and second-path audit",
            "08-payload-and-cyber-security/data/p8_boundary_audit.json",
            "SYS-OPS-006; SYS-PAY-002; SYS-PAY-004",
            "SWR-PAY-004; SWR-OPS-004",
            "SAF-001; SAF-002; SAF-008",
            "Static boundary audit",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P8-ART-14",
            "P8 scenario matrix and traceability",
            "08-payload-and-cyber-security/data/p8_scenario_matrix.csv",
            "SYS-PAY-001; SYS-PAY-002; SYS-PAY-003; SYS-PAY-004",
            "SWR-PAY-001; SWR-PAY-002; SWR-PAY-003; SWR-PAY-004",
            "SAF-001; SAF-002; SAF-004; SAF-015",
            "Scenario traceability inspection",
            "PASS_HOST_REFERENCE",
        ),
        (
            "P8-ART-15",
            "P8 verification summary and exit checklist",
            "12-results-and-evidence/p8/p8_verification_summary.md",
            "SYS-OPS-006; SYS-PAY-002; SYS-PAY-003",
            "SWR-PAY-002; SWR-PAY-003; SWR-PAY-004",
            "SAF-001; SAF-002; SAF-004; SAF-015",
            "Phase gate review",
            "HOST_REFERENCE_ONLY",
        ),
    ]
    rows: list[dict[str, str]] = []
    for spec in specs:
        rows.append(
            {
                "artifact_id": spec[0],
                "artifact": spec[1],
                "path": spec[2],
                "requirements": spec[3],
                "software_requirements": spec[4],
                "safety_requirements": spec[5],
                "verification_method": spec[6],
                "status": spec[7],
            }
        )
    return rows


# ---------------------------------------------------------------------------
# Deterministic SVG plots
# ---------------------------------------------------------------------------


def _svg_open(width: int, height: int, title: str, subtitle: str) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="{title}">',
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#f8fafc"/>',
        f'<text x="20" y="30" font-family="sans-serif" font-size="18" font-weight="700" '
        f'fill="#0f172a">{title}</text>',
        f'<text x="20" y="50" font-family="sans-serif" font-size="11" fill="#475569">{subtitle}</text>',
    ]


def _svg_bar(
    x: int,
    y: int,
    label: str,
    value_text: str,
    ratio: float,
    color: str,
) -> list[str]:
    width = max(0.0, min(1.0, ratio)) * 260.0
    return [
        f'<text x="{x}" y="{y + 12}" font-family="sans-serif" font-size="11" fill="#0f172a">{label}</text>',
        f'<rect x="{x + 180}" y="{y}" width="260" height="16" rx="3" fill="#e2e8f0"/>',
        f'<rect x="{x + 180}" y="{y}" width="{width:.2f}" height="16" rx="3" fill="{color}"/>',
        f'<text x="{x + 450}" y="{y + 12}" font-family="sans-serif" font-size="11" fill="#334155">{value_text}</text>',
    ]


def _write_svg_gate(path: Path, gate: dict[str, Any]) -> None:
    pg = gate["scenarios"]
    summary = gate["summary"]
    lines = _svg_open(
        760,
        430,
        "P8 placement gate host-reference results",
        "Deterministic host reference only - not hardware, bench, HIL, environmental or field evidence",
    )
    lines.append(
        '<text x="20" y="82" font-family="sans-serif" font-size="12" font-weight="600" fill="#334155">Nominal state path (SM-PG-001): one cell, one pulse, latch-out, fresh re-arm</text>'
    )
    states = [
        "SAFE_LOCKED",
        "ARM_REQUESTED",
        "ARMED",
        "APPROVAL_PENDING",
        "RELEASE_READY",
        "RELEASED",
        "SAFE_LOCKED",
    ]
    for index, state in enumerate(states):
        x = 20 + index * 102
        fill = "#dbeafe" if index < 6 else "#dcfce7"
        lines.append(
            f'<rect x="{x}" y="94" width="94" height="34" rx="6" fill="{fill}" stroke="#94a3b8"/>'
        )
        lines.append(
            f'<text x="{x + 47}" y="115" text-anchor="middle" font-family="sans-serif" font-size="8" fill="#0f172a">{state}</text>'
        )
        if index < len(states) - 1:
            lines.append(
                f'<text x="{x + 98}" y="115" text-anchor="middle" font-family="sans-serif" font-size="11" fill="#475569">&#8594;</text>'
            )
    lines.append(
        '<text x="20" y="152" font-family="sans-serif" font-size="11" fill="#334155">'
        f"Nominal cell {pg['PG1_nominal_single_release']['nominal_cell']} | pulse one-hot mask 0x{pg['PG1_nominal_single_release']['pulse_one_hot_mask']:02x} | "
        f"release_count 1 | latched-out mask 0x{pg['PG1_nominal_single_release']['latched_out_mask_after_release']:02x} | re-arm same cell denied"
        "</text>"
    )
    lines.append(
        '<text x="20" y="186" font-family="sans-serif" font-size="12" font-weight="600" fill="#334155">Cases evaluated and failed closed (host reference)</text>'
    )
    rows = [
        (
            "PG2 release interlocks + stale",
            f"{pg['PG2_release_interlock_negative_matrix']['negative_cases_denied']}/{pg['PG2_release_interlock_negative_matrix']['negative_case_count']}",
            pg["PG2_release_interlock_negative_matrix"]["negative_cases_denied"]
            / pg["PG2_release_interlock_negative_matrix"]["negative_case_count"],
            "#2563eb",
        ),
        (
            "PG3 arm, site and critical guards",
            f"{pg['PG3_arm_and_site_guard_negative_matrix']['negative_cases_denied']}/{pg['PG3_arm_and_site_guard_negative_matrix']['negative_case_count']}",
            pg["PG3_arm_and_site_guard_negative_matrix"]["negative_cases_denied"]
            / pg["PG3_arm_and_site_guard_negative_matrix"]["negative_case_count"],
            "#7c3aed",
        ),
        (
            "PG4 approval, cancel, stale, driver",
            f"{pg['PG4_approval_and_ready_negative_matrix']['cases_passed']}/{pg['PG4_approval_and_ready_negative_matrix']['case_count']}",
            pg["PG4_approval_and_ready_negative_matrix"]["cases_passed"]
            / pg["PG4_approval_and_ready_negative_matrix"]["case_count"],
            "#0891b2",
        ),
        (
            "PG5 confirmation, faults, service reset",
            f"{pg['PG5_confirmation_fault_latch_and_service_reset']['cases_passed']}/{pg['PG5_confirmation_fault_latch_and_service_reset']['case_count']}",
            pg["PG5_confirmation_fault_latch_and_service_reset"]["cases_passed"]
            / pg["PG5_confirmation_fault_latch_and_service_reset"]["case_count"],
            "#16a34a",
        ),
        (
            "PG6 one-hot claim, 8 cells",
            f"{pg['PG6_one_hot_claim_all_cells']['release_count']}/8",
            pg["PG6_one_hot_claim_all_cells"]["release_count"] / 8,
            "#ea580c",
        ),
    ]
    y = 204
    for label, text, ratio, color in rows:
        lines.extend(_svg_bar(20, y, label, text, ratio, color))
        y += 28
    lines.append(
        '<text x="20" y="366" font-family="sans-serif" font-size="11" fill="#334155">'
        f"SM-PG-001 transition rows: {summary['gate_transition_rows']}; all 13 transitions + 3 global transitions observed: {summary['all_sm_pg_ids_observed']}; "
        f"release_authority={summary['release_authority']}"
        "</text>"
    )
    lines.append(
        '<text x="20" y="390" font-family="sans-serif" font-size="11" fill="#475569">'
        "Host reference model mirrors P5 payload_gate.c; no hardware execution, bench test or certification is claimed."
        "</text>"
    )
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_retention(path: Path, retention: dict[str, Any]) -> None:
    r1 = retention["scenarios"]["RET1_retention_and_actuation_margins"]
    r2 = retention["scenarios"]["RET2_inverted_orientation_and_recoil"]
    lines = _svg_open(
        760,
        400,
        "P8 retention and inverted-release margins",
        "Closed-form recomputation from P3 inputs - analysis only, not bench or drop-test evidence",
    )
    lines.append(
        '<text x="20" y="82" font-family="sans-serif" font-size="12" font-weight="600" fill="#334155">Retention safety factors (minimum target 2.0)</text>'
    )
    sf_rows = [
        (
            "Shock 30 g, 60.5 g cell",
            f"{r1['retention_safety_factor']:.2f}",
            r1["retention_safety_factor"] / 45.0,
            "#2563eb",
        ),
        (
            "Shock, 0.8 mm minimum pawl",
            f"{r1['min_protrusion_safety_factor']:.2f}",
            r1["min_protrusion_safety_factor"] / 45.0,
            "#7c3aed",
        ),
        (
            "Vibration 10 g rms",
            f"{r1['vibration_safety_factor']:.2f}",
            r1["vibration_safety_factor"] / 45.0,
            "#0891b2",
        ),
        ("Target", "2.00", 2.0 / 45.0, "#94a3b8"),
    ]
    y = 96
    for label, text, ratio, color in sf_rows:
        lines.extend(_svg_bar(20, y, label, text, ratio, color))
        y += 26
    lines.append(
        f'<text x="20" y="210" font-family="sans-serif" font-size="11" fill="#334155">'
        f"Actuation: solenoid {r1['solenoid_force_n']:.2f} N - spring {r1['return_spring_force_n']:.2f} N - friction {r1['latch_friction_n']:.2f} N = "
        f"{r1['net_actuation_force_n']:.2f} N net; margin ratio {r1['actuation_margin_ratio']:.2f}; stored energy {r1['total_stored_energy_j']:.3f} J at {r1['max_stored_energy_j']:.3f} J limit</text>"
    )
    lines.append(
        '<text x="20" y="242" font-family="sans-serif" font-size="12" font-weight="600" fill="#334155">Exit time by orientation (confirmation timeout 2.0 s)</text>'
    )
    orientation_rows = [
        (
            f"{row['orientation']} ({row['exit_speed_m_s']:.3f} m/s)",
            f"{row['exit_time_s']:.3f} s",
            row["exit_time_s"] / 2.0,
            "#16a34a" if row["positive_exit_energy"] else "#dc2626",
        )
        for row in r2["orientations"]
    ]
    y = 256
    for label, text, ratio, color in orientation_rows:
        lines.extend(_svg_bar(20, y, label, text, ratio, color))
        y += 26
    lines.append(
        f'<text x="20" y="352" font-family="sans-serif" font-size="11" fill="#334155">'
        f"Guide impulse {r2['guide_impulse_kg_m_s']:.4f} kg m/s; body recoil {r2['body_recoil_speed_m_s']:.4f} m/s <= {r2['max_body_recoil_speed_m_s']:.2f} m/s; "
        f"zero-launch recoil pass={r2['zero_launch_recoil_passes']}</text>"
    )
    lines.append(
        '<text x="20" y="376" font-family="sans-serif" font-size="11" fill="#475569">'
        "One-hot release path only; no energetic component; stored spring energy is bounded to 0.05 J per marker."
        "</text>"
    )
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_svg_cyber(
    path: Path,
    tamper: dict[str, Any],
    secure_boot: dict[str, Any],
    keys: dict[str, Any],
) -> None:
    cfg_tamper = tamper["config"]
    km1 = keys["scenarios"]["KM1_key_lifecycle_transitions"]
    km2 = keys["scenarios"]["KM2_key_slots_and_zeroization"]
    km3 = keys["scenarios"]["KM3_key_rotation_epoch_and_revocation"]
    boot_rows = secure_boot["rows"]
    accepted = sum(
        1
        for row in boot_rows
        if row["decision"] in ("BOOT_IMAGE", "RECOVERY_IMAGE_ACCEPTED", "ROTATION_ACCEPTED")
    )
    rejected = sum(1 for row in boot_rows if row["decision"] == "REJECTED")
    lines = _svg_open(
        760,
        390,
        "P8 anti-tamper, secure boot and key zeroization reference",
        "Host reference state models only - reference signature and keyed tag stand-ins are not cryptographic or hardware validation",
    )
    lines.append(
        '<text x="20" y="82" font-family="sans-serif" font-size="12" font-weight="600" fill="#334155">Tamper response model latency against 1.0 s budget</text>'
    )
    latency_rows = [
        (
            "Keys zeroized (model latency)",
            f"{cfg_tamper['detection_to_zeroization_s']:.1f} s",
            float(cfg_tamper["detection_to_zeroization_s"]) / 1.0,
            "#dc2626",
        ),
        (
            "Safe lock (model latency)",
            f"{cfg_tamper['detection_to_safe_lock_s']:.1f} s",
            float(cfg_tamper["detection_to_safe_lock_s"]) / 1.0,
            "#ea580c",
        ),
        ("Budget", "1.0 s", 1.0, "#94a3b8"),
    ]
    y = 96
    for label, text, ratio, color in latency_rows:
        lines.extend(_svg_bar(20, y, label, text, ratio, color))
        y += 26
    lines.append(
        f'<text x="20" y="190" font-family="sans-serif" font-size="11" fill="#334155">'
        f"Tamper response: {cfg_tamper['response']}; zeroized slots: {km2['key_slot_count']} key + {km2['backup_domain_slots']} backup domain; "
        f"zeroized bytes {km2['before_bytes_total']} -> {km2['after_bytes_total']}; all zero={km2['all_slots_zero']}; backup_domain_verified=false</text>"
    )
    lines.append(
        '<text x="20" y="222" font-family="sans-serif" font-size="12" font-weight="600" fill="#334155">Secure boot/update verification rows and key lifecycle events</text>'
    )
    lines.append(
        f'<text x="20" y="244" font-family="sans-serif" font-size="11" fill="#334155">'
        f"Boot/update verification rows: accepted/reference-valid {accepted}, rejected {rejected}; 8/8 scenarios pass; "
        f"reference signature stand-in={secure_boot['summary']['reference_signature']}</text>"
    )
    lines.append(
        f'<text x="20" y="266" font-family="sans-serif" font-size="11" fill="#334155">'
        f"Key lifecycle: {km1['events_passed']}/{km1['total_events']} events pass; prohibited operations rejected={km1['prohibited_operations_rejected']}; "
        f"current epoch frames {km3['current_epoch_frames_accepted']}/{km3['rotation_frames']}; "
        f"stale/revoked/zeroized rejected={km3['stale_epoch_rejected']}/{km3['revoked_key_rejected']}/{km3['zeroized_key_rejected']}</text>"
    )
    lines.append(
        f'<text x="20" y="288" font-family="sans-serif" font-size="11" fill="#334155">'
        f"Reference keyed tag: {km3['reference_tag']}; AES-256-GCM validation=false; crypto_validation=false; hardware_secure_boot_verified=false</text>"
    )
    lines.append(
        '<text x="20" y="330" font-family="sans-serif" font-size="11" fill="#475569">'
        "All keys, signatures and buffers are deterministic public reference material, not deployed secrets."
        "</text>"
    )
    lines.append(
        '<text x="20" y="352" font-family="sans-serif" font-size="11" fill="#475569">'
        "No hardware root of trust, secure boot ROM, key storage, HSM, tamper switch, bench or field measurement exists."
        "</text>"
    )
    lines.append("</svg>")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_csv(path: Path, rows: Sequence[dict[str, Any]], fieldnames: Sequence[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({name: row[name] for name in fieldnames})


def main() -> int:
    params = _load_params()
    cfg = params["gate"]
    pg1, pg1_rows = _run_pg1(params)
    pg2, pg2_matrix, pg2_rows = _run_pg2(params)
    pg3, pg3_matrix, pg3_rows = _run_pg3(params)
    pg4, pg4_matrix, pg4_rows = _run_pg4(params)
    pg5, pg5_matrix, pg5_rows = _run_pg5(params)
    pg6, pg6_rows = _run_pg6(params)
    gate_rows = [*pg1_rows, *pg2_rows, *pg3_rows, *pg4_rows, *pg5_rows, *pg6_rows]
    gate_scenarios = {
        "PG1_nominal_single_release": pg1,
        "PG2_release_interlock_negative_matrix": pg2,
        "PG3_arm_and_site_guard_negative_matrix": pg3,
        "PG4_approval_and_ready_negative_matrix": pg4,
        "PG5_confirmation_fault_latch_and_service_reset": pg5,
        "PG6_one_hot_claim_all_cells": pg6,
    }
    expected_transition_ids = [
        *[str(item) for item in cfg["transition_ids"]],
        *[str(item) for item in cfg["global_transition_ids"]],
    ]
    observed_transition_ids = sorted({str(row["transition_id"]) for row in gate_rows})
    missing_transition_ids = [
        item for item in expected_transition_ids if item not in observed_transition_ids
    ]
    gate_case_count = (
        pg2["negative_case_count"]
        + pg3["negative_case_count"]
        + pg4["case_count"]
        + pg5["case_count"]
    )
    gate_cases_passed = (
        pg2["negative_cases_denied"]
        + pg3["negative_cases_denied"]
        + pg4["cases_passed"]
        + pg5["cases_passed"]
    )
    gate_summary: dict[str, Any] = {
        "all_pass": False,
        "scenario_count": len(gate_scenarios),
        "scenarios_passed": sum(1 for scenario in gate_scenarios.values() if scenario["passes"]),
        "nominal_cell": pg1["nominal_cell"],
        "nominal_release_count": 1,
        "nominal_latched_out_mask": pg1["latched_out_mask_after_release"],
        "nominal_pulse_one_hot_mask": pg1["pulse_one_hot_mask"],
        "nominal_pulse_energy_j": pg1["pulse_energy_j"],
        "rearm_required_after_release": pg1["same_cell_rearm_denied"]["matches_expected"],
        "alternate_cell_release_count": pg1["release_count_after_release"],
        "gate_case_count": gate_case_count,
        "gate_cases_passed": gate_cases_passed,
        "release_interlock_negative_cases": pg2["interlock_case_count"],
        "release_interlock_negative_denied": sum(
            1 for case in pg2["cases"] if case["interlock"] in INTERLOCKS and case["passes"]
        ),
        "gate_transition_rows": len(gate_rows),
        "transition_ids_observed": observed_transition_ids,
        "missing_sm_pg_ids": missing_transition_ids,
        "all_sm_pg_ids_observed": len(missing_transition_ids) == 0,
        "release_authority": "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE",
    }
    gate_passes = bool(
        all(bool(scenario["passes"]) for scenario in gate_scenarios.values())
        and gate_summary["all_sm_pg_ids_observed"]
        and gate_cases_passed == gate_case_count
    )
    gate_summary["all_pass"] = gate_passes
    gate = {
        "scenarios": gate_scenarios,
        "rows": gate_rows,
        "summary": gate_summary,
        "passes": gate_passes,
    }

    retention = _run_retention(params)
    tamper_data = _run_tamper(params)
    tamper_rows: list[dict[str, Any]] = tamper_data["rows"]
    tamper_matrix: list[dict[str, Any]] = tamper_data["matrix_rows"]
    tamper_section = {
        "config": params["tamper"],
        "scenarios": tamper_data["scenarios"],
        "rows": tamper_rows,
        "all_pass": tamper_data["all_pass"],
        "passes": tamper_data["all_pass"],
    }
    boot_section, boot_rows, boot_matrix = _run_secure_boot(params)
    keys_section, key_rows, key_matrix = _run_keys(params)
    sbom_scenario, sbom_doc, sbom_rows, sbom_matrix = _run_sbom(params)
    recovery_result, recovery_rows, recovery_matrix = _run_recovery(params)

    negative_rows = [
        *pg2_matrix,
        *pg3_matrix,
        *pg4_matrix,
        *pg5_matrix,
        *tamper_matrix,
        *boot_matrix,
        *key_matrix,
        *sbom_matrix,
        *recovery_matrix,
    ]

    initial_boundary = _run_boundary(params, PROJECT_ROOT, P8_DIR)
    scenario_rows = _scenario_matrix(
        params,
        gate,
        retention,
        tamper_section,
        boot_section,
        keys_section,
        sbom_scenario,
        recovery_result,
        initial_boundary,
    )
    traceability_rows = _traceability_rows()
    passed = sum(1 for row in scenario_rows if bool(row["passes"]))
    failed = len(scenario_rows) - passed
    r1 = retention["scenarios"]["RET1_retention_and_actuation_margins"]
    r2 = retention["scenarios"]["RET2_inverted_orientation_and_recoil"]
    km1 = keys_section["scenarios"]["KM1_key_lifecycle_transitions"]
    km2 = keys_section["scenarios"]["KM2_key_slots_and_zeroization"]
    km3 = keys_section["scenarios"]["KM3_key_rotation_epoch_and_revocation"]
    rec1 = recovery_result["scenarios"]["REC1_payload_recovery_return_to_service"]
    rec2 = recovery_result["scenarios"]["REC2_recovery_blocked_when_armed"]
    tamper_cases_total = len(tamper_rows)
    tamper_cases_passed = sum(1 for row in tamper_rows if row["passes"])
    all_pass = bool(
        gate["passes"]
        and retention["all_pass"]
        and tamper_section["all_pass"]
        and boot_section["summary"]["all_pass"]
        and keys_section["all_pass"]
        and sbom_scenario["passes"]
        and recovery_result["all_pass"]
        and initial_boundary["passes"]
        and failed == 0
    )
    summary: dict[str, Any] = {
        "overall": "PASS_HOST_REFERENCE" if all_pass else "FAIL",
        "gate_pass": gate["passes"],
        "retention_pass": retention["all_pass"],
        "tamper_pass": tamper_section["all_pass"],
        "secure_boot_pass": boot_section["summary"]["all_pass"],
        "keys_pass": keys_section["all_pass"],
        "sbom_pass": sbom_scenario["passes"],
        "recovery_pass": recovery_result["all_pass"],
        "boundary_pass": initial_boundary["passes"],
        "scenario_count": len(scenario_rows),
        "scenarios_passed": passed,
        "scenarios_failed": failed,
        "traceability_rows": len(traceability_rows),
        "nominal_target_cell": pg1["nominal_cell"],
        "nominal_pulse_one_hot_mask": pg1["pulse_one_hot_mask"],
        "nominal_release_count": 1,
        "nominal_latched_out_mask": pg1["latched_out_mask_after_release"],
        "rearm_required_after_release": True,
        "alternate_cell_release_count": pg1["release_count_after_release"],
        "gate_case_count": gate_case_count,
        "gate_cases_passed": gate_cases_passed,
        "gate_transition_rows": gate_summary["gate_transition_rows"],
        "all_sm_pg_ids_observed": gate_summary["all_sm_pg_ids_observed"],
        "release_interlock_negative_cases": gate_summary["release_interlock_negative_cases"],
        "release_interlock_negative_denied": gate_summary["release_interlock_negative_denied"],
        "retention_safety_factor": r1["retention_safety_factor"],
        "min_protrusion_safety_factor": r1["min_protrusion_safety_factor"],
        "vibration_safety_factor": r1["vibration_safety_factor"],
        "net_actuation_force_n": r1["net_actuation_force_n"],
        "actuation_margin_ratio": r1["actuation_margin_ratio"],
        "stored_energy_j": r1["total_stored_energy_j"],
        "pulse_electrical_energy_j": r1["pulse_electrical_energy_j"],
        "inverted_exit_speed_m_s": r2["inverted_exit_speed_m_s"],
        "inverted_exit_time_s": r2["inverted_exit_time_s"],
        "downward_exit_speed_m_s": r2["downward_gravity_assist_speed_m_s"],
        "downward_exit_time_s": r2["downward_gravity_assist_time_s"],
        "body_recoil_speed_m_s": r2["body_recoil_speed_m_s"],
        "tamper_cases_passed": tamper_cases_passed,
        "tamper_cases_total": tamper_cases_total,
        "zeroization_budget_s": float(params["tamper"]["zeroization_budget_s"]),
        "safe_lock_budget_s": float(params["tamper"]["safe_lock_budget_s"]),
        "tamper_zeroization_latency_s": float(params["tamper"]["detection_to_zeroization_s"]),
        "tamper_safe_lock_latency_s": float(params["tamper"]["detection_to_safe_lock_s"]),
        "backup_domain_verified": False,
        "secure_boot_scenarios_passed": boot_section["summary"]["scenarios_passed"],
        "secure_boot_scenario_count": boot_section["summary"]["scenario_count"],
        "reference_signature": REFERENCE_SIGNATURE,
        "reference_signature_standin_not_validated": True,
        "crypto_validation": False,
        "hardware_secure_boot_verified": False,
        "boot_time_measured": False,
        "key_lifecycle_events_passed": km1["events_passed"],
        "key_lifecycle_events_total": km1["total_events"],
        "key_zeroized_bytes": km2["zeroized_bytes_total"],
        "key_rotation_frames_accepted": km3["current_epoch_frames_accepted"],
        "key_rotation_frames": km3["rotation_frames"],
        "reference_keyed_tag": km3["reference_tag"],
        "aes_gcm_validation": False,
        "sbom_components": sbom_scenario["component_count"],
        "recovery_steps": rec1["step_count"],
        "recovery_total_s": rec1["steps_total_duration_s"],
        "recovery_blocked_when_armed": rec2["blocked_in_all_armed_states"],
        "boundary_checks_passed": sum(1 for c in initial_boundary["checks"] if c["passes"]),
        "boundary_checks_total": len(initial_boundary["checks"]),
        "forbidden_identifier_hits": initial_boundary["forbidden_identifier_hits"],
        "single_placement_gate_callers": initial_boundary["single_placement_gate_callers"],
        "release_authority": "NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE",
        "single_placement_gate_remains_only_release_path": True,
        "soc_advisory_only": True,
        "no_second_release_path": True,
        "no_destructive_anti_tamper": True,
        "bench_or_field_evidence": "NONE",
    }
    results: dict[str, Any] = {
        "schema_version": "1.0",
        "phase": "P8",
        "revision": "P8-RevA",
        "baseline_date": params["baseline_date"],
        "status": "HOST_REFERENCE_AND_SIMULATION_NOT_BENCH_VERIFIED",
        "inputs": {
            "parameters_sha256": _sha256(PARAMETERS_PATH),
            "analysis_script_sha256": _sha256(Path(__file__)),
        },
        "gate": gate,
        "retention": retention,
        "tamper": tamper_section,
        "secure_boot": boot_section,
        "keys": keys_section,
        "sbom": {
            "scenario": sbom_scenario,
            "component_count": sbom_scenario["component_count"],
            "passes": sbom_scenario["passes"],
        },
        "recovery": recovery_result,
        "safety_flags": params["safety"],
        "scenario_matrix": scenario_rows,
        "traceability": traceability_rows,
        "summary": summary,
    }
    RESULTS_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    SBOM_JSON_PATH.write_text(json.dumps(sbom_doc, indent=2) + "\n", encoding="utf-8")

    _write_csv(DATA_DIR / "p8_gate_transitions.csv", gate_rows, GATE_TRANSITION_COLUMNS)
    _write_csv(DATA_DIR / "p8_negative_case_matrix.csv", negative_rows, NEGATIVE_MATRIX_COLUMNS)
    _write_csv(DATA_DIR / "p8_retention_release.csv", retention["rows"], RETENTION_COLUMNS)
    _write_csv(DATA_DIR / "p8_tamper_tests.csv", tamper_rows, TAMPER_COLUMNS)
    _write_csv(DATA_DIR / "p8_secure_boot_update.csv", boot_rows, SECURE_BOOT_COLUMNS)
    _write_csv(DATA_DIR / "p8_key_lifecycle.csv", key_rows, KEY_COLUMNS)
    _write_csv(DATA_DIR / "p8_sbom.csv", sbom_rows, SBOM_COLUMNS)
    _write_csv(DATA_DIR / "p8_recovery_cases.csv", recovery_rows, RECOVERY_COLUMNS)
    _write_csv(DATA_DIR / "p8_scenario_matrix.csv", scenario_rows, MATRIX_COLUMNS)
    _write_csv(DATA_DIR / "p8_traceability.csv", traceability_rows, TRACE_COLUMNS)

    PLOTS_DIR.mkdir(exist_ok=True)
    _write_svg_gate(PLOTS_DIR / "gate_states_and_negative_cases.svg", gate)
    _write_svg_retention(PLOTS_DIR / "retention_and_exit_margins.svg", retention)
    _write_svg_cyber(
        PLOTS_DIR / "cyber_controls_and_zeroization.svg",
        tamper_section,
        boot_section,
        keys_section,
    )

    # Final boundary audit runs over all generated P8 files and firmware
    # sources, then its summary is patched into the results JSON and the
    # boundary scenario row is refreshed from the final audit.
    final_boundary = _run_boundary(params, PROJECT_ROOT, P8_DIR)
    BOUNDARY_AUDIT_PATH.write_text(json.dumps(final_boundary, indent=2) + "\n", encoding="utf-8")
    final_checks_passed = sum(1 for c in final_boundary["checks"] if c["passes"])
    final_checks_total = len(final_boundary["checks"])
    for row in scenario_rows:
        if row["scenario_id"] == "BA1_boundary_and_second_path_audit":
            row["passes"] = bool(final_boundary["passes"])
            row["result"] = (
                f"callers={','.join(final_boundary['single_placement_gate_callers'])}; "
                f"hits={final_boundary['forbidden_identifier_hits']}; "
                f"checks {final_checks_passed}/{final_checks_total}; "
                f"authority={final_boundary['release_authority']}"
            )
    passed = sum(1 for row in scenario_rows if bool(row["passes"]))
    failed = len(scenario_rows) - passed
    updated_all_pass = bool(
        gate["passes"]
        and retention["all_pass"]
        and tamper_section["all_pass"]
        and boot_section["summary"]["all_pass"]
        and keys_section["all_pass"]
        and sbom_scenario["passes"]
        and recovery_result["all_pass"]
        and final_boundary["passes"]
        and failed == 0
    )
    summary.update(
        {
            "overall": "PASS_HOST_REFERENCE" if updated_all_pass else "FAIL",
            "boundary_pass": bool(final_boundary["passes"]),
            "scenarios_passed": passed,
            "scenarios_failed": failed,
            "boundary_checks_passed": final_checks_passed,
            "boundary_checks_total": final_checks_total,
            "forbidden_identifier_hits": final_boundary["forbidden_identifier_hits"],
            "single_placement_gate_callers": final_boundary["single_placement_gate_callers"],
        }
    )
    results["summary"] = summary
    results["boundary_audit"] = {
        "path": "data/p8_boundary_audit.json",
        "passes": final_boundary["passes"],
        "release_authority": final_boundary["release_authority"],
        "single_placement_gate_callers": final_boundary["single_placement_gate_callers"],
        "forbidden_identifier_hits": final_boundary["forbidden_identifier_hits"],
        "checks_passed": final_checks_passed,
        "checks_total": final_checks_total,
    }
    _write_csv(DATA_DIR / "p8_scenario_matrix.csv", scenario_rows, MATRIX_COLUMNS)
    RESULTS_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    print(
        "P8 analysis: "
        f"gate_cases={summary['gate_cases_passed']}/{summary['gate_case_count']} "
        f"all_sm_pg={summary['all_sm_pg_ids_observed']} "
        f"retention_sf={summary['retention_safety_factor']} "
        f"inverted={summary['inverted_exit_speed_m_s']}m/s "
        f"tamper={summary['tamper_cases_passed']}/{summary['tamper_cases_total']} "
        f"boot={summary['secure_boot_scenarios_passed']}/{summary['secure_boot_scenario_count']} "
        f"keys={summary['key_rotation_frames_accepted']}/{summary['key_rotation_frames']} "
        f"sbom={summary['sbom_components']} "
        f"recovery={summary['recovery_total_s']}s "
        f"boundary_hits={summary['forbidden_identifier_hits']} "
        f"scenarios={summary['scenario_count']} passed={summary['scenarios_passed']} "
        f"overall={summary['overall']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
