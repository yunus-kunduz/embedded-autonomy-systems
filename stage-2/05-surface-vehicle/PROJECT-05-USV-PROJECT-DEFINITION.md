# Project 05 — Autonomous Surface Vehicle (USV): Industrial Project Definition

**Program:** Stage 2 — Embedded Autonomy Systems
**Project:** 05 — Autonomous Surface Vehicle (USV)
**Document class:** Project definition / research report (planning only)
**Status:** Draft for review — host-reference only; no physical evidence
**Version:** 1.0
**Date:** 2026-12-23
**Classification:** Civil / unarmed / industrial baseline — no certification, class, seaworthiness or operational-release claim

---

## Document control

| Field | Value |
| :--- | :--- |
| Program | Stage 2 — Embedded Autonomy Systems |
| Stage | 2 (swarm integration, civil, unarmed) |
| Project | 05 — Autonomous Surface Vehicle (USV) |
| Related projects | 01 autonomous aircraft, 02 biomimetic marker robot, 03 crewed swarm aircraft, 04 autonomous underwater vehicle |
| Shared contract | `stage-2/swarm-core/` (schema `stage2.swarm.v1`) |
| Model approach | Deterministic Python stdlib-only host simulation |
| Payload gate | Single fail-closed payload gate; crew authority preserved; swarm has no release authority |
| Physical evidence | None (no hull, no sea trial, no class certification, no EMC chamber) |
| Target build | Blocked (host-reference only) |

---

## 1. Introduction and program context

Project 05 extends the Stage 2 embedded autonomy program to the maritime surface domain. Projects 01–04 already establish a host-reference, phase-gated V-model (P0–P12) in which every project is civil, unarmed, deterministic, stdlib-only in simulation, and gated by a single fail-closed payload path under crew authority. Project 05 adds a surface member (`SURFACE_VEHICLE`) to that swarm over the existing `swarm-core` contract.

This document is a research and planning report only. It defines the platform concept, the standards and regulatory baseline, the P0–P12 phase-gated V-model, the safety and security scope, the simulator specification, the swarm-core integration, the directory structure, and the open limitations. It contains no code and makes no claim that any physical USV exists, has been trialled, or is certified.

**Honesty boundary (applies to the whole report):** All numbers below are preliminary host-reference planning values. No physical hull, no pool or sea trial, no class or flag-state certification, no EMC chamber test, and no battery-abuse test exist. Standards listed are applicability references until a conformity assessment is commissioned. Nothing here authorizes release, deployment, or operational use.

---

## 2. Platform concept

### 2.1 USV type and size class

| Attribute | Baseline value | Rationale |
| :--- | :--- | :--- |
| Hull form | Catamaran (twin semi-displacement hulls) | High initial stability, shallow draft, wide deck for sensor nodes and water-quality sondes, good station-keeping in harbor/inshore waters; monohull retained as a traded option in P2 |
| Size class | 2–5 m (small craft) | Matches the "small USV / ASV" class operated from harbor piers or small support craft; below SOLAS/cargo-ship thresholds so MASS Code is advisory, not mandatory |
| Baseline length overall | 3.5 m | Within class; deployable by two people or a small crane |
| Beam | 1.55 m | Stable deck, fits standard harbor berths and trailer |
| Height (above waterline) | ~1.1 m | Antenna/GNSS, AIS, VHF, camera mast; radar reflector |
| Design draft (hullborne) | 0.35 m | Shallow inshore/harbor operation, reduced grounding risk |
| Draft with appendages | ~0.55 m | Echosounder and transducer pod |
| Fully loaded displacement | ~150 kg | Includes 15 kg payload, battery, structure |
| Payload capacity | 15 kg (2 cells) | Water-quality sonde, bathymetry transducer, marker buoys, SAR marker/float |
| Operating area | Harbor, inshore, within ~3 nm of shore, water depth 2–30 m | Civil surveillance, survey, SAR support, perimeter marking |
| Sea state limit | Up to sea state 3 for autonomous operation; recovery in sea state 2 | Small-craft limit; higher states trigger return-to-base |

### 2.2 Propulsion and power

| Attribute | Baseline value | Notes |
| :--- | :--- | :--- |
| Propulsion | 2× electric azimuthing thrusters (vectorable, differential thrust) | Forward thrust + steering by differential vectoring; no rudder, no exposed propeller at stern reduces entanglement risk in harbor |
| Thruster power | 300 W continuous / 600 W peak each, 48 V DC | Electric, brushless, water-cooled or sealed |
| Bus voltage | 48 V nominal DC | Consistent with Projects 01/04 power class |
| House load | ~120 W (GNSS, computer, radio, sensors) | Continuous |
| Battery | LiFePO4 48 V 50 Ah ≈ 2.4 kWh, 20% reserve (≈1.92 kWh usable) | Civil, transportable; UN 38.3 / IEC 62133-2 qualification external |
| Cruise speed | 2.5 m/s (~4.9 knots) | Survey and patrol |
| Maximum speed | 4.0 m/s (~7.8 knots) | Transit and SAR response |
| Station-keeping / loiter | 0.5 m/s into 0.5 m/s current | Perimeter marking hold |
| Endurance | ≈6 h at cruise; ≈10 h loiter; ≈24 h ultra-low-power beacon | Host-reference energy budget; current reduces endurance |
| Steering | Differential thruster vectoring, ±30° azimuth | Redundant steering; single-thruster failure maintains limited control |

### 2.3 Missions (CONOPS)

1. **Harbor / inshore surveillance** — autonomous patrol of a defined perimeter, periodic `MEMBER_STATE` reporting, anomaly cueing to the crewed brain (Project 03); no targeting or engagement.
2. **Water-quality and sensor-node deployment** — carry and deploy multiparameter sondes (temperature, conductivity/salinity, pH, dissolved oxygen, turbidity) and fixed sensor nodes at surveyed coordinates through the single fail-closed payload gate.
3. **SAR support** — act as a surface marker and communications relay, drop SAR marker/float at a survivor position, loiter and beacon; never carries weapons or rescue effectors.
4. **Bathymetry mapping** — singlebeam echosounder survey of inshore/harbor bathymetry, georeferenced with RTK-GNSS, output to the swarm map task.
5. **Boundary / perimeter marking on water** — hold position on a legal or operational boundary line, deploy marker buoys, report drift and position; supports harbor authority and perimeter-control use cases.

All missions are civil and unarmed. The swarm message contract structurally excludes weapon/effector/targeting keys (see `swarm-core/src/swarm_core/messages.py` `EXCLUDED_BODY_KEYS`).

### 2.4 Swarm role

Project 05 joins the Stage 2 swarm as **`SURFACE_VEHICLE`**, a new member role alongside `CREWED_BRAIN` (P03), `UNCREWED_AIRCRAFT` (P01), `GROUND_ROBOT` (P02), `UNDERWATER_VEHICLE` (P04) and `RELAY_NODE`.

- Allocated task kinds: `INSPECT`, `MAP`, `RELAY`, `PAYLOAD_DROP`, `HANDOFF`, `RETURN_HOME`, `SCREEN`.
- It is never the brain and never has release authority.
- It validates every directive against its own geofence, energy, draft/grounding limit, payload state and task expiry; a bad directive is acknowledged as rejected, never executed.
- It runs its own lost-link plan (surface: `HOLD` or `RETURN_HOME` to a surface rally point, then beacon).
- Crew authority is preserved: the brain issues payload tasks only with `crew_approved=true`; the brain's decision is advisory to the USV's single local payload gate; the swarm has no release authority.

### 2.5 Baseline technical parameters summary

| Parameter | Baseline | Phase introduced | Phase validated (host-ref) |
| :--- | :--- | :--- | :--- |
| Hull form / size | Catamaran, 3.5 m LOA × 1.55 m beam | P2 | P3 (hydrostatics/stability closed-form) |
| Displacement / payload | ~150 kg / 15 kg (2 cells) | P2 | P3/P4 |
| Propulsion | 2× electric azimuthing thrusters, 48 V | P4/P7 | P7 (allocation) |
| Cruise / max speed | 2.5 / 4.0 m/s | P2 | P7 |
| Endurance | ≈6 h cruise / ≈10 h loiter | P4 | P4/P9 |
| Draft | 0.35 m hull / 0.55 m appendages | P3 | P3 |
| Power bus / battery | 48 V DC / LiFePO4 50 Ah (2.4 kWh) | P4 | P4 |
| Navigation accuracy | RTK-GNSS ±0.5 m (1σ); heading ±1–2° | P6 | P6 |
| Operating draft limit / grounding | 0.55 m max; avoid <1.0 m water | P3 | P9 |
| Communications | Radio (RF/LTE/Wi-Fi) to shore/relay; optional acoustic modem | P8 | P9 |

---

## 3. Standards and regulations

The table below lists every international / national maritime, robotics, functional-safety, machinery, electrical, EMC, environmental, positioning and classification-standard baseline relevant to an industrial small USV. Applicability is stated as **mandatory**, **advisory**, **reference**, or **considered / not applicable**, and the phase where it first enters the baseline is given (P0–P12). Consistent with Projects 01–04, listing a standard is an applicability reference only — zero compliance and zero certification claims are made until a conformity assessment is commissioned.

### 3.1 International maritime, navigation and collision avoidance

| # | Standard / instrument ID | Title | Scope | Applicability to USV | Phase |
| :--- | :--- | :--- | :--- | :--- | :--- |
| M1 | IMO Resolution MSC.595(111) | International Code of Safety for Maritime Autonomous Surface Ships (MASS Code) | Goal-based safety framework for remotely controlled / autonomous ships; adopted May 2026, in force 1 Jul 2026 as a non-mandatory code; applies to SOLAS cargo ships ≥500 GT on international voyages | **Advisory / reference** — USV is below 500 GT and not on an international SOLAS voyage, but MASS terminology (modes of operation, ROC, degrees of autonomy) informs the swarm autonomy baseline | P0 (framing), P10 (compliance), P12 (validation readiness) |
| M2 | IMO MSC.1/Circ.1524 | Interim guidelines for MASS trials | Interim guidance for trials of maritime autonomous surface ships | **Advisory** — reference for any future sea-trial planning | P12 |
| M3 | COLREGs 1972 | Convention on the International Regulations for Preventing Collisions at Sea | Collision avoidance, right-of-way, lights, shapes, sound signals for vessels at sea | **Mandatory in principle** for any surface vessel; USV must comply with COLREGs in simulator scenarios and any real operation; small-craft lighting/shape provisions apply | P1 (requirements), P7 (COLREGs encounter in G&C), P9 (scenarios) |
| M4 | SOLAS Chapter V | Safety of navigation | Navigation safety obligations (applies to ships; small craft often adopt by national transposition) | **Reference** — navigation-watch, bridge-alarm and avoidance principles adapted to USV | P1, P10 |
| M5 | ITU-R M.1371 | Automatic Identification System (AIS) | AIS position reporting for collision avoidance and traffic awareness | **Advisory** — AIS receiver (and optionally transmitter) for harbor traffic awareness | P6 (navigation), P8 (swarm link) |
| M6 | IALA Recommendations / Guidelines | Marine aids to navigation, buoyage and VTS | Buoyage systems, perimeter/channel marking, vessel traffic services | **Reference** — supports boundary/perimeter-marking mission and harbor authority liaison | P1, P3, P12 |

### 3.2 Marine digital interfaces and navigation equipment

| # | Standard ID | Title | Scope | Applicability to USV | Phase |
| :--- | :--- | :--- | :--- | :--- | :--- |
| N1 | IEC 61162-1 | Maritime navigation and radiocommunication equipment and systems — Digital interfaces — Part 1: Single talker and multiple listeners (NMEA 0183) | NMEA 0183 serial sentences for GPS, heading, depth, wind, etc. | **Advisory** — GNSS/echosounder interface if NMEA 0183 sensors are used | P6, P8 |
| N2 | IEC 61162-2 | … Part 2: Single talker and multiple listeners, high-speed transmission | High-speed (38.4 kbps) NMEA 0183 over balanced differential link | **Advisory** — optional high-rate nav interface | P6, P8 |
| N3 | IEC 61162 series (parts 3 / 400–460) | … digital interfaces (multi-talker, Ethernet, installation) | NMEA 2000 (CAN), Ethernet-based marine networks, installation practice | **Reference** — if a CAN/Ethernet sensor bus is selected | P4 (cabling/bus), P8 |
| N4 | NMEA 0183 / NMEA 2000 | National Marine Electronics Association serial / CAN standards | De-facto marine sensor data interfaces (aligned with IEC 61162) | **Advisory** — sensor interoperability with echosounder, sonde, compass | P6 |
| N5 | IEC 60945 | Maritime navigation and radiocommunication equipment and systems — General requirements — Methods of testing and required test results | Environmental, EMC, compass-safe-distance and performance testing for marine equipment | **Reference** — environmental/EMC test methods for external labs | P4, P9, P12 |
| N6 | IEC 62616 | Maritime navigation and radiocommunication equipment and systems — Bridge navigational watch alarm system (BNWAS) | Watch-keeping alarm to confirm an active watch | **Advisory** — autonomy watch / dead-man pattern adapted to uncrewed USV | P7, P10 |
| N7 | IEC 61993-1 | Marine echo-sounding equipment — Part 1: Echo sounders | Performance and testing of echo sounders | **Advisory** — bathymetry echosounder selection and calibration reference | P3 (sensor sizing), P9 |

### 3.3 Robotics, functional safety, machinery and risk

| # | Standard ID | Title | Scope | Applicability to USV | Phase |
| :--- | :--- | :--- | :--- | :--- | :--- |
| S1 | IEC 61508 | Functional safety of electrical/electronic/programmable electronic safety-related systems | Lifecycle functional safety, SIL determination, safety integrity | **Reference** — safety-MCU path (leak/grounding/over-depth/emergency ascent) targets an informal SIL-equivalent; no SIL claimed | P2, P5, P7, P10 |
| S2 | ISO 12100 | Safety of machinery — General principles for design — Risk assessment and risk reduction | Machinery risk assessment, risk reduction, safe design | **Reference** — thruster, handling and recovery equipment risk assessment | P1, P3, P10 |
| S3 | ISO 13849-1 | Safety of machinery — Safety-related parts of control systems | Performance levels (PL) for safety-related control parts | **Reference** — independent safety path / payload gate design | P2, P5, P10 |
| S4 | IEC 60812 / IEC 61025 | FMEA / FTA procedures | Failure modes and effects analysis; fault tree analysis | **Mandatory method** — P10 FMEA/FTA for flooding, capsizing, thruster failure, comms loss, grounding | P10 |
| S5 | IEC 62443 series | Industrial automation and control systems security | Cybersecurity for industrial automation and control | **Advisory** — STRIDE threat model and link authentication reference | P8, P10, P11 |
| S6 | ISO 31000 | Risk management — Guidelines | Organizational risk management | **Reference** — program risk register (P0) | P0 |

### 3.4 Electrical, EMC, environmental, battery

| # | Standard ID | Title | Scope | Applicability to USV | Phase |
| :--- | :--- | :--- | :--- | :--- | :--- |
| E1 | IEC 60529 | Degrees of protection provided by enclosures (IP code) | IP ratings for enclosures | **Reference** — hull/electronics compartments IP66–IP68 target; IP rating alone does not prove draft/depth integrity | P3, P4, P9 |
| E2 | IEC 60068 series | Environmental testing | Temperature, damp heat, shock, vibration, salt mist | **Reference** — test methods for external labs | P4, P9, P12 |
| E3 | IEC 60533 / IEC 60945 | Electrical installations in ships — EMC / marine equipment EMC | EMC limits and test methods for ship electrical installations | **Reference** — EMC testing external at sea/bench | P4, P9 |
| E4 | IEC 61000-4-x / CISPR | EMC immunity / emission standards | EMC test methods and limits | **Reference** — to be selected with test house | P4, P9 |
| E5 | IEC 62133-2 / IEC 62619 / UN 38.3 | Secondary cells and batteries — safety; lithium battery safety; transport testing | Battery safety and transport (Li-ion/LiFePO4) | **Reference** — battery qualification external | P4, P9 |
| E6 | IEC 61850 | Communication networks and systems for power utility automation | Substation automation / power-system communications | **Considered — not directly applicable** — noted only if the USV later interfaces to shore power/microgrid; not part of the 2–5 m civil USV baseline | P2 (considered), P4 (power architecture) |

### 3.5 Positioning, timing, radio and corrections

| # | Standard ID | Title | Scope | Applicability to USV | Phase |
| :--- | :--- | :--- | :--- | :--- | :--- |
| P1 | RTCM 10403 series (10403.1 v3.1, 10403.3 v3.3) | Differential GNSS services — RTK/DGNSS correction messages | Real-time GNSS corrections and RTK positioning | **Advisory** — RTK-GNSS baseline for ±0.5 m navigation; corrections from reference station or NTRIP | P6, P8 |
| P2 | ITU-R Radio Regulations | Radio-frequency spectrum and licensing | VHF radio, radio-link licensing for coastal operation | **Reference** — radio link to shore/relay requires local licensing | P8, P12 |
| P3 | IEC 61108 / IHO | Electronic navigation charts (ENC) / S-57/S-101 | Chart data for navigation | **Reference** — bathymetry and boundary missions use chart/geo-reference data | P8 |

### 3.6 Classification society, national and local rules

| # | Standard / rule ID | Title | Scope | Applicability to USV | Phase |
| :--- | :--- | :--- | :--- | :--- | :--- |
| C1 | ABS Rules / Guidance | Rules for Building and Classing High-Speed Craft; ABS guidance on autonomous / unmanned vessels | Classification of small/high-speed craft and autonomous systems | **Advisory** — design reference only; no class society engagement planned | P2, P10, P12 |
| C2 | RINA Rules | Rules for the classification of small craft / pleasure and commercial yachts | Small-craft construction, stability, scantlings | **Advisory** — small-craft scantling and stability reference (3.5 m catamaran) | P3 |
| C3 | DNV Rules | Rules for autonomous vessels / new technology | Autonomous-ship notation and risk-based design | **Advisory** — reference for autonomy safety case | P10 |
| C4 | Turkish Limanlar Yönetmeliği (harbor regulation) — or equivalent local harbor authority | Seabed / underwater and harbor works permits; local port rules | Local harbor and coastal operation permits | **Reference** — permit engagement external; harbor authority rules govern any real inshore operation | P0 (framing), P12 |
| C5 | National small-craft / recreational craft regulations | National implementation of recreational-craft / small-vessel rules | National registration, equipment, operator rules | **Reference** — flag/state dependent; not claimed | P0, P12 |

### 3.7 Considered but not applicable (excluded)

| # | Standard ID | Title | Reason for exclusion |
| :--- | :--- | :--- | :--- |
| X1 | ISO 16333 | Tilt-table test method for estimating the steady-state rollover threshold of a heavy commercial vehicle | **Road-vehicle rollover standard, not maritime.** Considered because it appeared in the requirements list; not applicable to a catamaran USV. Roll stability for the USV is addressed by naval-architecture intact-stability analysis (P3), not ISO 16333. |
| X2 | ISO 26262 | Road vehicles — Functional safety | Automotive (road) functional safety; not applicable to a marine USV. IEC 61508 / ISO 12100 are the reference frameworks instead. |
| X3 | DO-178C / DO-254 | Airborne software / hardware | Aviation standards; not applicable to a surface vessel. Project 01 uses these; Project 05 does not. |

### 3.8 Applicability policy

Applicability is decided per subsystem with the customer, mission area, product class and authority. The current edition of each standard and its full text must be checked before any conformity assessment. Standards are applicability references until a conformity assessment exists. Nothing in this section replaces a permit, a class certificate, or a flag-state authorization.

---

## 4. Phase-gated V-model structure (P0–P12)

Project 05 follows the same 13-phase V-model (P0–P12) as Projects 01–04. Each phase below lists: scope and objectives specific to the USV; key deliverables; USV-specific technical numbers; exit/acceptance criteria; and the honesty boundary statement. Phases P1–P10 mirror the Project 04 directory layout (`00-program-management` … `14-external-validation-readiness`). P11 and P12 are planned readiness phases.

### 4.1 V-model overview (left side = decomposition, right side = verification)

```
P0 Program setup & risk                      P12 External validation readiness
P1 CONOPS & requirements                     P11 Assurance hardening
P2 System & standards architecture           P10 Safety case, FMEA/FTA, STRIDE
P3 Mechanical & hydrodynamics                P09 Verification & validation (MIL/SIL)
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

*(Directory layout detail is in Section 8.)*

### 4.2 Phase definitions

#### P0 — Programme setup, toolchain probe, roadmap, risk register, ADRs

- **Scope/objectives:** Charter Project 05 as the Stage 2 surface member. Fix civil/unarmed scope, fail-closed payload gate, crew-authority preservation, and "swarm has no release authority." Select the 2–5 m catamaran baseline. Open the risk register and record the target-build-blocked and no-physical-evidence limitations. Probe the deterministic Python stdlib-only toolchain and the `swarm-core` contract. Draft ADR-0001 (scope & safety boundary) and ADR-0002 (swarm role & surface lost-link).
- **Key deliverables:** Project charter; risk register; ADR-0001; ADR-0002; roadmap P0–P12; toolchain probe report; standards applicability baseline (Section 3); local harbor-authority contact log.
- **USV technical numbers:** None binding yet; planning envelope 3.5 m LOA / 150 kg / 15 kg payload / 48 V.
- **Exit criteria:** Charter and ADRs accepted; risk register baselined; toolchain probe passes (`make check` on `swarm-core`); standards baseline published as applicability reference only.
- **Honesty boundary:** Host-reference planning only; no hull, no hardware, no permits obtained.

#### P1 — CONOPS, SYS/SWR/SAF requirements, acceptance criteria, traceability

- **Scope/objectives:** Write the Concept of Operations for the five missions (surveillance, water-quality/sensor-node deployment, SAR support, bathymetry, perimeter marking). Derive system (SYS), software (SWR) and safety (SAF) requirements. Define acceptance criteria and a requirements traceability matrix linking requirements → design → tests → standards. Explicitly exclude weapon/effector/targeting keys in software requirements (mirroring `EXCLUDED_BODY_KEYS`).
- **Key deliverables:** CONOPS document; SYS/SWR/SAF requirements specs; acceptance criteria; traceability matrix; mission scenario catalogue (5 missions × failure modes).
- **USV technical numbers (planning targets):** 3.5 m LOA, 0.35 m draft, 150 kg, 15 kg payload, 2.5 m/s cruise / 4.0 m/s max, ≈6 h cruise endurance, RTK-GNSS ±0.5 m, IP66–IP68 compartments, 48 V bus.
- **Exit criteria:** Requirements baselined and reviewed; every requirement has an ID and a verification method; traceability complete; COLREGs and harbor-rule obligations captured as requirements.
- **Honesty boundary:** Requirements are host-reference; no physical verification yet.

#### P2 — System, hull, power, avionics, software architecture; ICD; state machines; standards baseline

- **Scope/objectives:** Define system architecture (mission computer, real-time controller, independent safety MCU, thrusters, sensors, radios). Draft the USV ICD (electrical, data, mechanical interfaces). Define mode/state machines (surface, transit, survey, hold, return-home, emergency, payload-armed, latched). Consolidate the standards baseline (Section 3) per subsystem. Decide catamaran vs monohull trade. Confirm IEC 61850 considered/not applicable.
- **Key deliverables:** System architecture; hull-form trade note; power architecture; avionics/sensor architecture; software architecture; ICD; state-machine diagrams; standards baseline table; ADR updates.
- **USV technical numbers:** 48 V DC bus; 2× 300 W thrusters; LiFePO4 50 Ah; RTK-GNSS + IMU + compass + echosounder + sonde + camera + AIS + VHF; mission computer advisory only; real-time controller runs control + payload gate; safety MCU owns leak/grounding/over-depth/emergency ascent/motor-enable.
- **Exit criteria:** Architecture reviewed; ICD frozen as host-reference; state machines defined; standards baseline with applicability and phase tags.
- **Honesty boundary:** Architecture is host-reference only; no certified components selected.

#### P3 — Mechanical and hydrodynamics: hull, stability, drag, thruster sizing, appendages

- **Scope/objectives:** Catamaran hydrostatics, intact stability (GM, righting lever), drag and resistance at 2.5–4.0 m/s, thruster sizing and azimuthing allocation geometry, draft/grounding limit (0.55 m max appendage), transducer pod design, deck layout for payload cells, lifting/recovery points. Closed-form analysis only; nonlinear FEA and physical tank/basin tests are external actions.
- **Key deliverables:** Hydrostatics & stability report; resistance/powering estimate; thruster sizing note; draft & grounding analysis; appendage/transducer-pod design intent; mass & CG budget; structural scantling reference (ABS/RINA small-craft reference).
- **USV technical numbers:** Displacement ~150 kg; draft 0.35 m hull / 0.55 m with appendages; GM target >0.15 m (host-reference); resistance ~60–120 N at 2.5 m/s (host-reference); thruster 300 W continuous each; payload CG within ±0.05 m of centerline.
- **Exit criteria:** Closed-form checks complete and documented; stability margin target stated; mass budget closes (or limitation logged); FEA/basin-test actions listed as external.
- **Honesty boundary:** Closed-form analysis only; no tank test, no FEA, no class scantling approval.

#### P4 — Power and energy: load profile, battery sizing, cables, BMS matrix, emergency energy

- **Scope/objectives:** Build the load profile (house 120 W, thrusters up to 1.2 kW combined peak, sensors, radio). Size the LiFePO4 pack (2.4 kWh, 20% reserve). Cable sizing and voltage drop. BMS matrix. Emergency-ascent/return energy reserve. Counter-current endurance check (0.5 m/s head current). Battery safety (UN 38.3 / IEC 62133-2) noted as external qualification.
- **Key deliverables:** Load-profile table; battery sizing calculation; cable-sizing note; BMS matrix; emergency energy reserve statement; counter-current endurance analysis.
- **USV technical numbers:** House load 120 W; thruster peak 600 W ×2; average ~268 W at cruise; pack 2.4 kWh / usable 1.92 kWh; ≈6 h cruise, ≈10 h loiter; peak current ~61 A at 40 V; cable drop <1.5%.
- **Exit criteria:** Energy margin >0 for nominal mission; reserve energy defined; battery-safety qualification actions external; low-battery failsafe thresholds set.
- **Honesty boundary:** Host-reference energy budget; no battery-abuse test, no EMC chamber.

#### P5 — Embedded control: real-time firmware, electronics design intent, watchdog, payload gate

- **Scope/objectives:** Host-reference C/Python control firmware: depth/speed hold (surface speed/heading), thruster allocation for 2 azimuthing thrusters, leak detection, grounding/draft limit, over-speed, motor-enable line, watchdog, and the single fail-closed payload gate with physical arm state + interlock set. Independent safety MCU concept. Target build for embedded MCU is **blocked** (host-reference only).
- **Key deliverables:** Host-reference firmware build report; control-law description; thruster-allocation matrix; watchdog description; payload-gate interlock list; electronics design intent; safety-MCU interface spec; target-build `BLOCKED_NOT_EXECUTED` record.
- **USV technical numbers:** Control cycle ≥10 Hz; heading hold ±2°; speed hold ±0.1 m/s; gate interlocks (≥8: operator approval, site surveyed, draft envelope, inventory cell, mass/CG, navigation valid, link-or-local, vehicle health, payload door, area clear); motor-enable cut on any safety fault.
- **Exit criteria:** Host build passes `-Wall -Wextra -Werror -pedantic` + UBSan equivalent; 0 failures; payload gate denies when any interlock fails; target build recorded as blocked.
- **Honesty boundary:** Host-reference firmware only; no MCU, no HIL, no real-thruster control.

#### P6 — Navigation and fusion: ESKF, GNSS/RTK, DVL-analog (speed log), dropout, dead reckoning

- **Scope/objectives:** Error-state Kalman filter fusing RTK-GNSS, IMU, compass, speed log. GNSS dropout dead-reckoning behavior. Navigation accuracy target ±0.5 m (RTK), heading ±1–2°. Surface current/leeway model. RTK correction input (RTCM 10403). NMEA 0183/2000 interface note.
- **Key deliverables:** ESKF design; GNSS/RTK interface spec; dropout/dead-reckoning analysis; current/leeway model; navigation error budget; accuracy test report (seeded simulation).
- **USV technical numbers:** RTK-GNSS ±0.5 m (1σ); heading ±1° (GNSS compass) / ±2° (fluxgate); speed-log accuracy; dead-reckoning drift bounded over 300 s GNSS outage; NIS/innovation healthy; outlier rejection.
- **Exit criteria:** Seeded simulation meets accuracy target; dropout graceful degradation; outlier rejected; no false fixes.
- **Honesty boundary:** Simulation only; no real GNSS receiver, no RTK base station, no sea trial.

#### P7 — Guidance and control: speed/heading autopilot, thruster allocation, failure controllability, COLREGs encounter

- **Scope/objectives:** Surface speed and heading control loops; thruster allocation for differential azimuthing thrusters; allocation rank and failure controllability (one thruster out → limited but safe maneuver); COLREGs encounter scenario (stand-on/give-way, CPA/TCPA, early action) in simulation; station-keeping and return-home.
- **Key deliverables:** Autopilot design; thruster-allocation report; failure-controllability note; COLREGs encounter simulator scenario; tuning parameters.
- **USV technical numbers:** Heading settling <5 s within ±2°; speed settling within ±0.1 m/s; allocation rank 2 (2 thrusters); one-thruster failure maintains heading within ±5° at reduced speed; CPA/TCPA computed in simulator.
- **Exit criteria:** Control checks pass; failure mode controllable; COLREGs scenario demonstrates early, unambiguous action in simulation.
- **Honesty boundary:** Linear/kinematic simulation only; no at-sea COLREGs evidence.

#### P8 — Mission and swarm: mission state machine, swarm-core adapter, operator station

- **Scope/objectives:** 10-state mission surface analogue (surface → transit → survey → hold → return-home → emergency → payload-armed → payload-latched → abort → recovery). `swarm-core` adapter as `SURFACE_VEHICLE`. Operator station reference with display fields. Two-step payload approval (30 s). Stale-telemetry denial. Latched abort/ascent. `crypto_validation=false` HMAC stand-in.
- **Key deliverables:** Mission state machine; `usv_link.py` swarm adapter; operator station reference; payload approval flow; stale-telemetry denial logic; integration tests.
- **USV technical numbers:** Role `SURFACE_VEHICLE`; heartbeat timeout (member-side, e.g. 10–30 s configurable); link_quality 0–1; energy_pct 0–100; stale threshold 30 s (aligned with swarm-core); anti-replay sequence per sender.
- **Exit criteria:** Mission machine executes all 5 missions in simulator; swarm adapter passes `swarm-core` tests; payload approval requires `crew_approved=true`; stale telemetry denied; operator station displays ≥8 fields.
- **Honesty boundary:** Host-reference adapter and operator station; no real radio, no hardware.

#### P9 — Verification and validation: MIL/SIL scenarios, test cards

- **Scope/objectives:** Scenario suite mapped to phases: survey, inspection, payload drop, flooding/leak, low battery, comms loss, COLREGs encounter, grounding/draft limit. MIL wrappers over P3/P4/P6/P7 matrices; SIL rows from P5 host report (target `BLOCKED_NOT_EXECUTED`). Monte Carlo seeded trials. Physical test cards (9) recorded as `NOT_EXECUTED`. Boundary checks.
- **Key deliverables:** MIL/SIL scenario reports; Monte Carlo results; test cards (host + physical NOT_EXECUTED); boundary/edge-case results; requirement coverage matrix; evidence that 0 unsafe outcomes in reduced-order screening.
- **USV technical numbers (simulator outcomes):** mission-complete / safe-abort / unsafe split (target 0 unsafe in screening); flooding → thrusters safe + payload locked + return-home; low battery → return-home at reserve threshold; comms loss → own lost-link plan; COLREGs → give-way action.
- **Exit criteria:** MIL/SIL wrappers pass; requirement coverage 100% with closure tracked; boundary checks pass; physical cards explicitly `NOT_EXECUTED`; no certification evidence claimed.
- **Honesty boundary:** Host-simulation only; no pool, sea, EMC, battery-abuse or pressure evidence.

#### P10 — FMEA/FTA, STRIDE, safety case, compliance roadmap

- **Scope/objectives:** FMEA covering flooding, capsizing, thruster failure, comms loss, grounding, leak, battery, over-speed. FTA top events (loss of vessel, collision, grounding, uncontrolled payload release). STRIDE threats adapted to maritime/USV (spoofing GNSS/RTK, tampering with waypoints, repudiation of payload action, information disclosure of position, denial of service on radio link, elevation of privilege on payload gate). Safety case outline. Compliance roadmap mapping standards (Section 3) to phases, all `NOT_EXECUTED` until assessment. Release checklist with blocking items; release `NOT_AUTHORIZED`.
- **Key deliverables:** FMEA table; FTA report with minimal cut sets; STRIDE threat table; safety case outline; compliance roadmap; release checklist; boundary audit.
- **USV technical numbers (FMEA/FTA):** Cover all 12+ SAF requirements; residual HIGH risks logged with mitigation; cut sets no order-1 for payload release; STRIDE residual HIGH risks with owner and phase.
- **Exit criteria:** FMEA/FTA/STRIDE complete; safety case outline reviewed; compliance roadmap published; release `NOT_AUTHORIZED`; boundary checks pass.
- **Honesty boundary:** Host-reference assurance only; no certification, no class, no seaworthiness claim.

#### P11 — Assurance hardening: SBOM, update verifier, boundary audit

- **Scope/objectives:** Audit requirements for unexplained gaps. Reference SBOM of components. HMAC stand-in update verifier (`crypto_validation=false`). Artifact index. Boundary audit. No certification claim.
- **Key deliverables:** Requirements audit report; SBOM; update verifier report; artifact index; boundary audit; hardening plan.
- **Exit criteria:** Audit complete with gaps explained or justified; SBOM versioned; verifier runs with `crypto_validation=false`; boundary checks pass.
- **Honesty boundary:** Reference stand-in cryptography; no validated crypto, no secure boot, no certification.

#### P12 — External validation readiness: PRR input, campaigns, toolchain, security, regulatory/partner/insurance

- **Scope/objectives:** Plan external validation campaigns (the 9 physical P9 test cards). Toolchain items. Security actions covering STRIDE threats. Regulatory/partner/insurance items covering compliance items. Gates all `BLOCKED_EXTERNAL`; PRR `PRR_NOT_READY_EXTERNAL_EXECUTION_REQUIRED`. Zero external executions.
- **Key deliverables:** Campaign plan; readiness matrix; gate status; PRR input document; external-execution register (all `PLANNED_NOT_EXECUTED` or `NOT_EXECUTED`).
- **Exit criteria:** Readiness documented; gates recorded as blocked pending external execution; PRR marked not ready; honesty boundary re-stated.
- **Honesty boundary:** Planning reference only; 0 external executions; no operational release authorized.

---

## 5. Safety and security scope

### 5.1 FMEA / FTA topics unique to the USV

| # | Failure mode / top event | USV-specific effect | Safety reaction (fail-closed) | Phase |
| :--- | :--- | :--- | :--- | :--- |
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

**Safety case outline:** hazard log → safety requirements (SAF) → FMEA → FTA → safety integrity allocation → independent safety path → verification (P9) → safety case argument → release checklist (P10/P12). Release remains `NOT_AUTHORIZED` pending external evidence.

### 5.2 STRIDE threats adapted to maritime / USV

| STRIDE | Threat (maritime/USV context) | Potential impact | Mitigation (host-reference) | Residual | Phase |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Spoofing | GNSS/RTK correction or AIS position spoofing | Wrong position, boundary violation | RTK source validation, outlier rejection, dead-reckoning bound, cross-check with compass/speed log | HIGH | P6, P10 |
| Tampering | Waypoint/task directive tampering over radio link | Unauthorized destination or payload site | HMAC reference auth, anti-replay, sequence per sender, schema validation | HIGH | P8, P10 |
| Repudiation | Denial of payload-release action | Unclear release accountability | Immutable event log, message-ID tracking, latch-out record | MEDIUM | P8, P11 |
| Information disclosure | Position/track intercepted | Surveillance of patrol/perimeter | Link encryption out of scope (reference only); minimize broadcast | MEDIUM | P8, P10 |
| Denial of service | Radio-link jamming / interference | Lost tasking, lost-link plan triggers | Own lost-link plan, intermittent-link design, store-and-forward | HIGH | P8, P10 |
| Elevation of privilege | Unauthorized payload-arm/release | Uncontrolled drop | Single fail-closed gate, physical arm + interlocks + crew approval, `crew_approved=true` | HIGH | P5, P8, P10 |

### 5.3 Compliance roadmap

| Item | Standard / instrument | Phase introduced | Phase targeted for evidence | Status |
| :--- | :--- | :--- | :--- | :--- |
| COLREGs conformance (simulator) | COLREGs 1972 | P1 | P7/P9 | NOT_EXECUTED (sim-only) |
| Environmental/EMC test methods | IEC 60945 / IEC 60533 / IEC 61000-4-x | P4 | P9/P12 | NOT_EXECUTED (external lab) |
| IP rating target | IEC 60529 | P3 | P9 | NOT_EXECUTED |
| Battery safety | IEC 62133-2 / UN 38.3 | P4 | P9/P12 | NOT_EXECUTED |
| Functional-safety reference | IEC 61508 / ISO 12100 / ISO 13849-1 | P2 | P10 | NOT_EXECUTED (SIL/PL not selected) |
| Cyber reference | IEC 62443 | P8 | P10/P11 | NOT_EXECUTED |
| RTK-GNSS corrections | RTCM 10403 | P6 | P9 | NOT_EXECUTED |
| MASS Code framing | IMO MSC.595(111) | P0 | P10/P12 | Advisory reference |
| Class/rules reference | ABS / RINA / DNV small-craft | P2/P3 | P12 | Advisory reference |
| Local harbor authority rules | Limanlar Yönetmeliği / equivalent | P0 | P12 | Permit engagement external |

---

## 6. Simulator specification — `docs/simulator/usv/`

The host-reference simulator lives at `docs/simulator/usv/` (mirroring `docs/simulator/auv/`). It is a deterministic, single-file HTML/JS reference simulation (no build toolchain), demonstrating USV kinematics and safety behavior. It is **simulation only**: no real modem, no hardware, no pool/sea trial, no seaworthiness claim.

### 6.1 Contents of `docs/simulator/usv/`

| File / section | Purpose |
| :--- | :--- |
| `index.html` | Single-page reference simulator (kinematics, HUD, scenario bar, event log, honesty bar) |
| `README.md` | What it shows, how to run, honesty boundary, phase mapping |
| `physics.md` | Mathematical model: surface kinematics, thruster allocation, energy budget, wave/current |
| `scenarios.md` | Scenario definitions and pass/fail criteria |
| `honesty.md` | Host-reference-only statement; what is NOT demonstrated |

### 6.2 Physics models

- **Surface kinematics:** 3-DOF (x, y, heading) catamaran model with surge, sway, yaw; differential azimuthing-thruster allocation; added mass and linear/quadratic drag; leeway and current drift; station-keeping hold.
- **Thruster allocation:** 2 thrusters, azimuth ±30°, allocation matrix (surge/yaw), pseudo-inverse, saturation, single-thruster failure controllability.
- **Energy budget:** house load + thruster power + sensor load from 48 V pack; 20% reserve; low-battery warning → return-home; depletion → thrusters safe, drift/beacon only.
- **Leak/flooding safety:** leak event → thrusters disabled, payload locked, independent return-home/hold; safety-monitor simplified.
- **Payload gate:** same single fail-closed gate as P05 (interlock set: operator approval, site surveyed, draft envelope, inventory cell, mass/CG, navigation valid, link-or-local, vehicle health, payload door, area clear); used cell latches out; new crew cycle required.
- **Wave/current effects:** sinusoidal wave surface (visual), constant current vector, gusts optional; effects on speed over ground vs through water.
- **GNSS/RTK:** position fix with ±0.5 m error, dropout dead-reckoning growth, outlier rejection.

### 6.3 Scenarios

| Scenario | Trigger | Expected safe behavior | Phase mapped |
| :--- | :--- | :--- | :--- |
| Survey | Bathymetry waypoint list | Lawn-mower pattern, echosounder logging, RTK fix | P6/P7/P9 |
| Inspection | Fixed station hold | Station-keep within tolerance, sensor sampling | P7/P9 |
| Payload drop | Surveyed site + crew approval | Gate evaluates interlocks → release → latch-out | P5/P8/P9 |
| Flooding / leak | Leak injected | Thrusters safe, payload locked, return-home | P5/P9/P10 |
| Low battery | Battery <20% / reserve | Return-home; depletion → thrusters safe | P4/P9/P10 |
| Comms loss | Heartbeat timeout | Own lost-link plan: HOLD / RETURN_HOME, beacon | P8/P9/P10 |
| COLREGs encounter | Vessel crossing at CPA < limit | Give-way / early action, speed reduction | P7/P9 |
| Grounding / draft limit | Depth < draft limit | Stop, avoid, return-home | P3/P5/P9/P10 |

### 6.4 Simulator actions mapped to phases

| Simulator action | Phase(s) |
| :--- | :--- |
| Launch / surface start | P8 (mission), P9 |
| Transit / survey waypoint following | P6 (nav), P7 (G&C), P9 |
| Thruster allocation & single-failure controllability | P7, P9 |
| Energy budget & low-battery return-home | P4, P9 |
| Leak → safe state → return-home | P5, P9, P10 |
| Payload gate evaluate / release / latch-out | P5, P8, P9 |
| Comms loss → own lost-link plan | P8, P9, P10 |
| COLREGs give-way encounter | P7, P9 |
| Draft/grounding limit enforcement | P3, P5, P9, P10 |
| GNSS dropout / dead-reckoning | P6, P9 |

---

## 7. swarm-core integration

Project 05 integrates with the existing `stage-2/swarm-core/` contract unchanged except for the addition of the `SURFACE_VEHICLE` role.

### 7.1 Role: `SURFACE_VEHICLE`

Added to `MEMBER_ROLES` in `swarm-core`. The USV is an autonomous member: it validates, executes, reports and owns its lost-link plan. It may be allocated `INSPECT`, `MAP`, `RELAY`, `PAYLOAD_DROP`, `HANDOFF`, `RETURN_HOME`, `SCREEN`. It is never the brain (`CREWED_BRAIN`, Project 03) and never has release authority.

### 7.2 Message contract

The USV uses the same versioned envelope (`schema: stage2.swarm.v1`, HMAC-SHA256 reference auth, anti-replay: `AUTH_FAILED`, `STALE` >30 s, `REPLAY`, `DUPLICATE`, `WRONG_RECIPIENT`, `SCHEMA_MISMATCH`).

- `MEMBER_STATE` body: `role = "SURFACE_VEHICLE"`, `position` (LOCAL_NED), `heading_deg`, `speed_mps`, `link_quality`, `energy_pct`, `active_task_id`, `payload_available` (cell count), `status`.
- `TASK_DIRECTIVE` received: validated against USV geofence, energy, draft/grounding limit, payload inventory and `expires_at_s`; `payload_required` only accepted if `crew_approved=true`; rejected directives acknowledged as rejected, never executed.
- `PAYLOAD_PROPOSAL` sent: `proposal_id`, `target`, `payload_count`, `site_verified`, `interlocks`. Brain replies `PAYLOAD_DECISION` (`approved`, `reason`, `authority` = CREW / BRAIN_ADVISORY). The brain's decision is advisory to the USV's local single gate.
- `LOST_LINK_PLAN` sent: `plan_id`, `action` ∈ {`RETURN_HOME`, `HOLD`}, `rally_point` (surface), `max_duration_s`, `autonomous=true`.
- Excluded body keys (weapon/effector/warhead/munition/explosive/incendiary/pyrotechnic/targeting/engagement/fire_control) are structurally impossible — the USV carries none.

### 7.3 Navigation frame: LOCAL_NED

Same `LOCAL_NED` frame (metres, x east, y north, z up) and shared tangent-plane origin (`GeoOrigin`) as other projects, with `M_PER_DEG_LAT = 111320` and cosine of origin latitude for the WGS-84 bridge. Every USV `MEMBER_STATE` position uses the same frame and origin, enabling a common swarm picture across air, ground, underwater and surface members.

### 7.4 Link latency model

Unlike the AUV's acoustic link (`d/1500 m/s`), the USV uses a surface radio link (RF/LTE/Wi-Fi to shore or relay). Model: latency 50–500 ms (radio), intermittent, bandwidth sufficient for task-level intent only (not real-time control). Time-critical loops (thruster allocation, safety) run on board; the swarm link carries task-level intent and state. Link-quality `0..1` reported in `MEMBER_STATE`. Radio-link licensing (ITU-R) noted as external.

### 7.5 Lost-link surface plan

On heartbeat timeout the USV executes its own plan without waiting for the brain: default `HOLD` at current position (surface) or `RETURN_HOME` to a surface rally point, then beacon and hold. It does not depend on the swarm. On link restoration it resumes normal operation and the plan is cleared. The brain detects lost links independently and never assumes the USV is following.

### 7.6 Authority — no release authority

- Crew authority preserved: payload tasks issued only with `crew_approved=true`.
- Brain decision advisory to the USV's single local payload gate (`NONE_ADVISORY_ONLY_TO_CARRYING_PLATFORM_GATE`).
- The swarm has no release authority. A used cell latches out; a new crew cycle is required.
- This mirrors Projects 01/02/04 and is enforced in `swarm-core` (excluded keys, `crew_approved` gating, `PAYLOAD_AUTHORITIES = CREW / BRAIN_ADVISORY`).

### 7.7 Integration map (mirrors swarm-core ICD §9)

| Project | Role | Adapter | Test |
| :--- | :--- | :--- | :--- |
| 01 | UNCREWED_AIRCRAFT | `07-.../swarm_link.py` | `.../test_p7_swarm_link.py` |
| 02 | GROUND_ROBOT | `.../swarm/robot_link.py` | `.../test_swarm_link.py` |
| 03 | CREWED_BRAIN | `.../swarm/crewed_brain.py` | `.../test_crewed_brain.py` |
| 04 | UNDERWATER_VEHICLE | `08-.../swarm/auv_link.py` | `.../test_auv_link.py` |
| 05 | SURFACE_VEHICLE | `08-mission-and-swarm/swarm/usv_link.py` | `08-mission-and-swarm/tests/test_usv_link.py` |

Shared package: `stage-2/swarm-core/` (`swarm_core`). Cross-project scenarios: `swarm_core.scenarios` and `evidence/swarm_scenarios.json`.

---

## 8. Directory structure — `stage-2/05-surface-vehicle/`

Matches Projects 01–04 layout (directories `00`–`14`) plus the program-level simulator at `docs/simulator/usv/`.

```text
stage-2/05-surface-vehicle/
├── .mypy_cache/
├── .pytest_cache/
├── 00-program-management/          # roadmap, risk register, ADRs, traceability
│   ├── decisions/
│   │   ├── ADR-0001-scope-and-safety-boundary.md
│   │   └── ADR-0002-swarm-role-and-surface-lost-link.md
│   └── risk-register.md
├── 01-requirements/                # CONOPS, SYS/SWR/SAF, acceptance criteria
│   ├── conops.md
│   ├── sys-requirements.md
│   ├── swr-requirements.md
│   ├── saf-requirements.md
│   └── traceability-matrix.md
├── 02-architecture/                # system/hull/power/avionics/software, ICD, state machines, standards
│   ├── icd/
│   ├── mechanical-architecture/
│   ├── power-architecture/
│   ├── software-architecture/
│   ├── standards/
│   │   └── standards_baseline.md   # Section 3 baseline
│   ├── state-machines/
│   └── system-architecture/
├── 03-mechanical-and-hydrodynamics/# hull, stability, drag, thruster sizing, appendages
│   ├── analysis/
│   ├── data/
│   └── verification/
├── 04-power-and-energy/            # load profile, battery, BMS, cables, emergency energy
├── 05-embedded-control/            # real-time firmware and electronics design intent
├── 06-navigation-and-fusion/       # ESKF, GNSS/RTK, speed log, dropout
├── 07-guidance-and-control/        # speed/heading control, thruster allocation, COLREGs
├── 08-mission-and-swarm/           # mission state machine, swarm-core adapter
│   └── swarm/
│       └── usv_link.py             # (planned host-reference adapter)
├── 09-verification-and-validation/ # MIL/SIL scenarios and test cards
├── 10-safety-and-security/         # FMEA/FTA, threat model, safety case
├── 11-configuration-and-toolchain/ # validators and tests
├── 12-results-and-evidence/        # generated evidence
├── 13-assurance-hardening/         # P11 (planned)
└── 14-external-validation-readiness/ # P12 (planned)
├── Makefile
└── README.md
```

Program-level simulator (not inside the project directory, matching `docs/simulator/auv/`):

```text
docs/simulator/usv/
├── index.html        # host-reference single-page simulator
├── README.md
├── physics.md
├── scenarios.md
└── honesty.md
```

---

## 9. Open actions and limitations

**Open actions (blocked until external execution/funding):**
1. Physical hull build — **target build BLOCKED**; no hull exists.
2. Pool / basin / sea trial — no water evidence; stability and seakeeping unproven.
3. Class or flag-state certification — no class society engagement; MASS Code advisory only.
4. EMC chamber testing — IEC 60945 / IEC 60533 / IEC 61000-4-x unperformed.
5. Battery-abuse and UN 38.3 / IEC 62133-2 qualification — external.
6. Nonlinear FEA of hull/catamaran structure and physical pressure/sealing test — external.
7. Real GNSS/RTK base station and radio-link licensing — external.
8. Validated cryptography, secure boot, HSM — `crypto_validation=false` stand-in only.
9. Harbor authority permit engagement — local rules reference only.

**Honest limitations:**
- No physical hull, no displacement verification, no stability trial.
- No sea trial; all hydrodynamics and endurance are host-reference closed-form estimates.
- No class certification, no seaworthiness claim, no operational-release claim.
- No EMC chamber; environmental limits unproven.
- Target build is blocked; all firmware is host-reference.
- Standards listed are applicability references, not compliance claims.
- The project remains civil and unarmed; no weapon, effector or release authority exists or is planned.

---

# Research summary

| Item | Value |
| :--- | :--- |
| Total standards identified | **33** (28 applicable/reference across maritime, navigation, robotics/safety, electrical/EMC, positioning, classification/local; 5 explicitly considered and excluded, incl. ISO 16333 as a road-vehicle rollover standard not applicable to a USV) |
| Phase count | **13** (P0–P12) |
| Key USV technical parameters | Catamaran, 3.5 m LOA × 1.55 m beam; 0.35 m draft (0.55 m appendages); ~150 kg displacement / 15 kg payload (2 cells); 2× electric azimuthing thrusters, 48 V DC; 2.5 m/s cruise / 4.0 m/s max; ≈6 h cruise / ≈10 h loiter / 20% reserve; RTK-GNSS ±0.5 m; LiFePO4 50 Ah ≈ 2.4 kWh; role `SURFACE_VEHICLE` over `swarm-core` |
| Top 5 open risks | 1. No physical hull / target build blocked 2. No sea trial or basin test (stability/seakeeping unproven) 3. No class / flag-state certification (MASS Code advisory only) 4. No EMC / battery-abuse qualification (external lab required) 5. Radio-link licensing and harbor-authority permits unresolved |

---

**End of report.** All content is a research/planning document. Host-reference only. No certification, class, seaworthiness, or operational-release claim is made. The project is civil, unarmed, with a single fail-closed payload gate, preserved crew authority, and no swarm release authority.
