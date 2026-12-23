# P4 Power and Energy Preliminary Analysis - Industrial Survey AUV

- **Vehicle:** Industrial survey AUV (civil unarmed industrial survey)
- **Design point:** 100 m depth, 4.00 h mission, 48 V nominal bus
- **Status:** `PASS_WITH_LIMITATION` - preliminary analytical budget only
- **Parameters SHA-256:** `c7767e25081c975f5038cf10286ab2df320f4fce22b4d1ab33805b38bb325d68`

## 1. Purpose

Preliminary power and energy budget for a civil industrial survey AUV. The analysis sizes the battery against a 4 h mission, checks the peak currents, sizes the main cable, defines the BMS protection matrix, reserves emergency-ascent energy and estimates the depth-hold duty cycle.

## 2. Inputs

All inputs and assumptions are in `data/p4_parameters.json`: the 12-subsystem load profile, the 13S Li-ion pack, the 20 % reserve / 80 % end-of-life policy, the counter-current scenario, the 10 mm2 copper cable, the BMS thresholds and the emergency-ascent and depth-hold assumptions. No supplier datasheet, bench measurement or test result is used.

## 3. Method

The script `analysis/run_p4_analysis.py` (Python standard library) sums the load profile, applies the reserve and aging factors, compares the mission energy with the pack, evaluates the counter-current scenario, computes the peak currents, applies a lumped cable resistance and thermal model, assembles the BMS matrix, reserves the emergency-ascent energy and estimates the depth-hold duty cycle. It then runs the check list and writes the JSON and CSV tables. It exits non-zero if a required check fails; the counter-current insufficiency is a documented limitation, not a failure.

## 4. Load profile

| Subsystem | Average (W) | Peak (W) | Average share | Peak share |
| :--- | :--- | :--- | :--- | :--- |
| Main propulsion | 100.00 | 1200.00 | 37.31 % | 49.18 % |
| Vertical and balance thrusters | 40.00 | 800.00 | 14.93 % | 32.79 % |
| Mission computer | 30.00 | 60.00 | 11.19 % | 2.46 % |
| STM32 control boards | 5.00 | 10.00 | 1.87 % | 0.41 % |
| DVL | 10.00 | 25.00 | 3.73 % | 1.02 % |
| INS and IMU | 5.00 | 10.00 | 1.87 % | 0.41 % |
| Sonar | 25.00 | 80.00 | 9.33 % | 3.28 % |
| Camera | 8.00 | 15.00 | 2.99 % | 0.61 % |
| Lighting | 20.00 | 100.00 | 7.46 % | 4.10 % |
| Acoustic modem | 5.00 | 50.00 | 1.87 % | 2.05 % |
| Other sensors | 5.00 | 10.00 | 1.87 % | 0.41 % |
| Power-conversion losses | 15.00 | 80.00 | 5.60 % | 3.28 % |
| **Total** | **268.00** | **2440.00** | **100.00 %** | **100.00 %** |

Peak-to-average ratio: 9.10.

## 5. Mission energy

- Average load: **268.00 W** for 4.00 h.
- Mission energy: 268.00 W x 4.00 h = **1072.00 Wh**.
- With 20 % reserve and 80 % end-of-life capacity: 1072.00 / (0.8 x 0.8) = **1675.00 Wh** = **34.90 Ah** at 48 V.

## 6. Pack comparison

| Quantity | Value |
| :--- | :--- |
| Configuration | 13S1P Li-ion |
| Nominal voltage | 48.10 V (13 x 3.70 V) |
| Capacity | 40.00 Ah |
| Nominal energy | 1924.00 Wh |
| Reserve (20 % of nominal) | 384.80 Wh |
| Usable (reserve x end-of-life) | 1231.36 Wh |
| Mission energy | 1072.00 Wh |
| Margin | +159.36 Wh (+14.87 % of mission, +12.94 % of usable) |
| Endurance at average load | 4.59 h (275.7 min) |
| Nominal mission | **PASS** |

## 7. Counter-current limitation

**Status: insufficient.**

- Through-water speed: 1.5 m/s ground speed + 0.5 m/s head current = 2.0 m/s.
- Propulsion 228.00 W + non-propulsion 168.00 W = **396.00 W**.
- Mission energy: 396.00 W x 4.00 h = **1584.00 Wh**.
- Required installed with reserve and aging: 1584.00 / 0.64 = **2475.00 Wh** (51.45 Ah at 48.10 V).
- 13S 40 Ah pack: 1924.00 Wh nominal, 1231.36 Wh usable. **Deficit 551.00 Wh vs required and 352.64 Wh vs usable.**
- Endurance at 396.00 W: 3.11 h (77.7 % of the 4 h mission).

The 4 h mission is **not achievable** against this current with the 40 Ah pack. Options are a shorter mission (<= the endurance above), a lower ground speed, or a larger pack (>= the required installed energy above). No margin claim is made for this scenario; it is recorded as a limitation.

## 8. Peak current

- 2440 W / 48 V = **50.83 A**.
- 2440 W / 40 V minimum = **61.00 A**.
- C-rate at minimum voltage: 1.52 C vs 3.00 C envelope.
- BMS 100.00 A continuous: 63.93 % margin; 150.00 A peak: 145.90 % margin.

## 9. Cable sizing

Loop resistance = 0.0175 ohm.mm2/m x 4.0 m / 10.0 mm2 = **0.0070 ohm**. Thermal resistance assumption: 1.50 K/W lumped.

| ID | Case | Current (A) | Bus (V) | Drop (V) | Drop (%) | Loss (W) | Rise (K) | Conductor (C) | Result |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| CBL-01 | Average mission load | 5.58 | 48 | 0.0391 | 0.0814 | 0.22 | 0.33 | 30.33 | PASS |
| CBL-02 | Peak at 48 V nominal | 50.83 | 48 | 0.3558 | 0.7413 | 18.09 | 27.13 | 57.13 | PASS |
| CBL-03 | Specified 60 A sizing case | 60.00 | 48 | 0.4200 | 0.8750 | 25.20 | 37.80 | 67.80 | PASS |
| CBL-04 | Peak at 40 V pack minimum | 61.00 | 40 | 0.4270 | 1.0675 | 26.05 | 39.07 | 69.07 | PASS |

All cases keep the voltage drop below 3.00 % and the conductor below 105 C.

## 10. BMS protection matrix

14 rows; every row keeps the payload release inhibited and the protective rows drive the thrusters to a de-energized or zero-thrust state. The BMS never actuates the payload release.

| ID | Function | Threshold | Reaction | Thruster state |
| :--- | :--- | :--- | :--- | :--- |
| BMS-01 | Cell over-voltage | any cell >= 4.25 V for 1 s | Charge disabled, main contactor opened, fault latched | de-energized |
| BMS-02 | Cell under-voltage | any cell <= 2.80 V for 2 s | Main contactor opened, fault latched, emergency-ascent reserve retained | de-energized |
| BMS-03 | Pack over-current | discharge > 150 A for 100 ms; charge > 60 A for 1 s | Main contactor opened, fault latched | de-energized |
| BMS-04 | Cell over-temperature | any cell >= 60 C for 2 s | Main contactor opened, charge and discharge inhibited | de-energized |
| BMS-05 | Cell under-temperature | charge prohibited at <= 0 C; discharge trip at <= -10 C | Charge FET off below 0 C; main contactor opened below -10 C | de-energized |
| BMS-06 | Isolation fault | < 100 kOhm for 1 s | Main contactor opened, fault latched | de-energized |
| BMS-07 | Precharge | bus < 90 % of pack voltage after 2.0 s | Precharge FET off, main contactor close inhibited | de-energized |
| BMS-08 | Contactor weld | bus > 5.0 V after the open command | Close inhibited, fault latched, alarm to the flight controller | de-energized |
| BMS-09 | Leak interlock | wet signal for 1 s | Main contactor opened, fault latched | de-energized |
| BMS-10 | SOC estimate | warning at 30 %; reserve limit at 20 % | Mission abort request and controlled ascent at the reserve limit; no payload action | zero-thrust |
| BMS-11 | Balancing | enable > 4.00 V and delta > 20 mV; disable above 45 C | Passive balancing enabled; disabled on over-voltage or over-temperature | unchanged |
| BMS-12 | CAN status | no frame for 200 ms or bus-off | Flight-controller failsafe: zero thrust, mission abort, controlled ascent | zero-thrust |
| BMS-13 | Watchdog | no kick for 100 ms; 3 resets in 60 s | BMS outputs latch off (main contactor open) | de-energized |
| BMS-14 | Short circuit | > 300 A | Main contactor opened within 10 ms or fuse clears | de-energized |

## 11. Emergency ascent reserve

100 m / 0.6 m/s = 166.7 s; 50 W x 166.7 s = **2.315 Wh** (about 2.3 Wh). With the reserve policy: **2.894 Wh held**. This energy is held in the pack reserve and excluded from the mission budget.

## 12. Depth-hold duty cycle

- Vertical/balance allocation: 40.00 W average / 800.00 W peak = **5.00 %** mission duty.
- Hold power (20.00 N residual buoyancy, 0.05 m/s correction, 50 % efficiency): 2.00 W = **0.25 %** duty.
- In a 0.3 m/s vertical current: 12.00 W = **1.50 %** duty.
- 10 s peak burst: 2.22 Wh; 4 h allocation: 160.00 Wh (14.93 % of mission energy).

## 13. Checks

| ID | Check | Result | Detail |
| :--- | :--- | :--- | :--- |
| CHK-01 | Load profile average matches the 268 W design budget | PASS | computed 268.00 W vs design 268.00 W |
| CHK-02 | Load profile peak matches the 2440 W design budget | PASS | computed 2440.00 W vs design 2440.00 W |
| CHK-03 | Mission energy matches 268 W x 4 h = 1072 Wh | PASS | computed 1072.00 Wh vs design 1072.00 Wh |
| CHK-04 | Required installed energy is 1675 Wh (34.9 Ah at 48 V) | PASS | computed 1675.00 Wh = 34.90 Ah at 48 V |
| CHK-05 | Pack nominal energy is 1924 Wh | PASS | 13S x 3.70 V = 48.10 V; 48.10 V x 40.00 Ah = 1924.00 Wh |
| CHK-06 | Usable energy is 1231.36 Wh with 20 % reserve and 80 % aging | PASS | computed 1231.36 Wh vs design 1231.36 Wh |
| CHK-07 | Nominal mission fits the usable pack energy | PASS | mission 1072.00 Wh <= usable 1231.36 Wh; margin 159.36 Wh (14.87 %) |
| CHK-08 | Peak current is 50.83 A at 48 V and 61 A at 40 V | PASS | 50.833 A at 48 V; 61.000 A at 40 V |
| CHK-09 | Peak current stays within the BMS continuous rating | PASS | 61.00 A peak <= 100.00 A BMS continuous (63.93 % margin) |
| CHK-10 | Peak C-rate stays within the cell-selection envelope | PASS | 1.52 C <= 3.00 C envelope |
| CHK-11 | Cable voltage drop stays below 3 % | PASS | maximum 1.0675 % < 3.0000 % |
| CHK-12 | Cable conductor temperature stays below the insulation limit | PASS | maximum 69.07 C < 105 C |
| CHK-13 | Emergency ascent energy is held in reserve and excluded from the mission budget | PASS | 2.315 Wh raw / 2.894 Wh held <= 384.80 Wh reserve; not in the 1072.00 Wh mission budget |
| CHK-14 | BMS matrix covers all required protection functions | PASS | 14 rows; missing functions: none |
| CHK-15 | BMS actuator effects are safe (no payload release, thrusters safe) | PASS | payload release inhibited in all 14 rows: True; 12 protective rows with a safe thruster state: True |
| CHK-16 | Depth-hold duty cycle stays within the vertical-thruster allocation | PASS | mission duty 5.00 %; worst-case hold duty 1.50 % |
| CHK-17 | Usable energy supports the 4 h mission at average load | PASS | endurance 4.59 h >= 4.00 h |
| LIM-01 | Limitation: counter-current scenario is correctly detected as insufficient | PASS (limitation) | required 2475.00 Wh > pack 1924.00 Wh; deficit 551.00 Wh |

Required checks failed: none.

## 14. Honesty boundary

This is a **preliminary analytical power budget only**. No battery abuse test, no thermal chamber test and no EMC test was performed. No bench, HIL, sea-trial or supplier-datasheet verification was performed either. The BMS matrix is a design allocation, not validated hardware; the cable thermal model is a lumped estimate without CFD; the depth-hold and counter-current powers are preliminary design assumptions. No certification, qualification, type approval or production release is claimed. Every number is a deterministic host-side calculation from `data/p4_parameters.json`.
