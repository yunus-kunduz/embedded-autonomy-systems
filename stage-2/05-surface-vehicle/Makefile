# Stage 2 / Project 05 — Autonomous Surface Vehicle (USV)
# P0-P12 baseline entry points. Targets are extended as phases P11-P12 are added.

PYTHON ?= python3
RUFF ?= ruff
MYPY ?= mypy

TOOLCHAIN_DIR := 11-configuration-and-toolchain
SWARM_DIR := 08-mission-and-swarm/swarm
MISSION_DIR := 08-mission-and-swarm/mission
SWARM_CORE_SRC := ../swarm-core/src

.PHONY: validate lint typecheck test check

validate:
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_mission.py

test:
	$(PYTHON) -m pytest $(TOOLCHAIN_DIR)/tests 08-mission-and-swarm/tests -q

lint:
	$(RUFF) check $(TOOLCHAIN_DIR) $(SWARM_DIR) $(MISSION_DIR)
	$(RUFF) format --check $(TOOLCHAIN_DIR) $(SWARM_DIR) $(MISSION_DIR)

typecheck:
	MYPYPATH=$(SWARM_CORE_SRC) $(MYPY) --strict $(TOOLCHAIN_DIR)/scripts $(SWARM_DIR) $(MISSION_DIR)

check: validate lint typecheck test
