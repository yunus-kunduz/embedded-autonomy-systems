# P4 - Propulsion, Power, Thermal and Environment

- **Status:** Complete at host-reference analysis level (2026-12-20), revision P4-RevA
- **Overall:** `PASS_HOST_REFERENCE`
- **Status code:** `HOST_REFERENCE_ANALYSIS_ONLY_NOT_TESTED`
- **Disposition:** `P4_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`
- **Claim status:** `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`
- **Release authority:** `NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE`

## Honesty boundary

All P4 outputs are host analytical evidence only. No engine test cell, altitude chamber, fuel rig, thermal vacuum, EMC laboratory, hardware converter or flight test was used. No certification claim and no airworthiness claim is made; all external verification remains NOT_EXECUTED.

## Scope boundary

This phase preserves the civil/industrial scope in ADR-0001 and the single payload gate and crew authority in ADR-0002. The civil engine baseline is dry (no afterburner), and no excluded interface is added.

## Verified results

| Area | Result |
| :--- | :--- |
| Engine cycle | SLS thrust 232.48 kN; cruise 189.43 kN; TSFC 1.0946 kg/(kgf h); OPR 30, T4 1900 K |
| Electrical power | 180.0 kW generation; 143.0 kW continuous; 199.0 kW peak; shed 19.0 kW; emergency 25.5 min |
| Thermal | 7/8 nodes pass; 105.9 kW component heat; min margin -6.46 K |
| Fuel | 4900.0 kg; CG shift -0.245 m; within limits=True; imbalance 0.0 kg |
| Bus protection | 6 items; hysteresis 2.0-100.0; all positive=True |
| Boundary | 10/10 checks; forbidden hits 0; payload gate machines 1 |

## Open actions

- OA-10 thrust-model reconciliation: the analytical cycle and the P3 performance assumption differ (both thrust level and cruise throttle).
- OA-11 fuel heat-sink shortfall: TM-06 fuel heat sink carries a -6.46 K margin (105.9 kW component heat) and remains an open action.
- Environmental qualification, engine test cell, altitude chamber and EMC remain external.

## Reproduce

```bash
cd stage-2/03-crewed-swarm-aircraft
python3 04-propulsion-power-and-environment/analysis/run_p4_analysis.py
python3 11-configuration-and-toolchain/scripts/validate_power.py
python3 -m pytest 11-configuration-and-toolchain/tests/test_power.py -q
```
