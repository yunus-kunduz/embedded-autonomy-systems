# P4 — PDU (Power Distribution Unit)

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P4 — Power & Energy  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** 48 V DC bus distribution, fuse/contactor/EPO coordination  
**Honesty boundary:** Host-reference planning only. No physical PDU built.

---

## 1. Purpose

Power Distribution Unit design for Project 05 USV. Defines 48 V DC bus architecture, fuse protection, contactor control, emergency power off (EPO), and selective coordination.

---

## 2. PDU components

| Component | Specification | Function |
|---|---|---|
| Main fuse | Class T (Littelfuse JLLN) or MEGA/CNN | 58 V rated, 200–400 A; short-circuit protection near battery |
| Contactor | Magnetic latching | 48 V DC / 200 A+; battery-bus connection; EPO controlled |
| Branch fuses | Per thruster/converter | Rated per load; selective coordination |
| DC breakers | Marine rated | 48 V DC; overload protection |
| EPO pushbutton | Hardwired | 48 V DC; cuts all high-power contactors |

---

## 3. Bus architecture

| Bus | Description |
|---|---|
| Main bus | Single 48 V DC bus from battery through main fuse and contactor |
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
| DC-DC 1 | 48 V DC | 24 V DC | 200 W | Fuse per branch |
| DC-DC 2 | 48 V DC | 12 V/5 V | 100 W | Fuse per branch |
| DC-DC 3 | 48 V DC | 19 V/12 V | 150 W | Fuse; isolated for mission computer |

---

## 6. Protection and selectivity

| Protection | Component | Rating | Function |
|---|---|---|---|
| Main fuse | Class T (Littelfuse JLLN) | 58 V / 200–400 A | Short-circuit near battery |
| Contactor | Magnetic latching | 48 V DC / 200 A+ | Battery-bus connection |
| Branch fuse | Per thruster/converter | Rated per load | Selective coordination (isolate faulty branch) |
| DC breaker | Marine rated | 48 V DC | Overload protection |

---

## 7. Out of scope (PDU)

- No physical PDU built; target build blocked.
- No fuse coordination testing performed.
- No EMC testing.

---

**Honesty boundary:** PDU design is host-reference only. No physical PDU exists; external lab testing required for EMC and marine DC distribution compliance.