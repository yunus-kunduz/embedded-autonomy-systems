# ADR-0001 — Product Scope and Safety Boundary

- **Status:** Accepted (P1 baseline, 2026-12-20)
- **Project:** Stage 2 / 03 — Crewed Swarm Aircraft
- **Supersedes:** none
- **Related:** ADR-0002 payload release and crew authority

## Context

Stage 2 / Project 03 introduces a crewed aircraft that can fly with a human crew, with optional uncrewed or supervised-autonomy modes, and that cooperates with the uncrewed aircraft of Stage 2 / Project 01 in a civil/industrial swarm. The platform carries and releases non-hazardous payloads. A crewed aircraft with a payload-release function and cooperative autonomy can be misread as a military system, so its permitted functions and its excluded functions must be fixed before architecture or code is written.

The project is a civil/industrial engineering baseline. It is not a weapon system, and the swarm is a civil cooperative network, not a combat formation.

## Decision

1. **Product class:** unarmed, civil/industrial crewed aircraft for boundary/perimeter inspection, infrastructure monitoring, mapping, environmental survey, search-and-rescue support, communication relay, and disaster-relief logistics.
2. **Crew:** at least one qualified human pilot-in-command (PIC) is on board for normal crewed operation. A mission operator station may be occupied by a second crew member. Crew authority is never silently removed.
3. **Hybrid control:** the aircraft supports crewed manual flight, supervised autonomy (HITL), and delegated autonomy (HOTL) with an explicit, visible, time-bounded authority state. An invalid or ambiguous authority state resolves to a safe state.
4. **Swarm cooperation:** the aircraft may act as a command/coordination node for Project 01 uncrewed aircraft over an authenticated civil datalink. Task allocation is advisory to the crew, and every payload release requires crew approval.
5. **Payload:** visible, recoverable, non-hazardous civil payloads such as relief supplies, sensor nodes, relay pods, and marker/beacon units. Payload release is through a single fail-closed mechanical gate with a physical safe/arm interlock (ADR-0002).
6. **No excluded functionality:** the baseline shall contain no weapon, effector, munition, warhead, explosive, incendiary, pyrotechnic actuator, targeting or engagement function, fire-control interface, combat MUM-T coordination, autonomous release without crew approval, covert placement, destructive anti-tamper, or second/hidden release path. Supplier binaries and runtime images are audited against this rule.

## Consequences

- Requirements, architecture, ICDs, code, CAD, and test evidence are audited for excluded interfaces at every phase gate.
- The payload-release authority is a single crew-approved, fail-closed path; the swarm can propose but cannot release.
- Civil missions and friendly-site identification are cooperative and non-kinetic; no targeting data is produced or consumed.
- Military or dual-use end-use is outside this baseline and would require a new scope, safety, legal, and export-control decision.
- Out of scope explicitly: weapon, effector, munition, warhead, explosive, incendiary, pyrotechnic actuator, targeting/engagement, combat coordination, covert placement, autonomous release without crew approval, destructive anti-tamper and any second release path.
- The project makes no certification, airworthiness, or operational-release claim without external authority approval.
