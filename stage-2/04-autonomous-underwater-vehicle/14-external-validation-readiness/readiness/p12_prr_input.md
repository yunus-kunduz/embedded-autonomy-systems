# P12 - Preliminary Readiness Review Input

## Recommendation

`PRR_NOT_READY_EXTERNAL_EXECUTION_REQUIRED`

The vehicle is not ready for external execution. Every campaign is planned and none has been executed; external evidence is `NONE`. No certification, class approval, seaworthiness or operational release is claimed, and release is not authorized.

## Campaign summary

- Campaigns planned: 21; executed: 0.
- By category: AUTHORITY_CONTACT 1, BATTERY_ABUSE 2, CRYPTO_VALIDATION 1, EMC 2, HIL 2, HUMAN_FACTORS 1, HYDROSTATIC_PRESSURE 2, INSURANCE_SURVEY 1, LAUNCH_RECOVERY 1, LEAK 1, POOL 2, SEA_TRIAL 2, SUPPLIER_AUDIT 1, VIBRATION 2.

## Readiness gates

| Gate | Name | Campaigns required | Executed | Actions required | Closed | Status |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| GATE-01 | Hull pressure and leak integrity | 3 | 0 | 2 | 0 | BLOCKED_EXTERNAL |
| GATE-02 | Pool and shallow-water operation | 2 | 0 | 1 | 0 | BLOCKED_EXTERNAL |
| GATE-03 | Sea trial, launch and recovery | 3 | 0 | 1 | 0 | BLOCKED_EXTERNAL |
| GATE-04 | EMC | 2 | 0 | 1 | 0 | BLOCKED_EXTERNAL |
| GATE-05 | Battery safety and thermal propagation | 2 | 0 | 1 | 0 | BLOCKED_EXTERNAL |
| GATE-06 | Vibration and shock | 2 | 0 | 1 | 0 | BLOCKED_EXTERNAL |
| GATE-07 | HIL and payload gate end-to-end | 2 | 0 | 2 | 0 | BLOCKED_EXTERNAL |
| GATE-08 | Security validation | 1 | 0 | 5 | 0 | BLOCKED_EXTERNAL |
| GATE-09 | Supplier, compliance and quality | 1 | 0 | 22 | 0 | BLOCKED_EXTERNAL |
| GATE-10 | Regulatory, insurance, legal and independent review | 3 | 0 | 8 | 0 | BLOCKED_EXTERNAL |

## Top residual risks

### Security threats in the residual HIGH band

| Threat | Title | Residual | Required campaign |
| :--- | :--- | :--- | :--- |
| STR-01 | Spoofed acoustic command injected as an operator or authority message | HIGH | CAM-17 |
| STR-02 | Replay of a recorded acoustic message | HIGH | CAM-17 |
| STR-03 | Tampered firmware image flashed to the real-time controller or safety MCU | HIGH | CAM-16;CAM-17 |
| STR-04 | Key extraction from the vehicle | HIGH | CAM-17 |
| STR-07 | Debug interface abuse (SWD, UART, JTAG) | HIGH | CAM-16;CAM-17 |
| STR-10 | Sensor spoofing of pressure, DVL, IMU or magnetometer | HIGH | CAM-04;CAM-16 |
| STR-16 | Physical access to the vehicle (open hull, swap boards) | HIGH | CAM-18 |

### FMEA failure modes in the residual HIGH band

| Mode | Failure mode | Residual RPN | Requirement |
| :--- | :--- | ---: | :--- |
| FMEA-01 | Hull leak: sea water ingress into a dry compartment through a shell weld, frame crack or fitting | 120 | SAF-002 |
| FMEA-03 | Penetrator seal: cable or connector penetrator leaks or pulls out under pressure | 108 | SAF-002 |
| FMEA-07 | Thermal runaway: one cell runs away and propagates into the pack | 120 | SAF-003 |
| FMEA-23 | Ascent actuator failure: emergency ascent actuator or valve does not operate | 108 | SAF-005 |

## Decision

- PRR outcome: not ready; external execution is required.
- Release authority: local gate only; release is not authorized.
- Next step: execute the campaign plan in gate order and replace this document with evidence-backed results.
