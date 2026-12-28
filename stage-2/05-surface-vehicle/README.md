# Project 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems

[![Stage 2 Project 05 CI](https://github.com/yunus-kunduz/embedded-autonomy-systems/actions/workflows/stage-2-05-ci.yml/badge.svg)](https://github.com/yunus-kunduz/embedded-autonomy-systems/actions/workflows/stage-2-05-ci.yml)

**Program:** Stage 2 — Embedded Autonomy Systems  
**Project:** 05 — Autonomous Surface Vehicle (USV)  
**Role:** `SURFACE_VEHICLE` (swarm-core, schema `stage2.swarm.v1`)  
**Status:** Draft for review — host-reference only; target build blocked  
**Version:** 1.0  
**Date:** 2026-12-23  
**Classification:** Civil / unarmed / industrial baseline — no certification, class, seaworthiness or operational-release claim

---

## 1. Project Summary

Project 05 extends the Stage 2 embedded autonomy program to the maritime surface domain. It adds a surface member (`SURFACE_VEHICLE`) to the Stage 2 swarm over the existing `swarm-core` contract. The USV is a 2–5 m catamaran (~3.5 m LOA, ~150 kg displacement, 15 kg payload in 2 cells), powered by 2× electric azimuthing thrusters on a 48 V DC bus with a LiFePO4 48 V 50 Ah battery (~2.4 kWh, ~1.92 kWh usable with 20% reserve).

Missions: harbor/inshore surveillance, water-quality and sensor-node deployment, SAR support, bathymetry mapping, and boundary/perimeter marking. All missions are civil and unarmed; the payload gate is single fail-closed under crew authority, and the swarm has no release authority.

---

## 2. Baseline Technical Parameters

| Parameter | Value |
| :--- | :--- |
| Hull form | Catamaran (twin semi-displacement hulls) |
| Length overall | 3.5 m |
| Beam | 1.55 m |
| Draft (hullborne) | 0.35 m (0.55 m with appendages) |
| Displacement | ~150 kg |
| Payload capacity | 15 kg (2 cells) |
| Propulsion | 2× electric azimuthing thrusters, 48 V DC |
| Thruster power | 300 W continuous / 600 W peak each |
| Bus voltage | 48 V nominal DC |
| Battery | LiFePO4 48 V 50 Ah ≈ 2.4 kWh (20% reserve) |
| House load | ~120 W continuous |
| Cruise speed | 2.5 m/s (~4.9 knots) |
| Maximum speed | 4.0 m/s (~7.8 knots) |
| Endurance | ≈6 h cruise / ≈10 h loiter / 24 h ultra-low-power beacon |
| Navigation accuracy | RTK-GNSS ±0.5 m (1σ); heading ±1–2° |
| Operating area | Harbor, inshore, within ~3 nm of shore, depth 2–30 m |
| Sea state limit | Up to sea state 3 autonomous; recovery in sea state 2 |

---

## 3. Swarm Role

- **Role:** `SURFACE_VEHICLE` — added to `MEMBER_ROLES` in `swarm-core`
- **Task kinds:** `INSPECT`, `MAP`, `RELAY`, `PAYLOAD_DROP`, `HANDOFF`, `RETURN_HOME`, `SCREEN`
- **Never the brain:** The USV is never `CREWED_BRAIN` (Project 03)
- **Never has release authority:** Crew authority preserved via `crew_approved=true`; brain decision is advisory to the USV's single local payload gate
- **Lost-link:** On heartbeat timeout, executes own plan (default `HOLD` at surface or `RETURN_HOME` to surface rally point), then beacon and hold
- **Navigation frame:** `LOCAL_NED` (x east, y north, z up), shared tangent-plane origin with all swarm members
- **Link model:** Surface radio (RF/LTE/Wi-Fi), 50–500 ms latency, intermittent, link-quality 0–1 reported

---

## 4. Safety & Authority Boundary

- Civil and unarmed: no weapon, effector, munition, warhead, explosive, incendiary, pyrotechnic device
- No targeting or engagement function
- No covert placement function
- Single fail-closed payload gate under crew authority
- Swarm has no release authority
- USV validates every directive against geofence, energy, draft/grounding limit, payload state and task expiry; bad directives rejected, never executed
- Safety MCU owns leak/grounding/over-depth/emergency ascent/motor-enable independently of the mission computer

---

## 5. Repository Layout (P0–P12)

| Directory | Purpose |
| :--- | :--- |
| `00-program-management/` | Roadmap, risk register, ADRs, traceability |
| `01-requirements/` | CONOPS, SYS/SWR/SAF requirements, acceptance criteria |
| `02-architecture/` | System/hull/power/avionics/software architecture, ICD, state machines, standards baseline |
| `03-mechanical-and-hydrodynamics/` | Hull, stability, drag, thruster sizing, appendages |
| `04-power-and-energy/` | Load profile, battery, BMS, cables, emergency energy |
| `05-embedded-control/` | Real-time firmware and electronics design intent |
| `06-navigation-and-fusion/` | ESKF, GNSS/RTK, dropout, dead reckoning |
| `07-guidance-and-control/` | Speed/heading autopilot, thruster allocation, COLREGs encounter |
| `08-mission-and-swarm/` | Mission state machine, swarm-core adapter (`usv_link.py`) |
| `09-verification-and-validation/` | MIL/SIL scenarios and test cards |
| `10-safety-and-security/` | FMEA/FTA, STRIDE threat model, safety case, compliance roadmap |
| `11-configuration-and-toolchain/` | Validators and tests |
| `12-results-and-evidence/` | Generated evidence |
| `13-assurance-hardening/` | SBOM, update verifier, boundary audit (P11 planned) |
| `14-external-validation-readiness/` | Campaign plan, PRR input, external-execution register (P12 planned) |
| `docs/simulator/usv/` | Host-reference single-page simulator (program-level, outside project dir) |

---

## 6. Phase Status Summary

| Phase | Focus | Status |
| :--- | :--- | :--- |
| P0 | Program setup, toolchain probe, roadmap, risk register, ADR-0001/0002 | Complete |
| P1 | CONOPS, SYS/SWR/SAF requirements, acceptance criteria, traceability | Complete |
| P2 | System/hull/power/avionics/software architecture, ICD, state machines, standards baseline | Complete |
| P3 | Mechanical/hydrodynamics: hull, stability, drag, thruster sizing, appendages | Complete |
| P4 | Power & energy: load profile, battery, BMS, cables, emergency energy | Complete |
| P5 | Embedded control: real-time firmware, electronics design intent | Complete |
| P6 | Navigation & fusion: ESKF, GNSS/RTK, dropout, dead reckoning | Complete |
| P7 | Guidance & control: autopilot, thruster allocation, COLREGs encounter | Complete |
| P8 | Mission & swarm: mission state machine, swarm-core adapter, operator station | Complete (host-reference) |
| P9 | Verification & validation: MIL/SIL scenarios, test cards | Complete (host-reference) |
| P10 | FMEA/FTA, STRIDE, safety case, compliance roadmap | Complete (host-reference) |
| P11 | Assurance hardening: SBOM, update verifier, boundary audit | Planned |
| P12 | External validation readiness: PRR input, campaigns, toolchain, security, regulatory | Planned |

---

## 7. Key Documents

| Document | Location |
| :--- | :--- |
| Project definition / research report | `PROJECT-05-USV-PROJECT-DEFINITION.md` |
| Build & test entry points | `Makefile` |
| Change history | `CHANGELOG.md` |
| ADR-0001: Scope & safety boundary | `00-program-management/decisions/ADR-0001-scope-and-safety-boundary.md` |
| ADR-0002: Swarm role & surface lost-link | `00-program-management/decisions/ADR-0002-swarm-role-and-surface-lost-link.md` |
| Risk register | `00-program-management/risk-register/risk_register.md` |
| Roadmap P0–P12 | `00-program-management/roadmap/roadmap.md` |
| Program-level simulator | `docs/simulator/usv/` |

---

## 8. Honesty Boundary

All content in this repository is **host-reference planning only**. No physical hull exists; no pool/basin/sea trial has been conducted; no class certification, EMC chamber test, battery-abuse test, or HIL execution exists. Standards listed are applicability references until a conformity assessment is commissioned. Nothing here authorizes release, deployment, or operational use. Release remains `NOT_AUTHORIZED` pending external evidence.

---

## 9. Related Projects

- Project 01: `UNCREWED_AIRCRAFT` — Stage 2 air member
- Project 02: `GROUND_ROBOT` — Stage 2 ground member
- Project 03: `CREWED_BRAIN` — Stage 2 swarm brain (crew authority)
- Project 04: `UNDERWATER_VEHICLE` — Stage 2 underwater member
- Shared contract: `stage-2/swarm-core/` (schema `stage2.swarm.v1`)

## Honesty boundary

All Project 05 outputs are host-reference simulation and planning evidence only. No hull, pool/basin/sea trial, HIL execution or class test was used; bench and field evidence is `not_executed`. No certification claim, no airworthiness claim and no seaworthiness claim is made.

## Scope boundary

Civil and unarmed. The payload gate is the single fail-closed release path under crew authority; the swarm has no release authority, and no excluded interface or second release path exists.

## Verified results

Host-reference baseline complete for the documented phases (see the document map above and `12-results-and-evidence/`); phase validators and test suites pass at host-reference level. Physical verification remains open.

## Contents

- Phase directories `00-program-management/` to `14-external-validation-readiness/` — see the document map above
- `08-mission-and-swarm/` — mission autonomy, swarm adapter, crew station and payload gate (P8)
- `stage-2/swarm-core/` — shared swarm contract

## Reproduce

```bash
cd stage-2/05-surface-vehicle
python3 08-mission-and-swarm/analysis/run_p8_analysis.py
make validate
make lint
make typecheck
make test
```

## Limitations and external actions

Hull construction, pool/basin/sea trials, class certification, EMC chamber and battery-abuse campaigns are external actions and remain `not_executed`. The certification basis and class rules are open; nothing here authorizes operational release.

---

*End of README. Host-reference only. No certification, class, seaworthiness, or operational-release claim is made.*