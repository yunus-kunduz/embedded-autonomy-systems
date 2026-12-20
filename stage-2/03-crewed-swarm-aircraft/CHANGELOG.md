# Changelog — Stage 2 / Project 03

All notable changes to the crewed swarm aircraft baseline are recorded here. The project follows a phase-gated V-model; each phase adds a reviewable artefact set.

## [P1] — 2026-12-20

### Added — P1 requirements, CONOPS and SRR baseline

- [CONOPS](01-requirements/conops/conops.md), [system requirements](01-requirements/system-requirements/system_requirements.md) (36 SYS in 11 categories), [software requirements](01-requirements/software-requirements/software_requirements.md) (33 SWR), [safety requirements](01-requirements/safety-requirements/safety_requirements.md) (23 SAF), [acceptance criteria](01-requirements/acceptance-criteria/acceptance_criteria.md), [V-model gates](01-requirements/v-model/v_model_gates.md), [traceability matrix](00-program-management/traceability/traceability_matrix.csv), [ADR-0002](00-program-management/decisions/ADR-0002-payload-release-and-crew-authority.md) and [risk register](00-program-management/risk-register/risk_register.md) (24 risks).
- **Traceability:** 55 SYS-SWR and 48 SYS-SAF links; every SYS linked to at least one SWR and one SAF; all 33 SWR and 23 SAF definitions linked from the matrix; parent columns match the matrix.
- **Validators/tests:** `validate_baseline.py` (documents, 15 phase directories, boundary statements, roadmap status, risk contiguity, matrix consistency, forbidden identifiers) and `validate_traceability.py`; initial toolchain/baseline/traceability test suite.
- **Scope boundary:** unarmed civil/industrial crewed aircraft; single fail-closed payload release gate with physical safe/arm and crew two-step approval; advisory swarm coordination; no excluded interface or second release path.
- **Honesty boundary:** no architecture, aerodynamic, structural, propulsion, firmware, simulation, HIL, bench, environmental, EMC, drop, flight, certification or field evidence exists at P1.

## [P0] — 2026-12-20

### Added — P0 programme setup and toolchain baseline

- Project skeleton for 15 phase directories, [README](README.md), [roadmap](00-program-management/roadmap/roadmap.md), [risk register](00-program-management/risk-register/risk_register.md), [ADR-0001](00-program-management/decisions/ADR-0001-product-scope-and-safety-boundary.md), [Makefile](Makefile), Stage 2 Project 03 CI workflow and toolchain probe.
- Toolchain probe reports the reference host capabilities and records missing optional tools (CAD, slicer, EDA, ROS 2, MATLAB/Simulink, ARM cross-compiler, target debugging) as limitations.
- No design, simulation, hardware, flight or certification evidence exists at P0.
