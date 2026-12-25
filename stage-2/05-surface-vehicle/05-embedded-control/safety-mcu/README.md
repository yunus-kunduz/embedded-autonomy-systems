# P5 — Safety MCU

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P5 — Embedded Control  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Safety MCU design (watchdog, fail-safe, motor-enable)  
**Honesty boundary:** Host-reference planning only. No physical Safety MCU built.

---

## 1. Purpose

Safety MCU design for Project 05 USV. Defines independent safety MCU responsibilities, watchdog chain, fail-safe states, and motor-enable safety interlock per IEC 61508 safety principles.

---

## 2. Safety MCU responsibilities

| Responsibility | Description | Safety-critical |
|---|---|---|
| Leak detection | Hull flooding/leak sensor monitoring | Yes |
| Grounding detection | Draft/grounding limit enforcement | Yes |
| Over-depth protection | Maximum depth limit enforcement | Yes |
| Emergency ascent | Safe ascent on critical fault (if safe) | Yes |
| Motor-enable relay | Physically cuts thruster power | Yes (physical cut) |
| Independent watchdog | Monitors mission computer heartbeat | Yes |

---

## 3. Watchdog chain

```
Mission computer heartbeat ─────────────► Safety MCU watchdog
                                          │
                                          ├─ Heartbeat OK → Motor-enable ON
                                          │
                                          └─ Heartbeat lost → Motor-enable OFF
                                                      │
                                                      ▼
                                              Thrusters to safe state (thrust = 0)
```

- Mission computer sends heartbeat to safety MCU.
- Safety MCU refreshes watchdog on heartbeat.
- On watchdog timeout, safety MCU physically cuts motor-enable relay (normally-energized signal + normally-open contact).

---

## 4. Fail-safe states

| State | Definition |
|---|---|
| Thrusters-to-safe-state | Thrust = 0; azimuth to centre (ahead or symmetrical) |
| Payload locked | Single fail-closed gate closed; used cell latched out |
| Return-home | Navigate to surface rally point; beacon; hold |
| Hold | Station-keep at current surface position; beacon |
| Drift/beacon | Critical battery: thrusters safe; drift; beacon only |

---

## 5. Motor-enable safety interlock

| Attribute | Baseline value | Notes |
|---|---|---|
| Control | Safety MCU only | Physically cuts motor-enable relay |
| Signal type | Normally-energized + Normally-open contact | Power loss = automatic cut |
| Software-only | Not sufficient | Physical relay required |
| Watchdog dependency | Heartbeat from mission computer | Timeout → cut |

---

## 6. SIL targets (planning only)

| Function | SIL target | PFDavg range | RRF range |
|---|---|---|---|
| Motor-enable / emergency stop | SIL 2 / PL d-e | 10⁻³ – 10⁻² | >100 – ≤1000 |
| Leak / grounding / over-depth | SIL 2 | 10⁻³ – 10⁻² | >100 – ≤1000 |

**Note:** SIL levels are planning targets only. No SIL claimed until conformity assessment.

---

**Honesty boundary:** Safety MCU design is host-reference only. No physical Safety MCU built; no SIL certification.