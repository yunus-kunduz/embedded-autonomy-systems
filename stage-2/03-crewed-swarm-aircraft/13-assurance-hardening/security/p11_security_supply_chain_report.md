# P11 Security and Supply-Chain Report

- **Signature reference:** `REFERENCE_SIGNATURE_STANDIN_NOT_VALIDATED`
- **Crypto validation:** False; hardware secure boot: False; boot time measured: False

## Reference SBOM

| Category | Components |
| :--- | :--- |
| dev_tool | 4 |
| firmware_source | 22 |
| generator | 8 |
| hardware | 4 |
| runtime | 1 |

Components: **39**; hashed: **30**. Reference inventory only - not supplier-qualified, not a production BOM, no vulnerability scan or licence audit.

## Host secure-update verifier

Envelopes: **8**; verification rows: **40**; accepted envelopes: **2**; rejected: **6**.

| Decision | Rows |
| :--- | :--- |
| ACCEPTED | 33 |
| DEBUG_PATH_REJECTED | 1 |
| HASH_MISMATCH | 1 |
| INVALID_SIGNATURE | 2 |
| REVOKED_KEY_REJECTED | 1 |
| ROLLBACK_REJECTED | 1 |
| UNSIGNED_IMAGE_REJECTED | 1 |

The verifier uses HMAC-SHA256 reference stand-in signatures over public test material. It is not validated cryptography and does not boot anything.

## Limitations and external actions

Target secure boot, hardware key storage, boot-time measurement, cryptographic validation, signed SBOM provenance, supplier qualification and penetration testing are external actions.
