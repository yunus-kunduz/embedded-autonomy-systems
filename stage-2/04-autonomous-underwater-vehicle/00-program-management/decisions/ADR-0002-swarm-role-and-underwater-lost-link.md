# ADR-0002 - Swarm role and underwater lost-link behaviour

- **Status:** Accepted
- **Date:** 2026-12-23
- **Phase:** P0

## Context

The Stage 2 projects share the civil swarm contract in `stage-2/swarm-core`: one `LOCAL_NED` frame, a versioned message envelope, a reference authenticated link, deterministic allocation and independent members. An AUV cannot follow an aircraft lost-link plan: it cannot fly home, and underwater acoustic communication has a round-trip latency of roughly `distance / 1500 m/s` with very low bandwidth.

## Decision

1. **Role.** The AUV joins the contract as `UNDERWATER_VEHICLE`. It may be allocated `INSPECT`, `MAP`, `RELAY`, `PAYLOAD_DROP`, `HANDOFF` and `RETURN_HOME` tasks. It is never the brain and never has release authority.
2. **Coordinates from the brain.** The crewed brain (Project 03) may give a coordinate and a task; the AUV validates it against its own depth limit, geofence, energy and payload state before accepting. A rejected directive is acknowledged as rejected, never executed.
3. **Own lost-link plan.** On heartbeat timeout the AUV executes its own plan: `SURFACE` by default (ascend to the surface rally point), then beacon and hold. It does not wait for the brain and it does not depend on the swarm.
4. **Acoustic latency is explicit.** The link model records `d/1500 m/s` latency and treats the link as intermittent. Time-critical loops run on board; the swarm link carries task-level intent only.
5. **Payload.** The AUV proposes a payload action at a surveyed coordinate; the brain records the operator decision; the local single gate performs the release only when its interlocks and approval are valid.

## Consequences

- The swarm simulator can include the AUV as a member without changing the other projects' authority rules.
- The AUV's emergency behaviour prioritizes surfacing and locating over mission completion.
- Acoustic-modem validation, underwater crypto and real link performance remain external actions.
