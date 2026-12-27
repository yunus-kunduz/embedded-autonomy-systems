#!/usr/bin/env python3
"""
main.py — Mission Computer Main Loop (Python)
Proje 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems
Host-reference simulation only.
"""

import logging
import signal
import sys
import time
from typing import Any

from conops import MissionPlanner
from operator_station import OperatorStation

logging.basicConfig(level=logging.INFO, format="%(asctime)s [MISSION] %(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


class MissionComputer:
    """Mission computer main loop (advisory only, no direct thruster authority)."""

    def __init__(self) -> None:
        self.running = False
        self.planner = MissionPlanner()
        self.station = OperatorStation()
        self.loop_rate_hz = 10.0  # 10 Hz mission loop

    def start(self) -> None:
        self.running = True
        logger.info("Mission computer started (advisory mode)")

    def stop(self) -> None:
        self.running = False
        logger.info("Mission computer stopped")

    def run(self) -> None:
        self.start()
        loop_dt = 1.0 / self.loop_rate_hz

        try:
            while self.running:
                loop_start = time.time()

                # 1. Read operator commands
                self.station.update()

                # 2. Run mission planner
                self.planner.update(self.station.get_commands())

                # 3. Publish swarm directives (via swarm adapter)
                directives = self.planner.get_directives()
                if directives:
                    logger.info("Mission directives: %s", directives)

                # 4. Sleep to maintain loop rate
                elapsed = time.time() - loop_start
                sleep_time = max(0.0, loop_dt - elapsed)
                time.sleep(sleep_time)

        except KeyboardInterrupt:
            logger.info("Interrupted by user")
        finally:
            self.stop()


def main() -> None:
    mc = MissionComputer()

    def signal_handler(sig: int, frame: Any) -> None:
        mc.stop()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    mc.run()


if __name__ == "__main__":
    main()
