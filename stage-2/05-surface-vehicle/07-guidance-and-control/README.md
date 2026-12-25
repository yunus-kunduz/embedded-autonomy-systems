# P7 — Guidance and Control

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P7 — Guidance & Control  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Speed/heading autopilot, thruster allocation, failure controllability, COLREGs encounter  
**Honesty boundary:** Host-reference planning only. Linear/kinematic simulation only. No at-sea COLREGs evidence.

---

## 1. Purpose

Guidance and control architecture for Project 05 USV. Defines speed/heading autopilot control loops, differential azimuthing thruster allocation, single-thruster failure controllability, and COLREGs encounter scenarios (DCPA/TCPA, give-way).

---

## 2. Control baseline

| Attribute | Baseline value | Source |
|---|---|---|
| Control frame | LOCAL_NED (x east, y north, z up) | Shared with swarm members |
| Control loop rate | 100 Hz | P5 embedded control |
| Heading settling | <5 s within ±2° | CONOPS §2 |
| Speed settling | Within ±0.1 m/s | CONOPS §2 |
| Thruster allocation rank | 2 (2 thrusters) | Underactuated (no independent sway) |
| Azimuth range | ±30° | Differential vectoring |
| COLREGs compliance | Rules 8, 13–17 | Mandatory in principle |

---

## 3. Sub-modules

| Sub-module | Description |
|---|---|
| `autopilot/` | Speed/heading autopilot control loops |
| `thruster-allocation/` | Differential azimuthing thruster allocation, pseudo-inverse, saturation |
| `colregs/` | COLREGs encounter (DCPA/TCPA, give-way, Rules 8/13–17) |
| `verification/` | Verification criteria and test scenarios |

---

## 4. Key standards and references

| Standard | Applicability | Phase |
|---|---|---|
| COLREGs 1972 | Mandatory in principle | P1, P7, P9 |
| IMO MSC.595(111) | Advisory (MASS Code) | P0, P10, P12 |

---

## 5. Out of scope (P7)

- No at-sea COLREGs evidence.
- No physical thruster hardware testing.
- No real vessel encounter testing.

---

**Honesty boundary:** All guidance and control values are host-reference planning estimates. Linear/kinematic simulation only.