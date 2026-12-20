# Software Requirements

- **Baseline:** P1 (2026-12-20)
- **Scope:** Real-time flight-control and payload-safety software, crew-station software, swarm coordination, state estimation, diagnostics, and verification tooling for the crewed swarm aircraft.
- **Implementation target:** deterministic C11/MISRA-aligned C for flight-critical control, payload interlocks, and monitoring; C++ and Python for swarm coordination, estimation reference models, analysis, and tooling. The application processor has no direct actuator or payload-release authority.
- **Boundary:** software shall not implement weapon, effector, targeting, engagement, combat coordination, covert placement, or a second release path (SWR-PAY-004, SWR-COM-003).

Every software requirement is linked to one or more parent SYS requirements in the [traceability matrix](../../00-program-management/traceability/traceability_matrix.csv).

## Architecture, configuration, and logging

| ID | Requirement | Parent SYS | Verification |
| :--- | :--- | :--- | :--- |
| SWR-ARC-001 | Software components shall communicate through typed, versioned interfaces with explicit units, ranges, validity, timestamps, and timeout behaviour. | SYS-OPS-002, SYS-NAV-001 | I, T |
| SWR-ARC-002 | Flight-critical software shall run under a fixed-rate deterministic scheduler with deadline monitoring and an independent watchdog; a missed deadline or frozen component shall place outputs in the defined safe state. | SYS-GNC-004, SYS-OPS-001 | T, A |
| SWR-ARC-003 | Configuration, calibration, payload-inventory, and key material loading shall be schema-validated, range-checked, version-checked, and checksummed before arming; invalid or incompatible data shall block arming and release. | SYS-PLT-002, SYS-OPS-003 | T, S |
| SWR-ARC-004 | The system shall log telemetry and events with UTC timestamps, IDs, configuration hash, and exportable evidence suitable for V&V traceability and crew review. | SYS-OPS-002, SYS-HMI-001 | T, I |

## Avionics and embedded platform

| ID | Requirement | Parent SYS | Verification |
| :--- | :--- | :--- | :--- |
| SWR-AVN-001 | The real-time flight-control computer shall own flight-critical actuators and the payload gate; the mission/application processor shall be advisory and shall never obtain direct actuator or release authority. | SYS-GNC-004, SYS-SEC-001 | I, T |
| SWR-AVN-002 | Inter-processor communication shall use a versioned frame with sequence number, CRC, heartbeat, and defined timeouts; invalid or stale frames shall degrade the consumer to a safe state. | SYS-NAV-002, SYS-GNC-001 | T, S |
| SWR-AVN-003 | Sensor acquisition shall validate sequence, range, timestamp, and staleness per channel, and shall mark invalid data as invalid rather than substituting a plausible value. | SYS-NAV-001, SYS-NAV-003 | T, S |
| SWR-AVN-004 | An independent hardware monitor/watchdog shall detect a frozen processor, a missed heartbeat, or a violated timing window and remove actuator and payload energy without software cooperation. | SYS-GNC-004, SYS-AUT-002 | T, A |

## Guidance, navigation and control

| ID | Requirement | Parent SYS | Verification |
| :--- | :--- | :--- | :--- |
| SWR-GNC-001 | The fly-by-wire control laws shall implement normal, alternate, and direct modes with envelope protection, mode annunciation, and rejection or limiting of out-of-envelope commands. | SYS-GNC-001 | S, T |
| SWR-GNC-002 | A crew takeover input shall disconnect autonomy, transition to the selected manual/direct mode, and command a deterministic actuator state with recorded latency and feedback. | SYS-GNC-002 | S, T |
| SWR-GNC-003 | The autopilot/flight director shall implement configured heading, altitude, speed, approach, go-around, hold, and return-to-base modes with explicit validity and transition rules. | SYS-GNC-003 | S, T |
| SWR-GNC-004 | Actuator command management shall enforce rate and position limits, detect saturation or failure, and reconfigure or safe the affected channel with annunciation. | SYS-GNC-004 | A, S, T |

## Estimation and sensor fusion

| ID | Requirement | Parent SYS | Verification |
| :--- | :--- | :--- | :--- |
| SWR-EST-001 | The estimator shall fuse inertial, satellite, barometric, air-data, magnetic, visual, ranging, and radar measurements into a state estimate with covariance and a confidence index. | SYS-NAV-002 | S, T |
| SWR-EST-002 | The estimator shall detect and isolate sensor faults, rejects implausible measurements, and degrade explicitly without silently switching to an unvalidated source. | SYS-NAV-003 | S, T |
| SWR-EST-003 | The confidence index shall drive configured warning and degraded/safe-mode thresholds, and shall be presented consistently to the crew and autonomy functions. | SYS-AUT-003 | S, T |

## Mission, swarm coordination and failsafe

| ID | Requirement | Parent SYS | Verification |
| :--- | :--- | :--- | :--- |
| SWR-MSN-001 | The mission manager shall maintain the active phase, authority/autonomy state, approval list, countdown, and default action, and shall report them to both crew stations and the swarm. | SYS-AUT-001, SYS-PLT-001 | S, T |
| SWR-MSN-002 | Swarm task allocation shall produce advisory assignments, including payload-release delegation proposals, with reasons and confidence; it shall have no release command authority. | SYS-SWM-002 | S, I |
| SWR-MSN-003 | Formation management shall compute geometry, separation and deconfliction states, warn on predicted conflict, and execute a break-safe manoeuvre on configured triggers. | SYS-SWM-001 | S, T |
| SWR-MSN-004 | The failsafe manager shall implement a deterministic lost-link, low-energy, weather, geofence, and health-fault policy with priority ordering, and shall keep payload locks closed during failsafe unless a crew-authorized civil release is explicitly permitted by procedure. | SYS-AUT-002, SYS-SWM-003 | S, T |

## Payload software and release gate

| ID | Requirement | Parent SYS | Verification |
| :--- | :--- | :--- | :--- |
| SWR-PAY-001 | The payload gate shall implement a single fail-closed state machine with physical safe/arm state, per-cell inventory, one-payload release, confirmation timeout, and latched safe fault on any inconsistency. | SYS-PLT-005, SYS-PLT-008, SYS-PLT-004 | S, T |
| SWR-PAY-002 | Release shall require crew two-step approval with countdown, verified friendly site, clear drop area, valid envelope, valid inventory/lock, valid authority/link, and no critical fault; every negative case shall be denied with a reason code. | SYS-PLT-007, SYS-PLT-008, SYS-AUT-001 | S, T |
| SWR-PAY-003 | After release the system shall update payload inventory, mass/CG, and energy state, record the event, latch out the used cell, and prohibit another release until the state is reset and a new approval is granted. | SYS-PLT-006, SYS-PLT-008 | S, T |
| SWR-PAY-004 | Payload software shall expose no excluded interface and no second release path; the payload gate shall be the sole caller of latch and actuator energy, and the boundary audit shall fail closed on any finding. | SYS-SEC-001, SYS-PLT-005 | I, A |

## Communications and security

| ID | Requirement | Parent SYS | Verification |
| :--- | :--- | :--- | :--- |
| SWR-COM-001 | Command, telemetry, and swarm messages shall be authenticated and encrypted with anti-replay (nonce/epoch/counter), and invalid, replayed, stale, or unauthorised messages shall be rejected and logged. | SYS-COM-001 | S, T |
| SWR-COM-002 | The link manager shall compute link health, monitor duty/EIRP limits, and hand a deterministic lost-link state to the failsafe manager. | SYS-COM-001, SYS-AUT-002 | S, T |
| SWR-COM-003 | Secure boot/update, key lifecycle, tamper response, and supplier-boundary checks shall use versioned policies, non-destructive zeroization, and a latched safe-lock state; no excluded interface shall be present in the runtime image. | SYS-COM-002, SYS-SEC-001 | I, T |

## Propulsion and power

| ID | Requirement | Parent SYS | Verification |
| :--- | :--- | :--- | :--- |
| SWR-PRP-001 | Propulsion and power software shall monitor engine, electric boost, fuel/energy, temperature, and bus health, and shall command defined shutdown, isolation, or load-shed on fault. | SYS-PRP-001, SYS-PRP-002 | A, S, T |
| SWR-PRP-002 | The energy manager shall estimate remaining range/endurance with reserve margin, apply wind and density compensation, and trigger early return or divert before the reserve floor. | SYS-PRP-003 | A, S, T |

## Health and environment

| ID | Requirement | Parent SYS | Verification |
| :--- | :--- | :--- | :--- |
| SWR-HLT-001 | The health monitor shall detect and isolate sensor, actuator, propulsion, power, and payload faults, report them with severity, and invoke the configured degradation or safe state. | SYS-NAV-003, SYS-ENV-001, SYS-PLT-003 | S, T |
| SWR-HLT-002 | The system shall monitor environmental limits (temperature, pressure/altitude, humidity, vibration, ingress, EMC-related resets) and warn or abort when configured limits are exceeded. | SYS-ENV-001 | A, T |

## Crew interface and diagnostics

| ID | Requirement | Parent SYS | Verification |
| :--- | :--- | :--- | :--- |
| SWR-HMI-001 | The crew interface shall render the fused picture, phase/mode, authority, prioritised alerts, energy, geofence, DAA, swarm, payload, and landing data with stale/invalid values clearly marked. | SYS-HMI-001, SYS-NAV-004, SYS-NAV-005 | D, S |
| SWR-HMI-002 | Override, return-to-base, payload-release inhibit, and emergency descent shall each be executable in at most two actions with visible confirmation and no hidden mode dependency. | SYS-HMI-002 | D, S |
| SWR-HMI-003 | Manual controls, switches, and annunciation shall be labelled, guarded where required, reachable from the seated position, and usable in day and night lighting; the layout and reach evidence shall be recorded. | SYS-HMI-003 | I, D |
