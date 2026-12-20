# Thermal Analysis Report

- **Method:** steady-state lumped node energy balance, Q = m·cp·ΔT, with the fuel heat sink driven by the computed cruise fuel flow.

## Nodes

| Node | Name | Heat kW | Flow kg/s | Inlet C | Outlet C | Limit C | Margin K | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TM-01 | AESA cold plate | 51.0 | 2.0 | 20.0 | 27.29 | 60.0 | 32.71 | PASS |
| TM-02 | Mission avionics | 24.0 | 1.5 | 25.0 | 29.71 | 70.0 | 40.29 | PASS |
| TM-03 | Display electronics | 5.0 | 0.5 | 25.0 | 27.94 | 70.0 | 42.06 | PASS |
| TM-04 | Generator and rectifier | 5.4 | 1.0 | 30.0 | 31.59 | 90.0 | 58.41 | PASS |
| TM-05 | Actuation drive | 2.5 | 0.8 | 35.0 | 35.92 | 90.0 | 54.08 | PASS |
| TM-06 | Fuel heat sink | 105.9 | 1.0289 | 15.0 | 66.46 | 60.0 | -6.46 | FAIL_OPEN_ACTION |
| TM-07 | ECS bleed | 15.0 | 0.6 | 30.0 | 54.88 | 80.0 | 25.12 | PASS |
| TM-08 | Payload bay thermal | 3.0 | 0.3 | 30.0 | 39.95 | 80.0 | 40.05 | PASS |

Component heat load: **105.9 kW**; nodes passing: **7/8**; failed: ['TM-06']; minimum margin: **-6.46 K**.

## Limitations

No thermal chamber, IR survey, coolant loop, heat-exchanger test or CFD exists. The model is a lumped energy balance with assumed flows and cp values, not a validated thermal design.
