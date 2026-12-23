# P4 - Power and Energy (Industrial Survey AUV)

- **Status:** Complete at host-reference analysis level - `PASS_WITH_LIMITATION`
- **Vehicle:** civil unarmed industrial survey AUV, 48 V nominal bus, 4 h mission, 100 m operating depth
- **Evidence:** [`data/p4_results.json`](data/p4_results.json), [`verification/p4_report.md`](verification/p4_report.md)

## Purpose

Preliminary power and energy budget for the AUV: it sizes the battery against the 4 h mission,
checks the peak currents, sizes the main 48 V cable, defines the BMS protection matrix, reserves
emergency-ascent energy and estimates the depth-hold duty cycle. The result is an analytical
allocation baseline for the next design phase, not a qualification of any hardware.

## Inputs

All inputs and assumptions live in [`data/p4_parameters.json`](data/p4_parameters.json):

| Input | Value |
| :--- | :--- |
| Load profile | 12 subsystems, 268 W average / 2440 W peak |
| Bus / mission / depth | 48 V nominal, 4 h, 100 m |
| Energy policy | 20 % reserve, 80 % end-of-life capacity (multiplicative) |
| Battery | 13S1P Li-ion, 48.1 V nominal, 40 Ah, 1924 Wh, 40 V minimum, 100 A continuous / 150 A peak BMS envelope |
| Counter-current scenario | 1.5 m/s ground speed against 0.5 m/s head current, 228 W propulsion |
| Main cable | 2 m one-way, 10 mm2 copper, 0.0175 ohm.mm2/m, 60 A sizing case, 1.5 K/W lumped thermal resistance |
| Emergency ascent | 100 m at 0.6 m/s, 50 W |
| Depth hold | 20 N residual buoyancy, 0.05 m/s correction, 0.3 m/s vertical current, 50 % thruster efficiency |
| BMS | 14 protection rows with preliminary cell, pack, isolation, precharge, weld, leak, SOC, balancing, CAN and watchdog thresholds |

## Method

`analysis/run_p4_analysis.py` (Python 3.10+, standard library only) performs, deterministically:

1. Sums the load profile (average and peak) and checks it against the 268 W / 2440 W design budget.
2. Computes mission energy, then scales by the reserve and end-of-life factors to get the required installed energy and capacity.
3. Models the 13S 40 Ah pack, its usable energy and the margin over the nominal mission.
4. Re-runs the mission with the counter-current propulsion power and compares it against the pack.
5. Computes peak current at the 48 V bus and at the 40 V pack minimum, with C-rate and BMS margins.
6. Applies loop resistance, voltage drop, I2R loss and a lumped thermal resistance to four cable cases.
7. Assembles the BMS matrix and verifies that no row can command payload release and that every protective row drives the thrusters to a de-energized or zero-thrust state.
8. Reserves emergency-ascent energy outside the mission budget and estimates the depth-hold duty cycle.
9. Runs 17 required checks plus the counter-current limitation check; it exits non-zero if a required check fails.

## Key results

| Quantity | Result |
| :--- | :--- |
| Load | 268 W average / 2440 W peak (9.1x) |
| Mission energy | 268 W x 4 h = **1072 Wh** |
| Required installed | 1072 / (0.8 x 0.8) = **1675 Wh** = **34.9 Ah** at 48 V |
| Pack | 13S1P, 48.1 V, 40 Ah = **1924 Wh** nominal |
| Usable | 1924 x 0.8 x 0.8 = **1231.36 Wh** |
| Nominal margin | **+159.36 Wh** (+14.87 % of mission, +12.94 % of usable); endurance 4.59 h |
| Counter-current | 396 W x 4 h = 1584 Wh -> **2475 Wh required**, **insufficient** against 1924 Wh (deficit 551 Wh); endurance 3.11 h |
| Peak current | **50.83 A** at 48 V, **61 A** at 40 V (1.52 C); BMS 100 A continuous margin 63.93 %, 150 A peak margin 145.90 % |
| Main cable | 7 mOhm loop; max drop **1.0675 %** (< 3 %); max conductor **69.07 C** (< 105 C) at 61 A |
| Emergency ascent | 2.315 Wh raw (~2.3 Wh), **2.894 Wh held** in the pack reserve, excluded from the mission budget |
| Depth hold | 5.00 % mission duty; 0.25 % still-water hold; 1.50 % in a 0.3 m/s vertical current |
| Checks | **18/18 pass** (17 required + 1 limitation), exit code 0 |

## Counter-current limitation

The 4 h mission cannot be flown at 1.5 m/s ground speed against a 0.5 m/s head current with the
40 Ah pack: the scenario needs 2475 Wh installed (51.45 Ah at 48.1 V) against 1924 Wh, and only
3.11 h of endurance is available. The script records this as `insufficient` and the limitation check
passes only because the insufficiency is correctly detected. Options are a shorter mission, a lower
ground speed or a larger pack.

## Deliverables

| Deliverable | Path |
| :--- | :--- |
| This README | [`README.md`](README.md) |
| Parameters and assumptions | [`data/p4_parameters.json`](data/p4_parameters.json) |
| Analysis script | [`analysis/run_p4_analysis.py`](analysis/run_p4_analysis.py) |
| Machine-readable results | [`data/p4_results.json`](data/p4_results.json) |
| Load profile table | [`data/p4_load_profile.csv`](data/p4_load_profile.csv) |
| BMS protection matrix | [`data/p4_battery_matrix.csv`](data/p4_battery_matrix.csv) |
| Cable sizing table | [`data/p4_cable_sizing.csv`](data/p4_cable_sizing.csv) |
| Generated report | [`verification/p4_report.md`](verification/p4_report.md) |

## Reproduce

```bash
cd stage-2/04-autonomous-underwater-vehicle/04-power-and-energy
python3 analysis/run_p4_analysis.py
ruff check analysis/run_p4_analysis.py
ruff format --check analysis/run_p4_analysis.py
mypy --strict analysis/run_p4_analysis.py
```

## Honesty boundary

This is a **preliminary analytical power budget only**. No battery abuse test, thermal chamber
test, EMC test, bench test, HIL test, sea trial or supplier-datasheet verification was performed.
The BMS matrix is a design allocation, not validated hardware; the cable thermal model is a lumped
estimate without CFD; the counter-current, depth-hold and emergency-ascent powers are preliminary
design assumptions. No certification, qualification, type approval or production release is
claimed. All outputs are deterministic host-side calculations from `data/p4_parameters.json`.
