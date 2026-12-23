# Acceptance Criteria

- **Baseline:** P1 (2026-12-23)
- Numeric limits are preliminary; each test defines load, current, water density, reference instrument, uncertainty and evaluation window before execution.

| Phase | Acceptance criterion | Evidence | Status |
| :--- | :--- | :--- | :--- |
| P0 | Structure, scope ADRs, risk register and roadmap complete | Files present | Complete |
| P1 | 24 SYS / 18 SWR / 12 SAF with every SYS traced | Traceability CSV + requirement docs | Complete |
| P2 | Architecture, ICD, state machines and standards baseline consistent | Architecture docs | Complete (host-reference) |
| P3 | Pressure SF ≥ 1.5, buckling SF ≥ 2.0, buoyancy and drag reproduce the reference values | `03-.../verification/p3_report.md` | Host-reference analysis |
| P4 | Nominal 4 h energy closes with reserve; counter-current limitation recorded; peak current and cable drop computed | `04-.../verification/p4_report.md` | Host-reference analysis |
| P5 | Host firmware build and tests pass; target build recorded honestly | Firmware report | Complete - 57 checks / 0 failures, target BLOCKED |
| P6 | Navigation error < 0.5 % of distance with DVL; dropout limitation recorded | `06-.../verification/p6_report.md` | Host-reference simulation |
| P7 | Depth steady-state ±0.10 m; heading ±2° in the reference scenario | `07-.../verification/p7_report.md` | Host-reference simulation |
| P8 | Swarm adapter validates against the shared contract; mission state machine complete | `08-mission-and-swarm/tests` | Complete - 21 tests |
| P9 | Every test card has pass/abort criteria; physical cards `NOT_EXECUTED` | Test cards | Complete - host reference, 9 physical NOT_EXECUTED |
| P10 | FMEA/FTA/STRIDE and safety case with residual risks explicit | Safety report | Complete - host-reference assurance |
| P11 | Assurance package reproducible with limitations | Assurance report | Complete - host-reference assurance |
| P12 | External actions planned and traceable; 0 executed | Readiness report | Complete - planning reference, PRR NOT_READY |

## System acceptance (from the preliminary design)

| Test | Example acceptance condition | Status |
| :--- | :--- | :--- |
| Depth control | ±10 cm steady state | Not executed physically |
| Heading control | ±2° | Not executed physically |
| Roll and pitch | ±2° in defined conditions | Not executed physically |
| Navigation | <0.5 % of reference track length | Host simulation only |
| Mission duration | ≥4 h on the defined profile | Not executed |
| Battery reserve | ≥20 % at mission end | Not executed |
| Water ingress | No water in a dry compartment | Not executed |
| Critical timing | Zero deadline violations | Host only |
| Watchdog | Reaction within the defined time | Host only |
| Single-thruster failure | Verified safe mode | Host analysis only |
| Mission-computer failure | Independent recovery works | Host analysis only |
| Pressure test | All criteria of the approved procedure | Not executed |
| EMC | Selected immunity/emission limits | Not executed |
| Link loss | Defined autonomous procedure executed | Host simulation only |
| Emergency | Verified recovery procedure | Not executed |

## Evidence rule

No criterion is marked PASS from simulation. Physical results require the article serial, facility, procedure, date, operator and raw measurement record.
