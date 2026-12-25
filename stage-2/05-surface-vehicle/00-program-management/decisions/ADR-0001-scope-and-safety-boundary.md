# ADR-0001 — Scope and Safety Boundary

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Status:** Accepted  
**Date:** 2026-12-23  
**Author:** Project 05 engineering team  
**Applies to:** All phases P0–P12, all subsystems

---

## 1. Context and problem statement

Project 05 extends the Stage 2 embedded autonomy program to the maritime surface domain. The USV is a civil, unarmed platform for harbor/inshore surveillance, water-quality and sensor-node deployment, SAR support, bathymetry mapping, and boundary/perimeter marking. The platform is a 2–5 m catamaran (baseline 3.5 m LOA), ~150 kg displacement, 15 kg payload capacity (2 cells), 48 V DC power bus, LiFePO4 battery, and 2× electric azimuthing thrusters.

The project is currently **host-reference only**: no physical hull, no sea/pool trial, no class certification, no EMC chamber, no battery-abuse test. Target build is **blocked** until external evidence and funding are available.

A clear scope and safety boundary is required to keep the project civil, unarmed, and consistent with Projects 01–04, and to define what is (and is not) in scope for the V-model phases P0–P12.

---

## 2. Decision

The following scope and safety boundary is adopted for Project 05:

### 2.1 Civil and unarmed scope

- The USV is **civil and unarmed**. It carries no weapon, effector, munition, warhead, explosive, incendiary, or pyrotechnic device.
- It has **no targeting or engagement function** and no covert placement function.
- Payloads are limited to civil sensors and markers: water-quality sondes, bathymetry transducers, marker buoys, SAR marker/float.
- The swarm message contract structurally excludes weapon/effector/targeting keys (see `swarm-core/src/swarm_core/messages.py` `EXCLUDED_BODY_KEYS`).

### 2.2 Single fail-closed payload gate

- Payload release is gated by a **single fail-closed payload gate** under crew authority.
- A used cell latches out; a new crew cycle is required for re-arm.
- Physical arm + interlocks + `crew_approved=true` are required for any payload task.
- The gate is evaluated locally on the USV; the swarm brain's decision is advisory only.

### 2.3 Crew authority preserved

- The CREWED_BRAIN (Project 03) issues payload tasks only with `crew_approved=true`.
- The brain's decision is advisory to the USV's single local payload gate.
- The swarm has **no release authority**.
- The USV validates every directive against its own geofence, energy, draft/grounding limit, payload state, and task expiry. A bad directive is acknowledged as rejected, never executed.

### 2.4 Host-reference baseline

- All P0–P12 outputs are host-reference software or documentation only.
- No physical hull, no hardware-in-the-loop, no real-thruster control.
- Target build remains **BLOCKED** until external execution, certification, and funding are in place.

### 2.5 Out of scope

- Weapon, effector, or release authority of any kind.
- SOLAS cargo-ship classification (≥500 GT, international voyage) — the USV is below 500 GT and not on an international SOLAS voyage.
- Military or covert operations.
- Autonomous engagement or targeting.

---

## 3. Alternatives considered

| Alternative | Assessment |
|---|---|
| Armed USV with effector release | Rejected — violates civil/unarmed scope and Stage 2 program charter. |
| Swarm-level release authority | Rejected — crew authority must be preserved; brain decision is advisory only. |
| Multiple independent payload release paths | Rejected — single fail-closed gate is required for safety integrity. |
| Mandatory class certification from P0 | Rejected — certification is an external action (P12); P0–P12 remain host-reference. |

---

## 4. Consequences

### Positive

- Clear civil/unarmed boundary consistent with Projects 01–04.
- Single fail-closed payload gate simplifies safety case (P10) and STRIDE threat model.
- Crew authority preservation simplifies regulatory engagement (harbor authority, class society).
- Host-reference baseline allows rapid iteration without hardware cost.

### Negative / risks

- No physical verification until external execution (P12).
- Target build blocked; all firmware is host-reference.
- Standards listed are applicability references, not compliance claims.

### Neutral

- The USV joins the Stage 2 swarm as `SURFACE_VEHICLE`, never the brain, never with release authority.

---

## 5. Related records

- **ADR-0002:** Swarm role and surface lost-link (`00-program-management/decisions/ADR-0002-swarm-role-and-surface-lost-link.md`)
- **Risk register:** `00-program-management/risk-register/risk_register.md`
- **Project definition:** `PROJECT-05-USV-PROJECT-DEFINITION.md`
- **Swarm-core contract:** `stage-2/swarm-core/` (schema `stage2.swarm.v1`)

---

## 6. Review and approval

| Role | Name | Date | Decision |
|---|---|---|---|
| Project lead | — | 2026-12-23 | Accepted |
| Safety engineer | — | 2026-12-23 | Accepted |
| Swarm architect | — | 2026-12-23 | Accepted |

---

**Honesty boundary:** This ADR is a host-reference planning document. No physical USV exists, no sea trial has been conducted, and no certification, class, seaworthiness, or operational-release claim is made.