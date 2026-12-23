# P3 Mechanical and Hydrodynamics Verification Report

Deterministic output of `analysis/run_p3_analysis.py` for the industrial survey AUV (100 m design depth).

## Honesty boundary

Preliminary closed-form analysis only: no FEA, no CFD, no hydrostatic chamber test and no prototype data. The numbers are analytical reference values for concept sizing, not certification evidence.

## Inputs

- Parameter file: `data/p3_parameters.json` (SHA-256 `7f03397638fc7cb9ab9d07c843fcf0871b25a1dbbe852a83dfd7de1a3ee27ddd`)
- Seawater density 1025 kg/m3, gravity 9.81 m/s2, atmospheric pressure 101,325 Pa
- Vehicle mass 60 kg, length 1.8 m, cruise 1.5 m/s, max 2.5 m/s
- Hull: Al 6061-T6, outside diameter 0.30 m, candidate walls 6/8/10 mm

## 1. Hydrostatics

`p_abs(z) = p_atm + rho g z`, `p_diff(z) = p_abs(z) - p_internal`, with `p_internal = 1 atm`.

| Depth (m) | Absolute (Pa) | Absolute (bar) | Differential (Pa) | Differential (bar) |
| :--- | :--- | :--- | :--- | :--- |
| 0.0 | 101,325 | 1.0132 | 0 | 0.0000 |
| 10.0 | 201,878 | 2.0188 | 100,552 | 1.0055 |
| 30.0 | 402,982 | 4.0298 | 301,658 | 3.0166 |
| 50.0 | 604,088 | 6.0409 | 502,762 | 5.0276 |
| 100.0 | 1,106,850 | 11.0685 | 1,005,525 | 10.0552 |
| 200.0 | 2,112,375 | 21.1238 | 2,011,050 | 20.1105 |
| 500.0 | 5,128,950 | 51.2895 | 5,027,625 | 50.2762 |
| 1000.0 | 10,156,575 | 101.5657 | 10,055,250 | 100.5525 |

At 100 m: absolute **1,106,850 Pa (11.0685 bar)**, differential **1,005,525 Pa (10.0552 bar)**.

## 2. Hull strength and external-pressure buckling

Thin-wall membrane stresses with closed ends: `sigma_hoop = dP r / t`, `sigma_axial = dP r / (2 t)`, `sigma_vm = sqrt(sigma_hoop^2 + sigma_axial^2 - sigma_hoop sigma_axial)`, `SF_yield = 276 MPa / sigma_vm` against the Al 6061-T6 yield strength.

Elastic buckling of a long unstiffened thin cylinder under external pressure: `P_cr = 2 E / sqrt(3 (1 - nu^2)) * (t / D)^3`, with `D = 0.30 m - t` the mean diameter, `E = 69 GPa` and `nu = 0.33`. The requirement is `P_cr / dP >= 2.0`; a 0.5 imperfection knockdown sensitivity is also listed.

| t (mm) | Hoop (MPa) | Axial (MPa) | von Mises (MPa) | Yield SF | P_cr (Pa) | P_cr/dP | 0.5 P_cr/dP |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 6 | 25.14 | 12.57 | 21.77 | 12.68 | 717,409 | 0.71 | 0.36 |
| 8 | 18.85 | 9.43 | 16.33 | 16.90 | 1,735,708 | 1.73 | 0.86 |
| 10 | 15.08 | 7.54 | 13.06 | 21.13 | 3,460,678 | 3.44 | 1.72 |

Minimum thickness for yield SF >= 1.5: **6 mm**. Minimum for P_cr/dP >= 2.0: **10 mm**. Selected wall thickness: **10 mm** (buckling-governed).

At the selected thickness: yield SF **21.13**, buckling factor **3.44**, knockdown buckling factor 1.72.

## 3. Hull structural mass and 60 kg mass budget

Geometry: 1.5 m cylindrical shell (0.30 m outside diameter, 10 mm wall) plus two hemispherical end caps (0.15 m outer radius, same wall), Al 6061-T6 at 2700 kg/m3; overall hull length 1.8 m. This is the lower bound of the 1.5-2.0 m architecture length, the most favourable case for mass.

`m_cyl = pi (r_o^2 - r_i^2) L rho`, `m_cap = 2/3 pi (r_o^3 - r_i^3) rho`.

| Item | Mass (kg) | Basis |
| :--- | :--- | :--- |
| Cylinder shell | 36.898 | 1.5 m at 0.30 m OD, 10 mm wall |
| Two hemispherical caps | 7.136 | 2 x 0.15 m outer radius, 10 mm wall |
| **Hull structural mass** | **44.034** | 73.4 % of 60 kg |
| Payload | 5.000 | Requirement |
| Battery | 5.300 | 768.8 Wh at 150 Wh/kg |
| Thrusters and ESCs | 3.900 | 3 x 50 N-class + drivers |
| Electronics and harness | 4.000 | Control, nav, sonar, comms, BMS, harness |
| **Estimated total** | **62.234** | Hull + payload + subsystems |
| **Margin vs 60 kg** | **-2.234** | Does not close |

Remaining after the hull: **15.966 kg**; after the 5 kg payload: **10.966 kg** for battery, thrusters and electronics, against a 13.200 kg nominal estimate.

Pressure-hull displacement: 0.120166 m3 = 123.2 kg of seawater, 2.05x the 60 kg vehicle mass; trim ballast needed to submerge would make the mass overrun worse.

At the 2.0 m upper architecture length: hull 56.334 kg, margin -14.534 kg. Mass closure would need a cylinder of at most 1.409 m.

> **The mass does not close.** Open limitation `LIM-MASS-01`: the hull architecture must be revisited before CDR.

## 4. Hull architecture alternatives (preliminary)

Screening only: the same 1.5 m + caps geometry and the same classical formulas are reused with each material; these are not fully analysed designs.

| Alternative | Shell (kg) | Rings (kg) | Total (kg) | Delta (kg) | Margin (kg) | Buckling factor | Strength SF |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Al 6061-T6 8 mm with ring stiffeners | 35.509 | 1.845 | 37.354 | -6.680 | +4.446 | 1.73 | 16.90 |
| Titanium Grade 5 (Ti-6Al-4V) 8 mm | 58.262 | 0.000 | 58.262 | +14.227 | -16.462 | 2.86 | 53.90 |
| Carbon-fibre composite 10 mm (quasi-isotropic) | 26.094 | 0.000 | 26.094 | -17.940 | +15.706 | 2.96 | 22.97 |

- **Al 6061-T6 8 mm with ring stiffeners**: Saves mass versus 10 mm; the ring buckling benefit is not quantified here and needs FEA. Long-cylinder factor shown unstiffened; rings force shorter buckling waves and are expected to clear 2.0.
- **Titanium Grade 5 (Ti-6Al-4V) 8 mm**: Strength is excellent, but density dominates the buckling-limited mass: 97 % of the 60 kg budget. Classical long-cylinder factor; stronger and stiffer than Al but much denser.
- **Carbon-fibre composite 10 mm (quasi-isotropic)**: Largest mass saving; delamination, impact, fatigue, penetrator joints and imperfection sensitivity are unassessed. Indicative membrane modulus only; composite buckling and failure criteria require test and FEA.

## 5. Buoyancy and stability

- Weight: **588.6 N** from 60 kg x 9.81 m/s2.
- Neutral displacement volume: **0.058537 m3**; design displacement with 1.5 kg reserve: 0.060000 m3.
- Reserve buoyancy: **1.5 kg equivalent = 14.715 N** (2.5 % of vehicle mass).
- Metacentric height (fully submerged): **30.0 mm** with CB above CG.
- Righting moment at 10 deg: **3.066 N.m** (W GM sin(theta)).
- Indicative equivalent cylinder length at 300 mm for neutral displacement: 0.828 m.

## 6. Hydrodynamics, power and Reynolds number

`F_D = 0.5 rho CdA v^2`, `P_mech = F_D v`, `P_elec = P_mech / eta`, with `CdA = 0.025 m2` and `eta = 0.45`.

| Speed (m/s) | Drag (N) | Mechanical (W) | Electrical (W) |
| :--- | :--- | :--- | :--- |
| 0.5 | 3.203 | 1.602 | 3.559 |
| 1.0 | 12.812 | 12.812 | 28.472 |
| 1.5 | 28.828 | 43.242 | 96.094 |
| 2.0 | 51.250 | 102.500 | 227.778 |
| 2.5 | 80.078 | 200.195 | 444.878 |
| 3.0 | 115.312 | 345.938 | 768.750 |

At 1.5 m/s: drag **28.828 N**, mechanical 43.242 W, electrical **96.094 W**.

Reynolds number at 1.5 m/s: `Re = rho v L / mu = 2,635,714` (L = 1.8 m, mu = 1.050e-03 Pa.s, nu = 1.024e-06 m2/s); turbulent flow.

## 7. Thruster sizing

50 N-class thrusters with a 1.3 sizing margin:

- Cruise (1.5 m/s): required 37.48 N -> **1 thruster(s)**.
- Max speed (2.5 m/s): required 104.10 N -> **3 thrusters** (3 x 50 N = 150 N installed, 69.4 % utilisation).
- Without the margin, max speed needs 2 thrusters.

## 8. Vertical transit and energy

Steady state in neutral trim: `T = 0.5 rho CdA v_vert^2` (drag only). The 60 kg weight is carried by ballast/buoyancy, not by the thruster.

- Ascent at 0.6 m/s: thrust estimate **4.612 N**, time **166.67 s**, electrical power 6.15 W, energy **1025.0 J**.
- Descent at 0.5 m/s: thrust estimate 3.203 N, time 200.00 s, electrical energy 711.8 J.
- With the 1.5 kg reserve (14.7 N): ascent needs 0.00 N of thrust; descent against the reserve needs 17.92 N.
- For reference, hoisting 60 kg by 100 m would take 58,860 J of potential energy; the baseline avoids that by transiting ballasted.

## 9. Check summary

| ID | Check | Computed | Expected | Result |
| :--- | :--- | :--- | :--- | :--- |
| CHK-PRS-01 | Absolute pressure at 100 m design depth | 1106850.000 | 1106850.000 | PASS |
| CHK-PRS-02 | Differential pressure at 100 m against 1 atm internal | 1005525.000 | 1005525.000 | PASS |
| CHK-STR-01 | Hull yield safety factor at selected wall thickness | 21.130 | 1.500 | PASS |
| CHK-STR-02 | Hull external-pressure buckling factor at selected wall thickness | 3.442 | 2.000 | PASS |
| CHK-BUO-01 | Vehicle weight from 60 kg mass | 588.600 | 588.600 | PASS |
| CHK-BUO-02 | Positive reserve buoyancy | 1.500 | 1.500 | PASS |
| CHK-BUO-03 | Righting moment at 10 deg heel with CB 30 mm above CG | 3.066 | 3.070 | PASS |
| CHK-DYN-01 | Drag force at 1.5 m/s cruise | 28.828 | 28.830 | PASS |
| CHK-DYN-02 | Electrical power at 1.5 m/s cruise | 96.094 | 96.100 | PASS |
| CHK-DYN-03 | Reynolds number at 1.5 m/s over 1.8 m | 2635714.286 | 2640000.000 | PASS |
| CHK-THR-01 | Installed thrust at max speed covers the 1.3 sizing margin | 150.000 | 104.102 | PASS |
| CHK-THR-02 | Number of 50 N-class thrusters at max speed | 3.000 | 3.000 | PASS |
| CHK-VER-01 | Ascent time from 100 m at 0.6 m/s | 166.667 | 166.670 | PASS |
| CHK-VER-02 | Ascent electrical energy from 100 m | 1025.000 | 1025.000 | PASS |
| CHK-MAS-01 | Mass remaining after the hull covers the 5 kg payload | 15.966 | 5.000 | PASS |
| CHK-ALT-01 | Composite alternative saves hull mass versus the 10 mm Al baseline | 17.940 | 0.000 | PASS |
| CHK-ALT-02 | Titanium alternative meets the buckling factor (unstiffened) | 2.863 | 2.000 | PASS |

Result: **17/17 checks passed** - overall PASS. Open design limitations: 1.

### Open design limitations

| ID | Limitation | Status | Key numbers |
| :--- | :--- | :--- | :--- |
| LIM-MASS-01 | Pressure-hull mass does not close within the 60 kg vehicle budget | OPEN | margin -2.234 kg; shortfall 2.234 kg; hull 44.034 kg |

- **LIM-MASS-01 action:** Revisit the hull architecture (shorter pressure hull, 8 mm ring-stiffened wall or composite) and re-run P3 before CDR.

## Analysis limitations

- Closed-form membrane and classical buckling estimates only; no FEA, eigenvalue buckling analysis, imperfection sensitivity study or hydrostatic chamber test.
- Constant CdA and constant propulsion efficiency; no CFD, no speed-dependent resistance, no propeller open-water map.
- Stability assumes a fully submerged, single-compartment body with no free surface and no ballast dynamics.
- Vertical transit is steady state; acceleration, currents and tether effects are not modelled.
- Hull and subsystem masses are estimates: 1.5 m baseline of a 1.5-2.0 m architecture, top-down subsystem allocations, no supplier data; the material alternatives are screening only.

## Reproduce

```bash
python3 analysis/run_p3_analysis.py
```
