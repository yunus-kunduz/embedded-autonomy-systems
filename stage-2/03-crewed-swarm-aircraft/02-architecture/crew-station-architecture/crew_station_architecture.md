# Crew Station Architecture

- **Baseline:** P2 (2026-12-20)
- **Status:** Concept architecture only; no simulator, human-factors trial, reach study or ergonomic evidence.
- **Related:** [ICD](../icd/icd.md), [System architecture](../system-architecture/system_architecture.md), [ADR-0002](../../00-program-management/decisions/ADR-0002-payload-release-and-crew-authority.md)

## 1. Layout concept

Tandem, two-crew station:

```text
      Front (PIC)                         Rear (mission/swarm operator)
+--------------------------+        +--------------------------+
|  LAD 20" x 8" touchscreen |        |  Mission display(s)      |
|  HMDS + standby panel    |        |  Swarm / payload display |
|  Side stick (right)      |        |  Payload safe/arm panel  |
|  Throttle HOTAS (left)   |        |  Swarm disable switch    |
|  Rudder pedals           |        |  Release inhibit switch  |
|  Guarded switch panel    |        |  Guarded switch panel    |
+--------------------------+        +--------------------------+
```

- **Front seat (PIC):** flight path, energy, envelope, DAA and approach; final release approval authority.
- **Rear seat (mission/swarm operator, WCO):** swarm task allocation, sensor fusion, AESA civil modes, payload inventory and site verification; requests release.
- **Single-pilot OPV:** the front station is complete for flight; the rear station can be removed or reconfigured for avionics/fuel volume in an operational variant.

## 2. Controls and displays

| Item | Type | Notes |
| :--- | :--- | :--- |
| Side stick | Active-feedback FBW, right hand, front; left hand rear (or stick) | Envelope and force feedback; pitch/roll |
| Throttle | HOTAS left hand | Thrust, engine management |
| Rudder pedals | Adjustable | Yaw, wheel steering, brakes |
| Large-area display | 20" × 8" touchscreen, front; mission display rear | Primary pages: PFD, engine/energy, map, DAA, swarm, payload, systems |
| Head-mounted display | HMDS with symbology and cueing | Helmet-mounted, day/night |
| Standby instruments | Independent attitude, altitude, airspeed | Battery-powered |
| Payload safe/arm | Guarded physical toggle | Independent of touchscreen |
| Release inhibit | Guarded physical toggle | Crew can always inhibit |
| Swarm disable | Guarded physical toggle | Breaks swarm link authority |
| Emergency descent | Guarded physical switch | Direct mode / descent guidance |
| Fire handles | Per engine, guarded | Shut-off and extinguishing |
| Canopy jettison / ejection | Guarded handles | Crew survival |
| Master caution/warning | Physical and aural | Prioritised alerting |

Touchscreens are not used for the critical emergency or payload safe/arm functions. Every critical action has a physical, guarded control.

## 3. Human engineering standards

- **MIL-STD-1472H** for button/switch sizing and spacing, reach envelope, gloved operation, control-display compatibility, workspace dimensions and restraint.
- **MIL-STD-3009** for NVG-compatible cockpit lighting, colour and luminance.
- Reach analysis: 5th–95th percentile, seated, with gloves and night vision; all primary controls within the seated reach envelope; emergency controls within the maximum reach envelope.
- The crew tasks are designed for two-action execution of override, RTB, release inhibit and emergency descent within three seconds.

## 4. Alerting

Alert priority: warning (red, aural) > caution (amber) > advisory (green/white). The release-gate state and any invalid interlock are always visible. Stale data is annunciated as invalid and suppresses approval.

## 5. Crew workload and authority

- Normal crewed flight: PIC flies or supervises the autopilot; WCO manages the mission.
- HITL payload release: two-step approval with a visible countdown; default action on expiry is deny.
- Authority transfer/reclaim is explicit and time-bounded; the crew can disconnect autonomy at any time.
- A single crew member can inhibit release; release approval requires the authorised role sequence defined in P8.

## 6. Egress and survivability

- Ejection seats or a canopy-jettison/egress path per selected crew-survival equipment; restraint, oxygen and anti-G provisions.
- Emergency lighting, smoke/egress procedures and underwater escape considerations are part of the crew-station safety assessment.

## 7. Limitations

No cockpit mock-up, reach study, human-in-the-loop trial, NVG evaluation or crashworthiness analysis exists. The layout is a concept for P8 detailed design and P9/P12 external human-factors validation.
