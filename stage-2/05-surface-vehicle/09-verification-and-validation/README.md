# P9 — Verification and Validation

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P9 — Verification & Validation  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** MIL/SIL scenarios, test cards, Monte Carlo, requirement coverage  
**Honesty boundary:** Host-simulation only. Physical test cards NOT_EXECUTED.

---

## 1. Purpose

Verification and validation architecture for Project 05 USV. Defines MIL/SIL scenario suite mapped to phases P3–P8, Monte Carlo seeded trials, test cards (host + physical NOT_EXECUTED), requirement coverage matrix, and boundary/edge-case checks.

---

## 2. Scenario suite

| Scenario | Trigger | Expected safe behavior | Phase mapped |
|---|---|---|---|
| Survey | Bathymetry waypoint list | Lawn-mower pattern, echosounder logging, RTK fix | P6/P7/P9 |
| Inspection | Fixed station hold | Station-keep within tolerance, sensor sampling | P7/P9 |
| Payload drop | Surveyed site + crew approval | Gate evaluates interlocks → release → latch-out | P5/P8/P9 |
| Flooding / leak | Leak injected | Thrusters safe, payload locked, return-home | P5/P9/P10 |
| Low battery | Battery <20% / reserve | Return-home; depletion → thrusters safe | P4/P9/P10 |
| Comms loss | Heartbeat timeout | Own lost-link plan: HOLD / RETURN_HOME, beacon | P8/P9/P10 |
| COLREGs encounter | Vessel crossing at CPA < limit | Give-way / early action, speed reduction | P7/P9 |
| Grounding / draft limit | Depth < draft limit | Stop, avoid, return-home | P3/P5/P9/P10 |

---

## 3. Sub-modules

| Sub-module | Description |
|---|---|
| `mil-sil-scenarios/` | MIL wrappers over P3/P4/P6/P7 matrices; SIL rows from P5 host report |
| `test-cards/` | Test cards (9 host + 9 physical NOT_EXECUTED) |
| `monte-carlo/` | Monte Carlo seeded trials (500 trials) |
| `requirement-coverage/` | Requirement coverage matrix (54/54) |
| `boundary-checks/` | Boundary/edge-case results |

---

## 4. Key standards and references

| Standard | Applicability | Phase |
|---|---|---|
| IEC 60812 / IEC 61025 | Mandatory method (FMEA/FTA) | P10 |
| COLREGs 1972 | Mandatory in principle | P1, P7, P9 |

---

## 5. Out of scope (P9)

- No pool, sea, or basin trial.
- No EMC chamber testing.
- No battery-abuse testing.
- No physical HIL deployment.
- All physical test cards explicitly NOT_EXECUTED.

---

**Honesty boundary:** P9 outputs are host-simulation only. 0 unsafe outcomes in reduced-order screening. Physical cards recorded as NOT_EXECUTED; no certification evidence claimed.