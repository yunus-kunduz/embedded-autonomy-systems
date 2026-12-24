"""Project 04 AUV payload gate.

Host-reference Python mirror of the single fail-closed payload gate at
docs/simulator/auv/index.html:

* 4 payload cells (all loaded at start), single-cell release.
* 10 interlocks: operator_approval, site_surveyed, depth_envelope,
  inventory_cell, mass_cg, navigation_valid, link_or_local, vehicle_health,
  payload_door, area_clear.
* 2 s crew-authorized countdown; crew inhibit clears the countdown.
* One-hot latch (0x..); empty inventory does not lock the gate permanently
  (AUV variant keeps cells as loaded/used only).
"""

from __future__ import annotations

from dataclasses import dataclass, field

INTERLOCK_KEYS: tuple[str, ...] = (
    "operator_approval",
    "site_surveyed",
    "depth_envelope",
    "inventory_cell",
    "mass_cg",
    "navigation_valid",
    "link_or_local",
    "vehicle_health",
    "payload_door",
    "area_clear",
)

COUNTDOWN_S: float = 2.0


@dataclass
class PayloadCell:
    id: str
    loaded: bool
    used: bool = False


@dataclass
class PayloadGateState:
    cells: list[PayloadCell] = field(default_factory=list)
    active_cell: int = 0
    payload_left: int = 4
    released: int = 0
    drop_countdown: float | None = None
    inhibited: bool = False
    armed: bool = False
    door_open: bool = False
    latch: str = "--"
    last_result: str = (
        "Gate idle. Release requires the surveyed site, depth envelope and crew authority."
    )
    last_result_kind: str = ""


def make_cells(count: int = 4, loaded: int = 4) -> list[PayloadCell]:
    return [PayloadCell(id=f"C{i + 1}", loaded=i < loaded, used=False) for i in range(count)]


def evaluate_interlocks(
    gate: PayloadGateState,
    *,
    in_site: bool,
    depth_m: float,
    dvl_ok: bool,
    nav_error: float,
    leak: bool,
    temp_c: float,
    battery_wh: float,
    speed_mps: float,
) -> dict[str, bool]:
    """Evaluate all 10 release interlocks from current vehicle/gate state."""
    cell = gate.cells[gate.active_cell] if gate.cells else None
    depth_ok = 20.0 <= depth_m <= 100.0
    nav_ok = dvl_ok and nav_error < 10.0
    health_ok = not leak and temp_c < 60.0 and battery_wh > 100.0
    area_clear = speed_mps < 1.8
    return {
        "operator_approval": gate.armed and not gate.inhibited,
        "site_surveyed": in_site,
        "depth_envelope": depth_ok,
        "inventory_cell": bool(cell and cell.loaded and not cell.used),
        "mass_cg": True,
        "navigation_valid": nav_ok,
        "link_or_local": True,
        "vehicle_health": health_ok,
        "payload_door": gate.door_open,
        "area_clear": area_clear,
    }


def can_drop(gate: PayloadGateState, interlock_values: dict[str, bool], *, in_site: bool) -> bool:
    if gate.drop_countdown is not None or gate.inhibited or not gate.armed:
        return False
    return in_site and gate.payload_left > 0 and all(interlock_values[k] for k in INTERLOCK_KEYS)


def request_drop(
    gate: PayloadGateState,
    interlock_values: dict[str, bool],
    *,
    in_site: bool,
) -> tuple[bool, str]:
    """Request a payload drop. Returns (ok, message)."""
    if not can_drop(gate, interlock_values, in_site=in_site):
        failed = [k for k in INTERLOCK_KEYS if not interlock_values[k]]
        gate.last_result = (
            f"DENIED: {', '.join(failed) or 'conditions not met'}. Zero release energy."
        )
        gate.last_result_kind = "bad"
        return False, gate.last_result
    gate.drop_countdown = COUNTDOWN_S
    gate.last_result = "Drop package: crew-authorized countdown 2 s."
    gate.last_result_kind = ""
    return True, gate.last_result


def attempt_release(gate: PayloadGateState, interlock_values: dict[str, bool]) -> tuple[bool, str]:
    """Attempt release when countdown reaches zero. Returns (ok, message)."""
    gate.drop_countdown = None
    failed = [k for k in INTERLOCK_KEYS if not interlock_values[k]]
    if failed:
        gate.last_result = f"DENIED: {', '.join(failed)}. Zero release energy."
        gate.last_result_kind = "bad"
        return False, gate.last_result
    return do_release(gate)


def do_release(gate: PayloadGateState) -> tuple[bool, str]:
    """Execute the release on the active cell."""
    cell = gate.cells[gate.active_cell] if gate.cells else None
    if not cell or not cell.loaded or cell.used:
        gate.last_result = "No loadable cell in active slot."
        gate.last_result_kind = "bad"
        return False, gate.last_result

    cell.used = True
    gate.payload_left -= 1
    gate.released += 1
    gate.latch = f"0x{(1 << gate.active_cell):02X}"
    next_idx = next((i for i, c in enumerate(gate.cells) if c.loaded and not c.used), -1)
    if next_idx >= 0:
        gate.active_cell = next_idx
    gate.armed = False
    gate.last_result = (
        f"RELEASED {cell.id}. Latch {gate.latch}. Inventory {gate.payload_left}. "
        "New crew cycle required."
    )
    gate.last_result_kind = "ok"
    return True, gate.last_result


def inhibit_release(gate: PayloadGateState) -> tuple[bool, str]:
    """Toggle crew release inhibit; clears any active countdown."""
    gate.drop_countdown = None
    gate.inhibited = not gate.inhibited
    if gate.inhibited:
        gate.last_result = "Release inhibited by crew."
        gate.last_result_kind = "bad"
    else:
        gate.last_result = "Release inhibit cleared."
        gate.last_result_kind = ""
    return True, gate.last_result


def toggle_arm(gate: PayloadGateState) -> str:
    """Toggle arm/bay door (crews arm the payload bay)."""
    gate.armed = not gate.armed
    gate.door_open = gate.armed
    return f"Payload {'armed, bay open' if gate.armed else 'disarmed, bay closed'}."


def step_payload(
    gate: PayloadGateState,
    *,
    dt: float,
) -> None:
    """Advance the payload gate model one step (countdown)."""
    if gate.drop_countdown is not None:
        gate.drop_countdown -= dt
        if gate.drop_countdown <= 0.0:
            gate.drop_countdown = None
