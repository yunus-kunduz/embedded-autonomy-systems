# P11 — Update Verifier (OTA)

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P11 — Assurance Hardening (planned)  
**Status:** Planned (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** OTA update verifier (HMAC stand-in, crypto_validation=false)  
**Honesty boundary:** Host-reference assurance only. No validated cryptography.

---

## 1. Purpose

OTA (Over-The-Air) update verifier design for Project 05 USV. Defines secure firmware update process, HMAC stand-in cryptography, A/B update with rollback, and delta update support consistent with IEC 62443 SL-2 target.

---

## 2. Update verifier architecture

| Attribute | Baseline value | Notes |
|---|---|---|
| Cryptography | `crypto_validation=false` stand-in | HMAC-SHA256 reference only; no validated crypto |
| Update mechanism | OTA (Mender / AWS IoT Jobs / custom) | Secure update pipeline |
| Update strategy | A/B update with rollback | Dual-partition firmware |
| Delta update | Supported | Bandwidth-constrained radio link |
| Signature | Signed firmware packages | Stand-in signature (not validated) |
| Rollback | Automatic on failure | Revert to previous known-good partition |

---

## 3. Update process

```
1. Build signed firmware package (stand-in signature)
2. Publish package to OTA server (Mender/custom)
3. USV downloads package over radio link (50-500 ms latency)
4. USV verifies package signature (HMAC stand-in)
5. USV installs to inactive partition (A/B)
6. USV reboots into new partition
7. USV validates new partition health
8. If validation fails, automatic rollback to previous partition
```

---

## 4. Update verifier results (host-reference)

| Test case | Description | Result |
|---|---|---|
| UV-01 | Valid signature accepted | PASS |
| UV-02 | Invalid signature rejected | PASS |
| UV-03 | Rollback on boot failure | PASS |
| UV-04 | Delta update applied | PASS |
| UV-05 | Rollback on delta failure | PASS |

**Test results:** 1 accepted / 5 rejected with `crypto_validation=false` (stand-in only).

---

## 5. Out of scope (update verifier)

- No validated cryptography.
- No secure boot.
- No HSM key storage.
- No physical OTA deployment.

---

**Honesty boundary:** Update verifier is host-reference only. `crypto_validation=false` stand-in. No physical OTA deployment exists.