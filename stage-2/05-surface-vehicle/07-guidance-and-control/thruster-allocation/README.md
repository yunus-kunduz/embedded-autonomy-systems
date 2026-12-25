# P7 — Thruster Allocation

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P7 — Guidance & Control  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Differential azimuthing thruster allocation, pseudo-inverse, saturation  
**Honesty boundary:** Host-reference planning only.

---

## 1. Purpose

Thruster allocation design for Project 05 USV. Defines differential azimuthing thruster allocation matrix, pseudo-inverse solution, saturation limits, and single-thruster failure controllability.

---

## 2. Thruster configuration

| Attribute | Baseline value | Notes |
|---|---|---|
| Thrusters | 2× electric azimuthing | Vectorable, differential thrust |
| Power | 300 W continuous / 600 W peak each | 48 V DC |
| Azimuth range | ±30° | Differential vectoring for forward thrust + steering |
| Allocation matrix | B (3 × 2) | Maps thruster commands to surge/yaw |
| Allocation rank | 2 | Underactuated (no independent sway) |

---

## 3. Allocation model

```
τc = B · u
```

Where:
- **τc** = [X, Y, N]ᵀ (body-frame generalized force: surge, sway, yaw moment)
- **B** = Allocation matrix (3 × 2, two thrusters)
- **u** = [u₁, u₂]ᵀ (thruster commands)

**Pseudo-inverse allocation:** u = B⁺τc (minimum-norm solution), where B⁺ is the Moore-Penrose pseudo-inverse.

**Saturation:** −Fmax ≤ uᵢ ≤ Fmax and |uᵢ,ₖ − uᵢ,ₖ₋₁| ≤ Δumax (rate limits). Constrained allocation solved via QP (quadratic program).

---

## 4. Single-thruster failure

| Scenario | Controllability | Action |
|---|---|---|
| Both thrusters operational | Full surge/yaw control | Normal operation |
| One thruster failed | Limited control (surge + yaw only) | Reduced-speed maneuver; return-home |
| Both thrusters failed | No control | Drift; beacon; safe state |

**Underactuation:** With 2 thrusters (rank 2), sway cannot be controlled independently. The USV is underactuated in 3-DOF (x, y, ψ).

---

## 5. Out of scope (thruster allocation)

- No physical thruster hardware testing.
- No QP solver deployment on physical hardware.
- No at-sea failure testing.

---

**Honesty boundary:** Thruster allocation design is host-reference only. Linear/kinematic simulation only.