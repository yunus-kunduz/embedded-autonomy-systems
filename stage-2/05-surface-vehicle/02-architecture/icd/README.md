# P2 — Interface Control Document (ICD)

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P2 — System & Standards Architecture  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Electrical, data, mechanical interfaces between subsystems  
**Honesty boundary:** Host-reference planning only. No physical hardware interfaces tested.

---

## 1. Purpose

Interface Control Document for Project 05 USV. Defines electrical, data, and mechanical interfaces between mission computer, real-time controller, safety MCU, thrusters, sensors, radios, and power system.

---

## 2. Electrical interfaces

| Interface | Connector | Voltage | Current | Protection |
|---|---|---|---|---|
| Battery → PDU | Busbar / M8 lug | 48 V DC nominal (51.2 V LiFePO4) | 200–400 A | Class T fuse (58 V rated), contactor |
| PDU → Thruster ESC | Circular marine connector | 48 V DC | 30 A cont / 60 A peak per thruster | Fuse per thruster, EPO |
| PDU → DC-DC (12 V/24 V) | Terminal block | 48 V DC → 12 V/24 V | 10–20 A | Fuse per converter |
| PDU → Mission computer | Circular marine connector | 48 V DC → 19 V/12 V | 5–10 A | Fuse, isolated |
| Safety MCU → Motor-enable relay | Direct wiring | 48 V DC (coil) | <1 A | Normally-energized signal + NO contact |
| Thruster ESC → Motor | Circular marine connector | 3-phase BLDC | 30 A peak | ESC internal protection |

---

## 3. Data interfaces

| Interface | Protocol | Connector | Rate | Devices |
|---|---|---|---|---|
| Mission computer ↔ Real-time controller | CAN-FD | Circular marine connector | 1 Mbps | Setpoints, telemetry, health |
| Real-time controller ↔ Safety MCU | UART/RS485 | Terminal block | 115.2 kbps | Motor-enable, watchdog, faults |
| Real-time controller → IMU | SPI / I2C | PCB | 1–10 MHz | IMU (9-DOF) |
| Real-time controller → RTK-GNSS | UART (NMEA/UBX) | Circular marine connector | 115.2 kbps | GNSS (±0.5 m) |
| Real-time controller → Echosounder | RS232/RS485 | Circular marine connector | 9.6–115.2 kbps | Depth sounder |
| Mission computer → Camera | USB / MIPI / ETH | Circular marine connector | 100 Mbps–1 Gbps | Object detection camera |
| Mission computer → AIS/VHF | NMEA over UART/TCP | Circular marine connector | 38.4 kbps | AIS transponder, VHF |
| Mission computer → Shore/swarm | MQTT 5.0 + Sparkplug B over TLS | Ethernet / RF modem | 50–500 ms latency | Swarm-core, shore station |

---

## 4. Mechanical interfaces

| Interface | Standard | Notes |
|---|---|---|
| Thruster mounting | Custom flange | 2× azimuth thrusters, ±30° azimuth |
| Battery pack mounting | Custom tray | IP67 enclosure, vibration/shock resistant |
| Sensor pods | Custom brackets | Echosounder, sonde, camera masts |
| Lifting/recovery points | Custom eyes | Deployable by two people or small crane |
| Hull compartments | IP66–IP68 | Electronics compartments |
| Deck layout | Custom | Payload cells (2×), sensor nodes |

---

## 5. Interface rules

1. **Every interface has a unique ID** and documented connector, voltage, current, protection.
2. **Safety-critical interfaces** (motor-enable, watchdog) use direct wiring, not network-only.
3. **Power interfaces** have fuse protection per branch; selective coordination.
4. **Data interfaces** use marine-grade connectors with IP67 rating.
5. **Interfaces are frozen as host-reference** in P2; physical interface validation deferred to P12 (external execution).

---

**Honesty boundary:** This ICD is host-reference planning. No physical interface testing has been conducted.