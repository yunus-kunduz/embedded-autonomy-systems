# System Architecture

- **Baseline:** P2 (2026-12-20), revision P2-RevA
- **Status:** `HOST_REFERENCE_ARCHITECTURE_ONLY_NOT_DESIGN_RELEASED`
- **Scope:** Unarmed civil/industrial crewed swarm aircraft (see [ADR-0001](../../00-program-management/decisions/ADR-0001-product-scope-and-safety-boundary.md) and [ADR-0002](../../00-program-management/decisions/ADR-0002-payload-release-and-crew-authority.md)).
- **Claim status:** `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`
- **Release authority:** `NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE`

## 1. Reference configuration

The platform is a civil high-speed crewed aircraft reference. Values are configuration targets for P3 validation, not demonstrated performance.

| Parameter | Reference value | Basis / status |
| :--- | :--- | :--- |
| Crew | 2 tandem (front PIC, rear mission/swarm operator); single-pilot OPV-capable | P1 CONOPS |
| MTOW | 26,000 kg reference (envelope 24,000–27,500 kg) | Configuration target |
| Payload | 5,000 kg reference (envelope 4,500–6,000 kg), internal bay | Configuration target |
| Wing | Trapezoidal wing, blended wing-body, LERX | Architecture concept |
| Field length | ≤ 1,500 m (target 1,200–1,500 m) | Configuration target |
| Cruise | Mach 0.85–0.92 | Configuration target |
| Supercruise | Mach 1.4+ dry | Configuration target; P3 must verify |
| Ceiling | 55,000 ft | Configuration target |
| Propulsion | 2× low-bypass turbofan, OPR 28–32, T4 1,850–1,950 K, ISG | P2 concept; P4 cycle model |
| Electrical | 270 V DC primary + 28 V DC essential + emergency battery, ≥ 120–180 kW continuous | P2 concept; P4 analysis |
| Environment | −54 to +55 °C operating, −60 to +71 °C storage, 55,000 ft | MIL-STD-810H-style envelope; external test required |
| Radar | X-band AESA, civil weather/obstacle/traffic modes only | No electronic-attack mode |

The aircraft is unarmed and civil. It carries no weapon, effector, munition, warhead, explosive, incendiary, or pyrotechnic actuator, and implements no targeting or engagement function.

## 2. Operational view

- **Crew authority:** PIC commands the aircraft; the mission/swarm operator manages tasks, sensors, and payload approval. Either can inhibit release. Autonomy can be disconnected at any time.
- **Swarm:** the crewed aircraft is the coordination node for Project 01 uncrewed aircraft; the swarm proposes tasks, the crew approves.
- **Payload:** internal bay with serialized non-hazardous payloads released one at a time by a single fail-closed gate at a verified friendly site under crew two-step approval.
- **Contingency:** lost-link return-to-base, emergency descent, manual takeover, and swarm break-safe.

## 3. Functional view

| Function | Description | Primary requirements |
| :--- | :--- | :--- |
| F-01 | Fly the aircraft (FBW, envelope protection, autopilot) | SYS-GNC-001..004 |
| F-02 | Estimate state and integrity | SYS-NAV-001..005 |
| F-03 | Manage authority, approvals and failsafe | SYS-AUT-001..003 |
| F-04 | Coordinate the swarm | SYS-SWM-001..003 |
| F-05 | Carry, verify and release payload safely | SYS-PLT-004..008 |
| F-06 | Present the crew interface | SYS-HMI-001..003 |
| F-07 | Provide propulsion and energy | SYS-PRP-001..003 |
| F-08 | Communicate securely | SYS-COM-001..002 |
| F-09 | Monitor health and environment | SYS-ENV-001 |
| F-10 | Enforce the boundary and support verification | SYS-OPS-001..003, SYS-SEC-001 |

## 4. Logical architecture

```text
Air Vehicle
├── Airframe and flight controls (structure, wing, LERX, control surfaces, gear)
├── Propulsion and energy (2× turbofan, ISG, fuel, 270 V/28 V distribution)
├── Payload system (internal bay, 8 cells, single gate, physical safe/arm)
├── Avionics and computing (FCC A/B/C, ACE, watchdog, mission SoC, payload MCU)
├── Sensors (inertial/air data, GNSS/RTK, ranging/vision, AESA, swarm transponder)
├── Crew station (tandem seats, LAD, HMDS, HOTAS, guarded switches, egress)
└── Datalinks (C2, swarm mesh, remote ID)

Ground / Support
├── Operator and test station
├── Maintenance and configuration interface
└── Manual takeover and termination chain (test only)
```

## 5. Safety partitioning and assurance allocation

| Function | DAL target (proposed) | Rationale |
| :--- | :--- | :--- |
| Flight control computers, FADEC, brakes/gear, primary energy distribution | DAL-A | Flight-critical; loss is catastrophic |
| Sense-and-avoid (DAA), payload release gate, crew alerting, emergency descent | DAL-B | Safety-critical; release and collision hazards |
| Swarm mission planning, AESA civil modes, tactical/COP displays | DAL-C/D | Mission-critical, no direct actuator or release authority |

DAL allocation is a proposal for the certification basis and must be agreed with the authority/partner. This is not a certification claim and no airworthiness claim is made.

## 6. Redundancy and failure concept

- **Flight control:** three dissimilar-monitored flight-control computers (FCC-A/B/C) with command/monitor lanes; a majority vote, with reversion to alternate then direct law. Actuator control electronics (ACE) duplicated per surface group.
- **Power:** two engine-driven ISGs feeding the 270 V DC bus through independent channels, a 28 V DC essential bus, and an emergency battery/ram-air source. Automatic load shedding with AESA/mission loads first.
- **Propulsion:** two engines; a single engine failure permits continued flight or controlled descent within the envelope.
- **Sensors:** multi-source (inertial, air data, GNSS, ranging, vision, AESA). Fault isolation and explicit degradation.
- **Payload:** single gate, normally closed, physical safe/arm, independent interlock. No redundancy that could create a second release path.
- **Software:** partitioned ARINC 653-style environment; flight-critical partitions isolated from mission/application partitions; independent watchdog removes actuator and payload power.
- **Crew:** manual takeover, emergency descent, egress. Crew authority is never removed by the swarm.

## 7. Architecture principles

1. One payload release path; no excluded interface; the boundary is audited at every gate.
2. The crew is the final authority; autonomy is advisory or bounded.
3. The swarm never commands a release.
4. Invalid, stale, or ambiguous data is never interpreted as permission.
5. Host-reference results are clearly separated from physical test evidence.
6. Everything is traceable to P1 IDs, and the architecture is reproducible from configuration-controlled artefacts.

## 8. Limitations

The architecture is a host-reference design baseline: no CAD kernel, FEA, EDA, target compiler, HIL, Iron Bird, wind tunnel, chamber, EMC laboratory, or flight test was used. Numerical performance, structural margins, thermal limits, and certification basis are P3–P12 work.
