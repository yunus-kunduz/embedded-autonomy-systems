# P10 Safety and Security Case (reference)

- **Claim status:** `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`.

## Goal structure (GSN-style)

```text
G1 The aircraft is acceptably safe for the defined civil operation.
  G2 The single payload release gate is fail-closed and crew-authorised.
  G3 Loss of control, energy and environmental hazards are controlled.
  G4 Security threats are mitigated or escalated.
  G5 Residual risks are visible and not closed by assertion.
```

## Evidence

| Goal | Evidence | Status |
| :--- | :--- | :--- |
| G2 | FMEA 23/23 SAF, FTA unintended release, SM-PG-001 8/13/3 + 11 interlocks, P9 92/92 coverage | HOST_REFERENCE |
| G3 | P3 structures, P4 propulsion/thermal, P6 navigation, P7 FBW, all with open actions | HOST_REFERENCE |
| G4 | 18 STRIDE threats, 5 residual HIGH, all requiring external validation | REFERENCE |
| G5 | 9 escalations, none closed | OPEN |

## Residual risk

- FMEA residual HIGH/CRITICAL: 4.
- STRIDE residual HIGH: 5 (TH-01, TH-05, TH-10, TH-11, TH-18).
- Residual risks are escalated to the programme and require external validation and formal acceptance; they are not closed by this document.

## Honesty

This is a reference safety and security case built from host-reference analyses. It is not a certification basis or an accepted safety case.
