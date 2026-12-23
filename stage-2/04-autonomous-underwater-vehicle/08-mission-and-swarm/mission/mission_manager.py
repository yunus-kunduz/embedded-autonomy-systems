"""Project 04 mission state machine reference (SM-MIS-001).

This is a host-reference decision model, not flight software. It enforces the
mission sequence, the emergency path and the rule that a payload action is only
possible in the payload-hold state under operator authority.
"""

from __future__ import annotations

from dataclasses import dataclass, field

STATES: tuple[str, ...] = (
    "PRELAUNCH",
    "DESCENT",
    "TRANSIT",
    "MISSION",
    "PAYLOAD_HOLD",
    "ASCENT",
    "SURFACE",
    "RECOVERY",
    "EMERGENCY",
    "TERMINATED",
)

TRANSITIONS: dict[tuple[str, str], str] = {
    ("PRELAUNCH", "DESCENT"): "launch_confirmed",
    ("DESCENT", "TRANSIT"): "working_depth_reached",
    ("TRANSIT", "MISSION"): "survey_start",
    ("MISSION", "PAYLOAD_HOLD"): "site_reached_and_approved",
    ("PAYLOAD_HOLD", "MISSION"): "payload_complete",
    ("MISSION", "ASCENT"): "mission_complete_or_energy_limit",
    ("ASCENT", "SURFACE"): "surface_reached",
    ("SURFACE", "RECOVERY"): "support_vessel_ready",
    ("RECOVERY", "TERMINATED"): "power_off",
    ("EMERGENCY", "SURFACE"): "ascent_complete",
    ("EMERGENCY", "TERMINATED"): "unrecoverable",
}

GLOBAL_TRANSITIONS: dict[str, str] = {
    "safety_ascent": "EMERGENCY",
    "operator_abort": "TERMINATED",
}

ASCENT_CAPABLE: frozenset[str] = frozenset(
    {"DESCENT", "TRANSIT", "MISSION", "PAYLOAD_HOLD", "ASCENT"}
)


@dataclass
class MissionManager:
    state: str = "PRELAUNCH"
    history: list[tuple[str, str, str]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.state not in STATES:
            raise ValueError(f"unknown mission state {self.state!r}")

    def fire(self, event: str) -> str:
        if event in GLOBAL_TRANSITIONS:
            return self._go(GLOBAL_TRANSITIONS[event], event)
        for (source, destination), name in TRANSITIONS.items():
            if source == self.state and name == event:
                return self._go(destination, event)
        raise ValueError(f"event {event!r} is not allowed in {self.state}")

    def _go(self, destination: str, event: str) -> str:
        self.history.append((self.state, event, destination))
        self.state = destination
        return self.state

    def allowed_events(self) -> list[str]:
        local = sorted(name for (source, _), name in TRANSITIONS.items() if source == self.state)
        return local + sorted(GLOBAL_TRANSITIONS)

    def payload_action_allowed(self) -> bool:
        return self.state == "PAYLOAD_HOLD"

    def ascent_available(self) -> bool:
        return self.state in ASCENT_CAPABLE or self.state == "EMERGENCY"

    def summary(self) -> dict[str, object]:
        return {
            "state": self.state,
            "allowed_events": self.allowed_events(),
            "payload_action_allowed": self.payload_action_allowed(),
            "ascent_available": self.ascent_available(),
            "history": [list(item) for item in self.history],
        }
