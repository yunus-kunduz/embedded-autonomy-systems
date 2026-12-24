"""Project 05 USV safety monitor.

Host-reference Python mirror of the simplified independent safety path at
docs/simulator/usv/index.html:

* Leak / flooding detection -> thrusters disabled, payload locked, return-home.
* Grounding / draft-limit protection -> stop, avoid, return-home.
* Emergency return-home to surface/beacon.
* Motor enable line (cut on leak).
"""

from __future__ import annotations

from dataclasses import dataclass

GROUNDING_LIMIT_M: float = 0.55  # draft with appendages
SAFE_DRAFT_MARGIN_M: float = 0.20


@dataclass
class SafetyState:
    leak: bool = False
    leak_handled: bool = False
    grounding_handled: bool = False
    motor_enabled: bool = True
    return_home_cmd: bool = False
    phase: str = "SURFACE"  # SURFACE | EMERGENCY


def step_safety(
    safety: SafetyState,
    *,
    depth_m: float,
    draft_m: float,
    temp_c: float,
    battery_wh: float,
) -> list[str]:
    """Evaluate the independent safety monitor. Returns log event strings."""

    events: list[str] = []

    if safety.leak and not safety.leak_handled:
        safety.leak_handled = True
        safety.motor_enabled = False
        safety.return_home_cmd = True
        safety.phase = "EMERGENCY"
        events.append(
            "SAFETY: Leak / flooding detected: thrusters disabled, payload locked, return-home commanded."
        )

    if depth_m < draft_m + SAFE_DRAFT_MARGIN_M and not safety.grounding_handled:
        safety.grounding_handled = True
        safety.return_home_cmd = True
        events.append(
            f"SAFETY: Draft limit at {depth_m:.2f} m: stop, avoid, return-home commanded."
        )

    if safety.return_home_cmd and safety.phase != "EMERGENCY":
        safety.phase = "EMERGENCY"

    return events
