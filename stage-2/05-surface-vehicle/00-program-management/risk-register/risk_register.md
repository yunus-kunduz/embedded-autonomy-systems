# Risk Register — Project 05 (USV)

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Status:** Baselined (P0)  
**Date:** 2026-12-23  
**Applies to:** All phases P0–P12  
**Honesty boundary:** All entries are host-reference planning risks. No physical evidence exists.

---

## 1. Risk matrix

| ID | Phase | Risk | Category | Likelihood | Impact | Rating | Owner | Mitigation | Status |
|---|---|---|---|---|---|---|---|---|---|
| RISK-01 | P0–P12 | No physical hull; target build blocked | Technical | High | High | **HIGH** | Project lead | Plan external hull build; seek funding; keep host-reference baseline | Open |
| RISK-02 | P3–P9 | No sea/pool/basin trial; stability and seakeeping unproven | Technical | High | High | **HIGH** | Mechanical lead | Schedule basin/sea trial in P12; closed-form hydrostatics in P3 | Open |
| RISK-03 | P0–P12 | No class / flag-state certification (MASS Code advisory only) | Regulatory | High | High | **HIGH** | Compliance lead | Engage ABS/DNV/RINA for I3P classification; Turkish Limanlar Yönetmeliği permit | Open |
| RISK-04 | P4–P9 | No EMC / battery-abuse qualification (external lab required) | Technical | Medium | High | **HIGH** | Power lead | IEC 60945 / IEC 60533 EMC test; UN 38.3 + IEC 62619 battery test | Open |
| RISK-05 | P0–P8 | Radio-link licensing and harbor-authority permits unresolved | Regulatory | Medium | High | **HIGH** | Operations lead | Apply for Liman Başkanlığı permit; ITU-R radio licensing | Open |
| RISK-06 | P5–P11 | No validated cryptography / secure boot (`crypto_validation=false`) | Security | Medium | Medium | **MEDIUM** | Security lead | IEC 62443 SL-2 target; mTLS + X.509; OTA with Mender | Open |
| RISK-07 | P5–P7 | Single-thruster failure degrades controllability (underactuated) | Technical | Medium | Medium | **MEDIUM** | Control lead | Fail-safe thrust; reduced-speed maneuver; RETURN_HOME | Open |
| RISK-08 | P6–P9 | GNSS/RTK loss or spoofing causes boundary violation | Technical | Medium | Medium | **MEDIUM** | Navigation lead | Dead-reckoning bound; outlier rejection; hold on loss | Open |
| RISK-09 | P4–P9 | Battery depletion below reserve threshold | Technical | Medium | Medium | **MEDIUM** | Power lead | RTH at SOC 30%; hard abort at SOC 20%; 40 V BMS cut-off | Open |
| RISK-10 | P8–P10 | Comms/radio link loss triggers lost-link plan | Technical | Medium | Medium | **MEDIUM** | Swarm lead | HOLD or RETURN_HOME to surface rally point; beacon | Open |
| RISK-11 | P1–P12 | COLREGs compliance not validated in real sea state | Regulatory | Medium | High | **HIGH** | Control lead | COLREGs encounter simulation (P7/P9); sea trial in P12 | Open |
| RISK-12 | P0–P12 | Standards listed are applicability references, not compliance claims | Compliance | High | Medium | **MEDIUM** | Compliance lead | Conformity assessment commissioned after P10 | Open |

---

## 2. Top 5 open risks (priority order)

| Rank | ID | Risk | Phase | Required action |
|---|---|---|---|---|
| 1 | RISK-01 | No physical hull; target build blocked | All | External hull build + funding |
| 2 | RISK-03 | No class / flag-state certification | P0–P12 | ABS/DNV/RINA I3P engagement |
| 3 | RISK-02 | No sea/pool/basin trial | P3–P9 | Basin/sea trial in P12 |
| 4 | RISK-04 | No EMC / battery-abuse qualification | P4–P9 | External lab testing |
| 5 | RISK-05 | Radio-link licensing and harbor permits | P0–P8 | Liman Başkanlığı + ITU-R application |

---

## 3. Risk review cadence

- Reviewed at each phase gate (P0–P12).
- New risks added when entering a new phase.
- Risks closed only when external evidence exists (P12) or mitigation is verified.

---

**Honesty boundary:** This risk register is a host-reference planning document. No physical USV exists, no trial has been conducted, and no certification or operational-release claim is made.