# PCB / Electronics Design Intent

- **Status:** Design intent only - **NOT RELEASED FOR PRODUCTION**.
- **Claim:** No certification or airworthiness claim.

## Boards

| Board | Function | Key interfaces |
| :--- | :--- | :--- |
| FCC-A/B/C | Flight control, triple dissimilar-monitored | AFDX, ARINC 429, discretes, power |
| ACE-1/2 | Actuator drive and monitor | Servo commands, position feedback |
| PAY-CTRL | Single payload gate controller | CAN-FD, hard-wired safe/arm, release rail |
| IOM | Sensor/actuator I/O and power distribution | 270 V/28 V, sensors, datalinks |
| DISP | Display and crew interface | Video, ARINC 661-style pages |

## Design rules

- Isolated power domains, star grounding, transient suppression on safe/arm lines.
- Hard-wired safe/arm and watchdog paths independent of the data bus.
- Keyed connectors, no single-point payload energy path, guarded test points.
- EDA (KiCad/Altium) and layout are external actions; no netlist, Gerber or BOM release exists.
