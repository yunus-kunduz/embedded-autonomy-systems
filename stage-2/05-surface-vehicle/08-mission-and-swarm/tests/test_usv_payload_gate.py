"""Project 05 USV payload gate checks."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "swarm"))

from usv_payload_gate import (  # noqa: E402
    COUNTDOWN_S,
    INTERLOCK_KEYS,
    PayloadGateState,
    attempt_release,
    evaluate_interlocks,
    inhibit_release,
    make_cells,
    request_drop,
    step_payload,
    toggle_arm,
)


def _all_pass_gate() -> PayloadGateState:
    g = PayloadGateState(cells=make_cells(2, 2))
    g.armed = True
    g.door_open = True
    return g


def test_interlock_keys_count() -> None:
    assert len(INTERLOCK_KEYS) == 10


def test_make_cells_loaded() -> None:
    cells = make_cells(2, 2)
    assert len(cells) == 2
    assert all(c.loaded for c in cells)
    assert all(not c.used for c in cells)


def test_evaluate_interlocks_all_pass() -> None:
    g = _all_pass_gate()
    iv = evaluate_interlocks(
        g,
        in_site=True,
        depth_m=2.0,
        draft_m=0.55,
        dvl_ok=True,
        nav_error=3.0,
        leak=False,
        temp_c=25.0,
        battery_wh=1000.0,
        speed_mps=1.0,
    )
    assert all(iv[k] for k in INTERLOCK_KEYS)


def test_draft_envelope_fail_shallow() -> None:
    g = _all_pass_gate()
    iv = evaluate_interlocks(
        g,
        in_site=True,
        depth_m=0.3,
        draft_m=0.55,
        dvl_ok=True,
        nav_error=3.0,
        leak=False,
        temp_c=25.0,
        battery_wh=1000.0,
        speed_mps=1.0,
    )
    assert iv["draft_envelope"] is False


def test_request_drop_then_release() -> None:
    g = _all_pass_gate()
    iv = evaluate_interlocks(
        g,
        in_site=True,
        depth_m=2.0,
        draft_m=0.55,
        dvl_ok=True,
        nav_error=3.0,
        leak=False,
        temp_c=25.0,
        battery_wh=1000.0,
        speed_mps=1.0,
    )
    ok, msg = request_drop(g, iv, in_site=True)
    assert ok is True
    assert g.drop_countdown == COUNTDOWN_S
    ok2, msg2 = attempt_release(g, iv)
    assert ok2 is True
    assert g.payload_left == 1
    assert g.latch == "0x01"
    assert g.released == 1


def test_inhibit_clears_countdown() -> None:
    g = _all_pass_gate()
    iv = evaluate_interlocks(
        g,
        in_site=True,
        depth_m=2.0,
        draft_m=0.55,
        dvl_ok=True,
        nav_error=3.0,
        leak=False,
        temp_c=25.0,
        battery_wh=1000.0,
        speed_mps=1.0,
    )
    request_drop(g, iv, in_site=True)
    assert g.drop_countdown is not None
    ok, msg = inhibit_release(g)
    assert ok is True
    assert g.inhibited is True
    assert g.drop_countdown is None


def test_toggle_arm() -> None:
    g = PayloadGateState(cells=make_cells(2, 2))
    msg = toggle_arm(g)
    assert g.armed is True
    assert g.door_open is True
    assert "armed" in msg
    toggle_arm(g)
    assert g.armed is False
    assert g.door_open is False


def test_countdown_decrements() -> None:
    g = _all_pass_gate()
    iv = evaluate_interlocks(
        g,
        in_site=True,
        depth_m=2.0,
        draft_m=0.55,
        dvl_ok=True,
        nav_error=3.0,
        leak=False,
        temp_c=25.0,
        battery_wh=1000.0,
        speed_mps=1.0,
    )
    request_drop(g, iv, in_site=True)
    assert g.drop_countdown is not None
    step_payload(g, dt=1.0)
    assert g.drop_countdown is not None
    step_payload(g, dt=1.0)
    assert g.drop_countdown is None
