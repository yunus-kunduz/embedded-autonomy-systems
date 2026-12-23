# P10 Safety Case - Industrial Survey AUV

- **Vehicle:** Industrial survey AUV (civil unarmed industrial survey)
- **Design point:** 100 m operating depth, 110 m depth limit, 4 h mission
- **Assurance level:** `HOST_REFERENCE_ASSURANCE_ONLY`
- **Case status:** INCOMPLETE for release - release decision `NOT_AUTHORIZED`
- **External evidence:** `NONE`

## 1. Purpose and scope

This document records what is argued about the safety of the civil unarmed industrial survey AUV, on what evidence, and what remains open. It is a host-reference assurance argument built from deterministic analysis artifacts. It is not a certification package, a class submission or a seaworthiness assessment.

## 2. Claims

| ID | Claim | Argument | Evidence status |
| :--- | :--- | :--- | :--- |
| C-01 | The twelve SAF requirements are identified and each is analysed by at least one FMEA failure mode. | A-01 | host-reference only |
| C-02 | No single failure in the modelled payload release path causes unintended release: the payload fault tree has zero order-1 minimal cut sets. | A-02 | host-reference only |
| C-03 | Every residual risk is banded, and every residual HIGH risk is tracked to an external validation action. | A-03 | host-reference only |
| C-04 | The vehicle remains within its civil unarmed industrial survey scope. | A-04 | host-reference only |
| C-05 | No certification, class approval, seaworthiness or operational release is claimed. | A-04 | host-reference only |
| C-06 | The safety case is incomplete for release: external evidence is NONE and release is not authorized. | A-05 | asserted and supported |

## 3. Argument

- **A-01** (supports C-01): Hazards are enumerated by FMEA over every subsystem and traced to the SAF requirements.
- **A-02** (supports C-02): The payload release hazard is decomposed into a boolean fault tree; exact minimal cut sets show that at least two independent failures are needed.
- **A-03** (supports C-03): Residual ratings are re-scored after mitigation and banded; the HIGH band items are listed in the residual-risk table.
- **A-04** (supports C-04, C-05): Boundary checks scan the generated artifacts for forbidden claim and hazard-scope tokens, and verify the single release path.
- **A-05** (supports C-06): The release checklist keeps every external, blocked and limited item open, so the release decision is NOT_AUTHORIZED.

## 4. Evidence

| ID | Evidence | Artifact | Nature |
| :--- | :--- | :--- | :--- |
| E-01 | FMEA table | data/p10_fmea.csv | host-reference |
| E-02 | FTA summary and cut sets | data/p10_fta_summary.csv | host-reference |
| E-03 | STRIDE threat model | data/p10_threat_model.csv | host-reference |
| E-04 | Compliance roadmap | data/p10_compliance_roadmap.csv | host-reference |
| E-05 | Release checklist | data/p10_release_checklist.csv | host-reference |
| E-06 | Boundary checks | data/p10_results.json | host-reference |
| E-07 | External test, trial, certification and penetration evidence | NONE | external |

- FMEA: 29 failure modes, 4 residual HIGH, 0 residual CRITICAL.
- FTA: 2 top events, 17 minimal cut sets, 0 order-1 cut sets.
- STRIDE: 18 threats, 7 residual HIGH, 0 residual CRITICAL.
- Compliance roadmap: 21 items, all NOT_EXECUTED.
- Release checklist: 17 items, 13 blocking.
- External evidence: NONE.

## 5. Residual risks

### 5.1 FMEA residual HIGH

| ID | Subsystem | Failure mode | Residual RPN | Requirement |
| :--- | :--- | :--- | :--- | :--- |
| FMEA-01 | 03-pressure-sealing | Hull leak: sea water ingress into a dry compartment through a shell weld, frame crack or fitting | 120 | SAF-002 |
| FMEA-03 | 03-pressure-sealing | Penetrator seal: cable or connector penetrator leaks or pulls out under pressure | 108 | SAF-002 |
| FMEA-07 | 05-power | Thermal runaway: one cell runs away and propagates into the pack | 120 | SAF-003 |
| FMEA-23 | 12-safety-verification | Ascent actuator failure: emergency ascent actuator or valve does not operate | 108 | SAF-005 |

### 5.2 STRIDE residual HIGH

| ID | STRIDE | Threat | Requirement |
| :--- | :--- | :--- | :--- |
| STR-01 | Spoofing | Spoofed acoustic command injected as an operator or authority message | SAF-009 |
| STR-02 | Tampering | Replay of a recorded acoustic message | SAF-009 |
| STR-03 | Tampering | Tampered firmware image flashed to the real-time controller or safety MCU | SAF-006 |
| STR-04 | Information disclosure | Key extraction from the vehicle | SAF-006 |
| STR-07 | Elevation of privilege | Debug interface abuse (SWD, UART, JTAG) | SAF-006 |
| STR-10 | Spoofing | Sensor spoofing of pressure, DVL, IMU or magnetometer | SAF-010 |
| STR-16 | Elevation of privilege | Physical access to the vehicle (open hull, swap boards) | SAF-011 |

Every residual HIGH item is accepted only as an open item: it needs an external test, penetration test or crypto validation before the band can be lowered.

## 6. External gaps

- Compliance roadmap: 21 items, 21 NOT_EXECUTED, 0 certification claims.
  - CMP-01 [P1] ABS Rules for Underwater Vehicles (Section 19/20): NOT_EXECUTED, evidence NONE.
  - CMP-02 [P2] ISO 20682:2026: NOT_EXECUTED, evidence NONE.
  - CMP-03 [P2] ISO 25451:2026: NOT_EXECUTED, evidence NONE.
  - CMP-04 [P1] IEC 61508: NOT_EXECUTED, evidence NONE.
  - CMP-05 [P1] IEC 62443: NOT_EXECUTED, evidence NONE.
  - CMP-06 [P1] IEC 62619: NOT_EXECUTED, evidence NONE.
  - CMP-07 [P2] IEC 62133-2: NOT_EXECUTED, evidence NONE.
  - CMP-08 [P1] UN 38.3: NOT_EXECUTED, evidence NONE.
  - CMP-09 [P1] IEC 60068 series: NOT_EXECUTED, evidence NONE.
  - CMP-10 [P1] IEC 61000-4-2/3/4/5/6: NOT_EXECUTED, evidence NONE.
  - CMP-11 [P1] IEC 60529: NOT_EXECUTED, evidence NONE.
  - CMP-12 [P3] IPC-6012 / IPC-A-610: NOT_EXECUTED, evidence NONE.
  - CMP-13 [P2] ISO 9001: NOT_EXECUTED, evidence NONE.
  - CMP-14 [P2] COLREG 1972: NOT_EXECUTED, evidence NONE.
  - CMP-15 [P1] Limanlar Yonetmeligi (Turkiye): NOT_EXECUTED, evidence NONE.
  - CMP-16 [P2] ISO 12100: NOT_EXECUTED, evidence NONE.
  - CMP-17 [P2] ISO 13849-1: NOT_EXECUTED, evidence NONE.
  - CMP-18 [P3] IEC 60812: NOT_EXECUTED, evidence NONE.
  - CMP-19 [P3] IEC 61025: NOT_EXECUTED, evidence NONE.
  - CMP-20 [P2] IEC 60533 / IEC 60945: NOT_EXECUTED, evidence NONE.
  - CMP-21 [P3] ISO 31000 / ISO 10007: NOT_EXECUTED, evidence NONE.
- Release blocking items (13): RC-04, RC-06, RC-07, RC-08, RC-09, RC-10, RC-11, RC-12, RC-13, RC-14, RC-15, RC-16, RC-17.
- External evidence is NONE: no pressure test, battery abuse test, EMC test, pool or sea trial, HIL test, penetration test, class approval or permit exists.

## 7. Limitations

- Host-reference assurance only: the analysis was executed on a workstation, not on vehicle hardware.
- FMEA severity, occurrence and detection ratings are engineering judgement without field data.
- FTA basic-event rates are preliminary assumptions, not reliability data; only the cut-set structure is exact under the stated boolean model.
- Threat bands are engineering judgement; no penetration test was performed.
- No pressure-chamber, leak, thermal, EMC, vibration or environmental test exists.
- No hardware-in-the-loop, pool or sea trial exists; emergency ascent is not demonstrated.
- No certification, class approval or seaworthiness assessment exists.
- The single payload path claim is architectural and needs a hardware end-to-end test.

## 8. Conclusion

The safety case supports the host-reference claims C-01 to C-05 at analysis level only. Claim C-06 is supported: the case is incomplete for release because external evidence is NONE and blocking checklist items remain open. Release is not authorized.

No certification, class approval or seaworthiness claim is made; release is not authorized.
