# P2 — Standards Baseline

**Project:** 01 — Autonomous Aircraft (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P2 — System & Standards Architecture  
**Status:** Draft (host-reference only)  
**Date:** 26 December 2026  
**Applies to:** Standards applicability per subsystem  
**Honesty boundary:** Standards are applicability references until conformity assessment is commissioned. No compliance claims.

---

## 1. Purpose

Standards baseline for Project 01 USV. Consolidated from Section 3 of PROJECT-05-USV-PROJECT-DEFINITION.md. Lists every relevant international/national maritime, robotics, functional-safety, machinery, electrical, EMC, environmental, positioning, and classification standard with applicability (mandatory/advisory/reference/considered/not applicable) and phase where it first enters the baseline.

---

## 2. Standards applicability table

| # | Standard / instrument ID | Title | Scope | Applicability to USV | Phase |
|---|---|---|---|---|---|
| M1 | IMO MSC.595(111) | MASS Code | Goal-based safety framework for autonomous ships | Advisory / reference (<500 GT) | P0, P10, P12 |
| M2 | IMO MSC.1/Circ.1524 | Interim guidelines for MASS trials | Trials guidance | Advisory | P12 |
| M3 | COLREGs 1972 | Collision Regulations | Collision avoidance, right-of-way | Mandatory in principle | P1, P7, P9 |
| M4 | SOLAS Chapter V | Safety of navigation | Navigation safety | Reference | P1, P10 |
| M5 | ITU-R M.1371 | AIS | Position reporting | Advisory | P6, P8 |
| M6 | IALA Recommendations | Marine aids to navigation | Buoyage, VTS | Reference | P1, P3, P12 |
| N1 | IEC 61162-1 | NMEA 0183 | Digital interfaces (serial) | Advisory | P6, P8 |
| N2 | IEC 61162-2 | NMEA 0183 high-speed | High-speed digital interface | Advisory | P6, P8 |
| N3 | IEC 61162 series | NMEA 2000 / Ethernet | Marine networks | Reference | P4, P8 |
| N4 | NMEA 0183 / NMEA 2000 | Marine sensor interfaces | Sensor interoperability | Advisory | P6 |
| N5 | IEC 60945 | Maritime equipment general | Environmental, EMC, compass-safe | Reference | P4, P9, P12 |
| N6 | IEC 62616 | BNWAS | Watch-keeping alarm | Advisory | P7, P10 |
| N7 | IEC 61993-1 | Echo sounders | Echo sounder performance | Advisory | P3, P9 |
| S1 | IEC 61508 | Functional safety E/E/PE | Lifecycle safety, SIL | Reference | P2, P5, P7, P10 |
| S2 | ISO 12100 | Safety of machinery | Risk assessment, risk reduction | Reference | P1, P3, P10 |
| S3 | ISO 13849-1 | Safety-related control parts | Performance levels (PL) | Reference | P2, P5, P10 |
| S4 | IEC 60812 / IEC 61025 | FMEA / FTA | Failure analysis procedures | Mandatory method | P10 |
| S5 | IEC 62443 series | Industrial automation security | Cybersecurity for IACS | Advisory | P8, P10, P11 |
| S6 | ISO 31000 | Risk management guidelines | Organizational risk | Reference | P0 |
| E1 | IEC 60529 | IP code | Enclosure protection | Reference | P3, P4, P9 |
| E2 | IEC 60068 series | Environmental testing | Temperature, damp heat, shock | Reference | P4, P9, P12 |
| E3 | IEC 60533 / IEC 60945 | Ship EMC | EMC limits and test methods | Reference | P4, P9 |
| E4 | IEC 61000-4-x / CISPR | EMC immunity / emission | EMC test methods and limits | Reference | P4, P9 |
| E5 | IEC 62133-2 / IEC 62619 / UN 38.3 | Battery safety | Secondary cells safety | Reference | P4, P9 |
| E6 | IEC 61850 | Power utility automation | Substation communications | Considered — not applicable | P2, P4 |
| P1 | RTCM 10403 series | DGNSS / RTK corrections | GNSS correction messages | Advisory | P6, P8 |
| P2 | ITU-R Radio Regulations | RF spectrum / licensing | VHF radio licensing | Reference | P8, P12 |
| P3 | IEC 61108 / IHO | ENC / S-57/S-101 | Electronic navigation charts | Reference | P8 |
| C1 | ABS Rules / Guidance | High-speed craft / autonomous | Classification | Advisory | P2, P10, P12 |
| C2 | RINA Rules | Small craft classification | Small-craft construction | Advisory | P3 |
| C3 | DNV Rules | Autonomous vessels | Autonomous-ship notation | Advisory | P10 |
| C4 | Turkish Limanlar Yönetmeliği | Harbor regulations | Local harbor/coastal permits | Reference | P0, P12 |
| C5 | National small-craft regulations | Recreational-craft rules | Registration, equipment | Reference | P0, P12 |

---

## 3. Considered but not applicable (excluded)

| # | Standard ID | Title | Reason for exclusion |
|---|---|---|---|
| X1 | ISO 16333 | Tilt-table rollover threshold | Road-vehicle standard; not maritime |
| X2 | ISO 26262 | Road vehicle functional safety | Automotive; IEC 61508/ISO 12100 used instead |
| X3 | DO-178C / DO-254 | Airborne software/hardware | Aviation; Project 01 uses these; Project 05 does not |

---

## 4. Applicability policy

- Applicability decided per subsystem with customer, mission area, product class, and authority.
- Current edition of each standard and full text must be checked before conformity assessment.
- Standards are applicability references until conformity assessment exists.
- Nothing in this section replaces a permit, class certificate, or flag-state authorization.

---

**Honesty boundary:** Listing a standard is an applicability reference only — zero compliance and zero certification claims are made until a conformity assessment is commissioned.