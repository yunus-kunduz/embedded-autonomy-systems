"""Project 05 USV baseline checks."""

from __future__ import annotations

import sys
from pathlib import Path

STAGE2 = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(STAGE2 / "swarm-core" / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "08-mission-and-swarm" / "swarm"))

from usv_dynamics import DynamicsState, step_dynamics  # noqa: E402
from usv_energy import EnergyState, step_energy  # noqa: E402
from usv_payload_gate import (  # noqa: E402
    PayloadGateState,
    evaluate_interlocks,
    make_cells,
    request_drop,
)
from usv_sim import UsvSim  # noqa: E402


def test_dynamics_defaults() -> None:
    s = DynamicsState()
    step_dynamics(s, dt=0.1)
    assert s.phase == "SURFACE"
    assert len(s.thrust) == 2


def test_energy_defaults() -> None:
    e = EnergyState()
    step_energy(e, dt=1.0, thrust_abs_sum=0.0)
    assert e.load_w == 160.0


def test_payload_gate_defaults() -> None:
    g = PayloadGateState(cells=make_cells(2, 2))
    assert g.payload_left == 2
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
    ok, _ = request_drop(g, iv, in_site=True)
    assert ok is False  # not armed yet


def test_sim_defaults() -> None:
    sim = UsvSim(scenario="survey")
    assert sim.scenario == "survey"
    assert sim.phase == "SURFACE"
    sim.step(0.1)
    assert sim.battery_wh <= 2400.0


def test_usv_link_role() -> None:
    from usv_link import MEMBER_ROLE, UsvSwarmLink  # noqa: E402

    link = UsvSwarmLink()
    assert link.member_id == "USV-01"
    assert MEMBER_ROLE == "SURFACE_VEHICLE"
