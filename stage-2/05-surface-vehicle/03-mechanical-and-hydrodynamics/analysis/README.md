# P3 — Analysis

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P3 — Mechanical & Hydrodynamics  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Catamaran hydrostatics, intact stability, drag/resistance analysis  
**Honesty boundary:** Host-reference planning only. Closed-form analysis.

---

## 1. Purpose

Analysis results for catamaran hydrostatics, intact stability (GM, righting lever), and drag/resistance at 2.5–4.0 m/s.

---

## 2. Catamaran hydrostatics

| Parameter | Symbol | Baseline value | Method |
|---|---|---|---|
| Displacement | Δ | ~150 kg | Closed-form |
| Waterplane area | A_w | To be determined | Hull form |
| Block coefficient | C_b | To be determined | Hull form |
| Prismatic coefficient | C_p | To be determined | Hull form |
| Center of buoyancy | KB | To be determined | Hull form |
| Metacentric height | GM | Target >0.3 m | KB + BM − KG |
| Righting lever | GZ | To be determined | GZ curve |

---

## 3. Intact stability

| Parameter | Symbol | Target | Method |
|---|---|---|---|
| Metacentric height | GM | >0.3 m | GM = KB + BM − KG |
| Range of positive stability | — | >60° | GZ curve |
| Downflooding angle | — | To be determined | Openings above waterline |
| Righting lever at 30° | GZ_30 | To be determined | GZ curve |

**Stability monitoring:** Draft/sea-state limits enforced; return to harbor if stability limits approached.

---

## 4. Drag and resistance

| Speed | Resistance (estimate) | Electrical power (~85% η) |
|---|---|---|
| 2.5 m/s (cruise) | ~150–200 N | ~300–400 W |
| 4.0 m/s (max) | ~400–500 N | ~1100–1300 W |
| 0.5 m/s (station-keeping) | ~20–40 N | ~50–100 W |

**Margin:** +30% for real sea conditions (waves, wind, current).

---

**Honesty boundary:** Closed-form analysis only. No physical validation.