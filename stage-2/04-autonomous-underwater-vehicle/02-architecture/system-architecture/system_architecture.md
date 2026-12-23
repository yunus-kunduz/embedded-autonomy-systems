# System Architecture

- **Baseline:** P2, revision P2-RevA
- **Status:** `HOST_REFERENCE_ARCHITECTURE_ONLY_NOT_DESIGN_RELEASED`
- **Claim status:** `NO_CERTIFICATION_OR_SEAWORTHINESS_CLAIM`

## 1. Logical architecture

```text
Ground station (industrial PC)
   |  acoustic modem / RF / Wi-Fi
Mission computer (Jetson Orin NX class)  -- advisory
   |  Ethernet / USB
Real-time controller (STM32H7)  -- control + payload gate
   |  CAN FD / RS485 / SPI
Safety MCU (STM32G4, independent supply)  -- leak, depth, thermal, enable, ascent
   |
Thrusters/ESC, ballast/emergency ascent, payload gate, BMS
```

- The mission computer has no direct thruster or payload-release authority.
- The real-time controller executes depth, heading and allocation loops and the single payload gate.
- The safety MCU can independently disable the motor-enable line, lock the payload and command ascent.

## 2. Twelve engineering subsystems

| # | Subsystem | Main content |
| :--- | :--- | :--- |
| 01 | Mechanical design | Pressure hull, frames, penetrators, fairings, ballast, payload bay |
| 02 | Hydrodynamics | Drag, stability, fins, ascent/descent |
| 03 | Pressure and sealing | O-rings, end caps, windows, hydrostatic test |
| 04 | Propulsion | 8-vector thruster set (4 horizontal + 4 vertical), ESC, allocation |
| 05 | Power management | 48 V pack, BMS, DC-DC, distribution, emergency reserve |
| 06 | Electronic hardware | Main control, power distribution, BMS, safety, sensor interface, comms, thruster interface, logger, leak boards |
| 07 | Embedded software | FreeRTOS tasks, drivers, control, diagnostics, safety, logging |
| 08 | Navigation | INS/IMU, DVL, pressure, magnetometer, GNSS surface, ESKF |
| 09 | Guidance and control | Depth cascade, heading autopilot, LOS guidance, allocation |
| 10 | Autonomous decision | Mission state machine, fault management, replanning |
| 11 | Communication | Acoustic modem, RF/Wi-Fi, swarm link |
| 12 | Safety and verification | FMEA/FTA, watchdog, ascent path, MIL/SIL/HIL plan |

## 3. Processor and partition allocation

| Unit | Candidate | Function | Authority |
| :--- | :--- | :--- | :--- |
| Mission computer | Jetson Orin NX | Perception, planning, UI, logs | Advisory |
| Real-time controller | STM32H743/H753 | Control loops, allocation, payload gate | Actuation within interlocks |
| Safety MCU | STM32G4 | Leak, depth, thermal, enable, ascent | Independent inhibit |
| Sensor controller | STM32G4/F4 | Sensor acquisition | Measurement only |
| Power controller | STM32G4 | Energy monitoring, BMS interface | Isolation |
| Ground station | Industrial PC | Operator interface | Approval |

## 4. Data and power flow

- Sensors → sensor controller → real-time controller (and mission computer for perception).
- Mission computer → real-time controller: task-level commands only.
- Real-time controller → thruster interface: rate-limited thrust commands, gated by the safety MCU motor-enable line.
- 48 V battery → main fuse → precharge/contactor → distribution → motor/ESC rails and 24/12/5/3.3 V converters.
- Backup battery → safety MCU → emergency ascent and beacon.

## 5. Safety architecture

The safety path is independent of the mission computer and the real-time controller for the functions in ADR-0001. Its outputs are motor-enable, payload lock and ascent command. The watchdog forces a safe state within 100 ms. A leak in any dry compartment is a hard inhibit.

## 6. Swarm architecture

The vehicle speaks the Stage 2 `swarm-core` contract as an `UNDERWATER_VEHICLE` through the acoustic modem. Task-level messages only; the acoustic latency (`d/1500 m/s`) is explicit. On heartbeat loss the vehicle executes its own `SURFACE` plan (ADR-0002). The adapter is in [08-mission-and-swarm/swarm/auv_link.py](../../08-mission-and-swarm/swarm/auv_link.py).

## 7. Honesty

This is a host-reference architecture. No CAD kernel, FEA, EDA, target build, pressure chamber, pool, sea trial, EMC test or certification was used or exists. External actions are tracked elsewhere.
