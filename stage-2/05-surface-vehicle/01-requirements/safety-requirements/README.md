# P1 — Safety Requirements (SAF)

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P1 — CONOPS & Requirements  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Safety-critical functions (leak, grounding, collision, thrust, power, payload)  
**Honesty boundary:** Host-reference planning only. No SIL/PL claimed; no certification evidence.

---

## 1. Purpose

Safety requirements derived from CONOPS and the FMEA/FTA scope in P10. These requirements define the fail-closed safety boundary for the USV. SIL determination and compliance evidence are deferred to P10/P12 (external assessment).

---

## 2. Safety requirements

| ID | Requirement | Source | SIL target | Verification |
|---|---|---|---|---|
| SAF-01 | On hull flooding/leak detection, thrusters shall go to safe state, payload locked, return-home/hold | FMEA F1 | SIL 2 | Safety MCU test (P5/P9/P10) |
| SAF-02 | On capsizing/loss of intact stability risk, USV shall return to harbor; draft/sea-state limits enforced | FMEA F2 | SIL 2 | Stability analysis (P3/P9) |
| SAF-03 | On collision risk (COLREGs encounter), USV shall execute give-way action; CPA/TCPA computed; speed reduced | FMEA F3 | SIL 2 | COLREGs scenario (P7/P9) |
| SAF-04 | On single-thruster failure, USV shall maintain limited control at reduced speed; return-home | FMEA F4 | SIL 2 | Failure test (P7/P9) |
| SAF-05 | On comms/radio link loss, USV shall execute own lost-link plan (HOLD or RETURN_HOME); beacon | FMEA F5 | SIL 2 | Lost-link test (P8/P9) |
| SAF-06 | On grounding/draft exceedance risk, USV shall stop-and-assess; return-home | FMEA F6 | SIL 2 | Draft limit test (P3/P5/P9) |
| SAF-07 | On battery depletion below reserve threshold, USV shall return-home; at critical reserve, thrusters safe, drift/beacon | FMEA F7 | SIL 2 | Energy test (P4/P9) |
| SAF-08 | On GNSS/RTK loss or spoofing, USV shall bound dead-reckoning; reject outliers; hold on loss | FMEA F8 | SIL 2 | Navigation test (P6/P9) |
| SAF-09 | On payload release failure or unintended release, single fail-closed gate shall prevent uncontrolled drop; latch-out | FMEA F9 | SIL 2 | Payload gate test (P5/P8/P9) |
| SAF-10 | On sensor failure (echosounder, sonde, camera), USV shall degrade mission; flag data invalid; continue safe transit or return-home | FMEA F10 | SIL 2 | Sensor test (P6/P9) |

---

## 3. Safety integrity targets (planning only)

| Function | SIL target | PFDavg range | RRF range | Basis |
|---|---|---|---|---|
| Collision avoidance / propulsion | SIL 2 | 10⁻³ – 10⁻² | >100 – ≤1000 | IEC 61508, LOPA |
| Emergency stop / motor-enable | SIL 2 / PL d-e | 10⁻³ – 10⁻² | >100 – ≤1000 | IEC 61508 / ISO 13849-1 |
| Payload gate release | SIL 2 | 10⁻³ – 10⁻² | >100 – ≤1000 | Single fail-closed gate |
| Lost-link fail-safe | SIL 2 | 10⁻³ – 10⁻² | >100 – ≤1000 | Autonomous HOLD/RTH |

**Note:** SIL levels are planning targets only. No SIL claimed until conformity assessment (P10/P12).

---

## 4. Fail-safe definitions

| Safe state | Definition |
|---|---|
| Thrusters-to-safe-state | Thruster output = 0; azimuth to safe angle (ahead or symmetrical) |
| Payload locked | Single fail-closed gate closed; used cell latched out |
| Return-home | Navigate to surface rally point; beacon; hold |
| Hold | Station-keep at current surface position; beacon |
| Drift/beacon | On critical battery: thrusters safe; drift; beacon only |

---

## 5. Out of scope (safety)

- No SIL 3/4 functions claimed.
- No weapon/effector release safety functions.
- No class certification or seaworthiness claim.
- No physical pressure/hull strength evidence.

---

**Honesty boundary:** All safety requirements are host-reference planning. No SIL certification, no class approval, no operational-release claim is made.