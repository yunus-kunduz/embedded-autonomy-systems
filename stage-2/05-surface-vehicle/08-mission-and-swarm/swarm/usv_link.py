"""Project 05 adapter: the USV as a surface member of the Stage 2 swarm.

The USV speaks the shared ``swarm-core`` contract as ``SURFACE_VEHICLE``.
On the surface it uses a radio link; link is intermittent and the vehicle never
depends on it for safety. On heartbeat loss it executes its own surface plan
(HOLD or RETURN_HOME). It has no release authority: the single payload gate on
board is the only release path.
"""

from __future__ import annotations

from dataclasses import dataclass

from swarm_core import LocalPoint

PROJECT_ID = "stage-2/05-surface-vehicle"
MEMBER_ROLE = "SURFACE_VEHICLE"
MAX_DRAFT_M = 0.55
SAFE_RETURN_HOME_DEPTH_M = 2.0
RADIO_SPEED_MPS = 299792458.0
LOST_LINK_ACTION = "RETURN_HOME"

PAYLOAD_INTERLOCKS: tuple[str, ...] = (
    "operator_approval",
    "site_surveyed",
    "draft_envelope",
    "inventory_cell",
    "mass_cg",
    "navigation_valid",
    "link_or_local_authority",
    "vehicle_health",
    "payload_door",
    "area_clear",
)


@dataclass(frozen=True)
class UsvSwarmLink:
    """Mapping helpers between the USV design and the shared swarm contract."""

    member_id: str = "USV-01"
    max_draft_m: float = MAX_DRAFT_M

    def draft_m(self, point: LocalPoint) -> float:
        """Notional draft below the surface for a LOCAL_NED point (z up)."""
        return max(0.0, 0.0 - point.z_m)

    def radio_latency_s(self, range_m: float) -> float:
        if range_m < 0:
            raise ValueError("range must be non-negative")
        return range_m / RADIO_SPEED_MPS

    def validate_target(self, point: LocalPoint) -> str:
        if self.draft_m(point) > self.max_draft_m:
            return "EXCEEDS_DRAFT_LIMIT"
        return "OK"

    def surface_point(self) -> LocalPoint:
        return LocalPoint(0.0, 0.0, 0.0)

    def lost_link_plan_body(self, rally: LocalPoint) -> dict[str, object]:
        return {
            "plan_id": f"LLP-{self.member_id}",
            "action": LOST_LINK_ACTION,
            "rally_point": rally.as_dict(),
            "max_duration_s": 600.0,
            "autonomous": True,
        }

    def state_body(
        self,
        *,
        position: LocalPoint,
        heading_deg: float,
        speed_mps: float,
        link_quality: float,
        energy_pct: float,
        active_task_id: str,
        payload_available: int,
        status: str,
    ) -> dict[str, object]:
        return {
            "role": MEMBER_ROLE,
            "position": position.as_dict(),
            "heading_deg": heading_deg % 360.0,
            "speed_mps": speed_mps,
            "link_quality": max(0.0, min(1.0, link_quality)),
            "energy_pct": max(0.0, min(100.0, energy_pct)),
            "active_task_id": active_task_id,
            "payload_available": payload_available,
            "status": status,
            "draft_m": round(self.draft_m(position), 3),
        }

    def payload_proposal_body(
        self,
        *,
        target: LocalPoint,
        interlocks: dict[str, bool],
        cells_available: int,
    ) -> dict[str, object]:
        if cells_available < 1:
            raise ValueError("no payload cells available")
        unknown = sorted(set(interlocks) - set(PAYLOAD_INTERLOCKS))
        if unknown:
            raise ValueError(f"unknown payload interlocks: {', '.join(unknown)}")
        full = {name: bool(interlocks.get(name, False)) for name in PAYLOAD_INTERLOCKS}
        return {
            "proposal_id": f"PROP-{self.member_id}-001",
            "target": target.as_dict(),
            "payload_count": 1,
            "site_verified": all(full.values()),
            "interlocks": full,
        }


def project_summary() -> dict[str, object]:
    return {
        "project": PROJECT_ID,
        "role": MEMBER_ROLE,
        "max_draft_m": MAX_DRAFT_M,
        "safe_return_home_depth_m": SAFE_RETURN_HOME_DEPTH_M,
        "radio_speed_mps": RADIO_SPEED_MPS,
        "lost_link_action": LOST_LINK_ACTION,
        "release_authority": "NONE_LOCAL_SINGLE_GATE_ONLY",
    }
