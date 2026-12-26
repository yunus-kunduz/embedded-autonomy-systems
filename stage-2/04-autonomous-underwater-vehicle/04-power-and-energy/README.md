# P4 — Power and Energy

**Project:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Phase:** P4 — Power & Energy  
**Status:** Draft (host-reference only)  
**Date:** 26 December 2026  
**Applies to:** 48V DC bus, battery, BMS, PDU, cables, emergency energy  
**Honesty boundary:** Host-reference planning only. No physical power system tested.

---

## 1. Purpose

Power and energy architecture for Project 04 AUV. Defines 48V DC bus, LiFePO4 battery pack, BMS, PDU, DC-DC converters, contactor, EPO, thruster power management, energy budget, shore power, and emergency power.

---

## 2. Power system baseline

| Attribute | Baseline value | Notes |
|---|---|---|
| Bus voltage | 48V nominal DC | Consistent with Projects 01/04 power class |
| Battery | LiFePO4 48V 50Ah ≈ 2.4 kWh (20% reserve ≈1.92 kWh usable) | Civil, transportable; UN 38.3 / IEC 62133-2 qualification external |
| Battery configuration | 16S1P (16 × 3.2V = 51.2V nominal) | Prismatic 50Ah LFP cells |
| House load | ~120W continuous | GNSS, computer, radio, sensors |
| Thruster power | 300W continuous / 600W peak each | Electric, brushless, water-cooled or sealed |
| Cruise power | ~320W average | 2.5 m/s |
| Peak power | ~1320W | 2× thrusters peak (1200W) + house load (120W) |
| Endurance | ≈6h cruise / ≈10h loiter / 24h ultra-low-power beacon | Host-reference energy budget |
| RTH threshold | SOC ≈30% | Return-home trigger |
| Hard abort threshold | SOC ≈20% | Absolute reserve |
| BMS cut-off | ≈40V / SOC %0–5 | Mutual shutdown |

---

## 3. Power architecture diagram (text)

```
LiFePO4 48V 50Ah Battery (16S1P)
       │
       ├── Class T Fuse (58V rated, 200–400A)
       │
       ├── Contactor (48V DC rated, 200A+)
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

## 4. Sub-modules

| Sub-module | Description |
|---|---|
| `battery-pack/` | LiFePO4 16S1P pack design, cell selection, busbar, casing |
| `bms/` | BMS hardware/software architecture, SOC/SOH, cell balancing |
| `pdu/` | Power distribution unit, fuse/contactor/EPO coordination |
| `dc-dc/` | DC-DC converters (48V→24V/12V/5V/19V) |
| `energy-budget/` | Energy budget model, endurance calculations, RTH logic |
| `shore-power/` | Shore power charging, conductive vs IPT dock |
| `emergency-power/` | Emergency battery, supercapacitor, fail-safe power cut |

---

## 5. Key standards and references

| Standard | Applicability | Phase |
|---|---|---|
| UN 38.3 | Required (battery transport) | P4, P9, P12 |
| IEC 62619 | Required (industrial lithium batteries) | P4, P9, P12 |
| IEC 62133-2 | Reference (portable sealed secondary cells) | P4, P9 |
| IEC 60092-202 | Reference (marine DC distribution) | P4 |
| IEC 61892-2 | Reference (mobile offshore DC distribution) | P4 |
| ABS Requirements for DC Power Distribution | Reference | P4 |
| KR Guidance for DC Distribution Systems | Reference | P4 |
| IEC 60529 | Reference (IP56+ enclosure) | P3, P4, P9 |

---

## 6. Out of scope

- No physical battery pack; UN 38.3 / IEC 62619 test deferred to P4/P12.
- No EMC chamber testing.
- No battery-abuse testing.
- No shore power/dock physical installation.

---

**Honesty boundary:** All power and energy values are host-reference planning estimates. No physical validation exists. External lab testing required for UN 38.3, IEC 62619, and EMC qualification.

---

**Next step:** `battery-pack/README.md` — P4 battery pack details.