# P4 — BMS (Battery Management System)

**Project:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Phase:** P4 — Power & Energy  
**Status:** Draft (host-reference only)  
**Date:** 26 December 2026  
**Applies to:** BMS hardware/software architecture, SOC/SOH, cell balancing, communication  
**Honesty boundary:** Host-reference planning only. No physical BMS built.

---

## 1. Purpose

Battery Management System design for Project 04 AUV. Defines BMS architecture, SOC/SOH estimation, cell balancing, protection functions, and communication interfaces.

---

## 2. BMS hardware architecture (three layers)

| Layer | Function | Components |
|---|---|---|
| AFE (Analog Front End) | Cell voltage, current, temperature sensing | Precision ADC, shunt/Hall effect current sensor, NTC sensors, insulation monitoring |
| Processor | SOC/SOH estimation, cell balancing control, protection logic | STM32G4 / STM32H7 (CAN + high-resolution ADC), ISO 26262-compliant version |
| Communication | CAN/CANopen, Modbus RTU/TCP, NMEA 2000, isolated RS-485 | CAN transceiver (ISO11898-2), galvanic isolation (digital isolator) |

---

## 3. BMS software functions

| Function | Description |
|---|---|
| Cell voltage/current/temperature sensing | Continuous monitoring with median filtering, spike/SNaN removal |
| SOC estimation | Coulomb counting + OCV correction + Kalman/EKF filter |
| SOH estimation | Capacity fade, power fade, internal resistance, self-discharge rate |
| Cell balancing | Passive (100–300 mA/cell) or active (1–2 A balancing) |
| Protection chain | Warning → Alarm → Contactor opening (charge and/or discharge cut-off) |
| Insulation monitoring (IMD) | Insulation resistance monitoring; disconnect on low insulation |
| Fault logging | Event logging and axis data for post-analysis |

---

## 4. Marine-grade requirements

| Requirement | Baseline value | Notes |
|---|---|---|
| Conformal coating | Paralen/Kapton | Salt spray and humidity resistant |
| Enclosure rating | IP65+ | Tuzlu su ve nem karşıtı |
| Operating temperature | –20°C … +55°C | Charge 0…+55°C |
| Galvanic isolation | Digital isolator | Between BMS and other systems |
| SOC/SOH accuracy | ±5% | CCS E-24 requirement |
| Cell voltage imbalance | ≤1% SOC difference | Balancing target |

---

## 5. Communication interfaces

| Interface | Protocol | Connector | Rate | Devices |
|---|---|---|---|---|
| BMS → PDU/ESC | CAN 2.0B / CANopen | Circular marine connector | 1 Mbps | SOC, SOH, faults, voltage/current |
| BMS → Mission computer | Modbus RTU/TCP or NMEA 2000 | Circular marine connector | 115.2 kbps | Battery status, energy remaining |
| BMS → Safety MCU | Isolated RS-485 | Terminal block | 115.2 kbps | Critical faults, disconnect commands |

---

## 6. Out of scope

- No physical BMS built; target build blocked.
- No IEC 62619 class certification performed.
- No validated cryptography or secure boot.

---

**Honesty boundary:** BMS design is host-reference only. No physical BMS exists; external lab certification required for UN 38.3 / IEC 62619.