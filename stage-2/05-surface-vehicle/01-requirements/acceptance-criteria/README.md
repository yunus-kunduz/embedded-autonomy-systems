# P1 — Acceptance Criteria

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P1 — CONOPS & Requirements  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** All SYS/SWR/SAF requirements  
**Honesty boundary:** Host-reference planning only. No physical verification yet.

---

## 1. Purpose

Acceptance criteria and verification methods for every requirement in `system-requirements/`, `software-requirements/`, and `safety-requirements/`. Each requirement has a unique ID and a verification method linked to phases P2–P9.

---

## 2. Platform requirements acceptance criteria

| ID | Acceptance criterion | Verification method | Phase |
|---|---|---|---|
| SYS-01 | Catamaran hull-form trade note completed; monohull retained as traded option | Design review; closed-form hydrostatics | P2/P3 |
| SYS-02 | Draft/grounding limit (0.55 m max appendage; avoid <1.0 m water) enforced in simulation | Hydrostatics analysis; draft limit test | P3/P9 |
| SYS-03 | 15 kg payload in 2 cells; single fail-closed gate denies when interlocks fail | Payload gate test (15 cases) | P5/P8 |
| SYS-04 | 48 V DC bus design; fuse/contactor/EPO coordination | Electrical design review | P4 |
| SYS-05 | LiFePO4 48 V 50 Ah pack; energy budget closed (6h cruise / 10h loiter) | Energy simulation; battery spec review | P4 |
| SYS-06 | Cruise 2.5 m/s / max 4.0 m/s achieved in kinematic simulation | Thruster allocation test | P7 |
| SYS-07 | Endurance model validated in seeded simulation (Monte Carlo) | Energy budget simulation | P4/P9 |
| SYS-08 | ESKF final error ≤0.5 m (RTK) / heading ±1–2° in seeded 300 s simulation | Navigation simulation; dropout analysis | P6/P9 |
| SYS-09 | Heading settling <5 s within ±2°; speed settling within ±0.1 m/s | Control loop test | P7 |
| SYS-10 | All 5 missions execute in simulator (survey, inspection, payload drop, SAR, boundary) | Mission state machine test | P8/P9 |
| SYS-11 | Sea state 3 autonomous operation; recovery in sea state 2 | Sea-state simulation | P9 |
| SYS-12 | COLREGs encounter scenario demonstrates early, unambiguous give-way action | COLREGs simulation (DCPA/TCPA) | P7/P9 |
| SYS-13 | `SURFACE_VEHICLE` role added to `swarm-core`; adapter passes swarm-core tests | Swarm-core integration test | P8 |
| SYS-14 | USV never brain; never release authority; `crew_approved=true` enforced | Authority test | P8/P10 |
| SYS-15 | Bad directives (geofence, energy, draft, payload, expiry) rejected, never executed | Directive validation test | P8 |

---

## 3. Interface requirements acceptance criteria

| ID | Acceptance criterion | Verification method | Phase |
|---|---|---|---|
| SYS-16 | `LOCAL_NED` frame used in all `MEMBER_STATE` positions; shared `GeoOrigin` | Swarm message test | P8 |
| SYS-17 | `stage2.swarm.v1` schema used; HMAC-SHA256 reference auth; anti-replay | Message contract test | P8 |
| SYS-18 | `link_quality` 0–1 reported; heartbeat timeout 10–30 s configurable | Link quality test | P8/P9 |
| SYS-19 | Radio link latency model 50–500 ms; store-and-forward implemented | Link model test | P8 |

---

## 4. Safety requirements acceptance criteria

| ID | Acceptance criterion | Verification method | Phase |
|---|---|---|---|
| SAF-01 | Leak → thrusters safe, payload locked, return-home/hold | Safety MCU fault injection | P5/P9/P10 |
| SAF-02 | Capsizing risk → return to harbor; draft/sea-state limits | Stability simulation | P3/P9 |
| SAF-03 | Collision risk → give-way action; CPA/TCPA computed; speed reduced | COLREGs scenario | P7/P9 |
| SAF-04 | Single-thruster failure → limited control at reduced speed; return-home | Failure controllability test | P7/P9 |
| SAF-05 | Comms loss → own lost-link plan; HOLD or RETURN_HOME; beacon | Lost-link test | P8/P9 |
| SAF-06 | Grounding/draft exceedance → stop-and-assess; return-home | Draft limit test | P3/P5/P9 |
| SAF-07 | Battery <30% SOC → return-home; <20% → hard abort; 40 V → BMS cut-off | Energy test | P4/P9 |
| SAF-08 | GNSS/RTK loss → dead-reckoning bound; outlier rejection; hold | Navigation dropout test | P6/P9 |
| SAF-09 | Payload release failure → latch-out; no uncontrolled drop; new crew cycle | Payload gate negative tests | P5/P8/P9 |
| SAF-10 | Sensor failure → degrade mission; flag data invalid; safe transit or return-home | Sensor failure test | P6/P9 |

---

## 5. Software requirements acceptance criteria

| ID | Acceptance criterion | Verification method | Phase |
|---|---|---|---|
| SWR-01 | Mission computer runs perception, planning, operator interface | Design review | P2/P5 |
| SWR-02 | Mission computer advisory only; no thruster/payload-release authority | Authority test | P8 |
| SWR-03 | ESKF at 100 Hz on STM32H7; <100 KB RAM | Navigation simulation | P6 |
| SWR-04 | Edge AI object detection (collision avoidance) | AI inference test | P7/P9 |
| SWR-05 | MQTT 5.0 + Sparkplug B swarm communication | Swarm integration test | P8 |
| SWR-06 | `MEMBER_STATE.role = SURFACE_VEHICLE` | Message test | P8 |
| SWR-07 | Speed/heading autopilot loops | Control test | P7 |
| SWR-08 | Differential azimuthing thruster allocation; rank 2 | Allocation test | P7 |
| SWR-09 | Single-thruster failure controllable | Failure test | P7/P9 |
| SWR-10 | Soft-start and slew-rate limits on thruster commands | Transient test | P4/P7 |
| SWR-11 | Real-time controller ↔ safety MCU UART/RS485 | Interface test | P5 |
| SWR-12 | Safety MCU owns leak/grounding/over-depth/motor-enable | Safety test | P5 |
| SWR-13 | Independent watchdog; heartbeat from mission computer | Watchdog test | P5/P11 |
| SWR-14 | Motor-enable relay physically cut on fault (NE signal + NO contact) | Fail-safe test | P5/P10 |
| SWR-15 | Thrusters-to-safe-state on watchdog timeout or fault | Safe-state test | P5/P10 |
| SWR-16 | `SURFACE_VEHICLE` role in `swarm-core` | Role test | P8 |
| SWR-17 | Directive validation against geofence, energy, draft, payload, expiry | Directive validation test | P8 |
| SWR-18 | `payload_required` only if `crew_approved=true` | Authority test | P8 |
| SWR-19 | Rejected directives acknowledged as rejected, never executed | Directive test | P8 |
| SWR-20 | `PAYLOAD_PROPOSAL` with all required fields | Payload test | P8 |
| SWR-21 | `PAYLOAD_DECISION` advisory to local gate | Authority test | P8 |
| SWR-22 | `LOST_LINK_PLAN` with action, rally point, duration, autonomous flag | Lost-link test | P8/P9 |
| SWR-23 | Anti-replay: sequence per sender; 30 s stale threshold | Security test | P8/P10 |
| SWR-24 | `EXCLUDED_BODY_KEYS` enforced | Security test | P8/P10 |

---

**Honesty boundary:** All acceptance criteria are host-reference planning. No physical verification has been conducted. Exit criteria for P1 require all requirements baselined with IDs and verification methods; traceability complete; COLREGs and harbor-rule obligations captured as requirements.