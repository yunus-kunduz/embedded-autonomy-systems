# Airframe Architecture

- **Baseline:** P2 (2026-12-20)
- **Status:** Concept architecture only; no CAD kernel, FEA, wind-tunnel or structural test evidence.
- **Related:** [System architecture](../system-architecture/system_architecture.md), [ICD](../icd/icd.md), [ADR-0001](../../00-program-management/decisions/ADR-0001-product-scope-and-safety-boundary.md)

## 1. Configuration concept

- **Planform:** blended wing-body (BWB) with a trapezoidal wing and leading-edge root extensions (LERX). The LERX generates vortical lift at high angle of attack and blends into the forward fuselage.
- **Tail:** two canted vertical tails with rudders; a low-observable planform is not a design driver for the civil baseline, but the blended shape is aerodynamically efficient.
- **Crew:** tandem cockpit under a bubble canopy, front PIC and rear mission operator, with crew escape provisions.
- **Payload:** internal payload bay with clamshell doors, 8 serialized cells and a single fail-closed release gate. The bay is sized for relief-supply cassettes, sensor nodes, relay pods, EO/IR sensor pods and marker/beacon units - not for any energetic store.
- **Landing gear:** retractable tricycle gear with nose steering and main-wheel brakes.
- **Configuration status:** `CONCEPT_ONLY_NOT_RELEASED_FOR_PRODUCTION`.

## 2. Reference geometry (P3 to refine)

| Parameter | Reference value | Note |
| :--- | :--- | :--- |
| Overall length | ≈ 19.0 m | Concept |
| Wingspan | ≈ 13.5 m | Concept |
| Overall height | ≈ 5.0 m | Ground line to tail tip |
| Reference wing area | ≈ 78 m² | Trapezoidal reference |
| Aspect ratio (reference) | ≈ 2.34 | Blended planform; not a conventional wing |
| Leading-edge sweep | ≈ 42° | Supersonic/transonic trade |
| Internal bay | ≈ 6.0 × 1.4 × 0.85 m | 8 cells; P3 sizing from payload envelopes |
| Payload bay door | 2 clamshell panels | Acoustic and clearance treatment |

Geometry is a reference for interface and mass studies only. Aerodynamic, aeroelastic, and structural validation is P3 work.

## 3. Structural concept

- **Primary structure:** carbon-fibre reinforced polymer (CFRP) semi-monocoque fuselage/wing torque box, CFRP skins with titanium and aluminium-alloy fittings.
- **Material allocation:**
  - CFRP (epoxy, high-strength intermediate-modulus fibre): primary skins, spars, ribs, bay structure.
  - 7075-T6 aluminium: high-load fittings, landing-gear attachments, access panels.
  - Titanium alloy: engine mounts, hot-section brackets, firewall, exhaust interfaces.
  - Engineering polymers: radomes, fairings, ducting, non-structural brackets.
- **Load paths:** wing lift to centre box, landing loads through gear bays, engine thrust through mounts to wing rear spar, payload loads through bay rails to keel frames, and crew/seat loads to cockpit frames.
- **Damage tolerance and fatigue:** safe-life or damage-tolerance approach to be selected in P3 with an inspection programme.
- **Lightning protection:** conductive mesh/bonding and current-return paths; P2 concept only.
- **Fire zones:** engine and APU/thermal zones with firewalls and detection.

## 4. Flight-control surfaces

| Surface | Function | Actuation |
| :--- | :--- | :--- |
| Leading-edge flaps | Lift augmentation at low speed | Hydraulic/electromechanical |
| Trailing-edge flaperons | Roll and lift | Redundant electro-hydrostatic |
| Elevons | Pitch and roll | Redundant electro-hydrostatic |
| Rudders (canted tails) | Yaw | Redundant electro-hydrostatic |
| Speed brake / spoilers | Drag control | Hydraulic |

The actuation architecture is redundant per surface group, with actuator control electronics (ACE) and independent power channels. The FBW laws are defined in P7; P2 fixes the allocation.

## 5. Crew station and canopy

- Tandem seating with PIC forward and mission operator aft; adjustable seats, five-point restraints, head/neck protection and oxygen.
- Bubble canopy with jettisonable transparency and crew-escape provisions (ejection seats are COTS crew-survival equipment; the project does not design a pyrotechnic device).
- Cockpit layout, displays, HOTAS and guarded switches are in [Crew station architecture](../crew-station-architecture/crew_station_architecture.md).

## 6. Internal payload bay

- Two clamshell doors with an open/closed and locked/unlocked sensor.
- 8 cells on a modular rack; each cell has a payload-presence sensor, a mass estimate, and a mechanical lock monitor.
- Single release gate: normally closed, spring-biased, non-pyrotechnic actuator (pneumatic or electromagnetic), physical safe/arm interlock. No energetic cartridge is used.
- Bay acoustic environment: 165-175 dB SPL when open at transonic speed is a structural and payload-retention design driver; acoustic treatment and door sequencing are required.
- The bay carries no weapon, munition, warhead, explosive, incendiary, or pyrotechnic item; the interface is a civil modular payload interface defined in the ICD.

## 7. Interfaces

Airframe interfaces to the payload gate, landing gear, control surfaces, engines, fuel, electrical harnesses, and the crew station are in the [ICD](../icd/icd.md). Mechanical interface control drawings are P3 work.

## 8. Limitations

The airframe has no CAD kernel, FEA, flutter analysis, wind-tunnel or flight-test evidence. All dimensions, materials and load paths are conceptual and must be validated in P3 (aerodynamics/structures/CAD/manufacturing) and by external test campaigns in P12.
