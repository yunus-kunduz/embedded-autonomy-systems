# P7 — Autopilot

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P7 — Guidance & Control  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Speed/heading autopilot control loops  
**Honesty boundary:** Host-reference planning only.

---

## 1. Purpose

Speed/heading autopilot design for Project 05 USV. Defines control loops for surface speed and heading, settling times, and steady-state error targets.

---

## 2. Control loops

| Loop | Input | Output | Settling time | Steady-state error |
|---|---|---|---|---|
| Heading control | Heading command (deg) | Azimuth + thrust differential | <5 s | ±2° |
| Speed control | Speed command (m/s) | Thrust collective | Within ±0.1 m/s | ±0.1 m/s |

---

## 3. Control architecture

```
Heading command ─────────────┐
                             ├─► Heading PID/MPC ─────────┐
Current heading ─────────────┘                            │
                                                          ├─► Thruster allocation ────► Thrusters
Speed command ─────────────┐                              │
                             ├─► Speed PID/MPC ──────────┘
Current speed ───────────────┘
```

---

## 4. Control parameters (planning targets)

| Parameter | Value | Notes |
|---|---|---|
| Heading Kp | TBD | Tuned in simulation |
| Heading Ki | TBD | Eliminates steady-state error |
| Heading Kd | TBD | Dampens oscillations |
| Speed Kp | TBD | Tuned in simulation |
| Speed Ki | TBD | Eliminates steady-state error |
| Speed Kd | TBD | Dampens oscillations |
| Control loop rate | 100 Hz | Matches P5 embedded control |

---

## 5. Out of scope (autopilot)

- No physical thruster hardware testing.
- No at-sea tuning.
- No HIL deployment.

---

**Honesty boundary:** Autopilot design is host-reference only. Linear/kinematic simulation only.