# P2 — Architecture and PDR

- **Status:** Complete at host-reference architecture level (2026-12-20), revision P2-RevA
- **Overall:** `PASS_HOST_REFERENCE`
- **Status code:** `HOST_REFERENCE_ARCHITECTURE_ONLY_NOT_DESIGN_RELEASED`
- **Disposition:** `PDR_COMPLETE_WITH_OPEN_ACTIONS`
- **Claim status:** `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`
- **Release authority:** `NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE`
- **Purpose:** System, airframe, power/propulsion, avionics, software and crew-station architecture; ICD; state machines; EMC applicability matrix; standards baseline; preliminary budgets; DFM/DFA plan; trade studies; architecture traceability; PDR checklist.
- **Exit criterion:** Interfaces, modes, failure behaviour, safety boundaries and payload gate are traced to P1; PDR checklist passed; boundary audit clean.

## Honesty boundary

All P2 outputs are host-reference architecture documents and data only. No CAD kernel, FEA, EDA, target compiler, simulator, wind tunnel, HIL, Iron Bird, environmental chamber, EMC laboratory or flight test was used. Numerical performance, structural margins, thermal limits and the certification basis are P3-P12 work. Operational release is not authorized. No certification claim is made and no airworthiness claim is made.

The payload release path is a single fail-closed gate under crew authority; the architecture defines no weapon, effector, targeting, engagement, combat-coordination, pyrotechnic or second release interface. The P5 single placement gate of Project 02 is a different project and is never cross-wired with this project.

## Scope boundary

This phase preserves the civil/industrial scope in [ADR-0001](../00-program-management/decisions/ADR-0001-product-scope-and-safety-boundary.md) and the payload/crew rules in [ADR-0002](../00-program-management/decisions/ADR-0002-payload-release-and-crew-authority.md). No excluded functionality is added.

## Contents

| Area | Artefacts |
| :--- | :--- |
| System architecture | `system-architecture/system_architecture.md` |
| Airframe | `airframe-architecture/airframe_architecture.md` |
| Power and propulsion | `power-and-propulsion-architecture/power_propulsion_architecture.md` |
| Avionics | `avionics-architecture/avionics_architecture.md` |
| Software | `software-architecture/software_architecture.md` |
| Crew station | `crew-station-architecture/crew_station_architecture.md` |
| Interfaces | `icd/icd.md`, `icd/icd_signals.csv` (49 signals) |
| State machines | `state-machines/state-machines.md`, `state-machines/state_machines.json` |
| EMC | `emc/emc_applicability_matrix.md`, `.csv` (13 methods) |
| Standards | `standards/standards_baseline.md` |
| Budgets | `budgets/preliminary_budgets.md`, `.json` |
| DFM/DFA | `dfm-dfa/dfm_dfa_plan.md` |
| Trade studies | `trade-studies/platform_configuration_trade_study.md` |
| Traceability | `traceability/architecture_traceability.md`, `traceability/component_traceability.csv` (36 components) |
| PDR | `pdr/pdr_checklist.md` |

## Verified results

- **Architecture traceability:** 36 components cover **36/36 SYS**, **33/33 SWR** and **23/23 SAF**; proposed DAL split A 14 / B 15 / C 7.
- **ICD:** 49 controlled signals with source, destination, type, units, range, rate, timeout, fail-safe action and safety class.
- **State machines:** 4 machines - authority (7 states/14 transitions/2 global), FBW (6/12/2), payload gate (8/13/3 with 11 release interlocks), swarm (7/12/2); all states reachable in the model.
- **EMC:** 13 MIL-STD-461-style methods: 12 applicable/tailored `PLANNED_NOT_EXECUTED`, 1 (RS105) tailored out to the DO-160G lightning/HIRF route. No compliance claim.
- **Budgets:** reference MTOW 26,000 kg = empty 15,900 + crew 200 + payload 5,000 + fuel 4,900; payload 19.2 %. Electrical generation 180 kW (2 × 90 kW ISG), continuous load 142 kW (21 % margin), peak 172 kW (4.4 % margin).
- **PDR:** 20 checklist criteria PASS and 5 open actions (certification basis, aero validation, mass/CG confirmation, cockpit human factors, supplier selection).

## Reproduce

```bash
cd stage-2/03-crewed-swarm-aircraft
python3 11-configuration-and-toolchain/scripts/validate_architecture.py
python3 -m pytest 11-configuration-and-toolchain/tests/test_architecture.py -q
make check
```

## Limitations and external actions

No native CAD/FEA/EDA/MATLAB/Simulink/ROS 2/ARM toolchain is available. The aerodynamic, structural, thermodynamic, thermal, control-law, human-factors and certification results require P3-P12 analysis and external test campaigns. All physical campaigns are `NOT_EXECUTED`.
