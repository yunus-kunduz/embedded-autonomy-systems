# P11 — Assurance Hardening (Planned)

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P11 — Assurance Hardening  
**Status:** Planned (host-reference only)  
**Date:** 2026-12-23  
**Honesty boundary:** Host-reference assurance only. No certification, no security validation.

---

## Contents

| File | Description |
| :--- | :--- |
| `sbom/` | Software Bill of Materials (35-component reference SBOM) |
| `update-verifier/` | OTA update verifier (HMAC stand-in, crypto_validation=false) |
| `boundary-audit/` | Boundary audit (requirements audit, artifact index) |
| `crypto/` | Cryptography (mTLS, X.509, TPM 2.0 / Secure Element) |
| `hardening-plan/` | Hardening plan (IEC 62443 SL-2 target, gap analysis) |

---

## Phase Objectives (P11)

| Objective | Exit Criteria |
| :--- | :--- |
| Requirements audit | Complete with gaps explained or justified |
| SBOM | Versioned, 35 components with 23 hashes |
| Update verifier | Runs with crypto_validation=false |
| Boundary audit | All checks pass |
| Hardening plan | Documented |

---

## Key Standards

| Standard | Applicability | Phase |
| :--- | :--- | :--- |
| IEC 62443 | Advisory (cybersecurity, SL-2 target) | P10, P11 |
| IMO MSC.428(98) | Advisory (maritime cyber risk management) | P10, P12 |
| IACS UR E26/E27 | Advisory (ship cyber resilience) | P10, P12 |

---

**Honesty boundary:** Host-reference assurance only. No certification, no security validation.