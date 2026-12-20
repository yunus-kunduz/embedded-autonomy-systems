# Results and Evidence

Evidence for Project 03 is stored by phase once a phase executes. Evidence files must state the evidence level (`analysis`, `inspection`, `simulation`, `test`, `demonstration`), tool/model version, configuration hash, seed for simulations, and pass/fail result.

## P0/P1 evidence (2026-12-20)

| Artefact | Path | Level | Status |
| :--- | :--- | :--- | :--- |
| Toolchain verification report (Markdown/JSON) | `../11-configuration-and-toolchain/toolchain-verification/toolchain_report.md`, `.json` | Inspection | Generated on the reference host |
| Baseline/boundary validator output | validator stdout (CI log) | Inspection (host) | PASS |
| Traceability validator output | validator stdout (CI log) | Inspection (host) | PASS |
| P0/P1 test results | `pytest` output (CI log) | Test (host) | PASS (14 tests) |

No architecture, aerodynamic, structural, propulsion, firmware, simulation, HIL, bench, environmental, EMC, drop, flight or field evidence exists at P1. Simulation results are never labelled as bench, environmental, or flight evidence. Unavailable tools and unexecuted tests are recorded as limitations, not replaced by substitute claims.
