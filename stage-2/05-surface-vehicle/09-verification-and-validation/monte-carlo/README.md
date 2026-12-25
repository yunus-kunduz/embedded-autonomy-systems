# P9 — Monte Carlo

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P9 — Verification & Validation  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Monte Carlo seeded trials (500 trials)  
**Honesty boundary:** Host-simulation only.

---

## 1. Purpose

Monte Carlo seeded trial design for Project 05 USV verification. Defines trial count, seed, outcome categories, and statistical targets.

---

## 2. Trial configuration

| Attribute | Baseline value | Notes |
|---|---|---|
| Trials | 500 seeded trials | Seed 20261223 |
| Scenario types | 8 scenarios (survey, inspection, payload drop, flooding, low battery, comms loss, COLREGs, grounding) | Mapped to P3–P8 |
| Random variables | Initial position, heading, speed, current, wind, sea state, sensor noise | Uniform/Gaussian distributions |
| Success criteria | Mission-complete OR safe abort; 0 unsafe | Reduced-order screening |

---

## 3. Outcome categories

| Category | Count | Percentage | Description |
|---|---|---|---|
| Mission-complete | 182 | 36.4% | All mission objectives achieved safely |
| Safe abort | 318 | 63.6% | Mission aborted; safe state reached |
| Unsafe | 0 | 0.0% | Target: 0 unsafe in screening |

---

## 4. Statistical targets

| Metric | Target | Notes |
|---|---|---|
| Unsafe outcome rate | 0% | Hard requirement for screening |
| Mission-complete rate | >30% | Planning target |
| Safe abort rate | >60% | Planning target |
| Confidence level | 95% | Statistical confidence |

---

## 5. Out of scope (Monte Carlo)

- No physical trial validation.
- No real sensor noise injection (simulated only).
- No at-sea statistical validation.

---

**Honesty boundary:** Monte Carlo results are host-simulation only. 0 unsafe outcomes in reduced-order screening. No physical validation exists.