# P10 Release Checklist, Disposition and Manifest

- **Baseline:** P10 (2026-12-19) — P10-RevA
- **Status:** `HOST_REFERENCE_ASSURANCE_ONLY_NOT_BENCH_CERTIFIED`
- **Disposition:** `REFERENCE_BASELINE_COMPLETE_WITH_EXTERNAL_GAPS`
- **Overall:** `PASS_HOST_REFERENCE`
- **Release authority:** `NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE`
- **operational_release_authorized=false**, **release_approved=false**, **certification_claimed=false**, **compliance_claimed=false**

## 1. Disposition and authority

The reference assurance baseline is `REFERENCE_BASELINE_COMPLETE_WITH_EXTERNAL_GAPS` with overall host-reference result `PASS_HOST_REFERENCE`. The release authority remains `NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE`: this package is advisory only to the P5 single fail-closed placement gate and does **not** authorize operational release, production, field use, certification or compliance. There is **no operational release** and no external evidence (`external_evidence=NONE`, `physical_execution=NOT_EXECUTED`, `bench_or_field_evidence=NONE`). All 28 P9 physical cards remain NOT_EXECUTED and all 92 P9 requirements remain verification closure OPEN.

## 2. Release checklist results (18 items)

| Checklist status | Items |
| :--- | :--- |
| PASS_HOST_REFERENCE | 3 |
| PASS_WITH_LIMITATION | 6 |
| EXTERNAL_ACTION_REQUIRED | 5 |
| BLOCKED_NOT_EXECUTED | 4 |
| Blocking for operational release (true / false) | 9 / 9 |

| Item | Category | Requirement | Status | Blocking | Computed result | Limitation | Open actions |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| REL-01 | BOUNDARY_AND_SCOPE | Boundary audit passes with zero forbidden identifier hits, sole placement-gate caller and preserved advisory-only authority | PASS_HOST_REFERENCE | false | boundary checks 10/10 pass; forbidden_identifier_hits=0; sole caller=05-embedded-control-and-avionics/firmware/src/payload_gate.c; call_sites=9; firmware_files=40 | Host-reference repository scan only; does not replace independent external audit. | OA-20; OA-22 |
| REL-02 | SAFETY_CASE | All 23 P1 safety requirements are traced in the reference safety/security case and coverage records | PASS_HOST_REFERENCE | false | FMEA links 23/23; FTA links 12; STRIDE links 10; P10 assurance evidence 23/23 | Trace maps host-reference evidence; 92/92 P9 requirements remain verification closure OPEN. | OA-20; OA-22 |
| REL-03 | SAFETY_CASE | FMEA covers all 23 safety requirements with initial/residual RPN and escalated residual HIGH/CRITICAL modes | PASS_WITH_LIMITATION | false | modes=23; all_23_saf_covered=true; initial_critical=4; residual_critical=0; residual_high=8; escalated=8 | Scores and controls are engineering judgment on host-reference controls, not external risk-assessment validation. | OA-20; OA-22 |
| REL-04 | SAFETY_CASE | FTA trees are solved exactly with minimal cut sets, no single-order cut sets and Birnbaum/Fussell-Vesely importance | PASS_WITH_LIMITATION | false | trees=2; cut_sets=12; min_order=2; single_order=0; max_top_probability_per_hour=6.040894e-08 | Exact Boolean solution over illustrative per-hour allocations; not field reliability and no common-cause modelling. | OA-20; OA-22 |
| REL-05 | SECURITY_CASE | STRIDE threat model covers all six categories with residual scoring and escalation of residual HIGH/CRITICAL threats | PASS_WITH_LIMITATION | false | threats=18; categories=6 (3 each=true); residual_high=5; residual_critical=0; escalated=5; external_validation_required=18 | Workshop-style threat model; no penetration test and cryptographic/secure-boot stand-ins are not validated. | OA-13; OA-18; OA-22 |
| REL-06 | SECURITY_CASE | Validated cryptographic link, secure boot/update and hardware key/tamper implementation with external security assessment | EXTERNAL_ACTION_REQUIRED | true | P8 reference signature stand-in REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED; keyed-tag stand-in REFERENCE_KEYED_TAG_STANDIN_NOT_AES_GCM; crypto_validation=false; no hardware secure boot, secure element or penetration test | Reference signature and keyed-tag stand-ins are not validated cryptography; no target bootloader, secure element or penetration test. | OA-13; OA-18; OA-22 |
| REL-07 | VERIFICATION | STM32H7 target build, target timing evidence and HIL gate co-simulation executed | BLOCKED_NOT_EXECUTED | true | SIL target build=BLOCKED_NOT_EXECUTED; P9 HIL-01..HIL-05 NOT_EXECUTED; no ARM target toolchain available | No ARM cross-compiler, STM32H7 target build, target timing or HIL bench available. | OA-12; OA-14; OA-20 |
| REL-08 | VERIFICATION | All 28 physical test cards (HIL, BENCH, ENVIRONMENTAL, EMC, DROP, FIELD) executed with records | BLOCKED_NOT_EXECUTED | true | P9 test cards: 28 physical NOT_EXECUTED of 56; host executed=28; bench_or_field_evidence=NONE | No prototype, bench, HIL, chamber, drop rig, EMC chamber or field site available. | OA-20 |
| REL-09 | COMPLIANCE | External MIL-STD-810H environmental and IEC 60529 IP67 test evidence available | BLOCKED_NOT_EXECUTED | true | MIL-STD-810H and IEC 60529 IP67 items=10; NOT_EXECUTED=10; executed=0 | External environmental chamber and ingress test facilities not available. | OA-07; OA-20; OA-21 |
| REL-10 | COMPLIANCE | External MIL-STD-461-style EMC emissions and immunity tests executed (12 planned methods; RS105 tailoring documented) | BLOCKED_NOT_EXECUTED | true | EMC methods=13; planned NOT_EXECUTED=12; tailored_out=1; executed=0 | External EMC chamber and pre-compliance scan not executed; RS105 tailored out. | OA-11; OA-20; OA-21 |
| REL-11 | COMPLIANCE | UN 38.3 transport test summary and IEC 62133-2 cell/pack safety evidence available | EXTERNAL_ACTION_REQUIRED | true | BATTERY items=2; NOT_EXECUTED=2; no cell/pack sample selected; UN 38.3 and IEC 62133-2 reports unavailable | No cell/pack sample selected; UN 38.3 and IEC 62133-2 test reports unavailable. | OA-04; OA-09; OA-20; OA-21 |
| REL-12 | COMPLIANCE | Radio module certification, spectrum/site licence, privacy impact assessment and legal review complete | EXTERNAL_ACTION_REQUIRED | true | RADIO_SPECTRUM and PRIVACY items=3; NOT_EXECUTED=3; no radio module, jurisdiction or privacy impact assessment selected | No radio module, jurisdiction or legal review selected; privacy impact assessment not executed. | OA-17; OA-21 |
| REL-13 | COMPLIANCE | Machinery risk assessment, PL/SRTP determination, safety lifecycle basis, conformity review and supplier material declarations complete | EXTERNAL_ACTION_REQUIRED | true | machinery/functional-safety/materials items=5; NOT_EXECUTED=5; no external risk assessment, PL/SRTP determination, safety lifecycle assessment or supplier declarations | No external machinery risk assessment, PL/SRTP determination, safety lifecycle assessment or supplier declarations. | OA-02; OA-21; OA-22 |
| REL-14 | COMPLIANCE | Compliance roadmap spans all required categories with explicit external gaps and zero certification/compliance claims | PASS_WITH_LIMITATION | false | items=34; categories=10; required_categories_present=true; external_gaps=33; tailored_out=1; claim_count=0; no_certification_or_compliance_claim=true | Roadmap is a planning baseline only; 33 external gaps remain open and no certification/compliance is claimed. | OA-21 |
| REL-15 | RISK | All residual HIGH/CRITICAL FMEA and STRIDE items are escalated to risk-register IDs and open actions | PASS_HOST_REFERENCE | false | escalations=13 (fmea=8, stride=5); residual_high=13; residual_critical=0; all_fields_present=true; not_closed=true | Escalation records open risks/actions; no residual risk is formally accepted and no external validation exists. | OA-21; OA-22 |
| REL-16 | RELEASE | Release manifest indexes all P0-P9 phase artifacts with SHA-256 hashes, sizes and phase digests | PASS_WITH_LIMITATION | false | artifact_index_entries=260; total_bytes=4131443; phase_digests=10; index_digest=370f776bc4c8757c...; manifest_sha256=d4efb8b84b0a6e47... | Index covers P0-P9 phase artifacts only; P10 package, top-level docs and toolchain are outside the index. | OA-20; OA-22 |
| REL-17 | RELEASE | Provenance records input/output hashes and deterministic regeneration in a temporary copy matches every output byte-for-byte | PASS_WITH_LIMITATION | false | deterministic stdlib generator writes no timestamps or platform state; provenance records SHA-256 of parameters, catalog, generator, 13 other inputs and every output; validator regenerates in a temporary copy and requires byte-identical outputs | Deterministic regeneration verified on host only; target-toolchain reproducibility is not verified. | OA-20; OA-22 |
| REL-18 | RELEASE | Operational release approved with all external evidence, residual-risk acceptance and regulatory/partner sign-off | EXTERNAL_ACTION_REQUIRED | true | operational_release_authorized=false; release_approved=false; certification_claimed=false; compliance_claimed=false; external_gaps=33; external_evidence=NONE; residual risks open | Operational release, production and external approvals are not granted. | OA-20; OA-21; OA-22 |

Rule evaluation is deterministic and recomputed by `11-configuration-and-toolchain/scripts/validate_safety.py`; evidence and computed results are also in `data/p10_release_checklist.csv`.

## 3. Blocking items and external actions

9 checklist items are blocking for operational release (5 EXTERNAL_ACTION_REQUIRED + 4 BLOCKED_NOT_EXECUTED). The remaining 9 items pass at host-reference scope with recorded limitations. Operational release (REL-18) requires external evidence, independent safety/security review and residual-risk acceptance that do not exist.

| Item | Rule | Status | Requirement | Open actions | Risk IDs |
| :--- | :--- | :--- | :--- | :--- | :--- |
| REL-06 | crypto_and_secure_boot_external | EXTERNAL_ACTION_REQUIRED | Validated cryptographic link, secure boot/update and hardware key/tamper implementation with external security assessment | OA-13; OA-18; OA-22 | RISK-014; RISK-010 |
| REL-07 | target_build_and_hil | BLOCKED_NOT_EXECUTED | STM32H7 target build, target timing evidence and HIL gate co-simulation executed | OA-12; OA-14; OA-20 | RISK-018; RISK-010; RISK-019 |
| REL-08 | physical_test_cards | BLOCKED_NOT_EXECUTED | All 28 physical test cards (HIL, BENCH, ENVIRONMENTAL, EMC, DROP, FIELD) executed with records | OA-20 | RISK-019; RISK-008; RISK-015; RISK-021; RISK-004 |
| REL-09 | environmental_ip67_tests | BLOCKED_NOT_EXECUTED | External MIL-STD-810H environmental and IEC 60529 IP67 test evidence available | OA-07; OA-20; OA-21 | RISK-015; RISK-019; RISK-025; RISK-030 |
| REL-10 | emc_tests | BLOCKED_NOT_EXECUTED | External MIL-STD-461-style EMC emissions and immunity tests executed (12 planned methods; RS105 tailoring documented) | OA-11; OA-20; OA-21 | RISK-008; RISK-018; RISK-020 |
| REL-11 | battery_transport_safety | EXTERNAL_ACTION_REQUIRED | UN 38.3 transport test summary and IEC 62133-2 cell/pack safety evidence available | OA-04; OA-09; OA-20; OA-21 | RISK-007; RISK-032; RISK-019 |
| REL-12 | radio_spectrum_privacy_legal | EXTERNAL_ACTION_REQUIRED | Radio module certification, spectrum/site licence, privacy impact assessment and legal review complete | OA-17; OA-21 | RISK-020; RISK-014 |
| REL-13 | machinery_functional_safety_standards | EXTERNAL_ACTION_REQUIRED | Machinery risk assessment, PL/SRTP determination, safety lifecycle basis, conformity review and supplier material declarations complete | OA-02; OA-21; OA-22 | RISK-024; RISK-020; RISK-016 |
| REL-18 | operational_release_authorization | EXTERNAL_ACTION_REQUIRED | Operational release approved with all external evidence, residual-risk acceptance and regulatory/partner sign-off | OA-20; OA-21; OA-22 | RISK-019; RISK-020; RISK-024 |

## 4. Release manifest and P0-P9 artifact hashes (244 entries)

The release manifest is `release/p10_release_manifest.json` (SHA-256 `d4efb8b84b0a6e47abe22880215f19075a391096ba84925640ccf28e3d2aa75a`). It indexes 260 P0–P9 phase artifacts (4131443 bytes) with SHA-256 hashes and per-phase digests in `data/p10_artifact_index.csv` (SHA-256 `6c473ead193a6e33101e13ac0b2a880fb9325cd96f88e4ef8f6618adfc99cdfc`; index digest `370f776bc4c8757cfcff6e601d436dda5a6407acbba7e066427ef1deb070b8a3`). Scope note: P0-P9 phase artifacts only; top-level programme docs, P10 package and toolchain scripts are outside the P0-P9 artifact index. Allowed extensions: .md, .csv, .json, .svg, .py, .c, .h, .stl. Excluded path parts: __pycache__, .pytest_cache, .mypy_cache, .ruff_cache, build, .git.

| Phase | Entries | Total bytes | SHA-256 digest |
| :--- | :--- | :--- | :--- |
| 00-program-management | 11 | 183612 | bee9b31afc2d96e6a212991065e6300894304677a8faae05b0e19403b2c93fcc |
| 01-requirements | 7 | 117130 | ec6dcc7461f4e9a93d4e0f9bb554276febad8a93b32dd1af2f6d7d4a696a20f7 |
| 02-architecture | 19 | 265819 | 29b2ace41a57042f49e07525364f56802cd040a6dc3c4b939cba0464c4ed7e37 |
| 03-mechanical-design-and-manufacturing | 51 | 687063 | 6178c861cc100da96b0d66aaedb93828f04419c65b808d4bc8adf77e4bc717f7 |
| 04-power-and-energy | 18 | 166779 | 2e88b57082561e589a5c8d9975e69c29367d35b2f479d64afc17e7a9f6305ae2 |
| 05-embedded-control-and-avionics | 63 | 508875 | 49ffd824447b5c52543fdee5f9f9edb0bbdc08c0cfdc90b522e126940498a928 |
| 06-perception-and-autonomy | 20 | 220579 | 966bc33e45f29b9e9faebd4e749ebbd17282eb7a78f10c57decb8e3a4f1a7f52 |
| 07-mission-comms-and-hmi | 21 | 258758 | 0ff48a2c58485c957efbea66f8f4a301548e63708494cb473223544e0f20de24 |
| 08-payload-and-cyber-security | 27 | 728499 | 15257c16949b88945850d0852be1fb4c4578a0813626d2312cbac60a0107de9c |
| 09-verification-and-validation | 23 | 994329 | f1913f179830c6997f24ca6166de63e22a3a457692fc6e5533d06c7f80479c13 |

| Referenced baseline | SHA-256 |
| :--- | :--- |
| 02-architecture/emc/emc_applicability_matrix.csv | bc44e20e2cf1d250e55052e6ac726bacfb67e02861422c84e7ec0723c5ac77c0 |
| 08-payload-and-cyber-security/data/p8_analysis_results.json | 76fd2409e1d17f670478dc975904bbeb70c1a674d7267fce6a76b616827bb205 |
| 08-payload-and-cyber-security/data/p8_boundary_audit.json | 49360dbc3e5009bfc989bfa5b8e382c78935560f9972ff75587a277f0e87d166 |
| 09-verification-and-validation/data/p9_analysis_results.json | 2ea6e3df3bfd9d55497c21da9c4825514b3458c3d7efeb42a65dd19902afe0ba |
| 09-verification-and-validation/data/p9_requirement_coverage.csv | 22f99e4265bfde8f502a6f54c1ca4c3bd583214fdafa608617070d037166e518 |
| 09-verification-and-validation/data/p9_boundary_scan.json | ea8f75d66db545f8067f9a5e348234bdfbef7df7b09a1b4597d989447a7e2130 |

The manifest keeps `operational_release_authorized=false`, `release_approved=false`, `certification_claimed=false` and `compliance_claimed=false`; manifest summary counts match the P10 data files (FMEA 23 modes, FTA 12 cut sets, STRIDE 18 threats, compliance 34 items, external gaps 33, escalations 13).

## 5. Provenance and deterministic regeneration

`data/p10_provenance.json` records SHA-256 hashes for the parameters, assessment catalog, generator script, all inputs (P1/P2/P6/P7/P8/P9 artifacts and risk register) and every generated P10 output, together with the algorithms and boundary statement. The generator writes no timestamps, hostnames, platform details or git state. The validator copies the project to a temporary directory, reruns `analysis/run_p10_analysis.py`, requires the expected summary line and compares every generated data, plot, report and summary byte-for-byte; any mismatch fails validation. Determinism is verified on the host only; target-toolchain reproducibility is not verified.

## 6. What this baseline does not authorize

- No operational release, field deployment, pilot use, production or customer delivery (`operational_release_authorized=false`, `release_approved=false`).
- No certification, compliance, CE marking, FCC/radio approval, UN 38.3/IEC 62133-2 battery qualification, IP67 or MIL-STD-810H/461 qualification (`certification_claimed=false`, `compliance_claimed=false`).
- No bench, HIL, environmental, EMC, drop, shock, vibration, endurance, RF, penetration or field evidence; no physical card execution (`NOT_EXECUTED`).
- No ARM target build, target timing measurement, cryptographic validation, secure boot, secure element or backup-domain zeroization evidence.
- No formal residual-risk acceptance; all 13 residual HIGH/CRITICAL items remain escalated and open.

## 7. Reproduce

```bash
python3 10-safety-security-and-compliance/analysis/run_p10_analysis.py
python3 11-configuration-and-toolchain/scripts/validate_safety.py
python3 -m pytest 11-configuration-and-toolchain/tests/test_safety.py -q
```
