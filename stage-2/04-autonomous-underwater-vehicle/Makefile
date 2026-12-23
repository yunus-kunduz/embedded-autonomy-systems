PYTHON ?= python3
RUFF ?= ruff
MYPY ?= mypy

TOOLCHAIN_DIR := 11-configuration-and-toolchain
SWARM_DIR := 08-mission-and-swarm/swarm
SWARM_CORE_SRC := ../swarm-core/src
ANALYSIS_DIRS := 03-mechanical-and-hydrodynamics 04-power-and-energy 06-navigation-and-fusion 07-guidance-and-control

.PHONY: validate test lint typecheck check p5-check

validate:
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_baseline.py

test:
	$(PYTHON) -m pytest $(TOOLCHAIN_DIR)/tests 08-mission-and-swarm/tests -q

p5-check:
	$(PYTHON) 05-embedded-control/firmware/scripts/run_host_checks.py

lint:
	$(RUFF) check $(TOOLCHAIN_DIR) $(SWARM_DIR) 05-embedded-control/firmware/scripts $(ANALYSIS_DIRS)
	$(RUFF) format --check $(TOOLCHAIN_DIR) $(SWARM_DIR) $(ANALYSIS_DIRS)

typecheck:
	MYPYPATH=$(SWARM_CORE_SRC) $(MYPY) --strict $(TOOLCHAIN_DIR)/scripts $(SWARM_DIR) 05-embedded-control/firmware/scripts $(ANALYSIS_DIRS)

check: validate lint typecheck test p5-check
