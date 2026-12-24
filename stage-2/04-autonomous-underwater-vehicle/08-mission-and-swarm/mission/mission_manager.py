"""Project 04 mission state machine reference (SM-MIS-001).

Host-reference decision model mirroring the AUV simulator phases at
docs/simulator/auv/index.html:

Phases: SURFACE -> DIVING -> WORKING -> EMERGENCY.
Global: any phase -> EMERGENCY on safety_ascent; any phase -> TERMINATED on
operator_abort. A payload action is only possible in WORKING at the surveyed
site under operator authority (enforced by the payload gate).
"""

from __future__ import annotations

from dataclasses import dataclass, field

STATES: tuple[str, ...] = (
    "SURFACE",
    "DIVING",
    "WORKING",
    "EMERGENCY",
    "TERMINATED",
)

TRANSITIONS: dict[tuple[str, str], str] = {
    ("SURFACE", "DIVING"): "launch_confirmed",
    ("DIVING", "WORKING"): "working_depth_reached",
    ("WORKING", "SURFACE"): "ascent_complete",
    ("EMERGENCY", "SURFACE"): "ascent_complete",
}

GLOBAL_TRANSITIONS: dict[str, str] = {
    "safety_ascent": "EMERGENCY",
    "operator_abort": "TERMINATED",
}

ASCENT_CAPABLE: frozenset[str] = frozenset({"DIVING", "WORKING", "ASCENT", "EMERGENCY"})


@dataclass
class MissionManager:
    state: str = "SURFACE"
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
        return self.state == "WORKING"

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
