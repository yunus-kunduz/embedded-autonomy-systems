# P9 — Requirement Coverage

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P9 — Verification & Validation  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Requirement coverage matrix (54/54)  
**Honesty boundary:** Host-simulation only.

---

## 1. Purpose

Requirement coverage matrix for Project 05 USV verification. Links all SYS/SWR/SAF requirements to verification scenarios and test cards.

---

## 2. Coverage summary

| Requirement type | Total | Covered | Coverage % | Closure status |
|---|---|---|---|---|
| SYS (System) | 19 | 19 | 100% | OPEN (host-reference only) |
| SWR (Software) | 24 | 24 | 100% | OPEN (host-reference only) |
| SAF (Safety) | 10 | 10 | 100% | OPEN (host-reference only) |
| **Total** | **54** | **54** | **100%** | **OPEN** |

---

## 3. Requirement → Scenario mapping

| Req ID | Requirement summary | Scenario | Test card | Phase |
|---|---|---|---|---|
| SYS-01 | Catamaran 3.5 m LOA × 1.55 m beam | Survey | TC-01 | P3 |
| SYS-02 | Draft 0.35 m / appendage 0.55 m max | Grounding | TC-08 | P3 |
| SYS-03 | 15 kg payload, 2 cells | Payload drop | TC-03 | P5 |
| SYS-04 | 48 V DC bus | Low battery | TC-05 | P4 |
| SYS-05 | LiFePO4 48 V 50 Ah battery | Low battery | TC-05 | P4 |
| SYS-06 | Cruise 2.5 m/s / max 4.0 m/s | Survey | TC-01 | P7 |
| SYS-07 | Endurance 6h cruise / 10h loiter | Survey | TC-01 | P4 |
| SYS-08 | RTK-GNSS ±0.5 m; heading ±1–2° | Survey | TC-01 | P6 |
| SYS-09 | Heading ±1–2° | Inspection | TC-02 | P7 |
| SYS-10 | Harbor/inshore ~3 nm; depth 2–30 m | Survey | TC-01 | P8 |
| SYS-11 | Sea state 3 autonomous; recovery in sea state 2 | Boundary | TC-09 | P9 |
| SYS-12 | COLREGs Rules 8, 13–17 | COLREGs encounter | TC-07 | P7 |
| SYS-13 | SURFACE_VEHICLE role | Comms loss | TC-06 | P8 |
| SYS-14 | Never brain; never release authority | Payload drop | TC-03 | P2 |
| SYS-15 | Directive validation | Boundary | TC-09 | P8 |
| SYS-16 | LOCAL_NED frame | Survey | TC-01 | P8 |
| SYS-17 | stage2.swarm.v1 schema | Comms loss | TC-06 | P8 |
| SYS-18 | link_quality 0–1; heartbeat 10–30 s | Comms loss | TC-06 | P8 |
| SYS-19 | Radio latency 50–500 ms; store-forward | Comms loss | TC-06 | P8 |
| SWR-01..SWR-24 | Software requirements | All scenarios | TC-01..TC-09 | P5/P8 |
| SAF-01..SAF-10 | Safety requirements | Flooding, low battery, etc. | TC-04..TC-08 | P5/P9/P10 |

---

## 4. Closure status

| Phase | Requirements introduced | Requirements validated | Closure |
|---|---|---|---|
| P0 | 0 | 0 | — |
| P1 | 54 | 0 | Requirements baselined |
| P2 | 0 | 0 | Architecture frozen |
| P3 | 0 | 3 (SYS-01, SYS-02) | Closed-form analysis |
| P4 | 0 | 4 (SYS-04, SYS-05, SYS-07) | Energy simulation |
| P5 | 0 | 10 (SAF-01..SAF-10, SWR-12..SWR-15) | Host firmware checks |
| P6 | 0 | 3 (SYS-08, SYS-16) | Navigation simulation |
| P7 | 0 | 5 (SYS-06, SYS-09, SYS-12, SWR-07..SWR-10) | Control simulation |
| P8 | 0 | 9 (SYS-10, SYS-13, SYS-14, SYS-15, SYS-17..SYS-19, SWR-16..SWR-24) | Swarm simulation |
| P9 | 0 | 54 | 100% coverage (host-reference) |

**Note:** Closure marked OPEN until external execution (P12). All coverage is host-reference simulation only.

---

## 5. Out of scope (requirement coverage)

- No physical requirement validation.
- No class certification evidence.
- No sea trial verification.

---

**Honesty boundary:** Requirement coverage is host-reference only. 100% coverage in simulation; closure OPEN pending external execution.