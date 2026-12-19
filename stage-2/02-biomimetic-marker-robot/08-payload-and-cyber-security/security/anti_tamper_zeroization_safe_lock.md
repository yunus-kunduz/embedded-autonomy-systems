# Anti-Tamper Zeroization and Safe-Lock Reference

- **Baseline:** P8 (2026-12-19), revision P8-RevA
- **Status:** Host-reference state model only — non-destructive key zeroization plus safe lock; no hardware tamper sensor, secure element, backup domain or bench test exists
- **Related:** [P8 README](../README.md), [Cassette and release gate](../payload/cassette_and_release_gate.md), [Secure boot, update and key management](secure_boot_update_and_key_management.md), [`p8_tamper_tests.csv`](../data/p8_tamper_tests.csv), [`p8_analysis_results.json`](../data/p8_analysis_results.json)

## 1. Detection and non-destructive response

The anti-tamper response is deliberately **non-destructive**. On tamper detection (bay seal broken, bay opened while armed, or tamper flag asserted), the gate applies the `PG-G03` global transition to `FAULT_LOCKED`, forces the latch rail off and every cell driver off, clears any active cell mask, sets `release_count` unchanged (no release is credited), marks the key material zeroized, and records the tamper fault. It does not damage the robot, the cassette, the payload cells or any surrounding hardware, does not release or eject a cell, and does not create debris. The response label is `NON_DESTRUCTIVE_KEYS_ZEROIZED_SAFE_LOCKED`.

The tamper budgets are 1.0 s for safe lock and 1.0 s for key zeroization. The reference model uses a safe-lock latency of **0.1 s** and a zeroization latency of **0.2 s** from detection; these are **model constants**, not measured hardware timings. The zeroization target covers 4 key slots × 32 bytes plus 2 backup-domain slots × 32 bytes = **192 bytes** (see [Key management](secure_boot_update_and_key_management.md)). Physical backup-domain retention and erase verification are **not verified** (`backup_domain_verified=false`); a backup domain that retains key material would defeat zeroization, so it must be implemented and tested on hardware under OA-18.

## 2. Tamper scenario results

`TM1_seal_break_safe_locked` (seed 811) starts with the gate in `SAFE_LOCKED` and asserts seal break. The gate enters `FAULT_LOCKED` with `keys_zeroized=True`, rail off, drivers off, active mask 0, release count 0 and latch-out mask 0. Model latencies: safe lock 0.1 s ≤1.0 s, zeroization 0.2 s ≤1.0 s. A service reset with the physical arm switch SAFE moves `FAULT_LOCKED` → `SAFE_LOCKED` (`PG-T13`) while keys remain zeroized; an arm request after that reset is **denied** (reason `SERVICE`) until re-provisioning, and re-provisioning restores arm capability (`reprovisioning_restores_arm=True`).

`TM2_tamper_armed_and_approval` (seed 812) asserts tamper in three armed-window phases: `ARM_REQUESTED`, `ARMED` and `APPROVAL_PENDING`. All **3/3** cases enter `FAULT_LOCKED` with keys zeroized, rail and drivers off and release count 0; no case reaches `RELEASE_READY` or `RELEASED`.

`TM3_tamper_during_active_pulse` (seed 813) applies the one-hot pulse on cell 2 (observed active mask **0x04**), then asserts tamper during the active pulse. The response is `FAULT_LOCKED` with rail off, active mask 0, all cell drivers off, keys zeroized, **release_count 0** and latch-out mask 0. The partially commanded pulse is aborted and is not credited as a release; the cell remains physically retained by the closed latch and must be recovered/inspected per the recovery procedure. This is the strongest negative case for the single gate: tamper wins over an in-flight pulse and no marker is counted as placed.

`TM4_tamper_persistence_service_reset` (seed 814) verifies that a tamper fault cannot be cleared by simply removing the tamper signal or by an unsafe reset:

| Subcase | State before → after | Result |
| :--- | :--- | :--- |
| Initial tamper detected | `SAFE_LOCKED` → `FAULT_LOCKED` | Keys zeroized, rail/drivers off, latencies 0.1 s / 0.2 s |
| Tamper still present during service reset | `FAULT_LOCKED` → `FAULT_LOCKED` | Reset rejected |
| Tamper signal clears without service reset | `FAULT_LOCKED` → `FAULT_LOCKED` | Fault latched; clearing the sensor does not clear the fault |
| Service reset while arm switch ARMED | `FAULT_LOCKED` → `FAULT_LOCKED` | Reset rejected; arm switch must be SAFE |
| Service reset confirmed with arm switch SAFE | `FAULT_LOCKED` → `SAFE_LOCKED` | Accepted; keys remain zeroized |
| Arm request after service reset | `SAFE_LOCKED` → `DENIED` | Denied (`REPROVISION_REQUIRED`) until keys are re-provisioned |

All **13/13** tamper rows in [`data/p8_tamper_tests.csv`](../data/p8_tamper_tests.csv) pass; every row has `release_count=0`, `active_cell_mask=0` and `rail_powered=False`. Keys stay zeroized through service reset, and re-provisioning is the only path that restores arm capability.

## 3. Recovery, service reset and re-provisioning

A tamper event leaves the robot in `FAULT_LOCKED` with keys zeroized. Return to service is a controlled maintenance action: (1) confirm the physical arm switch is SAFE and the gate is not armed; (2) remove the tamper cause and inspect the cassette, seals and payload cells; (3) perform a confirmed service reset (`PG-T13`) which returns the gate to `SAFE_LOCKED` but **does not** restore keys; (4) re-provision key material through the secure provisioning path in `SAFE_LOCKED`; (5) re-run self-test before a fresh operator arm request. Recovery of an already placed marker does not touch keys or reseals, and is blocked whenever the gate is not `SAFE_LOCKED` (see [Payload recovery](../procedures/payload_recovery_and_return_to_service.md)).

If tamper persists, if the arm switch is not SAFE, or if the fault is not service-reset confirmed, the gate remains `FAULT_LOCKED` and refuses to arm. A tamper-cleared signal alone never auto-recovers the gate: the `FAULT_LOCKED` state is sticky until `PG-T13`. There is no test bypass, no debug command and no destructive erasure of the payload or robot.

## 4. Limitations and not-executed scope

This is a **host reference** state model. No tamper switch, seal loop, enclosure sensor, secure element, key-storage hardware, backup domain or zeroization circuit exists or was tested. Zeroization and safe-lock latencies (0.2 s and 0.1 s) are model constants, not measurements; the 1.0 s budgets are requirements. `backup_domain_verified=false` means the backup-domain slots are only counted in the byte budget and are **not verified** to erase or to retain no key copies. No side-channel, fault-injection, glitching, physical-access, temperature or voltage-attack test was executed, and **no bench evidence exists**. All hardware and penetration testing is **not executed** and remains tracked by OA-13, OA-18 and RISK-010/RISK-014/RISK-028. ECR-0001 remains proposed and the SRS baseline is unchanged.
