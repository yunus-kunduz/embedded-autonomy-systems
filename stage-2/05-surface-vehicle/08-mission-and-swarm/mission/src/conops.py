#!/usr/bin/env python3
"""
conops.py — Concept of Operations Mission Planner (Python)
Proje 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems
Host-reference simulation only.
"""

import logging
from enum import Enum
from typing import Any, Dict, List, Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s [CONOPS] %(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


class MissionType(Enum):
    SURVEILLANCE = "surveillance"
    WATER_QUALITY = "water_quality"
    SAR_SUPPORT = "sar_support"
    BATHYMETRY = "bathymetry"
    PERIMETER_MARKING = "perimeter_marking"


class MissionState(Enum):
    IDLE = "idle"
    PLANNED = "planned"
    ACTIVE = "active"
    COMPLETED = "completed"
    ABORTED = "aborted"


class MissionPlanner:
    """Mission planner for the 5 CONOPS missions (advisory only)."""

    def __init__(self) -> None:
        self.missions: Dict[MissionType, MissionState] = {
            MissionType.SURVEILLANCE: MissionState.IDLE,
            MissionType.WATER_QUALITY: MissionState.IDLE,
            MissionType.SAR_SUPPORT: MissionState.IDLE,
            MissionType.BATHYMETRY: MissionState.IDLE,
            MissionType.PERIMETER_MARKING: MissionState.IDLE,
        }
        self.active_mission: Optional[MissionType] = None
        self.crew_approved = False
        self.payload_available = 2  # 2 cells
        self.geofence_active = False

    def update(self, commands: dict[str, Any]) -> None:
        """Process operator commands and update mission state."""
        if not commands:
            return

        cmd_type = commands.get("command")
        mission = commands.get("mission")
        approve = commands.get("crew_approved")

        if cmd_type == "start_mission" and mission:
            self._start_mission(MissionType(mission))

        elif cmd_type == "abort_mission":
            self._abort_mission()

        elif cmd_type == "crew_approval" and approve is not None:
            self.crew_approved = approve
            logger.info("Crew approval set to: %s", approve)

        elif cmd_type == "set_geofence":
            self.geofence_active = True
            logger.info("Geofence activated")

    def _start_mission(self, mission_type: MissionType) -> None:
        """Start a mission if preconditions are met."""
        if self.active_mission is not None:
            logger.warning("Mission already active: %s", self.active_mission.value)
            return

        if mission_type == MissionType.WATER_QUALITY and not self.crew_approved:
            logger.warning("Water quality mission requires crew approval")
            return

        self.missions[mission_type] = MissionState.ACTIVE
        self.active_mission = mission_type
        logger.info("Mission started: %s", mission_type.value)

    def _abort_mission(self) -> None:
        """Abort the active mission."""
        if self.active_mission:
            self.missions[self.active_mission] = MissionState.ABORTED
            logger.info("Mission aborted: %s", self.active_mission.value)
            self.active_mission = None

    def get_directives(self) -> List[dict[str, Any]]:
        """Get swarm task directives for the active mission."""
        if not self.active_mission:
            return []

        directives = []
        mission = self.active_mission

        if mission == MissionType.SURVEILLANCE:
            directives.append(
                {
                    "task": "INSPECT",
                    "priority": 1,
                    "area": "harbor_perimeter",
                    "report_interval_s": 30,
                }
            )
            directives.append({"task": "SCREEN", "priority": 2, "area": "harbor_entrance"})

        elif mission == MissionType.WATER_QUALITY:
            directives.append(
                {
                    "task": "PAYLOAD_DROP",
                    "priority": 1,
                    "payload_cell": 1,
                    "site": "surveyed_coordinate",
                    "crew_approved": self.crew_approved,
                }
            )

        elif mission == MissionType.SAR_SUPPORT:
            directives.append({"task": "RELAY", "priority": 1, "area": "sar_zone"})
            directives.append(
                {
                    "task": "PAYLOAD_DROP",
                    "priority": 2,
                    "payload_cell": 1,
                    "site": "survivor_position",
                    "crew_approved": self.crew_approved,
                }
            )

        elif mission == MissionType.BATHYMETRY:
            directives.append(
                {
                    "task": "MAP",
                    "priority": 1,
                    "area": "harbor_inshore",
                    "sensor": "echosounder",
                    "rtk_required": True,
                }
            )

        elif mission == MissionType.PERIMETER_MARKING:
            directives.append(
                {"task": "HOLD", "priority": 1, "position": "boundary_line", "duration_s": 3600}
            )
            directives.append({"task": "SCREEN", "priority": 2, "area": "perimeter"})

        return directives

    def get_status(self) -> dict[str, Any]:
        """Get current mission status."""
        return {
            "active_mission": self.active_mission.value if self.active_mission else None,
            "missions": {m.value: s.value for m, s in self.missions.items()},
            "crew_approved": self.crew_approved,
            "payload_available": self.payload_available,
            "geofence_active": self.geofence_active,
        }
