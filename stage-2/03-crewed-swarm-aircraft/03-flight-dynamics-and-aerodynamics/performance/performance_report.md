# P3 Aerodynamics and Performance Report

- **Status:** Host-reference analysis only; no wind tunnel, CFD or flight test.
- **Claim status:** No certification or airworthiness claim.

## Summary

| Metric | Value |
| :--- | :--- |
| Wing loading | 333.33 kg/m2 |
| Aspect ratio | 2.337 |
| Stall speed (clean) | 57.75 m/s |
| Take-off distance | 588.6 m (target 1500.0 m) |
| Landing distance | 423.1 m (target 1500.0 m) |
| Service ceiling | 14036.0 m (46049.0 ft) |
| Ceiling target met | False |
| Dry max sustained Mach at dash altitude | 0.92 |
| Supercruise target | M1.4 achieved=False |
| Supercruise thrust deficit | 70783.6 N |

## Mach sweep at cruise altitude

| Mach | CL | CD | L/D | Drag N | Thrust N | Excess N | Sustained |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0.3 | 2.7667 | 1.24885 | 2.22 | 115090.2 | 40486.8 | -74603.3 | False |
| 0.5 | 0.996 | 0.181 | 5.5 | 46334.4 | 41649.1 | -4685.2 | False |
| 0.7 | 0.5082 | 0.06339 | 8.02 | 31804.9 | 42811.4 | 11006.5 | True |
| 0.85 | 0.3446 | 0.04486 | 7.68 | 33184.6 | 43683.2 | 10498.6 | True |
| 0.92 | 0.2942 | 0.04351 | 6.76 | 37707.6 | 44090.0 | 6382.4 | True |
| 1.0 | 0.249 | 0.04394 | 5.67 | 44990.4 | 44554.9 | -435.5 | False |
| 1.2 | 0.1729 | 0.05479 | 3.16 | 80791.8 | 45717.2 | -35074.6 | False |
| 1.4 | 0.127 | 0.06659 | 1.91 | 133637.6 | 45717.2 | -87920.4 | False |

## Findings

- Take-off within the 1,500 m target: **True**.
- Landing within the 1,500 m target: **True**.
- 55,000 ft ceiling target met: **False** (computed service ceiling 46049.0 ft).
- Mach 1.4 dry supercruise achieved: **False** (maximum sustained M0.92, deficit 70783.6 N).

The supercruise and ceiling shortfalls are open actions (OA-06, OA-07): the reference thrust, wing area or drag must change, or the targets must be revised. No afterburner is used in the civil baseline.

## Limitations

Lift and drag are coarse analytical estimates with an assumed Oswald efficiency and wave-drag increment. They are not CFD, wind-tunnel or flight data. Engine thrust is a lapse model, not a cycle deck (P4).
