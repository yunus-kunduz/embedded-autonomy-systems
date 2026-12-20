# Power and Propulsion Architecture

- **Baseline:** P2 (2026-12-20)
- **Status:** Concept architecture; the thermodynamic cycle, component maps and thermal model are P4 work.
- **Related:** [System architecture](../system-architecture/system_architecture.md), [Budgets](../budgets/preliminary_budgets.md)

## 1. Propulsion concept

- **Type:** two low-bypass turbofans with integrated starter-generators (ISG). The civil baseline is **dry** (no afterburner); a reheat variant would be a separate trade study subject to noise and emissions limits.
- **Roles:** primary thrust, electrical generation (at least 120-180 kW continuous total), engine bleed for cockpit pressurisation/anti-ice, and starter.
- **Redundancy:** one-engine-inoperative flight and a controlled emergency descent within the envelope; independent fuel shut-off and fire handles per engine.
- **FADEC:** dual-channel full-authority digital engine control with independent overspeed/overtemperature protection and a mechanical backup where applicable.

## 2. Reference engine cycle (P2 targets; P4 to compute)

| Parameter | Reference target |
| :--- | :--- |
| Overall pressure ratio (OPR) | 28-32 (reference 30) |
| Fan pressure ratio | ≈ 4.0 (low bypass, 3-stage fan/LPC) |
| Bypass ratio | Low bypass (≈ 0.4-0.8) |
| High-pressure compressor stages | 6-8 |
| Combustor exit temperature T4 | 1,850-1,950 K (reference 1,900 K) |
| Turbine | 2-stage HPT, 2-4 stage LPT |
| Nozzle | Convergent; no thrust vectoring in the civil baseline |
| Electrical extraction | 2 × 90 kW ISG (180 kW total) at the design point |

## 3. Engine station model

The P4 cycle model shall compute pressure, temperature, mass flow, velocity and work at the following stations. P2 fixes the station definition only.

| Station | Definition | P2 status |
| :--- | :--- | :--- |
| 0 | Freestream | Defined |
| 1 | Inlet lip | Defined |
| 2 | Fan face (after S-duct/diffuser) | Defined; inlet recovery is a P4 parameter |
| 2.5 | Fan/LPC exit | Defined |
| 3 | HPC exit | Defined |
| 4 | Combustor exit | Defined |
| 4.5 | HPT exit | Defined |
| 5 | LPT exit | Defined |
| 6 | Mixer/nozzle entry | Defined |
| 8 | Nozzle throat | Defined |
| 9 | Nozzle exit | Defined |

P2 does not claim a solved cycle. P4 will produce the station table, thrust/SFC, thermal efficiency, and off-design behaviour.

## 4. Electrical power architecture

| Bus | Source | Loads |
| :--- | :--- | :--- |
| 270 V DC primary | 2× ISG through independent rectifiers/contactors | AESA radar, mission processor, electrical actuation, environmental control |
| 28 V DC essential | Transformer-rectifier from 270 V bus + emergency battery | Flight-control computers, crew displays, essential sensors, payload gate safe/arm |
| Emergency AC/DC | Emergency battery and optional ram-air turbine | Essential instruments, radio, emergency lighting |

- **Isolation and protection:** per-channel contactors, fuses/breakers, overvoltage/undervoltage/short-circuit protection, arc-fault detection.
- **Load shedding:** automatic priority shedding (AESA and mission loads first) when generation is insufficient; essential loads and payload safe/arm remain powered.
- **Ground power:** external AC/DC cart with interlock; ground-power-only operation cannot arm the payload rail.

## 5. Fuel and thermal

- **Fuel:** JET-A/JET-A1/SAF-compatible, twin-seat fuel system with collector tanks, cross-feed, dump/jettison provisions (civil), CG management, and fuel-quantity/level sensing.
- **Thermal management:** engine-oil/fuel heat exchangers, AESA liquid cooling, ECS, bay thermal control, and fire-zone detection/suppression interfaces.
- **Fire protection:** engine fire detection and extinguishing, bay smoke detection, crew alerting, and isolation procedures.

## 6. Interfaces

Fuel, electrical, bleed, cooling and engine-data interfaces are in the [ICD](../icd/icd.md). The engine control authority is separate from the flight-control payload authority.

## 7. Limitations

No engine hardware, test cell, altitude chamber, fuel rig, thermal vacuum or EMC test exists. All cycle and electrical numbers are P2 targets to be modelled in P4 and validated externally in P12.
