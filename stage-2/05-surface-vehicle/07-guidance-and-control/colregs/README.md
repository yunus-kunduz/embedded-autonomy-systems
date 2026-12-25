# P7 — COLREGs Encounter

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P7 — Guidance & Control  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** COLREGs 1972 encounter (DCPA/TCPA, give-way, Rules 8/13–17)  
**Honesty boundary:** Host-reference planning only. Simulation only; no at-sea COLREGs evidence.

---

## 1. Purpose

COLREGs encounter design for Project 05 USV. Defines DCPA/TCPA calculation, COLREGs rules (8, 13–17), give-way/stand-on logic, and early action requirements.

---

## 2. DCPA/TCPA calculation

### Relative motion geometry

| Symbol | Description |
|---|---|
| **p**ₒ, **p**ₜ | Absolute positions of own and target (ℝ²) |
| **v**ₒ, **v**ₜ | Absolute velocities of own and target (ℝ²) |
| **r** = **p**ₜ − **p**ₒ | Relative position |
| **v**ᵣ = **v**ₜ − **v**ₒ | Relative velocity |
| **r**(τ) = **r** + **v**ᵣ·τ | Relative position at time τ (constant velocity assumption) |

### TCPA (Time to CPA)

```
TCPA = − (r · vᵣ) / |vᵣ|²       (r · vᵣ < 0 means approaching)
```

TCPA > 0 and within horizon (0 < TCPA < T_horizon) indicates collision risk.

### DCPA (Distance at CPA)

```
DCPA = | r + vᵣ · TCPA | = | r × vᵣ | / | vᵣ |
```

Where r × vᵣ = rₓ·vᵣᵧ − rᵧ·vᵣₓ (2D cross product z-component).

**Collision risk:** DCPA < D_safe AND 0 < TCPA < T_horizon → risk = TRUE.

---

## 3. COLREGs rules (8, 13–17)

| Rule | Description | USV application |
|---|---|---|
| Rule 8 | Action to avoid collision: early and substantial | Early and unambiguous give-way action |
| Rule 13 | Overtaking: overtaking vessel keeps clear | USV gives way when overtaking |
| Rule 14 | Head-on: both alter to starboard | Port-to-port passing |
| Rule 15 | Crossing: vessel with other on starboard side gives way | Give-way if target on starboard |
| Rule 16 | Give-way vessel: early and substantial action | Well clear maneuver |
| Rule 17 | Stand-on vessel: maintain course/speed; act if give-way fails | Maintain unless target fails to act |

---

## 4. Give-way / stand-on logic

| Encounter type | Own role | Action |
|---|---|---|
| Head-on (Rule 14) | Both give-way | Alter to starboard; pass port-to-port |
| Crossing (Rule 15) | Give-way if target on starboard | Early and substantial action |
| Crossing (Rule 15) | Stand-on if target on port | Maintain course/speed |
| Overtaking (Rule 13) | Overtaking vessel gives way | Keep clear of overtaken vessel |
| Overtaking (Rule 13) | Overtaken vessel is stand-on | Maintain course/speed |

**Hysteresis:** Applied at sector boundaries to prevent rapid role switching.

---

## 5. Early action (Rule 8)

| Criterion | Baseline value | Notes |
|---|---|---|
| Action timing | Ample time before CPA | Simulated: Δcourse ≥ 10° or Δspeed ≥ 25% |
| Action magnitude | Substantial | Well clear of target |
| Decision time | TCPA > T_min | Minimum time before CPA for action |

---

## 6. Out of scope (COLREGs)

- No at-sea COLREGs evidence.
- No real vessel encounter testing.
- No target intent estimation (target maneuver unknown).

---

**Honesty boundary:** COLREGs design is host-reference only. Linear/kinematic simulation only.