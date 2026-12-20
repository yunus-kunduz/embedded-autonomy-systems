# Stage 2 / Project 03 — Crewed Swarm Aircraft
# P0-P10 baseline entry points. Targets are extended as phases P11-P12 are added.

PYTHON ?= python3
RUFF ?= ruff
MYPY ?= mypy

TOOLCHAIN_DIR := 11-configuration-and-toolchain
MECHANICAL_DIR := 03-flight-dynamics-and-aerodynamics
POWER_DIR := 04-propulsion-power-and-environment
EMBEDDED_DIR := 05-sensors-and-embedded-software
PERCEPTION_DIR := 06-estimation-and-sensor-fusion
GNC_DIR := 07-guidance-navigation-control
MISSION_DIR := 08-mission-autonomy-and-crew-station
VERIFICATION_DIR := 09-verification-and-validation
SAFETY_DIR := 10-safety-and-security
ASSURANCE_DIR := 13-assurance-hardening
EXTERNAL_DIR := 14-external-validation-readiness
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
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_embedded.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_perception.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_gnc.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_mission.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_verification.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_safety.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_assurance.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_external_validation.py

lint:
	$(RUFF) check $(TOOLCHAIN_DIR) $(ARCHITECTURE_DIR) $(MECHANICAL_DIR) $(POWER_DIR) $(EMBEDDED_DIR) $(PERCEPTION_DIR) $(GNC_DIR) $(MISSION_DIR) $(VERIFICATION_DIR) $(SAFETY_DIR) $(ASSURANCE_DIR) $(EXTERNAL_DIR)
	$(RUFF) format --check $(TOOLCHAIN_DIR) $(ARCHITECTURE_DIR) $(MECHANICAL_DIR) $(POWER_DIR) $(EMBEDDED_DIR) $(PERCEPTION_DIR) $(GNC_DIR) $(MISSION_DIR) $(VERIFICATION_DIR) $(SAFETY_DIR) $(ASSURANCE_DIR) $(EXTERNAL_DIR)

typecheck:
	$(MYPY) --strict $(TOOLCHAIN_DIR)/scripts $(TOOLCHAIN_DIR)/tests $(MECHANICAL_DIR) $(POWER_DIR) $(EMBEDDED_DIR) $(PERCEPTION_DIR) $(GNC_DIR) $(MISSION_DIR) $(VERIFICATION_DIR) $(SAFETY_DIR) $(ASSURANCE_DIR) $(EXTERNAL_DIR)

test:
	$(PYTHON) -m pytest $(TOOLCHAIN_DIR)/tests -q

check: check-toolchain validate lint typecheck test
