"""Project 05 USV simulation engine.

Host-reference Python mirror of the interactive simulator at
docs/simulator/usv/index.html. Integrates:

* usv_dynamics  - surface kinematics, thruster allocation, waypoint/return-home.
* usv_energy    - battery Wh, voltage, current, temperature, endurance.
* usv_safety    - leak / flooding, grounding / draft limit, return-home.
* usv_payload_gate - 10 interlocks, 2 s countdown, inhibit, 2 cells, latch.

Scenarios: survey, inspection, payload, flooding, lowbatt, comms-loss, colregs, grounding.
Modes: AUTO / MANUAL / RETURN_HOME. Phases: SURFACE / TRANSIT / WORKING / EMERGENCY.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from usv_dynamics import (
    MAX_SPEED_MPS,
    DynamicsState,
    step_dynamics,
)
from usv_energy import (
    BATTERY_WH,
    LOW_BATT_FRAC,
    EnergyState,
    step_energy,
)
from usv_payload_gate import (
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
from usv_safety import (
    GROUNDING_LIMIT_M,
    SafetyState,
    step_safety,
)

WORLD_X1: float = 2000.0
WORLD_Y1: float = 2600.0
SITE_X: float = 1250.0
SITE_Y: float = 1050.0
SITE_R: float = 120.0


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


@dataclass
class UsvSim:
    """Complete USV simulation state and step function."""

    scenario: str = "survey"
    running: bool = True
    t: float = 0.0
    tick: int = 0
    mode: str = "AUTO"
    phase: str = "SURFACE"
    x: float = 170.0
    y: float = 2240.0
    heading: float = 0.0
    surge: float = 0.0
    sway: float = 0.0
    yaw_rate: float = 0.0
    speed_over_ground: float = 0.0
    depth_cmd: float = 40.0  # notional track waypoint index proxy
    throttle: float = 0.0
    battery_wh: float = BATTERY_WH
    temp_c: float = 25.0
    voltage: float = 48.0
    leak: bool = False
    dvl_ok: bool = True
    nav_error: float = 0.5
    health: float = 1.0
    return_home_cmd: bool = False
    motor_enabled: bool = True
    armed: bool = False
    inhibited: bool = False
    door_open: bool = False
    cells: list[dict[str, Any]] = field(default_factory=list)
    active_cell: int = 0
    payload_left: int = 2
    drop_countdown: float | None = None
    latch: str = "--"
    released: int = 0
    history: list[dict[str, float]] = field(default_factory=list)
    events: list[str] = field(default_factory=list)
    thrust: list[float] = field(default_factory=lambda: [0.0] * 2)
    failed: list[bool] = field(default_factory=lambda: [False] * 2)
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
        self.x = 170.0
        self.y = 2240.0
        self.heading = 0.0
        self.surge = 0.0
        self.sway = 0.0
        self.yaw_rate = 0.0
        self.speed_over_ground = 0.0
        self.depth_cmd = 40.0
        self.throttle = 0.0
        self.battery_wh = BATTERY_WH
        self.temp_c = 25.0
        self.voltage = 48.0
        self.leak = False
        self.dvl_ok = True
        self.nav_error = 0.5
        self.health = 1.0
        self.return_home_cmd = False
        self.motor_enabled = True
        self.armed = False
        self.inhibited = False
        self.door_open = False
        self.cells = [{"id": f"C{i + 1}", "loaded": True, "used": False} for i in range(2)]
        self.active_cell = 0
        self.payload_left = 2
        self.drop_countdown = None
        self.latch = "--"
        self.released = 0
        self.history = []
        self.events = []
        self.thrust = [0.0] * 2
        self.failed = [False] * 2
        self.last_result = ""
        self.last_result_kind = ""

        self._dyn = DynamicsState(
            mode=self.mode,
            phase=self.phase,
            x=self.x,
            y=self.y,
            heading=self.heading,
        )
        self._energy = EnergyState(battery_wh=self.battery_wh)
        self._safety = SafetyState()
        self._gate = PayloadGateState(cells=make_cells(2, 2))

        sc = self.scenario
        if sc == "inspection":
            self.x = 760.0
            self.y = 1050.0
            self.phase = "WORKING"
        elif sc == "payload":
            self.x = SITE_X
            self.y = SITE_Y
            self.phase = "WORKING"
            self.armed = True
            self.door_open = True
            self._gate.armed = True
            self._gate.door_open = True
        elif sc == "flooding":
            self.x = 820.0
            self.y = 1050.0
            self.phase = "WORKING"
            self.leak = True
        elif sc == "lowbatt":
            self.battery_wh = BATTERY_WH * 0.18
            self.phase = "WORKING"
        elif sc == "comms-loss":
            self.dvl_ok = False
            self.phase = "WORKING"
        elif sc == "colregs":
            self.x = 1500.0
            self.y = 1300.0
            self.phase = "WORKING"
        elif sc == "grounding":
            self.depth_cmd = 0.3  # shallow draft area
            self.phase = "WORKING"
        self._dyn.mode = self.mode
        self._dyn.phase = self.phase
        self._dyn.x = self.x
        self._dyn.y = self.y
        self._dyn.heading = self.heading
        self._energy.battery_wh = self.battery_wh

        self.events.append("SIM: USV simulator started (host reference, no physical evidence).")
        self.events.append("AUTH: Crew authority active; payload gate single and fail-closed.")

    # ------------------------------------------------------------------
    # step
    # ------------------------------------------------------------------
    def step(
        self,
        dt: float,
        *,
        keys_up: bool = False,
        keys_down: bool = False,
        keys_left: bool = False,
        keys_right: bool = False,
    ) -> list[str]:
        """Advance the simulation one fixed step. Returns log event strings."""

        events: list[str] = []
        self.t += dt

        # ---- dynamics --------------------------------------------------
        self._dyn.mode = self.mode
        self._dyn.phase = self.phase
        self._dyn.x = self.x
        self._dyn.y = self.y
        self._dyn.heading = self.heading
        self._dyn.surge = self.surge
        self._dyn.sway = self.sway
        self._dyn.yaw_rate = self.yaw_rate
        self._dyn.throttle = self.throttle
        self._dyn.heading_cmd_deg = self.heading * 180.0 / 3.141592653589793
        self._dyn.return_home_cmd = self.return_home_cmd
        self._dyn.motor_enabled = self.motor_enabled
        self._dyn.failed = self.failed
        step_dynamics(
            self._dyn,
            dt=dt,
            keys_up=keys_up,
            keys_down=keys_down,
            keys_left=keys_left,
            keys_right=keys_right,
        )
        self.x = self._dyn.x
        self.y = self._dyn.y
        self.heading = self._dyn.heading
        self.surge = self._dyn.surge
        self.sway = self._dyn.sway
        self.yaw_rate = self._dyn.yaw_rate
        self.speed_over_ground = self._dyn.speed_over_ground
        self.throttle = self._dyn.throttle
        self.phase = self._dyn.phase
        self.thrust = list(self._dyn.thrust)

        # ---- energy ----------------------------------------------------
        self._energy.battery_wh = self.battery_wh
        self._energy.temp_c = self.temp_c
        thrust_abs_sum = sum(abs(c) for c in self.thrust)
        step_energy(
            self._energy,
            dt=dt,
            thrust_abs_sum=thrust_abs_sum,
        )
        self.battery_wh = self._energy.battery_wh
        self.temp_c = self._energy.temp_c
        self.voltage = self._energy.voltage_v

        # low battery warnings
        if self.battery_wh < BATTERY_WH * LOW_BATT_FRAC and not getattr(
            self, "low_batt_warned", False
        ):
            self.low_batt_warned = True
            events.append("BATT: Battery below 20 %: reserve reached, return-home recommended.")
        if self.battery_wh <= 0.0 and not getattr(self, "batt_out", False):
            self.batt_out = True
            events.append("BATT: Battery exhausted: thrusters safe, drift/beacon only.")
            self.return_home_cmd = True

        # ---- safety ----------------------------------------------------
        self._safety.leak = self.leak
        self._safety.motor_enabled = self.motor_enabled
        self._safety.return_home_cmd = self.return_home_cmd
        self._safety.phase = self.phase
        safety_events = step_safety(
            self._safety,
            depth_m=2.0,  # notional inshore depth; scenario-dependent in P3/P9
            draft_m=GROUNDING_LIMIT_M,
            temp_c=self.temp_c,
            battery_wh=self.battery_wh,
        )
        events.extend(safety_events)
        self.leak = self._safety.leak
        self.leak_handled = self._safety.leak_handled
        self.grounding_handled = self._safety.grounding_handled
        self.motor_enabled = self._safety.motor_enabled
        self.return_home_cmd = self._safety.return_home_cmd
        self.phase = self._safety.phase

        # navigation / DVL
        if not self.dvl_ok:
            self.nav_error = min(60.0, self.nav_error + dt * 0.12)
        else:
            self.nav_error = max(0.5, self.nav_error - dt * 0.1)

        # ---- payload gate ----------------------------------------------
        _ = _dist(self.x, self.y, SITE_X, SITE_Y) <= SITE_R
        self._gate.cells = [
            __import__("usv_payload_gate", fromlist=["PayloadCell"]).PayloadCell(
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

        self.tick += 1
        if self.tick % 5 == 0:
            self.history.append(
                {"x": self.x, "y": self.y, "batt": self.battery_wh / BATTERY_WH * 100.0}
            )
            if len(self.history) > 120:
                self.history.pop(0)
        return events

    # ------------------------------------------------------------------
    # payload gate actions
    # ------------------------------------------------------------------
    def evaluate_payload_interlocks(self) -> dict[str, bool]:
        in_site = _dist(self.x, self.y, SITE_X, SITE_Y) <= SITE_R
        return evaluate_interlocks(
            self._gate,
            in_site=in_site,
            depth_m=2.0,
            draft_m=GROUNDING_LIMIT_M,
            dvl_ok=self.dvl_ok,
            nav_error=self.nav_error,
            leak=self.leak,
            temp_c=self.temp_c,
            battery_wh=self.battery_wh,
            speed_mps=self.speed_over_ground,
        )

    def request_payload_drop(self) -> tuple[bool, str]:
        values = self.evaluate_payload_interlocks()
        in_site = _dist(self.x, self.y, SITE_X, SITE_Y) <= SITE_R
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
                f"GATE: Release {self.released}: cell released at ({self.x:.0f},{self.y:.0f}) m, latch {self.latch}."
            )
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
            "x_m": round(self.x, 2),
            "y_m": round(self.y, 2),
            "heading_deg": round(self.heading * 180.0 / 3.141592653589793, 1),
            "surge_mps": round(self.surge, 2),
            "speed_over_ground_mps": round(self.speed_over_ground, 2),
            "throttle": round(self.throttle, 2),
            "battery_wh": round(self.battery_wh, 1),
            "battery_pct": round(self.battery_wh / BATTERY_WH * 100.0, 1),
            "voltage_v": round(self.voltage, 1),
            "temp_c": round(self.temp_c, 0),
            "leak": self.leak,
            "dvl_ok": self.dvl_ok,
            "nav_error_m": round(self.nav_error, 2),
            "motor_enabled": self.motor_enabled,
            "return_home_cmd": self.return_home_cmd,
            "armed": self.armed,
            "inhibited": self.inhibited,
            "door_open": self.door_open,
            "payload_left": self.payload_left,
            "released": self.released,
            "latch": self.latch,
            "drop_countdown": self.drop_countdown,
            "max_speed_mps": MAX_SPEED_MPS,
            "grounding_limit_m": GROUNDING_LIMIT_M,
            "thrust_avg_pct": round(sum(abs(c) for c in self.thrust) / len(self.thrust) * 100.0, 1),
        }


def _dist(ax: float, ay: float, bx: float, by: float) -> float:
    import math

    return math.hypot(ax - bx, ay - by)
