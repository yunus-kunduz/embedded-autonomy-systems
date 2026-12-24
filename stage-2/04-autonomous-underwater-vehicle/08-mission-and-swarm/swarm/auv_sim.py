"""Project 04 AUV simulation engine.

Host-reference Python mirror of the interactive simulator at
docs/simulator/auv/index.html. Integrates:

* auv_dynamics  - depth cascade PI, rate/speed kinematics, 8-thruster allocation.
* auv_energy    - battery Wh, voltage, current, temperature, endurance.
* auv_safety    - leak, over-depth (110 m), emergency ascent, motor enable.
* auv_payload_gate - 10 interlocks, 2 s countdown, inhibit, 4 cells, latch.

Scenarios: survey, inspection, payload, leak, overdepth, dvl, lowbatt.
Modes: AUTO / MANUAL / ASCEND. Phases: SURFACE / DIVING / WORKING / EMERGENCY.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

from auv_dynamics import (
    MAX_DEPTH_M,
    DynamicsState,
    step_dynamics,
)
from auv_energy import (
    BATTERY_WH,
    LOW_BATT_FRAC,
    EnergyState,
    step_energy,
)
from auv_payload_gate import (
    COUNTDOWN_S,
    PayloadGateState,
    attempt_release,
    evaluate_interlocks,
    inhibit_release,
    make_cells,
    request_drop,
    step_payload,
    toggle_arm,
)
from auv_safety import (
    OVERDEPTH_LIMIT_M,
    SafetyState,
    step_safety,
)

WORLD_X1: float = 2000.0
SITE_X: float = 1250.0
SITE_R: float = 120.0
SUPPORT_X: float = 170.0


def _seabed(x: float) -> float:
    return 95.0 + math.sin(x / 260.0) * 6.0 + math.sin(x / 90.0) * 1.5


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


@dataclass
class AuvSim:
    """Complete AUV simulation state and step function."""

    scenario: str = "survey"
    running: bool = True
    t: float = 0.0
    tick: int = 0
    mode: str = "AUTO"
    phase: str = "SURFACE"
    x: float = SUPPORT_X + 30.0
    depth: float = 0.0
    rate: float = 0.0
    depth_cmd: float = 40.0
    speed: float = 0.0
    throttle: float = 0.0
    battery_wh: float = BATTERY_WH
    temp_c: float = 25.0
    voltage: float = 48.1
    leak: bool = False
    dvl_ok: bool = True
    nav_error: float = 0.5
    health: float = 1.0
    ascent_cmd: bool = False
    motor_enabled: bool = True
    armed: bool = False
    inhibited: bool = False
    door_open: bool = False
    cells: list[dict[str, Any]] = field(default_factory=list)
    active_cell: int = 0
    payload_left: int = 4
    drop_countdown: float | None = None
    latch: str = "--"
    falling: dict[str, Any] | None = None
    released: int = 0
    history: list[dict[str, float]] = field(default_factory=list)
    events: list[str] = field(default_factory=list)
    thrust: list[float] = field(default_factory=lambda: [0.0] * 8)
    failed: list[bool] = field(default_factory=lambda: [False] * 8)
    last_result: str = ""
    last_result_kind: str = ""

    # internal sub-models
    _dyn: DynamicsState = field(default_factory=DynamicsState)
    _energy: EnergyState = field(default_factory=EnergyState)
    _safety: SafetyState = field(default_factory=SafetyState)
    _gate: PayloadGateState = field(default_factory=PayloadGateState)

    def __post_init__(self) -> None:
        self.reset(self.scenario)

    # ------------------------------------------------------------------
    # reset / scenario
    # ------------------------------------------------------------------
    def reset(self, scenario: str | None = None) -> None:
        self.scenario = scenario or "survey"
        self.running = True
        self.t = 0.0
        self.tick = 0
        self.mode = "AUTO"
        self.phase = "SURFACE"
        self.x = SUPPORT_X + 30.0
        self.depth = 0.0
        self.rate = 0.0
        self.depth_cmd = 40.0
        self.speed = 0.0
        self.throttle = 0.0
        self.battery_wh = BATTERY_WH
        self.temp_c = 25.0
        self.voltage = 48.1
        self.leak = False
        self.dvl_ok = True
        self.nav_error = 0.5
        self.health = 1.0
        self.ascent_cmd = False
        self.motor_enabled = True
        self.armed = False
        self.inhibited = False
        self.door_open = False
        self.cells = [{"id": f"C{i + 1}", "loaded": True, "used": False} for i in range(4)]
        self.active_cell = 0
        self.payload_left = 4
        self.drop_countdown = None
        self.latch = "--"
        self.falling = None
        self.released = 0
        self.history = []
        self.events = []
        self.thrust = [0.0] * 8
        self.failed = [False] * 8
        self.last_result = ""
        self.last_result_kind = ""

        self._dyn = DynamicsState(
            mode=self.mode,
            phase=self.phase,
            x=self.x,
            depth=self.depth,
            depth_cmd=self.depth_cmd,
        )
        self._energy = EnergyState(battery_wh=self.battery_wh)
        self._safety = SafetyState()
        self._gate = PayloadGateState(cells=make_cells(4, 4))

        sc = self.scenario
        if sc == "inspection":
            self.x = 760.0
            self.depth = 80.0
            self.depth_cmd = 80.0
            self.phase = "WORKING"
        elif sc == "payload":
            self.x = SITE_X
            self.depth = 60.0
            self.depth_cmd = 60.0
            self.phase = "WORKING"
            self.armed = True
            self.door_open = True
            self._gate.armed = True
            self._gate.door_open = True
        elif sc == "leak":
            self.x = 820.0
            self.depth = 70.0
            self.depth_cmd = 70.0
            self.phase = "WORKING"
            self.leak = True
        elif sc == "overdepth":
            self.depth = 90.0
            self.depth_cmd = 118.0
            self.phase = "WORKING"
        elif sc == "dvl":
            self.dvl_ok = False
            self.phase = "WORKING"
            self.depth = 60.0
            self.depth_cmd = 60.0
        elif sc == "lowbatt":
            self.battery_wh = BATTERY_WH * 0.18
            self.phase = "WORKING"
            self.depth = 50.0
            self.depth_cmd = 50.0
        self._dyn.mode = self.mode
        self._dyn.phase = self.phase
        self._dyn.x = self.x
        self._dyn.depth = self.depth
        self._dyn.depth_cmd = self.depth_cmd
        self._energy.battery_wh = self.battery_wh

        self.events.append(
            "SIM: Underwater simulator started (host reference, no physical evidence)."
        )
        self.events.append("AUTH: Crew authority active; payload gate single and fail-closed.")

    # ------------------------------------------------------------------
    # step
    # ------------------------------------------------------------------
    def step(self, dt: float, *, keys_up: bool = False, keys_down: bool = False) -> list[str]:
        """Advance the simulation one fixed step. Returns log event strings."""

        events: list[str] = []
        self.t += dt
        floor = _seabed(self.x)

        # ---- dynamics --------------------------------------------------
        self._dyn.mode = self.mode
        self._dyn.phase = self.phase
        self._dyn.x = self.x
        self._dyn.depth = self.depth
        self._dyn.depth_cmd = self.depth_cmd
        self._dyn.throttle = self.throttle
        self._dyn.motor_enabled = self.motor_enabled
        self._dyn.ascent_cmd = self.ascent_cmd
        self._dyn.failed = self.failed
        step_dynamics(
            self._dyn,
            dt=dt,
            keys_up=keys_up,
            keys_down=keys_down,
            seabed_depth_at_x=floor,
        )
        self.x = self._dyn.x
        self.depth = self._dyn.depth
        self.rate = self._dyn.rate
        self.speed = self._dyn.speed
        self.throttle = self._dyn.throttle
        self.phase = self._dyn.phase
        self.thrust = list(self._dyn.thrust)

        # ---- energy ----------------------------------------------------
        self._energy.battery_wh = self.battery_wh
        self._energy.temp_c = self.temp_c
        step_energy(
            self._energy,
            dt=dt,
            throttle_abs=self.throttle,
            speed_mps=self.speed,
        )
        self.battery_wh = self._energy.battery_wh
        self.temp_c = self._energy.temp_c
        self.voltage = self._energy.voltage_v
        self.low_batt_warned = self._energy.low_batt_warned
        self.batt_out = self._energy.batt_out

        # low battery warnings
        if self.battery_wh < BATTERY_WH * LOW_BATT_FRAC and not getattr(
            self, "low_batt_warned", False
        ):
            self.low_batt_warned = True
            events.append(
                "BATT: Battery below 20 %: reserve reached, return and recover recommended."
            )
        if self.battery_wh <= 0.0 and not getattr(self, "batt_out", False):
            self.batt_out = True
            events.append(
                "BATT: Battery exhausted: thrusters unavailable, emergency ascent path only."
            )
            self.ascent_cmd = True

        # ---- safety ----------------------------------------------------
        self._safety.leak = self.leak
        self._safety.motor_enabled = self.motor_enabled
        self._safety.ascent_cmd = self.ascent_cmd
        self._safety.phase = self.phase
        safety_events = step_safety(
            self._safety,
            depth_m=self.depth,
            temp_c=self.temp_c,
            battery_wh=self.battery_wh,
        )
        events.extend(safety_events)
        self.leak = self._safety.leak
        self.leak_handled = self._safety.leak_handled
        self.overdepth_handled = self._safety.overdepth_handled
        self.motor_enabled = self._safety.motor_enabled
        self.ascent_cmd = self._safety.ascent_cmd
        self.phase = self._safety.phase

        # DVL / navigation
        if not self.dvl_ok:
            self.nav_error = min(60.0, self.nav_error + dt * 0.12)
        else:
            self.nav_error = max(0.5, self.nav_error - dt * 0.1)

        # ---- payload gate ----------------------------------------------
        self._gate.cells = [
            __import__("auv_payload_gate", fromlist=["PayloadCell"]).PayloadCell(
                id=c["id"], loaded=c["loaded"], used=c["used"]
            )
            for c in self.cells
        ]
        self._gate.active_cell = self.active_cell
        self._gate.payload_left = self.payload_left
        self._gate.drop_countdown = self.drop_countdown
        self._gate.inhibited = self.inhibited
        self._gate.armed = self.armed
        self._gate.door_open = self.door_open
        step_payload(self._gate, dt=dt)
        self.drop_countdown = self._gate.drop_countdown

        # falling payload animation
        if self.falling is not None:
            self.falling["depth"] += self.falling["v"] * dt
            self.falling["v"] += 0.6 * dt
            if self.falling["depth"] >= _seabed(self.falling["x"]) - 1.0:
                self.falling = None
                events.append(
                    "PAYLOAD: Payload reached the seabed at the surveyed site (simulated)."
                )

        self.tick += 1
        if self.tick % 5 == 0:
            self.history.append({"depth": self.depth, "batt": self.battery_wh / BATTERY_WH * 100.0})
            if len(self.history) > 120:
                self.history.pop(0)
        return events

    # ------------------------------------------------------------------
    # payload gate actions
    # ------------------------------------------------------------------
    def evaluate_payload_interlocks(self) -> dict[str, bool]:
        in_site = abs(self.x - SITE_X) <= SITE_R
        return evaluate_interlocks(
            self._gate,
            in_site=in_site,
            depth_m=self.depth,
            dvl_ok=self.dvl_ok,
            nav_error=self.nav_error,
            leak=self.leak,
            temp_c=self.temp_c,
            battery_wh=self.battery_wh,
            speed_mps=self.speed,
        )

    def request_payload_drop(self) -> tuple[bool, str]:
        values = self.evaluate_payload_interlocks()
        in_site = abs(self.x - SITE_X) <= SITE_R
        ok, msg = request_drop(self._gate, values, in_site=in_site)
        if ok:
            self.drop_countdown = COUNTDOWN_S
            self.events.append("GATE: Drop package: crew-authorized countdown 2 s.")
        else:
            self.events.append(f"GATE: {msg}")
        self.armed = self._gate.armed
        self.door_open = self._gate.door_open
        self.inhibited = self._gate.inhibited
        self.last_result = self._gate.last_result
        self.last_result_kind = self._gate.last_result_kind
        self.payload_left = self._gate.payload_left
        self.released = self._gate.released
        self.latch = self._gate.latch
        self.cells = [{"id": c.id, "loaded": c.loaded, "used": c.used} for c in self._gate.cells]
        self.active_cell = self._gate.active_cell
        return ok, msg

    def attempt_payload_release(self) -> tuple[bool, str]:
        values = self.evaluate_payload_interlocks()
        ok, msg = attempt_release(self._gate, values)
        self.drop_countdown = None
        self.armed = self._gate.armed
        self.door_open = self._gate.door_open
        self.inhibited = self._gate.inhibited
        self.last_result = self._gate.last_result
        self.last_result_kind = self._gate.last_result_kind
        self.payload_left = self._gate.payload_left
        self.released = self._gate.released
        self.latch = self._gate.latch
        self.cells = [{"id": c.id, "loaded": c.loaded, "used": c.used} for c in self._gate.cells]
        self.active_cell = self._gate.active_cell
        if ok:
            self.events.append(
                f"GATE: Release {self.released}: cell released at {self.x:.0f} m track, latch {self.latch}."
                f" Falling payload initiated."
            )
            self.falling = {"x": self.x, "depth": self.depth, "v": 0.5}
        else:
            self.events.append(f"GATE: {msg}")
        return ok, msg

    def inhibit_payload_release(self) -> tuple[bool, str]:
        ok, msg = inhibit_release(self._gate)
        self.inhibited = self._gate.inhibited
        self.drop_countdown = self._gate.drop_countdown
        self.last_result = self._gate.last_result
        self.last_result_kind = self._gate.last_result_kind
        self.events.append(f"PAYLOAD: {msg}")
        return ok, msg

    def toggle_payload_arm(self) -> str:
        msg = toggle_arm(self._gate)
        self.armed = self._gate.armed
        self.door_open = self._gate.door_open
        self.events.append(f"PAYLOAD: {msg}.")
        return msg

    # ------------------------------------------------------------------
    # summary
    # ------------------------------------------------------------------
    def summary(self) -> dict[str, Any]:
        return {
            "scenario": self.scenario,
            "phase": self.phase,
            "mode": self.mode,
            "depth_m": round(self.depth, 2),
            "depth_cmd_m": self.depth_cmd,
            "rate_mps": round(self.rate, 2),
            "speed_mps": round(self.speed, 2),
            "throttle": round(self.throttle, 2),
            "battery_wh": round(self.battery_wh, 1),
            "battery_pct": round(self.battery_wh / BATTERY_WH * 100.0, 1),
            "voltage_v": round(self.voltage, 1),
            "temp_c": round(self.temp_c, 0),
            "leak": self.leak,
            "dvl_ok": self.dvl_ok,
            "nav_error_m": round(self.nav_error, 2),
            "motor_enabled": self.motor_enabled,
            "ascent_cmd": self.ascent_cmd,
            "armed": self.armed,
            "inhibited": self.inhibited,
            "door_open": self.door_open,
            "payload_left": self.payload_left,
            "released": self.released,
            "latch": self.latch,
            "drop_countdown": self.drop_countdown,
            "max_depth_m": MAX_DEPTH_M,
            "overdepth_limit_m": OVERDEPTH_LIMIT_M,
            "thrust_avg_pct": round(sum(abs(c) for c in self.thrust) / len(self.thrust) * 100.0, 1),
        }
