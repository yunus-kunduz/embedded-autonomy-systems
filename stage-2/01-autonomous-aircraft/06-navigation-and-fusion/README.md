# P6 — Navigation & Fusion

**Project:** 01 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P6 — Navigation & Fusion  
**Status:** Draft (host-reference only)  
**Date:** 26 December 2026  
**Applies to:** ESKF, GNSS/RTK, speed log, dropout, dead reckoning  
**Honesty boundary:** Host-reference planning only. No real GNSS receiver, no RTK base station, no sea trial.

---

## 1. Purpose

Navigation and fusion architecture for Project 01 USV. Defines ESKF (Error-State Kalman Filter) fusing RTK-GNSS, IMU, compass, and speed log; GNSS dropout dead-reckoning behavior; navigation accuracy targets (±0.5 m RTK, ±1–2° heading); and RTCM 10403 correction input.

---

## 2. Navigation baseline

| Attribute | Baseline value | Source |
|---|---|---|
| Navigation frame | LOCAL_NED (x east, y north, z up) | Shared with swarm members |
| Tangent-plane origin | GeoOrigin | Common swarm picture |
| M_PER_DEG_LAT | 111320 m | WGS-84 bridge |
| GNSS/RTK accuracy | ±0.5 m (1σ) | RTK-GNSS |
| Heading accuracy | ±1° (GNSS compass) / ±2° (fluxgate) | CONOPS §2 |
| Update rate | GNSS 1–10 Hz; IMU 100–1000 Hz | Multi-rate fusion |
| Dead-reckoning drift | Bounded over 300 s GNSS outage | CONOPS §2 |

---

## 3. Sub-modules

| Sub-module | Description |
|---|---|
| `eskf/` | ESKF algorithm and C code structure |
| `gnss-rtk/` | RTK-GNSS interface and RTCM 10403 corrections |
| `dropout/` | GNSS dropout and dead reckoning |
| `verification/` | Verification criteria and test scenarios |

---

## 4. Key standards and references

| Standard | Applicability | Phase |
|---|---|---|
| RTCM 10403 series | Advisory (RTK/DGNSS corrections) | P6, P8 |
| NMEA 0183 / NMEA 2000 | Advisory (GNSS/echosounder interface) | P6 |
| IEC 61162-1 | Advisory (digital interfaces, serial) | P6, P8 |
| IEC 61162-3 | Reference (NMEA 2000 CAN) | P4, P8 |

---

## 5. Out of scope (P6)

- No real GNSS receiver; no RTK base station.
- No sea trial; all navigation validated in seeded simulation.
- No physical GNSS dropout testing.

---

**Honesty boundary:** All navigation and fusion values are host-reference planning estimates. No physical GNSS/RTK validation exists.