"""Project 03 adapter: the crewed swarm brain over the shared swarm-core contract.

The crew stays in authority. The brain proposes tasks and payload delegation,
records the crew decision and enforces the 11 payload-gate interlocks. It never
releases a payload: the single fail-closed gate on the carrying platform is the
only release path.

This module is the host-reference Python mirror of the interactive simulator at
docs/simulator/aircraft/index.html. It integrates:

* damage_model  - assess_impact for brain (CS-01) and drones; monotonic damage.
* threat_model  - inbound missile, proximity fuse, interceptor, decoy screening.
* payload_gate  - 11 interlocks, countdown, inhibit, cells, latch.
* flight_phases - GROUND/TAKEOFF_ROLL/AIRBORNE/LANDED/FORCED_LANDING/CRASHED,
                  RTB, fuel, geofence, stall.
* swarm_ai      - drone tasks (ESCORT/RELAY/MAP/INSPECT/HANDOFF), statuses
                  (ACTIVE/DAMAGED/CRITICAL/DOWN/LOST_LINK), RTB/ditch.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from damage_model import (
    DamageResult,
    DamageState,
    PlatformState,
    assess_impact,
    combine_damage,
)
from flight_phases import (
    PHASE_FORCED_LANDING,
    PHASE_GROUND,
    FlightModel,
    step_flight,
)
from payload_gate import (
    COUNTDOWN_S,
    attempt_release,
    evaluate_interlocks,
    inhibit_release,
    make_cells,
    request_drop,
    step_payload,
    toggle_bay,
)
from swarm_ai import (
    HOME,
    MIN_SEPARATION_M,
    SWARM_TASKS,
    add_drone,
    make_drones,
    step_swarm_ai,
)
from swarm_core import Geofence, LocalPoint, ReferenceSigner, ReferenceVerifier
from swarm_core.brain import MemberRecord, ProposalRecord, SwarmBrain, TaskRecord
from threat_model import (
    _dist,
    launch_interceptor,
    step_missile,
)

PROJECT_ID = "stage-2/03-crewed-swarm-aircraft"
BRAIN_ID = "CS-01"
CREW_AUTHORITY_MODES: tuple[str, ...] = (
    "AUTONOMOUS",
    "HITL",
    "HOTL",
    "MANUAL",
    "CONTINGENCY",
)
PAYLOAD_GATE_INTERLOCKS: tuple[str, ...] = (
    "crew_approval",
    "site_friendly",
    "envelope",
    "inventory_lock",
    "mass_cg",
    "authority",
    "link",
    "health",
    "bay_door",
    "area_clear",
    "countdown",
)
RELEASE_AUTHORITY = "NONE_ADVISORY_ONLY_TO_CARRYING_PLATFORM_GATE"

SITE_A = {"id": "SITE-A", "x": 3050.0, "y": 1050.0, "r": 280.0, "verified": True}
WORLD = {"w": 4000.0, "h": 2600.0}
GEOFENCE = {"x0": 220.0, "y0": 220.0, "x1": 3780.0, "y1": 2380.0}
BASE_TYPES = {
    "AIRPORT": {"x": 470.0, "y": 2240.0, "hdg": -0.12, "label": "AIRPORT", "runway": 950.0, "width": 46.0, "vr": 50.0},
    "CARRIER": {"x": 420.0, "y": 2200.0, "hdg": 0.22, "label": "CARRIER", "runway": 640.0, "width": 78.0, "vr": 60.0},
}
ROUTE = [
    {"x": 500.0, "y": 2050.0, "name": "WP-1"},
    {"x": 1150.0, "y": 1600.0, "name": "WP-2"},
    {"x": 2050.0, "y": 1250.0, "name": "WP-3"},
    {"x": 3150.0, "y": 1000.0, "name": "WP-4"},
    {"x": 3400.0, "y": 1750.0, "name": "WP-5"},
    {"x": 2350.0, "y": 2100.0, "name": "WP-6"},
    {"x": 1150.0, "y": 2200.0, "name": "WP-7"},
]
MASS_EMPTY = 26000.0
MASS_PAYLOAD = 250.0
FUEL_TOTAL = 4900.0
CELL_COUNT = 8
CELLS_LOADED = 6


@dataclass
class DroneRecord:
    id: str
    x: float
    y: float
    hdg: float = 0.0
    task: str = "ESCORT"
    decoy: bool = True
    interceptors: int = 4
    status: str = "ACTIVE"
    ai: str = "AI: boot"
    alt: float = 1200.0
    recovering: bool = False
    damage_level: str = "NONE"
    control_factor: float = 1.0
    thrust_factor: float = 1.0
    descent: float = 0.0


class CrewedSwarmBrain:
    """Crewed coordination node for the civil swarm.

    Mirrors the simulator: crew authority modes, damage assessment, missile
    threat, payload gate, flight phases and swarm AI all live here.
    """

    def __init__(
        self,
        *,
        fence: Geofence,
        signer: ReferenceSigner,
        verifier: ReferenceVerifier,
        brain_id: str = BRAIN_ID,
        heartbeat_timeout_s: float = 5.0,
    ) -> None:
        self.core = SwarmBrain(
            brain_id=brain_id,
            fence=fence,
            signer=signer,
            verifier=verifier,
            heartbeat_timeout_s=heartbeat_timeout_s,
        )
        self._authority = "HITL"

        # Simulation state (mirrors docs/simulator/aircraft/index.html)
        self.flight = FlightModel()
        self.drones: list[DroneRecord] = make_drones()
        self.drone_counter = CELL_COUNT  # start numbering after initial 3
        self.payload_gate = PayloadGateAdapter()
        self.damage = DamageState()
        self.hit = False
        self.hit_count = 0
        self.missile_active = False
        self.missile_x = 0.0
        self.missile_y = 0.0
        self.missile_hdg = 0.0
        self.interceptor_active = False
        self.interceptor_x = 0.0
        self.interceptor_y = 0.0
        self.brain_interceptors = 2
        self.evade_timer = 0.0
        self.events: list[str] = []
        self.mode = "AUTONOMOUS"
        self.rtb = False
        self.link = 0.98
        self.health = 1.0
        self.gnss_error = 3.0
        self.swarm_detached = False
        self.inhibited = False
        self.fault_locked = False
        self.last_latch = "--"
        self.payload_remaining = CELLS_LOADED
        self.release_count = 0
        self.bay_open = False
        self.drop_countdown = None
        self.area_clear_timer = 0.0
        self.ac_speed = 0.0
        self.ac_alt = 0.0
        self.ac_x = BASE_TYPES["AIRPORT"]["x"]
        self.ac_y = BASE_TYPES["AIRPORT"]["y"]
        self.ac_hdg = BASE_TYPES["AIRPORT"]["hdg"]
        self.ac_fuel = FUEL_TOTAL
        self.ac_mass = MASS_EMPTY
        self.ac_cg = 10.44
        self.ac_g_load = 1.0
        self.ac_vs = 0.0
        self.ac_bank = 0.0
        self.ac_pitch = 0.0
        self.throttle = 0.0
        self.throttle_cmd = 0.0
        self.engine_fault = False
        self.fuel_out = False
        self.fuel_warned = False
        self.geofence_warned = False
        self.stall_announced = False
        self.forced_down = False
        self.phase = PHASE_GROUND
        self.scenario = "patrol"
        self.scenario_clock = 0.0
        self.wp_index = 0
        self.waypoints = [dict(w) for w in ROUTE]
        self.trail: list[tuple[float, float]] = []
        self.min_sep = 999.0
        self.conflict = False
        self.link_loss_timer = 0.0
        self.link_announced = False
        self.defence_polled = False
        self.cockpit_ejected = False
        self.auto_intercept = True
        self.intercept_at = 0.0

    # ------------------------------------------------------------------
    # Authority / task API (preserved for existing tests)
    # ------------------------------------------------------------------
    @property
    def brain_id(self) -> str:
        return self.core.brain_id

    @property
    def authority(self) -> str:
        return self._authority

    def set_authority(self, mode: str) -> None:
        if mode not in CREW_AUTHORITY_MODES:
            raise ValueError(f"unknown crew authority mode {mode!r}")
        previous = self._authority
        self._authority = mode
        self.mode = mode
        if mode == "MANUAL" and previous != "MANUAL":
            self.events.append(
                "AUTH: Crew takeover: authority transferred to PIC. "
                "Modelled latency budget 0.30 s."
            )
        elif mode != "MANUAL":
            self.events.append(f"AUTH: Authority mode set to {mode}. Crew remains in authority.")

    def register_member(
        self,
        member_id: str,
        role: str,
        *,
        member_signer: ReferenceSigner,
        member_verifier: ReferenceVerifier,
    ) -> MemberRecord:
        return self.core.register_member(
            member_id,
            role,
            member_signer=member_signer,
            member_verifier=member_verifier,
        )

    def issue_task(
        self,
        member_id: str,
        task_kind: str,
        target: LocalPoint,
        *,
        now_s: float,
        payload_required: bool = False,
        crew_approved: bool = False,
        radius_m: float = 60.0,
        ttl_s: float = 180.0,
        priority: int = 3,
    ) -> TaskRecord:
        return self.core.issue_task(
            member_id,
            task_kind,
            target,
            now_s=now_s,
            payload_required=payload_required,
            crew_approved=crew_approved,
            authority_mode=self._authority,
            radius_m=radius_m,
            ttl_s=ttl_s,
            priority=priority,
        )[0]

    def gate_interlocks(self, proposal: ProposalRecord, *, crew_approved: bool) -> dict[str, bool]:
        """Map a payload proposal onto the 11 payload-gate interlocks."""
        source = proposal.interlocks
        return {
            "crew_approval": crew_approved,
            "site_friendly": bool(proposal.site_verified),
            "envelope": bool(source.get("envelope", True)),
            "inventory_lock": bool(source.get("inventory_lock", True)),
            "mass_cg": bool(source.get("mass_cg", True)),
            "authority": self._authority in {"AUTONOMOUS", "HITL", "HOTL"},
            "link": bool(source.get("link", True)),
            "health": bool(source.get("health", True)),
            "bay_door": bool(source.get("bay_door", True)),
            "area_clear": bool(source.get("area_clear", True)),
            "countdown": True,
        }

    def decide_payload(
        self,
        proposal_id: str,
        *,
        crew_approved: bool,
        reason: str,
        now_s: float,
    ) -> tuple[ProposalRecord, str]:
        proposal = self.core.proposal(proposal_id)
        interlocks = self.gate_interlocks(proposal, crew_approved=crew_approved)
        failed = sorted(key for key, value in interlocks.items() if not value)
        if failed:
            return self.core.decide_payload(
                proposal_id,
                approved=False,
                reason=f"payload gate: {', '.join(failed)}",
                now_s=now_s,
            )
        return self.core.decide_payload(proposal_id, approved=True, reason=reason, now_s=now_s)

    # ------------------------------------------------------------------
    # Simulation step (mirrors docs/simulator/aircraft/index.html step())
    # ------------------------------------------------------------------
    def step(self, dt: float, keys: dict[str, bool] | None = None) -> list[str]:
        """Advance the whole simulation one fixed step. Returns log events."""
        keys = keys or {}
        events: list[str] = []

        # Sensors / link / scenario clock
        self.scenario_clock += dt
        self.flight.t += dt
        self.flight.scenario_clock += dt
        if self.scenario == "lost_link":
            if self.scenario_clock > 5.0 and self.link > 0.0:
                self.link = max(0.0, self.link - dt * 0.25)
                if self.link == 0.0 and not self.link_announced:
                    self.link_announced = True
                    self.swarm_detached = True
                    events.append(
                        "LINK: Command-and-control link lost. Swarm released to its own lost-link plan."
                    )
                    events.append(
                        "SWARM: Each autonomous aircraft now executes its own lost-link decision; "
                        "the brain aircraft retains crew authority."
                    )
            if self.link < 0.2 and self.mode != "CONTINGENCY":
                self.link_loss_timer += dt
                if self.link_loss_timer > 6.0:
                    self.set_authority("CONTINGENCY")
                    events.append(
                        "AUTO: Deterministic contingency: return to base. Crew override available."
                    )
        elif self.scenario != "lost_link":
            self.link = max(0.0, min(1.0, 0.98 + math.sin(self.t * 0.5) * 0.01))
        if self.scenario != "spoof":
            self.gnss_error = 3.0
            self.gnss_quality = 1.0
        self.health = max(0.0, self.health - (dt * 0.02 if self.conflict else 0.0))

        # Flight phases
        self.ac_speed = self.flight.ac_speed
        self.ac_alt = self.flight.ac_alt
        self.ac_x = self.flight.ac_x
        self.ac_y = self.flight.ac_y
        self.ac_hdg = self.flight.ac_hdg
        self.throttle = self.flight.throttle
        self.throttle_cmd = self.flight.throttle_cmd
        self.engine_fault = self.flight.engine_fault
        self.fuel_out = self.flight.fuel_out
        self.fuel_warned = self.flight.fuel_warned
        self.geofence_warned = self.flight.geofence_warned
        self.stall_announced = self.flight.stall_announced
        self.forced_down = self.flight.forced_down
        self.phase = self.flight.phase
        self.mode = self.flight.mode
        self.rtb = self.flight.rtb
        self.link = self.flight.link
        self.health = self.flight.health
        self.gnss_error = self.flight.gnss_error
        self.swarm_detached = self.flight.swarm_detached
        self.damage = self.flight.damage
        self.ac_fuel = self.flight.ac_fuel
        self.ac_mass = self.flight.ac_mass
        self.ac_cg = self.flight.ac_cg
        self.ac_g_load = self.flight.ac_g_load
        self.ac_vs = self.flight.ac_vs
        self.ac_bank = self.flight.ac_bank
        self.ac_pitch = self.flight.ac_pitch

        flight_events = step_flight(
            self.flight,
            dt=dt,
            keys=keys,
            site=SITE_A,
            home=HOME,
        )
        events.extend(flight_events)

        # Sync back from flight model
        self.ac_speed = self.flight.ac_speed
        self.ac_alt = self.flight.ac_alt
        self.ac_x = self.flight.ac_x
        self.ac_y = self.flight.ac_y
        self.ac_hdg = self.flight.ac_hdg
        self.ac_fuel = self.flight.ac_fuel
        self.ac_mass = self.flight.ac_mass
        self.ac_cg = self.flight.ac_cg
        self.ac_g_load = self.flight.ac_g_load
        self.ac_vs = self.flight.ac_vs
        self.ac_bank = self.flight.ac_bank
        self.ac_pitch = self.flight.ac_pitch
        self.phase = self.flight.phase
        self.mode = self.flight.mode
        self.rtb = self.flight.rtb
        self.forced_down = self.flight.forced_down
        self.damage = self.flight.damage
        self.link = self.flight.link
        self.health = self.flight.health
        self.swarm_detached = self.flight.swarm_detached

        # Swarm AI
        swarm_events = step_swarm_ai(
            self._swarm_ai_model(),
            brain_x=self.ac_x,
            brain_y=self.ac_y,
            brain_hdg=self.ac_hdg,
            dt=dt,
        )
        events.extend(swarm_events)

        # Missile threat
        if self.missile_active:
            drone_dicts = [
                {
                    "id": d.id,
                    "x": d.x,
                    "y": d.y,
                    "status": d.status,
                    "decoy": d.decoy,
                    "interceptors": d.interceptors,
                }
                for d in self.drones
            ]
            # Build a lightweight threat model from brain state
            threat_events = step_missile(
                self._threat_model(),
                brain_x=self.ac_x,
                brain_y=self.ac_y,
                drones=drone_dicts,
                dt=dt,
                now_s=self.flight.t,
                ac_speed=self.ac_speed,
            )
            events.extend(threat_events)

        # Payload gate step
        step_payload(
            self.payload_gate,
            dt=dt,
            in_site=self._in_site(),
            drones_near_site=self._drones_near_site(),
            ac_speed=self.ac_speed,
        )

        self.trail.append((self.ac_x, self.ac_y))
        if len(self.trail) > 480:
            self.trail.pop(0)
        self.flight.tick += 1
        return events

    # ------------------------------------------------------------------
    # Payload gate (mirrors simulator payload logic)
    # ------------------------------------------------------------------
    def evaluate_payload_interlocks(self) -> dict[str, bool]:
        in_site = self._in_site()
        return evaluate_interlocks(
            self.payload_gate,
            ac_speed=self.ac_speed,
            ac_alt=self.ac_alt,
            ac_cg=self.ac_cg,
            mode=self.mode,
            link=self.link,
            health=self.health,
            in_site=in_site,
            site_verified=SITE_A["verified"],
            gnss_error=self.gnss_error,
            swarm_detached=self.swarm_detached,
            drones_near_site=self._drones_near_site(),
        )

    def request_payload_drop(self) -> tuple[bool, str]:
        values = self.evaluate_payload_interlocks()
        ok, msg = request_drop(
            self.payload_gate,
            values,
            in_site=self._in_site(),
        )
        if ok:
            self.drop_countdown = COUNTDOWN_S
            self.events.append(
                f"GATE: Drop package: crew-authorized release countdown {COUNTDOWN_S} s. "
                "Inhibit remains available."
            )
        else:
            self.events.append(f"GATE: {msg}")
        return ok, msg

    def attempt_payload_release(self) -> tuple[bool, str]:
        values = self.evaluate_payload_interlocks()
        ok, msg = attempt_release(self.payload_gate, values)
        self.drop_countdown = None
        self.last_latch = self.payload_gate.last_latch
        self.payload_remaining = self.payload_gate.payload_remaining
        self.release_count = self.payload_gate.release_count
        self.fault_locked = self.payload_gate.fault_locked
        self.last_result = self.payload_gate.last_result
        self.last_result_kind = self.payload_gate.last_result_kind
        if ok:
            self.events.append(
                f"GATE: Release {self.release_count}: cell released, latch {self.last_latch}, "
                f"mass {self.ac_mass} kg, CG {self.ac_cg:.2f} m."
            )
        else:
            self.events.append(f"GATE: {msg}")
        return ok, msg

    def inhibit_payload_release(self) -> tuple[bool, str]:
        ok, msg = inhibit_release(self.payload_gate)
        self.inhibited = self.payload_gate.inhibited
        self.drop_countdown = self.payload_gate.drop_countdown
        self.last_result = self.payload_gate.last_result
        self.last_result_kind = self.payload_gate.last_result_kind
        self.events.append(f"GATE: {msg}")
        return ok, msg

    def toggle_payload_bay(self) -> str:
        msg = toggle_bay(self.payload_gate)
        self.bay_open = self.payload_gate.bay_open
        self.events.append(f"GATE: {msg}.")
        return msg

    # ------------------------------------------------------------------
    # Damage / threat (mirrors simulator damage + missile logic)
    # ------------------------------------------------------------------
    def assess_impact(self, is_brain: bool = True) -> DamageResult:
        platform = PlatformState(
            x=self.ac_x,
            y=self.ac_y,
            alt=self.ac_alt,
            speed=self.ac_speed,
            id=self.brain_id if is_brain else None,
        )
        base = (
            (BASE_TYPES[self.flight.base_type]["x"], BASE_TYPES[self.flight.base_type]["y"])
            if is_brain else None
        )
        return assess_impact(
            platform,
            is_brain=is_brain,
            base=base,
            home=HOME,
            hit_count=self.hit_count,
            sim_time_s=self.flight.t,
        )

    def apply_missile_damage(self, is_brain: bool = True) -> DamageResult | None:
        """Apply impact damage to brain or a drone. Returns the result."""
        result = self.assess_impact(is_brain=is_brain)
        self.hit_count += 1
        self.hit = True
        if is_brain:
            new_damage = combine_damage(self.damage, result)
            self.damage = new_damage
            self.flight.damage = new_damage
            level = new_damage.level
            self.events.append(
                f"DAMAGE: {level} impact at {result.point} "
                f"(severity {result.severity * 100:.0f} %, "
                f"recovery probability {result.recovery * 100:.0f} %) -> "
                f"{'attempting return to base' if result.can_recover else 'base unreachable'}."
            )
            if result.can_recover:
                self.rtb = True
                self.mode = "AUTONOMOUS"
                self.flight.rtb = True
                self.flight.mode = "AUTONOMOUS"
            else:
                self.forced_down = True
                self.flight.forced_down = True
                self.flight.phase = PHASE_FORCED_LANDING
                self.phase = PHASE_FORCED_LANDING
                self.events.append(
                    f"DAMAGE: Aircraft forced down in empty terrain: recovery probability "
                    f"{result.recovery * 100:.0f} % after a {level.lower()} impact. "
                    "Recovery beacon active."
                )
        return result

    def spawn_missile(self) -> None:
        """Spawn an inbound missile track targeting brain or a drone."""
        # We keep a simple counter; reuse threat model's spawn signature.
        self.missile_active = True
        self.missile_x = self.ac_x
        self.missile_y = self.ac_y
        self.missile_hdg = self.ac_hdg
        self.defence_polled = False
        self.events.append(
            f"THREAT: Simulated inbound missile track at {self.flight.t:.0f} s, "
            f"target CS-01. Defensive only: interceptor and autonomous escort screening available."
        )

    def launch_interceptor(self, automatic: bool = False) -> bool:
        """Launch a defensive interceptor from the nearest drone or brain."""
        drone_dicts = [
            {
                "id": d.id,
                "x": d.x,
                "y": d.y,
                "status": d.status,
                "decoy": d.decoy,
                "interceptors": d.interceptors,
            }
            for d in self.drones
        ]
        ok = launch_interceptor(
            self._threat_model(),
            drone_dicts,
            brain_x=self.ac_x,
            brain_y=self.ac_y,
            automatic=automatic,
            now_s=self.flight.t,
        )
        if ok:
            # Consume one interceptor from the nearest carrier
            carriers = sorted(
                (d for d in self.drones if d.interceptors > 0),
                key=lambda d: _dist(d.x, d.y, self.missile_x, self.missile_y),
            )
            if carriers:
                carriers[0].interceptors -= 1
                self.interceptor_x = carriers[0].x
                self.interceptor_y = carriers[0].y
                self.interceptor_active = True
            elif self.brain_interceptors > 0:
                self.brain_interceptors -= 1
                self.interceptor_x = self.ac_x
                self.interceptor_y = self.ac_y
                self.interceptor_active = True
            self.events.append(
                f"THREAT: {'Automatic' if automatic else 'Manual'} defensive launch: interceptor away."
            )
        return ok

    def step_interceptor(self) -> list[str]:
        """Advance interceptor one step; defeat missile at < 45 m."""
        # Simplified proximity check using brain state
        events: list[str] = []
        if not self.interceptor_active or not self.missile_active:
            return events
        d = _dist(self.interceptor_x, self.interceptor_y, self.missile_x, self.missile_y)
        if d < 45.0:
            self.interceptor_active = False
            self.missile_active = False
            events.append(
                "THREAT: Defensive interceptor defeated the inbound threat. Brain aircraft survived."
            )
        return events

    def eject_cockpit(self, reason: str) -> None:
        if self.cockpit_ejected:
            return
        self.cockpit_ejected = True
        self.mode = "AUTONOMOUS"
        self.evade_timer = max(self.evade_timer, 8.0)
        self.events.append(
            f"CREW: Cockpit ejection: {reason}. Crew capsule launched; the aircraft continues autonomously."
        )

    # ------------------------------------------------------------------
    # Swarm management
    # ------------------------------------------------------------------
    def add_drone(self, task: str = "ESCORT") -> str | None:
        if len(self.drones) >= 6:
            return None
        drone_id = add_drone(
            self._swarm_ai_model(),
            brain_x=self.ac_x,
            brain_y=self.ac_y,
            brain_hdg=self.ac_hdg,
        )
        if drone_id is None:
            return None
        # Sync back
        new_drone = DroneRecord(
            id=drone_id,
            x=self.ac_x,
            y=self.ac_y,
            hdg=self.ac_hdg,
            task=task,
            decoy=True,
            interceptors=4,
            status="ACTIVE",
            ai="AI: joining formation",
            alt=1200.0,
            recovering=False,
        )
        self.drones.append(new_drone)
        self.events.append(
            f"SWARM: {drone_id} joined the swarm with its own AI. "
            "Release authority remains with the crew."
        )
        return drone_id

    def remove_drone(self) -> str | None:
        if len(self.drones) <= 1:
            return None
        removed = self.drones.pop()
        self.events.append(f"SWARM: {removed.id} left the swarm.")
        return removed.id

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _in_site(self) -> bool:
        return math.hypot(self.ac_x - SITE_A["x"], self.ac_y - SITE_A["y"]) <= SITE_A["r"]

    def _drones_near_site(self) -> bool:
        return any(
            math.hypot(d.x - SITE_A["x"], d.y - SITE_A["y"]) < 90.0 for d in self.drones
        )

    def _swarm_ai_model(self):
        # Build a lightweight swarm AI model from brain state for step_swarm_ai.
        # We reuse the module-level function by constructing a transient object.
        class _Tmp:
            pass

        tmp = _Tmp()
        tmp.drones = [
            _DroneLike(d) for d in self.drones
        ]
        tmp.drone_counter = self.drone_counter
        tmp.link = self.link
        tmp.mode = self.mode
        tmp.missile_active = self.missile_active
        tmp.missile_x = self.missile_x
        tmp.missile_y = self.missile_y
        tmp.min_sep = self.min_sep
        tmp.conflict = self.conflict
        tmp.conflict_timer = self.conflict_timer
        tmp.conflict_announced = self.conflict_announced
        return tmp

    def _threat_model(self):
        class _Tmp:
            pass

        tmp = _Tmp()
        tmp.missile = _MissileLike(
            active=self.missile_active,
            x=self.missile_x,
            y=self.missile_y,
            hdg=self.missile_hdg,
            speed=250.0,
            target="BRAIN",
            target_id="",
            range=999.0,
            tti=0.0,
            decoyed=False,
            defeated_at=None,
            terminal_evaluated=False,
            miss_distance=0.0,
            missed=False,
            close_time=0.0,
        )
        tmp.interceptor = _InterceptorLike(
            active=self.interceptor_active,
            x=self.interceptor_x,
            y=self.interceptor_y,
            hdg=0.0,
            speed=380.0,
            launcher="",
            size=9.5,
            defeated_at=None,
        )
        tmp.auto_intercept = self.auto_intercept
        tmp.intercept_at = self.intercept_at
        tmp.brain_interceptors = self.brain_interceptors
        tmp.evade_timer = self.evade_timer
        tmp.hit = self.hit
        tmp.defence_polled = self.defence_polled
        tmp.cockpit_ejected = self.cockpit_ejected
        tmp.__dict__["ac_speed"] = self.ac_speed
        return tmp

    def summary(self) -> dict[str, Any]:
        data = {
            "project": PROJECT_ID,
            "brain_id": self.brain_id,
            "authority": self._authority,
            "phase": self.phase,
            "mode": self.mode,
            "release_authority": RELEASE_AUTHORITY,
            "payload_gate_interlocks": len(PAYLOAD_GATE_INTERLOCKS),
            "drones": len(self.drones),
            "payload_remaining": self.payload_remaining,
            "release_count": self.release_count,
            "last_latch": self.last_latch,
            "damage_level": self.damage.level,
            "hit": self.hit,
            "missile_active": self.missile_active,
            "interceptor_active": self.interceptor_active,
            "swarm_tasks": SWARM_TASKS,
            "min_separation_m": round(self.min_sep, 2),
            "min_separation_limit_m": MIN_SEPARATION_M,
        }
        return data


class _DroneLike:
    def __init__(self, d: DroneRecord) -> None:
        self.id = d.id
        self.x = d.x
        self.y = d.y
        self.hdg = d.hdg
        self.task = d.task
        self.decoy = d.decoy
        self.interceptors = d.interceptors
        self.status = d.status
        self.ai = d.ai
        self.alt = d.alt
        self.recovering = d.recovering
        self.damage_level = d.damage_level
        self.control_factor = d.control_factor
        self.thrust_factor = d.thrust_factor
        self.descent = d.descent


class _MissileLike:
    def __init__(self, **kwargs: Any) -> None:
        for k, v in kwargs.items():
            setattr(self, k, v)


class _InterceptorLike:
    def __init__(self, **kwargs: Any) -> None:
        for k, v in kwargs.items():
            setattr(self, k, v)


class PayloadGateAdapter:
    """Thin adapter wrapping payload_gate.PayloadGateModel for the brain."""

    def __init__(self) -> None:
        self.model = make_cells(CELL_COUNT, CELLS_LOADED)
        # Expose fields used by brain and simulator UI.
        self.cells = self.model
        self.active_cell = 0
        self.payload_remaining = CELLS_LOADED
        self.release_count = 0
        self.last_latch = "--"
        self.drop_countdown = None
        self.inhibited = False
        self.fault_locked = False
        self.last_result = "Gate idle. Payload release requires a surveyed friendly site, crew authority and all 11 interlocks."
        self.last_result_kind = ""
        self.bay_open = False
        self.area_clear_timer = 0.0
