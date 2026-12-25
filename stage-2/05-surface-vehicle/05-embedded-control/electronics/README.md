# P5 — Electronics

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P5 — Embedded Control  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Electronics design intent (PCB, connectors, power)  
**Honesty boundary:** Host-reference planning only. No physical electronics built.

---

## 1. Purpose

Electronics design intent for Project 05 USV. Defines PCB partitioning, connectors, power distribution, and safety-critical hardware separation.

---

## 2. PCB partitioning

| PCB | Responsibility | Safety-critical |
|---|---|---|
| Mission computer PCB | Perception, planning, HMI, edge AI, shore comms | No (advisory only) |
| Real-time controller PCB | Control loops, thruster allocation, sensor read | No (subject to safety MCU gate) |
| Safety MCU PCB | Leak, grounding, over-depth, motor-enable | Yes (independent) |

---

## 3. Connector and interface specifications

| Interface | Connector | Voltage | Current | Protection |
|---|---|---|---|---|
| Battery → PDU | Busbar / M8 lug | 48 V DC nominal | 200–400 A | Class T fuse |
| PDU → Thruster ESC | Circular marine connector | 48 V DC | 30 A cont / 60 A peak | Fuse per thruster |
| Mission computer ↔ Real-time controller | Circular marine connector | CAN-FD / UART | — | Marine-grade IP67 |
| Real-time controller ↔ Safety MCU | Terminal block | UART/RS485 | — | Safety-critical direct wiring |
| Safety MCU → Motor-enable relay | Direct wiring | 48 V DC (coil) | <1 A | Normally-energized + NO contact |

---

## 4. Safety-critical hardware separation

- Safety MCU on separate PCB or physically separated compartment.
- Motor-enable relay controlled by safety MCU only (physical cut, not software-only).
- Watchdog chain: mission computer heartbeat → safety MCU watchdog → motor-enable relay.
- Normally-energized signal + normally-open contact: power loss automatically cuts motor-enable.

---

## 5. Environmental requirements

| Requirement | Baseline value | Notes |
|---|---|---|
| Enclosure rating | IP66–IP68 | Electronics compartments |
| Conformal coating | Paralen/Kapton | Salt spray and humidity resistant |
| Operating temperature | –20 °C … +55 °C | Charge 0…+55 °C |
| Vibration/shock | Marine grade | Vibration/shock resistant mounting |

---

**Honesty boundary:** Electronics design is host-reference only. No physical PCB built; no environmental testing performed.