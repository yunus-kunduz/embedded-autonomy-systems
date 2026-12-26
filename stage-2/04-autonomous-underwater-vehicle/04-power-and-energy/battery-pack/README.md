# P4 — Battery Pack

**Project:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Phase:** P4 — Power & Energy  
**Status:** Draft (host-reference only)  
**Date:** 26 December 2026  
**Applies to:** LiFePO4 48V 50Ah battery pack design  
**Honesty boundary:** Host-reference planning only. No physical battery pack built.

---

## 1. Purpose

Battery pack design for Project 04 AUV. Defines cell selection, pack configuration, mechanical design, thermal management, and certification requirements.

---

## 2. Cell selection

| Attribute | Baseline value | Notes |
|---|---|---|
| Cell chemistry | LiFePO4 (LFP) | High thermal stability, long cycle life (≥2000–4000 cycles), low fire risk |
| Cell format | Prismatic 50Ah (3.2V) | Minimal connections, best magnetic/thermal management |
| Cell examples | CATL / EVE / Lishen / CALB 50Ah | Industrial/marine suppliers |
| Pack configuration | 16S1P | 16 × 3.2V = 51.2V nominal / 50Ah ≈ 2.56 kWh |
| Usable energy | ≈1.92 kWh | 20% reserve (SOC 20–100%) |

---

## 3. Voltage limits

| Parameter | Value | Per cell |
|---|---|---|
| Nominal voltage | 51.2V | 3.2V |
| Charge upper limit | ≈54.4V | 3.4V/cell |
| Charge absolute max | ≈58.4V | 3.65V/cell |
| Discharge lower limit | ≈40V | 2.5V/cell |
| Discharge absolute min | ≈32V | 2.0V/cell |

---

## 4. Pack design

| Attribute | Baseline value | Notes |
|---|---|---|
| Mechanical | Aluminum/oko-polymer casing | Corrosion-resistant, IP65–IP67 |
| Connections | Nickel/tinned copper busbar | Low resistance, vibration resistant |
| Conformal coating | Paralen/Kapton | Salt spray and humidity resistant |
| Temperature sensors | ≥4 NTC/PT100 | Cell groups |
| Isolation resistance | ≥10 MΩ | Battery to chassis ground (≤65V systems, CCS E-24/KR) |

---

## 5. Thermal management

| Attribute | Baseline value | Notes |
|---|---|---|
| Operating temperature | –20°C … +55°C | Charge 0…+55°C, discharge wider |
| Temperature sensors | NTC/PT100 per module | Cell and pack temperature monitoring |
| Active cooling | Optional (marine encapsulated) | Heat distribution critical in sealed pack |

---

## 6. Certification requirements

| Standard | Scope | Status |
|---|---|---|
| UN 38.3 | Lithium battery transport safety (T1–T8 tests) | Required; external lab; 4–8 weeks |
| IEC 62619 | Industrial lithium battery safety | Required; external lab |
| IEC 62133-2 | Portable sealed secondary cells | Reference; not directly applicable to USV pack |
| Class rules (CCS E-24, KR, ABS, DNV) | Marine battery systems | Advisory; class engagement external |

---

## 7. Out of scope

- No physical pack built; target build blocked.
- No UN 38.3 / IEC 62619 testing performed.
- No battery-abuse testing.
- No class certification.

---

**Honesty boundary:** Battery pack design is host-reference only. No physical pack exists; external lab certification required.