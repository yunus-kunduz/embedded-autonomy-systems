# Secure Boot, A/B Update and Key Management

- **Baseline:** P8 (2026-12-19), revision P8-RevA
- **Status:** Host-reference model only — SHA-256 hash checks plus a reference signature/keyed-tag stand-in; not a validated cryptographic implementation, not hardware secure boot and not bench evidence
- **Related:** [P8 README](../README.md), [Anti-tamper zeroization and safe lock](anti_tamper_zeroization_safe_lock.md), [SBOM reference](sbom.md), [`p8_secure_boot_update.csv`](../data/p8_secure_boot_update.csv), [`p8_key_lifecycle.csv`](../data/p8_key_lifecycle.csv), [`p8_parameters.json`](../data/p8_parameters.json)

## 1. Secure boot and A/B update reference

The secure boot reference models a two-slot (A/B) update scheme for the STM32H7-class MCU firmware. Slot A is the active known-good slot (current version 3, rollback floor 3); slot B is the staging slot. An image is accepted for boot only if all of the following hold: the SHA-256 hash of the image body matches the signed header (`hash_ok`); the signature verifies under an active signing key (`signature_ok`); the image is signed and not an unsigned or debug-path image (`unsigned=false`, debug rejected); the image version is ≥ the rollback floor (`version_ok`); and the signing key is not revoked (`key_active`). If verification fails, the bootloader does not boot the staging slot and instead boots the previous known-good slot A (`PREVIOUS_KNOWN_GOOD`), except when no valid image exists, in which case it enters `SAFE_LOCKED_RECOVERY`. The configured boot timeout is 1.0 s, but **no boot time was measured** (`boot_time_measured=false`).

**Important honesty statement:** the signature is `REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED`, a deterministic stdlib SHA-256/HMAC helper over the image header and body with a name-based reference key. It is a **reference signature stand-in** and is **not a validated cryptographic** signature scheme (not ECDSA/Ed25519/RSA, no key ceremony, no side-channel assessment). The real target must use a validated secure boot and update implementation with hardware-protected keys and rollback protection on target (OA-18). `crypto_validation=false`, `hardware_secure_boot_verified=false` and `boot_time_measured=false` are recorded in the parameters, results and summary.

## 2. Secure boot scenario results

`SB1`–`SB8` (seeds 821–828) produce 13 rows in [`data/p8_secure_boot_update.csv`](../data/p8_secure_boot_update.csv); **8/8** scenarios pass.

| Scenario (seed) | Case | Decision | Reason | Boot slot / mode | Result |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `SB1_valid_image_boot` (821) | Valid v3 staging image in slot B | `BOOT_IMAGE` | `ACCEPTED` | Boot slot B, `NORMAL` | PASS |
| `SB2_corrupt_image_hash` (822) | Payload altered after signing | `REJECTED` | `HASH_MISMATCH` | Fallback slot A, `PREVIOUS_KNOWN_GOOD` | PASS |
| `SB3_invalid_signature` (823) | Signature bytes tampered | `REJECTED` | `INVALID_SIGNATURE` | Fallback slot A, `PREVIOUS_KNOWN_GOOD` | PASS |
| `SB4_rollback_version` (824) | Version 2 below floor 3 | `REJECTED` | `ROLLBACK_REJECTED` | Fallback slot A, `PREVIOUS_KNOWN_GOOD` | PASS |
| `SB5_revoked_signing_key` (825) | Image signed by revoked `update-key-0` | `REJECTED` | `REVOKED_KEY_REJECTED` | Fallback slot A, `PREVIOUS_KNOWN_GOOD` | PASS |
| `SB6_interrupted_update_ab_fallback` (826) | Partial slot B fails hash, intact slot A boots | `REJECTED` / `BOOT_IMAGE` | `HASH_MISMATCH` / `ACCEPTED` | Fallback slot A, `NORMAL` | PASS |
| `SB7_signed_key_rotation_envelope` (827) | Signed rotation envelope old→new (`update-key-2`); new-key image boots; old-key image after revocation rejected | `ROTATION_ACCEPTED` / `BOOT_IMAGE` / `REJECTED` | `ACCEPTED` / `REVOKED_KEY_REJECTED` | Boot slot B then fallback slot A | PASS |
| `SB8_unsigned_recovery_path` (828) | Unsigned recovery and debug recovery rejected; signed recovery accepted | `REJECTED` / `REJECTED` / `RECOVERY_IMAGE_ACCEPTED` | `UNSIGNED_IMAGE_REJECTED` / `DEBUG_PATH_REJECTED` / `ACCEPTED` | `SAFE_LOCKED_RECOVERY` only for the signed recovery image | PASS |

The reference enforces fail-closed behavior on all invalid images, keeps a known-good slot A to fall back to, rejects rollback below the version floor, rejects revoked keys, and restricts recovery images to `SAFE_LOCKED_RECOVERY`. A recovery image is signed and does not permit normal arming or payload operation; there is no debug path, no unsigned recovery, no test bypass and no key-export function.

## 3. Key management plan and lifecycle model

The key-management plan defines four logical key slots: `device_identity`, `link_session`, `update_verify` and `backup_wrap`, each holding a 32-byte key (256-bit), plus two backup-domain slots of 32 bytes each for protected backup of device identity and backup-wrapping material. Total key material counted for zeroization is 4 × 32 + 2 × 32 = **192 bytes**. Planned rotation interval is 30 days for session/update keys; the device identity key is rotated on compromise or service re-provisioning. The lifecycle states are `GENERATED` → `PROVISIONED` → (`REVOKED` | `ZEROIZED`) → `PROVISIONED` on re-provisioning; each slot also carries an epoch counter that increments on rotation/re-provisioning.

The permitted operations are generate, provision, use, rotate, revoke, zeroize and re-provision. Three operations are **prohibited** in every state and rejected with `PROHIBITED_OPERATION`: `plaintext_key_export`, `debug_readout` and `test_bypass`. There is no plaintext export path, no debug readout and no test mode that bypasses zeroization. Keys are never written to logs, SBOM, results or CSV files; the model uses key-slot names and synthetic reference material only.

`KM1_key_lifecycle_transitions` (seed 831) runs 13 events on each of the 4 slots = **52/52** events passing: generate, provision, use, rotate (epoch 1→2), use after rotate, revoke, use after revoke (denied `KEY_NOT_USABLE`), zeroize (32 bytes per slot, verified as zero), use after zeroize (denied), re-provision (epoch 3), then the three prohibited operations (all denied). `KM2_key_slots_and_zeroization` (seed 832) zeroizes and verifies all 4 key slots plus 2 backup-domain slots: **192 bytes** before and after, zeroized total 192 bytes, all slots zero, all slots non-zero before zeroization. The model zeroization time is 0.2 s ≤1.0 s budget; the response is `NON_DESTRUCTIVE_KEYS_ZEROIZED`; `backup_domain_verified=false` remains recorded because physical backup-domain erase/retention is not tested.

## 4. Rotation, revocation and zeroization results

`KM3_key_rotation_epoch_and_revocation` (seed 833) models link-key rotation from epoch 2 to epoch 3 and checks frame acceptance: **50/50** current-epoch (epoch 2) frames are accepted; a stale-epoch frame is rejected (`STALE_EPOCH_REJECTED`), a revoked-key frame is rejected (`KEY_REJECTED`), and a zeroized-key frame is rejected (`KEY_ZEROIZED_REJECTED`). Frame authentication in this model uses `REFERENCE_KEYED_TAG_STANDIN_NOT_AES_GCM`, a stdlib SHA-256/HMAC keyed-tag stand-in. It is **not AES-256-GCM**; `aes_gcm_validation=false`. The P7 reference AEAD stand-in and the P8 keyed-tag stand-in both exist to exercise protocol and lifecycle state logic only; they are not a validated cryptographic module and provide no confidentiality or integrity claim for production.

## 5. Limitations and not-executed scope

This is a **host reference** model only: it is not a hardware secure boot, not a validated cryptographic implementation, not a boot-time measurement and not a bench test. No bootloader, secure element, key storage, fuse/OTP, rollback counter, signature engine or hardware key ceremony exists or was executed; `crypto_validation=false`, `hardware_secure_boot_verified=false`, `boot_time_measured=false` and `aes_gcm_validation=false` are recorded. The signature and keyed-tag helpers are **not AES-256-GCM** and not any standard signature algorithm; they must be replaced by validated implementations selected under OA-13/OA-18. Physical backup-domain retention and zeroization, power-loss atomicity of A/B updates, fault injection, glitching, side-channel leakage, key provisioning ceremony, revocation distribution and certificate/key custody were **not executed**; **no bench evidence exists**. The 1.0 s boot timeout and 30-day rotation interval are requirements, not measured values. All hardware and cryptographic validation is **not executed** at P8; ECR-0001 remains proposed and the SRS baseline is unchanged.
