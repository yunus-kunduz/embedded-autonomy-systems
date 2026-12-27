#!/usr/bin/env python3
"""
operator_station.py — Operator Station / HMI (Python)
Proje 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems
Host-reference simulation only.
"""

import logging
from typing import Any

logging.basicConfig(level=logging.INFO, format="%(asctime)s [GCS] %(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


class OperatorStation:
    """Operator station interface (simulated HMI, advisory only)."""

    def __init__(self) -> None:
        self.commands: dict[str, Any] = {}
        self.connected = True
        self.heartbeat_timeout_s = 30.0
        self.last_heartbeat = 0.0

    def update(self) -> None:
        """Simulate reading operator commands (in real system: from HMI/serial/WebSocket)."""
        # In simulation, commands remain empty unless set externally
        # Real implementation: read from WebSocket, serial, or network
        self.commands = self._read_commands()

    def _read_commands(self) -> dict[str, Any]:
        """Placeholder: read commands from operator interface."""
        # No commands in simulation unless injected
        return {}

    def inject_command(self, command: dict[str, Any]) -> None:
        """Inject a command for testing (simulation only)."""
        self.commands = command
        logger.info("Command injected: %s", command)

    def get_commands(self) -> dict[str, Any]:
        """Get current commands."""
        return dict(self.commands)

    def set_heartbeat(self, timestamp: float) -> None:
        """Update heartbeat timestamp from GCS link."""
        self.last_heartbeat = timestamp

    def is_link_alive(self, current_time: float) -> bool:
        """Check if GCS link is alive."""
        return (current_time - self.last_heartbeat) < self.heartbeat_timeout_s

    def display_status(self, status: dict[str, Any]) -> None:
        """Display mission status to operator (simulated)."""
        logger.info("GCS Status: %s", status)

    def send_telemetry(self, telemetry: dict[str, Any]) -> None:
        """Send telemetry to operator (simulated)."""
        logger.info("GCS Telemetry: %s", telemetry)
