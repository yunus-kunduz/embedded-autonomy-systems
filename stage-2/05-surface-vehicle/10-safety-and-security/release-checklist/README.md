# P10 — Release Checklist

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P10 — Safety & Security  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Release checklist (blocking items, release NOT_AUTHORIZED)  
**Honesty boundary:** Host-reference assurance only. Release NOT_AUTHORIZED pending external evidence.

---

## 1. Purpose

Release checklist for Project 05 USV. Defines blocking items and release status consistent with P10 safety case and P12 external validation readiness. Release remains NOT_AUTHORIZED until external evidence exists.

---

## 2. Release checklist

| # | Checklist item | Status | Blocking |
|---|---|---|---|
| RC-01 | Charter and ADRs accepted (P0) | Complete | No |
| RC-02 | Risk register baselined (P0) | Complete | No |
| RC-03 | Requirements baselined with traceability (P1) | Complete | No |
| RC-04 | Architecture and ICD frozen as host-reference (P2) | Complete | No |
| RC-05 | Closed-form hydrostatics/stability complete (P3) | Complete | No |
| RC-06 | Power/energy budget closed; BMS spec defined (P4) | Complete | No |
| RC-07 | RTOS ported; ESKF on STM32H7 (P5) | Complete | No |
| RC-08 | Navigation simulation meets ±0.5 m target (P6) | Complete | No |
| RC-09 | Control checks pass; COLREGs scenario in simulation (P7) | Complete | No |
| RC-10 | All 5 missions in simulator; swarm adapter passes (P8) | Complete | No |
| RC-11 | MIL/SIL wrappers pass; requirement coverage 100% (P9) | Complete | No |
| RC-12 | FMEA/FTA/STRIDE complete; safety case outline reviewed (P10) | Complete | No |
| RC-13 | Physical hull build | BLOCKED | Yes |
| RC-14 | Pool / basin / sea trial | BLOCKED | Yes |
| RC-15 | Class / flag-state certification | BLOCKED | Yes |
| RC-16 | EMC chamber testing | BLOCKED | Yes |
| RC-17 | Battery-abuse / UN 38.3 / IEC 62619 qualification | BLOCKED | Yes |
| RC-18 | Radio-link licensing | BLOCKED | Yes |
| RC-19 | Harbor authority permit | BLOCKED | Yes |
| RC-20 | Validated cryptography / secure boot | BLOCKED | Yes |

---

## 3. Release status

| Field | Value |
|---|---|
| Release status | NOT_AUTHORIZED |
| Blocking items | 8 (RC-13 through RC-20) |
| Non-blocking items | 12 (RC-01 through RC-12) |
| External execution required | Yes (all blocking items) |
| PRR status | PRR_NOT_READY_EXTERNAL_EXECUTION_REQUIRED |

---

## 4. Blocking item details

| ID | Item | Required action | Phase |
|---|---|---|---|
| RC-13 | Physical hull build | External hull build + funding | P12 |
| RC-14 | Pool / basin / sea trial | Schedule basin/sea trial | P12 |
| RC-15 | Class / flag-state certification | Engage ABS/DNV/RINA for I3P | P12 |
| RC-16 | EMC chamber testing | External lab (IEC 60945 / IEC 60533) | P12 |
| RC-17 | Battery-abuse qualification | UN 38.3 + IEC 62619 external lab | P12 |
| RC-18 | Radio-link licensing | ITU-R radio licensing | P12 |
| RC-19 | Harbor authority permit | Turkish Limanlar Yönetmeliği application | P12 |
| RC-20 | Validated cryptography / secure boot | IEC 62443 SL-2; mTLS + X.509 | P11/P12 |

---

## 5. Out of scope (release checklist)

- No operational release authorized.
- No class certification claimed.
- No seaworthiness claim.
- No physical evidence exists.

---

**Honesty boundary:** Release checklist is host-reference only. Release remains NOT_AUTHORIZED pending external execution of all 8 blocking items. No operational-release claim is made.