# Concept of Operations (CONOPS)

- **Project:** Stage 2 / 04 - Autonomous Underwater Vehicle
- **Baseline:** P1 (2026-12-23)
- **Status:** Preliminary design baseline; numerical parameters are validated in P3-P7.

## 1. Purpose

The AUV performs seabed mapping, research and underwater inspection in coastal and
industrial waters to 100 m depth. It is battery-powered, untethered and autonomous,
with an acoustic command link and surface RF/Wi-Fi recovery. It is a civil vehicle: it
carries no weapon, effector or targeting function.

## 2. Mission profiles

| ID | Profile | Summary | Primary role |
| :--- | :--- | :--- | :--- |
| OPS-SCN-01 | Seabed survey | Lawnmower or transect pattern with sonar/camera logging at constant altitude above the bottom. | Autonomous, operator supervises |
| OPS-SCN-02 | Inspection | Follow a pipeline, hull or structure with waypoint and station-keeping segments. | Autonomous with operator override |
| OPS-SCN-03 | Research sampling | Position hold over targets, sensor logging and optional small non-hazardous payload placement. | Operator-approved |
| OPS-SCN-04 | Swarm support | Join the Stage 2 swarm as an underwater sensing/relay member under the crewed coordination node. | Supervised by the brain's crew |
| OPS-SCN-05 | Emergency | Leak, over-depth, over-temperature, power loss or link loss: safe thrusters, locked payload, independent ascent, beacon. | Safety MCU owns |

## 3. Operational domain

- **Water depth:** 0-100 m design, with the safety ascent limit at 110 m.
- **Environment:** 0-40 °C, seawater density 1025 kg/m³, currents up to 0.5 m/s.
- **Launch/recovery:** support vessel or quay, with a handling plan and a recovery procedure.
- **Airspace/sea surface:** COLREG rules apply on the surface; the surface position is reported over RF/Wi-Fi.
- **Authority:** an operator on the ground station approves payload actions; the vehicle's own safety logic is always active.

## 4. Roles and authority

| Role | Responsibilities |
| :--- | :--- |
| Operator | Mission plan, site verification, payload approval, ascent authorization where feasible |
| Safety MCU | Leak, over-depth, over-temperature, motor enable, emergency ascent - independent of other processors |
| Real-time controller | Depth, heading, allocation, payload gate execution |
| Mission computer | Perception, planning, logs, operator display - advisory only |
| Swarm brain (Project 03) | Coordinates tasks and records crew decisions; never releases |

## 5. Normal mission flow

1. **Pre-launch:** pressure hull closed and sealed, leak sensors checked, battery state, navigation alignment, mission plan and geofence loaded.
2. **Launch and descent:** verify positive buoyancy trim, descend to the working depth under depth control.
3. **Transit:** navigate with INS/DVL/pressure; monitor energy reserve and link.
4. **Mission:** execute survey/inspection legs; record sonar, camera and navigation data.
5. **Payload action (if planned):** at a surveyed coordinate the operator approves; the single gate verifies its interlocks and releases one cell.
6. **Ascent and recovery:** ascend, surface, report position over RF, recover.
7. **Emergency:** on a safety fault, disable thrusters, lock the payload, ascend, beacon and wait for recovery.

## 6. Failsafe concept

- **Leak:** thrusters disabled, payload locked, emergency ascent.
- **Over-depth:** at 110 m stop descent and command ascent.
- **Battery:** over-temperature disconnects the pack; low energy terminates the mission and reserves ascent energy.
- **Link loss:** the AUV executes its own `SURFACE` plan; the swarm brain is not required.
- **Navigation invalid:** suspend position-dependent tasks and notify the operator.
- **Payload:** fail-closed single gate, physical arm, interlocks, operator approval, latch-out.

## 7. Interfaces

IMU, DVL, pressure sensors, magnetometer, GNSS (surface), altimeter, forward sonar, leak/humidity sensors, temperature, current/voltage, thrusters and ESC, battery/BMS, acoustic modem, RF/Wi-Fi, payload gate and the ground station.

## 8. Assumptions and limitations

- All numeric targets are preliminary design goals.
- Real operations need vessel support, permits (e.g. harbour authority), insurance, trained operators and a maintenance organisation.
- No certification, class approval or seaworthiness claim is made.
