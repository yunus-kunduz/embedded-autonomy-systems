# Avionics Architecture

- **Baseline:** P2 (2026-12-20)
- **Status:** Architecture concept only; no EDA, PCB, target build or HIL evidence.
- **Related:** [System architecture](../system-architecture/system_architecture.md), [Software architecture](../software-architecture/software_architecture.md), [ICD](../icd/icd.md)

## 1. Architecture style

Hybrid federated/partitioned architecture:

- **Flight-critical core:** triple dissimilar-monitored flight-control computers (FCC-A/B/C) with command/monitor lanes, dual actuator control electronics (ACE), and an independent watchdog/monitor.
- **Payload-safety core:** a dedicated payload gate controller (MCU class) with a physical safe/arm interlock, independent of the mission processor.
- **Mission/application domain:** mission computer/SoC for swarm management, AESA processing, displays and mission planning; advisory only, no direct actuator or release authority.
- **Sensor domain:** inertial/air-data, GNSS/RTK, ranging/vision, AESA radar, traffic, and swarm transponder.
- **Crew interface:** large-area displays, head-mounted display, HOTAS, guarded physical switches and audio.

## 2. Major units

| Unit | Function | Redundancy | DAL (proposed) |
| :--- | :--- | :--- | :--- |
| FCC-A/B/C | FBW laws, command/monitor, actuator commands | Triple dissimilar-monitored | A |
| ACE-1/2 | Actuator drive and monitoring | Dual per surface group | A |
| Watchdog/monitor | Independent timing/power removal | Independent hardware | A |
| FADEC L/R | Engine control and protection | Dual channel per engine | A |
| Payload gate controller | Single release gate, interlocks, safe/arm | Single, fail-closed | B |
| DAA processor | Traffic/obstacle avoidance | Monitored | B |
| Mission computer/SoC | Swarm, AESA processing, mission planning, HMI | Dual (advisory) | C/D |
| AESA radar | Civil weather/obstacle/traffic sensing | Single aperture | C |
| Data concentrator | Sensor/bus aggregation | Dual | B/C |
| Display system | LAD ×2, HMDS, standby | Dual power/data | B |
| Datalinks | C2, swarm mesh, remote ID | Dual where required | B/C |
| Data recorder | Evidence logging | Crash-protected | C |

## 3. Data buses

- **AFDX/ARINC 664-style switched Ethernet:** backbone between FCCs, mission computer, data concentrators, displays.
- **CAN-FD:** payload gate controller, cell sensors, bay doors.
- **ARINC 429 or serial discrete:** legacy air-data/inertial and engine interfaces where selected.
- **Discrete safe/arm and inhibit lines:** hard-wired, independent of the data bus.
- **Time synchronization:** IEEE 1588/PTP or equivalent, with per-message timestamp and validity.

Every message has an ID, source, length, CRC, sequence number, timestamp and timeout. Stale or invalid data is marked invalid and never substituted with a plausible value.

## 4. Sensors

| Sensor group | Reference items | Notes |
| :--- | :--- | :--- |
| Inertial/air data | IMU, ADC, pitot/static, AoA, baro altimeter | Redundant air-data modules |
| Satellite navigation | GNSS/RTK receiver(s) | Anti-jam antenna concept; spoofing monitoring |
| Ranging/vision | Radar altimeter, LiDAR, camera suite | Terrain and obstacle awareness |
| Radar | X-band AESA | Civil weather/obstacle/traffic modes only |
| Traffic | ADS-B in/out, TCAS-compatible | Cooperative and non-cooperative awareness |
| Swarm | Cooperative datalink/transponder | Position, intent, task and payload status |

The AESA radar has no electronic-attack, jamming, or weapon-guidance mode in this baseline.

## 5. Power, cooling and environmental

- 270 V DC primary avionics power and 28 V DC essential bus; per-unit circuit breakers and load shedding.
- AESA and mission processors are liquid-cooled; FCCs are air/fuel-cooled through the thermal management system.
- DO-160G-style environmental categories (temperature, altitude, vibration, humidity, salt fog, power quality, lightning, HIRF) are proposed for the environmental qualification plan.

## 6. Security

- Secure boot with signed images, anti-rollback and recovery.
- Per-device keys, secure element or HSM where selected, and key rotation/revocation.
- Tamper detection with non-destructive key zeroization and actuator safe-lock.
- Supplier binary and runtime-image boundary audit; no excluded interface.

## 7. Standards baseline

See [Standards baseline](../standards/standards_baseline.md): ARP4754A, ARP4761, DO-178C, DO-254, DO-160G, DO-326A/DO-356A, and the proposed certification basis.

## 8. Limitations

No schematic, PCB layout, EDA, target compiler, HIL bench or hardware exists. All DAL assignments are proposals requiring agreement with the authority. The reference MCU/SoC and radar are not selected.
