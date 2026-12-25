# P9 — Test Cards

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P9 — Verification & Validation  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Test cards (9 host + 9 physical NOT_EXECUTED)  
**Honesty boundary:** Host-simulation only. Physical cards NOT_EXECUTED.

---

## 1. Purpose

Test card definitions for Project 05 USV verification. 9 test cards executed in host simulation; 9 physical test cards recorded as NOT_EXECUTED pending external execution.

---

## 2. Test cards (host-executed)

| Card ID | Scenario | Phase | Result |
|---|---|---|---|
| TC-01 | Survey mission | P6/P7/P9 | PASS |
| TC-02 | Inspection / station-keep | P7/P9 | PASS |
| TC-03 | Payload drop | P5/P8/P9 | PASS |
| TC-04 | Flooding / leak | P5/P9/P10 | PASS |
| TC-05 | Low battery RTH | P4/P9/P10 | PASS |
| TC-06 | Comms loss lost-link | P8/P9/P10 | PASS |
| TC-07 | COLREGs encounter | P7/P9 | PASS |
| TC-08 | Grounding / draft limit | P3/P5/P9/P10 | PASS |
| TC-09 | Boundary / edge case | P3-P9 | PASS |

**Host results:** 9/9 PASS, 0 FAIL.

---

## 3. Test cards (physical — NOT_EXECUTED)

| Card ID | Scenario | Phase | Status |
|---|---|---|---|
| PTC-01 | Pool / basin stability | P3 | NOT_EXECUTED |
| PTC-02 | Sea trial endurance | P4 | NOT_EXECUTED |
| PTC-03 | EMC chamber test | P4 | NOT_EXECUTED |
| PTC-04 | Battery-abuse test | P4 | NOT_EXECUTED |
| PTC-05 | Real GNSS/RTK fix | P6 | NOT_EXECUTED |
| PTC-06 | At-sea COLREGs | P7 | NOT_EXECUTED |
| PTC-07 | Physical payload drop | P8 | NOT_EXECUTED |
| PTC-08 | Real thruster failure | P7 | NOT_EXECUTED |
| PTC-09 | Class certification evidence | P10/P12 | NOT_EXECUTED |

**Physical results:** 9/9 NOT_EXECUTED (external execution required).

---

## 4. Boundary checks

| Check | Description | Result |
|---|---|---|
| BC-01 | Draft limit enforcement | PASS |
| BC-02 | Geofence violation rejection | PASS |
| BC-03 | Energy reserve threshold | PASS |
| BC-04 | Lost-link timeout | PASS |
| BC-05 | Payload gate interlock denial | PASS |
| BC-06 | Watchdog timeout → safe state | PASS |
| BC-07 | COLREGs DCPA/TCPA boundary | PASS |
| BC-08 | GNSS dropout drift bound | PASS |
| BC-09 | Thruster saturation limit | PASS |
| BC-10 | Battery cut-off voltage | PASS |

**Boundary results:** 10/10 checks, 0 forbidden hits.

---

## 5. Out of scope (test cards)

- No physical pool, basin, or sea trial.
- No EMC chamber testing.
- No battery-abuse testing.
- No class certification evidence.

---

**Honesty boundary:** Test cards are host-simulation only. Physical cards explicitly NOT_EXECUTED; no certification evidence claimed.