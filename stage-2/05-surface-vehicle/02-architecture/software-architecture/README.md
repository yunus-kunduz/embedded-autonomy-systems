# P2 — Software Architecture

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P2 — System & Standards Architecture  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** USV software architecture (layered: perception → planning → control → actuation)  
**Honesty boundary:** Host-reference planning only. No firmware deployed to physical hardware.

---

## 1. Purpose

Software architecture for Project 05 USV. Defines layered architecture, control-authority model, watchdog chain, and fail-safe design consistent with Projects 01–04 and IEC 61508 safety principles.

---

## 2. Layered architecture

```
┌─────────────────────────────────────────┐
│   MISSION COMPUTER (high-level)         │
│  • Perception (object detection, EO)    │
│  • Mission planning (path, waypoints)   │
│  • Operator interface (HMI)             │
│  • Edge AI (collision avoidance)        │
│  • Shore comms (MQTT 5.0 + Sparkplug B) │
│  ┌───────────────────────────────────┐  │
│  │  Advisory only — no direct thruster │  │
│  │  or payload-release authority       │  │
│  └───────────────────────────────────┘  │
└─────────────────────────────────────────┘
                    │ CAN-FD / UART (100 Hz setpoints)
                    ▼
┌─────────────────────────────────────────┐
│   REAL-TIME CONTROLLER (low-level)      │
│  • Speed/heading control loops          │
│  • Thruster allocation (azimuth)        │
│  • IMU / sensor read                    │
│  • Servo / ESC commands                 │
│  └───────────────────────────────────┘  │
│  Subject to safety MCU gate             │
└─────────────────────────────────────────┘
                    │ UART/RS485
                    ▼
┌─────────────────────────────────────────┐
│   SAFETY MCU (independent)              │
│  • Leak / grounding / over-depth        │
│  • Emergency ascent                     │
│  • Motor-enable relay (physical cut)    │
│  • Independent watchdog                 │
│  └───────────────────────────────────┘  │
│  Independent watchdog; heartbeat chain  │
└─────────────────────────────────────────┘
```

---

## 3. Control-authority model

| Level | Responsibility | Authority | Fail-safe on failure |
|---|---|---|---|
| Mission computer | Perception, planning, HMI, edge AI | Advisory only | Disabled; real-time controller continues |
| Real-time controller | Control loops, thruster allocation | Executes commands | Disabled by safety MCU |
| Safety MCU | Leak, grounding, over-depth, motor-enable | Independent; physically cuts motor-enable | Thrusters to safe state |

---

## 4. Watchdog chain

```
Mission computer heartbeat ─────────────► Safety MCU watchdog
                                          │
                                          ├─ Heartbeat OK → Motor-enable ON
                                          │
                                          └─ Heartbeat lost → Motor-enable OFF
                                                      │
                                                      ▼
                                              Thrusters to safe state (thrust = 0)
```

- Mission computer sends heartbeat to safety MCU.
- Safety MCU refreshes watchdog on heartbeat.
- On watchdog timeout, safety MCU physically cuts motor-enable relay (normally-energized signal + normally-open contact).

---

## 5. Fail-safe states

| State | Definition |
|---|---|
| Thrusters-to-safe-state | Thrust = 0; azimuth to centre (ahead or symmetrical) |
| Payload locked | Single fail-closed gate closed; used cell latched out |
| Return-home | Navigate to surface rally point; beacon; hold |
| Hold | Station-keep at current surface position; beacon |
| Drift/beacon | Critical battery: thrusters safe; drift; beacon only |

---

## 6. Software components

| Component | Location | Language | OS/RTOS |
|---|---|---|---|
| Mission computer software | `08-mission-and-swarm/mission/` | Python/C++ | Embedded Linux (Yocto/Buildroot) |
| Real-time controller firmware | `05-embedded-control/firmware/` | C | FreeRTOS / Zephyr |
| Safety MCU firmware | `05-embedded-control/firmware/` | C | Bare-metal / SAFERTOS |
| Swarm adapter (`usv_link.py`) | `08-mission-and-swarm/swarm/` | Python | Host reference |

---

## 7. Out of scope (software architecture)

- No certified RTOS selected (host-reference; Zephyr/FreeRTOS/SAFERTOS options in P5).
- No secure boot or validated cryptography (`crypto_validation=false` stand-in).
- No HIL deployment.
- No physical hardware interface testing.

---

**Honesty boundary:** This software architecture is host-reference only. No firmware has been deployed to physical hardware.