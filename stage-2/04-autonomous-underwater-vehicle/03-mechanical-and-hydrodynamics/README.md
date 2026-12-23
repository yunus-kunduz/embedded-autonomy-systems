# Mechanical and Hydrodynamics (P3)

Preliminary closed-form mechanical, hydrostatic, hydrodynamic and energy baseline for the
**industrial survey AUV** of Project 04. The platform is civil and unarmed: a 60 kg,
1.8 m, torpedo-shaped survey vehicle rated for a **100 m design depth**, cruising at
1.5 m/s and capable of 2.5 m/s, with a **300 mm hull diameter candidate**.

This module is analysis only. It contains no hardware driver, actuator command path or
autonomy software; those live in the other phases of the AUV project.

## Honesty boundary

All numbers here are **preliminary closed-form reference calculations**. They are **not**
FEA solver output, **not** CFD output, **not** hydrostatic chamber test data, and not
prototype or field evidence. No certification, class approval or production-release claim
is made. The buckling formula is a classical elastic estimate without imperfection
sensitivity; a 0.5 knockdown sensitivity is reported alongside it because real shells
buckle below the ideal value.

## Inputs

- `data/p3_parameters.json` - every assumption and material property used by the
  generator (seawater density, gravity, atmospheric pressure, viscosity, mission
  speeds, hull geometry and Al 6061-T6 allowables, buoyancy/stability assumptions,
  hydrodynamic coefficients, vertical rates, verification tolerances and the model
  assumption list).
- No other inputs. The script is standard-library Python 3.10+ and reads only that file.

## Formulas

| Quantity | Formula |
| :--- | :--- |
| Absolute pressure | `p_abs(z) = p_atm + rho g z` |
| Differential pressure | `dP(z) = p_abs(z) - p_internal`, `p_internal = 1 atm` |
| Hoop stress (thin wall, closed ends) | `sigma_hoop = dP r / t` |
| Axial stress | `sigma_axial = dP r / (2 t)` |
| von Mises stress | `sigma_vm = sqrt(sigma_hoop^2 + sigma_axial^2 - sigma_hoop sigma_axial)` |
| Yield safety factor | `SF = sigma_yield / sigma_vm` |
| External-pressure buckling | `P_cr = 2 E / sqrt(3 (1 - nu^2)) * (t / D)^3`, `D = 0.30 m - t` |
| Buckling margin | `P_cr / dP` (requirement >= 2.0) |
| Weight | `W = m g` |
| Neutral displacement | `V = m / rho` |
| Righting moment | `M = W GM sin(theta)`, `GM = CB - CG` (fully submerged) |
| Drag | `F_D = 0.5 rho CdA v^2` |
| Mechanical / electrical power | `P_mech = F_D v`, `P_elec = P_mech / eta` |
| Reynolds number | `Re = rho v L / mu` |
| Thruster count | `N = ceil(F_D * 1.3 / 50 N)` |
| Vertical thrust / energy | `T = 0.5 rho CdA v_vert^2`, `t = z / v_vert`, `E = T v_vert t / eta` |
| Hull shell mass | `m_cyl = pi (r_o^2 - r_i^2) L rho`, `m_caps = 2 * (2/3) pi (r_o^3 - r_i^3) rho` |
| Mass margin | `margin = 60 kg - (hull + payload + battery + thrusters + electronics)` |

Key constants: seawater `rho = 1025 kg/m3`, `g = 9.81 m/s2`, `p_atm = 101325 Pa`,
`mu = 1.05e-3 Pa.s`, `CdA = 0.025 m2`, propulsion efficiency `eta = 0.45`,
Al 6061-T6 `rho = 2700 kg/m3`.

## Key results

| Item | Result |
| :--- | :--- |
| Pressure at 100 m | **1,106,850 Pa absolute** (11.0685 bar); **1,005,525 Pa differential** against 1 atm internal (10.055 bar) |
| Hull membrane strength | 6 mm: SF 12.68; 8 mm: SF 16.90; 10 mm: SF 21.13 (all far above 1.5) |
| Hull buckling | 6 mm: `P_cr/dP` 0.71; 8 mm: 1.73; **10 mm: 3.44** (requirement 2.0) |
| Selected wall thickness | **10 mm**, buckling-governed (yield alone would allow 6 mm) |
| Buoyancy | Weight **588.6 N**; neutral volume **0.058537 m3**; **1.5 kg (14.715 N) reserve**; design displacement 0.060000 m3 |
| Stability | `GM = CB - CG = 30 mm`; righting moment at 10 deg **3.066 N.m** (~3.07 N.m) |
| Drag at 1.5 m/s | **28.828 N**; mechanical 43.242 W; **electrical 96.094 W** |
| Reynolds number | **2,635,714** at 1.5 m/s over 1.8 m (turbulent) |
| Thruster sizing | **1 x 50 N** at cruise; **3 x 50 N** at 2.5 m/s with the 1.3 margin (2 without margin) |
| Vertical transit | Ascent 0.6 m/s: **166.67 s**, thrust estimate 4.612 N, **1025 J** electrical. Descent 0.5 m/s: 200 s, 3.203 N, 711.8 J |
| Hull structural mass | **44.034 kg** (36.898 kg cylinder + 7.136 kg for two caps), **73.4 %** of the 60 kg budget |
| Mass margin | **-2.234 kg**: 10.966 kg left for battery/thrusters/electronics after hull and 5 kg payload, versus 13.200 kg estimated - **does not close** (`LIM-MASS-01`) |
| Verification | **17/17 checks pass**, 1 open design limitation; the script exits non-zero if any check fails |

## Hull structural mass and mass budget

Geometry: a 1.5 m cylindrical shell (0.30 m outside diameter, 10 mm wall) plus two
hemispherical end caps (0.15 m outer radius, same wall), Al 6061-T6 at 2700 kg/m3 -
overall hull length 1.8 m. The 1.5 m cylinder is the **lower bound** of the architecture's
1.5-2.0 m pressure-hull length, i.e. the most favourable case for mass.

| Item | Mass (kg) |
| :--- | ---: |
| Cylinder shell | 36.898 |
| Two hemispherical end caps | 7.136 |
| **Hull structural mass** | **44.034** |
| Payload (requirement) | 5.000 |
| Battery (768.8 Wh at 150 Wh/kg) | 5.300 |
| Thrusters and ESCs (3 x 50 N-class + drivers) | 3.900 |
| Electronics and harness | 4.000 |
| **Estimated total** | **62.234** |
| **Margin versus 60 kg** | **-2.234** |

The hull alone leaves 15.966 kg; after the 5 kg payload, 10.966 kg remains for battery,
thrusters and electronics against a 13.200 kg estimate. At the 2.0 m upper architecture
length the margin is -14.534 kg. Mass closure would need a cylinder of at most 1.409 m.

The pressure hull also displaces 0.120166 m3 = **123.2 kg of seawater**, 2.05x the 60 kg
vehicle mass; the trim ballast needed to submerge a 60 kg vehicle would make the mass
overrun worse. **The mass does not close and the hull architecture must be revisited**
(recorded as `LIM-MASS-01` in `data/p3_results.json` and the verification report).

## Hull architecture alternatives (preliminary)

Screening comparison only - same 1.5 m + caps geometry and the same classical formulas,
**not fully analysed designs**:

| Alternative | Hull mass (kg) | Delta vs 10 mm Al (kg) | Budget margin (kg) | Buckling factor | Strength SF |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Al 6061-T6 8 mm + 5 ring stiffeners | 37.354 | -6.680 | +4.446 | 1.73 unstiffened (rings not quantified) | 16.90 |
| Titanium Grade 5, 8 mm | 58.262 | +14.227 | -16.462 | 2.86 | 53.90 |
| Carbon-fibre composite, 10 mm | 26.094 | -17.940 | +15.706 | 2.96 | 22.97 (indicative) |

Titanium meets buckling at 8 mm but its density makes it heavier than Al at equal buckling
pressure; the composite saves the most mass but its failure modes, joints and imperfection
sensitivity are unassessed; the 8 mm ring-stiffened Al saves 6.7 kg and still needs FEA to
demonstrate the ring buckling benefit.

## Files

| Path | Role |
| :--- | :--- |
| `README.md` | This document: purpose, inputs, formulas, honesty boundary |
| `analysis/run_p3_analysis.py` | Deterministic generator (stdlib only, fully typed) |
| `data/p3_parameters.json` | All assumptions and material properties |
| `data/p3_results.json` | Generated: every computed section plus the check list |
| `data/p3_pressure.csv` | Generated: pressure versus depth table |
| `data/p3_drag_power.csv` | Generated: speed sweep with drag and power |
| `verification/p3_report.md` | Generated: Markdown verification report with the check summary |

## Reproduce

From this directory:

```bash
python3 analysis/run_p3_analysis.py
```

The generator writes the four artefacts above and exits `0` only when every check in
`data/p3_results.json` passes. Output is deterministic: no timestamps, hostnames,
platform strings or git state are written; the results file records the SHA-256 of the
parameter file instead.

Quality gates (when the tools are installed):

```bash
ruff check analysis/run_p3_analysis.py
ruff format --check analysis/run_p3_analysis.py
mypy --strict analysis/run_p3_analysis.py
```

## Model assumptions and limitations

- Seawater is incompressible with constant density; no depth-dependent density or
  temperature.
- Thin-wall membrane theory with the outside radius; no local stress concentrations at
  penetrators, hatches, flanges or welds.
- Classical elastic buckling of a long unstiffened cylinder; no FEA eigenvalue analysis,
  no measured imperfections, no stiffener rings. The 0.5 knockdown sensitivity at 10 mm
  is 1.72 and is reported for honesty.
- Constant `CdA` and constant propulsion efficiency over the whole speed range; no CFD,
  no speed-dependent resistance, no propeller open-water map.
- Fully submerged stability with a single compartment, no free surface and no ballast
  dynamics.
- Vertical transit is steady state in neutral trim: the thruster covers hydrodynamic
  drag only. Depth change is ballast/buoyancy-driven; a 60 kg vehicle raised 100 m would
  otherwise need 58,860 J of potential energy.
- No hydrostatic chamber test, no pressure-cycling fatigue, no thermal or corrosion
  allowance, no manufacturing tolerance stack for the hull.
- Hull and subsystem masses are estimates: 1.5 m baseline of a 1.5-2.0 m architecture,
  top-down subsystem allocations (no supplier data), and fairing, ballast, penetrators
  and fasteners are excluded from the budget. The material alternatives are a screening
  comparison, not fully analysed designs.
