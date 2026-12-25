# P4 — Shore Power & Charging

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P4 — Power & Energy  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Shore power charging, conductive vs IPT dock  
**Honesty boundary:** Host-reference planning only. No physical charging system installed.

---

## 1. Purpose

Shore power and charging strategy for Project 05 USV. Defines conductive shore power, optional inductive/wireless (IPT) charging, and automatic dock design for resident USV operations.

---

## 2. Charging methods

| Method | Advantages | Disadvantages | USV suitability |
|---|---|---|---|
| Conductive shore power | Simple, high efficiency, low cost | Manual connection, connector corrosion | Dock operations; practical for start |
| Inductive/wireless (IPT) | Contactless, automatic, low corrosion risk | Lower efficiency, higher cost, alignment sensitivity | Resident USV; automatic dock |
| Automatic dock | Unmanned operation, resident USV | Mechanical latching complexity | Offshore/seaport resident USV |

---

## 3. LiFePO4 charging strategy

| Parameter | Baseline value | Notes |
|---|---|---|
| Charging profile | CC/CV (Constant Current / Constant Voltage) | Standard LiFePO4 profile |
| C-rate | 0.5C–1C (25A–50A for 50 Ah pack) | 0.2C standard charging |
| Temperature limit | 0…45 °C | Charging lock outside range |
| BMS control | Charge current limit and cut-off | CCS E-24: overcharge disconnect |
| Shore power input | 48 V DC direct or AC/DC onboard charger | Isolated AC/DC or direct DC docking |

---

## 4. Automatic dock (IPT) reference

| Attribute | Baseline value | Notes |
|---|---|---|
| Power class | 3 kW | 55V/50A wireless |
| Efficiency | ~85.7% DC-DC | Energies 2025 reference |
| Alignment | Multi-coil Rx (misalignment tolerant) | U-shaped rail + guide |
| Mechanical latching | Automatic | Resident USV operation |

---

## 5. Marine shore power standards

| Standard | Title | Applicability |
|---|---|---|
| IEC 60092 series | Marine electrical installations | Reference |
| IEC 62613-1 | Shore connection systems | Reference |
| IEC 61892-2 | Mobile offshore DC distribution | Reference |

---

## 6. Out of scope (shore power)

- No physical shore power/dock installed; target build blocked.
- No IPT efficiency/EMI testing performed.
- No marine shore power certification.

---

**Honesty boundary:** Shore power design is host-reference only. No physical charging system exists; external lab testing required for IPT efficiency and EMC.