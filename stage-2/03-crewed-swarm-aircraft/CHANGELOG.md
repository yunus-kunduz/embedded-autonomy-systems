# Changelog — Stage 2 / Project 03

All notable changes to the crewed swarm aircraft baseline are recorded here. The project follows a phase-gated V-model; each phase adds a reviewable artefact set.

## [P12] — 2026-12-23

### Added — P12 external validation readiness and PRR input (planning reference)

- [P12 package](14-external-validation-readiness/README.md), [campaign dossiers](14-external-validation-readiness/readiness/p12_campaign_dossiers.md), [PRR input](14-external-validation-readiness/readiness/p12_prr_input.md) and [external validation report](14-external-validation-readiness/readiness/p12_external_validation_report.md).
- **Campaign dossiers:** 29 planned campaigns, 0 executed, covering all 22 P9 `NOT_EXECUTED` physical cards exactly once (HIL 3, BENCH 3, ENVIRONMENTAL 3, EMC 3, DROP 3, FIELD 3, FLIGHT 2, IRON_BIRD 2) plus 7 external campaigns (HIL integration, secure-boot bench, payload-gate bench, human factors, wind tunnel, engine cell, fuel rig). Every dossier records facility class, article serial (TBD), instrumentation, procedure, approvals, preconditions, pass/abort criteria, data package, gate and blocking reason; all remain `PLANNED_NOT_EXECUTED`.
- **Toolchain and qualification plan:** 15 items (ARM target toolchain, qualified analyser, MC/DC coverage, target trace, HIL, Iron Bird, EMC lab, environmental rigs, flight-test instrumentation, drop rig, human-factors facility, crypto validation and provisioner, SBOM provenance, DO-330 plan, FEA correlation); 0 executed.
- **Security roadmap:** 22 actions covering 18/18 P10 STRIDE threats, including all 5 residual HIGH (TH-01, TH-05, TH-10, TH-11, TH-18), plus crypto validation, hardware secure boot, SBOM provenance and an independent penetration test; 0 implemented.
- **Regulatory, partner and insurance tracker:** 29 actions = 20 P10 compliance items covered exactly once + 9 programme actions (partner, supplier, insurance ×2, authority ×2, legal, operations, independent review); 0 completed.
- **Readiness gates:** 10 fail-closed gates, all `BLOCKED_EXTERNAL`, 0 passed; PRR recommendation `PRR_NOT_READY_EXTERNAL_EXECUTION_REQUIRED`; operational release not authorized. All 12 declared open actions (OA-01…OA-11, OA-13) are linked to at least one external action.
- **Verification:** `validate_readiness.py` PASS; 7 new tests (**109 total**); boundary 15/15 with 0 forbidden identifier hits, one payload-gate state machine and 0 external execution claims.
- **Honesty boundary:** no external campaign, target build, HIL, bench, environmental, EMC, drop, flight, crypto-validation, penetration or certification test was executed. No certification, compliance or airworthiness claim is made.

### Added — Simulator mirror (P8-RevB, aligned with docs/simulator/aircraft/index.html)

- **damage_model.py:** shared `assess_impact` for crewed brain (CS-01) and drones; impact point (wing/engine/cockpit/payload/aft fuselage; drone rotor/battery/avionics), severity from speed + criticality, recovery probability from control/glide range/altitude; monotonic damage (RED never falls to YELLOW); drone statuses ACTIVE/DAMAGED/CRITICAL/DOWN/LOST_LINK; no cockpit ejection for drones.
- **threat_model.py:** inbound missile from 2300 m, proximity fuse / terminal evaluation at < 150 m, impact at range < 22 m or closeTime > 1.5 s (no endless orbit); decoy screening; defensive interceptor defeat at < 45 m.
- **payload_gate.py:** 11 interlocks (crew_approval, site_friendly, envelope, inventory_lock, mass_cg, authority, link, health, bay_door, area_clear, countdown), 2 s countdown, crew inhibit, 8 cells (6 loaded), one-hot latch (0x..), fail-closed deny with zero energy.
- **flight_phases.py:** GROUND → TAKEOFF_ROLL → AIRBORNE → LANDED / FORCED_LANDING / CRASHED; RTB approach; fuel burn; geofence breach; stall warning; damage-driven descent.
- **swarm_ai.py:** drone tasks ESCORT/RELAY/MAP/INSPECT/HANDOFF; 50 m minimum separation; RTB when recoverable, ditch when not; decoy screening diverts missile from brain.
- **crewed_brain.py:** host-reference Python mirror integrating damage, threat, payload gate, flight phases and swarm AI; preserves all existing `gate_interlocks`/`issue_task`/`decide_payload`/`summary` API (7 tests pass).
- **data/p8_parameters.json:** extended with world/geofence/site/home/base_types/route/mass/cells/damage/threat/swarm/flight_phases/swarm_ai blocks; authority modes now 5 (MANUAL added); traceability 16 entries.
- **analysis/run_p8_analysis.py:** new damage/threat/flight/swarm_ai analysis sections; generates p8_damage_model.csv, p8_threat_model.csv, p8_flight_phases.csv, p8_swarm_ai.csv; boundary 10/10; overall PASS_HOST_REFERENCE.
- **Verification:** `run_p8_analysis.py` PASS_HOST_REFERENCE; 7 crewed-brain tests pass; no certification or airworthiness claim.

## [P11] — 2026-12-20

### Added — P11 assurance hardening (host-reference)

- [P11 package](13-assurance-hardening/README.md), [traceability audit](13-assurance-hardening/traceability/p11_traceability_audit.md), [security and supply-chain report](13-assurance-hardening/security/p11_security_supply_chain_report.md) and [assurance report](13-assurance-hardening/verification/p11_assurance_report.md).
- **Traceability:** 92 requirements audited (36 SYS, 33 SWR, 23 SAF); 70 host-mapped, 22 justified physical-only, 0 unexplained gaps; all verification closures OPEN.
- **SBOM:** 39 reference components with 30 SHA-256 hashes; 0 supplier-qualified, no production BOM, vulnerability scan or licence audit.
- **Secure-update verifier:** 8 envelopes / 40 verification rows; 2 accepted, 6 rejected (rollback, hash mismatch, revoked key, debug path, unsigned, invalid signature); HMAC-SHA256 reference stand-in with `crypto_validation=false` and no hardware secure boot.
- **Artifact index:** 249 entries / 1,519,634 bytes with per-phase and overall SHA-256 digests.
- **Verification:** `validate_assurance.py` PASS; 5 new tests (**102 total**); boundary 10/10 with 0 forbidden hits and one payload-gate state machine.
- **Honesty boundary:** target secure boot, cryptographic validation, signed SBOM provenance and supplier qualification remain external. No certification or airworthiness claim.

## [P10] — 2026-12-20

### Added — P10 safety, security, compliance and release baseline (host-reference)

- [P10 package](10-safety-and-security/README.md) with FMEA, FTA, STRIDE threat model, safety/security case, compliance roadmap, release checklist and release manifest.
- **Safety and security:** FMEA 23 modes (4 residual HIGH/CRITICAL), FTA 2 trees / 13 basic events / 9 minimal cut sets, STRIDE 18 threats with 5 residual HIGH, 9 risk escalations.
- **Compliance and release:** 20-item compliance roadmap, all external and not executed; 12-item release checklist with 7 blocking items; release is not authorized.
- **Verification:** `validate_safety.py` PASS; boundary 8/8 with 0 forbidden hits; no certification, compliance or airworthiness claim.
- **Honesty boundary:** no certification, compliance, airworthiness or flight evidence exists.

## [P9] — 2026-12-20

### Added — P9 integration, verification and validation baseline (host-reference, TRR evidence)

- [P9 package](09-verification-and-validation/README.md), [simulation report](09-verification-and-validation/simulation/p9_simulation_report.md), [verification report](09-verification-and-validation/verification/p9_verification_report.md) and [physical test procedures](09-verification-and-validation/procedures/p9_physical_test_procedures.md).
- **MIL:** 48 read-only wrappers over the committed P3 structural (8), P6 GNSS (6), P7 margins (6) and P8 swarm (6) + payload (22) matrices; every scenario ID and status preserved, no re-simulation.
- **SIL:** 8/8 checks from the P5 host firmware report (build, tests, analyzer, UBSan, rule scan, 91.04 % lines, 78.7 % branches, 64 B stack).
- **Digital twin:** 5 seeds (901–905), reduced-order site/release/energy/separation model, 5/5 policy-compliant.
- **Monte Carlo:** 1,000 seeded trials across 5 categories; 0 unsafe; reduced-order screening, not a reliability or safety proof.
- **Requirement coverage:** 92/92 (36 SYS, 33 SWR, 23 SAF); 70 host-reference cards + 22 physical `NOT_EXECUTED` cards; all 92 closure `OPEN`; 22 physical cards have blank execution records and complete procedures.
- **Scenario matrix:** 88 rows (48 MIL + 8 SIL + 5 DT + 5 MC + 22 physical). Traceability 16. Boundary 8/8, 0 forbidden identifier hits, one payload-gate machine, `bench_or_field_evidence=NONE`.
- **Verification:** `validate_verification.py` PASS; 8 new tests (**89 total**).
- **Honesty boundary:** no HIL, bench, environmental chamber, EMC laboratory, drop, Iron Bird or flight test was executed; no certification or airworthiness claim is made.

## [P8] — 2026-12-20

### Added — P8 mission autonomy, swarm, crew station and payload baseline (host-reference)

- [P8 package](08-mission-autonomy-and-crew-station/README.md), [swarm coordination and autonomy](08-mission-autonomy-and-crew-station/swarm/swarm_coordination_and_autonomy.md), [encrypted datalink and link manager](08-mission-autonomy-and-crew-station/comms/encrypted_datalink_and_link_manager.md), [cockpit layout and reach](08-mission-autonomy-and-crew-station/crew_station/cockpit_layout_and_reach.md), [payload gate reference](08-mission-autonomy-and-crew-station/payload/payload_gate_reference.md), [security and SBOM reference](08-mission-autonomy-and-crew-station/security/security_and_sbom_reference.md) and [P8 exit checklist](08-mission-autonomy-and-crew-station/verification/p8_exit_checklist.md).
- **Swarm and authority:** 6 scenarios, min separation 50 m (limit 50 m), break-safe on conflict, payload delegation UNCREWED when sufficient / CREWED when insufficient, crew approval required in every release proposal, crewed aircraft continues on lost link/auth failure; 4 authority modes with two-step 30 s approval and DENY on expiry.
- **Payload gate:** 22-case Python mirror of the P5 C gate - nominal release (cell 2, release_count 1, latched 0x04), 11/11 interlock negatives denied with zero energy, unconfirmed release fault, same-cell re-arm denial and 8/8 one-hot cells.
- **Datalink and cockpit:** 6 messages / 24.256 kbit/s, duty 2.5 % <= 5 %, EIRP 18 <= 20 dBm, reference AEAD stand-in (`crypto_validation=false`); 12 cockpit controls with max reach 650 mm <= 700 mm and all critical controls physical.
- **SBOM:** 10 reference components, 0 supplier-qualified, no vulnerability scan or licence audit.
- **Verification:** `validate_mission.py` PASS; 9 new tests (**81 total**); boundary 10/10 with 0 forbidden identifier hits and one payload-gate state machine.
- **Honesty boundary:** no cockpit mock-up, human-factors trial, HIL, bench, environmental chamber, EMC laboratory or flight test was executed; no certification or airworthiness claim is made.

## [P7] — 2026-12-20

### Added — P7 fly-by-wire and GNC baseline (host-reference linear analysis)

- [P7 package](07-guidance-navigation-control/README.md), [control-law report](07-guidance-navigation-control/control/control_law_report.md), [stability-margins report](07-guidance-navigation-control/control/stability_margins_report.md), [autopilot-modes report](07-guidance-navigation-control/control/autopilot_modes_report.md), [crew-takeover report](07-guidance-navigation-control/control/crew_takeover_report.md) and [P7 exit checklist](07-guidance-navigation-control/verification/p7_exit_checklist.md).
- **Analysis:** short-period and roll-subsidence modes at 3 flight conditions; 6 closed-loop margin evaluations (pitch/roll) with 5 PASS / 1 FAIL (FC-03/roll 4.5 dB GM, 23.84° PM); envelope protection 6/6 commands limited; 9 autopilot modes with 16 transition rows (12 allowed / 4 denied) and a 9×9 matrix (12 allowed / 69 denied), every mode crew-engaged; crew takeover 3/4 PASS with TO-03 0.33 s > 0.30 s.
- **MATLAB-compatible models:** `matlab/short_period.m` and `matlab/roll_mode.m` executed with GNU Octave 8.4.0 (native MATLAB not installed); recorded output `matlab/octave_output.txt`.
- **PIL/HIL:** 6 scenarios, all `NOT_EXECUTED`.
- **Verification:** `validate_gnc.py` PASS; 9 new tests (**72 total**); boundary 10/10 with 0 forbidden identifier hits and one payload-gate state machine.
- **Honesty boundary:** no PIL/HIL, Iron Bird, bench, environmental chamber, EMC laboratory or flight test was executed; no certification or airworthiness claim is made.

## [P6] — 2026-12-20

### Added — P6 estimation, sensor fusion and navigation integrity (host-reference simulation)

- [P6 package](06-estimation-and-sensor-fusion/README.md), [Kalman filter report](06-estimation-and-sensor-fusion/estimation/kalman_filter_report.md), [sensor fusion report](06-estimation-and-sensor-fusion/estimation/sensor_fusion_report.md), [navigation integrity report](06-estimation-and-sensor-fusion/navigation/navigation_integrity_report.md), [terrain awareness and DAA](06-estimation-and-sensor-fusion/autonomy/terrain_awareness_and_daa.md), [AESA civil modes](06-estimation-and-sensor-fusion/autonomy/aesa_civil_modes.md) and [P6 exit checklist](06-estimation-and-sensor-fusion/verification/p6_exit_checklist.md).
- **Simulation:** seeded 2-D IMU/GNSS trajectory (120 s, 10 ms step); linear constant-velocity Kalman filter with predict/update equations, complementary filter and dead-reckoning comparison. Kalman position RMSE **0.6754 m** / velocity **0.3209 m/s**; complementary 0.3922 m; dead-reckoning 1.0552 m.
- **GNSS integrity:** 6 scenarios with innovation gate and exclusion after 3 consecutive rejects; **5,505 accepted / 235 rejected**; nominal max error **1.683 m**; 60 s and full-run dropouts excluded; step spoof bounded; **slow ramp spoof not detected** (open action).
- **Hysteresis:** fault latch trips at 3 consecutive bad samples and resets after 5 good (15-sample trace, 1 trip, 1 reset).
- **DAA and terrain:** 3 encounters with minimum CPA **15 m** and 3 warnings (advisory); terrain profile with 2 warnings / 1 caution and 40 m minimum clearance.
- **AESA:** 6 modes; ECM `NOT_IMPLEMENTED`; no electronic-attack function.
- **Verification:** `validate_perception.py` PASS; 9 new tests (**63 total**); boundary 10/10 with 0 forbidden identifier hits.
- **Honesty boundary:** no real sensor data, physics engine, HIL, bench, environmental chamber, EMC laboratory or flight test was executed; no certification or airworthiness claim is made.

## [P5] — 2026-12-20

### Added — P5 sensors, avionics, embedded software and CDR input (host-reference firmware)

- [P5 package](05-sensors-and-embedded-software/README.md), [firmware architecture](05-sensors-and-embedded-software/architecture/firmware_architecture.md), [sensor suite and models](05-sensors-and-embedded-software/architecture/sensor_suite_and_models.md), [dual-processor partition and IPC](05-sensors-and-embedded-software/architecture/dual_processor_partition_and_ipc.md), [PCB design intent](05-sensors-and-embedded-software/electronics/pcb_design_intent.md), [host verification report](05-sensors-and-embedded-software/firmware/reports/host_verification.md) and [CDR checklist](05-sensors-and-embedded-software/cdr_input/p5_cdr_checklist.md).
- **Firmware baseline:** C11 sources `air_data.c`, `app.c`, `crc.c`, `fbw.c`, `hal_sim.c`, `ipc.c`, `log.c`, `payload_gate.c`, `scheduler.c`, `watchdog.c`; 12 headers; 9 test sources. The payload gate is the sole latch/cell-energy caller (9 gate interlocks, one-hot cells, latch-out, service reset). Target HAL mapping for STM32H7 is design intent only.
- **Host verification:** strict C11 build PASS, 404 checks / 0 failures, GCC `-fanalyzer` PASS, UBSan PASS, gcov **91.04 % lines / 78.7 % branch-taken**, stack max **64 B**, rule scan PASS with 0 forbidden identifiers and no unauthorised energy callers. Target build **`BLOCKED_NOT_EXECUTED`** (no ARM toolchain/STM32CubeH7).
- **Architecture tables:** 8 tasks at 19.78 % WCET / 32 % budget / 68 % headroom; 6 IPC messages (44.48 kbit/s) with timeouts; 6 memory regions (146/768 KiB, zero heap); 12 sensors with operating states; 12 partitions with proposed DAL A 4 / B 5 / C 3.
- **Verification:** `validate_embedded.py` PASS; 10 new tests (**54 total**); boundary 10/10, 0 forbidden identifier hits, one payload-gate state machine, no excluded interface or second release path.
- **Honesty boundary:** no target build, target timing, HIL, bench, environmental chamber, EMC laboratory or flight test was executed; DAL assignments are proposals and no certification or airworthiness claim is made.

## [P4] — 2026-12-20

### Added — P4 propulsion, power, thermal and environment baseline (host-reference analysis)

- [P4 package](04-propulsion-power-and-environment/README.md), [engine design and operation](04-propulsion-power-and-environment/propulsion/engine_design_and_operation.md), [electrical power report](04-propulsion-power-and-environment/power/electrical_power_report.md), [thermal analysis](04-propulsion-power-and-environment/thermal/thermal_analysis_report.md), [environmental envelope](04-propulsion-power-and-environment/environment/environmental_envelope.md) and [CDR input checklist](04-propulsion-power-and-environment/cdr_input/p4_cdr_checklist.md).
- **Parameters and generator:** `data/p4_parameters.json` (schema 1.0, P4-RevA, `HOST_REFERENCE_ANALYSIS_ONLY_NOT_TESTED`, 14 safety flags) and stdlib `analysis/run_p4_analysis.py`.
- **Engine cycle:** mixed-flow low-bypass dry turbofan (no afterburner), 2 engines, 140 kg/s each, BPR 0.5, fan PR 4.0, OPR 30, T4 1,900 K, 2 × 90 kW ISG; 22 station rows at SLS and M0.85/12,192 m; SLS thrust **232.48 kN** total, cruise 189.43 kN, cruise TSFC **1.0946 kg/(kgf h)**, overall efficiency 0.1881; 9-point OPR sweep 24–40.
- **Electrical power:** 270 V DC primary + 28 V DC essential + emergency battery; 180 kW generation, 143 kW continuous (37 kW margin), 199 kW peak (19 kW deficit; shed AESA 65 kW → 134 kW), 14.38 kW converter losses, 6 kWh emergency battery (25.5 min at 12 kW); 6 bus-protection hysteresis pairs.
- **Fuel and thermal:** 4 tanks / 4,900 kg with collector→wings→aft burn, aircraft CG −0.245 m shift within limits and 0 kg imbalance; 8 lumped thermal nodes with 7 pass / 1 fail (TM-06 fuel heat sink, OA-11).
- **Environment:** 10 envelope items, all `ANALYSIS_ONLY_EXTERNAL_TEST_REQUIRED`.
- **Verification:** `validate_power.py` PASS; 10 new tests (**44 total**); boundary 10/10 with 0 forbidden identifier hits, one payload-gate state machine and a dry civil engine.
- **Honesty boundary:** no engine test cell, altitude chamber, fuel rig, thermal vacuum, EMC laboratory, hardware converter or flight test was executed; no certification or airworthiness claim is made.

## [P3] — 2026-12-20

### Added — P3 flight-dynamics, structures, mass and manufacturing baseline (host-reference analysis and CAD-as-code)

- [P3 package](03-flight-dynamics-and-aerodynamics/README.md), [performance report](03-flight-dynamics-and-aerodynamics/performance/performance_report.md), [structural analysis report](03-flight-dynamics-and-aerodynamics/structural/structural_analysis_report.md), [mass/CG report](03-flight-dynamics-and-aerodynamics/mass/mass_cg_report.md), [metal parts specification](03-flight-dynamics-and-aerodynamics/manufacturing/metal_parts_specification.md), [DFM/DFA review](03-flight-dynamics-and-aerodynamics/manufacturing/dfm_dfa_review.md) and [CDR input checklist](03-flight-dynamics-and-aerodynamics/cdr_input/p3_cdr_checklist.md).
- **Parameters and generators:** `data/p3_parameters.json` (schema 1.0, P3-RevA, `HOST_REFERENCE_ANALYSIS_ONLY_NOT_TESTED`, 14 safety flags) and `data/design_parameters.json` (materials, 25 mass items, 8 load cases, 40 BOM rows, 5 tolerance stacks, 16 traceability rows); stdlib `analysis/run_p3_analysis.py` and `cad/generate_stls.py`.
- **Performance (host analytical):** 8 Mach points at 12,192 m; stall 57.75 m/s clean, take-off 588.6 m, landing 423.1 m (within 1,500 m); service ceiling **46,049 ft** vs the 55,000 ft target (OA-07); max sustained **Mach 0.92 dry** vs the Mach 1.4 supercruise target with a **70.8 kN** thrust deficit (OA-06); V-n +9/−3 g limit, +13.5/−4.5 g ultimate, corner 128.5 m/s.
- **Structures (closed form, no FEA):** 8 load cases → 6 PASS / 2 FAIL (payload rail LC-05/LC-06, OA-08), min SF **1.04** vs required 1.5; wing root ultimate stress within the CFRP allowable; landing gear, cabin pressure and engine mount pass.
- **Mass/CG/inertia:** 25 items sum exactly to **26,000 kg**; empty 15,900 kg at 10.534 m; zero-fuel 21,100 kg at 10.312 m; mission CG 10.442 m within 9.8–12.0 m; payload **19.23 %**; **Iyy 116,439.5 kg·m²**; negative static margin at the preliminary aft limit (OA-09).
- **CAD-as-code:** 8 binary STL reference parts / **70 units**, all watertight, manifold, single-shell, outward-normal and build-volume fit; `exports/stl_manifest.json` with SHA-256. **NOT RELEASED FOR PRODUCTION.**
- **Manufacturing:** 40-row BOM/material list, 5/5 tolerance stacks, print profiles, metal-parts CNC reference dimensions (NOT RELEASED), DFM/DFA 10 PASS / 6 OPEN.
- **Verification:** `validate_mechanical.py` PASS; 11 new tests (**34 total**); boundary 10/10, 0 forbidden identifier hits, one payload-gate state machine, no excluded interface or second release path.
- **Honesty boundary:** no wind tunnel, CFD, FEA solver, slicer execution, CNC machine, material coupon, HIL, bench, environmental chamber, EMC laboratory or flight test was executed. All physical verification is `NOT_EXECUTED`; no certification or airworthiness claim is made.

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
