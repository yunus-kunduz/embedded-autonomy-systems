# Project 03 Roadmap — P0 to P12 (P0–P1 complete; P2 next)

The roadmap follows the V-model: left-side definition of CONOPS and requirements (P1, SRR), architecture and preliminary design (P2, PDR), detailed airframe/power/avionics/software design (P3–P5, CDR), and right-side verification through simulation, bench, environmental, EMC, HIL, Iron Bird and flight readiness (P6–P12, TRR and production-readiness review). Physical prototypes, external laboratory tests, flight test and certification remain external actions until executed with a partner or authority.

| Phase | V-model focus and gate | Planned outputs | Exit criterion | Status |
| :--- | :--- | :--- | :--- | :--- |
| P0 | Programme setup and toolchain (pre-SRR) | Project skeleton, toolchain probe, Makefile, CI, roadmap, risk register, ADR-0001 | Required tools probed and recorded; optional gaps explicit; baseline tests pass | Complete — 2026-12-20 |
| P1 | CONOPS, SRS/SWR/SAF, traceability and SRR | CONOPS, 36 SYS / 33 SWR / 23 SAF, acceptance criteria, V-model gates, risk register (24 risks), ADR-0001/0002, traceability matrix, validators and tests | Requirement IDs, verification methods and trace links consistent; SRR baseline complete; boundary and traceability validators pass | Complete — 2026-12-20 (36 SYS across 11 categories, 33 SWR, 23 SAF, 55 SYS-SWR and 48 SYS-SAF links, every SYS linked to at least one SWR and one SAF; 16 baseline/toolchain tests; toolchain probe PASS with optional gaps recorded) |
| P2 | System, airframe, power, avionics, software and crew-station architecture; PDR | System/airframe/electrical/software/CrewStation architecture, ICD, state machines (authority, FBW, payload gate, swarm), EMC applicability matrix, standards baseline (DO-178C/ARP4754A/ARP4761/DO-254/DO-160/DO-326A/ISO 13849 as applicable), preliminary DFM/DFA plan, updated risk register | Interfaces, modes, failure behaviour, safety boundaries and payload gate traced to P1; PDR checklist passed; boundary audit clean | Planned |
| P3 | Aerodynamics, performance, structures, mass, CAD and manufacturing; CDR input | Aero/performance model, stability/control derivatives, load cases, structural analysis, mass/CG budget, CAD-as-code + STL, metal/CFRP drawings, CNC cut dimensions, BOM/material list, print profiles, tolerance stack, DFM/DFA | Aero/performance and structural margins reported; CAD/STL reproducible; manufacturing process tree complete | Planned |
| P4 | Propulsion, power, thermal and environment design | Engine cycle and internals model, propeller/fan matching, hybrid electric boost/generator, fuel system, electrical distribution, thermal analysis, environmental limits | Margins and failure behaviour consistent with P1; engine/propulsion analysis reported | Planned |
| P5 | Sensors, avionics, embedded software, dual-processor partition (CDR) | Sensor selection/characterisation plan, fusion architecture, C11 flight-critical firmware, C++/Python services, IPC, PCB/electronics design intent, host tests/static analysis/coverage | Host firmware build and tests pass; partition and payload authority verified; CDR checklist passed | Planned |
| P6 | Estimation, sensor fusion, navigation integrity | IMU/GNSS/air-data/visual ranging fusion, fault detection, GNSS-denied degradation, terrain awareness, DAA, simulation scenarios | Accuracy/integrity/latency thresholds met in reference scenarios | Planned |
| P7 | Fly-by-wire, GNC, envelope protection, autopilot, crew takeover | Control laws normal/alternate/direct, gain scheduling, envelope protection, autopilot modes, mode transition, takeover latency, PIL/HIL scenarios | Stability margins, envelope protection, takeover and mode-transition scenarios pass | Planned |
| P8 | Swarm coordination, mission autonomy, datalink, crew station, cockpit design, payload gate | Swarm protocol and formation manager, task allocation, HMI/cockpit layout and reach analysis, encrypted link, payload gate reference model, anti-tamper/secure boot reference, SBOM | Swarm/authority/release scenarios pass; negative cases fail closed; boundary audit clean | Planned |
| P9 | Integration, verification and validation; TRR | MIL/SIL/digital twin, Monte Carlo, HIL/bench/environmental/EMC/drop/Iron Bird/flight test cards and procedures, requirement coverage | Reproducible simulation evidence with seeded provenance; all test cards have pass/abort criteria; physical cards `NOT_EXECUTED` until external execution | Planned |
| P10 | Safety, security, compliance and release baseline | FMEA/FTA, STRIDE, safety case, compliance roadmap, release checklist and manifest | Reference safety/security case complete with residual risks and external gaps explicit; no certification or compliance claim | Planned |
| P11 | Assurance hardening | Traceability audit, SBOM, secure-update verifier, SIL bridge, boundary audit | Gaps closed or justified; evidence reproducible with limitations recorded | Planned |
| P12 | External validation readiness; PRR input | Campaign dossiers, toolchain/qualification plan, security roadmap, regulatory/partner/insurance tracker, readiness gates | External actions planned and traceable; 0 external executions claimed; execution blocked | Planned |

## Current baseline

- **P0 complete (2026-12-20):** project skeleton for all phase directories, toolchain probe and report, Makefile, CI workflow, roadmap, risk register and ADR-0001.
- **P1 complete (2026-12-20):** CONOPS, 36 system requirements in 11 categories, 33 software requirements, 23 safety requirements, 55 SYS-SWR and 48 SYS-SAF trace links, 24-risk register, ADR-0001 product scope/safety boundary and ADR-0002 payload release/crew authority, acceptance criteria, V-model gates and traceability/baseline validators.
- **Next (P2 entry task):** system, airframe, power, avionics, software and crew-station architecture with ICD, state machines, EMC applicability matrix and standards baseline for the PDR.

## V-model review gates and TRL mapping

See [V-model gates](../01-requirements/v-model/v_model_gates.md). At P1 only SRR is complete; PDR, CDR, TRR and PRR are planned.

## Phase reporting rule

Each phase report shall state completed artefacts, commands/tests actually executed, numeric results or evidence paths, unresolved limitations, and the next phase's entry task. Simulation or host-reference results are never labelled as bench, environmental, or flight evidence. External actions remain planned until real evidence exists.
