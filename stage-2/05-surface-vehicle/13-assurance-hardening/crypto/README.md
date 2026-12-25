# P11 — Cryptography (mTLS / X.509 / TPM)

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P11 — Assurance Hardening (planned)  
**Status:** Planned (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Cryptography (mTLS, X.509, TPM 2.0 / Secure Element)  
**Honesty boundary:** Host-reference assurance only. `crypto_validation=false` stand-in.

---

## 1. Purpose

Cryptography design for Project 05 USV. Defines mTLS, X.509 device identity, TPM 2.0 / Secure Element key storage, and security level target consistent with IEC 62443 SL-2.

---

## 2. Cryptographic baseline

| Attribute | Baseline value | Notes |
|---|---|---|
| Cryptography validation | `crypto_validation=false` | Stand-in only; no validated crypto |
| TLS version | TLS 1.2/1.3 | mTLS for USV-shore link |
| Device identity | X.509 certificate | TPM 2.0 / Secure Element key storage |
| Key exchange | ECDHE | Forward secrecy |
| Authentication | mTLS (client + server certificates) | Mutual authentication |
| Anti-replay | Nonce + timestamp + sequence number | MQTT 5 request/response |
| Certificate inventory | PKI / CA | Shore-side CA, CRL/OCSP |

---

## 3. Security components

| Component | Function | Location |
|---|---|---|
| TPM 2.0 / Secure Element | Hardware key storage | USV mission computer |
| HSM | CA key storage | Shore side (CA server) |
| PKI / CA | Certificate issuance and revocation | Shore side |
| mTLS termination | TLS termination and firewall | Shore gateway |

---

## 4. Security level (target)

| Attribute | Baseline value | Notes |
|---|---|---|
| IEC 62443 SL target | SL-2 | Target security level |
| IMO MSC.428(98) | Advisory | Maritime cyber risk management |
| IACS UR E26/E27 | Advisory | Ship cyber resilience |

---

## 5. Out of scope (cryptography)

- No validated cryptography (`crypto_validation=false`).
- No secure boot.
- No HSM deployment (shore side planned).
- No physical security testing.

---

**Honesty boundary:** Cryptography is host-reference only. `crypto_validation=false` stand-in. No physical cryptographic module exists.