"""Project 04 adapter: the AUV as an underwater member of the Stage 2 swarm.

The AUV speaks the shared ``swarm-core`` contract as ``UNDERWATER_VEHICLE``.
Underwater it uses an acoustic link whose latency is ``distance / 1500 m/s``;
the link is intermittent and the vehicle never depends on it for safety. On
heartbeat loss it executes its own surface plan (ADR-0002). It has no release
authority: the single payload gate on board is the only release path.
"""

from __future__ import annotations

from dataclasses import dataclass

from swarm_core import LocalPoint

PROJECT_ID = "stage-2/04-autonomous-underwater-vehicle"
MEMBER_ROLE = "UNDERWATER_VEHICLE"
MAX_OPERATING_DEPTH_M = 100.0
SAFETY_ASCENT_DEPTH_M = 110.0
SURFACE_Z_M = 0.0
ACOUSTIC_SPEED_MPS = 1500.0
LOST_LINK_ACTION = "SURFACE"

PAYLOAD_INTERLOCKS: tuple[str, ...] = (
    "operator_approval",
    "site_surveyed",
    "depth_envelope",
    "inventory_cell",
    "mass_cg",
    "navigation_valid",
    "link_or_local_authority",
    "vehicle_health",
    "payload_door",
    "area_clear",
)


@dataclass(frozen=True)
class AuvSwarmLink:
    """Mapping helpers between the AUV design and the shared swarm contract."""

    member_id: str = "AUV-01"
    max_depth_m: float = MAX_OPERATING_DEPTH_M

    def depth_m(self, point: LocalPoint) -> float:
        """Depth below the surface for a LOCAL_NED point (z up)."""

        return max(0.0, SURFACE_Z_M - point.z_m)

    def acoustic_latency_s(self, range_m: float) -> float:
        if range_m < 0:
            raise ValueError("range must be non-negative")
        return range_m / ACOUSTIC_SPEED_MPS

    def validate_target(self, point: LocalPoint) -> str:
        if self.depth_m(point) > self.max_depth_m:
            return "EXCEEDS_DEPTH_LIMIT"
        return "OK"

    def surface_point(self) -> LocalPoint:
        return LocalPoint(0.0, 0.0, SURFACE_Z_M)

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
            "depth_m": round(self.depth_m(position), 3),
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
        "max_depth_m": MAX_OPERATING_DEPTH_M,
        "safety_ascent_depth_m": SAFETY_ASCENT_DEPTH_M,
        "acoustic_speed_mps": ACOUSTIC_SPEED_MPS,
        "lost_link_action": LOST_LINK_ACTION,
        "release_authority": "NONE_LOCAL_SINGLE_GATE_ONLY",
    }
