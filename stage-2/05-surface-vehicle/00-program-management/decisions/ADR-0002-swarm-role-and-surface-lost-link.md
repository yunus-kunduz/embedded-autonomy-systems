# ADR-0002 — Swarm Role and Surface Lost-Link

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Status:** Accepted  
**Date:** 2026-12-23  
**Author:** Project 05 engineering team  
**Applies to:** P5–P12 (embedded control, mission/swarm, verification, safety), swarm-core integration

---

## 1. Context and problem statement

Project 05 joins the Stage 2 swarm as a new member role alongside `CREWED_BRAIN` (P03), `UNCREWED_AIRCRAFT` (P01), `GROUND_ROBOT` (P02), `UNDERWATER_VEHICLE` (P04), and `RELAY_NODE`. The USV must be integrated into the existing `swarm-core` contract (schema `stage2.swarm.v1`) without modifying the contract for other projects, except for adding the `SURFACE_VEHICLE` role.

Key design decisions needed:
- What swarm role does the USV play?
- What task kinds can it be allocated?
- What is its lost-link behavior on the surface?
- How does it interact with the CREWED_BRAIN and payload gate?

---

## 2. Decision

### 2.1 Swarm role: `SURFACE_VEHICLE`

The USV is added to `MEMBER_ROLES` in `swarm-core` as `SURFACE_VEHICLE`. It is an autonomous member: it validates, executes, reports, and owns its lost-link plan.

- **Allocated task kinds:** `INSPECT`, `MAP`, `RELAY`, `PAYLOAD_DROP`, `HANDOFF`, `RETURN_HOME`, `SCREEN`.
- **Never the brain:** The USV is never `CREWED_BRAIN` (Project 03).
- **Never has release authority:** The swarm has no release authority; crew authority is preserved via `crew_approved=true`.

### 2.2 Message contract

The USV uses the same versioned envelope (`schema: stage2.swarm.v1`, HMAC-SHA256 reference auth, anti-replay: `AUTH_FAILED`, `STALE` >30 s, `REPLAY`, `DUPLICATE`, `WRONG_RECIPIENT`, `SCHEMA_MISMATCH`).

- `MEMBER_STATE` body: `role = "SURFACE_VEHICLE"`, `position` (LOCAL_NED), `heading_deg`, `speed_mps`, `link_quality`, `energy_pct`, `active_task_id`, `payload_available` (cell count), `status`.
- `TASK_DIRECTIVE` received: validated against USV geofence, energy, draft/grounding limit, payload inventory and `expires_at_s`; `payload_required` only accepted if `crew_approved=true`; rejected directives acknowledged as rejected, never executed.
- `PAYLOAD_PROPOSAL` sent: `proposal_id`, `target`, `payload_count`, `site_verified`, `interlocks`. Brain replies `PAYLOAD_DECISION` (`approved`, `reason`, `authority` = CREW / BRAIN_ADVISORY). The brain's decision is advisory to the USV's local single gate.
- `LOST_LINK_PLAN` sent: `plan_id`, `action` ∈ {`RETURN_HOME`, `HOLD`}, `rally_point` (surface), `max_duration_s`, `autonomous=true`.
- Excluded body keys (weapon/effector/warhead/munition/explosive/incendiary/pyrotechnic/targeting/engagement/fire_control) are structurally impossible — the USV carries none.

### 2.3 Navigation frame: LOCAL_NED

Same `LOCAL_NED` frame (metres, x east, y north, z up) and shared tangent-plane origin (`GeoOrigin`) as other projects, with `M_PER_DEG_LAT = 111320` and cosine of origin latitude for the WGS-84 bridge. Every USV `MEMBER_STATE` position uses the same frame and origin, enabling a common swarm picture across air, ground, underwater, and surface members.

### 2.4 Link latency model

Unlike the AUV's acoustic link (`d/1500 m/s`), the USV uses a surface radio link (RF/LTE/Wi-Fi to shore or relay). Model: latency 50–500 ms (radio), intermittent, bandwidth sufficient for task-level intent only (not real-time control). Time-critical loops (thruster allocation, safety) run on board; the swarm link carries task-level intent and state. Link-quality `0..1` reported in `MEMBER_STATE`. Radio-link licensing (ITU-R) noted as external.

### 2.5 Lost-link surface plan

On heartbeat timeout the USV executes its own plan without waiting for the brain: default `HOLD` at current position (surface) or `RETURN_HOME` to a surface rally point, then beacon and hold. It does not depend on the swarm. On link restoration it resumes normal operation and the plan is cleared. The brain detects lost links independently and never assumes the USV is following.

### 2.6 Authority — no release authority

- Crew authority preserved: payload tasks issued only with `crew_approved=true`.
- Brain decision advisory to the USV's single local payload gate (`NONE_ADVISORY_ONLY_TO_CARRYING_PLATFORM_GATE`).
- The swarm has no release authority. A used cell latches out; a new crew cycle is required.
- This mirrors Projects 01/02/04 and is enforced in `swarm-core` (excluded keys, `crew_approved` gating, `PAYLOAD_AUTHORITIES = CREW / BRAIN_ADVISORY`).

---

## 3. Alternatives considered

| Alternative | Assessment |
|---|---|
| Acoustic link like AUV (P04) | Rejected — USV operates on the surface; radio link (50–500 ms) is more appropriate than acoustic (~500 ms, <10 kbps). |
| USV as swarm brain | Rejected — CREWED_BRAIN (P03) is the brain; USV is never the brain. |
| Swarm-level release authority | Rejected — crew authority preserved; single fail-closed gate on USV. |
| Wait for brain on lost-link | Rejected — USV must execute its own lost-link plan autonomously (HOLD or RETURN_HOME). |

---

## 4. Consequences

### Positive

- Minimal changes to `swarm-core`: only `SURFACE_VEHICLE` role added.
- Consistent with Projects 01/02/04 authority model.
- USV owns its lost-link plan; no dependency on brain availability.
- Common `LOCAL_NED` frame enables unified swarm picture.

### Negative / risks

- Radio link (50–500 ms) is intermittent; link-quality degradation must be handled gracefully.
- Radio-link licensing (ITU-R) is an external action (P12).
- Lost-link plan (HOLD vs RETURN_HOME) must be configured per mission/area.

---

## 5. Related records

- **ADR-0001:** Scope and safety boundary (`00-program-management/decisions/ADR-0001-scope-and-safety-boundary.md`)
- **Swarm-core contract:** `stage-2/swarm-core/` (schema `stage2.swarm.v1`)
- **P8 mission/swarm:** `08-mission-and-swarm/swarm/usv_link.py` (planned host-reference adapter)

---

## 6. Review and approval

| Role | Name | Date | Decision |
|---|---|---|---|
| Project lead | — | 2026-12-23 | Accepted |
| Swarm architect | — | 2026-12-23 | Accepted |
| Safety engineer | — | 2026-12-23 | Accepted |

---

**Honesty boundary:** This ADR is a host-reference planning document. No physical USV exists, no radio link has been tested, and no certification, class, seaworthiness, or operational-release claim is made.