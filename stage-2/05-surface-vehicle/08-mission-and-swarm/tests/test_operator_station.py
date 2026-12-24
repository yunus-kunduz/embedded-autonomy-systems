"""Operator station checks for Project 05 USV."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "crew-station"))

from operator_station import (  # noqa: E402
    DEFAULT_APPROVAL_WINDOW_S,
    DEFAULT_STALE_AFTER_S,
    DISPLAY_FIELDS,
    LOW_BATTERY_PCT,
    LOW_LINK,
    OperatorStation,
    Telemetry,
)


def _telemetry(t: float = 0.0, **overrides: object) -> Telemetry:
    values: dict[str, object] = {
        "timestamp_s": t,
        "x_m": 100.0,
        "y_m": 200.0,
        "heading_deg": 90.0,
        "speed_mps": 1.5,
        "battery_pct": 80.0,
        "link_quality": 0.9,
        "payload_available": 2,
        "mission_state": "WORKING",
    }
    values.update(overrides)
    return Telemetry(**values)  # type: ignore[arg-type]


def test_stale_telemetry_blocks_approval() -> None:
    station = OperatorStation()
    station.update_telemetry(_telemetry(0.0))
    assert station.request_payload(1.0) == "REQUESTED"
    assert station.approve_payload(10.0) == "DENIED_STALE"
    assert station.is_stale(10.0) is True


def test_two_step_approval_within_window() -> None:
    station = OperatorStation()
    station.update_telemetry(_telemetry(0.0))
    assert station.request_payload(0.0) == "REQUESTED"
    assert station.approval_remaining_s(10.0) == pytest.approx(20.0)
    station.update_telemetry(_telemetry(10.0))
    assert station.approve_payload(10.0) == "APPROVED"


def test_approval_expires() -> None:
    station = OperatorStation()
    station.update_telemetry(_telemetry(0.0))
    station.request_payload(0.0)
    station.update_telemetry(_telemetry(31.0))
    assert station.approve_payload(31.0) == "DENIED_EXPIRED"


def test_inhibit_blocks_and_clears() -> None:
    station = OperatorStation()
    station.update_telemetry(_telemetry(0.0))
    station.inhibit_payload()
    assert station.request_payload(0.0) == "DENIED_INHIBITED"
    station.clear_inhibit()
    assert station.request_payload(0.0) == "REQUESTED"
    station.inhibit_payload()
    station.update_telemetry(_telemetry(1.0))
    assert station.approve_payload(1.0) == "DENIED_INHIBITED"


def test_no_payload_or_no_request() -> None:
    station = OperatorStation()
    station.update_telemetry(_telemetry(0.0, payload_available=0))
    assert station.request_payload(0.0) == "DENIED_NO_PAYLOAD"
    station.update_telemetry(_telemetry(1.0, payload_available=1))
    assert station.approve_payload(1.0) == "DENIED_NO_REQUEST"


def test_alert_priority() -> None:
    station = OperatorStation()
    station.update_telemetry(_telemetry(0.0, battery_pct=10.0, link_quality=0.1, leak=True))
    codes = [alert["code"] for alert in station.alerts(0.5)]
    assert codes[:4] == ["LEAK", "BATTERY", "LINK"]


def test_telemetry_is_validated() -> None:
    with pytest.raises(ValueError):
        Telemetry(0.0, 100.0, 200.0, 0.0, 0.0, 150.0, 0.5, 1, "MISSION")
    with pytest.raises(ValueError):
        Telemetry(0.0, 100.0, 200.0, 0.0, 0.0, 50.0, 1.5, 1, "MISSION")
    station = OperatorStation()
    station.update_telemetry(_telemetry(5.0))
    with pytest.raises(ValueError):
        station.update_telemetry(_telemetry(4.0))


def test_return_home_and_abort_latch() -> None:
    station = OperatorStation()
    assert station.command_return_home() == "RETURN_HOME_COMMANDED"
    assert station.return_home_commanded is True
    assert station.abort() == "ABORT_LATCHED"
    assert station.aborted is True
    assert station.return_home_commanded is True


def test_status_has_every_display_field() -> None:
    station = OperatorStation()
    status = station.status(0.0)
    for field in DISPLAY_FIELDS:
        assert field in status
    station.update_telemetry(_telemetry(0.0))
    status = station.status(0.5)
    assert status["mission_state"] == "WORKING"
    assert status["stale"] is False
    assert status["alert"] == "NONE"


def test_constants() -> None:
    assert DEFAULT_APPROVAL_WINDOW_S == 30.0
    assert DEFAULT_STALE_AFTER_S == 2.0
    assert LOW_BATTERY_PCT == 20.0
    assert LOW_LINK == 0.3
