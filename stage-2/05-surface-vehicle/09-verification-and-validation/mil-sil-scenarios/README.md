# P9 — MIL/SIL Scenarios

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P9 — Verification & Validation  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** MIL wrappers over P3/P4/P6/P7 matrices; SIL rows from P5 host report  
**Honesty boundary:** Host-simulation only.

---

## 1. Purpose

MIL/SIL scenario definitions for Project 05 USV verification. MIL wrappers run over closed-form matrices from P3 (hydrostatics), P4 (power/energy), P6 (navigation), P7 (guidance/control). SIL rows come from P5 host report (embedded control checks).

---

## 2. MIL scenarios (model-in-the-loop)

| Scenario | Phase source | Matrix inputs | Expected outcome |
|---|---|---|---|
| Survey | P6/P7 | Waypoint list, RTK fix | Lawn-mower pattern completed |
| Inspection | P7 | Station-keeping tolerance | Hold within tolerance |
| Payload drop | P5/P8 | Interlocks all pass | Release → latch-out |
| Flooding / leak | P5/P9 | Leak injected | Thrusters safe, payload locked |
| Low battery | P4/P9 | SOC <30% / <20% | Return-home / hard abort |
| Comms loss | P8/P9 | Heartbeat timeout | HOLD / RETURN_HOME |
| COLREGs encounter | P7/P9 | Vessel crossing at CPA | Give-way action |
| Grounding / draft | P3/P5/P9 | Depth < draft limit | Stop, avoid, return-home |

---

## 3. SIL scenarios (software-in-the-loop)

| SIL row | Source | Checks | Status |
|---|---|---|---|
| SIL-01 | P5 host report | 57 checks, 0 failures, UBSan | Complete |
| SIL-02 | P5 host report | Watchdog timeout → motor-enable OFF | Complete |
| SIL-03 | P5 host report | Fail-safe thrust = 0 | Complete |
| SIL-04 | P5 host report | ESKF accuracy ±0.5 m | Complete |
| SIL-05 | P5 host report | Thruster allocation rank 2 | Complete |

**Target:** BLOCKED_NOT_EXECUTED (no physical HIL yet).

---

## 4. Monte Carlo seeded trials

| Attribute | Baseline value | Notes |
|---|---|---|
| Trials | 500 seeded trials | Seed 20261223 |
| Mission-complete | 182 trials | Reduced-order screening |
| Safe abort | 318 trials | Safe termination |
| Unsafe | 0 trials | Target: 0 unsafe in screening |

---

## 5. Out of scope (MIL/SIL)

- No physical HIL deployment.
- No pool or sea trial validation.
- No real sensor noise injection.

---

**Honesty boundary:** MIL/SIL scenarios are host-simulation only. 0 unsafe outcomes in reduced-order screening. No physical validation exists.