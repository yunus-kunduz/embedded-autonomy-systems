# P10 — STRIDE Threat Model

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P10 — Safety & Security  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** STRIDE threat table (6 threats adapted to maritime/USV)  
**Honesty boundary:** Host-reference assurance only. No certification, no security validation.

---

## 1. Purpose

STRIDE threat model for Project 05 USV. Defines 6 STRIDE threats adapted to maritime/USV context, potential impact, mitigation, residual risk, and phase. Consistent with IEC 62443 security principles and Projects 01–04.

---

## 2. STRIDE threat table

| STRIDE | Threat (maritime/USV context) | Potential impact | Mitigation (host-reference) | Residual | Phase |
|---|---|---|---|---|---|
| Spoofing | GNSS/RTK correction or AIS position spoofing | Wrong position, boundary violation | RTK source validation, outlier rejection, dead-reckoning bound, cross-check with compass/speed log | HIGH | P6, P10 |
| Tampering | Waypoint/task directive tampering over radio link | Unauthorized destination or payload site | HMAC reference auth, anti-replay, sequence per sender, schema validation | HIGH | P8, P10 |
| Repudiation | Denial of payload-release action | Unclear release accountability | Immutable event log, message-ID tracking, latch-out record | MEDIUM | P8, P11 |
| Information disclosure | Position/track intercepted | Surveillance of patrol/perimeter | Link encryption out of scope (reference only); minimize broadcast | MEDIUM | P8, P10 |
| Denial of service | Radio-link jamming / interference | Lost tasking, lost-link plan triggers | Own lost-link plan, intermittent-link design, store-and-forward | HIGH | P8, P10 |
| Elevation of privilege | Unauthorized payload-arm/release | Uncontrolled drop | Single fail-closed gate, physical arm + interlocks + crew approval, `crew_approved=true` | HIGH | P5, P8, P10 |

---

## 3. Residual risk summary

| Residual level | Count | Threats |
|---|---|---|
| HIGH | 4 | Spoofing (GNSS/RTK), Tampering (waypoint), Denial of service (radio), Elevation of privilege (payload) |
| MEDIUM | 2 | Repudiation (payload-release), Information disclosure (position) |
| LOW | 0 | — |

---

## 4. Security controls (host-reference)

| Control | Description | Phase |
|---|---|---|
| HMAC-SHA256 reference auth | Message authentication in swarm-core | P8 |
| Anti-replay | Sequence per sender, 30 s stale threshold | P8 |
| Schema validation | EXCLUDED_BODY_KEYS enforced | P8 |
| mTLS | Mutual TLS for USV-shore link | P8/P11 |
| X.509 device identity | TPM 2.0 / Secure Element key storage | P11 |
| OTA with rollback | Signed firmware update (Mender/özel) | P11 |
| IEC 62443 SL-2 | Target security level | P10/P11 |

---

## 5. Out of scope (STRIDE)

- No validated cryptography (`crypto_validation=false` stand-in).
- No secure boot.
- No HSM deployment.
- No physical security testing.

---

**Honesty boundary:** STRIDE threat model is host-reference only. No security certification or validation exists.