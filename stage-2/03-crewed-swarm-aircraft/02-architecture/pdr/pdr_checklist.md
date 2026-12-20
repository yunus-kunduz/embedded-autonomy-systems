# PDR Checklist

- **Baseline:** P2 (2026-12-20)
- **Decision:** PDR self-assessed **PASS with open actions** at host-reference architecture level.
- **Claim status:** `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`

| # | Criterion | Evidence | Status |
| :--- | :--- | :--- | :--- |
| 1 | All 36 SYS requirements traced to architecture components | `traceability/component_traceability.csv` | PASS |
| 2 | All 33 SWR and 23 SAF requirements traced | `traceability/component_traceability.csv` | PASS |
| 3 | System architecture views (operational, functional, logical, safety) | `system-architecture/system_architecture.md` | PASS |
| 4 | Airframe configuration and structural concept | `airframe-architecture/airframe_architecture.md` | PASS (concept) |
| 5 | Propulsion/power architecture and station definition | `power-and-propulsion-architecture/power_propulsion_architecture.md` | PASS (concept; cycle P4) |
| 6 | Avionics architecture and redundancy concept | `avionics-architecture/avionics_architecture.md` | PASS |
| 7 | Software partitioning and DAL allocation | `software-architecture/software_architecture.md` | PASS (proposed) |
| 8 | Crew-station layout, controls and human-engineering standards | `crew-station-architecture/crew_station_architecture.md` | PASS (concept; OA-04) |
| 9 | ICD with controlled signals, timeouts and fail-safe values | `icd/icd.md`, `icd/icd_signals.csv` (49 signals) | PASS |
| 10 | State machines for authority, FBW, payload gate and swarm | `state-machines/state-machines.md`, `.json` | PASS |
| 11 | Payload gate is a single fail-closed path with physical safe/arm | ADR-0002, `SM-PG-001` | PASS |
| 12 | EMC applicability matrix with no compliance claim | `emc/emc_applicability_matrix.md` | PASS |
| 13 | Standards baseline and DAL proposal | `standards/standards_baseline.md` | PASS (certification basis open, OA-01) |
| 14 | Mass and power budgets close with margin | `budgets/preliminary_budgets.md` | PASS (allocation; OA-03) |
| 15 | Configuration trade studies recorded | `trade-studies/platform_configuration_trade_study.md` | PASS |
| 16 | DFM/DFA plan with open items | `dfm-dfa/dfm_dfa_plan.md` | PASS (8 OPEN) |
| 17 | Interface boundary audit clean | `data/p12...` (P12) / P2 docs | PASS (document level) |
| 18 | No excluded interface or second release path | ADR-0001/0002, ICD | PASS |
| 19 | Risk register updated | `00-program-management/risk-register/risk_register.md` | PASS (24 risks open) |
| 20 | Verification methods defined for every requirement | P1 matrix | PASS |

## Open actions

| ID | Action | Owner | Gate |
| :--- | :--- | :--- | :--- |
| OA-01 | Resolve certification basis (CS-23/CS-25/military) with the authority and senior engineer | Safety + Compliance | P3/P5 |
| OA-02 | Validate aerodynamic, stability and performance targets (including supercruise) with P3 analysis and wind-tunnel data | Aerodynamics | P3/P9 |
| OA-03 | Confirm mass/CG budget with supplier data and hardware measurement | Systems + Mechanical | P3/P5 |
| OA-04 | Perform cockpit reach, workload and human-factors study with a mock-up | Crew systems | P8/P9 |
| OA-05 | Select engine, ISG, sensors, radar and secure element with supplier data | Systems + Supply chain | P4/P5 |

## Limitations

The PDR is a document-level self-assessment. No CAD, FEA, EDA, target compiler, simulator, mock-up, wind tunnel, HIL, Iron Bird or flight test exists. Numerical targets are not demonstrated, and the certification basis is not agreed.
