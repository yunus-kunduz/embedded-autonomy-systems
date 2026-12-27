# P11 - Assurance Hardening Report

- **Baseline:** P11 over the host-reference P0-P10 baseline of the industrial survey AUV.
- **Scope:** traceability audit, reference SBOM, secure-update verifier reference, artifact index, boundary scan and provenance.
- **Status:** `PASS_WITH_EXTERNAL_EVIDENCE_OPEN`
- **External evidence:** NONE. Release is not authorized. No certification, class approval, seaworthiness or operational release is claimed.

## 1. Traceability audit

- Requirements audited: 54 (SYS 24, SWR 18, SAF 12).
- Traced to host-reference evidence: 36.
- Justified physical-only (external campaign required): 18.
- Unexplained: 0 (must be 0).
- Requirement closure: OPEN.

| Requirement | Type | Disposition | Host cards | Physical cards |
| :--- | :--- | :--- | :--- | :--- |
| SYS-HUL-001 | SYS | TRACED_HOST_REFERENCE | TC-HOST-P3-PRESSURE | TC-PHYS-HYDROSTATIC_PRESSURE |
| SYS-HUL-002 | SYS | TRACED_HOST_REFERENCE | TC-HOST-P5-FIRMWARE | TC-PHYS-LEAK |
| SYS-HUL-003 | SYS | JUSTIFIED_PHYSICAL_ONLY | - | TC-PHYS-HYDROSTATIC_PRESSURE;TC-PHYS-LAUNCH_RECOVERY |
| SYS-HUL-004 | SYS | JUSTIFIED_PHYSICAL_ONLY | - | TC-PHYS-HYDROSTATIC_PRESSURE;TC-PHYS-VIBRATION |
| SYS-PRP-001 | SYS | TRACED_HOST_REFERENCE | TC-HOST-P3-DRAG | TC-PHYS-POOL |
| SYS-PRP-002 | SYS | TRACED_HOST_REFERENCE | TC-HOST-P7-ALLOCATION | TC-PHYS-VIBRATION |
| SYS-PRP-003 | SYS | TRACED_HOST_REFERENCE | TC-HOST-P7-CONTROL | TC-PHYS-HIL |
| SYS-PWR-001 | SYS | TRACED_HOST_REFERENCE | TC-HOST-P4-ENERGY | TC-PHYS-BATTERY_ABUSE |
| SYS-PWR-002 | SYS | TRACED_HOST_REFERENCE | TC-HOST-P4-ENERGY | TC-PHYS-SEA_TRIAL |
| SYS-PWR-003 | SYS | TRACED_HOST_REFERENCE | TC-HOST-P4-BMS | TC-PHYS-BATTERY_ABUSE |
| SYS-NAV-001 | SYS | TRACED_HOST_REFERENCE | TC-HOST-P6-ESKF | TC-PHYS-SEA_TRIAL |
| SYS-NAV-002 | SYS | TRACED_HOST_REFERENCE | TC-HOST-P6-ESKF | TC-PHYS-SEA_TRIAL |
| SYS-NAV-003 | SYS | TRACED_HOST_REFERENCE | TC-HOST-P6-DROPOUT | TC-PHYS-SEA_TRIAL |
| SYS-CTL-001 | SYS | TRACED_HOST_REFERENCE | TC-HOST-P7-CONTROL | TC-PHYS-POOL |
| SYS-CTL-002 | SYS | TRACED_HOST_REFERENCE | TC-HOST-P7-CONTROL | TC-PHYS-POOL |
| SYS-SWM-001 | SYS | JUSTIFIED_PHYSICAL_ONLY | - | TC-PHYS-SEA_TRIAL |
| SYS-SWM-002 | SYS | JUSTIFIED_PHYSICAL_ONLY | - | TC-PHYS-SEA_TRIAL |
| SYS-SWM-003 | SYS | JUSTIFIED_PHYSICAL_ONLY | - | TC-PHYS-SEA_TRIAL |
| SYS-COM-001 | SYS | JUSTIFIED_PHYSICAL_ONLY | - | TC-PHYS-SEA_TRIAL;TC-PHYS-EMC |
| SYS-COM-002 | SYS | JUSTIFIED_PHYSICAL_ONLY | - | TC-PHYS-SEA_TRIAL;TC-PHYS-EMC |
| SYS-PAY-001 | SYS | JUSTIFIED_PHYSICAL_ONLY | - | TC-PHYS-POOL;TC-PHYS-LAUNCH_RECOVERY |
| SYS-PAY-002 | SYS | TRACED_HOST_REFERENCE | TC-HOST-P5-FIRMWARE | TC-PHYS-HIL |
| SYS-SAF-001 | SYS | TRACED_HOST_REFERENCE | TC-HOST-P5-FIRMWARE | TC-PHYS-POOL;TC-PHYS-HIL |
| SYS-SAF-002 | SYS | TRACED_HOST_REFERENCE | TC-HOST-P5-FIRMWARE | TC-PHYS-HIL |
| SWR-ARC-001 | SWR | JUSTIFIED_PHYSICAL_ONLY | - | TC-PHYS-HIL |
| SWR-ARC-002 | SWR | TRACED_HOST_REFERENCE | TC-HOST-P7-CONTROL | - |
| SWR-ARC-003 | SWR | TRACED_HOST_REFERENCE | TC-HOST-P5-FIRMWARE | TC-PHYS-HIL |
| SWR-CTL-001 | SWR | TRACED_HOST_REFERENCE | TC-HOST-P7-CONTROL | - |
| SWR-CTL-002 | SWR | TRACED_HOST_REFERENCE | TC-HOST-P7-CONTROL | - |
| SWR-CTL-003 | SWR | TRACED_HOST_REFERENCE | TC-HOST-P7-ALLOCATION | - |
| SWR-NAV-001 | SWR | TRACED_HOST_REFERENCE | TC-HOST-P6-ESKF | - |
| SWR-NAV-002 | SWR | TRACED_HOST_REFERENCE | TC-HOST-P6-DROPOUT | - |
| SWR-NAV-003 | SWR | TRACED_HOST_REFERENCE | TC-HOST-P6-DROPOUT | - |
| SWR-SWM-001 | SWR | JUSTIFIED_PHYSICAL_ONLY | - | TC-PHYS-SEA_TRIAL |
| SWR-SWM-002 | SWR | JUSTIFIED_PHYSICAL_ONLY | - | TC-PHYS-SEA_TRIAL |
| SWR-SWM-003 | SWR | JUSTIFIED_PHYSICAL_ONLY | - | TC-PHYS-SEA_TRIAL |
| SWR-PAY-001 | SWR | TRACED_HOST_REFERENCE | TC-HOST-P5-FIRMWARE | TC-PHYS-HIL |
| SWR-PAY-002 | SWR | TRACED_HOST_REFERENCE | TC-HOST-P5-FIRMWARE | TC-PHYS-HIL |
| SWR-SEC-001 | SWR | JUSTIFIED_PHYSICAL_ONLY | - | TC-PHYS-EMC;TC-PHYS-SEA_TRIAL |
| SWR-SEC-002 | SWR | JUSTIFIED_PHYSICAL_ONLY | - | TC-PHYS-EMC;TC-PHYS-HIL |
| SWR-LOG-001 | SWR | JUSTIFIED_PHYSICAL_ONLY | - | TC-PHYS-HIL;TC-PHYS-SEA_TRIAL |
| SWR-LOG-002 | SWR | JUSTIFIED_PHYSICAL_ONLY | - | TC-PHYS-HIL |
| SAF-001 | SAF | TRACED_HOST_REFERENCE | TC-HOST-P7-CONTROL | TC-PHYS-POOL |
| SAF-002 | SAF | TRACED_HOST_REFERENCE | TC-HOST-P5-FIRMWARE | TC-PHYS-LEAK |
| SAF-003 | SAF | TRACED_HOST_REFERENCE | TC-HOST-P4-BMS | TC-PHYS-BATTERY_ABUSE |
| SAF-004 | SAF | TRACED_HOST_REFERENCE | TC-HOST-P5-FIRMWARE | TC-PHYS-HIL |
| SAF-005 | SAF | JUSTIFIED_PHYSICAL_ONLY | - | TC-PHYS-HIL;TC-PHYS-POOL |
| SAF-006 | SAF | TRACED_HOST_REFERENCE | TC-HOST-P5-FIRMWARE | TC-PHYS-HIL |
| SAF-007 | SAF | TRACED_HOST_REFERENCE | TC-HOST-P5-FIRMWARE | TC-PHYS-HIL |
| SAF-008 | SAF | TRACED_HOST_REFERENCE | TC-HOST-P5-FIRMWARE | TC-PHYS-HIL |
| SAF-009 | SAF | JUSTIFIED_PHYSICAL_ONLY | - | TC-PHYS-SEA_TRIAL |
| SAF-010 | SAF | TRACED_HOST_REFERENCE | TC-HOST-P6-DROPOUT | TC-PHYS-SEA_TRIAL |
| SAF-011 | SAF | TRACED_HOST_REFERENCE | TC-HOST-P5-FIRMWARE | TC-PHYS-HIL |
| SAF-012 | SAF | TRACED_HOST_REFERENCE | TC-HOST-P5-FIRMWARE | TC-PHYS-POOL |

## 2. Reference SBOM

- Components: 35 (firmware 14, analysis generators 6, runtime software 3, tools 5, hardware placeholders 7).
- File components with a SHA-256: 23.
- `supplier_qualified=false`, `production_bom=false`, `vulnerability_scan=false`.

## 3. Secure-update verifier reference

- Algorithm: HMAC-SHA256 reference stand-in (NOT validated cryptography).
- Envelopes: 6; accepted 1; rejected 5.
- Installed version: 7.
- `crypto_validation=false`, `hardware_secure_boot_verified=false`.

| Envelope | Case | Expected | Actual | Reason |
| :--- | :--- | :--- | :--- | :--- |
| ENV-01 | valid | ACCEPTED | ACCEPTED | NONE |
| ENV-02 | rollback | REJECTED | REJECTED | ROLLBACK |
| ENV-03 | tampered_payload | REJECTED | REJECTED | PAYLOAD_INTEGRITY |
| ENV-04 | bad_signature | REJECTED | REJECTED | BAD_SIGNATURE |
| ENV-05 | unsigned | REJECTED | REJECTED | UNSIGNED |
| ENV-06 | revoked_key | REJECTED | REJECTED | REVOKED_KEY |

## 4. Artifact index

- Phases indexed: 11 (00 through 10), files: 129.

| Phase | Files | Bytes | Digest (prefix) |
| :--- | ---: | ---: | :--- |
| 00-program-management | 8 | 30755 | `1b6e917c78431034` |
| 01-requirements | 6 | 17662 | `95d2d36297e51ac2` |
| 02-architecture | 8 | 20288 | `269385b759de723c` |
| 03-mechanical-and-hydrodynamics | 15 | 144112 | `00836c6b7cc45b8e` |
| 04-power-and-energy | 15 | 128607 | `6881522e5a5fa041` |
| 05-embedded-control | 22 | 67515 | `57f86f1c7754c9e5` |
| 06-navigation-and-fusion | 7 | 118190 | `409d3ecc8ae15271` |
| 07-guidance-and-control | 8 | 341867 | `895b8645b9dd13f2` |
| 08-mission-and-swarm | 16 | 65092 | `5594655b8bdfa29e` |
| 09-verification-and-validation | 13 | 207446 | `81cb8e12d37824a9` |
| 10-safety-and-security | 11 | 246273 | `1280bb1814f13faa` |

## 5. Boundary scan

| Check | Name |
| :--- | :--- |
| P11-BND-01 | Single payload gate path is preserved |
| P11-BND-02 | No second release path exists |
| P11-BND-03 | Civil survey scope is preserved |
| P11-BND-04 | No certification or seaworthiness claim is made |
| P11-BND-05 | Release remains not authorized |
| P11-BND-06 | Physical execution is NOT_EXECUTED |
| P11-BND-07 | External evidence status is NONE |
| P11-BND-08 | Cryptographic validation is not claimed |
| P11-BND-09 | One payload state machine exists |
| P11-BND-10 | Zero forbidden identifiers in generated artifacts |

The final pass/fail status of every boundary check is in `data/p11_boundary_scan.json` and `data/p11_results.json`.

## 6. Provenance

- Parameters hashed: True.
- Script hashed: True.
- Input files hashed: 28.
- Output files hashed: 8.
- No timestamps, hostname, platform or git state are recorded.

## 7. Limitations

- Host-reference assurance only: no pressure, thermal, EMC, HIL, pool or sea test exists, and no external evidence has been produced.
- The update verifier is a stand-in; no cryptographic validation and no hardware secure boot exist.
- The SBOM is a reference document: no supplier is qualified, it is not a production BOM and no vulnerability scan was performed.
- The artifact index covers phases 00-10 only and records hashes, not approval.
