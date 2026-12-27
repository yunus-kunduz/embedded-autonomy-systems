# Stage 2 / Project 02 — Autonomous Biomimetic Marker Robot
# P0-P12 baseline entry points.

PYTHON ?= python3
RUFF ?= ruff
MYPY ?= mypy

TOOLCHAIN_DIR := 11-configuration-and-toolchain
MECHANICAL_DIR := 03-mechanical-design-and-manufacturing
POWER_DIR := 04-power-and-energy
EMBEDDED_DIR := 05-embedded-control-and-avionics
PERCEPTION_DIR := 06-perception-and-autonomy
MISSION_DIR := 07-mission-comms-and-hmi
PAYLOAD_DIR := 08-payload-and-cyber-security
VERIFICATION_DIR := 09-verification-and-validation
SAFETY_DIR := 10-safety-security-and-compliance
ASSURANCE_DIR := 13-assurance-hardening
EXTERNAL_DIR := 14-external-validation-readiness
SWARM_DIR := 07-mission-comms-and-hmi/swarm
SWARM_CORE_SRC := ../swarm-core/src

.PHONY: check-toolchain validate lint typecheck test check p12-evidence p12-check

check-toolchain:
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/check_toolchain.py --no-timestamp \
		--output $(TOOLCHAIN_DIR)/toolchain-verification/toolchain_report.md \
		--json-output $(TOOLCHAIN_DIR)/toolchain-verification/toolchain_report.json

validate:
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_traceability.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_baseline.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_architecture.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_mechanical.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_power.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_embedded.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_perception.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_mission.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_payload.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_verification.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_safety.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_assurance.py
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_external_validation.py

lint:
	$(RUFF) check $(TOOLCHAIN_DIR) $(MECHANICAL_DIR) $(POWER_DIR) $(EMBEDDED_DIR) $(PERCEPTION_DIR) $(MISSION_DIR) $(PAYLOAD_DIR) $(VERIFICATION_DIR) $(SAFETY_DIR) $(ASSURANCE_DIR) $(EXTERNAL_DIR)
	$(RUFF) format --check $(TOOLCHAIN_DIR) $(MECHANICAL_DIR) $(POWER_DIR) $(EMBEDDED_DIR) $(PERCEPTION_DIR) $(MISSION_DIR) $(PAYLOAD_DIR) $(VERIFICATION_DIR) $(SAFETY_DIR) $(ASSURANCE_DIR) $(EXTERNAL_DIR)

typecheck:
	MYPYPATH=$(SWARM_CORE_SRC):$(SWARM_DIR) $(MYPY) --strict $(TOOLCHAIN_DIR)/scripts $(TOOLCHAIN_DIR)/tests $(MECHANICAL_DIR) $(POWER_DIR) $(EMBEDDED_DIR) $(PERCEPTION_DIR) $(MISSION_DIR) $(PAYLOAD_DIR) $(VERIFICATION_DIR) $(SAFETY_DIR) $(ASSURANCE_DIR) $(EXTERNAL_DIR)

test:
	$(PYTHON) -m pytest $(TOOLCHAIN_DIR)/tests -q

p12-evidence:
	$(PYTHON) $(EXTERNAL_DIR)/analysis/run_p12_analysis.py

p12-check: p12-evidence
	$(PYTHON) $(TOOLCHAIN_DIR)/scripts/validate_external_validation.py
	$(PYTHON) -m pytest $(TOOLCHAIN_DIR)/tests/test_external_validation.py -q

check: check-toolchain validate lint typecheck test
