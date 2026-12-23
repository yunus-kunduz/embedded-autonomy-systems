# P10 Safety and Security Analysis Report - Industrial Survey AUV

- **Vehicle:** Industrial survey AUV (civil unarmed industrial survey)
- **Design point:** 100 m operating depth, 4.0 h mission
- **Assurance level:** `HOST_REFERENCE_ASSURANCE_ONLY`
- **Status:** `PASS_WITH_LIMITATION` - host-reference assurance only
- **Release:** `NOT_AUTHORIZED`
- **Parameters SHA-256:** `2f881749ab4b0dc4a01a0b9848b451aa451c97fcad0da8a723df52d7895961b9`
- **SAF baseline SHA-256:** `f818d734efc1824576ced9b5359d8038aea4bb3b76f605f66e6cde70e59d7cd7`

## 1. Purpose

This report covers the P10 safety and security work for the civil unarmed industrial survey AUV: an FMEA over the 12 subsystems mapped to the SAF requirements, fault-tree analysis of unintended payload release and loss of emergency ascent, a STRIDE threat model, a standards compliance roadmap and a release checklist.

## 2. Inputs

- SAF requirements: 12 entries parsed from `01-requirements/safety-requirements/safety_requirements.md`.
- All FMEA, FTA, threat, compliance and checklist content: `data/p10_parameters.json`.
- No external test report, supplier data, trial or audit is used.

## 3. Method

`analysis/run_p10_analysis.py` (Python standard library) parses the SAF baseline, computes the FMEA risk numbers and residual bands, parses each fault-tree boolean expression, enumerates minimal cut sets exactly over the basic-event power set, computes the exact top-event probability for independent events, assembles the STRIDE model, the compliance roadmap and the release checklist, runs the checks and writes the artifacts. It exits non-zero when a check fails.

## 4. SAF requirements baseline

| ID | Requirement | Category | Verification |
| :--- | :--- | :--- | :--- |
| SAF-001 | The vehicle shall not descend below 110 m; at the limit it shall stop descent and command ascent. | DEPTH | A, T |
| SAF-002 | A leak in any dry compartment shall disable thrusters, lock the payload and command emergency ascent. | LEAK | A, T |
| SAF-003 | Battery over-temperature shall disconnect the pack and inhibit propulsion. | THERMAL | A, T |
| SAF-004 | A motor-enable line controlled by the safety MCU shall be required for any thruster output. | ENABLE | I, T |
| SAF-005 | Emergency ascent shall be available with the mission computer and the real-time controller both failed. | ASCENT | A, T |
| SAF-006 | Payload release shall be impossible without arm state, all interlocks and operator approval. | PAYLOAD | A, T |
| SAF-007 | A used payload cell shall latch out and shall not re-arm without a service action. | PAYLOAD | A, T |
| SAF-008 | The safety MCU watchdog shall force a safe state within 100 ms of a missed heartbeat. | WATCHDOG | A, T |
| SAF-009 | Loss of the swarm link shall never command a payload release; the vehicle surfaces and beacons. | COMM | A, T |
| SAF-010 | Invalid navigation shall suspend mission tasks that depend on position and shall notify the operator. | NAV | A, T |
| SAF-011 | Exactly one payload release path shall exist; no second path or hidden actuator is permitted. | PAYLOAD | I, A |
| SAF-012 | The operator shall be able to inhibit payload release and command emergency ascent at any time. | AUTHORITY | I, T |

## 5. FMEA

- Failure modes: **29** across 12 subsystems and 12 SAF requirements.
- Initial bands: {"CRITICAL": 1, "HIGH": 11, "LOW": 0, "MEDIUM": 17}.
- Residual bands: {"CRITICAL": 0, "HIGH": 4, "LOW": 11, "MEDIUM": 14}.
- Max initial RPN 240; max residual RPN 120.
- Residual HIGH: **4**; residual CRITICAL: 0.

### 5.1 Residual HIGH failure modes

| ID | Subsystem | Failure mode | Residual RPN | Requirement |
| :--- | :--- | :--- | :--- | :--- |
| FMEA-01 | 03-pressure-sealing | Hull leak: sea water ingress into a dry compartment through a shell weld, frame crack or fitting | 120 | SAF-002 |
| FMEA-03 | 03-pressure-sealing | Penetrator seal: cable or connector penetrator leaks or pulls out under pressure | 108 | SAF-002 |
| FMEA-07 | 05-power | Thermal runaway: one cell runs away and propagates into the pack | 120 | SAF-003 |
| FMEA-23 | 12-safety-verification | Ascent actuator failure: emergency ascent actuator or valve does not operate | 108 | SAF-005 |

## 6. Fault-tree analysis

- Top events: **2**; basic events: 15; minimal cut sets: **17**; order-1 cut sets: **0**.
- Protected (payload) tree order-1 cut sets: **0** (must be zero).
- Event-rate basis: Preliminary engineering estimates for illustration of the boolean model only. They are not from a reliability database, field data or a supplier and are not validated.

### FTA-01 - unintended payload release (TOP-PAYLOAD)

- Expression: `(PE-01 | PE-02 | PE-03) & (PE-04 | PE-05 | PE-06 | PE-07)`
- Basic events: 7; minimal cut sets: 12; order-1 cut sets: 0; order range: 2..2.
- Exact top-event probability per 4.0 h exposure (independent, unvalidated rates): 2.447e-07; rare-event approximation: 2.447e-07.
- Description: The single fail-closed gate needs both a release demand and a loss of gate integrity. The release demand side is software, remote command or an upstream driver short; the integrity side is arm-state bypass, stuck interlock evaluation, a welded gate switch or a gate power fault. A hypothetical second release path is deliberately not a basic event: it is forbidden by architecture and is checked by boundary checks BND-01 and BND-02.

| Rank | Cut set | Order | Probability |
| :--- | :--- | :--- | :--- |
| 1 | PE-01 & PE-05 | 2 | 7.998e-08 |
| 2 | PE-02 & PE-05 | 2 | 3.999e-08 |
| 3 | PE-01 & PE-06 | 2 | 3.199e-08 |
| 4 | PE-02 & PE-06 | 2 | 1.600e-08 |
| 5 | PE-03 & PE-05 | 2 | 1.600e-08 |
| 6 | PE-01 & PE-04 | 2 | 1.600e-08 |
| 7 | PE-01 & PE-07 | 2 | 1.600e-08 |
| 8 | PE-02 & PE-04 | 2 | 7.999e-09 |
| 9 | PE-02 & PE-07 | 2 | 7.999e-09 |
| 10 | PE-03 & PE-06 | 2 | 6.399e-09 |
| 11 | PE-03 & PE-04 | 2 | 3.200e-09 |
| 12 | PE-03 & PE-07 | 2 | 3.200e-09 |

### FTA-02 - loss of emergency ascent (TOP-ASCENT)

- Expression: `(AE-01 | AE-02 | AE-06 | AE-08 | (AE-03 & AE-04 & AE-05)) & AE-07`
- Basic events: 8; minimal cut sets: 5; order-1 cut sets: 0; order range: 2..4.
- Exact top-event probability per 4.0 h exposure (independent, unvalidated rates): 1.280e-08; rare-event approximation: 1.280e-08.
- Description: Complete loss of ascent requires passive buoyancy to be lost AND commanded ascent to be unavailable. Commanded ascent is unavailable when the command source fails (safety MCU, depth comparator, backup battery or power path) or all active ascent means fail together (valve, ballast and thruster).

| Rank | Cut set | Order | Probability |
| :--- | :--- | :--- | :--- |
| 1 | AE-02 & AE-07 | 2 | 4.800e-09 |
| 2 | AE-01 & AE-07 | 2 | 3.200e-09 |
| 3 | AE-07 & AE-08 | 2 | 3.200e-09 |
| 4 | AE-06 & AE-07 | 2 | 1.600e-09 |
| 5 | AE-03 & AE-04 & AE-05 & AE-07 | 4 | 5.119e-17 |

## 7. STRIDE threat model

- Threats: **18** across 6 STRIDE categories.
- Initial bands: {"CRITICAL": 1, "HIGH": 10, "LOW": 0, "MEDIUM": 7}.
- Residual bands: {"CRITICAL": 0, "HIGH": 7, "LOW": 2, "MEDIUM": 9}.
- Residual HIGH: **7**; residual CRITICAL: 0.

### 7.1 Residual HIGH threats

| ID | STRIDE | Threat | Requirement |
| :--- | :--- | :--- | :--- |
| STR-01 | Spoofing | Spoofed acoustic command injected as an operator or authority message | SAF-009 |
| STR-02 | Tampering | Replay of a recorded acoustic message | SAF-009 |
| STR-03 | Tampering | Tampered firmware image flashed to the real-time controller or safety MCU | SAF-006 |
| STR-04 | Information disclosure | Key extraction from the vehicle | SAF-006 |
| STR-07 | Elevation of privilege | Debug interface abuse (SWD, UART, JTAG) | SAF-006 |
| STR-10 | Spoofing | Sensor spoofing of pressure, DVL, IMU or magnetometer | SAF-010 |
| STR-16 | Elevation of privilege | Physical access to the vehicle (open hull, swap boards) | SAF-011 |

## 8. Compliance roadmap

- Items: **21**; NOT_EXECUTED: 21; external gaps: 21; certification claims: 0.
- Priorities: {"P1": 9, "P2": 8, "P3": 4}.

## 9. Release checklist

- Items: **17**: 4 host-reference pass, 1 limitation, 11 external, 1 blocked.
- Blocking items (13): RC-04, RC-06, RC-07, RC-08, RC-09, RC-10, RC-11, RC-12, RC-13, RC-14, RC-15, RC-16, RC-17.
- Decision: **NOT_AUTHORIZED**.

## 10. Boundary checks

| ID | Boundary check | Result | Detail |
| :--- | :--- | :--- | :--- |
| BND-01 | Exactly one payload release path is declared | PASS | 1 path(s): PG-1: single fail-closed payload gate in the real-time controller, hardware arm relay in series, release actuator isolated by the gate |
| BND-02 | No second release path or hidden actuator exists | PASS | hidden actuators 0; second-path basic events: none |
| BND-03 | No certification or seaworthiness claim appears affirmatively | PASS | 0 affirmative occurrences across 7 artifacts |
| BND-04 | Release is not authorized | PASS | authorized False; decision NOT_AUTHORIZED |
| BND-05 | Every SAF requirement appears in the generated FMEA artifact | PASS | 12/12 in p10_fmea.csv; missing: none |
| BND-06 | Every threat in the generated artifact has a residual band | PASS | 18 threats; without a valid band: none |
| BND-07 | Civil scope tokens are clean | PASS | 0 affirmative occurrences across 7 artifacts |
| BND-08 | External evidence is NONE | PASS | external evidence NONE; compliance items with evidence: none |

## 11. Checks

| ID | Check | Result | Detail |
| :--- | :--- | :--- | :--- |
| CHK-01 | SAF requirements parsed from the requirements baseline | PASS | 12 SAF requirements: SAF-001, SAF-002, SAF-003, SAF-004, SAF-005, SAF-006, SAF-007, SAF-008, SAF-009, SAF-010, SAF-011, SAF-012 |
| CHK-02 | FMEA has at least 22 failure modes | PASS | 29 failure modes >= 22 |
| CHK-03 | Every SAF requirement is covered by at least one FMEA row | PASS | 12/12 covered; missing: none |
| CHK-04 | Every FMEA requirement mapping is a parsed SAF ID | PASS | unknown: none |
| CHK-05 | FMEA uses the 12-subsystem taxonomy and covers every subsystem | PASS | 12/12 subsystems used; unknown: none; missing: none |
| CHK-06 | FMEA covers the required failure-mode set | PASS | 25/25 required keys; missing: none |
| CHK-07 | Initial and residual ratings are within 1..10 | PASS | 29 rows x 6 ratings |
| CHK-08 | RPN and residual RPN arithmetic is correct | PASS | 29/29 rows recomputed |
| CHK-09 | Every mitigation reduces the RPN | PASS | not reduced: none |
| CHK-10 | No residual RPN is in the CRITICAL band | PASS | max residual RPN 120; critical rows: none |
| CHK-11 | At least two FTA top events are analysed | PASS | 2 trees: FTA-01, FTA-02 |
| CHK-12 | Every reported cut set is valid and minimal | PASS | 17/17 cut sets re-verified |
| CHK-13 | Payload fault tree has zero order-1 cut sets | PASS | 1 protected tree(s); order-1 cut sets: 0 |
| CHK-14 | STRIDE model has at least 14 threats | PASS | 18 threats >= 14 |
| CHK-15 | At least four threats retain a residual HIGH band | PASS | 7 residual HIGH: STR-01, STR-02, STR-03, STR-04, STR-07, STR-10, STR-16 |
| CHK-16 | Every threat has valid initial and residual bands | PASS | invalid: none |
| CHK-17 | Compliance roadmap has at least 18 items | PASS | 21 items >= 18 |
| CHK-18 | Every compliance item is NOT_EXECUTED with an external gap and no claim | PASS | non-conforming: none |
| CHK-19 | Release checklist has at least 10 items | PASS | 17 items >= 10 |
| CHK-20 | Release is not authorized | PASS | decision NOT_AUTHORIZED; authorized False |
| CHK-21 | FTA probabilities are finite and within [0, 1] | PASS | 2 trees |
| CHK-22 | Residual band matches the residual RPN | PASS | mismatch: none |
| BND-01 | Exactly one payload release path is declared | PASS | 1 path(s): PG-1: single fail-closed payload gate in the real-time controller, hardware arm relay in series, release actuator isolated by the gate |
| BND-02 | No second release path or hidden actuator exists | PASS | hidden actuators 0; second-path basic events: none |
| BND-03 | No certification or seaworthiness claim appears affirmatively | PASS | 0 affirmative occurrences across 7 artifacts |
| BND-04 | Release is not authorized | PASS | authorized False; decision NOT_AUTHORIZED |
| BND-05 | Every SAF requirement appears in the generated FMEA artifact | PASS | 12/12 in p10_fmea.csv; missing: none |
| BND-06 | Every threat in the generated artifact has a residual band | PASS | 18 threats; without a valid band: none |
| BND-07 | Civil scope tokens are clean | PASS | 0 affirmative occurrences across 7 artifacts |
| BND-08 | External evidence is NONE | PASS | external evidence NONE; compliance items with evidence: none |

- Checks: **30/30** passed.
- Required checks failed: none.

## 12. Limitations and honesty

- Host-reference assurance only: this is workstation analysis, not vehicle testing.
- FMEA ratings are engineering judgement; no field failure data exists.
- FTA rates are preliminary assumptions; the cut-set enumeration is exact for the stated boolean model but the model itself is unvalidated.
- Threat bands are engineering judgement; no penetration test was performed.
- No pressure-chamber, leak, thermal, EMC or environmental test exists.
- No HIL, pool or sea trial exists; emergency ascent has never been demonstrated.
- The standards list is an applicability roadmap, not compliance.

No certification, class approval or seaworthiness claim is made; release is not authorized.
