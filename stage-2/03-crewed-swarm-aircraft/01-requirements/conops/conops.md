# Concept of Operations (CONOPS)

- **Project:** Stage 2 / 03 — Crewed Swarm Aircraft
- **Baseline:** P1 (2026-12-20)
- **Status:** Initial civil/industrial baseline; numerical platform parameters are finalized in P3.

## 1. Purpose

This CONOPS defines how the crewed swarm aircraft is operated, supervised, constrained, and verified. The aircraft combines a human flight crew with a supervised-autonomy system and acts as the coordination node for a civil swarm that includes the uncrewed aircraft of Stage 2 / Project 01.

The product is intended for civil and industrial missions such as infrastructure and boundary inspection, mapping, environmental survey, search-and-rescue support, communication relay, and disaster-relief logistics. It is not a weapon system and has no weapon, effector, targeting, or engagement function. It carries no explosive, incendiary, or pyrotechnic payload and no hidden injury-causing debris.
 No excluded interface is implemented, and the payload release path is a single fail-closed gate under crew authority.

## 2. Platform concept

- **Configuration:** crewed fixed-wing aircraft with a pressurized or unpressurized cabin, twin propulsion with a hybrid electric boost, a payload bay, and a cooperative swarm datalink. The detailed aerodynamic and propulsion architecture is finalized in P2/P3.
- **Crew:** pilot-in-command (PIC) on the flight deck, mission operator at the mission station. Both can inhibit payload release.
- **Flight modes:** crewed manual, crewed with flight-director augmentation, supervised autonomy (HITL), delegated autonomy (HOTL), and autonomous contingency (e.g., lost-link RTB). Authority is always visible.
- **Swarm role:** command and coordination node for one or more Project 01 uncrewed aircraft. Formation geometry, task allocation, and payload-release proposals are advisory to the crew.
- **Payload:** multiple individually identified non-hazardous payloads (relief supplies, sensor nodes, relay pods, marker/beacon units) released one at a time through a single fail-closed gate.
- **Recovery:** prepared airfield/runway with instrument or visual approach; go-around and divert are always available.

## 3. Operational scenarios

| ID | Scenario | Summary | Primary human role |
| :--- | :--- | :--- | :--- |
| OPS-SCN-01 | Infrastructure/boundary patrol | Cooperative sweep with Project 01 aircraft; sensor coverage and geofence monitoring; anomaly reporting | PIC flies/supervises; mission operator monitors swarm and payload |
| OPS-SCN-02 | Search-and-rescue support | Fused visual/thermal/radar search, relay node placement, and supply drop to a verified friendly rescue site | Mission operator designates search areas and approves drops; PIC retains flight authority |
| OPS-SCN-03 | Disaster-relief logistics | Multiple serialized non-hazardous payloads released at surveyed, geofenced sites with crew approval and post-release mass/CG update | Crew verifies site, approves each release, can inhibit |
| OPS-SCN-04 | Communication relay | The aircraft and swarm hold a mesh relay while the crewed aircraft manages allocation and energy | Mission operator manages relay plan |
| OPS-SCN-05 | Mapping/environmental survey | Survey legs with quality monitoring and swarm task sharing | PIC monitors flight; operator monitors sensors |
| OPS-SCN-06 | Emergency/contingency | Crew takes direct control, the aircraft enters lost-link RTB or a safe emergency descent, and payload stays locked unless the crew explicitly authorises a release | PIC directs; crew executes checklist |

All scenarios assume the aircraft remains within its configured envelope, geofence, approved airspace, and crew authority.

## 4. Operational domain

- **Airspace/operations:** VFR and IFR as equipped and approved; VLOS/BVLOS for the uncrewed partners; altitude corridor and geofence data-driven and validated before flight.
- **Launch/recovery:** prepared airfield with surveyed approach/departure, runway performance data, wind/gust limits, and alternate fields.
- **Drop sites:** pre-briefed friendly sites with known coordinates, a geofence, cooperative identification, and a visual marker or crew confirmation. Unknown or unverified sites are never treated as friendly.
- **Weather/environment:** wind, gust, turbulence, icing, temperature, density, precipitation, and visibility limits are configuration parameters with warning and abort/divert logic.
- **Navigation environment:** GNSS/RTK with inertial and visual augmentation, radar altimeter, terrain awareness, and degraded operation under GNSS loss or sensor faults.
- **Communications:** encrypted command-and-control and swarm links, link-health scoring, and a deterministic lost-link plan that does not require continuous connectivity.

## 5. Roles and human authority

| Role | Responsibilities |
| :--- | :--- |
| Pilot-in-command (PIC) | Flight authority, manual takeover, envelope and emergency decisions, final flight-termination decision |
| Mission operator | Swarm task management, sensor and payload monitoring, site verification, payload-release approval, relay planning |
| Swarm coordination lead (software role) | Proposes formation, task allocation, and payload-release options; never overrides the crew |
| Ground supervisor / test conductor | Test-card authority, ground safety, exclusion zone, manual-takeover and termination chain during tests |
| Maintainer | Configuration, payload lock/inventory, sensor calibration, safe/arm state, and system health |
| Observer(s) | Visual/airspace watch and traffic, obstacle, or weather reporting when required |

Authority model:

- **Crewed authority:** the PIC can always disconnect autonomy, take manual control, and inhibit payload release.
- **Human-in-the-loop (HITL):** payload release and other listed actions pause for crew approval.
- **Human-on-the-loop (HOTL):** the system executes within an approved envelope and the crew may intervene.
- **Authority transfer/reclaim:** explicit, visible, and time-bounded. Ambiguous states resolve to a safe state.
- **Intervention countdown:** the crew sees the remaining time and the default action if a window expires.

## 6. Normal mission flow

1. **Preflight:** load configuration, weight/balance and payload inventory, sensor/health checks, geofence and swarm plan validation, weather/wind limits, airfield and alternate status, datalink health.
2. **Start, taxi, departure:** crew checks, propulsion and power verification, take-off within performance limits.
3. **Climb and join-up:** the swarm joins in a defined formation with separation and deconfliction monitoring.
4. **Mission:** track the active leg, monitor swarm state and sensor quality, replan on weather/traffic/obstacle/geofence/energy triggers.
5. **Payload mission (when planned):** arrive at a friendly site; verify site ID, geofence, cooperative identification, visual marker, and clear drop area; the mission operator requests two-step release approval; the PIC can inhibit; the gate releases one payload only if every interlock is valid; mass/CG and inventory update; the event is logged.
6. **Swarm payload delegation:** if Project 01 has sufficient payload and conditions are valid, the crew may assign it the drop; otherwise the crewed aircraft is assigned. The crew approves every release.
7. **Recovery:** approach, landing checks, go-around or divert if limits fail, touchdown, shutdown, and evidence logging.

## 7. Payload and failsafe concept

- **Envelope protection:** commands outside airspeed/altitude/attitude/load limits are limited or rejected and shown to the crew; a direct-law mode is available with degraded protection explicitly annunciated.
- **Geofence and altitude corridor:** predicted breaches warn and trigger containment/RTB, with containment prioritized over mission completion.
- **Detect and Avoid (DAA):** traffic and obstacle alerts provide guidance and separation vectors; autonomous manoeuvre authority is configured and reported.
- **Datalink loss:** deterministic backup plan (hold, RTB, or land at a pre-approved site) depending on phase, energy, health, geofence, and risk policy. The swarm is released to its own lost-link plan, and the crewed aircraft does not depend on the swarm.
- **Energy/fuel reserve:** early-return trigger before the reserve floor, with alternate field margin.
- **Health and faults:** sensors, actuators, propulsion, power, and structure are monitored; invalid data is isolated and degradation is explicit.
- **Payload release safety:** fail-closed, single gate, physical safe/arm, crew two-step approval, friendly-site verification, clear drop area, valid envelope and inventory, valid authority/link, no critical fault. A used cell latches out; a second release requires a new state and approval.
- **Manual takeover and flight termination:** integrated for test and emergency use, with an independent test chain during ground and flight tests.
- **Safe outcome policy:** go-around, divert, controlled landing, or emergency descent within airspace constraints; the crew is the final authority.

## 8. External interfaces

Detailed in the future ICD (P2):

- **Sensors:** IMU, GNSS/RTK, barometric and radar altimeters, pitot/static, magnetometer, camera, LiDAR, weather/obstacle radar, ADS-B/TCAS traffic, and a cooperative swarm transponder.
- **Actuators/vehicle:** engines, electric boost, propellers, control surfaces, flaps, trim, landing gear, brakes.
- **Payload:** payload inventory/lock sensors, release actuator feedback, mass/CG, safe/arm state.
- **Communications:** encrypted datalink to ground, swarm mesh to Project 01 aircraft, remote ID.
- **Crew stations:** flight deck controls/displays, mission station, intercom, emergency controls.
- **Ground:** operator/test station, maintenance interface, manual takeover and termination chain.

## 9. Assumptions, limitations, and open decisions

- Numerical targets (mass, payload capacity, endurance, cruise speed, ceiling, field length, wind limits) are configuration parameters to be agreed with the product owner and validated in P2/P3.
- The baseline is not certified and makes no airworthiness or flight-test claim.
- Real flight requires authority approvals, an approved safety case, trained crew, maintenance organisation, and insurance; project artefacts prepare evidence but do not replace approvals.
- Open decisions for P2/P3: exact propulsion architecture, energy source, actuator set, sensor suite, AESA radar capability and civil limits, cockpit layout, and environmental limits.
- Explicitly out of scope: weapon/effector integration, target data, fire envelopes, combat coordination, autonomous release, and any excluded interface in ADR-0001.
