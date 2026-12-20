# Changelog — Stage 2 / Project 03

All notable changes to the crewed swarm aircraft baseline are recorded here. The project follows a phase-gated V-model; each phase adds a reviewable artefact set.

## [P2] — 2026-12-20

### Added — P2 architecture and PDR baseline (host-reference architecture only)

- [P2 package](02-architecture/README.md), [system architecture](02-architecture/system-architecture/system_architecture.md), [airframe architecture](02-architecture/airframe-architecture/airframe_architecture.md), [power/propulsion architecture](02-architecture/power-and-propulsion-architecture/power_propulsion_architecture.md), [avionics architecture](02-architecture/avionics-architecture/avionics_architecture.md), [software architecture](02-architecture/software-architecture/software_architecture.md), [crew-station architecture](02-architecture/crew-station-architecture/crew_station_architecture.md), [ICD](02-architecture/icd/icd.md) (49 signals), [state machines](02-architecture/state-machines/state-machines.md), [EMC matrix](02-architecture/emc/emc_applicability_matrix.md), [standards baseline](02-architecture/standards/standards_baseline.md), [budgets](02-architecture/budgets/preliminary_budgets.md), [DFM/DFA plan](02-architecture/dfm-dfa/dfm_dfa_plan.md), [platform trade study](02-architecture/trade-studies/platform_configuration_trade_study.md), [architecture traceability](02-architecture/traceability/architecture_traceability.md) and [PDR checklist](02-architecture/pdr/pdr_checklist.md).
- **Discipline allocation:** [engineering-plan/discipline_allocation.md](00-program-management/engineering-plan/discipline_allocation.md) maps every requested discipline (aero, structures, CAD/CNC/BOM, engine internals, electrical, sensors, fusion, filters, GNC/FBW, AESA, cockpit, swarm, safety, V&V) to its phase and directory.
- **Architecture results:** 36 components cover 36/36 SYS, 33/33 SWR and 23/23 SAF (proposed DAL A 14 / B 15 / C 7); ICD 49 signals with timeouts and fail-safe actions; 4 state machines (authority 7/14/2, FBW 6/12/2, payload gate 8/13/3 with 11 release interlocks, swarm 7/12/2); EMC 13 methods (12 planned `NOT_EXECUTED`, RS105 tailored out, no compliance claim); mass 26,000 kg MTOW with 5,000 kg payload (19.2 %); electrical 180 kW generation / 142 kW continuous / 172 kW peak; PDR 20 PASS + 5 open actions (OA-01..OA-05).
- **Validators/tests:** `validate_architecture.py` checks required files/headings/honesty phrases, component coverage, ICD contract, state-machine structure, EMC statuses, budget closure, PDR completeness, boundary tokens and discipline allocation; 9 new architecture tests (23 total).
- **Honesty boundary:** no CAD kernel, FEA, EDA, target compiler, simulator, wind tunnel, HIL, Iron Bird, chamber, EMC laboratory or flight test was used. The certification basis is open and no certification or airworthiness claim is made.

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
