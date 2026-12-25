# P1 — Software Requirements (SWR)

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P1 — CONOPS & Requirements  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** USV software (mission computer, real-time controller, safety MCU, swarm adapter)  
**Honesty boundary:** Host-reference planning only. No physical verification yet.

---

## 1. Purpose

Software requirements for the USV, covering the three-level embedded architecture (mission computer / real-time controller / safety MCU) and the swarm-core adapter. Derived from CONOPS and system requirements.

---

## 2. Mission computer software requirements

| ID | Requirement | Source | Verification |
|---|---|---|---|
| SWR-01 | Mission computer shall run perception, mission planning, and operator interface | CONOPS §1 | Design review (P2/P5) |
| SWR-02 | Mission computer shall be advisory only; no direct thruster or payload-release authority | ADR-0001 | Authority test (P8) |
| SWR-03 | Mission computer shall run ESKF navigation fusion at 100 Hz | SYS-08 | Navigation test (P6) |
| SWR-04 | Mission computer shall run edge AI for object detection (collision avoidance) | CONOPS §1 | AI inference test (P7/P9) |
| SWR-05 | Mission computer shall communicate with swarm-core over MQTT 5.0 + Sparkplug B | ADR-0002 | Swarm integration test (P8) |
| SWR-06 | Mission computer shall report `MEMBER_STATE` with `role = SURFACE_VEHICLE` | ADR-0002 | Message test (P8) |

---

## 3. Real-time controller software requirements

| ID | Requirement | Source | Verification |
|---|---|---|---|
| SWR-07 | Real-time controller shall run speed/heading autopilot loops | SYS-06/09 | Control test (P7) |
| SWR-08 | Real-time controller shall perform differential azimuthing thruster allocation | SYS-06 | Allocation test (P7) |
| SWR-09 | Real-time controller shall maintain allocation rank 2 (2 thrusters); single-thruster failure controllable | SYS-06 | Failure test (P7/P9) |
| SWR-10 | Real-time controller shall execute soft-start and slew-rate limits on thruster commands | SYS-06 | Transient test (P4/P7) |
| SWR-11 | Real-time controller shall communicate with safety MCU over UART/RS485 | ADR-0001 | Interface test (P5) |

---

## 4. Safety MCU software requirements

| ID | Requirement | Source | Verification |
|---|---|---|---|
| SWR-12 | Safety MCU shall own leak detection, grounding, over-depth, emergency ascent, motor-enable | ADR-0001 | Safety test (P5) |
| SWR-13 | Safety MCU shall run independent watchdog; heartbeat from mission computer | ADR-0001 | Watchdog test (P5/P11) |
| SWR-14 | Safety MCU shall physically cut motor-enable relay on fault (normally-energized signal + NO contact) | ADR-0001 | Fail-safe test (P5/P10) |
| SWR-15 | Safety MCU shall execute thrusters-to-safe-state on watchdog timeout or fault | ADR-0001 | Safe-state test (P5/P10) |

---

## 5. Swarm adapter software requirements (`usv_link.py`)

| ID | Requirement | Source | Verification |
|---|---|---|---|
| SWR-16 | USV adapter shall implement `SURFACE_VEHICLE` role in `swarm-core` | ADR-0002 | Role test (P8) |
| SWR-17 | USV adapter shall validate `TASK_DIRECTIVE` against geofence, energy, draft/grounding limit, payload inventory, `expires_at_s` | CONOPS §5 | Directive validation test (P8) |
| SWR-18 | USV adapter shall accept `payload_required` only if `crew_approved=true` | ADR-0001/0002 | Authority test (P8) |
| SWR-19 | USV adapter shall acknowledge rejected directives as rejected, never execute | CONOPS §5 | Directive test (P8) |
| SWR-20 | USV adapter shall send `PAYLOAD_PROPOSAL` with `proposal_id`, `target`, `payload_count`, `site_verified`, `interlocks` | ADR-0002 | Payload test (P8) |
| SWR-21 | USV adapter shall treat `PAYLOAD_DECISION` as advisory to local single gate | ADR-0001 | Authority test (P8) |
| SWR-22 | USV adapter shall send `LOST_LINK_PLAN` with `action ∈ {RETURN_HOME, HOLD}`, `rally_point`, `max_duration_s`, `autonomous=true` | ADR-0002 | Lost-link test (P8/P9) |
| SWR-23 | USV adapter shall implement anti-replay: sequence per sender, stale threshold 30 s | ADR-0002 | Security test (P8/P10) |
| SWR-24 | USV adapter shall enforce `EXCLUDED_BODY_KEYS` (weapon/effector/warhead/targeting/engagement/fire_control) | ADR-0001 | Security test (P8/P10) |

---

## 6. Excluded body keys (structural exclusion)

The swarm message contract structurally excludes the following keys in all USV messages:

- `weapon`, `effector`, `warhead`, `munition`, `explosive`, `incendiary`, `pyrotechnic`
- `targeting`, `engagement`, `fire_control`

These keys are impossible for the USV to carry; the swarm-core contract enforces this for all member roles (Projects 01/02/04/05).

---

**Honesty boundary:** All software requirements are host-reference planning. No firmware has been deployed to physical hardware.