"""Project 03 damage assessment model.

Mirrors the host-reference simulator in docs/simulator/aircraft/index.html:
shared assessImpact for crewed brain (CS-01) and uncrewed swarm aircraft.

Impact point, severity (speed + criticality) and recovery probability
(remaining control authority, glide range to base/home, altitude).
Damage level is monotonic: RED never falls back to YELLOW.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Final

DAMAGE_RANK: Final[dict[str, int]] = {"NONE": 0, "YELLOW": 1, "RED": 2}

IMPACT_POINTS_BRAIN: Final[list[tuple[str, bool]]] = [
    ("right wing", False),
    ("left wing", False),
    ("engine nacelle", True),
    ("cockpit", True),
    ("payload bay", False),
    ("aft fuselage", False),
]

IMPACT_POINTS_DRONE: Final[list[tuple[str, bool]]] = [
    ("rotor", True),
    ("wing", False),
    ("battery bay", True),
    ("avionics", True),
    ("fuselage", False),
]


def _mulberry32(seed: int) -> Callable[[], float]:
    """Deterministic 32-bit PRNG, same sequence as the simulator JS."""

    def rng() -> float:
        nonlocal seed
        seed = (seed + 0x6D2B79F5) & 0xFFFFFFFF
        t = seed
        t = (t ^ ((t >> 15) & 0xFFFFFFFF)) * (t | 1)
        t &= 0xFFFFFFFF
        t ^= t + (((t ^ ((t >> 7) & 0xFFFFFFFF)) * 61) & 0xFFFFFFFF)
        t &= 0xFFFFFFFF
        return ((t ^ ((t >> 14) & 0xFFFFFFFF)) & 0xFFFFFFFF) / 4294967296.0

    return rng


@dataclass
class DamageResult:
    level: str
    point: str
    critical: bool
    severity: float
    control_factor: float
    thrust_factor: float
    descent: float
    recovery: float
    can_recover: bool


@dataclass
class PlatformState:
    x: float
    y: float
    alt: float
    speed: float
    id: str | None = None


@dataclass
class DamageState:
    level: str = "NONE"
    control_factor: float = 1.0
    thrust_factor: float = 1.0
    descent: float = 0.0
    # Flight-phase scales mirror the simulator damage state; kept on the
    # shared class so flight_phases does not need a second DamageState type.
    thrust_scale: float = 1.0
    turn_scale: float = 1.0
    fuel_leak: float = 0.0


def assess_impact(
    platform: PlatformState,
    *,
    is_brain: bool,
    base: tuple[float, float] | None = None,
    home: tuple[float, float] = (380.0, 1950.0),
    hit_count: int = 0,
    sim_time_s: float = 0.0,
) -> DamageResult:
    """Assess impact damage for brain or drone platform.

    Returns a DamageResult with level / point / severity / recovery /
    can_recover. Level is monotonic when combined with existing damage
    via combine_damage (caller responsibility).
    """
    points = IMPACT_POINTS_BRAIN if is_brain else IMPACT_POINTS_DRONE
    seed = (
        math.floor(sim_time_s * 1000)
        + (len(platform.id) * 37 if platform.id else 0)
        + hit_count * 131
    )
    rng = _mulberry32(seed & 0xFFFFFFFF)
    point, critical = points[math.floor(rng() * len(points)) % len(points)]
    severity_roll = rng()
    speed = platform.speed if is_brain else 60.0
    speed_factor = max(0.0, min(1.0, speed / 120.0))
    severity = max(
        0.0,
        min(1.0, severity_roll * 0.5 + (0.33 if critical else 0.12) + speed_factor * 0.15),
    )
    level = "RED" if severity >= 0.5 else "YELLOW"

    control_factor = 0.45 if level == "RED" else 0.78
    thrust_factor = 0.40 if level == "RED" else 0.75
    descent = -6.5 if level == "RED" else -2.2

    anchor = base if base is not None else home
    distance = math.hypot(platform.x - anchor[0], platform.y - anchor[1])
    alt = platform.alt if platform.alt else 1200.0
    glide = alt * 2.0 * control_factor
    recovery = 0.15 + 0.8 * max(0.0, min(1.0, glide / max(1.0, distance)))
    recovery *= control_factor
    if level == "RED":
        recovery *= 0.65
    if alt < 250.0:
        recovery *= 0.5
    recovery = max(0.02, min(0.95, recovery))
    can_recover = rng() < recovery

    return DamageResult(
        level=level,
        point=point,
        critical=critical,
        severity=severity,
        control_factor=control_factor,
        thrust_factor=thrust_factor,
        descent=descent,
        recovery=recovery,
        can_recover=can_recover,
    )


def combine_damage(existing: DamageState, result: DamageResult) -> DamageState:
    """Combine a new impact result with existing damage — monotonic (never RED->YELLOW)."""
    new_rank = DAMAGE_RANK[result.level]
    old_rank = DAMAGE_RANK[existing.level]
    level = (
        "RED"
        if new_rank >= old_rank and new_rank == DAMAGE_RANK["RED"]
        else ("YELLOW" if new_rank > old_rank else existing.level)
    )
    # Prefer the worse (higher rank) of the two for control/thrust/descent.
    if DAMAGE_RANK[result.level] >= DAMAGE_RANK[existing.level]:
        return DamageState(
            level=level,
            control_factor=result.control_factor,
            thrust_factor=result.thrust_factor,
            descent=result.descent,
        )
    return existing


def is_recoverable(level: str) -> bool:
    return level in ("NONE", "YELLOW")


def status_for_level(level: str) -> str:
    """Map damage level to drone status string used in the simulator."""
    if level == "RED":
        return "CRITICAL"
    if level == "YELLOW":
        return "DAMAGED"
    return "ACTIVE"
