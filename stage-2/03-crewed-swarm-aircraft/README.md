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
| P3 | Aerodynamics, performance, structures, mass, CAD/STL, manufacturing drawings, CNC dimensions, BOM, DFM/DFA | Planned |
| P4 | Propulsion, power, thermal and environment design | Planned |
| P5 | Sensors, avionics, embedded software, dual-processor partition, CDR | Planned |
| P6 | Estimation, sensor fusion, navigation integrity | Planned |
| P7 | Fly-by-wire, GNC, envelope protection, autopilot, crew takeover | Planned |
| P8 | Swarm autonomy, datalink, crew station/cockpit, payload gate, security reference | Planned |
| P9 | MIL/SIL/digital twin, Monte Carlo, HIL/bench/environmental/EMC/drop/flight test cards (TRR) | Planned |
| P10 | FMEA/FTA, STRIDE, safety/security case, compliance roadmap, release baseline | Planned |
| P11 | Assurance hardening, SBOM, secure-update verifier, SIL bridge, boundary audit | Planned |
| P12 | External-validation readiness, PRR input | Planned |

**P1 baseline numbers:** 36 system requirements in 11 categories (`PLT`, `PRP`, `NAV`, `GNC`, `SWM`, `COM`, `HMI`, `AUT`, `ENV`, `OPS`, `SEC`), 33 software requirements, 23 safety requirements, 55 SYS→SWR and 48 SYS→SAF links, every SYS linked to at least one SWR and one SAF, 24 risks. All requirements carry a verification method. No architecture, aerodynamic, structural, propulsion, firmware, simulation, HIL, bench, environmental, EMC, drop, flight or field evidence exists at P1.

**P2 baseline numbers:** host-reference architecture baseline (status `HOST_REFERENCE_ARCHITECTURE_ONLY_NOT_DESIGN_RELEASED`, disposition `PDR_COMPLETE_WITH_OPEN_ACTIONS`, overall `PASS_HOST_REFERENCE`, claim status `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`, revision P2-RevA): reference configuration 26,000 kg MTOW (envelope 24,000–27,500), 5,000 kg payload (19.2 %, envelope 4,500–6,000), tandem 2 crew (OPV-capable), blended wing-body with trapezoidal wing and LERX, field length ≤ 1,500 m, cruise Mach 0.85–0.92, supercruise target Mach 1.4+, ceiling 55,000 ft; 36 architecture components (14 hardware/22 system-software groups) cover 36/36 SYS, 33/33 SWR and 23/23 SAF with proposed DAL A 14 / B 15 / C 7; ICD 49 controlled signals with source, destination, type, units, range, rate, timeout, fail-safe action and safety class (safe/arm, inhibit and watchdog hard-wired); 4 state machines (SM-AUTH-001 7 states/14 transitions/2 global, SM-FBW-001 6/12/2, SM-PG-001 8/13/3 with 11 release interlocks, SM-SWM-001 7/12/2); 13-method MIL-STD-461-style EMC applicability matrix (12 planned `NOT_EXECUTED`, RS105 tailored out, no compliance claim); mass budget 8,200 structure + 4,200 propulsion + 2,300 systems/avionics + 500 furnishings + 700 contingency = 15,900 empty + 200 crew + 5,000 payload + 4,900 fuel = 26,000; electrical 2 × 90 kW ISG = 180 kW generation, 142 kW continuous (21 % margin), 172 kW peak (4.4 % margin), 270 V DC primary + 28 V DC essential + emergency battery; standards baseline ARP4754A/4761, DO-178C/254, DO-160G, DO-326A, MIL-STD-1472H/3009, EMC methods, with the certification basis OPEN (OA-01); DFM/DFA 8 PASS / 8 OPEN; PDR 20 checklist criteria PASS + 5 open actions; architecture validator PASS; 9 new tests / 23 total; no CAD kernel, FEA, EDA, target build, HIL, Iron Bird, wind tunnel, chamber, EMC laboratory or flight test was used.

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

# Baseline/boundary and traceability validators
make validate

# Test suite
make test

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
