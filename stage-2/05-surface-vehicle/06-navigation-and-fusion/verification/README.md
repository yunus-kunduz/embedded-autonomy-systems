# P6 — Verification

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P6 — Navigation & Fusion  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Verification criteria and test scenarios  
**Honesty boundary:** Host-reference planning only.

---

## 1. Purpose

Verification criteria for Project 05 USV navigation and fusion. Defines accuracy targets, dropout test scenarios, and pass/fail criteria.

---

## 2. Accuracy targets

| Parameter | Target | Verification method | Phase |
|---|---|---|---|
| Position accuracy (RTK) | ±0.5 m (1σ) | Seeded simulation | P6/P9 |
| Heading accuracy (GNSS compass) | ±1° | Seeded simulation | P6/P9 |
| Heading accuracy (fluxgate) | ±2° | Seeded simulation | P6/P9 |
| Dead-reckoning drift (300 s) | Bounded | Dropout simulation | P6/P9 |

---

## 3. Test scenarios

| Scenario | Trigger | Expected behavior | Phase mapped |
|---|---|---|---|
| Normal RTK fix | GNSS available | Position within ±0.5 m; heading within ±1–2° | P6/P9 |
| GNSS dropout (short) | Fix lost for 30–60 s | Dead reckoning; drift bounded; continue safe transit | P6/P9 |
| GNSS dropout (long) | Fix lost for 300 s | Drift bounded; hold or return-home if uncertainty grows | P6/P9 |
| GNSS outlier | Spurious position fix | NIS check rejects outlier; continue with previous state | P6/P9 |
| GNSS restored | Fix regained after dropout | Re-acquire; reset drift; resume normal navigation | P6/P9 |

---

## 4. Pass/fail criteria

| Criterion | Pass condition |
|---|---|
| Position accuracy | RMS error ≤0.5 m over seeded 300 s simulation |
| Heading accuracy | RMS error ≤1° (GNSS compass) / ≤2° (fluxgate) |
| Dropout degradation | Position drift grows gracefully; no divergence |
| Outlier rejection | 100% of injected outliers rejected |
| NIS health | Innovation normalized squared error within 95% confidence bounds |

---

## 5. Out of scope (verification)

- No real GNSS receiver; no RTK base station.
- No sea trial; all verification in seeded simulation.
- No physical dropout testing.

---

**Honesty boundary:** Verification criteria are host-reference only. No physical navigation validation exists.