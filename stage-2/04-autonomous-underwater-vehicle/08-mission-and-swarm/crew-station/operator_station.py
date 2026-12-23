"""Project 04 operator station reference (P8).

Host-reference model of the ground-station display, alerts, payload approval and
crew commands for the AUV. It is not the flight software and it has no actuator
path: it represents operator authority and the visible state of the vehicle.
"""

from __future__ import annotations

from dataclasses import dataclass

DISPLAY_FIELDS: tuple[str, ...] = (
    "depth_m",
    "heading_deg",
    "speed_mps",
    "battery_pct",
    "link_quality",
    "payload_available",
    "mission_state",
    "alert",
)

ALERT_PRIORITY: tuple[str, ...] = ("LEAK", "DEPTH", "NAV", "BATTERY", "LINK", "PAYLOAD", "INFO")

DEFAULT_APPROVAL_WINDOW_S = 30.0
DEFAULT_STALE_AFTER_S = 2.0
OVERDEPTH_ALERT_M = 100.0
LOW_BATTERY_PCT = 20.0
LOW_LINK = 0.3


@dataclass(frozen=True)
class Telemetry:
    timestamp_s: float
    depth_m: float
    heading_deg: float
    speed_mps: float
    battery_pct: float
    link_quality: float
    payload_available: int
    mission_state: str
    leak: bool = False

    def __post_init__(self) -> None:
        if self.depth_m < 0:
            raise ValueError("depth must be non-negative")
        if not 0.0 <= self.battery_pct <= 100.0:
            raise ValueError("battery must be 0..100")
        if not 0.0 <= self.link_quality <= 1.0:
            raise ValueError("link must be 0..1")
        if self.payload_available < 0:
            raise ValueError("payload must be non-negative")

    def as_dict(self) -> dict[str, object]:
        return {
            "depth_m": round(self.depth_m, 2),
            "heading_deg": round(self.heading_deg, 1),
            "speed_mps": round(self.speed_mps, 2),
            "battery_pct": round(self.battery_pct, 1),
            "link_quality": round(self.link_quality, 3),
            "payload_available": self.payload_available,
            "mission_state": self.mission_state,
            "leak": self.leak,
        }


@dataclass
class OperatorStation:
    approval_window_s: float = DEFAULT_APPROVAL_WINDOW_S
    stale_after_s: float = DEFAULT_STALE_AFTER_S
    telemetry: Telemetry | None = None
    payload_request_s: float | None = None
    payload_inhibited: bool = False
    ascent_commanded: bool = False
    aborted: bool = False

    # -- telemetry -----------------------------------------------------
    def update_telemetry(self, telemetry: Telemetry) -> None:
        if self.telemetry is not None and telemetry.timestamp_s < self.telemetry.timestamp_s:
            raise ValueError("telemetry timestamp went backwards")
        self.telemetry = telemetry

    def is_stale(self, now_s: float) -> bool:
        if self.telemetry is None:
            return True
        return now_s - self.telemetry.timestamp_s > self.stale_after_s

    # -- alerts --------------------------------------------------------
    def alerts(self, now_s: float) -> list[dict[str, object]]:
        found: list[dict[str, object]] = []
        if self.is_stale(now_s):
            found.append({"code": "NAV", "severity": "WARNING", "text": "Telemetry stale"})
            return found
        assert self.telemetry is not None
        t = self.telemetry
        if t.leak:
            found.append({"code": "LEAK", "severity": "CRITICAL", "text": "Leak detected: ascent"})
        if t.depth_m > OVERDEPTH_ALERT_M:
            found.append({"code": "DEPTH", "severity": "CRITICAL", "text": "Over-depth alert"})
        if t.battery_pct < LOW_BATTERY_PCT:
            found.append({"code": "BATTERY", "severity": "WARNING", "text": "Battery reserve"})
        if t.link_quality < LOW_LINK:
            found.append({"code": "LINK", "severity": "WARNING", "text": "Link degraded"})
        if t.payload_available == 0:
            found.append({"code": "PAYLOAD", "severity": "INFO", "text": "Payload empty"})
        found.sort(key=lambda item: ALERT_PRIORITY.index(str(item["code"])))
        return found

    # -- payload authority ---------------------------------------------
    def request_payload(self, now_s: float) -> str:
        if self.is_stale(now_s) or self.telemetry is None:
            return "DENIED_STALE"
        if self.payload_inhibited:
            return "DENIED_INHIBITED"
        if self.telemetry.payload_available < 1:
            return "DENIED_NO_PAYLOAD"
        self.payload_request_s = now_s
        return "REQUESTED"

    def approve_payload(self, now_s: float) -> str:
        if self.payload_inhibited:
            self.payload_request_s = None
            return "DENIED_INHIBITED"
        if self.payload_request_s is None:
            return "DENIED_NO_REQUEST"
        if self.is_stale(now_s):
            self.payload_request_s = None
            return "DENIED_STALE"
        if now_s - self.payload_request_s > self.approval_window_s:
            self.payload_request_s = None
            return "DENIED_EXPIRED"
        self.payload_request_s = None
        return "APPROVED"

    def inhibit_payload(self) -> None:
        self.payload_inhibited = True
        self.payload_request_s = None

    def clear_inhibit(self) -> None:
        self.payload_inhibited = False

    def approval_remaining_s(self, now_s: float) -> float:
        if self.payload_request_s is None:
            return 0.0
        return max(0.0, self.approval_window_s - (now_s - self.payload_request_s))

    # -- crew commands -------------------------------------------------
    def command_ascent(self) -> str:
        self.ascent_commanded = True
        return "ASCENT_COMMANDED"

    def abort(self) -> str:
        self.aborted = True
        self.ascent_commanded = True
        return "ABORT_LATCHED"

    # -- rendering -----------------------------------------------------
    def status(self, now_s: float) -> dict[str, object]:
        data: dict[str, object] = {field: "N/A" for field in DISPLAY_FIELDS}
        if self.telemetry is not None:
            data.update(self.telemetry.as_dict())
        alerts = self.alerts(now_s)
        data["alert"] = alerts[0]["text"] if alerts else "NONE"
        data["alerts"] = alerts
        data["stale"] = self.is_stale(now_s)
        data["payload_inhibited"] = self.payload_inhibited
        data["approval_pending"] = self.payload_request_s is not None
        data["approval_remaining_s"] = round(self.approval_remaining_s(now_s), 2)
        data["ascent_commanded"] = self.ascent_commanded
        data["aborted"] = self.aborted
        return data
