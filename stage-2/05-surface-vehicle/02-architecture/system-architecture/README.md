# P2 — System Architecture

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P2 — System & Standards Architecture  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** USV platform architecture (mission computer, real-time controller, safety MCU, thrusters, sensors, radios)  
**Honesty boundary:** Host-reference planning only. No certified components selected; no physical hardware.

---

## 1. Purpose

System architecture for Project 05 USV, consistent with Projects 01–04 three-level embedded architecture (mission computer / real-time controller / safety MCU). Defines roles, responsibilities, and interfaces between subsystems.

---

## 2. Three-level embedded architecture

| Level | Responsibility | Example hardware | Example software/OS | Authority |
|---|---|---|---|---|
| **Mission computer** (high-level) | Perception, mission planning, operator interface, edge AI, shore comms | NVIDIA Jetson Orin Nano 8GB (or Raspberry Pi 5 prototip) | Embedded Linux (Yocto/Buildroot), Python/C++, ROS 2 advisory | Advisory only; no direct thruster/payload-release authority |
| **Real-time controller** (low-level) | Speed/heading control loops, thruster allocation, IMU read, servo | STM32H743 (Cortex-M7, 480 MHz, FPU) | FreeRTOS / Zephyr / bare-metal | Executes commands from mission computer; safety MCU gate |
| **Safety MCU** (independent) | Leak detection, grounding, over-depth, emergency ascent, motor-enable | STM32L476 (low power) or TI TMS570LC43x (safety) | Bare-metal or SAFERTOS | Independent watchdog; physically cuts motor-enable relay |

---

## 3. Subsystem overview

| Subsystem | Components | Interface | Level |
|---|---|---|---|
| Propulsion | 2× electric azimuthing thrusters, 300 W cont / 600 W peak, 48 V DC | ESC (CAN/CANopen), PWM | Real-time controller |
| Power | LiFePO4 48 V 50 Ah, BMS, PDU, DC-DC converters, contactor, EPO | CAN/CANopen, 48 V DC bus | Real-time controller / Safety MCU |
| Navigation | RTK-GNSS (±0.5 m), IMU (9-DOF), electronic compass, speed log | UART/USB (NMEA), I2C/SPI | Real-time controller |
| Sensors | Echosounder, sonde (water quality), camera, AIS, VHF | RS232/RS485, UART, USB/MIPI/ETH | Mission computer |
| Communications | VHF, LTE/4G/5G (coastal), optional acoustic modem | RF, Ethernet, serial | Mission computer |
| Safety | Leak sensors, depth sensor, motor-enable relay, watchdog | Direct wiring, UART/RS485 | Safety MCU |

---

## 4. Control-authority model

- **Mission computer** proposes tasks and setpoints; advisory only.
- **Real-time controller** executes thruster allocation and control loops; subject to safety MCU gate.
- **Safety MCU** independently owns leak/grounding/over-depth/motor-enable; can cut motor-enable physically (normally-energized signal + normally-open contact).
- **Crew authority:** CREWED_BRAIN (Project 03) issues payload tasks with `crew_approved=true`; brain decision advisory to USV's local single payload gate.
- **Swarm:** no release authority; single fail-closed payload gate on USV.

---

## 5. Communication between levels

| Link | Protocol | Direction | Criticality |
|---|---|---|---|
| Mission computer → Real-time controller | CAN-FD / UART | Downlink (setpoints, mode) | High (100 Hz control loop) |
| Real-time controller → Mission computer | CAN-FD / UART | Uplink (telemetry, health) | High (10 Hz telemetry) |
| Real-time controller → Safety MCU | UART/RS485 | Downlink (motor-enable, faults) | Safety-critical |
| Safety MCU → Real-time controller | UART/RS485 | Uplink (watchdog, fault flags) | Safety-critical |
| Mission computer → Shore/swarm | MQTT 5.0 + Sparkplug B over TLS | Bidirectional (task/state) | Medium (50–500 ms latency) |

---

## 6. Safety boundary (architecture level)

- Safety MCU is **independent** from mission computer and real-time controller.
- Motor-enable signal: safety MCU physically controls relay/transistor (software alone insufficient).
- Watchdog: mission computer sends heartbeat to safety MCU; if heartbeat stops, safety MCU disables thrusters.
- Fail-safe state: thrust = 0, rudder/azimuth to centre, emergency ascent (if safe), alarm, shore notification.
- Watchdog chain: mission computer heartbeat → safety MCU watchdog → motor-enable relay.

---

## 7. Out of scope (architecture)

- No certified components selected (host-reference only).
- No HIL, no real-thruster control.
- No class certification or seaworthiness claim.

---

**Honesty boundary:** This architecture is host-reference only. No physical hull, no MCU, no HIL, no real-thruster control.