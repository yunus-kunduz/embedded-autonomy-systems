# Project 04 Roadmap - P0 to P12

The project follows the same V-model as the other Stage 2 projects. Physical, pressure, pool and sea evidence is external until executed with a qualified facility and recorded with article serial, facility, procedure, date, operator and result.

| Phase | Focus | Planned outputs | Exit criterion | Status |
| :--- | :--- | :--- | :--- | :--- |
| P0 | Programme setup | Skeleton, roadmap, risk register, ADR-0001/0002 | Structure and scope fixed | Complete - 2026-12-23 |
| P1 | Requirements (SRR) | CONOPS, 24 SYS / 18 SWR / 12 SAF, acceptance criteria, traceability | Every SYS traced to SWR and SAF | Complete - 2026-12-23 |
| P2 | Architecture (PDR) | System, mechanical, power, avionics, software architecture, ICD, state machines, standards baseline | Interfaces, partitions and safety path consistent | Complete - 2026-12-23 (host-reference only) |
| P3 | Mechanical and hydrodynamics (CDR input) | Pressure hull, hydrostatics, buckling, buoyancy/stability, drag/power, thruster sizing | Closed-form margins reported | Complete - host-reference closed-form |
| P4 | Power and energy | Load profile, pack sizing, counter-current finding, BMS matrix, cables, emergency ascent energy | Budget closes for nominal mission; limitations explicit | Complete - host-reference budget |
| P5 | Embedded control | C11 firmware: depth loop, allocation, leak safety, watchdog, payload gate, host tests | Host build and tests pass; target build recorded | Planned |
| P6 | Navigation and fusion | ESKF with IMU/DVL/depth, dropout handling, dead-reckoning comparison | Error target met with DVL; limitation recorded | Complete - host-reference simulation |
| P7 | Guidance and control | Depth cascade, heading autopilot, allocation matrix, failure controllability | ±0.10 m depth, ±2° heading in reference sim | Complete - host-reference simulation |
| P8 | Mission and swarm | Mission state machine, operator station reference, swarm adapter | Mission flow and swarm contract verified | In progress (swarm adapter complete) |
| P9 | Verification and validation (TRR) | MIL/SIL scenarios, HIL/pool/sea test cards | Reproducible seeded evidence; physical cards NOT_EXECUTED | Planned |
| P10 | Safety and security | FMEA/FTA, STRIDE, safety case, compliance roadmap | Residual risks and external gaps explicit | Planned |
| P11 | Assurance hardening | Traceability audit, SBOM, update verifier, boundary audit | Reproducible with limitations | Planned |
| P12 | External validation readiness | Campaign dossiers, toolchain plan, security roadmap, regulatory tracker, readiness gates | External actions traceable, 0 executed | Planned |

## Current baseline

- P0-P2 complete at host-reference level.
- P3, P4, P6 and P7 analyses produced by the project analysis scripts (closed-form and seeded simulation only).
- Swarm adapter for the `UNDERWATER_VEHICLE` role integrated with `stage-2/swarm-core`.
- No pressure, pool, sea, EMC, battery-abuse, HIL or certification evidence exists.
