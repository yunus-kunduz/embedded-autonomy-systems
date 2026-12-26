# P4 — Emergency Power

**Project:** 01 — Autonomous Aircraft (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P4 — Power & Energy  
**Status:** Draft (host-reference only)  
**Date:** 26 December 2026  
**Applies to:** Emergency battery, supercapacitor, fail-safe power cut  
**Honesty boundary:** Host-reference planning only. No physical emergency power system built.

---

## 1. Purpose

Emergency power design for Project 01 USV. Defines auxiliary/emergency battery, supercapacitor bank, fail-safe power cut, and thrusters-to-safe-state behavior.

---

## 2. Emergency power architecture

| Component | Function | Baseline value |
|---|---|---|
| Main pack | All loads | 48V 50Ah LFP (2.4 kWh) |
| Emergency battery | Critical loads (BMS, computer, comms, navigation lights) | Small separate pack (12V/24V/48V, 5–20Ah LiFePO4) |
| Supercapacitor | Short-duration bridge (seconds–minutes) for graceful shutdown | 5–20F bank (24V/48V series) |
| Fail-safe power cut | EPO or BMS command | All thrusters off; safe state |

---

## 3. Thrusters-to-safe-state

| Action | Description |
|---|---|
| Thruster stop | Thruster output = 0 on emergency |
| Azimuth safe angle | Azimuth to safe position (ahead or symmetrical) if mechanical lock exists |
| Loiter/RTH | Navigate to loiter or return-home mode (if SOC sufficient) |
| No drift allowance | Prevent drifting against current without position hold |

---

## 4. Independent fail-safe module

| Attribute | Baseline value | Notes |
|---|---|---|
| Type | ESP32/STM32-based independent module | Independent from BMS and main controller |
| Heartbeat | MAVLink heartbeat | Link loss detection |
| Battery monitoring | Voltage measurement | ±99.8% accuracy |
| RTH/Loiter trigger | Automatic on link loss or low battery | |
| Detection time | Link loss: 6–15s; Low battery: 2.5–3.0s | |

---

## 5. Out of scope

- No physical emergency power system built; target build blocked.
- No supercapacitor bank testing performed.
- No fail-safe module hardware validation.

---

**Honesty boundary:** Emergency power design is host-reference only. No physical system exists; external testing required for fail-safe validation.

---

**Sonraki adım:** Proje 01 tamamlandı. Sonra Proje 02 (biomimetic-marker-robot) veya Proje 03 (crewed-swarm-aircraft) veya Proje 04 (autonomous-underwater-vehicle) ile devam edilebilir.