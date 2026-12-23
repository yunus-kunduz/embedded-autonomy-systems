# P7 Guidance and Control Verification Report

Industrial survey AUV: depth cascade, heading autopilot, thruster allocation.
Generated deterministically by `analysis/run_p7_analysis.py` from `data/p7_parameters.json`.

## Depth cascade (10 m -> 20 m step)

| Metric | Nominal | 0.5 m/s current |
| :--- | ---: | ---: |
| Rise time (10-90%) [s] | 11.46 | 11.46 |
| Overshoot [%] | 1.728349 | 2.262268 |
| Settling time [s] | 17.28 | 27.72 |
| Settling time to acceptance band [s] | 35.06 | 33.44 |
| Steady-state error [m] | -0.0012 | -0.00327 |
| Peak depth [m] | 20.172835 | 20.226227 |

Acceptance: +/-0.1 m steady-state. Current case: 0.5 m/s vertical current from t = 20 s: max deviation 0.52173 m, re-settled into +/-0.2 m after 12.72 s, final error -0.00327 m.

## Heading autopilot (30 deg step)

| Metric | Nominal | Current disturbance |
| :--- | ---: | ---: |
| Rise time (10-90%) [s] | 1.24 | 1.24 |
| Overshoot [%] | 2.048395 | 30.899612 |
| Settling time [s] | 3.06 | 31.87 |
| Settling time to acceptance band [s] | 1.6 | 22.37 |
| Steady-state error [deg] | 0.006604 | 0.359643 |
| Peak heading [deg] | 30.614519 | 39.269884 |

Acceptance: +/-2.0 deg steady-state. Current case: 6.0 N m yaw disturbance from t = 10 s: max deviation 9.269884 deg, re-settled into +/-0.6 deg after 23.87 s, final error 0.359643 deg.

## Thruster allocation

- Matrix B is 4x8 (surge, sway, yaw, heave rows; 8 thrusters) with rank **4**.
- Pseudo-inverse residuals: |B B+ B - B| = 1.11e-16, |B+ B B+ - B+| = 1.11e-16, |B B+ - I| = 2.22e-16.
- Nominal command [120.0, 40.0, 20.0, 60.0] -> thrusts [71.496352, -13.356461, -41.640733, 43.212081, 15.0, 15.0, 15.0, 15.0] N, max 71.496352 N, saturated=False.
- Over-demand [400.0, 150.0, 80.0, 200.0] -> max 252.397837 N, saturated=True, clamped wrench [398.304473, 148.304473, 79.237013, 200.0].

## One-thruster failure

| Failed | Rank | Heave controllable | Yaw controllable | Max thrust [N] |
| :--- | ---: | :--- | :--- | ---: |
| H2 | 4 | True | True | 58.139887 |
| V5 | 4 | True | True | 71.496306 |

Degraded allocations (failed thruster commanded to zero):

- H2: [58.139887, 0.0, -54.997141, 56.568488, 14.999996, 14.999996, 14.999996, 14.999996] N, achieved wrench [119.999921, 39.999998, 19.999998, 59.999985] for demand [120.0, 40.0, 20.0, 60.0].
- V5: [71.496306, -13.356466, -41.640715, 43.212056, 0.0, 19.999993, 19.999993, 19.999993] N, achieved wrench [119.99994, 39.999969, 19.999977, 59.99998] for demand [120.0, 40.0, 20.0, 60.0].

## Checks

14/14 checks pass.

| ID | Check | Result | Detail |
| :--- | :--- | :--- | :--- |
| GNC-DEP-01 | Depth step steady-state error within acceptance | PASS | steady-state error -0.0012 m (acceptance +/-0.1 m) |
| GNC-DEP-02 | Depth step overshoot acceptable | PASS | overshoot 1.728349% (limit 5%) |
| GNC-DEP-03 | Depth step settling time acceptable | PASS | settling 17.28 s in +/-0.2 m band (rise 11.46 s) |
| GNC-HEA-01 | Heading step steady-state error within acceptance | PASS | steady-state error 0.006604 deg (acceptance +/-2.0 deg) |
| GNC-HEA-02 | Heading step overshoot acceptable | PASS | overshoot 2.048395% (limit 10%) |
| GNC-HEA-03 | Heading step settling time acceptable | PASS | settling 3.06 s in +/-0.6 deg band (rise 1.24 s) |
| GNC-ALL-01 | Allocation matrix has full rank 4 | PASS | rank 4 of 4 (8 thrusters) |
| GNC-ALL-02 | Pseudo-inverse satisfies the Moore-Penrose identities | PASS | |B B+ B - B| 1.11e-16, |B+ B B+ - B+| 1.11e-16, |B B+ - I| 2.22e-16 |
| GNC-ALL-03 | Nominal allocation stays within thruster saturation limits | PASS | max thruster 71.496352 N (limit 250.0 N) |
| GNC-ALL-04 | Over-demand command is correctly flagged as saturated | PASS | max thruster 252.397837 N (limit 250.0 N) |
| GNC-FAI-01 | Depth and heading remain controllable after one-thruster failure | PASS | H2: rank 4, heave=True, yaw=True; V5: rank 4, heave=True, yaw=True |
| GNC-CUR-01 | Depth rejects a 0.5 m/s current disturbance | PASS | steady-state error -0.00327 m under 0.5 m/s current |
| GNC-CUR-02 | Heading rejects a current-induced yaw disturbance | PASS | steady-state error 0.359643 deg under 6.0 N m disturbance |
| GNC-DET-03 | Repeated runs are bit-identical (no wall-clock input) | PASS | sha256(metrics) 9a0d87e8b7bf0be1 vs 9a0d87e8b7bf0be1 |

## Limitations

- Simplified 1-DOF heave and yaw plants; no full 6-DOF coupling, hydrodynamic coefficients from a database, or sea-trial validation.
- Reference simulation only: no hardware-in-the-loop, tank or certification claim.

## Reproduction

```bash
python3 analysis/run_p7_analysis.py
```
