# P11 — Assurance Hardening

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P11 — Assurance Hardening (planned)  
**Status:** Planned (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** SBOM, update verifier, boundary audit, IEC 62443 SL-2, mTLS/X.509  
**Honesty boundary:** Host-reference assurance only. No certification, no security validation.

---

## 1. Purpose

Assurance hardening architecture for Project 05 USV. Defines SBOM (Software Bill of Materials), update verifier (OTA), boundary audit, IEC 62443 SL-2 target security level, mTLS/X.509 device identity, and hardening plan. Consistent with P10 safety case and P12 external validation readiness.

---

## 2. Sub-modules

| Sub-module | Description |
|---|---|
| `sbom/` | Software Bill of Materials (35-component reference SBOM) |
| `update-verifier/` | OTA update verifier (HMAC stand-in, crypto_validation=false) |
| `boundary-audit/` | Boundary audit (requirements audit, artifact index) |
| `crypto/` | Cryptography (mTLS, X.509, TPM 2.0 / Secure Element) |
| `hardening-plan/` | Hardening plan (IEC 62443 SL-2 target, gap analysis) |

---

## 3. Key standards and references

| Standard | Applicability | Phase |
|---|---|---|
| IEC 62443 | Advisory (cybersecurity, SL-2 target) | P8, P10, P11 |
| IMO MSC.428(98) | Advisory (maritime cyber risk management) | P10, P12 |
| IACS UR E26/E27 | Advisory (ship cyber resilience) | P10, P12 |

---

## 4. Out of scope (P11)

- No validated cryptography (`crypto_validation=false` stand-in).
- No secure boot deployment.
- No HSM deployment.
- No physical security testing.
- No certification.

---

**Honesty boundary:** P11 outputs are host-reference assurance only. No certification, class, seaworthiness, or operational-release claim is made.