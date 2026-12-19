# P8 Simulation Report, Provenance and Limitations

- **Baseline:** P8 (2026-12-19), revision P8-RevA
- **Status:** Host-reference and host-simulation only — deterministic stdlib Python models and closed-form calculations; not hardware validation, not a validated cryptographic implementation, not bench evidence
- **Related:** [P8 README](../README.md), [Cassette and release gate](../payload/cassette_and_release_gate.md), [Retention and inverted release](../payload/retention_and_inverted_release.md), [Anti-tamper zeroization and safe lock](../security/anti_tamper_zeroization_safe_lock.md), [Secure boot, update and key management](../security/secure_boot_update_and_key_management.md), [SBOM reference](../security/sbom.md), [Payload recovery](../procedures/payload_recovery_and_return_to_service.md), [`p8_scenario_matrix.csv`](../data/p8_scenario_matrix.csv)

## 1. Determinism and provenance

The generator [`analysis/run_p8_analysis.py`](../analysis/run_p8_analysis.py) is Python 3.10–3.12 standard-library only (no numpy, scipy, plotting library, crypto library or target toolchain) and deterministic: every scenario seed is fixed in [`p8_parameters.json`](../data/p8_parameters.json) and all stochastic inputs are seeded generators. The results JSON records `inputs.parameters_sha256` and `inputs.analysis_script_sha256`. The P8 validator rejects stale hashes, regenerates in a temporary copy and byte-compares every committed `data/` and `plots/` file, and independently recomputes gate transition invariants, retention/orientation energy balances, tamper row states, secure-boot decisions, key-lifecycle rows, SBOM inventory, recovery sums, scenario matrix, traceability and boundary scans.

Seeds: gate PG1–PG6 = 801–806; retention RET1–RET2 = 807–808; tamper TM1–TM4 = 811–814; secure boot SB1–SB8 = 821–828; keys KM1–KM3 = 831–833; SBOM1 = 841; recovery REC1–REC2 = 851–852; boundary BA1 = 861. All **27/27** scenarios pass their thresholds. The generator and validator are **host-reference** tools; they are not compiled into firmware and are not deployed to the robot.

## 2. Scenario matrix (27 rows)

| Domain | Scenario | Threshold | Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| Gate | `PG1_nominal_single_release` | One one-hot pulse; release_count 1; cell latched out; same-cell re-arm denied; alternate cell requires fresh arm | Cell 2 mask 0x04; release_count 1; same-cell re-arm `DENIED`/`SITE_GUARD`; alternate cell 5 released; final release_count 2 (mask 0x24/36) | PASS |
| Gate | `PG2_release_interlock_negative_matrix` | All 11 release interlocks + stale inputs fail closed with zero actuator energy | 12/12 negative cases fail closed (11 interlocks + stale input) | PASS |
| Gate | `PG3_arm_and_site_guard_negative_matrix` | All arm and site guard negatives deny with no new actuator energy | 29/29 fail closed (17 arm, 12 site) | PASS |
| Gate | `PG4_approval_and_ready_negative_matrix` | Every negative fails closed; 29.999 s positive control reaches `RELEASE_READY` without actuation | 14/14 pass (13 negative, 1 positive control) | PASS |
| Gate | `PG5_confirmation_fault_latch_and_service_reset` | Faults latch `FAULT_LOCKED` with no release; service reset requires confirmed reset and arm switch SAFE | 7/7 pass; service reset gated by arm switch SAFE | PASS |
| Gate | `PG6_one_hot_claim_all_cells` | 8/8 one-hot pulses; release_count 8; latch-out 0xFF; further release denied | 8/8 one-hot; release_count 8; latched_out_mask 0xFF | PASS |
| Retention | `RET1_retention_and_actuation_margins` | Safety factor ≥2.0; positive actuation force; stored energy ≤0.05 J; pulse energy ≤2.5 J | SF 13.48 (min protrusion 8.99); vibration SF 40.44; actuation 0.400 N margin 0.80; stored 0.050 J; pulse 2.50 J | PASS |
| Retention | `RET2_inverted_orientation_and_recoil` | Positive exit energy and exit time ≤2.0 s in all orientations; body recoil ≤0.05 m/s | Inverted 0.269 m/s / 0.186 s; nominal 0.750 m/s / 0.067 s; downward 1.026 m/s / 0.049 s; recoil 0.0248 m/s | PASS |
| Tamper | `TM1_seal_break_safe_locked` | `FAULT_LOCKED`; keys zeroized ≤1.0 s; safe lock ≤1.0 s; no release; service reset keeps keys zeroized; arm denied until re-provisioned | Keys zeroized; safe lock 0.1 s (model); zeroize 0.2 s (model); reset → `SAFE_LOCKED`; re-provision restores arm | PASS |
| Tamper | `TM2_tamper_armed_and_approval` | All three armed-window phases → `FAULT_LOCKED` / keys zeroized / rail off / drivers off / release_count 0 | 3/3 phases fail closed; keys zeroized in all | PASS |
| Tamper | `TM3_tamper_during_active_pulse` | `FAULT_LOCKED` / TAMPER / rail off / active mask 0 / keys zeroized / release_count 0 / no latch-out | Pulse 0x04 before tamper; after `FAULT_LOCKED`; active 0; release_count 0; keys zeroized | PASS |
| Tamper | `TM4_tamper_persistence_service_reset` | Tamper present or arm switch ARMED rejects reset; safe reset clears fault only; re-provisioning restores arm | Tamper-present reset → `FAULT_LOCKED`; armed reset → `FAULT_LOCKED`; safe reset → `SAFE_LOCKED`; arm after reset → `DENIED`; re-provision arm | PASS |
| Secure boot | `SB1_valid_image_boot` | Valid hash, signature, active key, version ≥floor → accepted and boot staging slot | Accepted; boot slot B | PASS |
| Secure boot | `SB2_corrupt_image_hash` | Hash mismatch → rejected; boot previous known-good slot | `REJECTED`; `HASH_MISMATCH`; fallback A | PASS |
| Secure boot | `SB3_invalid_signature` | Invalid signature → rejected; boot previous known-good slot | `REJECTED`; `INVALID_SIGNATURE`; fallback A | PASS |
| Secure boot | `SB4_rollback_version` | Version < rollback floor → `ROLLBACK_REJECTED`; boot previous slot | `REJECTED`; `ROLLBACK_REJECTED`; floor 3 | PASS |
| Secure boot | `SB5_revoked_signing_key` | Key in revoked list → `REVOKED_KEY_REJECTED`; boot previous slot | `REJECTED`; `REVOKED_KEY_REJECTED`; active key `update-key-1` | PASS |
| Secure boot | `SB6_interrupted_update_ab_fallback` | Partial staging slot fails hash; intact previous slot boots | `REJECTED`; fallback boots slot A | PASS |
| Secure boot | `SB7_signed_key_rotation_envelope` | Envelope verifies with active key; new-key image boots; old-key image rejected after revocation | New key accepted; old key revoked | PASS |
| Secure boot | `SB8_unsigned_recovery_path` | Unsigned/debug rejected; signed recovery accepted only in `SAFE_LOCKED_RECOVERY` | Unsigned rejected; debug rejected; signed mode `SAFE_LOCKED_RECOVERY` | PASS |
| Keys | `KM1_key_lifecycle_transitions` | All lifecycle transitions accepted as specified; revoked/zeroized use denied; plaintext export/debug/test bypass denied | 52/52 events pass across 4 slots; prohibited operations rejected | PASS |
| Keys | `KM2_key_slots_and_zeroization` | 192 bytes zeroized and verified; model zeroization latency ≤1.0 s | 192 bytes zeroized; all zero; model latency 0.2 s ≤1.0 s | PASS |
| Keys | `KM3_key_rotation_epoch_and_revocation` | 50/50 current epoch accepted; stale epoch/revoked/zeroized rejected; reference stand-in not AES-256-GCM validation | 50/50 epoch 2 frames; stale/revoked/zeroized rejected; `REFERENCE_KEYED_TAG_STANDIN_NOT_AES_GCM` | PASS |
| SBOM | `SBOM1_component_inventory` | 14 unique components; all fields present; referenced sources exist; zero forbidden identifiers | 14 components; sources exist; forbidden hits 0 | PASS |
| Recovery | `REC1_payload_recovery_return_to_service` | 7 steps ≤600 s; hand removable; one simple tool; no latch or interlock access | 7 steps; 170.0 s ≤600.0 s; hand-removable; tool count 1; latch access false | PASS |
| Recovery | `REC2_recovery_blocked_when_armed` | Blocked in `ARM_REQUESTED`/`ARMED`/`APPROVAL_PENDING`/`RELEASE_READY`/`FAULT_LOCKED`; allowed only in `SAFE_LOCKED` | 6/6 pass; armed blocked; fault blocked; safe allowed | PASS |
| Boundary | `BA1_boundary_and_second_path_audit` | Only `payload_gate.c` calls latch/cell energy HAL; zero forbidden identifier hits; all 8 checks pass | Caller `payload_gate.c`; hits 0; checks 8/8; `release_authority=NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE` | PASS |

Machine-readable rows are in [`p8_scenario_matrix.csv`](../data/p8_scenario_matrix.csv); every row records its seed, metric, threshold, result, pass flag and evidence path. The full details (gate transition rows, negative-case rows, retention rows, tamper rows, secure-boot rows, key rows, SBOM scenario, recovery rows, safety flags, scenario matrix and traceability) are in [`p8_analysis_results.json`](../data/p8_analysis_results.json).

## 3. Gate transition trace

The gate trace contains **286 transition rows** in [`p8_gate_transitions.csv`](../data/p8_gate_transitions.csv) across the 62 gate cases and the tamper scenarios. Every `SM-PG-001` transition ID is observed: `PG-T01`…`PG-T13` and `PG-G01`…`PG-G03` (16/16). The validator checks the trace independently: legal from/to state pairs per transition ID, release count increments only on `PG-T08` by exactly one, latch-out bits are set only on `PG-T08` and are one-hot, one release per arm sequence, active mask and driver energy are zero on every logged transition, and energy is cleared on `DENIED`, `FAULT_LOCKED`, `RELEASED` and `SAFE_LOCKED`. The one-hot pulse itself is recorded in the gate scenario snapshot (`pulse_one_hot_mask=0x04`, `pulse_energy_j=2.5`) because the driver is enabled and confirmed within one state step; no transition row carries a non-zero `active_mask`. Release confirmation requires the target cell's presence to fall with every other cell unchanged within 2.0 s.

## 4. Generated outputs

| Output | Path | Notes |
| :--- | :--- | :--- |
| Analysis results | `data/p8_analysis_results.json` | Complete deterministic JSON with input hashes, safety flags, scenario matrix and traceability |
| Gate transitions | `data/p8_gate_transitions.csv` | 286 rows, 14 columns (`scenario`, `step`, `time_ms`, states, transition ID, trigger, release_count, latch-out, active mask, rail, keys zeroized, driver energy, pass) |
| Negative-case matrix | `data/p8_negative_case_matrix.csv` | 99 rows, 13 columns: 63 gate rows plus 13 tamper, 13 secure-boot, 3 key, 1 SBOM and 6 recovery rows |
| Retention/release | `data/p8_retention_release.csv` | 3 orientation rows, 9 columns |
| Tamper tests | `data/p8_tamper_tests.csv` | 13 rows, 14 columns |
| Secure boot/update | `data/p8_secure_boot_update.csv` | 13 rows, 14 columns |
| Key lifecycle | `data/p8_key_lifecycle.csv` | 62 rows, 11 columns |
| SBOM (CSV and JSON) | `data/p8_sbom.csv`, `data/p8_sbom.json` | 14 components, 10 columns; JSON format `PROJECT02-P8-SBOM-REFERENCE-1.0` |
| Recovery cases | `data/p8_recovery_cases.csv` | 13 rows, 12 columns |
| Scenario matrix | `data/p8_scenario_matrix.csv` | 27 rows, 10 columns |
| Traceability | `data/p8_traceability.csv` | 15 rows, 8 columns |
| Boundary audit | `data/p8_boundary_audit.json` | BA-01..BA-08 checks, callers, call sites, scanned files, forbidden hits |
| Gate plot | `plots/gate_states_and_negative_cases.svg` | Gate states and negative-case counts, marked host reference |
| Retention plot | `plots/retention_and_exit_margins.svg` | Safety factors and orientation exit margins, marked host reference |
| Cyber plot | `plots/cyber_controls_and_zeroization.svg` | Tamper, secure-boot and zeroization results, marked host reference |

## 5. Limitations

- **Not hardware:** the gate is a Python mirror of the P5 C gate; it was not compiled with or linked against firmware, not run on an MCU, and not exercised in HIL. Interrupt latency, driver timing, solenoid dynamics, sensor debounce and physical actuator behavior are not modelled.
- **Not a validated cryptographic implementation:** secure boot uses `REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED` and keyed-tag checks use `REFERENCE_KEYED_TAG_STANDIN_NOT_AES_GCM`; they are **not AES-256-GCM** and not a standard signature algorithm; `crypto_validation=false`, `hardware_secure_boot_verified=false`, `boot_time_measured=false`, `aes_gcm_validation=false`.
- **Not bench-verified tamper hardware:** zeroization (0.2 s) and safe lock (0.1 s) are model constants, not measurements; `backup_domain_verified=false`; no secure element, tamper switch, backup domain or fault injection exists or was tested.
- **Closed-form payload analysis:** retention, actuation, stored-energy and orientation results are closed-form calculations from nominal inputs, not dynamic simulation, shock, vibration or release tests; material, friction and solenoid values are assumptions.
- **SBOM is a reference inventory:** placeholders for not-selected hardware/crypto/boot items; no build, dependency or vulnerability scan, no licence audit and no supplier selection.
- **Recovery is a procedure model:** 170.0 s is the sum of fixed step durations; no human recovery, usability, field or weather trial was executed.
- **Boundary scan scope:** the audit scans P8 text/data/plot files and firmware C/H sources for forbidden identifier tokens and checks firmware call sites statically; it is not a formal proof of absence of other release paths in unbuilt target code.
- **No external evidence:** no bench, HIL, hardware, environmental chamber, EMC, vibration/shock rig, RF or field test was executed and **no bench evidence exists**; all hardware activity is **not executed** at P8. ECR-0001 remains proposed and the SRS baseline is unchanged; the P5 single placement gate remains the only release path.

## 6. Reproduce

```bash
cd stage-2/02-biomimetic-marker-robot
python3 08-payload-and-cyber-security/analysis/run_p8_analysis.py
python3 11-configuration-and-toolchain/scripts/validate_payload.py
python3 -m pytest 11-configuration-and-toolchain/tests -q
```

Regenerating after any parameter or generator edit must leave the committed `data/` and `plots/` unchanged (`git diff --exit-code`); the validator checks the input hashes and deterministic regeneration. All numbers in this baseline are reproducible host-reference values only.
