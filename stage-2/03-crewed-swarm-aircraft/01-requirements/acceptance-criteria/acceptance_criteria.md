# Acceptance Criteria and Phase Gates

- **Baseline:** P1 (2026-12-20)
- **Purpose:** Define objective evidence required before a phase is marked complete and before any verification claim is made. This is a civil/industrial design and planning baseline; it does not claim a certified, airworthy, or field-qualified product.

## Verification levels

| Code | Level | Meaning |
| :--- | :--- | :--- |
| A | Analysis | Mathematical derivation, trade study, mass/energy/coverage analysis, or static review |
| I | Inspection | Document/architecture/ICD/code/CAD review with traceable checklist |
| S | Simulation | Executed MIL/SIL/Monte Carlo or reference-model simulation with seeded, reproducible outputs |
| T | Test | Executed bench, HIL, Iron Bird, environmental, EMC, drop, or flight test under controlled procedures |
| D | Demonstration | Crew/HMI task demonstration or end-to-end scenario demonstration |

A simulation result is never labelled as a bench, environmental, or flight result. Missing tools are recorded as limitations or waivers rather than substituted claims. Review gates (SRR, PDR, CDR, TRR, PRR) are defined in [V-model gates](../v-model/v_model_gates.md).

## Phase-gate criteria

| Phase | Acceptance criteria | Required evidence | Status |
| :--- | :--- | :--- | :--- |
| P0 | Skeleton exists for all phase directories; toolchain probe runs; required tools pass and missing optional tools are explicit; baseline tests pass | `toolchain_report.md/json`, `pytest` result, CI workflow | Complete (2026-12-20) |
| P1 | CONOPS, SRS/SWR/SAF requirements, ADR-0001/ADR-0002, acceptance criteria, V-model gates, risk register and traceability CSV exist; traceability and boundary validators pass; every SYS is linked to at least one SWR and one SAF | Requirement documents, ADRs, `traceability_matrix.csv`, validator outputs/tests | Complete (2026-12-20; 36 SYS, 33 SWR, 23 SAF; 55 SYS-SWR and 48 SYS-SAF links; every SYS linked; 24 risks; boundary and traceability validators PASS; 14 baseline/toolchain tests) |
| P2 | System, airframe, electrical/power, avionics, software and crew-station architecture, ICD, state machines, EMC applicability matrix, standards baseline and preliminary DFM/DFA exist; interfaces, modes, failure behaviour and safety boundary traced to P1; PDR checklist passed | Architecture/ICD/state-machine docs, standards baseline, EMC matrix, PDR checklist, validators | Complete (2026-12-20; host-reference architecture only; overall `PASS_HOST_REFERENCE`, status `HOST_REFERENCE_ARCHITECTURE_ONLY_NOT_DESIGN_RELEASED`, disposition `PDR_COMPLETE_WITH_OPEN_ACTIONS`, claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`): 36 architecture components cover 36/36 SYS, 33/33 SWR and 23/23 SAF with proposed DAL A 14 / B 15 / C 7; ICD 49 signals with timeouts and fail-safe actions; 4 state machines (authority 7/14/2, FBW 6/12/2, payload gate 8/13/3 with 11 release interlocks, swarm 7/12/2); EMC 13 methods (12 planned `NOT_EXECUTED`, RS105 tailored out, no compliance claim); mass 26,000 kg = 15,900 empty + 200 crew + 5,000 payload + 4,900 fuel (payload 19.2 %); electrical 180 kW generation, 142 kW continuous, 172 kW peak; PDR 20 criteria PASS + 5 open actions (OA-01..OA-05); architecture validator PASS; 9 new tests (23 total); no CAD/FEA/EDA/target build/HIL/wind-tunnel/chamber/EMC/flight evidence |
| P3 | Aerodynamics, performance, mass, structures, CAD-as-code/STL, manufacturing drawings, tolerance, propulsion concept and material list exist and are reproducible | Aero/performance analysis, structural analysis, CAD/STL, BOM, drawings | Complete (2026-12-20; host-reference analysis and CAD-as-code only; overall `PASS_HOST_REFERENCE`, status `HOST_REFERENCE_ANALYSIS_ONLY_NOT_TESTED`, disposition `P3_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`, claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`): 8 Mach performance points (stall 57.75 m/s, take-off 588.6 m, landing 423.1 m, service ceiling 46,049 ft with the 55,000 ft target not met, max sustained Mach 0.92 dry with Mach 1.4 supercruise not met); V-n +9/−3 g limit and +13.5/−4.5 g ultimate; 8 structural load cases with 6 PASS / 2 FAIL (payload rail) and min SF 1.04; mass 26,000 kg with mission CG 10.442 m within limits and Iyy 116,439.5 kg·m²; 8 reference STL parts / 70 units watertight, manifold and build-volume fit; BOM 40 rows, tolerance 5/5, traceability 16 rows; boundary 10/10; mechanical validator PASS; 11 new tests (34 total); no wind tunnel, CFD, FEA, CNC, coupon, HIL, chamber, EMC or flight evidence |
| P4 | Propulsion, power, thermal, fuel/energy and environment design reported with margins | Propulsion/power analysis, thermal report, energy budget | Complete (2026-12-20; host-reference analysis only; overall `PASS_HOST_REFERENCE`, status `HOST_REFERENCE_ANALYSIS_ONLY_NOT_TESTED`, disposition `P4_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`, claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`): turbofan cycle 22 station rows at SLS and cruise; SLS thrust 232.48 kN (2 engines), cruise 189.43 kN, TSFC 1.0946 kg/(kgf h), OPR 30, T4 1,900 K, 9-point OPR sweep; electrical 180 kW generation, 143 kW continuous (37 kW / 20.6 % margin), 199 kW peak (19 kW deficit, load-shed plan sheds AESA 65 kW → 134 kW), converter losses 14.38 kW, emergency battery 25.5 min at 12 kW; thermal 8 nodes with 7 pass / 1 fail (TM-06 fuel heat sink, −6.46 K, OA-11); fuel 4,900 kg over 4 tanks, CG shift −0.245 m within limits, 0 kg imbalance; 6 bus-protection hysteresis rows (2–100); boundary 10/10; power/propulsion validator PASS; 10 new tests (44 total); no engine test cell, altitude chamber, fuel rig, thermal vacuum, EMC or flight evidence |
| P5 | Sensors, avionics, embedded software, dual-processor partition and IPC design build and pass host tests/static analysis/coverage | Firmware, avionics architecture, host verification report | Complete (2026-12-20; host-reference firmware only; overall `PASS_HOST_REFERENCE`, status `HOST_REFERENCE_FIRMWARE_ONLY_NOT_TARGET_BUILD`, disposition `P5_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`, claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`): C11 host firmware 10 sources / 12 headers / 9 test sources; host build PASS, 404 checks / 0 failures, analyzer PASS, UBSan PASS, 91.04 % lines / 78.7 % branch-taken (host only), stack max 64 B, rule scan PASS with `payload_gate.c` sole latch/cell caller; 8 tasks 19.78 % WCET / 32 % budget / 68 % headroom; 6 IPC messages 44.48 kbit/s; 6 memory regions 146/768 KiB, zero heap; 12 sensors; 12 partitions DAL A 4 / B 5 / C 3; target build `BLOCKED_NOT_EXECUTED`; boundary 10/10; embedded validator PASS; 10 new tests (54 total); no target build, HIL, bench, environmental, EMC or flight evidence |
| P6 | Estimation, sensor fusion, navigation integrity and fault scenarios pass with thresholds | Fusion/navigation report, scenario matrix, plots | Planned |
| P7 | Fly-by-wire, GNC, envelope protection, autopilot and crew takeover scenarios pass | GNC report, control-law tests, scenarios | Planned |
| P8 | Swarm coordination, mission autonomy, datalink, crew station, cockpit design and payload gate reference pass; boundary audit clean | Swarm/mission/HMI/payload reports, scenario matrix, boundary audit | Planned |
| P9 | MIL/SIL/digital-twin scenarios reproducible; HIL/bench/environmental/EMC/drop/flight test cards complete with pass/abort criteria; unexecuted cards `NOT_EXECUTED` | Verification report/summary, test cards, procedures, provenance | Planned |
| P10 | FMEA/FTA, STRIDE, safety/security case, compliance roadmap and release checklist complete with residual risks | FMEA/FTA/threat CSVs, safety case, compliance roadmap | Planned |
| P11 | Assurance hardening, SBOM, secure-update verifier, SIL bridge and boundary audit complete | Assurance report, SBOM, boundary audit | Planned |
| P12 | External campaign dossiers, toolchain/qualification plan, security roadmap, regulatory tracker and readiness gates complete; zero external executions claimed | P12 package and evidence summary | Planned |

## Quantitative thresholds and baseline targets

These are P1 acceptance targets, not demonstrated results. They may be refined only through change control with traceability updated. Platform-class numbers are configuration-controlled and will be fixed with the product owner in P2/P3.

- **Crew:** minimum one PIC on the flight deck; a mission operator station supports a second crew member. The crew can always inhibit payload release and take manual control.
- **Authority:** HITL two-step payload approval with a default 30 s countdown and default-deny expiry; authority transfer/reclaim explicit and time-bounded; crew override, RTB, release inhibit and emergency descent each ≤ 2 actions and ≤ 3 s in the HMI benchmark.
- **Payload:** at least six individually serialized non-hazardous payloads; exactly one released per command; release confirmation within a configured timeout (target ≤ 2 s); cell latch-out after use; post-release mass/CG update.
- **Release interlocks:** 100 % of invalid-release cases denied (site, clearance, envelope, inventory/lock, approval, authority/link, health). Any unknown input is denial. Physical safe/arm independent of software.
- **Friendly site:** multi-cue (geofence + cooperative ID + visual marker or crew confirmation) with fail-closed classification. A single spoofable cue never marks a site friendly.
- **Flight envelope and geofence:** envelope protection active in normal and alternate modes; predicted geofence breach warned and contained; containment has priority over mission completion.
- **Swarm:** authenticated encrypted link; separation monitoring and deconfliction; advisory task allocation only; break-safe on link loss; the crewed aircraft does not depend on the swarm for safety.
- **Navigation:** fused estimate with covariance and confidence index; sensor fault isolation; GNSS-denied degradation explicit; DAA output ≥ 5 Hz and ≤ 500 ms track-to-display latency.
- **Failsafe timing:** lost-link policy executes within the configured timeout; watchdog safe state and payload lock within the configured hardware window; tamper key zeroization and safe lock within their budgets; E-stop/emergency controls reachable.
- **Energy:** reserve floor with early-return trigger; at least 20 % power margin over worst-case mission load; alternate field margin.
- **Environment:** configured temperature, altitude, humidity, vibration, shock, ingress and EMC limits; no environmental or EMC qualification claimed without external chamber evidence.
- **Logging:** UTC timestamps, unique IDs, configuration hash, critical-preserving buffer, exportable evidence.
- **No prohibited functions:** zero excluded identifiers or interfaces; boundary audit at every phase gate; single payload-release gate; no second release path.

## P0/P1 executed verification summary (2026-12-20)

- Toolchain probe executed on the host; required tools present, optional tools recorded as missing.
- Baseline validator PASS: required P0/P1 documents and 15 phase directories exist; ADR/CONOPS boundary phrases present; roadmap marks P0/P1 complete and P2–P12 planned.
- Traceability validator PASS: 36 SYS, 33 SWR, 23 SAF; every SYS has at least one SWR and one SAF; parent columns match the matrix; no orphan SWR/SAF.
- Test suite PASS at P0/P1 (toolchain, baseline and traceability tests).
- No architecture, aerodynamic, structural, propulsion, firmware, simulation, HIL, bench, environmental, EMC, drop, flight or field evidence exists at P1.

## P2 executed verification summary (2026-12-20)

- Architecture validator (`validate_architecture.py`) PASS: 21 required P2 files present; all 36 SYS, 33 SWR and 23 SAF covered by 36 components; ICD 49 signals with unique IDs, known endpoints, timeouts and fail-safe actions, and hard-wired safe/arm/inhibit/watchdog discretes; 4 state machines with valid state references and the expected counts (payload gate 8/13/3 with 11 release interlocks); 13 EMC methods with only allowed statuses and RS105 tailored out; mass budget sums to 26,000 kg and electrical margins are positive; PDR checklist 20 PASS + 5 open actions; no forbidden backticked identifiers; discipline allocation present.
- Architecture test suite: 9 tests PASS (component coverage, ICD contract, state-machine structure, EMC no-claim, budget closure, PDR completeness, forbidden-token rejection, missing-document rejection), 23 tests total on the host.
- No CAD kernel, FEA solver, EDA tool, ARM target compiler, simulator, wind tunnel, HIL bench, Iron Bird, environmental chamber, EMC chamber or flight test was executed. All physical verification is `NOT_EXECUTED` and the certification basis is open (OA-01).

## P3 executed verification summary (2026-12-20)

- Mechanical/aero/manufacturing validator (`validate_mechanical.py`) PASS: 27 required P3 files present; README/report headings and honesty phrases present; parameter schema and 14 safety flags valid; design catalogue has 25 mass items, 8 load cases, 40 BOM rows, 5 tolerance stacks and 16 traceability rows; 8 performance Mach points consistent; V-n 8 points with +13.5/−4.5 g ultimate; 8 structural cases with SF and margin recomputed, 6 pass / 2 documented payload-rail failures; 25 mass items sum to 26,000 kg with CG within limits and positive Iyy; tolerance 5/5; 16 traceability rows resolve; 8 STL parts with matching SHA-256, watertight/manifold/single-shell/outward normals; boundary 10/10 with 0 forbidden hits and one payload-gate machine; provenance hashes current; deterministic temp-copy regeneration byte-identical.
- Generator executed with host Python 3.12.3 (stdlib only): `run_p3_analysis.py` - `P3 analysis: performance_points=8 load_cases=8 structural=8 mass_items=25 bom=40 tolerance=5 traceability=16 stl_parts=8 boundary=10/10 overall=PASS_HOST_REFERENCE`; `cad/generate_stls.py` - 8 STL parts / 70 units, watertight=True manifold=True.
- P3 test suite: 11 new tests (34 total) covering validator pass, performance consistency, V-n limits, structural margins/open actions, mass/CG/inertia, BOM/tolerance/traceability, STL manifest/hashes, boundary scan, provenance chain, tampered-margin rejection and synthetic forbidden-token rejection.
- No wind tunnel, CFD, FEA solver, slicer execution, CNC machine, material coupon, HIL, bench, environmental chamber, EMC laboratory or flight test was executed. All physical verification is `NOT_EXECUTED`.

## P4 executed verification summary (2026-12-20)

- Power/propulsion/thermal validator (`validate_power.py`) PASS: 22 required P4 files present; README/report headings and honesty phrases present; parameter schema and 14 safety flags valid; 22 engine station rows (SLS + CRZ, stations 0–9), 9-point OPR sweep, 10 power rows (8 loads + 2 sources), 8 thermal nodes, 4 fuel tanks, 6 bus-protection rows and 12 traceability rows; thrust/TSFC and efficiencies positive; continuous load 143 kW, peak 199 kW, generation 180 kW, 19 kW deficit with a 65 kW AESA shed plan, 14.38 kW converter losses and 25.5 min emergency endurance; thermal margins recomputed with TM-06 failing by 6.46 K; fuel CG within limits with −0.245 m shift; hysteresis positive; boundary 10/10 with 0 forbidden hits, one payload-gate machine and no afterburner; provenance current; deterministic temp-copy regeneration byte-identical.
- Generator executed with host Python 3.12.3 (stdlib only): `P4 analysis: stations=22 sweep=9 power=10 thermal=8 fuel=4 bus=6 traceability=12 boundary=10/10 overall=PASS_HOST_REFERENCE`.
- P4 test suite: 10 new tests (44 total) covering validator pass, engine stations/cycle, OPR sweep, power budget/shedding, thermal nodes/fuel-sink finding, fuel balance/CG, bus hysteresis, boundary scan, provenance chain and tampered-margin rejection.
- No engine test cell, altitude chamber, fuel rig, thermal vacuum, EMC laboratory, hardware converter or flight test was executed; all external verification is `NOT_EXECUTED`.
