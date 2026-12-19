# P10 Compliance Roadmap and External Gap Register

- **Baseline:** P10 (2026-12-19) — P10-RevA
- **Claim status:** `NO_CERTIFICATION_OR_COMPLIANCE_CLAIM`
- **Release authority:** `NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE`
- **Status:** `HOST_REFERENCE_ASSURANCE_ONLY_NOT_BENCH_CERTIFIED`

## 1. Claim boundary

This roadmap is a **planning and gap-tracking baseline only**. There is **no certification** and **no compliance** claim for any standard, regulation or market. No external laboratory report, certificate, supplier declaration, radio licence, legal opinion, privacy impact assessment or regulatory approval exists; `external_evidence=NONE`, `physical_execution=NOT_EXECUTED`, and no bench/HIL/environmental/EMC/drop/field evidence exists. All certification/compliance claim fields in `data/p10_compliance_roadmap.csv` are `NONE` (claim count 0).

## 2. Roadmap summary

- Total items: 34 across 10 categories.
- EMC items consumed read-only from the P2 applicability matrix: 13 methods (12 planned NOT_EXECUTED, 1 tailored out).
- Non-EMC items from the P10 assessment catalog: 21.
- External gaps: 33 (all blocking for operational release); tailored out with documented rationale: 1.
- Required gap categories present: true (10 required; missing: none).
- EMC matrix SHA-256: `bc44e20e2cf1d250e55052e6ac726bacfb67e02861422c84e7ec0723c5ac77c0`.

| Category | Items |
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

| Project readiness | Items |
| :--- | :--- |
| EXTERNAL_ACTION_REQUIRED | 9 |
| INTERNAL_BASELINE_READY_NOT_CERTIFIED | 24 |
| TAILORED_OUT_DOCUMENTED | 1 |

| Execution status | Items |
| :--- | :--- |
| NOT_APPLICABLE_TAILORED_OUT | 1 |
| NOT_EXECUTED | 33 |

## 3. EMC roadmap from the P2 matrix (13 methods)

All applicable methods are `PLANNED_NOT_EXECUTED`; RS105 is `NOT_APPLICABLE_TAILORED_OUT`. Design controls exist as P2 intent only; no EMC chamber, pre-compliance LISN or RF sweep has been executed. The roadmap items carry owner `Electrical + EMC + V&V`, planned gate `P12`, risk IDs `RISK-008; RISK-020; RISK-024` and open actions `OA-20; OA-21`.

| Item | Requirement / clause | Applicability | Readiness | Execution status | External gap / planned verification |
| :--- | :--- | :--- | :--- | :--- | :--- |
| COMP-EMC-CE102 | CE102 - Conducted emissions, power leads (10 kHz-10 MHz) | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED | External CE102 Conducted emissions, power leads test not executed; planned verification: External EMC chamber / MIL-STD-461G-style CE102 setup on robot and charger; pre-compliance LISN scan planned before chamber. |
| COMP-EMC-CE106 | CE106 - Conducted emissions, antenna port (10 kHz-40 GHz (tailored to radio bands and harmonics)) | Tailored | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED | External CE106 Conducted emissions, antenna port test not executed; planned verification: Supplier radio test report + external conducted spurious test with the final antenna and enclosure. |
| COMP-EMC-CE107 | CE107 - Power-line spikes (Switched transients on DC input (tailored)) | Tailored | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED | External CE107 Power-line spikes test not executed; planned verification: External transient injection on battery/charger port; robot safety functions must remain fail-safe. |
| COMP-EMC-CS101 | CS101 - Conducted susceptibility, power leads (30 Hz-150 kHz) | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED | External CS101 Conducted susceptibility, power leads test not executed; planned verification: External CS101 injection; verify no arming, no release, and safe state preserved. |
| COMP-EMC-CS103 | CS103 - Intermodulation, antenna port (15 kHz-10 GHz (tailored to receiver bands)) | Tailored | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED | External CS103 Intermodulation, antenna port test not executed; planned verification: External two-signal intermodulation test; radio range/link-health degradation log. |
| COMP-EMC-CS114 | CS114 - Conducted susceptibility, bulk cable injection (10 kHz-200 MHz) | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED | External CS114 Conducted susceptibility, bulk cable injection test not executed; planned verification: External CS114 injection on each harness class; verify fail-closed safety behaviour (no release, no unsafe motion). |
| COMP-EMC-CS115 | CS115 - Conducted susceptibility, impulse excitation (Bulk cable injection, impulse) | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED | External CS115 Conducted susceptibility, impulse excitation test not executed; planned verification: External CS115 impulse test; verify no latch pulse, no unauthorised arm, safe state preserved. |
| COMP-EMC-CS116 | CS116 - Conducted susceptibility, damped sinusoidal transients (10 kHz-100 MHz) | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED | External CS116 Conducted susceptibility, damped sinusoidal transients test not executed; planned verification: External CS116 test on power and signal cables; verify watchdog/fault behaviour and no release. |
| COMP-EMC-RE101 | RE101 - Radiated emissions, magnetic field (30 Hz-100 kHz) | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED | External RE101 Radiated emissions, magnetic field test not executed; planned verification: External RE101 measurement at 7 cm and 50 cm planned. |
| COMP-EMC-RE102 | RE102 - Radiated emissions, electric field (10 kHz-18 GHz) | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED | External RE102 Radiated emissions, electric field test not executed; planned verification: Pre-compliance scan then external RE102 in chamber (robot and operator station, all modes). |
| COMP-EMC-RS101 | RS101 - Radiated susceptibility, magnetic field (30 Hz-100 kHz) | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED | External RS101 Radiated susceptibility, magnetic field test not executed; planned verification: External RS101 test; verify pose validity is flagged and failsafe triggers before invalid motion/release. |
| COMP-EMC-RS103 | RS103 - Radiated susceptibility, electric field (9 kHz-18 GHz (tailored)) | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED | External RS103 Radiated susceptibility, electric field test not executed; planned verification: External RS103 sweep in chamber; monitor safety states, payload latch lines, and motor outputs throughout. |
| COMP-EMC-RS105 | RS105 - Radiated susceptibility, transient electromagnetic field (EMP) (Transient electromagnetic field) | Not applicable | TAILORED_OUT_DOCUMENTED | NOT_APPLICABLE_TAILORED_OUT | Tailored out with documented rationale; high-frequency transient robustness covered by CS115/CS116/ESD; revisit only under change control. |

## 4. Non-EMC compliance items (21 items)

These items cover MIL-STD-810H environmental methods (500.6, 501.7, 502.7, 506.6, 507.6, 509.7, 510.7, 514.8, 516.8), IEC 60529 IP67 ingress, UN 38.3 and IEC 62133-2 battery safety, radio/spectrum and privacy (FCC/EU RED, local licence, GDPR/KVKK), machinery/robot safety and functional safety (ISO 12100, ISO 13849-1, EU machinery, IEC 61508), product security (IEC 62443/CRA readiness), and materials/supply chain (RoHS, REACH, WEEE). None is executed.

| Item | Category | Standard / regulation | Requirement / clause | Applicability | Readiness | Execution status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| COMP-ENV-500.6 | ENVIRONMENTAL_MIL_STD_810H | MIL-STD-810H | Method 500.6 - Low Temperature | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED |
| COMP-ENV-501.7 | ENVIRONMENTAL_MIL_STD_810H | MIL-STD-810H | Method 501.7 - High Temperature | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED |
| COMP-ENV-502.7 | ENVIRONMENTAL_MIL_STD_810H | MIL-STD-810H | Method 502.7 - Thermal Shock | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED |
| COMP-ENV-506.6 | ENVIRONMENTAL_MIL_STD_810H | MIL-STD-810H | Method 506.6 - Rain and Blowing Rain | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED |
| COMP-ENV-507.6 | ENVIRONMENTAL_MIL_STD_810H | MIL-STD-810H | Method 507.6 - Humidity | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED |
| COMP-ENV-509.7 | ENVIRONMENTAL_MIL_STD_810H | MIL-STD-810H | Method 509.7 - Salt Fog | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED |
| COMP-ENV-510.7 | ENVIRONMENTAL_MIL_STD_810H | MIL-STD-810H | Method 510.7 - Sand and Dust | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED |
| COMP-ENV-514.8 | ENVIRONMENTAL_MIL_STD_810H | MIL-STD-810H | Method 514.8 - Vibration | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED |
| COMP-ENV-516.8 | ENVIRONMENTAL_MIL_STD_810H | MIL-STD-810H | Method 516.8 - Shock | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED |
| COMP-IP67 | INGRESS_IP67 | IEC 60529 | IP67 - dust-tight enclosure and immersion protection (1 m for 30 min) | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED |
| COMP-BATT-UN383 | BATTERY | UN Manual of Tests and Criteria, Part III, Sub-section 38.3 | Lithium battery transport test summary (T1-T8) | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED |
| COMP-BATT-IEC62133 | BATTERY | IEC 62133-2:2017 | Safety requirements for portable sealed secondary lithium cells and packs (abuse and safety tests) | Applicable | INTERNAL_BASELINE_READY_NOT_CERTIFIED | NOT_EXECUTED |
| COMP-RADIO-RED | RADIO_SPECTRUM | FCC Part 15 / EU Radio Equipment Directive 2014/53/EU (EN 300 328, EN 301 489 as applicable) | Intentional radiator certification and radio/EMC conformity for the selected band and module | Applicable | EXTERNAL_ACTION_REQUIRED | NOT_EXECUTED |
| COMP-RADIO-LICENCE | RADIO_SPECTRUM | Local spectrum authority / operator licence (jurisdiction-dependent) | Site/operator radio licence and duty-cycle/band authorisation | Applicable | EXTERNAL_ACTION_REQUIRED | NOT_EXECUTED |
| COMP-MACH-ISO12100 | MACHINERY_ROBOT_SAFETY | ISO 12100:2010 | Risk assessment and risk reduction process for machinery | Applicable | EXTERNAL_ACTION_REQUIRED | NOT_EXECUTED |
| COMP-MACH-ISO13849 | MACHINERY_ROBOT_SAFETY | ISO 13849-1:2023 | Safety-related parts of control systems - PL/SRTP determination and validation | Applicable | EXTERNAL_ACTION_REQUIRED | NOT_EXECUTED |
| COMP-MACH-EU-MD | MACHINERY_ROBOT_SAFETY | EU Machinery Directive 2006/42/EC / EU Machinery Regulation (EU) 2023/1230 (per placing-on-market date) | Essential health and safety requirements, technical file and CE conformity assessment | Applicable | EXTERNAL_ACTION_REQUIRED | NOT_EXECUTED |
| COMP-FUSA-IEC61508 | FUNCTIONAL_SAFETY_LIFECYCLE | IEC 61508 (parts 1-7) / tailored assurance basis | Safety lifecycle, SIL-target selection and independent assessment basis | Applicable - basis not yet selected | EXTERNAL_ACTION_REQUIRED | NOT_EXECUTED |
| COMP-PRIV-GDPR | PRIVACY | GDPR (EU) 2016/679 / KVKK (Turkey) where applicable | Lawful basis, data minimisation, retention and privacy impact assessment for camera/sensor and site data | Applicable | EXTERNAL_ACTION_REQUIRED | NOT_EXECUTED |
| COMP-SEC-IEC62443 | PRODUCT_SECURITY | IEC 62443 (reference) / EU Cyber Resilience Act readiness | Secure development lifecycle, vulnerability handling, product security documentation and independent assessment | Applicable | EXTERNAL_ACTION_REQUIRED | NOT_EXECUTED |
| COMP-MAT-ROHS | MATERIALS_SUPPLY_CHAIN | RoHS 2011/65/EU, REACH (EC) 1907/2006, WEEE 2012/19/EU | Restricted substances, material declarations, recycling and supplier compliance evidence | Applicable | EXTERNAL_ACTION_REQUIRED | NOT_EXECUTED |

## 5. External gap register (33 gaps)

Every applicable item is `NOT_EXECUTED` and has an explicit external gap; RS105 is tailored out and carries no external gap. All 33 gaps are marked `BLOCKING_FOR_OPERATIONAL_RELEASE` and `NOT_EXECUTED`; full descriptions, standards, risk IDs and source references are in `data/p10_external_gaps.csv`.

| Gap | Item | Category | Execution status | Blocking | Owner | Open actions |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| GAP-01 | COMP-EMC-CE102 | EMC_MIL_STD_461_STYLE | NOT_EXECUTED | true | Electrical + EMC + V&V | OA-20; OA-21 |
| GAP-02 | COMP-EMC-CE106 | EMC_MIL_STD_461_STYLE | NOT_EXECUTED | true | Electrical + EMC + V&V | OA-20; OA-21 |
| GAP-03 | COMP-EMC-CE107 | EMC_MIL_STD_461_STYLE | NOT_EXECUTED | true | Electrical + EMC + V&V | OA-20; OA-21 |
| GAP-04 | COMP-EMC-CS101 | EMC_MIL_STD_461_STYLE | NOT_EXECUTED | true | Electrical + EMC + V&V | OA-20; OA-21 |
| GAP-05 | COMP-EMC-CS103 | EMC_MIL_STD_461_STYLE | NOT_EXECUTED | true | Electrical + EMC + V&V | OA-20; OA-21 |
| GAP-06 | COMP-EMC-CS114 | EMC_MIL_STD_461_STYLE | NOT_EXECUTED | true | Electrical + EMC + V&V | OA-20; OA-21 |
| GAP-07 | COMP-EMC-CS115 | EMC_MIL_STD_461_STYLE | NOT_EXECUTED | true | Electrical + EMC + V&V | OA-20; OA-21 |
| GAP-08 | COMP-EMC-CS116 | EMC_MIL_STD_461_STYLE | NOT_EXECUTED | true | Electrical + EMC + V&V | OA-20; OA-21 |
| GAP-09 | COMP-EMC-RE101 | EMC_MIL_STD_461_STYLE | NOT_EXECUTED | true | Electrical + EMC + V&V | OA-20; OA-21 |
| GAP-10 | COMP-EMC-RE102 | EMC_MIL_STD_461_STYLE | NOT_EXECUTED | true | Electrical + EMC + V&V | OA-20; OA-21 |
| GAP-11 | COMP-EMC-RS101 | EMC_MIL_STD_461_STYLE | NOT_EXECUTED | true | Electrical + EMC + V&V | OA-20; OA-21 |
| GAP-12 | COMP-EMC-RS103 | EMC_MIL_STD_461_STYLE | NOT_EXECUTED | true | Electrical + EMC + V&V | OA-20; OA-21 |
| GAP-13 | COMP-ENV-500.6 | ENVIRONMENTAL_MIL_STD_810H | NOT_EXECUTED | true | Mechanical + V&V | OA-20; OA-21 |
| GAP-14 | COMP-ENV-501.7 | ENVIRONMENTAL_MIL_STD_810H | NOT_EXECUTED | true | Mechanical + V&V | OA-20; OA-21 |
| GAP-15 | COMP-ENV-502.7 | ENVIRONMENTAL_MIL_STD_810H | NOT_EXECUTED | true | Mechanical + V&V | OA-20; OA-21 |
| GAP-16 | COMP-ENV-506.6 | ENVIRONMENTAL_MIL_STD_810H | NOT_EXECUTED | true | Mechanical + V&V | OA-20; OA-21 |
| GAP-17 | COMP-ENV-507.6 | ENVIRONMENTAL_MIL_STD_810H | NOT_EXECUTED | true | Mechanical + V&V | OA-20; OA-21 |
| GAP-18 | COMP-ENV-509.7 | ENVIRONMENTAL_MIL_STD_810H | NOT_EXECUTED | true | Mechanical + V&V | OA-20; OA-21 |
| GAP-19 | COMP-ENV-510.7 | ENVIRONMENTAL_MIL_STD_810H | NOT_EXECUTED | true | Mechanical + V&V | OA-20; OA-21 |
| GAP-20 | COMP-ENV-514.8 | ENVIRONMENTAL_MIL_STD_810H | NOT_EXECUTED | true | Mechanical + V&V | OA-20; OA-21 |
| GAP-21 | COMP-ENV-516.8 | ENVIRONMENTAL_MIL_STD_810H | NOT_EXECUTED | true | Mechanical + V&V | OA-20; OA-21 |
| GAP-22 | COMP-IP67 | INGRESS_IP67 | NOT_EXECUTED | true | Mechanical + Manufacturing + V&V | OA-07; OA-20; OA-21 |
| GAP-23 | COMP-BATT-UN383 | BATTERY | NOT_EXECUTED | true | Power + Safety + V&V | OA-02; OA-04; OA-20; OA-21 |
| GAP-24 | COMP-BATT-IEC62133 | BATTERY | NOT_EXECUTED | true | Power + Safety + V&V | OA-02; OA-04; OA-09; OA-20; OA-21 |
| GAP-25 | COMP-RADIO-RED | RADIO_SPECTRUM | NOT_EXECUTED | true | Comms + Compliance | OA-17; OA-21 |
| GAP-26 | COMP-RADIO-LICENCE | RADIO_SPECTRUM | NOT_EXECUTED | true | Compliance + Operations | OA-17; OA-21 |
| GAP-27 | COMP-MACH-ISO12100 | MACHINERY_ROBOT_SAFETY | NOT_EXECUTED | true | Safety + Systems | OA-21; OA-22 |
| GAP-28 | COMP-MACH-ISO13849 | MACHINERY_ROBOT_SAFETY | NOT_EXECUTED | true | Safety + Controls | OA-20; OA-22 |
| GAP-29 | COMP-MACH-EU-MD | MACHINERY_ROBOT_SAFETY | NOT_EXECUTED | true | Compliance + Systems | OA-21 |
| GAP-30 | COMP-FUSA-IEC61508 | FUNCTIONAL_SAFETY_LIFECYCLE | NOT_EXECUTED | true | Safety + Systems | OA-22 |
| GAP-31 | COMP-PRIV-GDPR | PRIVACY | NOT_EXECUTED | true | Compliance + Security | OA-21 |
| GAP-32 | COMP-SEC-IEC62443 | PRODUCT_SECURITY | NOT_EXECUTED | true | Security + Compliance | OA-13; OA-18; OA-21; OA-22 |
| GAP-33 | COMP-MAT-ROHS | MATERIALS_SUPPLY_CHAIN | NOT_EXECUTED | true | Supply Chain + Compliance | OA-02; OA-21 |

## 6. EMC tailoring rationale (RS105)

RS105 is tailored out (`NOT_APPLICABLE_TAILORED_OUT`) with documented rationale: Tailored out with documented rationale; high-frequency transient robustness covered by CS115/CS116/ESD; revisit only under change control.

## 7. Ownership, planned gates and external actions

- Every item is owned, has a planned gate of `P12` (external validation readiness) and maps to risk-register IDs and open actions OA-01..OA-22.
- Primary external actions: qualified EMC chamber and pre-compliance scan (OA-11, OA-20); environmental and IP67 chamber tests (OA-07, OA-20); UN 38.3 / IEC 62133-2 cell and pack testing (OA-04, OA-09, OA-20); radio module selection/certification and spectrum/privacy/legal review (OA-17, OA-21); machinery, functional-safety and supplier material declarations (OA-02, OA-21, OA-22); independent safety/security case review and residual-risk acceptance (OA-22).
- No external evidence is available in this environment; all 33 gaps remain open and block operational release.

## 8. Reproduce and limitations

Generated deterministically from `data/p10_assessment_catalog.json`, `data/p10_parameters.json` and the P2 EMC matrix; validator recomputes EMC/tailored/gap counts and regenerates in a temporary copy.

```bash
python3 10-safety-security-and-compliance/analysis/run_p10_analysis.py
python3 11-configuration-and-toolchain/scripts/validate_safety.py
```

Limitations: standards applicability is not legally confirmed; no notified-body, test-house or supplier engagement exists; no bench or field evidence exists; no certification or compliance claim is made.
