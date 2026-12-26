# P5 — Firmware

**Project:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Phase:** P5 — Embedded Control  
**Status:** Draft (host-reference only)  
**Date:** 26 December 2026  
**Applies to:** Real-time firmware (STM32H743, STM32L4/TMS570)  
**Honesty boundary:** Host-reference planning only. No firmware deployed to physical hardware.

---

## 1. Purpose

Real-time firmware architecture for Project 04 USV. Defines STM32H743 real-time controller and STM32L4/TMS570 safety MCU firmware responsibilities, communication interfaces, and build requirements.

---

## 2. Real-time controller (STM32H743)

| Attribute | Baseline value | Notes |
|---|---|---|
| MCU | STM32H743 (Cortex-M7, 480 MHz, FPU) | 2 MB flash, 1 MB RAM |
| RTOS | FreeRTOS / Zephyr / bare-metal | Prototip: Zephyr; Seri: FreeRTOS/SAFERTOS |
| Control loop rate | 100 Hz | Speed/heading autopilot, thruster allocation |
| Interfaces | CAN-FD, UART/RS485, SPI/I2C | Mission computer, safety MCU, IMU, GNSS |
| Build | C11, `-Wall -Wextra -Werror -pedantic`, UBSan | Host build with 0 failures |
| WCET analysis | Required | Worst-Case Execution Time on target hardware |

### Responsibilities

- Speed/heading control loops
- Differential azimuthing thruster allocation (pseudo-inverse, saturation)
- IMU read and sensor fusion (ESKF)
- Servo/ESC commands
- Communication with safety MCU over UART/RS485
- Communication with mission computer over CAN-FD/UART

---

## 3. Safety MCU (STM32L476 / TMS570LC43x)

| Attribute | Baseline value | Notes |
|---|---|---|
| MCU | STM32L476 (low power) or TI TMS570LC43x (safety) | Independent from mission computer |
| RTOS | Bare-metal or SAFERTOS | Safety-certified option |
| Watchdog | Independent (windowed/hardware) | Motor-enable cutoff on timeout |
| Interfaces | UART/RS485, direct wiring | Real-time controller, motor-enable relay |
| Motor-enable | Normally-energized signal + NO contact | Physically cuts power on fault |

### Responsibilities

- Leak detection
- Grounding detection
- Over-depth protection
- Emergency ascent (if safe)
- Motor-enable relay control (physical cut)
- Independent watchdog refresh from mission computer heartbeat

---

## 4. Firmware interfaces

| Interface | Protocol | Direction | Criticality |
|---|---|---|---|
| Mission computer ↔ Real-time controller | CAN-FD / UART | Bidirectional | High (100 Hz control loop) |
| Real-time controller ↔ Safety MCU | UART/RS485 | Bidirectional | Safety-critical |
| Real-time controller → IMU | SPI / I2C | Downlink | High |
| Real-time controller → RTK-GNSS | UART (NMEA/UBX) | Downlink | High |
| Real-time controller → Echosounder | RS232/RS485 | Downlink | Medium |
| Safety MCU → Motor-enable relay | Direct wiring | Downlink | Safety-critical (physical cut) |

---

## 5. Build and validation requirements

| Requirement | Baseline value | Notes |
|---|---|---|
| Host build | C11, `-Wall -Wextra -Werror -pedantic` | 0 failures |
| UBSan | Enabled | Undefined behavior sanitizer |
| WCET analysis | Required | Worst-Case Execution Time on target hardware |
| MC/DC coverage | 100% (IEC 61508 target) | Modified Condition/Decision Coverage |
| Target build | BLOCKED_NOT_EXECUTED | No physical hardware yet |

---

## 6. Out of scope (firmware)

- No certified RTOS selected (host-reference; Zephyr/FreeRTOS/SAFERTOS options).
- No secure boot or validated cryptography (`crypto_validation=false` stand-in).
- No HIL deployment.
- No physical hardware interface testing.

---

**Honesty boundary:** Firmware is host-reference only. No physical MCU deployed; target build blocked.