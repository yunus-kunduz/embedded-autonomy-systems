# P4 — Energy Budget

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P4 — Power & Energy  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Energy budget model, endurance calculations, RTH logic  
**Honesty boundary:** Host-reference planning only. No physical endurance test performed.

---

## 1. Purpose

Energy budget model for Project 05 USV. Defines component power draws, endurance calculations, low-battery Return-Home (RTH) logic, and real-sea condition margins.

---

## 2. Component power draws

| Component | Power (W) | Duration (h) | Energy (Wh) | Notes |
|---|---|---|---|---|
| House load | 120 | 6 | 720 | Continuous (GNSS, computer, radio, sensors) |
| Thruster cruise | ~200 | 6 | 1200 | 2.5 m/s (real draw, motor rated 300 W) |
| **Total cruise** | **~320** | **6** | **~1920** | ≈1.92 kWh usable |
| Thruster peak | 1200 | Short | — | 600 W × 2, maneuver |
| Loiter | ~192 | 10 | ~1920 | Dynamic position hold |
| Beacon | ~80 | 24 | ~1920 | Ultra-low-power |

---

## 3. Endurance model

| Mode | Average power | Endurance (usable 1.92 kWh) |
|---|---|---|
| Cruise 2.5 m/s | ~320 W | ≈6 h |
| Loiter/station-keeping | ~192 W | ≈10 h |
| Ultra-low-power beacon | ~80 W | ≈24 h |

**System efficiency:** η ≈ 0.85–0.90 (bus + ESC + motor + propeller)

**Real-sea margin:** +20–50% power for waves, wind, current, and against-current movement.

---

## 4. Energy budget formula

```
E_required = (P_house + P_propulsion(v, sea_state, current)) × t / η_system
```

Where:
- `P_house` = 120 W continuous
- `P_propulsion` = function of speed, sea state, current
- `t` = mission duration (hours)
- `η_system` = 0.85–0.90

---

## 5. Low-battery Return-Home (RTH) logic

| SOC threshold | Action | Notes |
|---|---|---|
| >40% | Normal mission continues | |
| 20–40% | Warning; optimize route (shortest return) | |
| ≈30% | Return-to-Home (RTH) triggered | Energy reserve for return |
| ≈20% | Hard abort; absolute reserve | |
| ≈0–5% / 40 V | BMS cut-off; mutual shutdown | |

**Hysteresis:** Applied to prevent oscillating transitions around thresholds.

**Energy estimation:** Real-time current integration (Coulomb counting) + OCV calibration + mission-progress-based estimation.

---

## 6. Out of scope (energy budget)

- No physical endurance test performed.
- No real-sea validation.
- No battery-abuse testing.

---

**Honesty boundary:** Energy budget values are host-reference planning estimates. No physical validation exists.