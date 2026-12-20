# Crew Takeover Report

- **Requirement:** crew takeover within 0.30 s (P1 SYS-GNC-002 / SAF-009).
- **Result:** 3/4 pass; max total 0.33 s; failing: ['TO-03'].

| ID | Scenario | Sensing s | Compute s | Surface rate s | Total s | Requirement s | Margin s | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TO-01 | autonomy to manual | 0.05 | 0.05 | 0.1 | 0.2 | 0.3 | 0.1 | PASS |
| TO-02 | normal to direct law | 0.02 | 0.03 | 0.12 | 0.17 | 0.3 | 0.13 | PASS |
| TO-03 | autopilot to manual | 0.08 | 0.1 | 0.15 | 0.33 | 0.3 | -0.03 | FAIL_OPEN_ACTION |
| TO-04 | emergency descent | 0.04 | 0.05 | 0.18 | 0.27 | 0.3 | 0.03 | PASS |

## Finding

A failing budget is an open action (OA-13): reduce compute or surface-rate latency, or revise the requirement with justification. It is not waived.

## Limitations

The budget is an analytical estimate; no pilot-in-the-loop, simulator, HIL or flight measurement exists.
