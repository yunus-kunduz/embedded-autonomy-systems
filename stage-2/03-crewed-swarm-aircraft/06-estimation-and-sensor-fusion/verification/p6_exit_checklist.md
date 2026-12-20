# P6 Exit Checklist

- **Decision:** P6 host-reference exit ready with open actions.

| # | Criterion | Status |
| :--- | :--- | :--- |
| 1 | Seeded simulation is deterministic | PASS |
| 2 | Kalman position RMSE within 5 m | PASS |
| 3 | Kalman velocity RMSE within 1 m/s | PASS |
| 4 | GNSS spoof handling | OPEN |
| 5 | GNSS dropout exclusion | PASS |
| 6 | Fault-latch hysteresis | PASS (1 trip / 1 reset) |
| 7 | DAA advisory encounters | PASS (3 encounters, min CPA 15.0 m) |
| 8 | Terrain clearance warnings | PASS (2 warnings) |
| 9 | AESA no electronic attack | PASS |
| 10 | Boundary audit | PASS (10/10) |
| 11 | Real sensor data / HIL / flight | OPEN - not executed |
| 12 | Certification basis | OPEN (OA-01) |
