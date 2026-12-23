# Project 04 — Autonomous Underwater Vehicle (AUV)

Stage 2 / Project 04 is the industrial autonomous underwater vehicle baseline: a battery-powered, untethered AUV for seabed mapping, research and underwater inspection, designed for **100 m depth**, a **4-hour mission**, **60 kg total mass** (5 kg payload), a 48 V DC bus, 1.5 m/s cruise / 2.5 m/s maximum speed, ±10 cm depth control and a 0.5 %-of-distance navigation target. It is a civil/industrial vehicle and joins the Stage 2 swarm as an underwater member.

The preliminary design source is the imported 34-page document *Endüstriyel AUV – Ön tasarım, hesaplamalar ve doğrulama* (23 December 2026). This project turns that document into a V-model engineering baseline with requirements, architecture, analyses, reference firmware, verification and a swarm interface.

**Interactive reference:** [AUV Mission Simulator](../../docs/simulator/auv/) - host-simulation depth cascade, thruster set, energy budget, leak safety and the single fail-closed payload gate; no real vehicle control.

## Platform summary

| Item | Baseline |
| :--- | :--- |
| Mission | Seabed mapping, research, underwater inspection |
| Depth / endurance | 100 m design depth / 4 h mission |
| Mass / payload | 60 kg total / 5 kg payload |
| Envelope | 1.5 m/s cruise, 2.5 m/s max, 0.5 m/s design current |
| Size | 1.5–2.0 m length, 250–350 mm diameter |
| Power | 48 V nominal DC, 40 Ah pack class, 15–20 % reserve |
| Navigation | INS, DVL, pressure/depth, GNSS at surface, magnetometer, forward sonar |
| Control | Distributed embedded control (STM32 real-time + independent safety MCU + mission computer) |
| Accuracy | ±10 cm depth, ±2° heading, <0.5 % of travelled distance navigation error |

## Architecture at a glance

- **Mission computer** (Jetson Orin NX class) runs perception, mission planning and the operator interface. It is advisory: it has no direct thruster or payload-release authority.
- **Real-time controller** (STM32H7 class) runs the depth/heading control loops, thruster allocation and the payload gate.
- **Independent safety MCU** (STM32G4 class) owns leak detection, over-depth protection, emergency ascent and the motor-enable line.
- **Navigation** fuses IMU, DVL, pressure and surface GNSS through an error-state Kalman filter.
- **Swarm member**: speaks the Stage 2 `swarm-core` contract as an `UNDERWATER_VEHICLE`, with acoustic-link latency (`d/1500 m/s`) and a surface lost-link plan.

## Safety and scope boundary

[ADR-0001](00-program-management/decisions/ADR-0001-scope-and-safety-boundary.md) fixes the civil scope and [ADR-0002](00-program-management/decisions/ADR-0002-swarm-role-and-underwater-lost-link.md) fixes the swarm role, the single payload path and the underwater lost-link behaviour.

The vehicle is unarmed and carries no weapon, effector, munition, warhead, explosive, incendiary or pyrotechnic device, no targeting or engagement function and no covert placement function. A dry-hull leak, over-depth or power fault drives a safe reaction: thrusters to a safe state, payload locked and independent ascent.

## Status

| Phase | Scope | Status |
| :--- | :--- | :--- |
| P0 | Programme setup, toolchain probe, roadmap, risk register, ADR-0001 | **Complete** (2026-12-23; host-reference only) |
| P1 | CONOPS, SYS/SWR/SAF requirements, acceptance criteria, traceability | **Complete** (2026-12-23; 24 SYS / 18 SWR / 12 SAF) |
| P2 | System, hull, power, avionics, software architecture, ICD, state machines, standards baseline | **Complete** (2026-12-23; host-reference architecture only) |
| P3 | Pressure hull, hydrostatics, buoyancy/stability, drag/propeller sizing | **Complete with an open design limitation** (host-reference closed-form analysis; 10 mm Al 6061-T6 hull is buckling-governed: yield SF 21.13, buckling factor 3.44; 100 m absolute pressure 1,106,850 Pa; drag 28.83 N / 96.09 W electrical at 1.5 m/s; Re 2.64e6; 17/17 checks, but `LIM-MASS-01` is OPEN: the 44.03 kg hull does not close the 60 kg mass budget (−2.23 kg), so the hull architecture must be revisited; see `03-mechanical-and-hydrodynamics/`) |
| P4 | Load profile, battery sizing, cable sizing, BMS matrix, emergency ascent energy | **Complete** (host-reference preliminary budget; 268 W average / 2,440 W peak; 1,072 Wh mission, 1,675 Wh required, 1,924 Wh pack, 1,231 Wh usable → +159 Wh margin; counter-current 2,475 Wh is insufficient and recorded as a limitation; 61 A peak at 40 V; 1.07 % cable drop; 14-row BMS matrix; 18/18 checks; see `04-power-and-energy/`) |
| P5 | Embedded control firmware (depth loop, thruster allocation, leak safety, watchdog, payload gate) | **Complete** (host-reference firmware only; C11 host build with `-Wall -Wextra -Werror -pedantic` and UBSan; 57 checks / 0 failures; target build `BLOCKED_NOT_EXECUTED`; see `05-embedded-control/`) |
| P6 | ESKF navigation (IMU + DVL + depth), DVL dropout, dead-reckoning comparison | **Complete** (host-reference seeded 300 s simulation, seed 20261223; ESKF final error 2.125 m = 0.469 % of 453.5 m travelled vs 136.7 m dead reckoning; RMSE 1.889 m vs 75.8 m; DVL dropout 120-180 s grows the error 0.714 → 6.362 m and the mission manager is warned; NIS healthy and a 3 m/s DVL outlier rejected; 11/11 checks; see `06-navigation-and-fusion/`) |
| P7 | Depth cascade, heading autopilot, 8-thruster allocation, failure controllability | **Complete** (host-reference linear simulation: depth 10→20 m overshoot 1.73 %, settling 17.28 s, steady error −0.0012 m within ±0.10 m; heading 30° overshoot 2.05 %, settling 3.06 s, steady error 0.007° within ±2°; allocation rank 4, pseudo-inverse residual ~1e-16, one-thruster failure keeps heave/yaw controllable; 14/14 checks; see `07-guidance-and-control/`) |
| P8 | Mission state machine, swarm interface, operator station reference | **Complete** (host-reference: 10-state mission machine with global emergency/abort, `UNDERWATER_VEHICLE` swarm adapter, operator station with 8 display fields, two-step 30 s payload approval, stale-telemetry denial and latched ascent/abort; 21 tests in `08-mission-and-swarm/`) |
| P9 | MIL/SIL scenarios, HIL/pool/sea test cards | **Complete** (host-reference and host-simulation only; MIL 17/17 wrappers over P3/P4/P6/P7 matrices with original IDs preserved; SIL 5 rows from the P5 host report (57 checks, 0 failures, UBSan, target `BLOCKED_NOT_EXECUTED`); Monte Carlo 500 seeded trials: 182 mission-complete / 318 safe abort / 0 unsafe (reduced-order screening only); requirement coverage 54/54 with closure OPEN; 18 test cards = 9 host executed + 9 physical `NOT_EXECUTED`; boundary 12/12; 15/15 checks; no pressure, pool, sea, EMC, battery-abuse or HIL evidence) |
| P10 | FMEA/FTA, STRIDE, safety case, standards compliance roadmap | **Complete** (host-reference assurance only; FMEA 29 modes covering 12/12 SAF with 4 residual HIGH; FTA 2 trees / 15 basic events / 17 minimal cut sets with 0 order-1; STRIDE 18 threats with 7 residual HIGH; compliance 21 items all `NOT_EXECUTED`; release checklist 17 items with 13 blocking and release `NOT_AUTHORIZED`; boundary 8/8; 30/30 checks; no certification or seaworthiness claim) |
| P11 | Assurance hardening, SBOM, update verifier, boundary audit | **Complete** (host-reference assurance only; 54 requirements audited with 0 unexplained gaps (36 host-reference, 18 justified physical-only); 35-component reference SBOM with 23 hashes; HMAC stand-in update verifier 1 accepted / 5 rejected with `crypto_validation=false`; 92-file artifact index; boundary 10/10; 19/19 checks; no certification or seaworthiness claim) |
| P12 | External validation readiness, PRR input | **Complete** (planning reference only; 21 campaigns all `PLANNED_NOT_EXECUTED` covering the 9 P9 physical cards; 11 toolchain items; 22 security actions covering 18/18 STRIDE threats and all 7 residual HIGH; 29 regulatory/partner/insurance items covering all 21 compliance items; 10 gates all `BLOCKED_EXTERNAL`; PRR `PRR_NOT_READY_EXTERNAL_EXECUTION_REQUIRED`; 0 external executions; boundary 12/12; 20/20 checks) |

**Every phase output is host-reference software or documentation.** No pressure-chamber, pool, sea-trial, EMC, battery-abuse, HIL or certification evidence exists. The vehicle is not certified and no airworthiness, seaworthiness or operational-release claim is made.

## Known open limitations

- **LIM-MASS-01 (P3, major):** the 10 mm aluminium pressure hull weighs 44.03 kg, so the 60 kg total-mass target does not close with the current architecture. Preliminary screening favours an 8 mm stiffened aluminium or composite hull, but composite failure modes, joints and imperfection sensitivity are unassessed and require FEA and test.
- **Counter-current energy (P4):** a sustained 0.5 m/s head current needs about 2,475 Wh while the 48 V 40 Ah pack provides 1,924 Wh; mission endurance drops to about 3.1 h. A larger pack or a mission limit is required.
- **Buckling imperfection sensitivity (P3):** with a 0.5 knockdown factor the 10 mm hull gives 1.72 instead of the required 2.0, so nonlinear FEA and a physical pressure test are mandatory before any wet operation.

## Repository layout

```text
04-autonomous-underwater-vehicle/
├── 00-program-management/          # roadmap, risk register, ADRs, traceability
├── 01-requirements/                # CONOPS, SYS/SWR/SAF, acceptance criteria
├── 02-architecture/                # system/hull/power/avionics/software, ICD, state machines, standards
├── 03-mechanical-and-hydrodynamics/ # pressure hull, buoyancy, drag, thruster sizing
├── 04-power-and-energy/            # load profile, battery, BMS, cables, emergency energy
├── 05-embedded-control/            # real-time firmware and electronics design intent
├── 06-navigation-and-fusion/        # ESKF, DVL dropout, dead reckoning
├── 07-guidance-and-control/         # depth/heading control, thruster allocation
├── 08-mission-and-swarm/            # mission state machine, swarm-core adapter
├── 09-verification-and-validation/  # MIL/SIL scenarios and test cards
├── 10-safety-and-security/          # FMEA/FTA, threat model, safety case
├── 11-configuration-and-toolchain/  # validators and tests
├── 12-results-and-evidence/         # generated evidence
├── 13-assurance-hardening/         # P11 (planned)
└── 14-external-validation-readiness/ # P12 (planned)
```

## Quick checks

```bash
cd stage-2/04-autonomous-underwater-vehicle
make validate
make test
make check
```

## Honesty boundary

All numbers are preliminary host-reference values. Pressure-hull strength, sealing, buoyancy, energy, navigation and control must be validated by nonlinear FEA, hydrostatic chamber tests, pool and sea trials, battery qualification and EMC testing before any operational use. The standards listed in the architecture baseline are applicability references, not compliance claims.
