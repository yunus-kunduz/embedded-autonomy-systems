# P1 — CONOPS (Concept of Operations)

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P1 — CONOPS & Requirements  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** All five missions; all phases P1–P12  
**Honesty boundary:** Host-reference planning only. No physical USV, no sea trial, no operational-release claim.

---

## 1. Purpose

This CONOPS defines how Project 05 USV operates within the Stage 2 embedded autonomy program. It describes the five missions, operating areas, swarm role, crew authority model, and safety boundary. It is the basis for SYS/SWR/SAF requirements in `system-requirements/`, `software-requirements/`, and `safety-requirements/`.

---

## 2. Platform summary

| Attribute | Baseline value |
|---|---|
| Hull form | Catamaran (twin semi-displacement hulls) |
| Length overall | 3.5 m |
| Beam | 1.55 m |
| Draft (hullborne) | 0.35 m (0.55 m with appendages) |
| Displacement | ~150 kg |
| Payload capacity | 15 kg (2 cells) |
| Propulsion | 2× electric azimuthing thrusters, 48 V DC |
| Bus voltage | 48 V nominal DC |
| Battery | LiFePO4 48 V 50 Ah ≈ 2.4 kWh (20% reserve) |
| Cruise speed | 2.5 m/s (~4.9 knots) |
| Maximum speed | 4.0 m/s (~7.8 knots) |
| Endurance | ≈6 h cruise / ≈10 h loiter / 24 h ultra-low-power beacon |
| Navigation accuracy | RTK-GNSS ±0.5 m (1σ); heading ±1–2° |
| Operating area | Harbor, inshore, within ~3 nm of shore, depth 2–30 m |
| Sea state limit | Up to sea state 3 for autonomous operation; recovery in sea state 2 |
| Swarm role | `SURFACE_VEHICLE` (never the brain, never release authority) |

---

## 3. Missions (CONOPS)

Project 05 executes five civil, unarmed missions. All missions are conducted under crew authority with a single fail-closed payload gate.

### M1 — Harbor / inshore surveillance

- **Description:** Autonomous patrol of a defined perimeter, periodic `MEMBER_STATE` reporting, anomaly cueing to the CREWED_BRAIN (Project 03).
- **Operating area:** Harbor, inshore, within ~3 nm of shore.
- **Swarm tasks:** `INSPECT`, `SCREEN`, `RETURN_HOME`.
- **Crew authority:** Patrol route and anomaly thresholds set by crew; no targeting or engagement.
- **Safety boundary:** COLREGs compliance mandatory; geofence enforcement; lost-link plan (HOLD or RETURN_HOME).

### M2 — Water-quality and sensor-node deployment

- **Description:** Carry and deploy multiparameter sondes (temperature, conductivity/salinity, pH, dissolved oxygen, turbidity) and fixed sensor nodes at surveyed coordinates.
- **Payload:** 15 kg (2 cells) via single fail-closed payload gate.
- **Swarm tasks:** `PAYLOAD_DROP`, `MAP`, `RETURN_HOME`.
- **Crew authority:** Payload release only with `crew_approved=true`; brain decision advisory to local gate.
- **Safety boundary:** Site surveyed before drop; draft envelope check; cell latch-out after use; new crew cycle required.

### M3 — SAR support

- **Description:** Act as surface marker and communications relay; drop SAR marker/float at survivor position; loiter and beacon.
- **Payload:** SAR marker/float (1 cell).
- **Swarm tasks:** `RELAY`, `PAYLOAD_DROP`, `HANDOFF`, `RETURN_HOME`.
- **Crew authority:** Marker drop only with crew approval; never carries rescue effectors.
- **Safety boundary:** Surface rally point; beacon after lost-link; no weapons or rescue effectors.

### M4 — Bathymetry mapping

- **Description:** Singlebeam echosounder survey of inshore/harbor bathymetry, georeferenced with RTK-GNSS.
- **Payload:** Echosounder transducer pod (part of 15 kg payload).
- **Swarm tasks:** `MAP`, `INSPECT`, `RETURN_HOME`.
- **Crew authority:** Survey area defined by crew; output to swarm map task.
- **Safety boundary:** Draft/grounding limit (avoid <1.0 m water); RTK-GNSS fix required.

### M5 — Boundary / perimeter marking on water

- **Description:** Hold position on a legal or operational boundary line; deploy marker buoys; report drift and position.
- **Payload:** Marker buoys (1–2 cells).
- **Swarm tasks:** `HOLD`, `SCREEN`, `RETURN_HOME`.
- **Crew authority:** Boundary line and buoy positions set by harbor authority/crew.
- **Safety boundary:** Station-keeping within tolerance; drift report; lost-link plan triggers HOLD at boundary.

---

## 4. Swarm role and interaction

- **Role:** `SURFACE_VEHICLE` over `swarm-core` (schema `stage2.swarm.v1`).
- **Task kinds:** `INSPECT`, `MAP`, `RELAY`, `PAYLOAD_DROP`, `HANDOFF`, `RETURN_HOME`, `SCREEN`.
- **Never the brain:** The USV is never `CREWED_BRAIN` (Project 03).
- **Never has release authority:** Crew authority preserved; `crew_approved=true` required for payload tasks.
- **Lost-link:** On heartbeat timeout, executes own plan (default `HOLD` at surface or `RETURN_HOME` to surface rally point), then beacon and hold.
- **Navigation frame:** `LOCAL_NED` (x east, y north, z up), shared tangent-plane origin with all swarm members.

---

## 5. Safety boundary (applies to all missions)

- Civil and unarmed: no weapon, effector, munition, warhead, explosive, incendiary, pyrotechnic device.
- No targeting or engagement function.
- No covert placement function.
- Single fail-closed payload gate under crew authority.
- Swarm has no release authority.
- USV validates every directive against geofence, energy, draft/grounding limit, payload state, and task expiry; bad directives rejected, never executed.

---

## 6. Mission scenario catalogue (5 missions × failure modes)

| Mission | Normal path | Failure mode | Safe reaction |
|---|---|---|---|
| M1 Surveillance | Perimeter patrol, `MEMBER_STATE` reporting | Comms loss | Lost-link plan: HOLD / RETURN_HOME |
| M2 Sensor deployment | Sonde drop at surveyed site | Payload gate failure | Latch-out; no release; return-home |
| M3 SAR support | Marker drop, relay, beacon | GNSS/RTK loss | Dead-reckoning bound; hold |
| M4 Bathymetry | Echosounder survey, RTK georeference | Draft exceedance | Stop; avoid; return-home |
| M5 Boundary marking | Station-keep, buoy deploy, drift report | Thruster failure | Reduced-speed maneuver; hold |

---

**Honesty boundary:** All CONOPS content is host-reference planning. No physical hull, no sea trial, and no operational-release claim is made.