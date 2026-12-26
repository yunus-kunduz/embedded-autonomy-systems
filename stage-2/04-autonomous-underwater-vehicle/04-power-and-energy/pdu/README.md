# P4 — PDU (Power Distribution Unit)

**Project:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Phase:** P4 — Power & Energy  
**Status:** Draft (host-reference only)  
**Date:** 26 December 2026  
**Applies to:** 48V DC bus distribution, fuse/contactor/EPO coordination  
**Honesty boundary:** Host-reference planning only. No physical PDU built.

---

## 1. Purpose

Power Distribution Unit design for Project 04 AUV. Defines 48V DC bus architecture, fuse protection, contactor control, emergency power off (EPO), and selective coordination.

---

## 2. PDU components

| Component | Specification | Function |
|---|---|---|
| Main fuse | Class T (Littelfuse JLLN) or MEGA/CNN | 58V rated, 200–400A; short-circuit protection near battery |
| Contactor | Magnetic latching | 48V DC / 200A+; battery-bus connection; EPO controlled |
| Branch fuses | Per thruster/converter | Rated per load; selective coordination |
| DC breakers | Marine rated | 48V DC; overload protection |

---

## 3. Bus architecture

| Bus | Description |
|---|---|
| Main bus | Single 48V DC bus from battery through main fuse and contactor |
| Auxiliary bus | Separate bus for low-voltage logic (BMS, safety MCU, control computer) |
| Busbars | Positive and negative separate; <3% voltage drop |

---

## 4. Emergency Power Off (EPO)

| Attribute | Baseline value |
|---|---|
| Activation | Hardwired pushbutton (central + OCS remote) |
| Effect | All high-power contactors opened simultaneously; charging stopped |
| Auxiliary power | BMS and control computer continue on auxiliary supply |
| Motor-enable | Cut by safety MCU independently |

---

## 5. DC-DC converters

| Converter | Input | Output | Power | Protection |
|---|---|---|---|---|
| DC-DC 1 | 48V DC | 24V DC | 200W | Fuse per branch |
| DC-DC 2 | 48V DC | 12V/5V | 100W | Fuse per branch |
| DC-DC 3 | 48V DC | 19V/12V | 150W | Fuse; isolated for mission computer |

---

## 6. Protection and selectivity

| Protection | Component | Rating | Function |
|---|---|---|---|
| Main fuse | Class T (Littelfuse JLLN) | 58V / 200–400A | Short-circuit near battery |
| Contactor | Magnetic latching | 48V DC / 200A+ | Battery-bus connection |
| Branch fuse | Per thruster/converter | Rated per load | Selective coordination (isolate faulty branch) |
| DC breaker | Marine rated | 48V DC | Overload protection |

---

## 7. Out of scope (PDU)

- No physical PDU built; target build blocked.
- No fuse coordination testing performed.
- No EMC testing.

---

**Honesty boundary:** PDU design is host-reference only. No physical PDU exists; external lab testing required for EMC and marine DC distribution compliance.