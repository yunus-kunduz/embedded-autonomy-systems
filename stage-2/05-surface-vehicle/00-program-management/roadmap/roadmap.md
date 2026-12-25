# Roadmap — Project 05 (USV), P0–P12

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Status:** Baselined (P0)  
**Date:** 2026-12-23  
**Applies to:** All phases P0–P12  
**Honesty boundary:** All dates and durations are host-reference planning estimates. No physical execution has occurred.

---

## 1. Phase overview (V-model P0–P12)

```
P0 Program setup & risk                      P12 External validation readiness
P1 CONOPS & requirements                     P11 Assurance hardening
P2 System & standards architecture           P10 Safety case, FMEA/FTA, STRIDE
P3 Mechanical & hydrodynamics                 P09 Verification & validation (MIL/SIL)
P4 Power & energy                            P08 Mission & swarm
P5 Embedded control                          P07 Guidance & control
P6 Navigation & fusion                       P06 Navigation & fusion
                                                      P05 Embedded control
P0 (center: requirements freeze)             P04 Power & energy
                                             P03 Mechanical & hydrodynamics
                                             P02 Architecture
                                             P01 Requirements
                                             P00 Program management
```

---

## 2. Phase objectives and exit criteria

| Phase | Objective | Exit criteria | Target |
|---|---|---|---|
| **P0** | Programme setup, toolchain probe, roadmap, risk register, ADR-0001/0002 | Charter and ADRs accepted; risk register baselined; toolchain probe passes | 2026-12-23 |
| **P1** | CONOPS, SYS/SWR/SAF requirements, acceptance criteria, traceability | Requirements baselined; traceability complete; COLREGs captured | 2027-01-31 |
| **P2** | System/hull/power/avionics/software architecture, ICD, state machines, standards baseline | Architecture reviewed; ICD frozen as host-reference; standards baseline published | 2027-02-28 |
| **P3** | Mechanical/hydrodynamics: hull, stability, drag, thruster sizing, appendages | Closed-form analysis complete; catamaran vs monohull trade decided | 2027-03-31 |
| **P4** | Power & energy: load profile, battery, BMS, cables, emergency energy | 48 V DC bus design; BMS spec; energy budget closed; RTH logic defined | 2027-04-30 |
| **P5** | Embedded control: real-time firmware and electronics design intent | RTOS ported; ESKF on STM32H7; safety MCU watchdog/fail-safe defined | 2027-05-31 |
| **P6** | Navigation & fusion: ESKF, GNSS/RTK, DVL-analog, dropout, dead reckoning | Seeded simulation meets ±0.5 m target; dropout graceful degradation | 2027-06-30 |
| **P7** | Guidance & control: speed/heading autopilot, thruster allocation, COLREGs encounter | Control checks pass; failure controllable; COLREGs scenario in simulation | 2027-07-31 |
| **P8** | Mission & swarm: mission state machine, swarm-core adapter, operator station | All 5 missions in simulator; swarm adapter passes tests; payload approval works | 2027-08-31 |
| **P9** | Verification & validation: MIL/SIL scenarios, test cards | MIL/SIL wrappers pass; requirement coverage 100%; physical cards NOT_EXECUTED | 2027-09-30 |
| **P10** | FMEA/FTA, STRIDE, safety case, compliance roadmap | FMEA/FTA/STRIDE complete; safety case outline reviewed; release NOT_AUTHORIZED | 2027-10-31 |
| **P11** | Assurance hardening: SBOM, update verifier, boundary audit | Audit complete; SBOM versioned; verifier runs with crypto_validation=false | 2027-11-30 |
| **P12** | External validation readiness: PRR input, campaigns, toolchain, security, regulatory | Readiness documented; gates BLOCKED_EXTERNAL; PRR NOT_READY | 2027-12-31 |

---

## 3. Faz 1 öncelikleri (0–6 ay)

| Öncelik | İşlem | Neden | Kaynak |
|---|---|---|---|
| 1 | Batarya paketi: UN 38.3 + IEC 62619 test | Zorunlu nakliye ve endüstriyel güvenlik | P4, Standartlar raporu |
| 2 | Elektronik kutu: IEC 60945 EMC + IP56+ test | Deniz ortamı koruması, dış lab gerekli | P3/P4, Standartlar raporu |
| 3 | COLREGs simülasyonu (P7/P9) | Zorunlu deniz aracı referansı | P7, Maritime Autonomy raporu |
| 4 | Türk Limanlar Yönetmeliği izni başvurusu | Liman içi operasyon için zorunlu | P0, Standartlar raporu |
| 5 | Sınıf topluluğu (ABS/DNV/RINA) ile I3P görüşmesi | Endüstriyel sınıflandırma yolu | P2/P10, Standartlar raporu |

---

## 4. Milestones

| Milestone | Phase | Description | Target date |
|---|---|---|---|
| MS-01 | P0 | Charter, ADRs, risk register, roadmap approved | 2026-12-23 |
| MS-02 | P1 | CONOPS and SYS/SWR/SAF requirements baselined | 2027-01-31 |
| MS-03 | P2 | Architecture and ICD frozen as host-reference | 2027-02-28 |
| MS-04 | P3 | Hydrostatics/stability closed-form complete | 2027-03-31 |
| MS-05 | P4 | Battery UN 38.3 + IEC 62619 test initiated | 2027-04-15 |
| MS-06 | P5 | RTOS ported; ESKF on STM32H7 | 2027-05-31 |
| MS-07 | P7 | COLREGs encounter simulation validated | 2027-07-31 |
| MS-08 | P8 | All 5 missions in simulator; swarm adapter complete | 2027-08-31 |
| MS-09 | P10 | FMEA/FTA/STRIDE complete; safety case outline | 2027-10-31 |
| MS-10 | P12 | External validation readiness; PRR input | 2027-12-31 |

---

## 5. Dependencies

- **P0 → P1:** Charter and ADRs must be accepted before requirements writing.
- **P1 → P2:** Requirements baseline needed for architecture.
- **P2 → P3–P7:** Architecture and ICD needed for subsystem design.
- **P4 → P5:** Power bus and battery spec needed for embedded control.
- **P5 → P6–P7:** Real-time controller and safety MCU needed for navigation and control.
- **P6–P7 → P8:** Navigation and control needed for mission execution.
- **P8 → P9–P10:** Mission/swarm needed for verification and safety case.
- **P10 → P11–P12:** Safety case needed for assurance hardening and external readiness.
- **External:** Hull build, sea trial, class certification, EMC/battery tests, radio licensing, harbor permit — all external, scheduled in P12.

---

## 6. Honesty boundary

All dates, durations, and technical values are preliminary host-reference planning estimates. No physical hull, hardware, sea trial, EMC test, battery-abuse test, class certification, or operational-release exists. The roadmap is a planning reference only and does not authorize release, deployment, or operational use.