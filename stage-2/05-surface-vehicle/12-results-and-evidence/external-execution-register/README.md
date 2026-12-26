# P12 — External Execution Register

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P12 — External Validation Readiness (planned)  
**Status:** Planned (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** External execution register (all PLANNED_NOT_EXECUTED or NOT_EXECUTED)  
**Honesty boundary:** Host-reference planning only. 0 external executions.

---

## 1. Purpose

External execution register for Project 05 USV. Defines all external execution items, their status, and responsible parties. All items are PLANNED_NOT_EXECUTED or NOT_EXECUTED pending external execution and funding.

---

## 2. External execution register

| Item ID | Execution item | Description | Status | Responsible party | Target phase |
|---|---|---|---|---|---|
| EE-01 | Physical hull build | Catamaran hull construction (3.5 m LOA, 1.55 m beam) | PLANNED_NOT_EXECUTED | External shipyard | P12 |
| EE-02 | Pool / basin stability test | Intact stability validation (GM, righting lever) | PLANNED_NOT_EXECUTED | External test house | P12 |
| EE-03 | Sea trial endurance | 6 h cruise / 10 h loiter validation | PLANNED_NOT_EXECUTED | External test house | P12 |
| EE-04 | EMC chamber test | IEC 60945 / IEC 60533 compliance | PLANNED_NOT_EXECUTED | External lab | P12 |
| EE-05 | Battery-abuse test | UN 38.3 / IEC 62619 battery safety | PLANNED_NOT_EXECUTED | External lab | P12 |
| EE-06 | Real GNSS/RTK fix | RTK-GNSS ±0.5 m validation | PLANNED_NOT_EXECUTED | External test house | P12 |
| EE-07 | At-sea COLREGs | COLREGs Rules 8/13-17 compliance | PLANNED_NOT_EXECUTED | External test house | P12 |
| EE-08 | Physical payload drop | Single fail-closed payload gate physical test | PLANNED_NOT_EXECUTED | External test house | P12 |
| EE-09 | Real thruster failure | Single-thruster failure controllability | PLANNED_NOT_EXECUTED | External test house | P12 |
| EE-10 | Class certification | ABS/DNV/RINA I3P classification | PLANNED_NOT_EXECUTED | Class society | P12 |
| EE-11 | Turkish Limanlar Yönetmeliği permit | Harbor authority permit | PLANNED_NOT_EXECUTED | Liman Başkanlığı | P12 |
| EE-12 | ITU-R radio-link licensing | VHF/LTE radio licensing | PLANNED_NOT_EXECUTED | Regulatory authority | P12 |
| EE-13 | Flag-state authorization | National small-craft registration | PLANNED_NOT_EXECUTED | Flag state | P12 |
| EE-14 | Insurance coverage | Marine insurance for USV operation | PLANNED_NOT_EXECUTED | Insurance provider | P12 |
| EE-15 | Partner engagement (HAVELSAN) | USV/GCS integration partnership | PLANNED_NOT_EXECUTED | HAVELSAN | P12 |
| EE-16 | Partner engagement (ASELSAN) | Radar/VTS/deniz sistemi entegrasyonu | PLANNED_NOT_EXECUTED | ASELSAN | P12 |
| EE-17 | Class society engagement | ABS/DNV/RINA preliminary discussion | PLANNED_NOT_EXECUTED | Class society | P12 |
| EE-18 | Conformity assessment | External conformity assessment commissioning | PLANNED_NOT_EXECUTED | Conformity assessor | P12 |
| EE-19 | SIL/PL determination | Formal SIL/PL assessment | PLANNED_NOT_EXECUTED | Safety auditor | P12 |
| EE-20 | Cybersecurity validation | IEC 62443 SL-2 external validation | PLANNED_NOT_EXECUTED | Security auditor | P12 |
| EE-21 | Release authorization | Final operational release authorization | PLANNED_NOT_EXECUTED | Review board | P12 |

---

## 3. Execution status summary

| Status | Count | Items |
|---|---|---|
| PLANNED_NOT_EXECUTED | 21 | EE-01 through EE-21 |
| NOT_EXECUTED | 0 | — |
| EXECUTED | 0 | — |

**Total: 21 items, 0 executed.**

---

## 4. Execution dependencies

| Item ID | Depends on |
|---|---|
| EE-01 | P3 closed-form hydrostatics; external funding |
| EE-02 | EE-01 (hull must exist) |
| EE-03 | EE-01, EE-02 |
| EE-04 | P4 power architecture; external lab |
| EE-05 | P4 battery pack design; external lab |
| EE-06 | P6 RTK-GNSS interface; real base station |
| EE-07 | P7 COLREGs simulation validation |
| EE-08 | P8 payload gate implementation |
| EE-09 | P7 thruster allocation validation |
| EE-10 | P10 safety case; class society engagement |
| EE-11 | P0 permit application |
| EE-12 | P8 radio link model; regulatory application |
| EE-13 | P0 flag-state rules |
| EE-14 | P12 insurance assessment |
| EE-15 | P12 partnership agreement |
| EE-16 | P12 partnership agreement |
| EE-17 | P12 class society contact |
| EE-18 | P10 compliance roadmap |
| EE-19 | P10 safety case |
| EE-20 | P10 STRIDE; P11 cryptography |
| EE-21 | All EE-01 through EE-20 |

---

## 5. Out of scope (external execution register)

- No external executions performed.
- No execution results available.
- No certification evidence exists.

---

**Honesty boundary:** External execution register is host-reference only. 0 external executions. All items PLANNED_NOT_EXECUTED.