# ADR-0002 — Payload Release and Crew Authority

- **Status:** Accepted (P1 baseline, 2026-12-20)
- **Project:** Stage 2 / 03 — Crewed Swarm Aircraft
- **Related:** ADR-0001 product scope and safety boundary

## Context

The crewed aircraft carries multiple individually identified non-hazardous payloads and releases them one at a time at surveyed, geofenced, crew-approved sites. A release function on a crewed aircraft must be fail-closed, must not depend on the swarm, and must not create a second path around the crew. The payload may be transferred between the crewed aircraft and Project 01 uncrewed aircraft by task allocation, but release authority must remain unambiguous.

## Decision

1. **Single release gate:** exactly one mechanical/electrical release path exists, implemented by the payload gate controller. The gate is normally closed and spring-biased, with a low-power non-pyrotechnic actuator. No pyrotechnic, explosive, or second actuator path is permitted.
2. **Physical safe/arm:** a physical safe/arm interlock independent of software enables the release actuator rail. Ground and test configurations use a dedicated test-isolation mode, and no release is possible without deliberate physical arming.
3. **Crew HITL approval:** release requires an authenticated two-step crew approval with a visible countdown and a default-deny timeout. HOTL delegation may pre-authorise a bounded site list only when the crew explicitly enables it; the crew can always inhibit or abort.
4. **Friendly-site verification:** release only at a pre-briefed friendly site verified by geofence, cooperative identification (blue-force/transponder or equivalent), and a visual marker or operator confirmation. Unknown, mismatched, ambiguous, or low-confidence sites are not friendly.
5. **Release interlocks:** valid payload lock and inventory, mass/CG model, release envelope (phase, altitude, speed, wind), clear drop area, valid authority and datalink, and no critical health fault. Any missing, stale, or unknown input inhibits release.
6. **One payload per release and latch-out:** each release confirms exactly one payload by sensor, updates inventory, and latches out the used cell. A failed or ambiguous release enters a latched safe fault requiring service.
7. **Post-release state:** mass/CG and flight envelope are updated, the event is logged, and another release is impossible until the state is reset and a new approval is granted.
8. **Swarm delegation:** Project 01 may release its own payload when its inventory is sufficient and the crew approves the task. When it is insufficient, the crewed aircraft is assigned to place the payload. The swarm never bypasses the gate or the crew.
9. **No second path:** the P5 single placement gate of Project 02 and the P03 payload gate are separate projects and are never cross-wired; each project has its own boundary audit.

## Consequences

- The payload controller owns the latch and actuator energy; no other software module calls those interfaces.
- The crewed aircraft can always inhibit release, and loss of the swarm link does not remove crew authority.
- Release testing is performed in an exclusion zone with a physical interlock and test isolation.
- The payload gate is verified by host models, HIL, bench, drop and field campaigns, all marked `NOT_EXECUTED` until executed.
- The system makes no weapon or effector function possible; the boundary is checked at every phase gate.
