# P2 — Mechanical Architecture

**Project:** 01 — Autonomous Aircraft (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P2 — System & Standards Architecture  
**Status:** Draft (host-reference only)  
**Date:** 26 December 2026  
**Applies to:** Hull form, deck layout, lifting/recovery points, mechanical interfaces  
**Honesty boundary:** Host-reference planning only. No physical hull; closed-form analysis deferred to P3.

---

## 1. Purpose

Mechanical architecture for Project 01 USV. Defines hull form trade (catamaran vs monohull), deck layout, lifting/recovery points, and mechanical interfaces for subsystems.

---

## 2. Hull form baseline

| Attribute | Baseline value | Rationale |
|---|---|---|
| Hull form | Catamaran (twin semi-displacement hulls) | High initial stability, shallow draft, wide deck for sensor nodes and water-quality sondes, good station-keeping in harbor/inshore waters |
| Size class | 2–5 m (small craft) | Below SOLAS/cargo-ship thresholds; MASS Code advisory, not mandatory |
| Length overall | 3.5 m | Within class; deployable by two people or small crane |
| Beam | 1.55 m | Stable deck, fits standard harbor berths and trailer |
| Height (above waterline) | ~1.1 m | Antenna/GNSS, AIS, VHF, camera mast; radar reflector |
| Design draft (hullborne) | 0.35 m | Shallow inshore/harbor operation, reduced grounding risk |
| Draft with appendages | ~0.55 m | Echosounder and transducer pod |
| Fully loaded displacement | ~150 kg | Includes 15 kg payload, battery, structure |
| Payload capacity | 15 kg (2 cells) | Water-quality sonde, bathymetry transducer, marker buoys, SAR marker/float |

---

## 3. Hull-form trade note

| Option | Advantages | Disadvantages | Status |
|---|---|---|---|
| Catamaran (baseline) | High initial stability, shallow draft, wide deck | Higher drag at speed; complex structure | Selected for P2 baseline |
| Monohull | Simpler structure; lower drag at speed | Lower initial stability; deeper draft | Retained as traded option in P2 |

---

## 4. Deck layout

| Zone | Equipment | Notes |
|---|---|---|
| Forward deck | GNSS antenna, AIS/VHF antenna, camera mast | Clear sky view for GNSS/AIS |
| Center deck | Payload cells (2×), sensor nodes | 15 kg total; accessible for deployment |
| Aft deck | Thrusters, transducer pod | Protected from deck immersion |
| Hull compartments | Electronics, battery, BMS, PDU | IP66–IP68 |

---

## 5. Lifting and recovery points

| Point | Location | Capacity | Use |
|---|---|---|---|
| Lifting eye | Bow | 150 kg | Crane lift for launch/recovery |
| Lifting eye | Stern | 150 kg | Crane lift for launch/recovery |
| Recovery handles | Sides | 50 kg each | Manual handling by two people |

---

## 6. Mechanical interfaces

| Interface | Standard | Notes |
|---|---|---|
| Thruster mounting | Custom flange | 4× azimuth thrusters, ±30° azimuth |
| Battery pack mounting | Custom tray | IP67 enclosure, vibration/shock resistant |
| Sensor pods | Custom brackets | Echosounder, camera masts |
| Deck equipment | Custom mounts | Payload cells; marker buoys |

---

## 7. Out of scope

- No physical hull; target build blocked.
- No nonlinear FEA; closed-form analysis deferred to P3.
- No pressure/hull strength testing.
- No class certification.

---

**Honesty boundary:** This mechanical architecture is host-reference only. No physical hull exists; hydrostatics and stability analysis deferred to P3.

---

**Sonraki adım:** `power-architecture/README.md` — P2 güç mimarisi.