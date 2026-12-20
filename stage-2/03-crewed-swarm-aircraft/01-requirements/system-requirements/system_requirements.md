# System Requirements Specification (SRS)

- **Baseline:** P1 (2026-12-20)
- **Scope:** Unarmed civil/industrial crewed swarm aircraft (see [ADR-0001](../../00-program-management/decisions/ADR-0001-product-scope-and-safety-boundary.md)).
- **Verification methods:** A = analysis, I = inspection/review, S = simulation (MIL/SIL/Monte Carlo), T = test (bench/HIL/Iron Bird/flight), D = demonstration.

Every requirement is traceable to software and safety requirements in the [traceability matrix](../../00-program-management/traceability/traceability_matrix.csv). Numerical limits marked "configured" are parameters validated before flight and finalized in P2/P3.

## Platform, airframe and payload

| ID | Requirement | Verification |
| :--- | :--- | :--- |
| SYS-PLT-001 | The aircraft shall be a crewed, fixed-wing platform supporting crewed manual, augmented, supervised-autonomy, delegated-autonomy and autonomous-contingency modes with versioned configuration data and an always-visible authority state. | I, S |
| SYS-PLT-002 | The system shall maintain a parametric mass, centre-of-gravity, payload-inventory and energy model and shall prevent arming or take-off when weight-and-balance or payload limits are exceeded or invalid. | A, S, T |
| SYS-PLT-003 | The airframe shall be designed and analysed to configured limit and ultimate load factors, gust, landing, and ground-handling cases with positive structural margins, and shall remain within the approved flight envelope in all modes. | A, S, T |
| SYS-PLT-004 | The payload bay shall carry at least six individually identified, serialized, non-hazardous civil payloads (relief supplies, sensor nodes, relay pods, marker/beacon units) with per-cell presence, mass and lock sensing. | I, S |
| SYS-PLT-005 | Payload release shall use exactly one fail-closed, normally-closed, spring-biased, non-pyrotechnic gate with a physical safe/arm interlock; it shall implement no excluded interface, no destructive anti-tamper action and no second or hidden release path. | I, A, S |
| SYS-PLT-006 | The payload system shall measure or estimate payload mass and CG offset, report lock/latch and release-actuator status, and update mass/CG and flight-envelope state after every release. | A, S, T |
| SYS-PLT-007 | The system shall verify a friendly drop site using a pre-briefed site ID and geofence, cooperative identification, and a visual marker or explicit crew confirmation; unknown, mismatched, ambiguous, or low-confidence sites shall be classified as not friendly. | S, D |
| SYS-PLT-008 | Payload release shall require authenticated crew two-step approval with a countdown, valid release envelope, clear drop area, valid payload inventory and lock, valid authority and datalink, and no critical health fault; any invalid, stale, or unknown condition shall inhibit release, and each release shall be one-payload-only with cell latch-out. | S, T |

## Propulsion and power

| ID | Requirement | Verification |
| :--- | :--- | :--- |
| SYS-PRP-001 | The aircraft shall use a redundant hybrid propulsion system with engine control, electric boost/generation, fuel/energy monitoring and independent shutdown paths, capable of safe continued flight or a controlled emergency descent after a single propulsion failure. | A, S, T |
| SYS-PRP-002 | Electrical power generation, storage, and distribution shall provide redundant essential buses, emergency power, overcurrent/temperature protection and defined load shedding, with at least 20 % margin over worst-case mission load. | A, S, T |
| SYS-PRP-003 | The system shall estimate remaining energy/range with reserve margin and wind/density compensation, and shall trigger early return or divert before the reserve floor is reached. | A, S, T |

## Navigation, sensors and fusion

| ID | Requirement | Verification |
| :--- | :--- | :--- |
| SYS-NAV-001 | The system shall ingest timestamped measurements with validity flags from IMU, GNSS/RTK, barometric and radar altimeters, pitot/static, magnetometer, camera, LiDAR, weather/obstacle radar, ADS-B/TCAS traffic, cooperative swarm transponder, and payload monitoring. | I, S |
| SYS-NAV-002 | The system shall produce a fused navigation and attitude estimate with covariance and a confidence/uncertainty index available to guidance, autonomy, and both crew stations. | S, T |
| SYS-NAV-003 | The system shall detect, isolate, and recover from sensor faults and shall degrade explicitly, including GNSS-denied and single-sensor-loss operation, while annunciating the degraded mode to the crew. | S, T |
| SYS-NAV-004 | The system shall build a 360-degree situational-awareness picture combining ownship state, traffic, terrain/obstacles, weather, geofence, swarm members, and landing-site status. | S, I |
| SYS-NAV-005 | The system shall compute and display a traffic/obstacle separation and DAA vector from valid tracks with at least 5 Hz output and at most 500 ms latency from track update to display. | S, T |

## Guidance, navigation, control and crew takeover

| ID | Requirement | Verification |
| :--- | :--- | :--- |
| SYS-GNC-001 | The fly-by-wire system shall provide normal, alternate, and direct control-law modes with envelope protection, mode annunciation, and rejection or limiting of out-of-envelope commands. | S, T |
| SYS-GNC-002 | The crew shall be able to disconnect autonomy and take manual control with a deterministic actuator-safing and feedback behaviour, and the takeover shall be recorded with latency. | S, T, D |
| SYS-GNC-003 | The autopilot and flight director shall provide configured heading, altitude, speed, approach, go-around, hold, and return-to-base modes with transition management between them. | S, T |
| SYS-GNC-004 | The system shall manage actuator saturation and rate/position limits, monitor control-surface and actuator health, and reconfigure or safing on detected failure. | A, S, T |

## Swarm coordination

| ID | Requirement | Verification |
| :--- | :--- | :--- |
| SYS-SWM-001 | The aircraft shall exchange authenticated state, intent, task, and payload-status messages with Project 01 uncrewed aircraft, maintain formation geometry with separation monitoring and deconfliction, and designate the crewed aircraft as the coordination node when configured. | S, T |
| SYS-SWM-002 | The swarm coordination function shall propose task allocation and payload delegation (including whether Project 01 or the crewed aircraft places a payload) as advisory decisions that require crew approval and that shall never command a release directly. | S, I |
| SYS-SWM-003 | On swarm datalink loss the system shall execute a deterministic break-safe formation plan and shall continue the crewed mission without depending on the swarm; the uncrewed members shall follow their own lost-link plan. | S, T |

## Communications and security

| ID | Requirement | Verification |
| :--- | :--- | :--- |
| SYS-COM-001 | Command, control, and swarm communications shall use authenticated, integrity-protected encryption with anti-replay, link-health scoring, duty-cycle and EIRP limits, and a defined lost-link behaviour. | A, S, T |
| SYS-COM-002 | The system shall support secure boot and signed update hooks, per-device key management, non-destructive tamper response with key zeroization and actuator safe-lock, and threat-model evidence; supplier binaries and runtime images shall be boundary-audited. | A, I, T |

## Crew station and human interface

| ID | Requirement | Verification |
| :--- | :--- | :--- |
| SYS-HMI-001 | The flight deck and mission station shall present the fused 360-degree picture, active phase/mode, authority and autonomy state, prioritised alerts, energy/range, geofence/corridor status, DAA vector, swarm state, payload inventory, and landing status. |
| SYS-HMI-002 | In the HMI benchmark the crew shall be able to command override, return-to-base, payload-release inhibit, or emergency descent within at most two actions and three seconds, with confirmation feedback shown. | D, S |
| SYS-HMI-003 | The crew stations shall provide reachable, labelled, guarded manual controls and switches for flight, payload safe/arm, inhibit, and emergency functions, with lighting/annunciation suitable for day and night operation. | I, D |

## Autonomy, authority and failsafe

| ID | Requirement | Verification |
| :--- | :--- | :--- |
| SYS-AUT-001 | The system shall manage HITL/HOTL authority with an explicit approval list, authority transfer/reclaim status, an intervention countdown, and a defined default action on expiry. | S, T |
| SYS-AUT-002 | The system shall trigger return-to-base, hold, divert, or a safe emergency descent on crew command, energy reserve, weather limit, geofence breach, health fault, or datalink loss, with a defined priority order and logged transitions. | S, T |
| SYS-AUT-003 | The system shall compute a confidence index and safety/operational-rule violation warnings, and shall enter an explicit degraded or safe mode when configured thresholds are exceeded. | S, T |

## Environment

| ID | Requirement | Verification |
| :--- | :--- | :--- |
| SYS-ENV-001 | The aircraft systems shall operate within configured temperature, altitude, humidity, vibration, shock, dust/water ingress, and EMC limits, with those limits recorded and verified by external environmental and EMC campaigns. | A, T |

## Operations and verification

| ID | Requirement | Verification |
| :--- | :--- | :--- |
| SYS-OPS-001 | The system shall provide safe arm/take-off/landing/emergency procedures and a verified manual-takeover and flight-termination chain for SIL, HIL, Iron Bird and flight tests. | S, T, I |
| SYS-OPS-002 | Verification shall be requirement-traceable and reproducible, recording tool/model version, configuration hash, random seed, coverage, and pass/fail evidence. | I, S |
| SYS-OPS-003 | The project shall deliver an ICD and step-by-step ground and flight-test cards; real flight testing shall be explicitly marked as not executed unless performed by an authorised crew with approvals. | I |

## Security

| ID | Requirement | Verification |
| :--- | :--- | :--- |
| SYS-SEC-001 | The system shall enforce the ADR-0001 boundary in architecture, interfaces, code, CAD, supplier binaries, and test evidence, with a boundary audit at every phase gate and a fail-closed disposition on any excluded-interface finding. | I, A |
