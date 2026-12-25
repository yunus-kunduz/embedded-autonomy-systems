# P10 — FMEA / FTA

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P10 — Safety & Security  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** FMEA table (12 failure modes), FTA report (2 trees, 15 basic events, 17 minimal cut sets)  
**Honesty boundary:** Host-reference assurance only. No physical safety evidence.

---

## 1. Purpose

FMEA (Failure Mode and Effects Analysis) and FTA (Fault Tree Analysis) for Project 05 USV. Defines USV-specific failure modes, safety reactions, top events, basic events, and minimal cut sets consistent with IEC 61508 / ISO 12100 safety principles.

---

## 2. FMEA table — USV-specific failure modes

| # | Failure mode / top event | USV-specific effect | Safety reaction (fail-closed) | Phase |
|---|---|---|---|---|
| F1 | Hull flooding / leak in a compartment | Loss of buoyancy, capsizing risk, electronics short | Thrusters to safe state, payload locked, return-home / hold, independent safety MCU | P5, P9, P10 |
| F2 | Capsizing / loss of intact stability | Broaching in beam seas, deck immersion | Draft/sea-state limits, return to harbor, stability monitoring | P3, P9, P10 |
| F3 | Collision (COLREGs encounter) | Contact with vessel, buoy, structure | Give-way action, CPA/TCPA, speed reduction, return-home | P7, P9, P10 |
| F4 | Thruster failure (one or both) | Loss of steering/propulsion, drift | Fail-safe thrust, reduced-speed maneuver, return-home, hold | P5, P7, P9, P10 |
| F5 | Comms / radio link loss | Loss of task updates and crew approval | Own lost-link plan (HOLD or RETURN_HOME to surface rally point), beacon, hold | P8, P9, P10 |
| F6 | Grounding / draft exceedance | Hull damage, environmental spill risk | Draft limit enforcement, avoidance, stop-and-assess, return-home | P3, P5, P9, P10 |
| F7 | Battery depletion / low battery | Loss of propulsion and control | Low-battery warning → return-home; reserve → thrusters safe, drift/beacon | P4, P9, P10 |
| F8 | GNSS/RTK loss or spoofing | Navigation error, boundary violation | Dead-reckoning bounded, outlier rejection, link-or-local fallback, hold | P6, P9, P10 |
| F9 | Payload release failure / unintended release | Uncontrolled marker/sonde in water | Single fail-closed gate, physical arm + interlocks + crew approval, latch-out | P5, P8, P9, P10 |
| F10 | Sensor failure (echosounder, sonde, camera) | Mission data invalid | Degrade mission, flag data invalid, continue safe transit or return-home | P6, P9 |

---

## 3. FTA report

| Attribute | Baseline value |
|---|---|
| Top events | 2 (loss of vessel, collision, grounding, uncontrolled payload release) |
| Basic events | 15 |
| Minimal cut sets | 17 |
| Order-1 cut sets for payload release | 0 (no single point of failure for release) |
| Fault trees | 2 |

### Top events

| TE ID | Top event | Description |
|---|---|---|
| TE-01 | Loss of vessel | Hull loss, capsizing, sinking |
| TE-02 | Collision | Contact with vessel, buoy, structure |
| TE-03 | Grounding | Hull damage, environmental spill risk |
| TE-04 | Uncontrolled payload release | Uncontrolled marker/sonde in water |

### Minimal cut sets (summary)

| Cut set ID | Basic events | Order | Top event |
|---|---|---|---|
| MCS-01 | Hull breach + pump failure | 2 | TE-01 |
| MCS-02 | Stability loss + beam seas | 2 | TE-01 |
| MCS-03 | Thruster failure + comms loss | 2 | TE-01 |
| MCS-04 | Grounding + draft exceedance | 2 | TE-03 |
| MCS-05 | GNSS spoofing + dead-reckoning drift | 2 | TE-02 |
| MCS-06 | Payload gate failure + crew approval bypass | 2 | TE-04 |
| ... | ... | ... | ... |
| MCS-17 | Battery depletion + RTH failure | 2 | TE-01 |

**Note:** No order-1 cut sets for payload release (TE-04). Single fail-closed gate prevents single-point release failure.

---

## 4. Safety integrity targets (planning only)

| Function | SIL target | PFDavg range | RRF range | Basis |
|---|---|---|---|---|
| Collision avoidance / propulsion | SIL 2 | 10⁻³ – 10⁻² | >100 – ≤1000 | IEC 61508, LOPA |
| Emergency stop / motor-enable | SIL 2 / PL d-e | 10⁻³ – 10⁻² | >100 – ≤1000 | IEC 61508 / ISO 13849-1 |
| Payload gate release | SIL 2 | 10⁻³ – 10⁻² | >100 – ≤1000 | Single fail-closed gate |
| Lost-link fail-safe | SIL 2 | 10⁻³ – 10⁻² | >100 – ≤1000 | Autonomous HOLD/RTH |

**Note:** SIL levels are planning targets only. No SIL claimed until conformity assessment (P10/P12).

---

## 5. Out of scope (FMEA/FTA)

- No SIL certification claimed.
- No physical safety testing.
- No class certification.

---

**Honesty boundary:** FMEA/FTA are host-reference only. No SIL certification or physical evidence exists.