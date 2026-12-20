# Autopilot Modes Report

- **Modes:** 9; transitions: 16 rows (12 allowed / 4 denied).
- **Full matrix:** 81 cells, 12 allowed / 69 denied.
- **Crew engagement required in every mode:** True.

| Mode | Altitude hold | Heading hold | Speed hold | Requires crew | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| OFF | False | False | False | True | DEFINED_NOT_EXECUTED |
| PITCH_HOLD | False | False | False | True | DEFINED_NOT_EXECUTED |
| ALT_HOLD | True | False | False | True | DEFINED_NOT_EXECUTED |
| HEADING_HOLD | False | True | False | True | DEFINED_NOT_EXECUTED |
| SPEED_HOLD | False | False | True | True | DEFINED_NOT_EXECUTED |
| APPROACH | True | True | True | True | DEFINED_NOT_EXECUTED |
| GO_AROUND | False | True | True | True | DEFINED_NOT_EXECUTED |
| RTB | True | True | True | True | DEFINED_NOT_EXECUTED |
| HOLD | True | True | False | True | DEFINED_NOT_EXECUTED |

## Transition rows

| ID | From | To | Status |
| :--- | :--- | :--- | :--- |
| MT-01 | OFF | PITCH_HOLD | ALLOWED |
| MT-02 | PITCH_HOLD | ALT_HOLD | ALLOWED |
| MT-03 | ALT_HOLD | HEADING_HOLD | ALLOWED |
| MT-04 | HEADING_HOLD | SPEED_HOLD | ALLOWED |
| MT-05 | ALT_HOLD | APPROACH | ALLOWED |
| MT-06 | APPROACH | GO_AROUND | ALLOWED |
| MT-07 | GO_AROUND | HOLD | ALLOWED |
| MT-08 | HOLD | RTB | ALLOWED |
| MT-09 | RTB | ALT_HOLD | ALLOWED |
| MT-10 | PITCH_HOLD | OFF | ALLOWED |
| MT-11 | APPROACH | ALT_HOLD | ALLOWED |
| MT-12 | HOLD | APPROACH | ALLOWED |
| MT-13 | OFF | APPROACH | DENIED |
| MT-14 | ALT_HOLD | GO_AROUND | DENIED |
| MT-15 | SPEED_HOLD | RTB | DENIED |
| MT-16 | GO_AROUND | OFF | DENIED |

## Limitations

Mode logic is a reference table; it has not executed in a simulator or on target. No autopilot certification is claimed.
