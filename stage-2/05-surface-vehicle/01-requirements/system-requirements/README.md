# P1 — System Requirements (SYS)

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P1 — CONOPS & Requirements  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** USV platform, all subsystems  
**Honesty boundary:** Host-reference planning only. No physical verification yet.

---

## 1. Purpose

System-level requirements for the USV platform, derived from the CONOPS (`conops/`) and Project 05 definition. These requirements are traced to design, tests, and standards in `traceability/`.

---

## 2. Platform requirements

| ID | Requirement | Source | Verification |
|---|---|---|---|
| SYS-01 | USV shall be a catamaran, 3.5 m LOA × 1.55 m beam, ~150 kg displacement | CONOPS §2 | Design review (P2/P3) |
| SYS-02 | USV shall have 0.35 m hull draft and 0.55 m max appendage draft | CONOPS §2 | Hydrostatics analysis (P3) |
| SYS-03 | USV shall carry 15 kg payload in 2 cells | CONOPS §2 | Payload gate test (P5/P8) |
| SYS-04 | USV shall use 48 V DC nominal power bus | CONOPS §2 | Electrical test (P4) |
| SYS-05 | USV shall use LiFePO4 48 V 50 Ah battery (~2.4 kWh, 20% reserve) | CONOPS §2 | Energy budget (P4) |
| SYS-06 | USV shall cruise at 2.5 m/s and reach 4.0 m/s maximum | CONOPS §2 | Thruster allocation test (P7) |
| SYS-07 | USV shall achieve ≈6 h cruise / ≈10 h loiter endurance | CONOPS §2 | Energy simulation (P4/P9) |
| SYS-08 | USV shall navigate with RTK-GNSS ±0.5 m (1σ) accuracy | CONOPS §2 | ESKF simulation (P6/P9) |
| SYS-09 | USV shall maintain heading within ±1–2° | CONOPS §2 | Control test (P7) |
| SYS-10 | USV shall operate in harbor/inshore within ~3 nm of shore, depth 2–30 m | CONOPS §2 | Mission simulation (P8/P9) |
| SYS-11 | USV shall operate up to sea state 3 autonomously; recover in sea state 2 | CONOPS §2 | Sea-state simulation (P9) |
| SYS-12 | USV shall comply with COLREGs 1972 (Rules 8, 13–17) | CONOPS §5 | COLREGs scenario (P7/P9) |
| SYS-13 | USV shall join Stage 2 swarm as `SURFACE_VEHICLE` | CONOPS §4 | Swarm-core integration test (P8) |
| SYS-14 | USV shall never be the swarm brain; never have release authority | CONOPS §4 | Architecture review (P2) |
| SYS-15 | USV shall validate every directive against geofence, energy, draft/grounding limit, payload state, task expiry | CONOPS §5 | Directive validation test (P8) |

---

## 3. Interface requirements

| ID | Requirement | Source | Verification |
|---|---|---|---|
| SYS-16 | USV shall use `LOCAL_NED` navigation frame (x east, y north, z up) | CONOPS §4 | Swarm-core test (P8) |
| SYS-17 | USV shall use `stage2.swarm.v1` message schema | ADR-0002 | Message contract test (P8) |
| SYS-18 | USV shall report `link_quality` 0–1 in `MEMBER_STATE` | ADR-0002 | Link test (P8/P9) |
| SYS-19 | USV shall support radio link latency 50–500 ms (RF/LTE/Wi-Fi) | ADR-0002 | Link model test (P8) |

---

## 4. Safety requirements (platform level)

| ID | Requirement | Source | Verification |
|---|---|---|---|
| SYS-20 | USV shall be civil and unarmed; no weapon/effector/targeting | CONOPS §5 | Design review (P2) |
| SYS-21 | USV shall implement single fail-closed payload gate under crew authority | ADR-0001 | Payload gate test (P5/P8) |
| SYS-22 | USV shall require `crew_approved=true` for payload release tasks | ADR-0001/0002 | Authority test (P8) |
| SYS-23 | USV shall execute own lost-link plan (HOLD or RETURN_HOME) on heartbeat timeout | ADR-0002 | Lost-link test (P8/P9) |
| SYS-24 | USV shall reject bad directives (geofence, energy, draft, payload, expiry violations) | CONOPS §5 | Directive validation test (P8) |
| SYS-25 | USV shall have independent safety MCU owning leak/grounding/over-depth/motor-enable | ADR-0001 | Safety MCU test (P5) |

---

**Honesty boundary:** All system requirements are host-reference planning values. No physical verification has been conducted.