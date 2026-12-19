# P11 Security, Supply-Chain and Secure-Update Assurance Report

- **Baseline:** P11 (2026-12-19), revision P11-RevA
- **Status:** HOST_REFERENCE_ASSURANCE_ONLY_NOT_BENCH_VERIFIED
- **SBOM status:** REFERENCE_INVENTORY_ONLY_NOT_SUPPLIER_QUALIFIED
- **Update signature reference:** REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED
- **Honesty boundary:** Host-reference assurance only. The SBOM is a reference inventory, the update verifier uses HMAC-SHA256 stand-in signatures on public test material, and no cryptographic validation, hardware secure boot, boot-time measurement, certification or compliance claim is made. `bench_or_field_evidence=NONE`; no bench or field evidence exists.

## Reference SBOM

| Metric | Value |
| :--- | :--- |
| Format | PROJECT02-P11-SBOM-REFERENCE-1.0 |
| Components | 39 |
| Hashed components | 29 |
| Firmware source components | 26 |
| Bridge source components | 2 |
| Extra host/hardware/planned components | 10 |
| Supplier qualified | false |
| Production BOM | false |
| Vulnerability scan executed | false |
| Licence audit executed | false |
| Crypto validation | false |

Components by category:

| Category | Components |
| :--- | :--- |
| bridge_source | 2 |
| dev_tool | 4 |
| firmware_source | 26 |
| generator | 1 |
| hardware | 5 |
| runtime | 1 |

### SBOM component inventory

| ID | Name | Category | Version | Supplier | Licence | Source | Status | SHA-256 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| CMP-FW-01 | mkr_app.h | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/include/mkr_app.h | host_reference_source | 879d4af5176e884e8d22f518484fbc8e61db83ea666ce3f4ae01305c56c6c56b |
| CMP-FW-02 | mkr_bms.h | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/include/mkr_bms.h | host_reference_source | 939e7263f071a7df80f7681dd0a3cccb382eac5575ec210e29c6ffb5b8cf98da |
| CMP-FW-03 | mkr_config.h | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/include/mkr_config.h | host_reference_source | bc41f1efa5adb978efdf41694a7b6378248199b85bbcbb730615135758e1bb2d |
| CMP-FW-04 | mkr_config_store.h | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/include/mkr_config_store.h | host_reference_source | 125c816aafd517644451b99a3d23c85fd12eab4e29887e0be1407b5badb98614 |
| CMP-FW-05 | mkr_crc.h | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/include/mkr_crc.h | host_reference_source | a9ed415e4f98fbf49c5aa69cc819f565a7b985f9f281e462ea180ba8fe8ff1d0 |
| CMP-FW-06 | mkr_gait.h | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/include/mkr_gait.h | host_reference_source | 15f3bcd8be32ec19cfdbba94542ff723f924e5bc6d2d84a99e466bba351a8775 |
| CMP-FW-07 | mkr_hal.h | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/include/mkr_hal.h | host_reference_source | b7906ebdde90843229482c58a09ed64ef156960cf7afb2ec814993cdac9a9165 |
| CMP-FW-08 | mkr_ipc.h | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/include/mkr_ipc.h | host_reference_source | a584fdd3443d5a6c5badd8ce21a45af568201f1e62a5f0633dfe7c17ba5fde63 |
| CMP-FW-09 | mkr_log.h | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/include/mkr_log.h | host_reference_source | ef581f2759b97c71b65b109c93061f48848cd7960729d0d93f4e7ef0122d6e5f |
| CMP-FW-10 | mkr_motor.h | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/include/mkr_motor.h | host_reference_source | 0a5f57fc14cc2c9b29b912129061bd9e142fa81c54594213a4fecd7fef3eab23 |
| CMP-FW-11 | mkr_payload_gate.h | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/include/mkr_payload_gate.h | host_reference_source | dec685d7470e840325c410a860114f82508f2b6b79ba018a726f724ca7c3067f |
| CMP-FW-12 | mkr_scheduler.h | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/include/mkr_scheduler.h | host_reference_source | 009ad6c16ccf1b16a4dc638c589dfbe4e1b5d6ead960e339571544047a17b578 |
| CMP-FW-13 | mkr_types.h | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/include/mkr_types.h | host_reference_source | 9d3e83d8d32a401454ecabff6bb5301656cd93bd404382aa1267b9acc19b5e1e |
| CMP-FW-14 | mkr_watchdog.h | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/include/mkr_watchdog.h | host_reference_source | 35cf52fee23a9f44f39112a17568e80854e8987e89c582120d4b05a0203cb435 |
| CMP-FW-15 | app.c | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/src/app.c | host_reference_source | 1f7295886fbf482ab41776129eadee75e2bd7c40c47c33f4f6d8fa6c68491d26 |
| CMP-FW-16 | bms.c | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/src/bms.c | host_reference_source | 7353a2a8bf0b0bf2df090c495ef1be3bca550f7452b7dc70d0075adfcb6c11a6 |
| CMP-FW-17 | config_store.c | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/src/config_store.c | host_reference_source | 997a6a7b7cf4bdf0735d97fe58e4f5b5841f28628b879cf4693d3177fed38ac3 |
| CMP-FW-18 | crc.c | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/src/crc.c | host_reference_source | 643127d3f9cc5a9804a97561e7a3b1be6eb0c41e81c27c00702d217dfb2a7e6b |
| CMP-FW-19 | gait.c | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/src/gait.c | host_reference_source | 496668c3066ace15317546ae11b8a9be451fe2bf62717df22c9e2880c57c19a4 |
| CMP-FW-20 | hal_sim.c | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/src/hal_sim.c | host_reference_source | 356d97f578a3bec9f65d659ed091b61f76a3b6a74e3f256e64c573efcbb8616c |
| CMP-FW-21 | ipc.c | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/src/ipc.c | host_reference_source | ec6f72fbce3397eae09609d003d75b7d7ee2292493d245fdfad3bb3ac9dca289 |
| CMP-FW-22 | log.c | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/src/log.c | host_reference_source | fe18b70ab0af88f862ff3b8ce0d4a2d3e60ca4bcdce9184ea046d4754349d173 |
| CMP-FW-23 | motor.c | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/src/motor.c | host_reference_source | 7ed7fca91104a83bbadcea3b0ee7525a82319dcbe9e51e459d6dc72b7f9f82ab |
| CMP-FW-24 | payload_gate.c | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/src/payload_gate.c | host_reference_source | 496c9f3c0bbf9260004da6402d97a5081c136ce7ed825e729e6ba3cc1c6017b0 |
| CMP-FW-25 | scheduler.c | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/src/scheduler.c | host_reference_source | e17e005ed283a709df6f580ac81e7ea1cf65248118e1470c33adab1d312a880f |
| CMP-FW-26 | watchdog.c | firmware_source | P11-RevA | Project02 | MIT | 05-embedded-control-and-avionics/firmware/src/watchdog.c | host_reference_source | 4feabe2503689bbb305867a50c1c9fa79445f503ac546189147b24b8d0a9a8ae |
| CMP-BR-01 | p11_bridge.c | bridge_source | P11-RevA | Project02 | MIT | 13-assurance-hardening/bridge/p11_bridge.c | host_only | a122f28ac940d0894f2ae53dba2d105f4720660c474f7d545fe3accddc396f02 |
| CMP-BR-02 | p11_bridge.h | bridge_source | P11-RevA | Project02 | MIT | 13-assurance-hardening/bridge/p11_bridge.h | host_only | 93fea4e9074223b88d72f033298b6007c79532ce9ffe1933c32b51511fba8379 |
| CMP-GEN-01 | run_p11_analysis.py | generator | P11-RevA | Project02 | MIT | 13-assurance-hardening/analysis/run_p11_analysis.py | host_only | 9aa9300b2fff0d245600d56045cbead6ad770f29096afa2ad3805c8d5d1f9b67 |
| CMP-SW-01 | python_stdlib | runtime | 3.10-3.12 | Python Software Foundation | PSF-2.0 | system | host_only | N/A |
| CMP-DEV-01 | pytest | dev_tool | CI-managed | pytest-dev | MIT | CI | dev_only | N/A |
| CMP-DEV-02 | ruff | dev_tool | CI-managed | Astral | MIT | CI | dev_only | N/A |
| CMP-DEV-03 | mypy | dev_tool | CI-managed | mypy project | MIT | CI | dev_only | N/A |
| CMP-DEV-04 | gcc_host | dev_tool | host-managed | GNU Project | GPL-3.0-or-later | system | host_only | N/A |
| CMP-HW-01 | STM32H743_H747 | hardware | selection_pending | STMicroelectronics | proprietary | TBD | planned | N/A |
| CMP-HW-02 | Jetson_Orin_Nano | hardware | selection_pending | NVIDIA | proprietary | TBD | planned | N/A |
| CMP-HW-03 | marker_payload_cell | hardware | selection_pending | TBD | TBD | TBD | planned | N/A |
| CMP-HW-04 | sensor_node_primary_cell | hardware | ER14505-class_planned | TBD | TBD | TBD | planned | N/A |
| CMP-HW-05 | battery_pack_6S1P | hardware | 66p6Wh_allocation | TBD | TBD | TBD | planned | N/A |

SBOM limitations: the inventory lists host source hashes and planned host/hardware components only. It is not a production bill of materials, supplier qualification, export-control determination, vulnerability scan or licence audit; hardware suppliers and versions remain planned or TBD.

## Host secure-update verifier

The verifier checks envelope schema, payload SHA-256 and length, HMAC-SHA256 reference signature over canonical header bytes, key activity and revocation, rollback floor, debug-path rejection, recovery image handling and key-rotation envelopes. The HMAC key is derived deterministically from public test material and is explicitly marked `REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED`; it is not a deployed secret and not validated cryptography.

| Metric | Value |
| :--- | :--- |
| Envelope scenarios | 12 |
| Verification check rows | 17 |
| Accepted rows | 5 |
| Rejected rows | 12 |
| Passed rows | 17/17 |
| Envelopes generated | 17 |
| Crypto validation | false |
| Hardware secure boot verified | false |
| Boot time measured | false |

### Verification check rows

| Check | Scenario | Envelope | Type | Version | Key | Hash OK | Signature OK | Decision | Reason | Accepted | Active slot after | Pass |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| UP-01-1 | UP-01_valid_update_accepted | valid_update_v4_b | firmware | 4 | update-key-1 | true | true | UPDATE_ACCEPTED | ACCEPTED | true | B | true |
| UP-02-1 | UP-02_valid_recovery_accepted | valid_recovery_v3_b | recovery | 3 | update-key-1 | true | true | RECOVERY_ACCEPTED | ACCEPTED | true | B | true |
| UP-03-1 | UP-03_valid_current_version_staging_accepted | valid_update_v3_b | firmware | 3 | update-key-1 | true | true | UPDATE_ACCEPTED | ACCEPTED | true | B | true |
| UP-04-1 | UP-04_key_rotation_accepted | valid_rotation_key1_to_key2 | key_rotation | 4 | update-key-1 | true | true | KEY_ROTATION_ACCEPTED | KEY_ROTATION_ACCEPTED | true | A | true |
| UP-05-1 | UP-05_post_rotation_update_accepted | valid_post_rotation_update_v4_b_key2 | firmware | 4 | update-key-2 | true | true | UPDATE_ACCEPTED | ACCEPTED | true | B | true |
| UP-06-1 | UP-06_tampered_payload_rejected | corrupt_payload_update | firmware | 4 | update-key-1 | false | true | REJECTED | HASH_MISMATCH | false | A | true |
| UP-06-2 | UP-06_tampered_payload_rejected | truncated_payload_update | firmware | 4 | update-key-1 | false | true | REJECTED | HASH_MISMATCH | false | A | true |
| UP-07-1 | UP-07_unsigned_and_bad_signature_rejected | unsigned_update | firmware | 4 | update-key-1 | true | false | REJECTED | UNSIGNED_ENVELOPE_REJECTED | false | A | true |
| UP-07-2 | UP-07_unsigned_and_bad_signature_rejected | bad_signature_update | firmware | 4 | update-key-1 | true | false | REJECTED | INVALID_SIGNATURE | false | A | true |
| UP-08-1 | UP-08_rollback_and_debug_rejected | rollback_v1_b | firmware | 1 | update-key-1 | true | true | REJECTED | ROLLBACK_REJECTED | false | A | true |
| UP-08-2 | UP-08_rollback_and_debug_rejected | debug_update | firmware | 4 | update-key-1 | true | true | REJECTED | DEBUG_PATH_REJECTED | false | A | true |
| UP-09-1 | UP-09_revoked_and_wrong_key_rejected | revoked_old_key_update | firmware | 4 | update-key-0 | true | true | REJECTED | REVOKED_KEY_REJECTED | false | A | true |
| UP-09-2 | UP-09_revoked_and_wrong_key_rejected | wrong_key_update | firmware | 4 | update-key-9 | true | true | REJECTED | WRONG_KEY_REJECTED | false | A | true |
| UP-10-1 | UP-10_rotation_rejected | rotation_wrong_old_key | key_rotation | 4 | update-key-9 | true | true | REJECTED | ROTATION_OLD_KEY_REJECTED | false | A | true |
| UP-10-2 | UP-10_rotation_rejected | rotation_bad_signature | key_rotation | 4 | update-key-1 | true | false | REJECTED | ROTATION_SIGNATURE_REJECTED | false | A | true |
| UP-11-1 | UP-11_malformed_rejected | malformed_envelope | firmware | 4 |  | false | false | REJECTED | MALFORMED_ENVELOPE_REJECTED | false | A | true |
| UP-12-1 | UP-12_post_rotation_replay_rejected | replay_old_key_update | firmware | 3 | update-key-0 | true | true | REJECTED | REVOKED_KEY_REJECTED | false | A | true |

### Reason counts

| Reason | Checks |
| :--- | :--- |
| ACCEPTED | 4 |
| DEBUG_PATH_REJECTED | 1 |
| HASH_MISMATCH | 2 |
| INVALID_SIGNATURE | 1 |
| KEY_ROTATION_ACCEPTED | 1 |
| MALFORMED_ENVELOPE_REJECTED | 1 |
| REVOKED_KEY_REJECTED | 2 |
| ROLLBACK_REJECTED | 1 |
| ROTATION_OLD_KEY_REJECTED | 1 |
| ROTATION_SIGNATURE_REJECTED | 1 |
| UNSIGNED_ENVELOPE_REJECTED | 1 |
| WRONG_KEY_REJECTED | 1 |

## Limitations and external actions

- Reference signatures are HMAC-SHA256 stand-ins on public material, not validated cryptography, not a hardware root of trust and not a secure-boot implementation.
- No target bootloader, secure element, key-provisioning ceremony, side-channel assessment, penetration test, hardware secure boot or boot-time measurement exists.
- No supplier qualification, production BOM, vulnerability scan, licence audit, certification or compliance claim is made.
- External cryptographic and secure-update validation remains open in OA-23; operational release is not authorized and the P5 single placement gate remains the only release path.
