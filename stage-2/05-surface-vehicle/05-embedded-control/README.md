# P5 — Embedded Control

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P5 — Embedded Control  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Real-time firmware and electronics design intent  
**Honesty boundary:** Host-reference planning only. No firmware deployed to physical hardware.

---

## 1. Purpose

Embedded control architecture for Project 05 USV. Defines the three-level embedded architecture (mission computer / real-time controller / safety MCU), RTOS selection, ESKF sensor fusion, watchdog/fail-safe design, and motor-enable safety interlock consistent with IEC 61508 safety principles.

---

## 2. Three-level embedded architecture

| Level | Responsibility | Example hardware | Example software/OS | Authority |
|---|---|---|---|---|
| **Mission computer** (high-level) | Perception, mission planning, operator interface, edge AI, shore comms | NVIDIA Jetson Orin Nano 8GB (or Raspberry Pi 5 prototip) | Embedded Linux (Yocto/Buildroot), Python/C++ | Advisory only; no direct thruster/payload-release authority |
| **Real-time controller** (low-level) | Speed/heading control loops, thruster allocation, IMU read, servo | STM32H743 (Cortex-M7, 480 MHz, FPU) | FreeRTOS / Zephyr / bare-metal | Executes commands; subject to safety MCU gate |
| **Safety MCU** (independent) | Leak detection, grounding, over-depth, emergency ascent, motor-enable | STM32L476 (low power) or TI TMS570LC43x (safety) | Bare-metal or SAFERTOS | Independent watchdog; physically cuts motor-enable relay |

---

## 3. Sub-modules

| Sub-module | Description |
|---|---|
| `firmware/` | Real-time firmware (STM32H7, STM32L4/TMS570) |
| `firmware/scripts/` | Host check scripts (host build validation) |
| `electronics/` | Electronics design intent (PCB, connectors, power) |
| `rtos/` | RTOS port and configuration (Zephyr/FreeRTOS/SAFERTOS) |
| `safety-mcu/` | Safety MCU design (watchdog, fail-safe, motor-enable) |
| `tests/` | Host-reference tests (UBSan, MC/DC) |

---

## 4. Key standards and references

| Standard | Applicability | Phase |
|---|---|---|
| IEC 61508 | Reference (SIL 2 target) | P2, P5, P7, P10 |
| ISO 12100 | Reference (machinery risk) | P1, P3, P10 |
| ISO 13849-1 | Reference (PL d/e) | P2, P5, P10 |
| IEC 60812 / IEC 61025 | Reference (FMEA/FTA) | P10 |
| IEC 62443 | Advisory (cybersecurity) | P8, P10, P11 |

---

## 5. Out of scope (P5)

- No certified RTOS selected (host-reference; Zephyr/FreeRTOS/SAFERTOS options).
- No secure boot or validated cryptography (`crypto_validation=false` stand-in).
- No HIL deployment.
- No physical hardware interface testing.

---

**Honesty boundary:** P5 outputs are host-reference firmware and documentation only. No physical MCU, no HIL, no real-thruster control.