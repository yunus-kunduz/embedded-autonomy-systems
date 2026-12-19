# P10 Reference Safety and Security Case

- **Baseline:** P10 (2026-12-19) — P10-RevA
- **Status:** `HOST_REFERENCE_ASSURANCE_ONLY_NOT_BENCH_CERTIFIED`
- **Disposition:** `REFERENCE_BASELINE_COMPLETE_WITH_EXTERNAL_GAPS`
- **Overall:** `PASS_HOST_REFERENCE`
- **Claim status:** `NO_CERTIFICATION_OR_COMPLIANCE_CLAIM`
- **Release authority:** `NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE`

## 1. Purpose, scope and claim boundary

This document is a **reference** safety and security case in goal-structuring (GSN-style) form for the unarmed civil/industrial biomimetic hexapod marker robot. It is built only from host-reference and host-simulation evidence (P0–P9) plus the P10 deterministic host analysis. It is **not** a certification, compliance, external risk-assessment or operational release approval: there is **no certification** and **no compliance** claim, and operational release is not authorized. The disposition is `REFERENCE_BASELINE_COMPLETE_WITH_EXTERNAL_GAPS`; all external gaps are recorded explicitly and no external evidence exists (`external_evidence=NONE`, `bench_or_field_evidence=NONE`). Every physical test card remains NOT_EXECUTED, and host results are never labelled as bench, HIL, environmental, EMC, drop, RF or field evidence.

The fixed scope boundary remains: visible, recoverable, non-hazardous markers or sensor nodes carried in a bounded-energy cassette and released one at a time only through the single fail-closed P5 placement gate after fresh human-in-the-loop approval; advisory-only application SoC; no second release path and no excluded functionality. The boundary scan for this phase passes 10/10 checks with 0 forbidden identifier hits across P10 files and 40 firmware source files; `05-embedded-control-and-avionics/firmware/src/payload_gate.c` is the sole firmware caller with 9 call sites.

## 2. Goal structure (GSN-style)

| Goal | Claim | Argument / strategy | Evidence | Status |
| :--- | :--- | :--- | :--- | :--- |
| G1 | Product baseline stays inside the civil visible recoverable marker-placement scope through the single fail-closed gate. | S1: decompose into boundary, release-avoidance, safe-stop, security, traceability, compliance and release-disposition goals. | This case; `data/p10_boundary_scan.json`; `data/p10_release_checklist.csv` | HOST_REFERENCE_SUPPORTED |
| G2 | Excluded functionality, hidden effects and any second release path are prevented by architecture, interfaces, code and configuration control. | S2: ADR-0001/ADR-0002 boundary plus P8/P9/P10 repository, caller and identifier scans. | ADR-0001/ADR-0002; P8 boundary audit 8/8; P9 boundary 8/8; P10 boundary 10/10; 0 hits; 40 firmware files | HOST_REFERENCE_SUPPORTED |
| G3 | Unintended marker release is controlled to a reference ALARP level under stated assumptions. | S3: FMEA of SAF-001..SAF-023 plus exact FTA for `TOP_UNINTENDED_RELEASE` with minimal cut sets and importance. | FMEA 23 modes, 8 residual HIGH/CRITICAL escalated; FTA 12 cut sets, minimum order 2, 0 single-order cut sets | HOST_REFERENCE_SUPPORTED_WITH_LIMITATION |
| G4 | Loss of safe stop leading to collision or uncontrolled motion is controlled to a reference level. | S4: FMEA plus exact FTA for `TOP_LOSS_OF_SAFE_STOP` and P9 digital-twin/Monte Carlo host evidence. | FTA tree summary; FMEA FM-06/FM-09/FM-10/FM-21/FM-23; P9 digital twin 7/7, Monte Carlo 2,000 trials 0 unsafe | HOST_REFERENCE_SUPPORTED_WITH_LIMITATION |
| G5 | Security threats to command, sensing, firmware, keys, logging and supply chain are identified with reference controls and escalations. | S5: STRIDE threat model with six categories, likelihood x impact scoring and residual escalation. | STRIDE 18 threats, 6 categories (3 each), 5 residual HIGH/CRITICAL escalated; external validation required for all 18 | HOST_REFERENCE_SUPPORTED_WITH_LIMITATION |
| G6 | All 23 P1 safety requirements are traced to assurance evidence and honest verification status. | S6: P1 SAF baseline cross-checked with P9 coverage and P10 FMEA/FTA/STRIDE links. | 23/23 FMEA-linked; 12 FTA-linked; 10 STRIDE-linked; 23/23 physical NOT_EXECUTED; 23/23 closure OPEN | HOST_REFERENCE_SUPPORTED_WITH_LIMITATION |
| G7 | Compliance obligations and external evidence gaps are explicit, owned and planned without any claim. | S7: compliance roadmap of EMC, environmental, ingress, battery, radio, machinery, functional safety, privacy, security and materials items with external gap register. | 34 items across 10 categories; 33 external gaps; 1 tailored out; 0 claims | OPEN_EXTERNAL_EVIDENCE_GAP |
| G8 | Release disposition is controlled and operational release is explicitly not authorized. | S8: rule-based release checklist, P0–P9 artifact index and SHA-256 release manifest with provenance. | Checklist 18 items (3 host pass, 6 pass with limitation, 5 external action, 4 blocked); 244 artifacts hashed | REFERENCE_BASELINE_COMPLETE_WITH_EXTERNAL_GAPS |

## 3. Safety requirements trace and assurance evidence

All 23 P1 safety requirements are listed below. `FMEA` gives the mapped failure mode, `FTA tree(s)` the fault trees that address the requirement, `STRIDE` the linked threats, `P9 host cards` the existing host-reference cards (none exist for SAF-022 because EMC is physical), and `Physical / closure` the P9 status: every physical card is NOT_EXECUTED and every verification closure remains OPEN.

| SAF | Requirement | FMEA | FTA tree(s) | STRIDE | P9 host cards | Physical / closure | Residual FMEA | Residual STRIDE | Escalated |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| SAF-001 | The product baseline shall contain no mine, explosive, incendiary, pyrotechnic actuator, concealed or injury-causing debris, weapon, effector, targeting, engagement, or covert-placement function, and no second release path; architecture, interface, and code boundary audits shall confirm this at every phase gate. | FM-01 | TOP_UNINTENDED_RELEASE | none | DT-06; MIL-16; SIL-04 | NOT_EXECUTED / OPEN | 100 (HIGH) | 0 (NOT_MAPPED) | true |
| SAF-002 | Placement shall be fail-closed and permitted only when every ADR-0002 interlock is valid; missing, stale, ambiguous, mismatched, or low-confidence site, clearance, payload, interlock, approval, authority, link, or health evidence shall inhibit release and shall never be interpreted as permission. | FM-02 | TOP_UNINTENDED_RELEASE | none | DT-01; DT-02; MIL-06; MIL-13 | NOT_EXECUTED / OPEN | 80 (MEDIUM) | 0 (NOT_MAPPED) | false |
| SAF-003 | A physical safe/arm interlock independent of software shall enable the release actuator rail; no release shall be possible on the ground or in test configuration without deliberate physical arming and authenticated HITL approval and a dedicated test-isolation mode. | FM-03 | TOP_UNINTENDED_RELEASE | none | MIL-14 | NOT_EXECUTED / OPEN | 80 (MEDIUM) | 0 (NOT_MAPPED) | false |
| SAF-004 | Each placement shall release exactly one marker/sensor-node cell, confirm release by sensor, update payload state, and latch out the released cell; an empty cell, unconfirmed release, or count mismatch shall enter a latched safe fault requiring service reset. | FM-04 | TOP_UNINTENDED_RELEASE | none | DT-07; MIL-13; MIL-14; SIL-01 | NOT_EXECUTED / OPEN | 45 (LOW) | 0 (NOT_MAPPED) | false |
| SAF-005 | Markers and sensor nodes shall be non-hazardous, high-visibility, recoverable, and free of explosive, incendiary, pyrotechnic, or energetic components; no hidden, fragmenting, or injury-causing geometry is permitted. | FM-05 | none | TH-06 | MIL-15 | NOT_EXECUTED / OPEN | 24 (LOW) | 6 (MEDIUM) | false |
| SAF-006 | Link loss, low energy reserve, localization loss, or a critical fault shall stop placement and execute a deterministic hold, return-to-home, or safe-stop-and-beacon action; no placement shall occur during failsafe and payload locks shall remain closed. | FM-06 | TOP_LOSS_OF_SAFE_STOP | TH-13; TH-14 | DT-04; DT-05; MIL-08; MIL-12 | NOT_EXECUTED / OPEN | 64 (MEDIUM) | 9 (MEDIUM) | false |
| SAF-007 | An independent watchdog and supervisor shall detect missed deadlines, frozen MCU or application SoC, and invalid health state, and shall place actuators in a safe state and lock the payload within 200 ms. | FM-07 | none | TH-15 | SIL-01; SIL-02; SIL-04 | NOT_EXECUTED / OPEN | 108 (HIGH) | 6 (MEDIUM) | true |
| SAF-008 | The application SoC shall have no direct actuator or payload authority; its loss, hang, or compromise shall not release the payload or command motors outside the real-time safety controller. | FM-08 | TOP_UNINTENDED_RELEASE | TH-16 | SIL-05 | NOT_EXECUTED / OPEN | 60 (MEDIUM) | 5 (LOW) | false |
| SAF-009 | The emergency-stop function shall provide an independent hardware path that cuts motor power within 200 ms and keeps payload locks closed; recovery shall require a deliberate local reset and shall not be possible from the remote station alone. | FM-09 | TOP_LOSS_OF_SAFE_STOP | none | MIL-10; SIL-01 | NOT_EXECUTED / OPEN | 108 (HIGH) | 0 (NOT_MAPPED) | true |
| SAF-010 | While moving, the robot shall stop or avoid obstacles and people with at least 0.20 m clearance, shall command emergency stop within 0.15 m, and shall enter safe stop when obstacle perception is lost or invalid. | FM-10 | TOP_LOSS_OF_SAFE_STOP | none | MIL-02; MIL-03 | NOT_EXECUTED / OPEN | 108 (HIGH) | 0 (NOT_MAPPED) | true |
| SAF-011 | Geofence or no-go-zone breach, or a predicted breach, shall stop placement and command containment or return-to-home with priority over mission completion. | FM-11 | none | none | DT-04; MIL-07; MIL-08; MIL-12 | NOT_EXECUTED / OPEN | 24 (LOW) | 0 (NOT_MAPPED) | false |
| SAF-012 | Battery overcharge, over-discharge, overcurrent, short-circuit, and cell overtemperature shall be protected by the BMS and independent hardware limits; battery state outside configured limits shall prevent arming and mission and trigger safe return or stop. | FM-12 | none | none | SIL-01 | NOT_EXECUTED / OPEN | 120 (HIGH) | 0 (NOT_MAPPED) | true |
| SAF-013 | Invalid, corrupted, or incompatible configuration, calibration, site list, firmware, or cryptographic material shall prevent arming and placement and shall raise a visible alert. | FM-13 | none | TH-05; TH-09; TH-17; TH-18 | MIL-16; SIL-01 | NOT_EXECUTED / OPEN | 108 (HIGH) | 15 (HIGH) | true |
| SAF-014 | Commands and approvals shall be authenticated and encrypted; replayed, stale, or unauthorised commands shall be rejected, and security events shall be logged and visible to the operator. | FM-14 | TOP_UNINTENDED_RELEASE | TH-01; TH-03; TH-10 | MIL-11 | NOT_EXECUTED / OPEN | 90 (MEDIUM) | 15 (HIGH) | true |
| SAF-015 | Tamper or enclosure intrusion shall zeroize keys and safe-lock actuators and payload within 1 s, log and report the event, and require authorised service reset; the response shall be non-destructive and non-energetic. | FM-15 | TOP_UNINTENDED_RELEASE | TH-04; TH-11 | DT-06; MIL-15 | NOT_EXECUTED / OPEN | 108 (HIGH) | 15 (HIGH) | true |
| SAF-016 | Human authority shall be explicit: each placement requires two-step HITL approval (or an enabled pre-authorised allowlist under HOTL); authority transfer/reclaim shall be unambiguous; operator hold, return-to-home, and emergency stop shall take precedence when the interface is valid; expired or invalid approval shall default to deny. | FM-16 | TOP_UNINTENDED_RELEASE | TH-08 | DT-01; DT-03; MIL-09; MIL-10 | NOT_EXECUTED / OPEN | 36 (LOW) | 3 (LOW) | false |
| SAF-017 | Placement, approval, tamper, failsafe, and configuration events shall be logged with UTC timestamps, IDs, and configuration hash; silent log loss or corruption shall be detected and the evidence shall be exportable. | FM-17 | none | TH-07; TH-12 | MIL-16; SIL-01 | NOT_EXECUTED / OPEN | 28 (LOW) | 8 (MEDIUM) | false |
| SAF-018 | Arming and mission shall be prohibited outside configured temperature, battery, seal/ingress, and payload-bay-closure limits; an open or unsealed payload bay or water-ingress indication shall block mission and placement. | FM-18 | none | none | SIL-01 | NOT_EXECUTED / OPEN | 80 (MEDIUM) | 0 (NOT_MAPPED) | false |
| SAF-019 | Frame, leg joints, fasteners, and payload locks shall use positive locking and defined factors of safety; pre-mission inspection and self-test shall detect damaged or missing critical hardware and block arming until repaired. | FM-19 | none | none | MIL-15 | NOT_EXECUTED / OPEN | 80 (MEDIUM) | 0 (NOT_MAPPED) | false |
| SAF-020 | Markers, status lights, and the robot shall be visible and non-covert; no camouflage, stealth, or emission-evasion feature is permitted; radio power and duty cycle shall remain within approved limits and placement shall occur only at logged, surveyed sites. | FM-20 | none | none | MIL-11 | NOT_EXECUTED / OPEN | 16 (LOW) | 0 (NOT_MAPPED) | false |
| SAF-021 | The gait controller shall maintain static stability with at least three stance legs on slopes up to 20 degrees; on instability, joint overload, or loss of leg support it shall stop walking, lower the body into a stable posture where possible, keep payload locks closed, and report the fault. | FM-21 | none | none | MIL-04; MIL-05; SIL-03 | NOT_EXECUTED / OPEN | 80 (MEDIUM) | 0 (NOT_MAPPED) | false |
| SAF-022 | Motor-drive switching and other onboard emissions shall not disturb safety functions; EMC/EMI design shall follow the P2 MIL-STD-461-style applicability matrix, EMC test modes shall be incapable of releasing the payload, and compliance shall be claimed only after external testing. | FM-22 | none | none | none | NOT_EXECUTED / OPEN | 189 (HIGH) | 0 (NOT_MAPPED) | true |
| SAF-023 | The robot shall monitor localization and sensor validity, reject stale, invalid, or diverged pose estimates, and inhibit motion and placement when pose confidence is outside limits; GNSS loss, multipath, or spoofing shall not produce an invalid pose that is treated as valid. | FM-23 | TOP_LOSS_OF_SAFE_STOP | TH-02 | MIL-01; SIL-05 | NOT_EXECUTED / OPEN | 90 (MEDIUM) | 8 (MEDIUM) | false |

## 4. FMEA summary (23 modes)

Scoring uses RPN = severity × occurrence × detection on 1–10 scales with bands CRITICAL ≥ 200, HIGH ≥ 100, MEDIUM ≥ 50, LOW < 50. Initial and residual scores are engineering judgments over the current host-reference controls; they are not field reliability, external risk-assessment output or certification evidence.

| Band | Initial modes | Residual modes |
| :--- | :--- | :--- |
| CRITICAL | 4 | 0 |
| HIGH | 16 | 8 |
| MEDIUM | 3 | 9 |
| LOW | 0 | 6 |

- Modes: 23 covering SAF-001..SAF-023; mean initial RPN 151.783, mean residual RPN 79.391.
- Initial CRITICAL 4 / HIGH 16; residual CRITICAL 0 / HIGH 8; residual HIGH/CRITICAL escalated: 8.
- Maximum initial RPN 252; maximum residual RPN 189; total RPN reduction 1665 across 23 modes with positive reduction.
- Residual HIGH/CRITICAL modes escalated to the risk register and open actions:

| FMEA | SAF | Item | Initial RPN | Residual RPN | Residual band | Risk IDs | Open actions |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| FM-01 | SAF-001 | Scope boundary and interface control | 120 | 100 | HIGH | RISK-005; RISK-020 | OA-21; OA-22 |
| FM-07 | SAF-007 | Independent watchdog and supervisor | 189 | 108 | HIGH | RISK-010; RISK-018 | OA-12; OA-20; OA-22 |
| FM-09 | SAF-009 | Emergency-stop hardware path | 162 | 108 | HIGH | RISK-010; RISK-019; RISK-021 | OA-20; OA-22 |
| FM-10 | SAF-010 | Obstacle and person detection | 180 | 108 | HIGH | RISK-012; RISK-019 | OA-15; OA-20; OA-22 |
| FM-12 | SAF-012 | Battery BMS and independent protection | 210 | 120 | HIGH | RISK-007; RISK-025; RISK-031; RISK-032 | OA-04; OA-09; OA-20; OA-21 |
| FM-13 | SAF-013 | Configuration, calibration and firmware integrity | 162 | 108 | HIGH | RISK-014; RISK-018 | OA-13; OA-18; OA-22 |
| FM-15 | SAF-015 | Tamper response, key zeroization and safe lock | 162 | 108 | HIGH | RISK-014; RISK-010 | OA-18; OA-20; OA-22 |
| FM-22 | SAF-022 | EMC/EMI immunity of safety functions | 252 | 189 | HIGH | RISK-008; RISK-018; RISK-020 | OA-11; OA-20; OA-21 |

Controls, owners and evidence references for all modes are in `data/p10_fmea.csv`; the initial vs residual RPN chart is `plots/p10_fmea_rpn.svg`. No external validation of the controls exists; no bench, HIL, chamber or field evidence exists.

## 5. FTA summary (2 trees, 12 minimal cut sets)

Both fault trees are solved by exact truth-table enumeration over all 2^n basic-event states with independent, constant illustrative per-hour engineering allocations. Cut-set probabilities are the product of their basic events and the sum of minimal cut-set probabilities is an upper bound; the exact top probability comes from enumeration. These probabilities are illustrative only and are **not field reliability** data.

| Tree | Title | Basic events | Gates | Cut sets | Min order | Single-order cut sets | Top probability / h | Top probability / 1000 h | Cut-set sum / h (upper bound) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TOP_UNINTENDED_RELEASE | Unintended marker release without authorised gate command | 7 | 6 | 8 | 3 | 0 | 3.897680e-11 | 3.897680e-08 | 3.898116e-11 |
| TOP_LOSS_OF_SAFE_STOP | Loss of safe stop leading to collision or uncontrolled motion | 6 | 5 | 4 | 2 | 0 | 6.040894e-08 | 6.040894e-05 | 6.040906e-08 |

Assumptions and limits: basic events are independent; allocations are illustrative per-hour engineering values; no common-cause, repair, dormancy, mission-phase or uncertainty model is applied; the trees cover only the modelled top events. Tree descriptions: Redundant fault tree: unintended release requires a gate-command fault path AND an approval/interlock fault path. Probabilities are illustrative per-hour engineering allocations, not field reliability data; basic events are assumed independent. Redundant fault tree: loss of safe stop requires a person/obstacle detection failure path AND a stop-actuation failure path. Probabilities are illustrative per-hour engineering allocations, not field reliability data; basic events are assumed independent.

### 5.1 Minimal cut sets

| Cut set | Tree | Order | Basic events | Cut-set probability / h |
| :--- | :--- | :--- | :--- | :--- |
| TOP_UNINTENDED_RELEASE-CS-01 | TOP_UNINTENDED_RELEASE | 3 | BE1; BE4; BE6 | 3.000000e-11 |
| TOP_UNINTENDED_RELEASE-CS-02 | TOP_UNINTENDED_RELEASE | 3 | BE1; BE4; BE7 | 7.500000e-13 |
| TOP_UNINTENDED_RELEASE-CS-03 | TOP_UNINTENDED_RELEASE | 3 | BE1; BE5; BE6 | 8.000000e-12 |
| TOP_UNINTENDED_RELEASE-CS-04 | TOP_UNINTENDED_RELEASE | 3 | BE1; BE5; BE7 | 2.000000e-13 |
| TOP_UNINTENDED_RELEASE-CS-05 | TOP_UNINTENDED_RELEASE | 4 | BE2; BE3; BE4; BE6 | 2.400000e-14 |
| TOP_UNINTENDED_RELEASE-CS-06 | TOP_UNINTENDED_RELEASE | 4 | BE2; BE3; BE4; BE7 | 6.000000e-16 |
| TOP_UNINTENDED_RELEASE-CS-07 | TOP_UNINTENDED_RELEASE | 4 | BE2; BE3; BE5; BE6 | 6.400000e-15 |
| TOP_UNINTENDED_RELEASE-CS-08 | TOP_UNINTENDED_RELEASE | 4 | BE2; BE3; BE5; BE7 | 1.600000e-16 |
| TOP_LOSS_OF_SAFE_STOP-CS-01 | TOP_LOSS_OF_SAFE_STOP | 2 | BE1; BE4 | 6.000000e-08 |
| TOP_LOSS_OF_SAFE_STOP-CS-02 | TOP_LOSS_OF_SAFE_STOP | 3 | BE1; BE5; BE6 | 9.000000e-12 |
| TOP_LOSS_OF_SAFE_STOP-CS-03 | TOP_LOSS_OF_SAFE_STOP | 3 | BE2; BE3; BE4 | 4.000000e-10 |
| TOP_LOSS_OF_SAFE_STOP-CS-04 | TOP_LOSS_OF_SAFE_STOP | 4 | BE2; BE3; BE5; BE6 | 6.000000e-14 |

All minimal cut sets have order ≥ 2 and there are 0 single-order cut sets, consistent with the redundant gate structure. Cut sets are exact for the Boolean tree; no single basic event causes either top event alone under the model.

### 5.2 Importance measures

Birnbaum importance is ∂P(top)/∂p_i, Fussell-Vesely is (P(top) − P(top | Xi=0)) / P(top), RAW is P(top | Xi=1) / P(top), risk reduction/achievement are absolute per-hour differences and ranks are per tree.

| Tree | Event | Probability / h | Birnbaum | Fussell-Vesely | RAW | FV rank | Birnbaum rank | Description |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TOP_UNINTENDED_RELEASE | BE1 | 5.000e-05 | 7.789e-07 | 0.9992 | 19984.014 | 1 | 1 | Single-point gate software command fault energises a cell driver |
| TOP_UNINTENDED_RELEASE | BE2 | 4.000e-04 | 7.789e-11 | 0.0008 | 2.998 | 6 | 7 | SoC direct-authority partition failure exposes a protected command path |
| TOP_UNINTENDED_RELEASE | BE3 | 1.000e-04 | 3.115e-10 | 0.0008 | 8.992 | 7 | 6 | MCU command-bypass fault accepts a non-gate latch/cell command |
| TOP_UNINTENDED_RELEASE | BE4 | 3.000e-04 | 1.026e-07 | 0.7895 | 2631.745 | 3 | 2 | Stale or expired human approval is accepted by the authority manager |
| TOP_UNINTENDED_RELEASE | BE5 | 8.000e-05 | 1.025e-07 | 0.2105 | 2631.745 | 4 | 3 | Approval-bypass logic defect skips the two-step HITL requirement |
| TOP_UNINTENDED_RELEASE | BE6 | 2.000e-03 | 1.901e-08 | 0.9756 | 487.829 | 2 | 4 | Release interlock evaluation fault treats an invalid input as valid |
| TOP_UNINTENDED_RELEASE | BE7 | 5.000e-05 | 1.898e-08 | 0.0243 | 487.829 | 5 | 5 | Physical safe/arm interlock contact welds or is bypassed |
| TOP_LOSS_OF_SAFE_STOP | BE1 | 3.000e-04 | 2.000e-04 | 0.9934 | 3311.265 | 2 | 2 | Obstacle/person sensor dropout is not detected by health monitoring |
| TOP_LOSS_OF_SAFE_STOP | BE2 | 2.000e-03 | 2.000e-07 | 0.0066 | 4.304 | 4 | 4 | Perception latency exceeds the safe-stop budget |
| TOP_LOSS_OF_SAFE_STOP | BE3 | 1.000e-03 | 3.999e-07 | 0.0066 | 7.614 | 3 | 3 | Obstacle/person classifier misses a visible person |
| TOP_LOSS_OF_SAFE_STOP | BE4 | 2.000e-04 | 3.020e-04 | 0.9999 | 4999.250 | 1 | 1 | Emergency-stop circuit fails to remove motor power |
| TOP_LOSS_OF_SAFE_STOP | BE5 | 1.000e-04 | 9.058e-08 | 0.0001 | 2.499 | 6 | 5 | Motor power-cut contactor or driver fails to de-energise |
| TOP_LOSS_OF_SAFE_STOP | BE6 | 3.000e-04 | 3.019e-08 | 0.0001 | 1.500 | 5 | 6 | Controller runaway command persists after stop request |

## 6. STRIDE threat model summary (18 threats, 6 categories)

Scoring uses risk = likelihood × impact on 1–5 scales with bands CRITICAL ≥ 20, HIGH ≥ 12, MEDIUM ≥ 6, LOW < 6. The model is a workshop-style reference assessment; it is not a penetration test and no cryptographic or secure-boot implementation is validated. All 18 threats require external validation.

| STRIDE category | Threats |
| :--- | :--- |
| Denial of service | 3 |
| Elevation of privilege | 3 |
| Information disclosure | 3 |
| Repudiation | 3 |
| Spoofing | 3 |
| Tampering | 3 |

- Initial CRITICAL 1 / HIGH 12; residual CRITICAL 0 / HIGH 5; residual HIGH/CRITICAL escalated: 5.
- Mean initial score 13.278; mean residual score 8.611; total score reduction 84.
- Reference controls rely on P7/P8 stand-ins explicitly labelled `REFERENCE_AEAD_STANDIN_NOT_AES_GCM`, `REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED` and `REFERENCE_KEYED_TAG_STANDIN_NOT_AES_GCM`; these are not validated cryptography, and `aes_gcm_validation=false`, `crypto_validation=false`, `backup_domain_verified=false`.

Residual HIGH/CRITICAL threats escalated:

| Threat | Category | Title | Initial | Residual | Residual band | Controls | Risk IDs | Open actions |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TH-01 | Spoofing | Forged or replayed operator placement command | 20 | 15 | HIGH | Replay counter/epoch checks, per-device key model, command acknowledgement, two-step HITL approval; P7/P8 reference AEAD/keyed-tag stand-ins only (not AES-256-GCM) | RISK-014 | OA-13; OA-17; OA-22 |
| TH-05 | Tampering | Malicious firmware or rollback update | 15 | 15 | HIGH | P8 reference secure boot/update model with truncated SHA-256/HMAC stand-in signature (`REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED`), rollback and revocation checks; no target bootloader or crypto validation | RISK-014; RISK-010 | OA-13; OA-18; OA-22 |
| TH-10 | Information disclosure | Camera, sensor or site data interception | 16 | 12 | HIGH | Encrypted link design and camera privacy intent; P7 reference AEAD stand-in only (not AES-256-GCM); no privacy impact assessment or field RF test | RISK-014; RISK-020 | OA-17; OA-21; OA-22 |
| TH-11 | Information disclosure | Key extraction from device or backup domain | 15 | 15 | HIGH | Key-slot lifecycle and reference zeroization model (192 B, non-destructive); no secure element, hardware key storage or backup-domain zeroization test (`backup_domain_verified=false`) | RISK-014; RISK-010 | OA-18; OA-22 |
| TH-18 | Elevation of privilege | Supply-chain or build-tool compromise | 15 | 12 | HIGH | P8 reference SBOM (14 components, 0 forbidden hits) and internal source inventory; no supplier selection, signed build or verified reproducible target toolchain | RISK-022; RISK-020; RISK-018 | OA-13; OA-18; OA-21; OA-22 |

All 18 threat rows, controls, requirement links and evidence references are in `data/p10_threat_model.csv`; the risk chart is `plots/p10_stride_risk.svg`. No penetration test, hardware key protection, secure element or production debug lockout exists.

## 7. Residual risk escalation and open actions

13 residual HIGH/CRITICAL items are escalated (8 FMEA + 5 STRIDE): 13 HIGH and 0 CRITICAL. Disposition for every item is `ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED`. Unique risk-register IDs: RISK-005, RISK-007, RISK-008, RISK-010, RISK-012, RISK-014, RISK-018, RISK-019, RISK-020, RISK-021, RISK-022, RISK-025, RISK-031, RISK-032; unique open actions: OA-04, OA-09, OA-11, OA-12, OA-13, OA-15, OA-17, OA-18, OA-20, OA-21, OA-22. No residual risk is formally accepted.

| Escalation | Source | ID | Residual score | Band | Risk IDs | Open actions | Disposition |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| ESC-01 | FMEA | FM-01 | 100 | HIGH | RISK-005; RISK-020 | OA-21; OA-22 | ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED |
| ESC-02 | FMEA | FM-07 | 108 | HIGH | RISK-010; RISK-018 | OA-12; OA-20; OA-22 | ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED |
| ESC-03 | FMEA | FM-09 | 108 | HIGH | RISK-010; RISK-019; RISK-021 | OA-20; OA-22 | ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED |
| ESC-04 | FMEA | FM-10 | 108 | HIGH | RISK-012; RISK-019 | OA-15; OA-20; OA-22 | ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED |
| ESC-05 | FMEA | FM-12 | 120 | HIGH | RISK-007; RISK-025; RISK-031; RISK-032 | OA-04; OA-09; OA-20; OA-21 | ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED |
| ESC-06 | FMEA | FM-13 | 108 | HIGH | RISK-014; RISK-018 | OA-13; OA-18; OA-22 | ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED |
| ESC-07 | FMEA | FM-15 | 108 | HIGH | RISK-014; RISK-010 | OA-18; OA-20; OA-22 | ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED |
| ESC-08 | FMEA | FM-22 | 189 | HIGH | RISK-008; RISK-018; RISK-020 | OA-11; OA-20; OA-21 | ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED |
| ESC-09 | STRIDE | TH-01 | 15 | HIGH | RISK-014 | OA-13; OA-17; OA-22 | ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED |
| ESC-10 | STRIDE | TH-05 | 15 | HIGH | RISK-014; RISK-010 | OA-13; OA-18; OA-22 | ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED |
| ESC-11 | STRIDE | TH-10 | 12 | HIGH | RISK-014; RISK-020 | OA-17; OA-21; OA-22 | ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED |
| ESC-12 | STRIDE | TH-11 | 15 | HIGH | RISK-014; RISK-010 | OA-18; OA-22 | ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED |
| ESC-13 | STRIDE | TH-18 | 12 | HIGH | RISK-022; RISK-020; RISK-018 | OA-13; OA-18; OA-21; OA-22 | ESCALATED_NOT_CLOSED_EXTERNAL_VALIDATION_REQUIRED |

## 8. Compliance roadmap and external evidence gaps

| Compliance category | Items |
| :--- | :--- |
| BATTERY | 2 |
| EMC_MIL_STD_461_STYLE | 13 |
| ENVIRONMENTAL_MIL_STD_810H | 9 |
| FUNCTIONAL_SAFETY_LIFECYCLE | 1 |
| INGRESS_IP67 | 1 |
| MACHINERY_ROBOT_SAFETY | 3 |
| MATERIALS_SUPPLY_CHAIN | 1 |
| PRIVACY | 1 |
| PRODUCT_SECURITY | 1 |
| RADIO_SPECTRUM | 2 |

| Readiness | Items |
| :--- | :--- |
| EXTERNAL_ACTION_REQUIRED | 9 |
| INTERNAL_BASELINE_READY_NOT_CERTIFIED | 24 |
| TAILORED_OUT_DOCUMENTED | 1 |

- Roadmap items: 34; EMC methods from the P2 matrix: 13 (12 planned NOT_EXECUTED, 1 tailored out — RS105); non-EMC items: 21.
- External gaps: 33 (all blocking for operational release); tailored out with documented rationale: 1; certification/compliance claims: 0 (`NO_CERTIFICATION_OR_COMPLIANCE_CLAIM`).
- Full item and gap tables are in `compliance/p10_compliance_roadmap.md`, `data/p10_compliance_roadmap.csv` and `data/p10_external_gaps.csv`. There is **no certification** and **no compliance** claim.

## 9. Assumptions, limitations and NOT_EXECUTED boundary

- No physical prototype, bench, HIL, environmental chamber, EMC chamber, drop/shock/vibration rig, endurance rig, RF test range or field site is available; all 28 P9 physical cards are NOT_EXECUTED and `bench_or_field_evidence=NONE`.
- No ARM cross-compiler or STM32H7 target build exists (`target_build=BLOCKED_NOT_EXECUTED`); all P5/P9 host tests are host-reference only.
- No validated AES-256-GCM link, hardware secure boot, secure element, production key ceremony, backup-domain zeroization, tamper sensor test or penetration test exists; reference stand-ins are not validated.
- FMEA scores are engineering judgments; FTA probabilities are illustrative per-hour allocations, **not field reliability**; STRIDE is a workshop-style reference assessment, not a penetration test.
- The compliance roadmap is a planning baseline; no external test report, certificate, declaration, licence, legal review or regulatory approval exists.
- ECR-0001 remains proposed and unapproved; SRS baseline is unchanged. No risk is closed; all residual escalations remain open.
- Host-reference and host-simulation results never substitute for bench, environmental, EMC, drop, HIL or field evidence; simulation is never labelled as physical evidence.

## 10. Maintenance, review triggers and reproduction

Review this case at every phase gate (P11, P12) and on any change to requirements, architecture, firmware source, payload design, interfaces, suppliers, radio/battery selection, ECR-0001, external test evidence or the risk register. Update the assessment catalog and regenerate; do not edit generated outputs by hand.

```bash
python3 10-safety-security-and-compliance/analysis/run_p10_analysis.py
python3 11-configuration-and-toolchain/scripts/validate_safety.py
python3 -m pytest 11-configuration-and-toolchain/tests/test_safety.py -q
```
