# Engine Design and Operation

- **Concept:** mixed-flow low-bypass turbofan, dry (no afterburner), twin installation, 2 × 90 kW ISG.
- **Design targets:** OPR 30, T4 1900 K, BPR 0.5.
- **Cycle:** Brayton cycle - intake compression, fan/LPC compression, HPC compression, constant-pressure combustion, HPT/LPT expansion, mixing and nozzle acceleration.

## Working principle

Air enters through the S-duct inlet (station 1) and is compressed by the 3-stage fan/LPC (2.5). The core stream is compressed further by the HPC (3), fuel is burned in the annular combustor (4), and the HPT (4.5) extracts shaft power for the HPC and the ISG. The LPT (5) drives the fan. Core and bypass streams mix (6) and expand through the convergent nozzle throat (8) and exit (9). No reheat is used; the civil baseline is dry.

## Computed results

| Metric | Value |
| :--- | :--- |
| Sea-level static thrust (2 engines) | 232.48 kN |
| Cruise thrust (2 engines) | 189.43 kN |
| Cruise fuel flow (2 engines) | 5.8733 kg/s |
| Cruise TSFC | 1.0946 kg/(kgf h) |
| Cruise thermal efficiency | 0.1721 |
| Cruise overall efficiency | 0.1881 |
| LPT power limited at cruise | False |

## Station table (cruise design point)

| Station | Description | Tt K | pt Pa | m kg/s | V m/s |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 0 | Freestream | 216.65 | 18753.9 | 140.0 | 250.81 |
| 1 | Inlet lip | 247.96 | 29476.3 | 140.0 | 250.81 |
| 2 | Fan face | 247.96 | 29476.3 | 140.0 | 250.81 |
| 2.5 | Fan/LPC exit | 384.89 | 117905.2 | 140.0 | 0.0 |
| 3 | HPC exit | 733.25 | 884289.1 | 93.33 | 0.0 |
| 4 | Combustor exit | 1900.0 | 848917.6 | 96.27 | 0.0 |
| 4.5 | HPT exit | 1597.43 | 385599.0 | 96.27 | 0.0 |
| 5 | LPT exit | 1419.54 | 227250.8 | 96.27 | 0.0 |
| 6 | Mixer/nozzle entry | 1111.29 | 112080.7 | 142.94 | 0.0 |
| 8 | Nozzle throat | 943.82 | 60075.5 | 142.94 | 605.86 |
| 9 | Nozzle exit | 943.82 | 60075.5 | 142.94 | 605.86 |

## OPR sweep

| OPR | Thrust N | TSFC kg/(kgf h) | Thermal eff | Overall eff |
| :--- | :--- | :--- | :--- | :--- |
| 24.0 | 96582.2 | 1.1187 | 0.1708 | 0.1841 |
| 26.0 | 95928.6 | 1.1103 | 0.1713 | 0.1855 |
| 28.0 | 95307.3 | 1.1023 | 0.1717 | 0.1868 |
| 30.0 | 94714.4 | 1.0946 | 0.1721 | 0.1881 |
| 32.0 | 94146.8 | 1.0872 | 0.1726 | 0.1894 |
| 34.0 | 93601.9 | 1.0801 | 0.173 | 0.1906 |
| 36.0 | 93077.4 | 1.0732 | 0.1734 | 0.1919 |
| 38.0 | 92571.4 | 1.0666 | 0.1738 | 0.1931 |
| 40.0 | 92082.4 | 1.0601 | 0.1742 | 0.1942 |

## Open actions

- OA-10: thrust-model reconciliation - the analytical cycle gives 232.48 kN static (2 engines) versus the 190 kN P3 assumption, and 189.43 kN at the cruise design point versus the P3 cruise drag; the two models must be aligned before P7 control-law design.
- No engine test cell, altitude chamber, ice tunnel or fuel rig evidence exists; all values are analytical.

## Limitations

Constant specific heats per stream, ideal component efficiencies, no cooling-air model, no turbine map and no transient analysis. The model is a first-order cycle deck, not a validated engine model.
