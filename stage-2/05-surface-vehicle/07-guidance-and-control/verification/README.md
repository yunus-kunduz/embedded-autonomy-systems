# P7 — Verification

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P7 — Guidance & Control  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Verification criteria and test scenarios  
**Honesty boundary:** Host-reference planning only.

---

## 1. Purpose

Verification criteria for Project 05 USV guidance and control. Defines control loop performance, thruster allocation, failure controllability, and COLREGs encounter test scenarios.

---

## 2. Control loop verification

| Parameter | Target | Verification method | Phase |
|---|---|---|---|
| Heading settling | <5 s within ±2° | Control loop simulation | P7 |
| Speed settling | Within ±0.1 m/s | Control loop simulation | P7 |
| Steady-state heading error | ±2° | Seeded simulation | P7 |
| Steady-state speed error | ±0.1 m/s | Seeded simulation | P7 |

---

## 3. Thruster allocation verification

| Parameter | Target | Verification method | Phase |
|---|---|---|---|
| Allocation rank | 2 (2 thrusters) | Matrix rank check | P7 |
| Pseudo-inverse residual | ~1e-16 | Numerical check | P7 |
| Single-thruster failure | Limited control; heading within ±5° at reduced speed | Failure simulation | P7/P9 |
| Saturation handling | Commands within thruster limits | QP constraint check | P7 |

---

## 4. COLREGs encounter verification

| Scenario | Trigger | Expected behavior | Phase mapped |
|---|---|---|---|
| Head-on encounter | Target on reciprocal course | Both alter to starboard; port-to-port pass | P7/P9 |
| Crossing encounter | Target on starboard side | USV gives way; early and substantial action | P7/P9 |
| Crossing encounter | Target on port side | USV stand-on; maintain course/speed | P7/P9 |
| Overtaking | USV overtaking target | USV keeps clear; give-way | P7/P9 |
| COLREGs violation | DCPA < D_safe AND 0 < TCPA < T_horizon | Give-way action executed before CPA | P7/P9 |

---

## 5. Pass/fail criteria

| Criterion | Pass condition |
|---|---|
| Heading control | Settling <5 s within ±2°; steady-state error ≤±2° |
| Speed control | Settling within ±0.1 m/s; steady-state error ≤±0.1 m/s |
| Thruster allocation | Allocation rank = 2; pseudo-inverse residual ~1e-16 |
| Single-thruster failure | Heading maintained within ±5° at reduced speed |
| COLREGs encounter | Early and unambiguous give-way action; DCPA > D_safe |

---

## 6. Out of scope (verification)

- No at-sea COLREGs evidence.
- No real vessel encounter testing.
- No physical thruster hardware testing.

---

**Honesty boundary:** Verification criteria are host-reference only. Linear/kinematic simulation only.