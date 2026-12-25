# P3 — Verification

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P3 — Mechanical & Hydrodynamics  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Draft/grounding limit enforcement, stability monitoring  
**Honesty boundary:** Host-reference planning only. No physical verification.

---

## 1. Purpose

Verification criteria for draft/grounding limit enforcement and stability monitoring.

---

## 2. Draft and grounding limits

| Parameter | Limit | Verification method | Phase |
|---|---|---|---|
| Hull draft (hullborne) | 0.35 m | Closed-form hydrostatics | P3 |
| Appendage draft (max) | 0.55 m | Closed-form hydrostatics | P3 |
| Minimum water depth | 1.0 m (avoid <1.0 m) | Draft/grounding limit enforcement | P3/P5/P9 |
| Grounding response | Stop-and-assess; return-home | Draft limit test (simulation) | P3/P5/P9 |

---

## 3. Stability monitoring

| Parameter | Target | Verification method | Phase |
|---|---|---|---|
| GM (metacentric height) | >0.3 m | Closed-form calculation | P3 |
| Range of positive stability | >60° | GZ curve calculation | P3 |
| Sea state limit (autonomous) | Sea state 3 | Sea-state simulation | P9 |
| Sea state limit (recovery) | Sea state 2 | Sea-state simulation | P9 |

---

## 4. Verification rules

1. Draft/grounding limit enforced in simulation before any mission execution.
2. Stability limits monitored during transit/survey; return to harbor if approached.
3. All verification is closed-form simulation; physical tank/basin tests deferred to P12 (external action).

---

**Honesty boundary:** Verification criteria are host-reference planning. No physical validation exists.