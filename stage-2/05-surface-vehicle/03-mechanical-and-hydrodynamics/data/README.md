# P3 — Data

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P3 — Mechanical & Hydrodynamics  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Hull form data, hydrostatic tables, thruster sizing data  
**Honesty boundary:** Host-reference planning only.

---

## 1. Purpose

Data files for catamaran hull form, hydrostatic tables, and thruster sizing.

---

## 2. Hull form data

| Item | Description | Format |
|---|---|---|
| Hull lines | Catamaran twin semi-displacement hulls | To be defined (CAD/offsets) |
| Stations | Section stations along length | To be defined |
| Waterlines | Waterline offsets | To be defined |
| Buttocks | Buttock lines | To be defined |

---

## 3. Hydrostatic tables

| Draft (m) | Displacement (kg) | KB (m) | KM (m) | GM (m) |
|---|---|---|---|---|
| 0.30 | ~130 | TBD | TBD | TBD |
| 0.35 | ~150 | TBD | TBD | >0.3 (target) |
| 0.40 | ~170 | TBD | TBD | TBD |

**Note:** Values TBD pending closed-form calculation. Table structure provided for P3 analysis.

---

## 4. Thruster sizing data

| Thruster | Power (cont) | Power (peak) | Voltage | Azimuth range |
|---|---|---|---|---|
| Thruster 1 | 300 W | 600 W | 48 V DC | ±30° |
| Thruster 2 | 300 W | 600 W | 48 V DC | ±30° |

---

**Honesty boundary:** Data tables are templates for P3 closed-form analysis. No physical measurements exist.