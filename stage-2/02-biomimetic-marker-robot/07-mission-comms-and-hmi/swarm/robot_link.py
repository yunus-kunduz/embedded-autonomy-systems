"""Project 02 adapter: the marker robot as a ground member of the swarm.

Maps the robot's placement-gate checks onto the shared payload proposal and
keeps the single placement gate as the only release path. The robot is an
autonomous member: it validates the coordinate, checks its own gate and
proposes a placement; the crew approves and the local gate releases one cell.
"""

from __future__ import annotations

from dataclasses import dataclass

from swarm_core import LocalPoint

PROJECT_ID = "stage-2/02-biomimetic-marker-robot"
MEMBER_ROLE = "GROUND_ROBOT"

# P6 site-gate checks (host reference) mapped onto the shared proposal fields.
PLACEMENT_GATE_INTERLOCKS: tuple[str, ...] = (
    "SITE_UNKNOWN",
    "SLOPE",
    "CLEARANCE",
    "POSE_AGE",
    "LOC_CONF",
    "SITE_CONF",
    "OPERATOR",
    "VISUAL",
    "CELLS",
)


@dataclass(frozen=True)
class MarkerRobotSwarmLink:
    member_id: str = "R-01"
    role: str = MEMBER_ROLE

    def placement_interlocks(self, gate_checks: dict[str, bool]) -> dict[str, bool]:
        """Normalize the placement gate checks to the shared interlock names."""

        unknown = sorted(set(gate_checks) - set(PLACEMENT_GATE_INTERLOCKS))
        if unknown:
            raise ValueError(f"unknown placement checks: {', '.join(unknown)}")
        return {name: bool(gate_checks.get(name, False)) for name in PLACEMENT_GATE_INTERLOCKS}

    def site_verified(self, gate_checks: dict[str, bool]) -> bool:
        return all(self.placement_interlocks(gate_checks).values())

    def proposal_body(
        self,
        *,
        target: LocalPoint,
        gate_checks: dict[str, bool],
        cells_available: int,
    ) -> dict[str, object]:
        if cells_available < 1:
            raise ValueError("no placement cells available")
        interlocks = self.placement_interlocks(gate_checks)
        return {
            "proposal_id": f"PROP-{self.member_id}-PLACE",
            "target": target.as_dict(),
            "payload_count": 1,
            "site_verified": self.site_verified(gate_checks),
            "interlocks": {
                "site_friendly": interlocks["SITE_UNKNOWN"] and interlocks["SITE_CONF"],
                "envelope": interlocks["SLOPE"] and interlocks["CLEARANCE"],
                "inventory_lock": interlocks["CELLS"] and cells_available > 0,
                "mass_cg": True,
                "authority": interlocks["OPERATOR"],
                "link": True,
                "health": interlocks["POSE_AGE"] and interlocks["LOC_CONF"],
                "bay_door": True,
                "area_clear": interlocks["VISUAL"],
            },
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
            "role": self.role,
            "position": position.as_dict(),
            "heading_deg": heading_deg % 360.0,
            "speed_mps": speed_mps,
            "link_quality": max(0.0, min(1.0, link_quality)),
            "energy_pct": max(0.0, min(100.0, energy_pct)),
            "active_task_id": active_task_id,
            "payload_available": payload_available,
            "status": status,
        }
