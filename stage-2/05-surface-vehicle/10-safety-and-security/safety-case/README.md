# P10 — Safety Case

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P10 — Safety & Security  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Safety case outline, SIL targets, PFDavg/PFH  
**Honesty boundary:** Host-reference assurance only. No certification, no safety evidence.

---

## 1. Purpose

Safety case outline for Project 05 USV. Defines the safety argument structure from hazard log through safety requirements, FMEA, FTA, safety integrity allocation, verification, and release checklist. Consistent with IEC 61508 safety lifecycle and Projects 01–04.

---

## 2. Safety case argument structure

```
Hazard Log
    ↓
Safety Requirements (SAF-01..SAF-10)
    ↓
FMEA (12 failure modes)
    ↓
FTA (2 trees, 15 basic events, 17 minimal cut sets)
    ↓
Safety Integrity Allocation (SIL 2 targets)
    ↓
Independent Safety Path (Safety MCU)
    ↓
Verification (P9 MIL/SIL scenarios, test cards)
    ↓
Safety Case Argument
    ↓
Release Checklist (P10/P12)
    ↓
Release: NOT_AUTHORIZED (pending external evidence)
```

---

## 3. Hazard log (top hazards)

| Hazard ID | Hazard | Potential consequence | SIL target |
|---|---|---|---|
| HZ-01 | Hull flooding / leak | Loss of buoyancy, capsizing | SIL 2 |
| HZ-02 | Capsizing / stability loss | Broaching, deck immersion | SIL 2 |
| HZ-03 | Collision | Contact with vessel, buoy, structure | SIL 2 |
| HZ-04 | Thruster failure | Loss of steering/propulsion, drift | SIL 2 |
| HZ-05 | Comms loss | Loss of task updates, crew approval | SIL 2 |
| HZ-06 | Grounding / draft exceedance | Hull damage, environmental spill | SIL 2 |
| HZ-07 | Battery depletion | Loss of propulsion and control | SIL 2 |
| HZ-08 | GNSS/RTK loss/spoofing | Navigation error, boundary violation | SIL 2 |
| HZ-09 | Payload release failure | Uncontrolled marker/sonde in water | SIL 2 |
| HZ-10 | Sensor failure | Mission data invalid | SIL 2 |

---

## 4. Safety requirements traceability

| SAF ID | Hazard | Safety function | SIL target | Verification phase |
|---|---|---|---|---|
| SAF-01 | HZ-01 | Thrusters safe, payload locked, return-home | SIL 2 | P5/P9/P10 |
| SAF-02 | HZ-02 | Return to harbor; draft/sea-state limits | SIL 2 | P3/P9 |
| SAF-03 | HZ-03 | Give-way action; CPA/TCPA; speed reduction | SIL 2 | P7/P9 |
| SAF-04 | HZ-04 | Fail-safe thrust; reduced-speed maneuver | SIL 2 | P7/P9 |
| SAF-05 | HZ-05 | Own lost-link plan; HOLD / RETURN_HOME | SIL 2 | P8/P9 |
| SAF-06 | HZ-06 | Draft limit enforcement; stop-and-assess | SIL 2 | P3/P5/P9 |
| SAF-07 | HZ-07 | Low-battery warning → return-home; reserve → safe | SIL 2 | P4/P9 |
| SAF-08 | HZ-08 | Dead-reckoning bounded; outlier rejection; hold | SIL 2 | P6/P9 |
| SAF-09 | HZ-09 | Single fail-closed gate; latch-out | SIL 2 | P5/P8/P9 |
| SAF-10 | HZ-10 | Degrade mission; flag data invalid | SIL 2 | P6/P9 |

---

## 5. Independent safety path

| Component | Responsibility | Independence |
|---|---|---|
| Safety MCU | Leak, grounding, over-depth, motor-enable | Independent from mission computer |
| Watchdog | Heartbeat monitoring; motor-enable cutoff | Independent watchdog timer |
| Motor-enable relay | Physical power cut | Normally-energized + NO contact |
| Fail-safe state | Thrusters to safe state; payload locked | Hardware-enforced |

---

## 6. Verification evidence (host-reference)

| Evidence | Source | Status |
|---|---|---|
| FMEA table | Section 2 of this document | Complete (host-reference) |
| FTA report | Section 3 of this document | Complete (host-reference) |
| MIL/SIL scenarios | P9 (500 Monte Carlo trials) | Complete (host-simulation) |
| Test cards | P9 (9 host + 9 physical NOT_EXECUTED) | Partial (host only) |
| Boundary checks | P9 (10/10 PASS) | Complete (host-reference) |

---

## 7. Out of scope (safety case)

- No SIL certification claimed.
- No class certification.
- No seaworthiness claim.
- No physical safety evidence.

---

**Honesty boundary:** Safety case is host-reference only. No certification, class, seaworthiness, or operational-release claim is made. Release remains NOT_AUTHORIZED pending external evidence.