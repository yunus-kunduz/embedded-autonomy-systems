# P5 — RTOS

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P5 — Embedded Control  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** RTOS port and configuration (Zephyr/FreeRTOS/SAFERTOS)  
**Honesty boundary:** Host-reference planning only.

---

## 1. Purpose

RTOS selection and configuration for Project 05 USV embedded control. Defines RTOS options per subsystem level, porting requirements, and certification considerations per IEC 61508.

---

## 2. RTOS options per level

| Level | RTOS options (prototype) | RTOS options (serial) | Notes |
|---|---|---|---|
| Safety MCU | SAFERTOS / VxWorks Cert | SAFERTOS / VxWorks Cert | IEC 61508 SIL 2/SIL3 evidence |
| Real-time controller | Zephyr LTS | FreeRTOS / Zephyr | Zephyr devicetree/Kconfig for prototyping |
| Mission computer | PREEMPT_RT Linux (Yocto) | PREEMPT_RT Linux (Yocto) | Embedded Linux for perception/AI |

---

## 3. RTOS configuration requirements

| Requirement | Baseline value | Notes |
|---|---|---|
| Determinism | Hard real-time for 100 Hz control loop | Low jitter |
| Memory protection | MPU port (user mode) | Task isolation |
| Tickless idle | Disabled | Determinism for control loops |
| WCET analysis | Required | Worst-Case Execution Time on target |
| MC/DC coverage | 100% target | IEC 61508 (DO-178C Level A inspired) |

---

## 4. RTOS alternatives comparison

| RTOS | License | Safety certification | Marine suitability |
|---|---|---|---|
| FreeRTOS | MIT | SAFERTOS (commercial) | Low cost, widespread |
| Zephyr | Apache-2.0 | IEC 61508 SIL 3 in progress | Good driver model, active community |
| VxWorks Cert | Commercial | DO-178C, IEC 61508, ISO 26262 | Strongest safety evidence, commercial cost |
| RTEMS | BSD-2/GPL | Space/heritage heritage | Limited marine BSP/ecosystem |

---

## 5. Out of scope (RTOS)

- No certified RTOS selected (host-reference).
- No WCET analysis performed yet.
- No MC/DC coverage measured yet.

---

**Honesty boundary:** RTOS configuration is host-reference planning. No porting or certification performed.