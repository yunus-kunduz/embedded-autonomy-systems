# Electrical Power Report

- **Architecture:** 2 × 90 kW ISG, 270 V DC primary bus, 28 V DC essential bus, emergency battery, automatic load shedding.

## Power budget

| Item | Kind | Bus | Continuous kW | Peak kW | Priority |
| :--- | :--- | :--- | :--- | :--- | :--- |
| ISG channel 1 | source | 270VDC | 90.0 | 90.0 | 0 |
| ISG channel 2 | source | 270VDC | 90.0 | 90.0 | 0 |
| AESA radar | load | 270VDC | 60.0 | 65.0 | 7 |
| Mission processors | load | 270VDC | 25.0 | 30.0 | 6 |
| Displays and HMDS | load | 28VDC | 5.0 | 5.0 | 3 |
| Sensors | load | 270VDC | 15.0 | 18.0 | 5 |
| Electro-hydrostatic actuation | load | 270VDC | 20.0 | 50.0 | 2 |
| ECS and anti-ice | load | 270VDC | 15.0 | 25.0 | 4 |
| Payload gate and bay | load | 28VDC | 2.0 | 5.0 | 1 |
| Lighting and misc | load | 28VDC | 1.0 | 1.0 | 8 |

| Metric | Value |
| :--- | :--- |
| Generation | 180.0 kW |
| Continuous load | 143.0 kW |
| Continuous margin | 37.0 kW (20.6 %) |
| Peak load | 199.0 kW |
| Peak deficit | 19.0 kW |
| Shed plan | [{'load_id': 'LD-AESA', 'shed_kw': 65.0}] |
| Peak after shedding | 134.0 kW (margin 46.0 kW) |
| Converter losses | 14.38 kW |
| Emergency battery | 6.0 kWh, usable 5.1 kWh |
| Emergency endurance | 25.5 min at 12.0 kW |

## Converters, amplifiers and inverters

| Converter | Name | Input kW | Efficiency | Loss kW |
| :--- | :--- | :--- | :--- | :--- |
| CV-01 | Generator rectifier 270 V | 180.0 | 0.97 | 5.4 |
| CV-02 | 270/28 V DC/DC | 8.0 | 0.94 | 0.48 |
| CV-03 | AESA power supply | 60.0 | 0.9 | 6.0 |
| CV-04 | Actuation motor drives | 50.0 | 0.95 | 2.5 |

## Bus protection hysteresis

| Item | Name | Trip | Reset | Hysteresis |
| :--- | :--- | :--- | :--- | :--- |
| BP-01 | 270 V bus overvoltage | 300.0 | 290.0 | 10.0 V |
| BP-02 | 270 V bus undervoltage | 200.0 | 210.0 | 10.0 V |
| BP-03 | 270 V bus overcurrent | 600.0 | 500.0 | 100.0 A |
| BP-04 | 28 V bus overvoltage | 32.0 | 30.0 | 2.0 V |
| BP-05 | 28 V bus undervoltage | 18.0 | 20.0 | 2.0 V |
| BP-06 | Emergency battery low-voltage cutoff | 20.0 | 22.0 | 2.0 V |

## Limitations

No generator, rectifier, DC/DC, inverter, motor drive, battery or bus hardware exists. Efficiencies are design targets. No fault-injection, arc-fault, short-circuit, thermal or EMC test was executed.
