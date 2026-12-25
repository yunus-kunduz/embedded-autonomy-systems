# P11 — Hardening Plan

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P11 — Assurance Hardening (planned)  
**Status:** Planned (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Hardening plan (IEC 62443 SL-2 target, gap analysis)  
**Honesty boundary:** Host-reference assurance only.

---

## 1. Purpose

Hardening plan for Project 05 USV. Defines security hardening actions, gap analysis, and implementation roadmap consistent with IEC 62443 SL-2 target and P10 safety case.

---

## 2. Hardening actions

| Action ID | Action | Description | Priority | Phase |
|---|---|---|---|---|
| HA-01 | IEC 62443 SL-2 gap analysis | Assess current security posture against SL-2 | High | P11 |
| HA-02 | mTLS implementation | Deploy mutual TLS for USV-shore link | High | P11 |
| HA-03 | X.509 device identity | Deploy device certificates via TPM/Secure Element | High | P11 |
| HA-04 | OTA update verifier | Deploy signed firmware update with rollback | High | P11 |
| HA-05 | Anti-replay protection | Nonce + timestamp + sequence per sender | Medium | P11 |
| HA-06 | SBOM generation | Generate and version 35-component SBOM | Medium | P11 |
| HA-07 | Boundary audit | Complete requirements audit and artifact index | Medium | P11 |
| HA-08 | Security monitoring | SIEM integration for event logging | Medium | P11/P12 |

---

## 3. Gap analysis

| Gap area | Current state | Target state | Gap | Action |
|---|---|---|---|---|
| Cryptography | `crypto_validation=false` | Validated cryptography | High | HA-02, HA-03 |
| Device identity | No X.509 | X.509 via TPM/Secure Element | High | HA-03 |
| Secure boot | Not implemented | Secure boot | High | P12 |
| OTA updates | Stand-in HMAC | Signed OTA with rollback | High | HA-04 |
| SBOM | Reference only (35 components) | Supplier-qualified SBOM | Medium | HA-06 |
| Security monitoring | None | SIEM integration | Medium | HA-08 |

---

## 4. Implementation roadmap

| Phase | Actions | Target |
|---|---|---|
| P11 | HA-01 through HA-08 | Hardening plan documented; stand-in crypto deployed |
| P12 | Secure boot, HSM, external validation | Security validation; IEC 62443 SL-2 evidence |

---

## 5. Out of scope (hardening plan)

- No validated cryptography.
- No secure boot deployment.
- No HSM deployment.
- No certification.

---

**Honesty boundary:** Hardening plan is host-reference only. No physical security validation exists.