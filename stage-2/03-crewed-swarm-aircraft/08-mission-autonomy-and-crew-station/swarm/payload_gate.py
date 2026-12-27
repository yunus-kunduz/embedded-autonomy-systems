"""Project 03 payload gate model.

Mirrors the host-reference simulator payload logic in
docs/simulator/aircraft/index.html:

- 8 payload cells (6 loaded at start), single fail-closed release path.
- 11 interlocks: crew_approval, site_friendly, envelope, inventory_lock,
  mass_cg, authority, link, health, bay_door, area_clear, countdown.
- 2 s crew-authorized countdown; inhibit latches countdown off.
- One-hot cell latch (0x..); release reduces mass/CG; empty inventory locks
  the gate until a new crew cycle.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Final, Protocol

INTERLOCK_KEYS: Final[list[str]] = [
    "crew_approval",
    "site_friendly",
    "envelope",
    "inventory_lock",
    "mass_cg",
    "authority",
    "link",
    "health",
    "bay_door",
    "area_clear",
    "countdown",
]

COUNTDOWN_S: Final[float] = 2.0
MASS_PAYLOAD_KG: Final[float] = 250.0
CG_DELTA_PER_RELEASE: Final[float] = 0.025


@dataclass
class PayloadCell:
    id: str
    loaded: bool
    used: bool = False


@dataclass
class PayloadGateModel:
    cells: list[PayloadCell] = field(default_factory=list)
    active_cell: int = 0
    payload_remaining: int = 0
    release_count: int = 0
    last_latch: str = "--"
    drop_countdown: float | None = None
    inhibited: bool = False
    fault_locked: bool = False
    last_result: str = ""
    last_result_kind: str = ""
    bay_open: bool = False
    area_clear_timer: float = 0.0


class PayloadGateLike(Protocol):
    """Structural gate state used by the interlock helpers.

    Both PayloadGateModel and the crewed brain's PayloadGateAdapter expose
    this state, so the helpers accept either without a nominal coupling.
    """

    cells: list[PayloadCell]
    active_cell: int
    payload_remaining: int
    release_count: int
    last_latch: str
    drop_countdown: float | None
    inhibited: bool
    fault_locked: bool
    last_result: str
    last_result_kind: str
    bay_open: bool
    area_clear_timer: float


def make_cells(count: int = 8, loaded: int = 6) -> list[PayloadCell]:
    return [PayloadCell(id=f"C{i + 1}", loaded=i < loaded, used=False) for i in range(count)]


def evaluate_interlocks(
    gate: PayloadGateLike,
    *,
    ac_speed: float,
    ac_alt: float,
    ac_cg: float,
    mode: str,
    link: float,
    health: float,
    in_site: bool,
    site_verified: bool,
    gnss_error: float,
    swarm_detached: bool,
    drones_near_site: bool,
) -> dict[str, bool]:
    """Evaluate all 11 release interlocks from current aircraft/gate state."""
    cell = gate.cells[gate.active_cell] if gate.cells else None
    site_ok = in_site and site_verified and gnss_error < 20.0 and not swarm_detached
    values = {
        "crew_approval": (mode in ("HITL", "HOTL", "AUTONOMOUS") and not gate.inhibited),
        "site_friendly": site_ok,
        "envelope": 50.0 <= ac_speed <= 90.0 and 400.0 <= ac_alt <= 2500.0,
        "inventory_lock": bool(cell and cell.loaded and not cell.used),
        "mass_cg": 9.8 <= ac_cg <= 12.0,
        "authority": (mode not in ("CONTINGENCY", "MANUAL")),
        "link": link >= 0.5,
        "health": health > 0.5,
        "bay_door": gate.bay_open,
        "area_clear": gate.area_clear_timer >= 2.0,
        "countdown": gate.drop_countdown is None or gate.drop_countdown <= 0.0,
    }
    return values


def can_drop(gate: PayloadGateLike, interlock_values: dict[str, bool], *, in_site: bool) -> bool:
    if gate.drop_countdown is not None or gate.inhibited or gate.fault_locked:
        return False
    return (
        in_site
        and gate.payload_remaining > 0
        and all(interlock_values[k] for k in INTERLOCK_KEYS if k != "countdown")
    )


def request_drop(
    gate: PayloadGateLike,
    interlock_values: dict[str, bool],
    *,
    in_site: bool,
    now_s: float = 0.0,
) -> tuple[bool, str]:
    """Request a payload drop. Returns (ok, message)."""
    if gate.inhibited:
        return False, "DENIED: release inhibit is ON. Clear it from the crew panel first."
    if not can_drop(gate, interlock_values, in_site=in_site):
        failed = [k for k in INTERLOCK_KEYS if k != "countdown" and not interlock_values[k]]
        return False, f"DENIED: {', '.join(failed) or 'conditions not met'}. Zero release energy."
    gate.drop_countdown = COUNTDOWN_S
    return True, (
        f"Drop package: crew-authorized release countdown {COUNTDOWN_S} s. "
        "Inhibit remains available."
    )


def attempt_release(
    gate: PayloadGateLike,
    interlock_values: dict[str, bool],
) -> tuple[bool, str]:
    """Attempt release when countdown reaches zero. Returns (ok, message)."""
    gate.drop_countdown = None
    failed = [k for k in INTERLOCK_KEYS if not interlock_values[k]]
    if failed:
        gate.last_result = f"DENIED: {', '.join(failed)}. Zero release energy."
        gate.last_result_kind = "bad"
        return False, gate.last_result
    return do_release(gate)


def do_release(gate: PayloadGateLike) -> tuple[bool, str]:
    """Execute the release on the active cell."""
    cell = gate.cells[gate.active_cell] if gate.cells else None
    if not cell or not cell.loaded or cell.used:
        gate.last_result = "No loadable cell in active slot."
        gate.last_result_kind = "bad"
        return False, gate.last_result

    cell.used = True
    gate.payload_remaining -= 1
    gate.release_count += 1
    gate.last_latch = f"0x{(1 << gate.active_cell):02X}"
    next_idx = next((i for i, c in enumerate(gate.cells) if c.loaded and not c.used), -1)
    if next_idx >= 0:
        gate.active_cell = next_idx
    gate.last_result = (
        f"RELEASED one payload from {cell.id}. Latch {gate.last_latch}. "
        f"Inventory {gate.payload_remaining}. New crew action required for the next release."
    )
    gate.last_result_kind = "ok"
    if gate.payload_remaining == 0:
        gate.fault_locked = True
        gate.last_result += (
            " Inventory empty: gate locked out until a new configuration and crew cycle."
        )
        gate.last_result_kind = "warn"
    return True, gate.last_result


def inhibit_release(gate: PayloadGateLike) -> tuple[bool, str]:
    """Toggle crew release inhibit; clears any active countdown."""
    was_active = gate.drop_countdown is not None
    gate.drop_countdown = None
    gate.inhibited = not gate.inhibited
    if gate.inhibited:
        gate.last_result = (
            "INHIBITED by crew: countdown cancelled, no release energy."
            if was_active
            else "Release inhibited by crew. No release energy."
        )
        gate.last_result_kind = "bad"
        return True, gate.last_result
    gate.last_result = "Inhibit cleared by crew. Release still requires every interlock."
    gate.last_result_kind = ""
    return True, gate.last_result


def toggle_bay(gate: PayloadGateLike) -> str:
    """Toggle payload bay door (arm proxy)."""
    gate.bay_open = not gate.bay_open
    return f"Bay door {'opened' if gate.bay_open else 'closed'}."


def step_payload(
    gate: PayloadGateLike,
    *,
    dt: float,
    in_site: bool,
    drones_near_site: bool,
    ac_speed: float,
) -> None:
    """Advance the payload gate model one simulation step (countdown, area clear)."""
    if in_site and not drones_near_site and ac_speed < 90.0:
        gate.area_clear_timer += dt
    else:
        gate.area_clear_timer = 0.0
    if gate.drop_countdown is not None:
        gate.drop_countdown -= dt
        if gate.drop_countdown <= 0.0:
            gate.drop_countdown = None
