# P12 — External Validation Readiness

- **Status:** Complete at planning-reference level (2026-12-19), revision P12-RevA
- **Overall:** `PASS_HOST_REFERENCE`
- **Status:** `HOST_REFERENCE_PLANNING_ONLY_NOT_EXECUTED`
- **Disposition:** `EXTERNAL_VALIDATION_READINESS_PACKAGE_COMPLETE_EXECUTION_BLOCKED`
- **Claim status:** `NO_CERTIFICATION_OR_COMPLIANCE_CLAIM`
- **Release authority:** `NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE`
- **Purpose:** Campaign dossiers for HIL, bench, environmental, EMC, drop and field tests; target toolchain/qualification plan (CAD/FEA/slicer, ARM toolchain, HIL, physics simulation, EMC chamber, environmental, battery, crypto and human-factors/independent review); security remediation roadmap; regulatory/partner/insurance action tracker; fail-closed readiness gates and PRR input.
- **Exit criterion:** External actions planned, traceable to P9–P11, and ready for partner/authority execution; zero external executions claimed; disposition states execution blocked.

## Honesty boundary

All P12 outputs are deterministic planning evidence only. Every campaign stays `PLANNED_NOT_EXECUTED`, every action stays unexecuted, external evidence is `NONE`, and `bench_or_field_evidence=NONE`: no HIL, bench, environmental, EMC, drop, field, target-build, battery-abuse, cryptographic-validation, penetration-test or certification evidence exists. No certification, compliance, production or operational-release claim is made, and operational release is not authorized.

The P5 single placement gate in `05-embedded-control-and-avionics/firmware/src/payload_gate.c` remains the only release path and the sole caller of latch and cell energy (9 call sites). P12 adds no release command, no second release path and no excluded interface.

## Scope boundary

This phase preserves the civil/industrial scope fixed in [ADR-0001](../00-program-management/decisions/ADR-0001-product-scope-and-safety-boundary.md) and the visible, recoverable marker payload with a single fail-closed placement gate in [ADR-0002](../00-program-management/decisions/ADR-0002-visible-recoverable-marker-payload.md). No mine, explosive, incendiary, pyrotechnic actuator, hidden or injury-causing debris, weapon, effector, targeting/engagement function, covert placement, destructive anti-tamper, or second release path may be added in this phase.

## Generated outputs

| Area | Outputs |
| :--- | :--- |
| Campaign dossiers | `data/p12_campaign_plan.csv` (28 rows), `data/p12_campaign_readiness.json`, `plots/p12_campaign_coverage.svg` |
| Toolchain plan | `data/p12_toolchain_plan.csv` (12 items) |
| Security roadmap | `data/p12_security_roadmap.csv` (11 actions) |
| Regulatory tracker | `data/p12_regulatory_actions.csv` (16 actions covering 33 external gaps) |
| Readiness | `data/p12_readiness_gates.csv` (10 gates), `data/p12_readiness_evaluation.json` (22 checks), `readiness/p12_readiness_report.md`, `plots/p12_readiness_gates.svg` |
| Action overview | `plots/p12_external_action_status.svg` |
| Boundary and provenance | `data/p12_boundary_scan.json` (14 checks), `data/p12_artifact_index.csv`, `data/p12_provenance.json`, `release/p12_release_manifest.json`, `verification/p12_external_validation_report.md` |
| Evidence summary | `../12-results-and-evidence/p12/p12_external_validation_summary.md` |

## Verified results

- **Campaign dossiers:** 28 planned campaigns, 0 executed, 0 execution claims, one per P9 `NOT_EXECUTED` physical card (HIL 5, BENCH 8, ENVIRONMENTAL 4, EMC 3, DROP 2, FIELD 6). Every dossier records facility, article, instrumentation, personnel, approvals, data package, entry/exit/abort criteria, dependencies, risk IDs, linked external gaps and linked toolchain items. All 28 remain `PLANNED_NOT_EXECUTED` / `EXECUTION_BLOCKED_EXTERNAL`.
- **Toolchain plan:** 12 items (TC-01..TC-12), 0 executed: full 3-D CAD, FEA correlation, slicer/material coupons, ARM target build/timing, target coverage and second analyser, HIL bench, physics-engine/ROS 2 simulation, EMC chamber, environmental/IP67/drop rigs, battery qualification, validated crypto/secure element/penetration test, and human-factors/independent safety review.
- **Security roadmap:** 11 actions, 0 implemented, covering **18/18** P10 STRIDE threats including the 5 residual HIGH threats (TH-01, TH-05, TH-10, TH-11, TH-18) and all 18 threats that require external validation.
- **Regulatory, partner and insurance tracker:** 16 actions = 10 gap-domain actions covering **33/33** P10 external gaps exactly once + 6 programme actions (independent review, partner/facility/insurance, operator training, supply-chain scale-up, authority engagement, campaign execution); 0 completed.
- **Readiness gates:** 10 gates = 5 `PLANNING_COMPLETE_EXECUTION_BLOCKED` (G1–G5), 3 `PASS_REFERENCE` (G6–G8), 2 `BLOCKED_EXTERNAL` (G9–G10); the 22-check planning evaluation passes with `external_validation_executed=false`.
- **Boundary audit:** 14/14 checks pass, 0 forbidden identifier hits in the P12 sources and 40 firmware files, `payload_gate.c` sole latch/cell caller with 9 call sites, 0 direct energy calls in P12 sources, consumed P10/P11 boundary snapshots pass, 28 physical cards remain `NOT_EXECUTED` and 28 host cards are executed.
- **Artifact index and provenance:** P0–P11 artifact index with SHA-256 hashes and per-phase digests, all-false release manifest, provenance for parameters, catalogue, generator, inputs and outputs with no timestamps, Python version, platform or git state.

## Reproduce

```bash
cd stage-2/02-biomimetic-marker-robot
python3 14-external-validation-readiness/analysis/run_p12_analysis.py
python3 11-configuration-and-toolchain/scripts/validate_external_validation.py
python3 -m pytest 11-configuration-and-toolchain/tests/test_external_validation.py -q

# Shortcut for the same regeneration, validation and P12 test slice
make p12-check
```

## Limitations and external actions

P12 is a planning package, not external validation. No HIL, bench, environmental chamber, EMC chamber, drop, shock, vibration, endurance, RF, battery abuse, cryptographic-validation, penetration, field, target-build, certification or compliance test was executed. All 28 campaigns, 12 toolchain items, 11 security actions and 16 regulatory actions remain open and blocked by missing hardware, facilities, qualified tools, trained personnel, approvals, insurance or industry/authority partners. The production/qualification readiness review (PRR) input is therefore empty. Simulation and host-reference results are never labelled as physical evidence; no bench, environmental, EMC, drop or field evidence is claimed until executed and recorded with article serial, facility, procedure, date, operator and result. No certification, compliance, production or operational-release claim is made; the P5 single placement gate remains the only release path.
