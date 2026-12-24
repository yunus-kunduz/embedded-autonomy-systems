"""Project 04 AUV safety monitor.

Host-reference Python mirror of the simplified independent safety path at
docs/simulator/auv/index.html:

* Dry-hull leak detection -> thrusters disabled, payload locked, emergency ascent.
* Over-depth protection (independent limit at 110 m) -> descent stopped, ascent commanded.
* Emergency ascent to surface (depth <= 1 m) -> SURFACE phase, beacon active.
* Motor enable line (cut on leak).
"""

from __future__ import annotations

from dataclasses import dataclass

OVERDEPTH_LIMIT_M: float = 110.0
SURFACE_DEPTH_M: float = 1.0


@dataclass
class SafetyState:
    leak: bool = False
    leak_handled: bool = False
    overdepth_handled: bool = False
    motor_enabled: bool = True
    ascent_cmd: bool = False
    phase: str = "SURFACE"  # SURFACE | EMERGENCY


def step_safety(
    safety: SafetyState,
    *,
    depth_m: float,
    temp_c: float,
    battery_wh: float,
) -> list[str]:
    """Evaluate the independent safety monitor. Returns log event strings."""

    events: list[str] = []

    if safety.leak and not safety.leak_handled:
        safety.leak_handled = True
        safety.motor_enabled = False
        safety.ascent_cmd = True
        safety.phase = "EMERGENCY"
        events.append(
            "SAFETY: Leak detected: thrusters disabled, payload locked, emergency ascent commanded."
        )

    if depth_m > OVERDEPTH_LIMIT_M and not safety.overdepth_handled:
        safety.overdepth_handled = True
        safety.ascent_cmd = True
        events.append(f"SAFETY: Over-depth at {depth_m:.0f} m: descent stopped, ascent commanded.")

    if safety.ascent_cmd and depth_m > SURFACE_DEPTH_M:
        safety.phase = "EMERGENCY"

    if safety.ascent_cmd and depth_m <= SURFACE_DEPTH_M:
        safety.phase = "SURFACE"
        safety.ascent_cmd = False
        safety.leak = False
        safety.leak_handled = False
        safety.overdepth_handled = False
        events.append("SAFETY: Surfaced. Beacon and recovery procedure active.")

    return events
