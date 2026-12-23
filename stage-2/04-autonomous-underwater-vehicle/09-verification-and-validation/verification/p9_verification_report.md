# P9 Verification and Validation Report

Industrial survey AUV - host-reference verification and validation.
Generated deterministically by `analysis/run_p9_analysis.py` from `data/p9_parameters.json`; no timestamp, host or platform state is recorded.

## 1. Scope and evidence layers

| Layer | What it is | Executed at this baseline |
| :--- | :--- | :--- |
| MIL | Wrappers over the committed P3/P4/P6/P7 phase matrices, read-only | Yes (host) |
| SIL | Rows from the P5 host firmware verification report | Yes (host) |
| MC | Reduced-order seeded 2-D mission screening | Yes (host) |
| PHYSICAL | Pressure, leak, pool, sea, EMC, battery, vibration, HIL, launch/recovery | **No** |

The MIL wrappers do not re-simulate the phases; they re-read the committed values and compare them with an independently recomputed value or the requirement limit, keeping the original check IDs.

## 2. MIL wrappers over the committed phase matrices

| MIL row | Original ID | Quantity | Source value | Wrapped value | Tolerance | Result |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| MIL-P3-CHK-PRS-01 | CHK-PRS-01 | absolute pressure at the 100 m design depth | 1106850.0 | 1106850.0 | 1.0 | PASS |
| MIL-P3-CHK-PRS-02 | CHK-PRS-02 | differential pressure at the 100 m design depth | 1005525.0 | 1005525.0 | 1.0 | PASS |
| MIL-P3-CHK-DYN-01 | CHK-DYN-01 | drag force at 1.5 m/s cruise | 28.828125 | 28.828125 | 0.05 | PASS |
| MIL-P3-CHK-DYN-02 | CHK-DYN-02 | electrical power at 1.5 m/s cruise | 96.09375 | 96.09375 | 0.5 | PASS |
| MIL-P3-CHK-DYN-03 | CHK-DYN-03 | Reynolds number at 1.5 m/s over the hull length | 2635714.285714 | 2635714.285714286 | 10000.0 | PASS |
| MIL-P3-CHK-STR-02 | CHK-STR-02 | selected hull buckling factor against the required factor | 3.441663 | 2.0 | 0.0 | PASS |
| MIL-P3-CHK-VER-01 | CHK-VER-01 | ascent time from 100 m | 166.666667 | 166.66666666666669 | 1.0 | PASS |
| MIL-P4-CHK-07 | CHK-07 | nominal mission energy margin | 159.36 | 159.36000000000013 | 0.01 | PASS |
| MIL-P4-CHK-08 | CHK-08 | peak current at 48 V nominal | 50.833 | 50.833333333333336 | 0.01 | PASS |
| MIL-P4-CHK-13 | CHK-13 | emergency-ascent energy held in reserve | 2.894 | 2.89375 | 0.01 | PASS |
| MIL-P4-CHK-15 | CHK-15 | BMS actuator effects are safe | True | True | 0.0 | PASS |
| MIL-P6-NAV-TGT-01 | NAV-TGT-01 | ESKF error as percent of travelled distance | 0.468649 | 0.4686493746258541 | 0.001 | PASS |
| MIL-P6-NAV-DRP-07 | NAV-DRP-07 | mission-manager warning follows the uncertainty policy | True | True | 0.0 | PASS |
| MIL-P7-GNC-DEP-01 | GNC-DEP-01 | depth steady-state error against acceptance | -0.0012 | 0.1 | 0.0 | PASS |
| MIL-P7-GNC-HEA-01 | GNC-HEA-01 | heading steady-state error against acceptance | 0.006604 | 2.0 | 0.0 | PASS |
| MIL-P7-GNC-ALL-01 | GNC-ALL-01 | allocation matrix rank | 4 | 4 | 0.0 | PASS |
| MIL-P7-GNC-ALL-02 | GNC-ALL-02 | pseudo-inverse identity residual | 2.220446049250313e-16 | 1e-12 | 0.0 | PASS |

MIL rows passed: **17/17**.

Source provenance (read-only):

- P3: `03-mechanical-and-hydrodynamics/data/p3_results.json` sha256 `2afa8726a4d65b927d4925393234581ebd0a0afc1a9ce0f8128c1183ee6e8238`
- P4: `04-power-and-energy/data/p4_results.json` sha256 `4df8e0b919d7e722d6cb36ff9ee30e2b3d134939c137b323d92d1688c1d1bbb5`
- P6: `06-navigation-and-fusion/data/p6_results.json` sha256 `df93fbdd74f43a796bd0ac1f6a17e6847ad28cf937db3554f0925444ded8ae8b`
- P7: `07-guidance-and-control/data/p7_results.json` sha256 `9612dcafbcb9f939cf4027c8f92d42e035e1f3f694cfc34d787c558138b90968`

## 3. SIL rows from the P5 host firmware report

| Row | Item | Expected | Observed | Status |
| :--- | :--- | :--- | :--- | :--- |
| SIL-P5-01 | host build | PASS | PASS | PASS |
| SIL-P5-02 | executed checks | 57 | 57 | PASS |
| SIL-P5-03 | check failures | 0 | 0 | PASS |
| SIL-P5-04 | UBsan | active | active | PASS |
| SIL-P5-05 | target build | BLOCKED_NOT_EXECUTED | BLOCKED_NOT_EXECUTED | BLOCKED_NOT_EXECUTED |

Host build executes the reference firmware under UBSan. The target build is **BLOCKED_NOT_EXECUTED**: no STM32 toolchain or hardware run exists.

## 4. Monte Carlo mission screening

- 500 seeded trials, seed 20261223, dt 5.0 s, 21600.0 m survey path.
- Current [0.0, 0.6] m/s, DVL dropout [0.0, 60.0] s, initial usable energy [1000.0, 1300.0] Wh, leak probability 0.02.
- Power model: 171.90625 W non-propulsion + 28.472222 W/(m/s)^3.
- Payload releases: 342; trials with a position warning: 382.

| Outcome | Count | Fraction |
| :--- | :--- | :--- |
| MISSION_COMPLETE | 182 | 0.3640 |
| SAFE_ABORT_ENERGY | 159 | 0.3180 |
| SAFE_ABORT_NAV | 145 | 0.2900 |
| SAFE_ABORT_LEAK | 14 | 0.0280 |
| SAFE_ABORT_MANEUVER | 0 | 0.0000 |
| UNSAFE | 0 | 0.0000 |

Unsafe outcomes: **0**. With zero unsafe trials the rule-of-three 95 % upper bound is 0.006 - this is reduced-order screening, **not** a reliability or safety proof, and it does not bound the real failure rate.

## 5. Requirement coverage

- SYS: 24/24 mapped
- SWR: 18/18 mapped
- SAF: 12/12 mapped
- Total: 54/54 mapped; closure stays **OPEN** because the physical cards are not executed.

## 6. Test cards

- Host-executed cards: 9
- Physical cards NOT_EXECUTED: 9

| Card | Category | Steps | Status | Result |
| :--- | :--- | :--- | :--- | :--- |
| TC-HOST-P3-PRESSURE | HOST | 4 | HOST_EXECUTED | PASS_HOST_REFERENCE |
| TC-HOST-P3-DRAG | HOST | 4 | HOST_EXECUTED | PASS_HOST_REFERENCE |
| TC-HOST-P4-ENERGY | HOST | 4 | HOST_EXECUTED | PASS_HOST_REFERENCE |
| TC-HOST-P4-BMS | HOST | 4 | HOST_EXECUTED | PASS_HOST_REFERENCE |
| TC-HOST-P5-FIRMWARE | HOST | 5 | HOST_EXECUTED | PASS_HOST_REFERENCE |
| TC-HOST-P6-ESKF | HOST | 4 | HOST_EXECUTED | PASS_HOST_REFERENCE |
| TC-HOST-P6-DROPOUT | HOST | 4 | HOST_EXECUTED | PASS_HOST_REFERENCE |
| TC-HOST-P7-CONTROL | HOST | 4 | HOST_EXECUTED | PASS_HOST_REFERENCE |
| TC-HOST-P7-ALLOCATION | HOST | 4 | HOST_EXECUTED | PASS_HOST_REFERENCE |
| TC-PHYS-HYDROSTATIC_PRESSURE | HYDROSTATIC_PRESSURE | 9 | NOT_EXECUTED | NOT_EXECUTED |
| TC-PHYS-LEAK | LEAK | 7 | NOT_EXECUTED | NOT_EXECUTED |
| TC-PHYS-POOL | POOL | 8 | NOT_EXECUTED | NOT_EXECUTED |
| TC-PHYS-SEA_TRIAL | SEA_TRIAL | 8 | NOT_EXECUTED | NOT_EXECUTED |
| TC-PHYS-EMC | EMC | 7 | NOT_EXECUTED | NOT_EXECUTED |
| TC-PHYS-BATTERY_ABUSE | BATTERY_ABUSE | 7 | NOT_EXECUTED | NOT_EXECUTED |
| TC-PHYS-VIBRATION | VIBRATION | 7 | NOT_EXECUTED | NOT_EXECUTED |
| TC-PHYS-HIL | HIL | 8 | NOT_EXECUTED | NOT_EXECUTED |
| TC-PHYS-LAUNCH_RECOVERY | LAUNCH_RECOVERY | 7 | NOT_EXECUTED | NOT_EXECUTED |

## 7. Boundary checks

| ID | Check | Result | Detail |
| :--- | :--- | :--- | :--- |
| P9-BND-01 | Single payload gate path is preserved | PASS | release assignments {'src/payload_gate.c': 1}; auv_payload_step definitions 1; interlocks 10; latch True |
| P9-BND-02 | Zero physical execution is claimed | PASS | 9 physical cards NOT_EXECUTED; 9 physical scenario rows; executed physical rows 0 |
| P9-BND-03 | No certification or seaworthiness claim is made | PASS | 3 prose documents scanned; un-negated claim lines 0 |
| P9-BND-04 | All physical cards are NOT_EXECUTED with blank execution records | PASS | 9 physical cards; blank execution fields True; result NOT_EXECUTED True |
| P9-BND-05 | Every SYS, SWR and SAF requirement maps to at least one card | PASS | SYS 24/24, SWR 18/18, SAF 12/12; uncovered 0; closure OPEN True |
| P9-BND-06 | No second release path or hidden actuator exists | PASS | other firmware release references []; adapter authority NONE_LOCAL_SINGLE_GATE_ONLY; SM-PAY-001 count 1; interlocks 10; released_count increments 1 |
| P9-BND-07 | Civil survey scope tokens are clean | PASS | 10 documents scanned; forbidden identifier hits 0 |
| P9-BND-08 | Release manifest is all-false | PASS | 5 manifest entries; released flags [False, False, False, False, False] |
| P9-BND-09 | Every card has a procedure section | PASS | 18 cards; missing sections 0 |
| P9-BND-10 | Every Monte Carlo trial ends in a documented safe outcome | PASS | 500 trials counted; unsafe 0; undocumented [] |
| P9-BND-11 | MIL wrappers preserve the original check IDs and all pass | PASS | 17 wrappers; unique IDs True; wrappers pass 17; source checks pass 17 |
| P9-BND-12 | SIL row set matches the host verification report | PASS | host PASS; checks 57; failures 0; UBsan active; target BLOCKED_NOT_EXECUTED |

## 8. Checks summary

15/15 checks pass.

| ID | Check | Result |
| :--- | :--- | :--- |
| P9-BND-01 | Single payload gate path is preserved | PASS |
| P9-BND-02 | Zero physical execution is claimed | PASS |
| P9-BND-03 | No certification or seaworthiness claim is made | PASS |
| P9-BND-04 | All physical cards are NOT_EXECUTED with blank execution records | PASS |
| P9-BND-05 | Every SYS, SWR and SAF requirement maps to at least one card | PASS |
| P9-BND-06 | No second release path or hidden actuator exists | PASS |
| P9-BND-07 | Civil survey scope tokens are clean | PASS |
| P9-BND-08 | Release manifest is all-false | PASS |
| P9-BND-09 | Every card has a procedure section | PASS |
| P9-BND-10 | Every Monte Carlo trial ends in a documented safe outcome | PASS |
| P9-BND-11 | MIL wrappers preserve the original check IDs and all pass | PASS |
| P9-BND-12 | SIL row set matches the host verification report | PASS |
| P9-MIL-01 | All MIL wrappers pass against the committed phase matrices | PASS |
| P9-MC-01 | Every Monte Carlo trial ends in a documented safe outcome | PASS |
| P9-MC-02 | Monte Carlo repeats are bit-identical (seeded, no wall clock) | PASS |

## 9. Honesty boundary

- Host-reference evidence only: MIL wrappers, SIL rows, a reduced-order Monte Carlo and written procedures.
- No pressure-chamber, leak, pool, sea-trial, EMC, battery-abuse, vibration, HIL or launch/recovery execution exists.
- The Monte Carlo is a screening tool; it is not a reliability or safety proof.
- Requirement closure stays OPEN; no certification, class approval, seaworthiness or airworthiness is claimed.

## Reproduction

```bash
cd 09-verification-and-validation
python3 analysis/run_p9_analysis.py
```
