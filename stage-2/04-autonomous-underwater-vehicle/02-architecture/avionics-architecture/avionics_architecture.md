# Avionics Architecture

- **Baseline:** P2-RevA
- **Status:** Host-reference design intent; no EDA, PCB or hardware exists.

## Processor allocation

| Unit | Candidate | Function |
| :--- | :--- | :--- |
| Mission computer | Jetson Orin NX | Perception, planning, UI, logs |
| Real-time controller | STM32H743/H753 | Depth/heading loops, allocation, payload gate |
| Safety MCU | STM32G4 class | Leak, depth, thermal, enable, ascent |
| Sensor controller | STM32G4/F4 | Sensor acquisition |
| Power controller | STM32G4 | BMS, energy monitoring |
| Ground station | Industrial PC | Operator UI |

## Sensors

INS 1, IMU 2, DVL 1, pressure 2, magnetometer 1-2, GNSS 1 (surface), altimeter 1, forward sonar 1, temperature 4+, leak per dry compartment, humidity, current and voltage per branch.

## Comms

CAN FD / RS485 / UART / SPI / I2C internally; acoustic modem underwater; RF/Wi-Fi at the surface; Ethernet/USB 3.0 for sonar, camera and storage.

## Design rules

- 4-6 layer PCBs with a continuous reference plane, controlled impedance, thermal vias and creepage/clearance for 48 V.
- ESD/TVS, reverse-polarity protection, galvanic isolation, common-mode chokes, EMI filters and an external watchdog.
- Conformal coating, locking connectors, test points, SWD and serial-number tracking.

## Honesty

No schematic, Gerber, stack-up or EMC measurement exists. The processor variants, their environmental ratings and the final connectivity are to be verified in P5/P12.
