# P3 Structural Analysis Report

- **Status:** Closed-form preliminary analysis only; **no FEA solver** was used.
- **Claim status:** No certification or airworthiness claim.

## Method

Limit loads are derived from the load cases, multiplied by the 1.5 ultimate factor, and converted to stress with preliminary section properties. Margins are computed against material allowables; a negative margin is an open design action.

## Summary

- Cases: **8**, passed: **6**, failed: **2** (LC-05, LC-06).
- Minimum ultimate safety factor: **1.04** (required 1.5).

## Load cases and margins

| Case | Description | Stress ult MPa | Allowable MPa | SF | Margin | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| LC-01 | Symmetric pull-up, limit 9 g at MTOW, wing root bending | 290.43 | 500.0 | 1.72 | 0.15 | PASS |
| LC-02 | Cruise load 3.5 g with full fuel and payload | 112.95 | 500.0 | 4.43 | 1.95 | PASS |
| LC-03 | Gust encounter 4.0 g at design cruise speed | 129.08 | 500.0 | 3.87 | 1.58 | PASS |
| LC-04 | Hard landing 3.0 m/s sink rate, main gear bracket | 459.55 | 830.0 | 1.81 | 0.2 | PASS |
| LC-05 | Payload rail under 9 g with 5,000 kg payload, 8 cells | 344.77 | 480.0 | 1.39 | -0.07 | FAIL_OPEN_ACTION |
| LC-06 | Payload bay downward hard landing 6 g, 4 rails | 459.69 | 480.0 | 1.04 | -0.3 | FAIL_OPEN_ACTION |
| LC-07 | Cabin pressurisation 55 kPa, fuselage skin hoop stress | 34.38 | 480.0 | 13.96 | 8.31 | PASS |
| LC-08 | Engine mount under 95 kN thrust | 71.25 | 830.0 | 11.65 | 6.77 | PASS |

## Open actions

- Payload rail margins are negative under the 9 g and bay hard-landing cases (OA-08): increase rail section or reduce payload per cell, then re-run.
- Wing margins are preliminary and depend on unvalidated section properties; FEA and coupon data are required (OA-02).

## Limitations

No FEA, fatigue spectrum, flutter analysis, buckling analysis, coupon test or full-scale static test was executed. Material allowables are generic. The results are not certification evidence.
