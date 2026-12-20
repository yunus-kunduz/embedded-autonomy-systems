# Project 03 — Crewed Swarm Aircraft

Stage 2 / Project 03 is a single industrial product baseline for an **unarmed, civil/industrial crewed aircraft** that coordinates a swarm of uncrewed aircraft and carries **visible, recoverable, non-hazardous civil payloads** for release at surveyed, geofenced, crew-approved sites.

The product targets infrastructure and boundary inspection, mapping, environmental survey, search-and-rescue support, communication relay, and disaster-relief logistics. It is **not a weapon system**, and it carries **no explosive, incendiary, or pyrotechnic payload** and no hidden injury-causing debris.

- **Crew:** at least one pilot-in-command on the flight deck; a mission operator station supports a second crew member.
- **Control:** crewed manual, augmented, human-in-the-loop (HITL), human-on-the-loop (HOTL), and autonomous contingency modes with always-visible authority.
- **Swarm:** coordination node for Stage 2 / Project 01 uncrewed aircraft over an authenticated civil datalink; task allocation is advisory to the crew.
- **Payload:** six or more individually serialized non-hazardous payloads released one at a time through a single fail-closed gate with a physical safe/arm interlock.
- **Propulsion/power:** redundant hybrid propulsion and electrical power with defined failure behaviour.
- **Avionics:** flight-critical real-time computer with an independent watchdog; mission/application processor is advisory and has no direct actuator or release authority.
- **Navigation:** multi-sensor fusion (IMU, GNSS/RTK, air data, visual, ranging, radar), terrain awareness, traffic awareness, and DAA.
- **Security:** authenticated encrypted links, anti-replay, per-device keys, non-destructive tamper response, secure-update hooks.

## Safety and scope boundary

[ADR-0001](00-program-management/decisions/ADR-0001-product-scope-and-safety-boundary.md) fixes the product scope and [ADR-0002](00-program-management/decisions/ADR-0002-payload-release-and-crew-authority.md) fixes payload release and crew authority.

**In scope:** visible, recoverable, non-hazardous civil payloads; crewed and supervised-autonomous operation; cooperative civil swarm coordination; inspection, mapping, monitoring, relay, and disaster-response support.

**Out of scope and not implemented, simulated, or planned:** weapons, effectors, munitions, warheads, explosives, incendiaries, pyrotechnic actuators, targeting or engagement functions, combat coordination, covert placement, autonomous release without crew approval, destructive anti-tamper, and any second or hidden release path. The project contains no excluded functionality; supplier binaries and runtime images are boundary-audited.

## Status

| Phase | Scope | Status |
| :--- | :--- | :--- |
| P0 | Programme setup, toolchain probe, CI, roadmap, risk register, ADR-0001 | **Complete** (2026-12-20) |
| P1 | CONOPS, SRS/SWR/SAF, acceptance criteria, V-model gates, ADR-0002, traceability, validators | **Complete** (2026-12-20) |
| P2 | System/airframe/power/avionics/software/crew-station architecture, ICD, state machines, EMC matrix, standards baseline, PDR | **Complete** (2026-12-20; host-reference architecture only; overall `PASS_HOST_REFERENCE`; status `HOST_REFERENCE_ARCHITECTURE_ONLY_NOT_DESIGN_RELEASED`; disposition `PDR_COMPLETE_WITH_OPEN_ACTIONS`; claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`; 36 components cover 36/36 SYS, 33/33 SWR, 23/23 SAF; ICD 49 signals; 4 state machines; EMC 13 methods, no compliance claim; PDR 20 PASS + 5 open actions; no CAD/FEA/EDA/HIL/flight evidence) |
| P3 | Aerodynamics, performance, structures, mass, CAD/STL, manufacturing drawings, CNC dimensions, BOM, DFM/DFA | **Complete** (2026-12-20; host-reference analysis and CAD-as-code only; overall `PASS_HOST_REFERENCE`; status `HOST_REFERENCE_ANALYSIS_ONLY_NOT_TESTED`; disposition `P3_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`; claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`; 8 Mach points, ceiling 46,049 ft (OA-07), max dry M0.92 (OA-06), 8 structural cases 6 pass/2 fail (OA-08), mass/CG closes, 8 STL parts/70 units, BOM 40, tolerance 5/5, boundary 10/10; no wind tunnel/FEA/CNC/HIL/flight evidence) |
| P4 | Propulsion, power, thermal and environment design | **Complete** (2026-12-20; host-reference analysis only; overall `PASS_HOST_REFERENCE`; status `HOST_REFERENCE_ANALYSIS_ONLY_NOT_TESTED`; disposition `P4_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`; claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`; turbofan cycle 22 station rows, SLS 232.48 kN, cruise 189.43 kN, TSFC 1.0946, OPR 30, T4 1,900 K; power 180 kW generation / 143 kW continuous / 199 kW peak with 19 kW deficit and shed plan; thermal 7/8 nodes, TM-06 fuel sink shortfall (OA-11); fuel 4,900 kg, CG within limits; boundary 10/10; no engine cell, altitude chamber, fuel rig, thermal vacuum, EMC or flight evidence) |
| P5 | Sensors, avionics, embedded software, dual-processor partition, CDR | **Complete** (2026-12-20; host-reference firmware only; overall `PASS_HOST_REFERENCE`; status `HOST_REFERENCE_FIRMWARE_ONLY_NOT_TARGET_BUILD`; disposition `P5_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`; claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`; host build/tests/analyzer/UBSan PASS with 404 checks, 91.04 % lines / 78.7 % branch, 64 B stack; rule scan PASS; target build `BLOCKED_NOT_EXECUTED`; boundary 10/10; no HIL/bench/chamber/EMC/flight evidence) |
| P6 | Estimation, sensor fusion, navigation integrity | **Complete** (2026-12-20; host-reference simulation only; overall `PASS_HOST_REFERENCE`; status `HOST_REFERENCE_SIMULATION_ONLY_NOT_TESTED`; disposition `P6_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`; claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`; Kalman 0.6754 m / 0.3209 m/s RMSE; 6 GNSS scenarios with dropouts excluded and slow-ramp spoof open; hysteresis 1 trip/1 reset; DAA 3 encounters min CPA 15 m; terrain 2 warnings; AESA no electronic attack; boundary 10/10; no real-sensor/HIL/flight evidence) |
| P7 | Fly-by-wire, GNC, envelope protection, autopilot, crew takeover | **Complete** (2026-12-20; host-reference linear analysis only; overall `PASS_HOST_REFERENCE`; status `HOST_REFERENCE_SIMULATION_ONLY_NOT_TESTED`; disposition `P7_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`; claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`; 6 stability loops 5 PASS with FC-03/roll failing; 6/6 envelope limits; 9-mode matrix 12/69; crew takeover 3/4, TO-03 0.33 s open; Octave reference scripts executed; 6 PIL/HIL `NOT_EXECUTED`; boundary 10/10; no HIL/flight evidence) |
| P8 | Swarm autonomy, datalink, crew station/cockpit, payload gate, security reference | **Complete** (2026-12-20; host-reference simulation and documents only; overall `PASS_HOST_REFERENCE`; status `HOST_REFERENCE_SIMULATION_ONLY_NOT_TESTED`; disposition `P8_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`; claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`; swarm 6 scenarios min separation 50 m, delegation rules; payload gate 22/22 with 11 negatives denied; 4 authority modes; datalink 24.256 kbit/s; cockpit 12 controls with critical physical; SBOM 10 reference components; boundary 10/10; no HIL/flight evidence) |
| P9 | MIL/SIL/digital twin, Monte Carlo, HIL/bench/environmental/EMC/drop/flight test cards (TRR) | **Complete** (2026-12-20; host-reference and host-simulation only; overall `PASS_HOST_REFERENCE`; disposition `P9_HOST_REFERENCE_BASELINE_COMPLETE_WITH_PHYSICAL_OPEN`; MIL 48, SIL 8/8, digital twin 5 seeds, Monte Carlo 1,000 trials with 0 unsafe (screening only), coverage 92/92 with 70 host + 22 physical `NOT_EXECUTED`, boundary 8/8; no HIL/flight evidence) |
| P10 | FMEA/FTA, STRIDE, safety/security case, compliance roadmap, release baseline | **Complete** (2026-12-20; host-reference assurance only; FMEA 23/23, FTA 9 minimal cut sets, STRIDE 18 with 5 residual HIGH, compliance 20, release checklist 12 with release not authorized, boundary 8/8; no certification/airworthiness/compliance claim) |
| P11 | Assurance hardening, SBOM, secure-update verifier, SIL bridge, boundary audit | Planned |
| P12 | External-validation readiness, PRR input | Planned |

**P1 baseline numbers:** 36 system requirements in 11 categories (`PLT`, `PRP`, `NAV`, `GNC`, `SWM`, `COM`, `HMI`, `AUT`, `ENV`, `OPS`, `SEC`), 33 software requirements, 23 safety requirements, 55 SYS→SWR and 48 SYS→SAF links, every SYS linked to at least one SWR and one SAF, 24 risks. All requirements carry a verification method. No architecture, aerodynamic, structural, propulsion, firmware, simulation, HIL, bench, environmental, EMC, drop, flight or field evidence exists at P1.

**P2 baseline numbers:** host-reference architecture baseline (status `HOST_REFERENCE_ARCHITECTURE_ONLY_NOT_DESIGN_RELEASED`, disposition `PDR_COMPLETE_WITH_OPEN_ACTIONS`, overall `PASS_HOST_REFERENCE`, claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`, revision P2-RevA): reference configuration 26,000 kg MTOW (envelope 24,000–27,500), 5,000 kg payload (19.2 %, envelope 4,500–6,000), tandem 2 crew (OPV-capable), blended wing-body with trapezoidal wing and LERX, field length ≤ 1,500 m, cruise Mach 0.85–0.92, supercruise target Mach 1.4+, ceiling 55,000 ft; 36 architecture components (14 hardware/22 system-software groups) cover 36/36 SYS, 33/33 SWR and 23/23 SAF with proposed DAL A 14 / B 15 / C 7; ICD 49 controlled signals with source, destination, type, units, range, rate, timeout, fail-safe action and safety class (safe/arm, inhibit and watchdog hard-wired); 4 state machines (SM-AUTH-001 7 states/14 transitions/2 global, SM-FBW-001 6/12/2, SM-PG-001 8/13/3 with 11 release interlocks, SM-SWM-001 7/12/2); 13-method MIL-STD-461-style EMC applicability matrix (12 planned `NOT_EXECUTED`, RS105 tailored out, no compliance claim); mass budget 8,200 structure + 4,200 propulsion + 2,300 systems/avionics + 500 furnishings + 700 contingency = 15,900 empty + 200 crew + 5,000 payload + 4,900 fuel = 26,000; electrical 2 × 90 kW ISG = 180 kW generation, 142 kW continuous (21 % margin), 172 kW peak (4.4 % margin), 270 V DC primary + 28 V DC essential + emergency battery; standards baseline ARP4754A/4761, DO-178C/254, DO-160G, DO-326A, MIL-STD-1472H/3009, EMC methods, with the certification basis OPEN (OA-01); DFM/DFA 8 PASS / 8 OPEN; PDR 20 checklist criteria PASS + 5 open actions; architecture validator PASS; 9 new tests / 23 total; no CAD kernel, FEA, EDA, target build, HIL, Iron Bird, wind tunnel, chamber, EMC laboratory or flight test was used.

**P3 baseline numbers:** host-reference analysis and CAD-as-code baseline (status `HOST_REFERENCE_ANALYSIS_ONLY_NOT_TESTED`, disposition `P3_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`, overall `PASS_HOST_REFERENCE`, claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`, revision P3-RevA): reference 26,000 kg MTOW, 78 m² wing, 13.5 m span, AR 2.337, wing loading 333.33 kg/m²; analytical performance at 12,192 m gives stall 57.75 m/s clean (49.25 take-off / 47.16 landing), take-off distance 588.6 m, landing distance 423.1 m (both within 1,500 m), cruise climb 10.33 m/s, service ceiling 46,049 ft versus the 55,000 ft target (OA-07), and maximum sustained Mach 0.92 dry at 45,000 ft versus the Mach 1.4 supercruise target with a 70.8 kN thrust deficit (OA-06); V-n +9/−3 g limit and +13.5/−4.5 g ultimate with corner speed 128.5 m/s; 8 closed-form structural cases (wing bending, landing gear, payload rail/bay, cabin pressure, engine mount) give 6 pass / 2 fail (LC-05/LC-06 payload rail, OA-08) and min SF 1.04 against a required 1.5; mass model 25 items closes exactly to 26,000 kg, empty 15,900 kg at 10.534 m, zero-fuel 21,100 kg at 10.312 m, mission CG 10.442 m within the 9.8–12.0 m limits, payload 19.23 % and Iyy 116,439.5 kg·m², with a negative static margin at the preliminary aft limit (OA-09); 8 CAD-as-code binary STL reference parts / 70 units, all watertight, manifold, single-shell, outward-normal and build-volume fit; 40-row material/BOM list, 5/5 tolerance stacks, 16 traceability rows, 10/10 boundary checks with 0 forbidden identifier hits and one payload-gate state machine; 3 SVG plots, 6 reports/documents, provenance for parameters/catalog/generator/inputs/outputs; 11 new tests / 34 total; no wind tunnel, CFD, FEA, CNC, material coupon, HIL, chamber, EMC or flight evidence.

**P4 baseline numbers:** host-reference propulsion/power/thermal/environment baseline (status `HOST_REFERENCE_ANALYSIS_ONLY_NOT_TESTED`, disposition `P4_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`, overall `PASS_HOST_REFERENCE`, claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`, revision P4-RevA): mixed-flow low-bypass dry turbofan (2 engines, 140 kg/s each, BPR 0.5, fan PR 4.0, OPR 30, T4 1,900 K, 2 × 90 kW ISG) modelled at sea-level static and M0.85/12,192 m with 22 station rows (stations 0–9); SLS thrust **232.48 kN** total, cruise design thrust 189.43 kN, cruise TSFC **1.0946 kg/(kgf h)**, cruise overall efficiency 0.1881, 9-point OPR sweep (24–40); electrical architecture 270 V DC primary + 28 V DC essential + emergency battery, **180 kW** generation, **143 kW** continuous load (37 kW / 20.6 % margin), **199 kW** peak (19 kW deficit; load-shed plan sheds the 65 kW AESA → 134 kW), 14.38 kW converter losses, 6 kWh emergency battery (5.1 kWh usable) giving **25.5 min** at 12 kW; fuel system 4 tanks / 4,900 kg, burn sequence collector→wings→aft, aircraft CG shift **−0.245 m** from 10.557 to 10.312 m within 9.8–12.0 m, 0 kg wing imbalance; thermal 8 lumped nodes with **7 pass / 1 fail** (TM-06 fuel heat sink at −6.46 K because the cruise fuel flow is only 1.0289 kg/s for 105.9 kW of component heat, OA-11); 6 bus-protection hysteresis pairs (2–100 V/A); 12 traceability rows; boundary 10/10, 0 forbidden identifier hits, one payload-gate state machine, dry engine with no afterburner; 4 SVG plots, 5 reports + CDR checklist, provenance; 10 new tests / 44 total; OA-10 thrust-model reconciliation and OA-11 fuel heat-sink shortfall opened; no engine test cell, altitude chamber, fuel rig, thermal vacuum, EMC or flight evidence.

**P5 baseline numbers:** host-reference firmware and avionics baseline (status `HOST_REFERENCE_FIRMWARE_ONLY_NOT_TARGET_BUILD`, disposition `P5_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`, overall `PASS_HOST_REFERENCE`, claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`, revision P5-RevA): C11 flight-critical firmware with **10 production sources / 12 headers / 9 test sources**; strict C11 host build **PASS**, **404 checks / 0 failures**, GCC `-fanalyzer` **PASS**, UBSan **PASS**, gcov **91.04 % lines / 78.7 % branch-taken** (host only), host stack max **64 B**, rule scan **PASS** with `payload_gate.c` the sole latch/cell-energy caller and 0 forbidden identifiers; **target build `BLOCKED_NOT_EXECUTED`** (ARM toolchain/STM32CubeH7 absent); 8-task schedule at 200/200/50/50/10/20/20/200 Hz with **19.78 % WCET utilisation**, **32 % budget**, **68 % headroom**; 6-message IPC contract (**44.48 kbit/s**, every message timed out); 6 memory regions **146/768 KiB** used with **zero heap**; **12 sensors** with operating states and fusion roles; **12 partitions** with proposed DAL **A 4 / B 5 / C 3**; 3 architecture documents + electronics design intent + CDR checklist; boundary **10/10**, 0 forbidden hits, one payload-gate state machine; 10 new tests / **54 total**; no target build, HIL, bench, environmental, EMC or flight evidence.

**P6 baseline numbers:** host-reference simulation baseline (status `HOST_REFERENCE_SIMULATION_ONLY_NOT_TESTED`, disposition `P6_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`, overall `PASS_HOST_REFERENCE`, claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`, revision P6-RevA): seeded 2-D trajectory simulation (seed 6201, 120 s, 10 ms step, IMU 200 Hz, GNSS 10 Hz, Gaussian noise) with a linear Kalman filter, complementary filter and dead-reckoning; **6 filter rows**: Kalman position RMSE **0.6754 m** and velocity RMSE **0.3209 m/s**, complementary 0.3922 m, dead-reckoning **1.0552 m** (Kalman meets the 5 m/1 m·s⁻¹ targets and beats dead-reckoning); **6 GNSS integrity scenarios** with innovation gating and consecutive-reject exclusion: **5,505 accepted / 235 rejected**, nominal max position error **1.683 m** with no alert, 60 s and full-run dropouts excluded from GNSS (protection level alerts), step spoof bounded below 10 m, **slow ramp spoof NOT detected** (21.572 m max error, open action); **fault-latch hysteresis** over 15 samples with trip at 3 consecutive bad samples and reset after 5 good (1 trip, 1 reset, final unlatched); **DAA 3 encounters** (head-on, crossing, overtaking) with minimum CPA **15 m**, 3 warnings, all below the 50 m separation target, advisory only to the crew; **terrain awareness** 6 profile points with 2 warnings / 1 caution and minimum clearance **40 m**; **AESA civil modes** 6 rows with 5 host-reference civil modes and ECM `NOT_IMPLEMENTED` (no electronic attack); boundary **10/10**, 0 forbidden identifier hits, one payload-gate state machine; 4 SVG plots, 6 reports/checklists, provenance; 9 new tests / **63 total**.

**P7 baseline numbers:** host-reference FBW/GNC baseline (status `HOST_REFERENCE_SIMULATION_ONLY_NOT_TESTED`, disposition `P7_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`, overall `PASS_HOST_REFERENCE`, claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`, revision P7-RevA): linear short-period and roll-subsidence modes at 3 flight conditions (80/250/400 m·s⁻¹); **6 stability-margin loops** (pitch/roll at each condition) with **5 PASS / 1 FAIL** (FC-03/roll gain margin 4.5 dB and phase margin 23.84° below the 6 dB/45° targets), minimum GM 4.5 dB and PM 23.84°; **envelope protection 6/6** commands limited (alpha, load factor, roll, low/high airspeed, pitch rate); **9 autopilot modes** with **16 transition rows** (12 allowed / 4 denied) and a full **9×9 matrix** of 12 allowed / 69 denied, every mode requiring crew engagement; **crew takeover 4 budgets**, 3 PASS / 1 FAIL (TO-03 autopilot→manual 0.33 s > 0.30 s requirement), maximum 0.33 s; **2 MATLAB/Octave-compatible reference scripts** executed in GNU Octave 8.4.0 (native MATLAB absent); **6 PIL/HIL scenarios all `NOT_EXECUTED`**; boundary **10/10**, 0 forbidden identifier hits, one payload-gate state machine; 3 SVG plots, 5 reports/checklists, provenance; 9 new tests / **72 total**.

**P8 baseline numbers:** host-reference swarm/crew-station/payload baseline (status `HOST_REFERENCE_SIMULATION_ONLY_NOT_TESTED`, disposition `P8_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`, overall `PASS_HOST_REFERENCE`, claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`, revision P8-RevA): **6 swarm scenarios** with minimum separation **50 m** against the 50 m limit, break-safe in the conflict case, payload delegation **UNCREWED when sufficient / CREWED when insufficient**, crew approval required everywhere and the crewed aircraft continuing in all; **payload gate 22-case Python mirror** of the P5 C gate: nominal cell 2 release (release_count 1, latched **0x04**), **11/11 interlock negatives denied with zero energy**, unconfirmed release → `FAULT_LOCKED`, same-cell re-arm denied, **8/8 one-hot cells**; **4 authority modes** with two-step **30 s** approval and **DENY on expiry**; **6-message datalink budget 24.256 kbit/s**, duty 2.5 % ≤5 %, EIRP 18 ≤20 dBm, reference AEAD stand-in with **crypto_validation=false**; **12 cockpit controls**, max reach **650 mm** ≤700 mm, all critical controls **physical** and guarded/dedicated; **10-component reference SBOM** with 0 supplier-qualified; boundary **10/10**, 0 forbidden identifier hits, one payload-gate state machine; 3 SVG plots, 6 reports/checklists, provenance; 9 new tests / **81 total**.

**P9 baseline numbers:** host-reference/host-simulation V&V baseline (status `HOST_REFERENCE_ONLY_NOT_BENCH_VERIFIED`, disposition `P9_HOST_REFERENCE_BASELINE_COMPLETE_WITH_PHYSICAL_OPEN`, overall `PASS_HOST_REFERENCE`, claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`, revision P9-RevA): **MIL 48** wrappers over committed P3 8 / P6 6 / P7 6 / P8 6 swarm + 22 payload rows with IDs preserved; **SIL 8/8** checks from the P5 host report (build, tests, analyzer, UBSan, rule scan, 91.04 % lines, 78.7 % branches, 64 B stack); **digital twin 5/5** seeds policy-compliant; **Monte Carlo 1,000** seeded trials across 5 categories with **0 unsafe** (reduced-order screening, not a reliability proof); **92-requirement coverage** = 70 host-reference cards + 22 physical `NOT_EXECUTED` cards, all 92 closure `OPEN`; **scenario matrix 88** rows; 16 traceability rows; boundary **8/8**, 0 forbidden identifier hits, one payload-gate state machine, `bench_or_field_evidence=NONE`; 8 new tests / **89 total**.

## Repository layout

```text
03-crewed-swarm-aircraft/
├── 00-program-management/        # roadmap, risk register, ADRs, traceability
├── 01-requirements/              # CONOPS, SYS/SWR/SAF, acceptance criteria, V-model gates
├── 02-architecture/              # P2: system, airframe, propulsion, avionics, software, crew station, ICD, state machines, EMC, standards, budgets, DFM/DFA, PDR
├── 03-flight-dynamics-and-aerodynamics/  # P3: aero, performance, structures, CAD, manufacturing
├── 04-propulsion-power-and-environment/  # P4: propulsion, power, thermal, environment
├── 05-sensors-and-embedded-software/  # P5: sensors, avionics, flight-critical firmware, partition/IPC
├── 06-estimation-and-sensor-fusion/  # P6: estimation, fusion, navigation integrity
├── 07-guidance-navigation-control/  # P7: FBW, GNC, envelope protection, autopilot
├── 08-mission-autonomy-and-crew-station/  # P8: swarm, mission, datalink, HMI, cockpit
├── 09-verification-and-validation/  # P9: MIL/SIL/DT/MC, test cards, procedures
├── 10-safety-and-security/       # P10: FMEA/FTA, STRIDE, safety case, compliance
├── 11-configuration-and-toolchain/  # toolchain probe, validators, tests
├── 12-results-and-evidence/      # generated evidence
├── 13-assurance-hardening/      # P11: traceability, SBOM, update verifier, boundary
└── 14-external-validation-readiness/  # P12: campaign dossiers, trackers, readiness gates
```

## Quick checks

```bash
cd stage-2/03-crewed-swarm-aircraft

# Toolchain probe (writes Markdown + JSON reports)
make check-toolchain

# Baseline/boundary, traceability, architecture, P3 mechanical/aero, P5 embedded, P6 perception, P7 GNC, P8 mission/payload and P9 verification validators
make validate

# Test suite (toolchain, traceability, baseline/boundary, architecture, mechanical/aero, embedded, perception, GNC, mission/payload, verification)
make test

# P3 CAD-as-code and analysis regeneration (deterministic)
python3 03-flight-dynamics-and-aerodynamics/cad/generate_stls.py
python3 03-flight-dynamics-and-aerodynamics/analysis/run_p3_analysis.py
python3 11-configuration-and-toolchain/scripts/validate_mechanical.py

# Everything above
make check
```

The validators are dependency-free Python 3.10–3.12 standard-library tools.

## Toolchain and evidence honesty

The P0 probe records what is actually installed. Python, Git, GCC/G++, Make, gcov, Octave, pytest, hypothesis, mypy, and ruff are expected on the reference host; CAD (OpenSCAD/FreeCAD), slicers, KiCad/Altium, ROS 2, Gazebo/Webots, MATLAB/Simulink, ARM cross-compiler, OpenOCD, and QEMU ARM may be missing and are recorded honestly. Missing tools are limitations, not substituted claims.

No physical prototype, HIL bench, environmental chamber, EMC chamber, drop rig, flight-test article, or certification exists in this baseline. No airworthiness, MIL-STD compliance, or production readiness is claimed.

## Documentation index

- [CONOPS](01-requirements/conops/conops.md)
- [System requirements](01-requirements/system-requirements/system_requirements.md)
- [Software requirements](01-requirements/software-requirements/software_requirements.md)
- [Safety requirements](01-requirements/safety-requirements/safety_requirements.md)
- [Acceptance criteria](01-requirements/acceptance-criteria/acceptance_criteria.md)
- [V-model gates and TRL mapping](01-requirements/v-model/v_model_gates.md)
- [Roadmap P0–P12](00-program-management/roadmap/roadmap.md)
- [Risk register](00-program-management/risk-register/risk_register.md)
- [Traceability matrix](00-program-management/traceability/traceability_matrix.csv)
- [ADR-0001 scope and safety boundary](00-program-management/decisions/ADR-0001-product-scope-and-safety-boundary.md)
- [ADR-0002 payload release and crew authority](00-program-management/decisions/ADR-0002-payload-release-and-crew-authority.md)
