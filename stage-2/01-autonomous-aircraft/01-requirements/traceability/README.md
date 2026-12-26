# P1 — Traceability Matrix

**Project:** 01 — Autonomous Aircraft (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P1 — CONOPS & Requirements  
**Status:** Draft (host-reference only)  
**Date:** 26 December 2026  
**Applies to:** All SYS/SWR/SAF requirements  
**Honesty boundary:** Host-reference planning only. No physical verification yet.

---

## 1. Purpose

Traceability matrix linking requirements → design → tests → standards. Every requirement has a unique ID and is traced through the V-model phases P0–P12. Consistent with Projects 01–04 layout (`00-program-management` … `14-external-validation-readiness`).

---

## 2. Requirements → Design → Tests → Standards traceability

| Req ID | Requirement summary | Design location | Test location | Standards reference | Phase |
|---|---|---|---|---|---|
| SYS-01 | Catamaran 3.5 m LOA × 1.55 m beam | `02-architecture/mechanical-architecture/` | `03-mechanical-and-hydrodynamics/analysis/` | RINA small-craft rules | P2/P3 |
| SYS-02 | Draft 0.35 m / appendage 0.55 m max | `03-mechanical-and-hydrodynamics/` | `03-mechanical-and-hydrodynamics/verification/` | IALA buoyage | P3/P9 |
| SYS-03 | 15 kg payload, 2 cells | `05-embedded-control/` (payload gate) | `08-mission-autonomy-and-failsafe/tests/` | IEC 61508 (fail-closed) | P5/P8 |
| SYS-04 | 48V DC bus | `04-power-and-energy/` | `04-power-and-energy/` | IEC 60092-202 | P4 |
| SYS-05 | LiFePO4 48V 50Ah battery | `04-power-and-energy/` | `04-power-and-energy/` | UN 38.3; IEC 62619 | P4 |
| SYS-06 | Cruise 2.5 m/s / max 4.0 m/s | `07-guidance-and-control/` | `07-guidance-and-control/` | — | P7 |
| SYS-07 | Endurance 6h cruise / 10h loiter | `04-power-and-energy/` | `09-verification-and-validation/` | — | P4/P9 |
| SYS-08 | RTK-GNSS ±0.5 m; heading ±1–2° | `06-navigation-and-fusion/` | `06-navigation-and-fusion/` | RTCM 10403 | P6/P9 |
| SYS-09 | Heading ±1–2° | `07-guidance-and-control/` | `07-guidance-and-control/` | — | P7 |
| SYS-10 | Harbor/inshore ~3 nm; depth 2–30 m | `08-mission-and-swarm/` | `09-verification-and-validation/` | IALA | P8/P9 |
| SYS-11 | Sea state 3 autonomous; recovery in sea state 2 | `03-mechanical-and-hydrodynamics/` | `09-verification-and-validation/` | — | P9 |
| SYS-12 | COLREGs Rules 8, 13–17 | `07-guidance-and-control/` (COLREGs module) | `09-verification-and-validation/` | COLREGs 1972 | P7/P9 |
| SYS-13 | `SURFACE_VEHICLE` role | `08-mission-and-swarm/swarm/` | `08-mission-autonomy-and-failsafe/tests/` | `swarm-core` schema v1 | P8 |
| SYS-14 | Never brain; never release authority | `02-architecture/system-architecture/` | `08-mission-autonomy-and-failsafe/tests/` | ADR-0001/0002 | P2/P8 |
| SYS-15 | Directive validation (geofence, energy, draft, payload, expiry) | `08-mission-and-swarm/swarm/usv_link.py` | `08-mission-autonomy-and-failsafe/tests/` | — | P8 |
| SYS-16 | `LOCAL_NED` frame; shared `GeoOrigin` | `08-mission-and-swarm/swarm/` | `08-mission-autonomy-and-failsafe/tests/` | — | P8 |
| SYS-17 | `stage2.swarm.v1` schema; HMAC-SHA256; anti-replay | `08-mission-and-swarm/swarm/` | `08-mission-autonomy-and-failsafe/tests/` | `swarm-core` | P8 |
| SYS-18 | `link_quality` 0–1; heartbeat 10–30 s | `08-mission-and-swarm/swarm/` | `09-verification-and-validation/` | — | P8/P9 |
| SYS-19 | Radio link latency 50–500 ms; store-and-forward | `08-mission-and-swarm/swarm/` | `09-verification-and-validation/` | ITU-R radio | P8 |
| SWR-01..SWR-24 | Software requirements | `05-embedded-control/`; `08-mission-and-swarm/swarm/` | `05-embedded-control/tests/`; `08-mission-autonomy-and-failsafe/tests/` | IEC 61508 | P5/P8 |
| SAF-01..SAF-10 | Safety requirements | `05-embedded-control/` (safety MCU) | `09-verification-and-validation/`; `10-safety-and-security/` | IEC 61508 SIL 2; ISO 12100 | P5/P9/P10 |

---

## 3. Standards applicability traceability

| Standard | Applicability | Related requirements | Phase introduced | Phase targeted for evidence |
|---|---|---|---|---|
| IMO MASS Code MSC.595(111) | Advisory (<500 GT) | SYS-14, SYS-15 | P0 | P10/P12 |
| COLREGs 1972 | Mandatory in principle | SYS-12, SAF-03 | P1 | P7/P9 |
| IEC 61508 | Reference (SIL 2 target) | SWR-12..SWR-15; SAF-01..SAF-10 | P2 | P10 |
| ISO 12100 | Reference (machinery risk) | SYS-20; SAF-02 | P1 | P10 |
| ISO 13849-1 | Reference (PL d/e) | SWR-14; SAF-03 | P2 | P10 |
| IEC 60945 | Reference (EMC/environmental) | SYS-04 | P4 | P9/P12 |
| IEC 60529 | Reference (IP56+) | SYS-04 | P3 | P9 |
| UN 38.3 / IEC 62133-2 / IEC 62619 | Required (battery) | SYS-05 | P4 | P9/P12 |
| RTCM 10403 | Advisory (RTK corrections) | SYS-08 | P6 | P9 |
| IEC 61162 / NMEA 0183/2000 | Advisory (marine bus) | SYS-16..SYS-19 | P6/P8 | P9 |
| IEC 62443 | Advisory (cybersecurity) | SWR-23; SWR-24 | P8 | P10/P11 |
| Turkish Limanlar Yönetmeliği 28453 | Required (permit) | SYS-10 | P0 | P12 |
| ABS / DNV / RINA | Advisory (classification) | SYS-01 | P2 | P12 |

---

## 4. Traceability rules

1. Every requirement has a unique ID (SYS-xx, SWR-xx, SAF-xx).
2. Every requirement has a verification method (simulation, test, review, analysis).
3. Every requirement is mapped to a phase where it is first introduced and validated.
4. Standards are applicability references until conformity assessment is commissioned (P10/P12).
5. Traceability is complete when every requirement has a design location, test location, and standards reference.

---

**Honesty boundary:** This traceability matrix is host-reference planning. No physical verification, certification, or compliance evidence exists. All standards listed are applicability references, not compliance claims.