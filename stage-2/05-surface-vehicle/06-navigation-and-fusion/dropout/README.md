# P6 — GNSS Dropout & Dead Reckoning

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P6 — Navigation & Fusion  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** GNSS dropout behavior, dead reckoning, outlier rejection  
**Honesty boundary:** Host-reference planning only.

---

## 1. Purpose

GNSS dropout and dead reckoning design for Project 05 USV. Defines behavior during GNSS outages, dead-reckoning drift bounds, and outlier rejection logic.

---

## 2. Dropout behavior

| Scenario | Behavior | Duration limit |
|---|---|---|
| GNSS fix lost | Switch to dead reckoning using IMU + speed log | ≤300 s |
| GNSS fix degraded | Continue with reduced confidence; outlier rejection | Continuous |
| GNSS fix restored | Re-acquire fix; reset dead-reckoning drift | Immediate |

---

## 3. Dead reckoning

| Attribute | Baseline value | Notes |
|---|---|---|
| Drift bound | Bounded over 300 s GNSS outage | CONOPS §2 |
| Sensors used | IMU (gyro + accelerometer), speed log, compass | Multi-sensor fusion |
| Drift growth | Quadratic with time (position), linear (velocity) | ESKF covariance growth |
| Heading source | Electronic compass during dropout | Absolute yaw reference |

---

## 4. Outlier rejection

| Check | Description | Action |
|---|---|---|
| NIS (Normalized Innovation Squared) | Innovation consistency check | Reject if above threshold |
| Innovation magnitude | Position jump detection | Reject if > threshold |
| Rate of change | Velocity/acceleration plausibility | Reject if physically impossible |
| Compass consistency | Heading vs. gyro integration | Reject if magnetic disturbance |

---

## 5. Navigation error budget

| Error source | Contribution (1σ) | Notes |
|---|---|---|
| RTK-GNSS position | ±0.5 m | With corrections |
| IMU bias instability | To be determined | Calibration dependent |
| Compass heading | ±1–2° | Fluxgate or GNSS compass |
| Speed log accuracy | To be determined | Doppler or paddlewheel |
| Dead-reckoning drift (300 s) | Bounded | ESKF covariance bounded |

---

## 6. Out of scope (dropout/dead reckoning)

- No real GNSS receiver; simulation only.
- No physical dropout testing.
- No real RTK base station.

---

**Honesty boundary:** Dropout and dead reckoning design is host-reference only. No physical validation exists.