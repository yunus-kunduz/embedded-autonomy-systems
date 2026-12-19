# Retention, Actuation and Inverted-Release Analysis

- **Baseline:** P8 (2026-12-19), revision P8-RevA
- **Status:** Closed-form host recomputation from P3 inputs; not a shock, vibration, release or endurance test and not bench evidence
- **Related:** [P8 README](../README.md), [Cassette and release gate](cassette_and_release_gate.md), [P3 payload retention and release report](../../03-mechanical-design-and-manufacturing/payload/payload_retention_release_report.md), [`p8_parameters.json`](../data/p8_parameters.json), [`p8_retention_release.csv`](../data/p8_retention_release.csv)

## 1. Method and inputs

The P8 generator recomputes the P3 payload retention, actuation, stored-energy, orientation and recoil calculations from the parameter values recorded in [`data/p8_parameters.json`](../data/p8_parameters.json). The calculation is closed-form and deterministic; no random seed affects the physics, and the scenario seeds (807, 808) only pin the trace rows. The inputs are the same values used in the P3 analysis: worst-case sensor-node cell mass 60.5 g (nominal marker cell 56.25 g), gravity 9.81 m/s², 30 g retention shock, 10 g rms vibration, two latch pins per cell Ø2.0 mm with 1.2 mm nominal protrusion (minimum 0.8 mm), pawl shear strength 50 MPa, minimum safety factor 2.0, solenoid force 0.90 N at 1.5 mm, return spring 0.35 N, latch friction 0.15 N, latch rail 5.0 V / 0.5 A / 1.0 s maximum, guide spring 0.020 J, hinge spring 0.030 J, maximum stored energy per marker 0.05 J, ejection stroke 25 mm, guide friction coefficient 0.2, 1.982 kg body mass for recoil, maximum body recoil 0.05 m/s and release confirmation timeout 2.0 s.

The result is a **closed-form** analytical recomputation; it is not a dynamic simulation, finite-element model, shock rig, vibration table or release test. The P3 report remains the design baseline; P8 confirms that its values are reproducible from the recorded inputs and adds the inverted-release, downward-assist, full three-orientation comparison and recoil checks in one results row set.

## 2. Retention and actuation margins

`RET1_retention_and_actuation_margins` (seed 807):

| Quantity | Formula | Value | Criterion | Result |
| :--- | :--- | ---: | :---: | :---: |
| Shock load on cell | 0.0605 kg × 9.81 × 30 g | **17.805 N** | — | — |
| Nominal shear area | 2 pins × 1.2 mm × 2.0 mm | 4.8 mm² | — | — |
| Nominal latch capacity | 4.8 mm² × 50 MPa | **240.0 N** | — | — |
| Retention safety factor | 240.0 / 17.805 | **13.48** | ≥ 2.0 | PASS |
| Minimum-protrusion shear area | 2 × 0.8 mm × 2.0 mm | 3.2 mm² | — | — |
| Minimum-protrusion capacity | 3.2 mm² × 50 MPa | **160.0 N** | — | — |
| Minimum-protrusion safety factor | 160.0 / 17.805 | **8.99** | ≥ 2.0 | PASS |
| Vibration load (10 g rms) | 0.0605 × 9.81 × 10 | **5.935 N** | — | — |
| Vibration safety factor | 240.0 / 5.935 | **40.44** | ≥ 2.0 | PASS |
| Net actuation force | 0.90 − 0.35 − 0.15 | **0.40 N** | > 0 | PASS |
| Opposing load | 0.35 + 0.15 | 0.50 N | — | — |
| Margin ratio | 0.40 / 0.50 | **0.80** | — | — |

The P3 report quotes 8.98 for the minimum-protrusion factor using an unrounded load ratio; P8 rounds the same ratio to **8.99**. The difference is rounding only and both satisfy the ≥2.0 criterion with large margin. The weakest items remain the solenoid/return-spring/friction margin (0.40 N net, 80 % of the closing load) and the inverted guide-spring residual, not the pawl shear capacity.

## 3. Stored energy and pulse bounds

| Energy store | Value | Limit | Result |
| :--- | ---: | ---: | :---: |
| Cell guide ejection spring | 0.020 J | — | — |
| Marker hinge spring (deploys mast after exit; does not react on the body) | 0.030 J | — | — |
| **Total stored energy per marker** | **0.050 J** | 0.05 J | PASS (at limit) |
| **Electrical pulse energy maximum** | 5.0 V × 0.5 A × 1.0 s = **2.50 J** | 2.5 J | PASS (at limit) |

Stored energy per marker is exactly at the 0.05 J limit, so any added spring or mass preload would breach the ADR-0002 bound; the guide and hinge springs must be verified to tolerance at P9. The pulse electrical energy is a rail-limited bound (not measured solenoid energy), and the pulse duration, current and rail voltage are the P5/P3 limits (1.0 s, 0.5 A, 5 V). The latch stays closed when unpowered by the 0.35 N return spring.

## 4. Inverted orientation and recoil

`RET2_inverted_orientation_and_recoil` (seed 808) computes the cell exit with the worst-case 60.5 g mass over the 25 mm stroke, accounting for gravity and guide friction (μ = 0.20, friction work 0.002968 J, gravity potential 0.014838 J for a 25 mm lift):

| Orientation | Gravity energy | Residual kinetic energy | Exit speed | Exit time | Within 2.0 s | Result |
| :--- | ---: | ---: | ---: | ---: | :---: | :---: |
| `inverted_up` (against gravity) | 0.014838 J | **0.002195 J** | **0.269364 m/s** | **0.185622 s** | Yes | PASS |
| `horizontal` (nominal) | 0.000000 J | 0.017032 J | 0.750371 m/s | 0.066634 s | Yes | PASS |
| `downward_gravity_assist` | 0.014838 J assist | 0.031870 J | 1.026429 m/s | 0.048713 s | Yes | PASS |

All three orientations have positive residual exit energy and exit well within the 2.0 s release-confirmation timeout, so release does not depend on body orientation. The inverted case is the limiting one: residual 0.002195 J and exit speed 0.269364 m/s. The exit is **not a launch** event: a 60.5 g blunt marker cell pushed out at 0.269 m/s carries about 2.2 mJ of kinetic energy, the lowest speed of the three orientations; the horizontal and downward-assist cases are faster but still gentle pushes bounded by the 0.05 J spring-energy limit and 25 mm stroke.

**Recoil:** the guide spring impulse on the cell is √(2 × 0.0605 kg × 0.020 J) = **0.0492 kg·m/s**; the equal and opposite impulse on the 1.982 kg body gives a body recoil speed of **0.0248 m/s**, within the ≤0.05 m/s zero-launch-recoil screen. The hinge spring acts inside the marker after the cell has cleared the cassette and adds no body impulse. "Zero-recoil" is therefore satisfied as no active launch and small body momentum exchange (0.0248 m/s), not literally zero.

## 5. Limitations

All values are **closed-form** results from nominal geometry and material allowables; **nothing was tested** and **no bench evidence exists**. No shock, vibration, inverted-release, actuation-force, friction, temperature, contamination or 100-cycle endurance test was executed; no shock rig, vibration table or release fixture exists. Material shear strength 50 MPa, friction coefficient 0.2, return-spring preload 0.35 N and solenoid force 0.90 N are design assumptions, not supplier measurements. Shock is treated as quasi-static along the cell axis without rotational amplification, repeated shock or wear; the 30 g / 10 g rms levels come from requirements, not measured spectra. At high friction (μ ≈ 0.6) or reduced guide-spring energy the inverted cell could stall, so guide cleanliness, spring preload tolerance and friction budget are retention/release critical items. All P9 physical verification remains **not executed** (OA-04, OA-18, OA-19, RISK-004, RISK-005).
