# P3 Mass, CG and Inertia Report

- **Status:** Analytical mass model; no hardware weighing.

## Summary

| Metric | Value |
| :--- | :--- |
| Total mass | 26000.0 kg |
| Matches MTOW 26,000 kg | True |
| Empty mass / CG | 15900.0 kg / 10.534 m |
| Zero-fuel mass / CG | 21100.0 kg / 10.312 m |
| Mission CG | 10.442 m |
| CG limits | 9.8 - 12.0 m |
| CG within limits | True |
| Payload fraction | 19.2 % |
| Pitch inertia Iyy | 116439.5 kg m2 |

## Item table

| ID | Item | Group | Mass kg | x m | Moment kg m |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | wing_structure | airframe | 2600.0 | 11.6 | 30160.0 |
| 2 | fuselage_structure | airframe | 2300.0 | 9.0 | 20700.0 |
| 3 | tail_structure | airframe | 500.0 | 17.2 | 8600.0 |
| 4 | landing_gear | airframe | 900.0 | 8.5 | 7650.0 |
| 5 | payload_bay_structure | airframe | 450.0 | 9.6 | 4320.0 |
| 6 | flight_control_surfaces | airframe | 450.0 | 12.8 | 5760.0 |
| 7 | cockpit_canopy_egress | airframe | 400.0 | 4.2 | 1680.0 |
| 8 | interior_furnishings | airframe | 300.0 | 8.0 | 2400.0 |
| 9 | engines | propulsion | 2700.0 | 13.2 | 35640.0 |
| 10 | isg_generators | propulsion | 250.0 | 13.0 | 3250.0 |
| 11 | fuel_system | propulsion | 300.0 | 10.5 | 3150.0 |
| 12 | nacelles_exhaust | propulsion | 450.0 | 13.2 | 5940.0 |
| 13 | avionics | systems | 900.0 | 6.0 | 5400.0 |
| 14 | electrical_distribution | systems | 350.0 | 8.5 | 2975.0 |
| 15 | hydraulics_actuation | systems | 500.0 | 11.0 | 5500.0 |
| 16 | ecs_thermal | systems | 350.0 | 9.0 | 3150.0 |
| 17 | datalinks_antennas | systems | 150.0 | 7.0 | 1050.0 |
| 18 | payload_controller_gate | systems | 60.0 | 9.8 | 588.0 |
| 19 | data_recorder | systems | 40.0 | 5.0 | 200.0 |
| 20 | seats_crew_equipment | other | 300.0 | 6.5 | 1950.0 |
| 21 | unusable_fuel_oil | other | 200.0 | 11.0 | 2200.0 |
| 22 | contingency | other | 1450.0 | 10.5 | 15225.0 |
| 23 | crew | mission | 200.0 | 5.5 | 1100.0 |
| 24 | payload | mission | 5000.0 | 9.8 | 49000.0 |
| 25 | fuel | mission | 4900.0 | 11.0 | 53900.0 |

## Limitations

Masses are allocations, not supplier data or measurements. CG positions are preliminary. Ixx/Izz and products of inertia are P7 work. No weight-and-balance measurement was performed.
