# Safety Requirements (SAF)

- **Baseline:** P1, revision P1-RevA
- **Scope:** 12 safety requirements.
- Closed-form and simulation evidence only; physical verification is `NOT_EXECUTED`.

| ID | Requirement | Category | Verification |
| :--- | :--- | :--- | :--- |
| SAF-001 | The vehicle shall not descend below 110 m; at the limit it shall stop descent and command ascent. | DEPTH | A, T |
| SAF-002 | A leak in any dry compartment shall disable thrusters, lock the payload and command emergency ascent. | LEAK | A, T |
| SAF-003 | Battery over-temperature shall disconnect the pack and inhibit propulsion. | THERMAL | A, T |
| SAF-004 | A motor-enable line controlled by the safety MCU shall be required for any thruster output. | ENABLE | I, T |
| SAF-005 | Emergency ascent shall be available with the mission computer and the real-time controller both failed. | ASCENT | A, T |
| SAF-006 | Payload release shall be impossible without arm state, all interlocks and operator approval. | PAYLOAD | A, T |
| SAF-007 | A used payload cell shall latch out and shall not re-arm without a service action. | PAYLOAD | A, T |
| SAF-008 | The safety MCU watchdog shall force a safe state within 100 ms of a missed heartbeat. | WATCHDOG | A, T |
| SAF-009 | Loss of the swarm link shall never command a payload release; the vehicle surfaces and beacons. | COMM | A, T |
| SAF-010 | Invalid navigation shall suspend mission tasks that depend on position and shall notify the operator. | NAV | A, T |
| SAF-011 | Exactly one payload release path shall exist; no second path or hidden actuator is permitted. | PAYLOAD | I, A |
| SAF-012 | The operator shall be able to inhibit payload release and command emergency ascent at any time. | AUTHORITY | I, T |

## Safety policy

- Fault reactions are fail-safe: thrusters to a safe state, payload locked, ascent where the environment permits.
- Ascent is not blindly safe: surface traffic and overhead structure are considered by the operator procedure.
- Safety requirements are allocated to SWR and firmware partitions in [traceability](../traceability/traceability.csv).
