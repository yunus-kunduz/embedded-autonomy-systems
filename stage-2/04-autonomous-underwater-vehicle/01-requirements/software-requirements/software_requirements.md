# Software Requirements (SWR)

- **Baseline:** P1, revision P1-RevA
- **Scope:** 18 software requirements across architecture, control, navigation, swarm, payload, security and logging.
- Host-reference software only; no target build or hardware execution is claimed.

| ID | Requirement | Parent SYS | Category |
| :--- | :--- | :--- | :--- |
| SWR-ARC-001 | The mission computer shall be advisory: it shall have no direct thruster or payload-release authority. | SYS-SAF-002 | ARCH |
| SWR-ARC-002 | The real-time controller shall execute the depth, heading and allocation loops at a fixed deterministic period. | SYS-CTL-001, SYS-CTL-002 | ARCH |
| SWR-ARC-003 | The safety MCU shall own leak, over-depth, over-temperature, motor-enable and emergency-ascent logic independent of the other processors. | SYS-SAF-001, SYS-SAF-002 | ARCH |
| SWR-CTL-001 | The depth cascade shall command vertical thrust from depth error through a rate-limited velocity loop. | SYS-CTL-001 | CTL |
| SWR-CTL-002 | The heading loop shall damp yaw rate and limit commanded yaw moment. | SYS-CTL-002 | CTL |
| SWR-CTL-003 | The thruster allocator shall saturate gracefully and report the achieved thrust vector. | SYS-PRP-002 | CTL |
| SWR-NAV-001 | The navigator shall run an error-state Kalman filter over IMU, DVL and pressure measurements. | SYS-NAV-001 | NAV |
| SWR-NAV-002 | The navigator shall mark the solution invalid when DVL dropout exceeds the configured horizon and shall report growing uncertainty. | SYS-NAV-003 | NAV |
| SWR-NAV-003 | Measurement updates shall be gated by innovation and rejected measurements shall be counted, not used. | SYS-NAV-003 | NAV |
| SWR-SWM-001 | The swarm adapter shall encode and decode the versioned `stage2.swarm.v1` message contract. | SYS-SWM-001 | SWM |
| SWR-SWM-002 | The member shall validate every directive against its own depth limit, geofence, energy and payload state before accepting it. | SYS-SWM-002 | SWM |
| SWR-SWM-003 | On heartbeat timeout the member shall execute its own `SURFACE` plan and record it locally. | SYS-SWM-003 | SWM |
| SWR-PAY-001 | The payload gate shall require arm state, all configured interlocks and operator approval before releasing one cell. | SYS-PAY-002 | PAY |
| SWR-PAY-002 | A released cell shall latch out and a second release shall require a new arm and approval cycle. | SYS-PAY-002 | PAY |
| SWR-SEC-001 | Swarm messages shall be authenticated and sequence-checked; replayed, stale, tampered or wrong-recipient messages shall be rejected. | SYS-SWM-001 | SEC |
| SWR-SEC-002 | Key material shall never be logged or exposed through the maintenance interface. | SYS-SWM-001 | SEC |
| SWR-LOG-001 | Critical events (leak, depth limit, motor disable, payload release, lost link) shall be written to persistent storage. | SYS-SAF-001 | LOG |
| SWR-LOG-002 | The event log shall be monotonic and shall survive a controller reset. | SYS-SAF-002 | LOG |
