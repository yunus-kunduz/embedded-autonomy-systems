# Preliminary Budgets

- **Baseline:** P2 (2026-12-20)
- **Data:** [preliminary_budgets.json](preliminary_budgets.json)
- **Status:** Allocation targets only; no measured mass or power exists.

## 1. Reference mass budget (26,000 kg MTOW)

| Item | kg | Fraction |
| :--- | ---: | ---: |
| Structure | 8,200 | 31.5 % |
| Propulsion | 4,200 | 16.2 % |
| Systems and avionics | 2,300 | 8.8 % |
| Furnishings and crew station | 500 | 1.9 % |
| Contingency | 700 | 2.7 % |
| **Empty mass** | **15,900** | **61.2 %** |
| Crew (2) | 200 | 0.8 % |
| Payload | 5,000 | 19.2 % |
| Fuel | 4,900 | 18.8 % |
| **Total (MTOW)** | **26,000** | **100 %** |

Envelope: MTOW 24,000–27,500 kg; payload 4,500–6,000 kg. The payload fraction (19.2 %) is within the design target for a high-speed crewed platform, but no supplier masses or hardware measurements exist.

## 2. Electrical power budget

| Load | Continuous kW |
| :--- | ---: |
| AESA radar | 60 |
| Mission processors | 25 |
| Displays and HMDS | 5 |
| Sensors | 15 |
| Electro-hydrostatic actuation (continuous) | 20 |
| ECS and anti-ice | 15 |
| Payload gate and bay | 2 |
| **Continuous total** | **142** |
| Peak actuation increment | +30 |
| **Peak total** | **172** |
| ISG generation (2 × 90 kW) | 180 |
| Continuous margin | 38 kW (21 %) |
| Peak margin | 8 kW (4.4 %) |

The 270 V DC primary bus feeds the high-power loads; the 28 V DC essential bus and emergency battery feed flight-critical and payload safe/arm functions. Load shedding (AESA and mission loads first) is required at peak demand.

## 3. Performance targets

| Parameter | Target |
| :--- | :--- |
| Field length | ≤ 1,500 m (target 1,200–1,500 m) |
| Cruise | Mach 0.85–0.92 |
| Supercruise | Mach 1.4+ dry |
| Ceiling | 55,000 ft |
| Operating temperature | −54 to +55 °C |
| Storage temperature | −60 to +71 °C |

These are configuration targets, not demonstrated performance. P3 will compute aerodynamics and performance; P4 will compute the engine cycle and thermal margins.

## 4. Limitations

No measured mass, thrust, fuel flow, electrical load or thermal data exists. The budget is an allocation baseline for P3/P4 and must be replaced with computed and measured values as phases complete.
