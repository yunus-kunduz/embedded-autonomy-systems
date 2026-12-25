# P2 — Power Architecture

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P2 — System & Standards Architecture  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** 48 V DC bus, battery, BMS, PDU, DC-DC converters, contactor, EPO  
**Honesty boundary:** Host-reference planning only. No physical power system tested.

---

## 1. Purpose

Power architecture for Project 05 USV. Defines 48 V DC bus, battery pack, BMS, PDU, DC-DC converters, contactor, and emergency power off (EPO).

---

## 2. Power bus baseline

| Attribute | Baseline value | Notes |
|---|---|---|
| Bus voltage | 48 V nominal DC | Consistent with Projects 01/04 power class |
| Battery | LiFePO4 48 V 50 Ah ≈ 2.4 kWh (20% reserve ≈1.92 kWh usable) | Civil, transportable; UN 38.3 / IEC 62133-2 qualification external |
| House load | ~120 W continuous | GNSS, computer, radio, sensors |
| Thruster power | 300 W continuous / 600 W peak each, 48 V DC | Electric, brushless, water-cooled or sealed |
| Cruise power | ~320 W average (house + thrusters) | 2.5 m/s |
| Peak power | ~1320 W | 2× thrusters peak (1200 W) + house load (120 W) |

---

## 3. Power architecture diagram (text)

```
LiFePO4 48V 50Ah Battery
       │
       ├── Class T Fuse (58V rated, 200–400A)
       │
       ├── Contactor (48V DC rated)
       │      │
       │      ├── PDU (Power Distribution Unit)
       │      │      ├── Thruster ESC 1 (48V, 30A cont / 60A peak)
       │      │      ├── Thruster ESC 2 (48V, 30A cont / 60A peak)
       │      │      ├── DC-DC 48V→24V (thruster/servo)
       │      │      ├── DC-DC 48V→12V/5V (electronics)
       │      │      └── DC-DC 48V→19V/12V (mission computer)
       │      │
       │      ├── EPO (Emergency Power Off)
       │      │      └── Cuts all high-power contactors
       │      │
       │      └── Auxiliary power (BMS, safety MCU, low-voltage logic)
       │
       └── Shore power input (conductive / optional IPT dock)
            └── Isolated AC/DC charger → 48V DC bus
```

---

## 4. Protection and safety

| Protection | Component | Rating | Function |
|---|---|---|---|
| Main fuse | Class T (Littelfuse JLLN) | 58 V / 200–400 A | Short-circuit protection near battery |
| Contactor | Magnetic latching | 48 V DC / 200 A+ | Battery-bus connection; EPO controlled |
| EPO | Hardwired pushbutton | 48 V DC | Cuts all high-power contactors |
| Branch fuse | Per thruster/converter | Rated per load | Selective coordination |
| DC breaker | Marine rated | 48 V DC | Overload protection |

---

## 5. DC-DC converters

| Converter | Input | Output | Power | Protection |
|---|---|---|---|---|
| DC-DC 1 | 48 V DC | 24 V DC | 200 W | Fuse per branch |
| DC-DC 2 | 48 V DC | 12 V/5 V | 100 W | Fuse per branch |
| DC-DC 3 | 48 V DC | 19 V/12 V | 150 W | Fuse; isolated for mission computer |

---

## 6. Out of scope (power architecture)

- No physical battery pack; UN 38.3 / IEC 62619 test deferred to P4/P12.
- No EMC chamber testing.
- No battery-abuse testing.
- No shore power/dock physical installation.

---

**Honesty boundary:** This power architecture is host-reference only. No physical power system exists; external lab testing required for EMC and battery qualification.