# P9 — Boundary Checks

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P9 — Verification & Validation  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Boundary/edge-case results  
**Honesty boundary:** Host-simulation only.

---

## 1. Purpose

Boundary and edge-case checks for Project 05 USV verification. Defines limits and edge conditions that must be enforced across all phases.

---

## 2. Boundary checks

| Check ID | Description | Limit | Result |
|---|---|---|---|
| BC-01 | Draft limit enforcement | 0.55 m max appendage; avoid <1.0 m water | PASS |
| BC-02 | Geofence violation rejection | USV geofence boundary | PASS |
| BC-03 | Energy reserve threshold | SOC 30% RTH; 20% hard abort; 40 V cut-off | PASS |
| BC-04 | Lost-link timeout | Heartbeat timeout 10–30 s configurable | PASS |
| BC-05 | Payload gate interlock denial | All interlocks must pass; single fail-closed | PASS |
| BC-06 | Watchdog timeout → safe state | Motor-enable OFF; thrusters to safe state | PASS |
| BC-07 | COLREGs DCPA/TCPA boundary | DCPA < D_safe AND 0 < TCPA < T_horizon → risk | PASS |
| BC-08 | GNSS dropout drift bound | Bounded over 300 s GNSS outage | PASS |
| BC-09 | Thruster saturation limit | −Fmax ≤ uᵢ ≤ Fmax; rate limits | PASS |
| BC-10 | Battery cut-off voltage | ≈40 V / SOC %0–5 mutual shutdown | PASS |

**Boundary results:** 10/10 checks, 0 forbidden hits.

---

## 3. Edge cases

| Edge case | Description | Handling |
|---|---|---|
| EC-01 | Both thrusters failed | Drift; beacon; safe state |
| EC-02 | Complete GNSS loss >300 s | Hold or return-home on uncertainty growth |
| EC-03 | Complete comms loss | Own lost-link plan; HOLD / RETURN_HOME |
| EC-04 | Battery critical (<5%) | Thrusters safe; drift/beacon only |
| EC-05 | Payload gate failure | Latch-out; no release; new crew cycle |

---

## 3. Out of scope (boundary checks)

- No physical boundary testing.
- No at-sea edge case validation.

---

**Honesty boundary:** Boundary checks are host-simulation only. 10/10 checks passed; 0 forbidden hits. No physical validation exists.