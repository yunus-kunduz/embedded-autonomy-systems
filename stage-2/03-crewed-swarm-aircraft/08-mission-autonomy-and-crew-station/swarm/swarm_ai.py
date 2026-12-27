"""Project 03 swarm AI model.

Mirrors the host-reference simulator swarm logic in
docs/simulator/aircraft/index.html:

- Drone statuses: ACTIVE, DAMAGED, CRITICAL, DOWN, LOST_LINK.
- Damaged drones return home (recovering) or ditch in empty terrain.
- DOWN drones have no control authority and stay listed/drawn in red.
- Tasks: ESCORT, RELAY, MAP, INSPECT, HANDOFF.
- Minimum 50 m separation with the brain; break-safe advisory.
- Decoy screening diverts inbound threats from the brain.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Final

MIN_SEPARATION_M: Final[float] = 50.0
HOME: Final[tuple[float, float]] = (380.0, 1950.0)
RELAY: Final[tuple[float, float]] = (2250.0, 760.0)
MAPPING: Final[tuple[float, float]] = (1750.0, 1820.0)
WORLD_W: Final[float] = 4000.0
WORLD_H: Final[float] = 2600.0

SWARM_TASKS: Final[list[str]] = ["ESCORT", "RELAY", "MAP", "INSPECT", "HANDOFF"]


def _wrap_angle(a: float) -> float:
    while a > math.pi:
        a -= 2.0 * math.pi
    while a < -math.pi:
        a += 2.0 * math.pi
    return a


def _dist(a_x: float, a_y: float, b_x: float, b_y: float) -> float:
    return math.hypot(a_x - b_x, a_y - b_y)


@dataclass
class DroneState:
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


@dataclass
class SwarmAIModel:
    drones: list[DroneState] = field(default_factory=list)
    drone_counter: int = 3
    link: float = 0.98
    mode: str = "AUTONOMOUS"
    missile_active: bool = False
    missile_x: float = 0.0
    missile_y: float = 0.0
    min_sep: float = 999.0
    conflict: bool = False
    conflict_timer: float = 0.0
    conflict_announced: bool = False
    missile_hdg: float = 0.0


def make_drones(count: int = 3, home: tuple[float, float] = HOME) -> list[DroneState]:
    drones: list[DroneState] = []
    offsets = [(-90, -70), (-90, 70), (-180, 0)]
    for i in range(count):
        ox, oy = offsets[i] if i < len(offsets) else (0.0, 0.0)
        drones.append(
            DroneState(
                id=f"SW-{i + 1:02d}",
                x=home[0] + ox,
                y=home[1] + oy,
                hdg=0.0,
                task="ESCORT",
                decoy=True,
                interceptors=4,
                status="ACTIVE",
                ai="AI: boot",
                alt=1200.0,
                recovering=False,
            )
        )
    return drones


def add_drone(model: SwarmAIModel, brain_x: float, brain_y: float, brain_hdg: float) -> str | None:
    if len(model.drones) >= 6:
        return None
    model.drone_counter += 1
    drone_id = f"SW-{model.drone_counter:02d}"
    angle = (len(model.drones) / 6.0) * math.pi * 2
    model.drones.append(
        DroneState(
            id=drone_id,
            x=brain_x + math.cos(angle) * 140.0,
            y=brain_y + math.sin(angle) * 140.0,
            hdg=brain_hdg,
            task="ESCORT",
            decoy=True,
            interceptors=4,
            status="ACTIVE",
            ai="AI: joining formation",
            alt=1200.0,
            recovering=False,
        )
    )
    return drone_id


def remove_drone(model: SwarmAIModel) -> str | None:
    if len(model.drones) <= 1:
        return None
    removed = model.drones.pop()
    return removed.id


def steer_drone(
    drone: DroneState, target_x: float, target_y: float, speed: float, dt: float
) -> None:
    desired = math.atan2(target_y - drone.y, target_x - drone.x)
    drone.hdg = _wrap_angle(drone.hdg + _wrap_angle(desired - drone.hdg) * 1.2 * dt)
    d = _dist(drone.x, drone.y, target_x, target_y)
    v = 0.0 if d < 30.0 else speed
    drone.x += math.cos(drone.hdg) * v * dt
    drone.y += math.sin(drone.hdg) * v * dt
    drone.x = max(20.0, min(WORLD_W - 20.0, drone.x))
    drone.y = max(20.0, min(WORLD_H - 20.0, drone.y))


def step_swarm_ai(
    model: SwarmAIModel,
    brain_x: float,
    brain_y: float,
    brain_hdg: float,
    *,
    dt: float,
) -> list[str]:
    """Advance swarm AI one step. Returns log event strings."""
    events: list[str] = []

    for drone in model.drones:
        target = (drone.x, drone.y)
        decision = ""

        if drone.status == "DOWN":
            drone.ai = "AI: down · no control authority"
            continue
        if drone.damage_level != "NONE":
            drone.alt = max(0.0, drone.alt + drone.descent * dt)
            if drone.alt <= 0.0:
                drone.status = "DOWN"
                drone.ai = "AI: forced down"
                events.append(
                    f"SWARM: {drone.id} forced down in empty terrain; recovery beacon active."
                )
                continue
            if drone.recovering:
                drone.ai = f"AI: {drone.damage_level} damage → returning home"
                steer_drone(drone, HOME[0], HOME[1], 38.0 * drone.control_factor, dt)
            else:
                drone.ai = f"AI: {drone.damage_level} damage → ditching in empty terrain"
                steer_drone(drone, drone.x - 40.0, drone.y + 40.0, 18.0, dt)
            continue
        if model.link < 0.2:
            drone.status = "LOST_LINK"
            target = HOME
            decision = "AI: lost link → own return-home plan; brain handover not required"
        else:
            drone.status = "ACTIVE" if drone.decoy else "DECOY_SPENT"
            screeners = sorted(
                (d for d in model.drones if d.decoy and d.status == "ACTIVE"),
                key=lambda d: _dist(d.x, d.y, model.missile_x, model.missile_y),
            )
            if model.missile_active and drone.decoy and drone.status == "ACTIVE":
                if screeners and drone.id == screeners[0].id:
                    target = (
                        model.missile_x
                        + math.cos(model.missile_hdg if hasattr(model, "missile_hdg") else 0.0)
                        * 130.0,
                        model.missile_y
                        + math.sin(model.missile_hdg if hasattr(model, "missile_hdg") else 0.0)
                        * 130.0,
                    )
                    decision = f"AI: THREAT PRIORITY · intercept missile · {drone.task} suspended"
                else:
                    threat_bearing = math.atan2(
                        model.missile_y - brain_y, model.missile_x - brain_x
                    )
                    target = (
                        brain_x + math.cos(threat_bearing) * 260.0,
                        brain_y + math.sin(threat_bearing) * 260.0,
                    )
                    decision = f"AI: THREAT PRIORITY · screen brain · {drone.task} suspended"
            elif drone.task == "ESCORT":
                spread = ((model.drones.index(drone) % 3) - 1) * 85.0
                perp = brain_hdg + math.pi / 2.0
                target = (
                    brain_x + math.cos(brain_hdg) * 180.0 + math.cos(perp) * spread,
                    brain_y + math.sin(brain_hdg) * 180.0 + math.sin(perp) * spread,
                )
                decision = (
                    f"AI: forward screen · brain {int((brain_hdg * 180 / math.pi + 90) % 360):03d}° "
                    f"· slot {model.drones.index(drone) % 3} · formation hold"
                )
            elif drone.task == "RELAY":
                relay = RELAY
                if _dist(relay[0], relay[1], brain_x, brain_y) > 800.0:
                    relay = (
                        relay[0] + (brain_x - relay[0]) * 0.3,
                        relay[1] + (brain_y - relay[1]) * 0.3,
                    )
                target = relay
                decision = (
                    f"AI: relay orbit · link {int(model.link * 100)}% · "
                    f"brain tracked {int(_dist(drone.x, drone.y, brain_x, brain_y))} m"
                )
            elif drone.task == "MAP":
                target = MAPPING
                if _dist(MAPPING[0], MAPPING[1], brain_x, brain_y) > 900.0:
                    target = (
                        MAPPING[0] + (brain_x - MAPPING[0]) * 0.4,
                        MAPPING[1] + (brain_y - MAPPING[1]) * 0.4,
                    )
                decision = (
                    f"AI: survey pattern · quality {int(model.link * 100)}% · "
                    f"separation {int(_dist(drone.x, drone.y, brain_x, brain_y))} m"
                )
            elif drone.task == "INSPECT":
                target = (
                    brain_x + math.cos(brain_hdg + 0.8) * 220.0,
                    brain_y + math.sin(brain_hdg + 0.8) * 220.0,
                )
                decision = (
                    f"AI: inspect corridor · brain heading "
                    f"{int((brain_hdg * 180 / math.pi + 90) % 360):03d}°"
                )
            else:  # HANDOFF
                target = (3050.0, 1050.0)  # SITE-A
                decision = (
                    f"AI: payload hand-off station · no release authority · "
                    f"clearance {int(_dist(drone.x, drone.y, 3050.0, 1050.0))} m"
                )

            if (
                not (model.missile_active and drone.decoy)
                and _dist(drone.x, drone.y, brain_x, brain_y) < 60.0
            ):
                target = (
                    drone.x + (drone.x - brain_x) * 2.0,
                    drone.y + (drone.y - brain_y) * 2.0,
                )
                decision = "AI: yield · minimum separation with brain"

        drone.ai = decision
        steer_drone(
            drone,
            target[0],
            target[1],
            88.0 if (model.missile_active and drone.decoy) else 64.0,
            dt,
        )

    # Minimum separation across all nodes.
    nodes = [(brain_x, brain_y)] + [(d.x, d.y) for d in model.drones]
    min_sep = math.inf
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            min_sep = min(min_sep, _dist(nodes[i][0], nodes[i][1], nodes[j][0], nodes[j][1]))
    model.min_sep = min_sep if min_sep != math.inf else 999.0
    model.conflict = model.min_sep < MIN_SEPARATION_M
    if model.conflict:
        model.conflict_timer += dt
        if model.conflict_timer > 3.0 and not model.conflict_announced:
            model.conflict_announced = True
            events.append(
                f"SEP: Separation conflict: {model.min_sep:.0f} m below the 50 m limit. Break-safe advised."
            )
    else:
        model.conflict_timer = 0.0
        model.conflict_announced = False

    return events
