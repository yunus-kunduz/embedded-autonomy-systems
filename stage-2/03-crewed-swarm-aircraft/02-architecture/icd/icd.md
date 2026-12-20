# Interface Control Document (ICD)

- **Baseline:** P2 (2026-12-20), revision ICD-P2-RevA
- **Status:** `CONCEPT_ICD_NOT_HARDWARE_VERIFIED`
- **Signal list:** [icd_signals.csv](icd_signals.csv) (49 controlled signals)
- **Related:** [System architecture](../system-architecture/system_architecture.md), [Avionics architecture](../avionics-architecture/avionics_architecture.md)

## 1. Purpose and rules

This ICD defines the logical interfaces between aircraft systems. It is not a wiring diagram, pinout or hardware interface drawing; those are P3/P5 outputs. Every interface shall be typed, versioned, range-checked and time-stamped, and every consumer shall have a defined behaviour for invalid, stale, missing and conflicting data.

Interface rules:

1. **Invalid is not zero.** A missing or stale value is marked invalid and never replaced by a plausible value.
2. **Timeout is mandatory.** Every periodic signal has a timeout and a fail-safe action.
3. **Payload authority is single.** Only the payload gate controller commands latch and cell energy; the safe/arm and inhibit discretes are hard-wired.
4. **Advisory does not mean authoritative.** The mission/application processor cannot command flight-critical actuators or payload release.
5. **No excluded interface.** No weapon, effector, targeting, engagement, combat-coordination, pyrotechnic or second release interface is defined.

## 2. Signal groups

| Group | Signals | Examples |
| :--- | :--- | :--- |
| Sensors and air data | SIG-001..009 | IMU, air data, GNSS/RTK, baro, radar altimeter, LiDAR, camera, AESA civil tracks, ADS-B |
| Swarm and C2 links | SIG-010..014 | Swarm state/intent/payload, C2 uplink/downlink |
| Flight-control and actuation | SIG-015..020, SIG-039 | FCC commands, cross-channel, ACE feedback, surface position, HOTAS |
| Propulsion and energy | SIG-021..027 | Engine data, thrust command, fuel, ISG, 270 V/28 V buses, emergency battery |
| Watchdog and safety discretes | SIG-028..029, SIG-043 | Heartbeat, safe-state command, guarded switch discretes |
| Payload system | SIG-030..038 | Safe/arm, inhibit, crew approval, site verification, inventory/mass, gate command, release confirmation, bay doors |
| Crew interface | SIG-040..042 | LAD touch, HMDS, display pages |
| Security and tamper | SIG-044..045 | Tamper, zeroization/safe-lock status |
| Utility and health | SIG-046..049 | Gear, brakes, time sync, BIT status |

## 3. Critical interface rules

- **Payload safe/arm (SIG-030)** and **release inhibit (SIG-031)** are hard-wired discretes, not bus messages. An open or invalid circuit is treated as SAFE/INHIBIT.
- **Watchdog safe-state (SIG-029)** removes actuator and payload energy by hardware; it does not depend on the FCC software.
- **Gate release command (SIG-036)** is a one-cell pulse with a bounded energy and duration; the gate is normally closed and spring-biased.
- **Release confirmation (SIG-037)** must be received within the configured timeout or the gate enters a latched safe fault.
- **Crew approval (SIG-032)** is role-coded and expires; the default on expiry is deny.
- **Site verification (SIG-033)** is fail-closed: unknown or low confidence means not friendly.
- **270 V/28 V buses (SIG-025/026)** report over/under-voltage and current; the essential bus is backed by the emergency battery.
- **Time sync (SIG-048)** loss marks timestamps unsynchronized; local monotonic time is used for control.

## 4. Data-bus allocation

| Bus | Signals | Notes |
| :--- | :--- | :--- |
| AFDX/switched Ethernet backbone | Air data, FCC cross-channel, display, health, GNSS to mission | Deterministic virtual links |
| CAN-FD | Payload cells, bay doors, site verification to gate | Short, bounded payload network |
| Hard-wired discretes | Safe/arm, inhibit, watchdog, tamper, guarded switches | Independent of software |
| Encrypted C2 link | Command/telemetry | Authenticated, anti-replay |
| Swarm TDMA link | Member state, intent, payload status | Cooperative, advisory |

## 5. Configuration and verification

- The signal list is configuration-controlled; a change requires an impact analysis on the consuming partition, safety assessment and tests.
- Verification: host interface tests, fault-injection (timeout, corruption, sequence, stale), and HIL later. All are `NOT_EXECUTED` at P2.
- The CSV is validated for unique IDs, known endpoints, required columns, timeout presence and fail-safe text.

## 6. Limitations

The ICD is logical only. No harness, connector, pinout, electrical load, EMI/EMC qualification or hardware test exists. Endpoint names are architecture roles, not selected equipment. The interface will be refined in P3/P5 and verified in P9.
