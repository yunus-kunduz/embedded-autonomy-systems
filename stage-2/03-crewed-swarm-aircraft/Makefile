# Stage 2 / Project 03 — Crewed Swarm Aircraft
# P0-P4 baseline entry points. Targets are extended as phases P5-P12 are added.

PYTHON ?= python3
RUFF ?= ruff
MYPY ?= mypy

TOOLCHAIN_DIR := 11-configuration-and-toolchain
MECHANICAL_DIR := 03-flight-dynamics-and-aerodynamics
POWER_DIR := 04-propulsion-power-and-environment
ARCHITECTURE_DIR := 02-architecture

.PHONY: check-toolchain validate lint typecheck test check

check-toolchain:
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/check_toolchain.py --no-timestamp \
		--output $(TOOLCHAIN_DIR)/toolchain-verification/toolchain_report.md \
		--json-output $(TOOLCHAIN_DIR)/toolchain-verification/toolchain_report.json

validate:
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_baseline.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_traceability.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_architecture.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_mechanical.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_power.py

lint:
	$(RUFF) check $(TOOLCHAIN_DIR) $(ARCHITECTURE_DIR) $(MECHANICAL_DIR) $(POWER_DIR)
	$(RUFF) format --check $(TOOLCHAIN_DIR) $(ARCHITECTURE_DIR) $(MECHANICAL_DIR) $(POWER_DIR)

typecheck:
	$(MYPY) --strict $(TOOLCHAIN_DIR)/scripts $(TOOLCHAIN_DIR)/tests $(MECHANICAL_DIR) $(POWER_DIR)

test:
	$(PYTHON) -m pytest $(TOOLCHAIN_DIR)/tests -q

check: check-toolchain validate lint typecheck test
