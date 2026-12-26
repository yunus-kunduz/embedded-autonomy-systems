# Hull Definition — Proje 04 Autonomous Underwater Vehicle (AUV)

**Proje:** 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems  
**Faz:** P3 — Mechanical & Hydrodynamics (Hull Geometry Step 1)  
**Durum:** Tasarım / Planlama (host-reference only)  
**Tarih:** 26 Aralık 2026  
**Honesty boundary:** Bu dosya AUV hull geometrisini içerir; fiziksel inşaat için deniz aracı mühendisi onayı gerekir. Sıfırdan monte etmek için bu detayların yanında BOM, PCB ve kaynak kodu gereklidir.

---

## 1. Hull Form Baseline

| Attribute | Baseline value | Rationale |
|---|---|---|
| Hull form | Single hull (torpedo-shaped AUV) | Streamlined for underwater efficiency, shallow draft for inshore operations |
| Length overall | 2.0 m | Matches Project 05 USV scale for swarm compatibility |
| Beam | 0.40 m | Stable deck, fits standard harbor berths |
| Height (above waterline) | ~1.1 m | Antenna/GNSS, AIS, VHF, camera mast |
| Design draft (hullborne) | 0.35 m | Shallow inshore/harbor operation, reduced grounding risk |
| Draft with appendages | ~0.55 m | Echosounder and transducer pod |
| Fully loaded displacement | ~120 kg | Includes 10 kg payload, battery, structure |
| Payload capacity | ~10 kg | Water-quality sonde, bathymetry transducer, marker buoys |

---

## 2. Hull Concept

The USV is a small autonomous surface vehicle with a twin-hull (catamaran) baseline for high initial stability and shallow draft. The hull is optimized for harbor/inshore operations with good station-keeping capability.

---

## 3. Directory Structure

| File | Description |
|---|---|
| `hull_definition.md` | This file: general parameters and classification |
| `offsets.txt` | Hull offset table (stations × waterlines × buttocks) |
| `lines_plan.md` | Lines plan (body plan, half-breadth plan, sheer plan) |
| `frames_and_plating.md` | Frames, plating, bulkheads |
| `keel_and_ballast.md` | Keel, ballast, transom |

---

## 4. Coordinate System

All offsets are expressed in a `LOCAL_NED`-like vessel coordinate system:

- **X (Longitudinal):** Bow (bow) station 0 to stern (stern) maximum, positive forward.
- **Y (Transverse / Buttock):** From centerline (CL) to starboard positive, port negative.
- **Z (Vertical):** From waterline (WL0) downward positive (depth), upward negative.

Hull centerline: Y = 0, Z = 0 (reference point).

---

## 5. Limitations

- This document is host-reference / planning only.
- Physical construction requires marine engineer approval.
- Hydrostatics and stability analysis deferred to P3.
- No physical hull exists; target build blocked.

---

**Next step:** `offsets.txt` — hull stations, waterlines, buttock coordinates.