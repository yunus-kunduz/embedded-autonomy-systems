# P6 Navigation and Fusion Verification Report

Industrial survey AUV, 2-D horizontal navigation with a depth channel.
Fused sensors: 200 Hz IMU, 5 Hz DVL body velocity, 10 Hz pressure/depth, 2 Hz AHRS compass heading and 1 Hz surface GNSS at the start only.
Generated deterministically by `analysis/run_p6_analysis.py` from `data/p6_parameters.json` (seed 20261223, duration 300.0 s, filter dt 0.02 s).

## Scenario

- Travelled distance: 453.526264 m
- Sensor counts: {'imu_samples': 60000, 'imu_expected': 60000, 'dvl_available_samples': 1200, 'dvl_accepted': 1197, 'dvl_rejected': 3, 'depth_accepted': 2998, 'depth_rejected': 2, 'compass_accepted': 600, 'compass_rejected': 0, 'gnss_accepted': 10, 'gnss_rejected': 0}
- DVL dropout: 120.0 s to 180.0 s (60.0 s)

## ESKF vs dead reckoning

| Metric | ESKF | Dead reckoning |
| :--- | ---: | ---: |
| Final position error (3-D) [m] | 2.125448 | 136.721058 |
| Final position error (horizontal) [m] | 2.125447 | 131.45664 |
| RMSE (3-D) [m] | 1.889141 | 75.778908 |
| RMSE (horizontal) [m] | 1.889116 | 71.583688 |

Navigation error as a fraction of travelled distance: **0.468649%** (3-D final), 0.468649% horizontal, and 0.395188% at the start of the DVL dropout (target < 0.5% while DVL is available).

## DVL dropout behaviour

| Quantity | Start | End |
| :--- | ---: | ---: |
| Position error [m] | 0.714252 | 6.361706 |
| Position std [m] | 0.462927 | 4.921247 |
| Covariance trace (position) | 0.21437 | 24.218833 |

Error growth 5.647454 m at an average 0.09572 m/s; covariance trace growth 24.004463. Mission-manager decision: **WARN: request depth-hold/DVL reacquisition or abort the survey leg** (warning threshold 2.0 m, max std 4.921247 m, warning at 160.0 s).

## NIS consistency and gating

| Sensor | DOF | Accepted | Rejected | Mean NIS | Mean NIS/DOF |
| :--- | ---: | ---: | ---: | ---: | ---: |
| dvl | 3 | 1197 | 3 | 3.009605 | 1.003202 |
| depth | 1 | 2998 | 2 | 0.973347 | 0.973347 |
| compass | 1 | 600 | 0 | 0.944684 | 0.944684 |
| gnss | 3 | 10 | 0 | 2.940793 | 0.980264 |

Injected DVL outlier at 210.0 s (3.0 m/s): NIS 80509.632035, rejected=True.

Predicted (pre-update) vs corrected (post-update) mean error:

| Sensor | Predicted | Corrected |
| :--- | ---: | ---: |
| dvl | 0.007201 | 0.00675 |
| depth | 0.008125 | 0.007986 |
| compass | 0.002975 | 0.002907 |
| gnss | 0.454878 | 0.495201 |

## Checks

11/11 checks pass.

| ID | Check | Result | Detail |
| :--- | :--- | :--- | :--- |
| NAV-TGT-01 | Navigation error below 0.5% of travelled distance with DVL available | PASS | final 2.125448 m over 453.5 m = 0.469%; at dropout start = 0.395% |
| NAV-CMP-02 | ESKF beats dead reckoning | PASS | ESKF RMSE 1.889141 m / final 2.125448 m vs DR RMSE 75.778908 m / final 136.721058 m |
| NAV-NIS-03 | DVL, depth and compass NIS are statistically consistent | PASS | DVL mean NIS/dof 1.003202, depth 0.973347, compass 0.944684 |
| NAV-GATE-04 | Innovation gate rejects the injected DVL outlier | PASS | outlier NIS 80509.632035 vs gate 16.266 at 210.0 s |
| NAV-COV-05 | Covariance remains symmetric with positive diagonal | PASS | minimum final covariance diagonal 4.954e-09 |
| NAV-DRP-06 | Uncertainty grows during the DVL dropout | PASS | std 0.462927 -> 4.921247 m, trace 0.21437 -> 24.218833 |
| NAV-DRP-07 | Mission-manager warning decision follows the uncertainty policy | PASS | max std 4.921247 m vs threshold 2.0 m -> warning=True at 160.0 s |
| NAV-BIA-08 | IMU biases converge towards the true values | PASS | gyro bias estimate 0.00226 rad/s vs true 0.002 rad/s; accel bias estimate [0.058563, -0.037641, 0.021182] vs true [0.05, -0.03, 0.02] m/s^2 |
| NAV-SEN-09 | Sensor sample counts match the configured rates | PASS | IMU 60000 samples, DVL 1200 available, depth 3000 events, GNSS 10 accepted |
| NAV-PRP-11 | Sparse covariance propagation matches the dense F P F^T + Q form | PASS | max absolute difference 2.711e-20 |
| NAV-DET-10 | Repeated runs are bit-identical (seeded, no wall-clock input) | PASS | sha256(metrics) 65f22923a1be4b9e vs 65f22923a1be4b9e |

## Limitations

- During the DVL dropout the error grows from 0.714 m to 6.362 m (1.40% of the total travelled distance), above the 0.5% target; the target applies while DVL is available and the filter recovers after DVL returns.

- Reference simulation only: no hardware, tank, sea-trial or certification claim.
- Yaw-only attitude is modelled because the 2-D scenario does not excite roll/pitch.

## Reproduction

```bash
python3 analysis/run_p6_analysis.py
```
