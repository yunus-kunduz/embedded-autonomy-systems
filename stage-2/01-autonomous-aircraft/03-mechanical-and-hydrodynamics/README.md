# P3 — Mechanical and Hydrodynamics

**Project:** 01 — Autonomous Aircraft (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P3 — Mechanical & Hydrodynamics  
**Status:** Draft (host-reference only)  
**Date:** 26 December 2026  
**Applies to:** Hull, stability, drag, thruster sizing, appendages  
**Honesty boundary:** Host-reference planning only. Closed-form analysis. Nonlinear FEA and physical tank/basin tests are external actions.

---

## 1. Purpose

Mechanical and hydrodynamics analysis for Project 01 USV. Defines catamaran hydrostatics, intact stability, drag/resistance, thruster sizing, appendages, draft/grounding limit, transducer pod design, deck layout, and lifting/recovery points.

---

## 2. Hull form baseline

| Attribute | Baseline value | Rationale |
|---|---|---|
| Hull form | Catamaran (twin semi-displacement hulls) | High initial stability, shallow draft, wide deck for sensor nodes and water-quality sondes, good station-keeping in harbor/inshore waters |
| Length overall | 3.5 m | Within class; deployable by two people or small crane |
| Beam | 1.55 m | Stable deck, fits standard harbor berths and trailer |
| Height (above waterline) | ~1.1 m | Antenna/GNSS, AIS, VHF, camera mast; radar reflector |
| Design draft (hullborne) | 0.35 m | Shallow inshore/harbor operation, reduced grounding risk |
| Draft with appendages | ~0.55 m | Echosounder and transducer pod |
| Fully loaded displacement | ~150 kg | Includes 15 kg payload, battery, structure |
| Payload capacity | 15 kg (2 cells) | Water-quality sonde, bathymetry transducer, marker buoys, SAR marker/float |

---

## 3. Hydrostatics and intact stability

| Parameter | Baseline value | Method | Phase validated |
|---|---|---|---|
| Displacement | ~150 kg | Closed-form hydrostatics | P3 |
| KG (center of gravity) | To be determined (mass budget) | Mass breakdown | P3 |
| KB (center of buoyancy) | To be determined (hull geometry) | Hull form calculation | P3 |
| KM (metacentre) | To be determined (hull form) | Hull form calculation | P3 |
| GM (metacentric height) | Target >0.3 m | GM = KB + BM − KG | P3 |
| Righting lever (GZ) | To be determined | GZ curve calculation | P3 |
| Range of positive stability | Target >60° | GZ curve | P3 |
| Downflooding angle | To be determined | Openings above waterline | P3 |

**Stability monitoring:** Draft/sea-state limits enforced; return to harbor if stability limits approached.

---

## 4. Drag and resistance

| Speed | Resistance (estimate) | Power (electrical, ~85% efficiency) |
|---|---|---|
| 2.5 m/s (cruise) | ~150–200 N | ~300–400 W |
| 4.0 m/s (max) | ~400–500 N | ~1100–1300 W |
| 0.5 m/s (station-keeping) | ~20–40 N | ~50–100 W |

**Notes:** Resistance estimates are closed-form (Holtrop-Mennen or similar small-craft method). Actual values depend on sea state, current, and hull form. Add +30% margin for real sea conditions.

---

## 5. Thruster sizing and azimuthing allocation

| Attribute | Baseline value | Notes |
|---|---|---|
| Propulsion | 2× electric azimuthing thrusters | Vectorable, differential thrust; no rudder |
| Thruster power | 300W continuous / 600W peak each | 48V DC; brushless, water-cooled or sealed |
| Azimuth range | ±30° | Differential vectoring for forward thrust + steering |
| Allocation matrix | 2 thrusters × (surge, yaw) | Rank 2; underactuated (no independent sway) |
| Single-thruster failure | Limited controllability | Reduced-speed maneuver; return-home |

---

## 6. Appendages

| Appendage | Draft contribution | Function |
|---|---|---|
| Hull (hullborne) | 0.35 m | Buoyancy and stability |
| Transducer pod | ~0.20 m additional (~0.55 m total) | Echosounder and transducer |
| Grounding limit | 0.55 m max appendage | Avoid water depth <1.0 m |

---

## 7. Transducer pod design

| Attribute | Baseline value |
|---|---|
| Location | Aft deck / between hulls |
| Draft impact | +0.20 m (total ~0.55 m) |
| Equipment | Singlebeam echosounder, water-quality sonde |
| Protection | Retractable or fixed with grounding limit enforcement |

---

## 8. Deck layout

| Zone | Equipment | Notes |
|---|---|---|
| Forward deck | GNSS antenna, AIS/VHF antenna, camera mast | Clear sky view |
| Center deck | Payload cells (2×), sensor nodes | 15 kg total; accessible |
| Aft deck | Thrusters, transducer pod | Protected from deck immersion |
| Hull compartments | Electronics, battery, BMS, PDU | IP66–IP68 |

---

## 9. Lifting and recovery points

| Point | Location | Capacity | Use |
|---|---|---|---|
| Lifting eye | Bow | 150 kg | Crane lift for launch/recovery |
| Lifting eye | Stern | 150 kg | Crane lift for launch/recovery |
| Recovery handles | Sides | 50 kg each | Manual handling by two people |

---

## 10. Closed-form analysis limitations

- **Nonlinear FEA:** Not performed; required before physical build (P12 external action).
- **Physical tank/basin tests:** Not performed; required before sea trial (P12 external action).
- **Pressure/hull strength testing:** Not performed.
- **Buckling imperfection sensitivity:** Not assessed.

---

## 11. Out of scope

- No physical hull; target build blocked.
- No sea/pool/basin trial.
- No class certification.
- No nonlinear FEA.

---

**Honesty boundary:** All hydrostatics and stability values are closed-form host-reference estimates. No physical validation exists.