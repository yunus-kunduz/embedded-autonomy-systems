# System Requirements (SYS)

- **Baseline:** P1, revision P1-RevA
- **Scope:** 24 system requirements in 9 categories for the industrial AUV.
- **Verification methods:** A analysis, I inspection, D demonstration, T test.
- No requirement below is verified by physical evidence at this baseline.

| ID | Requirement | Category | Verification |
| :--- | :--- | :--- | :--- |
| SYS-HUL-001 | The dry pressure hull shall survive 100 m design depth with a yield safety factor of at least 1.5 and a buckling factor of at least 2.0 in the documented closed-form analysis. | HUL | A, T |
| SYS-HUL-002 | Every dry compartment shall carry leak detection that reports to the independent safety MCU. | HUL | I, T |
| SYS-HUL-003 | The hull and penetrators shall be hydrostatically tested to 1.25 × design pressure before any wet operation. | HUL | T |
| SYS-HUL-004 | Sealing shall be maintained across the 0-40 °C operating range and the documented pressure cycles. | HUL | A, T |
| SYS-PRP-001 | The propulsion system shall provide at least 1.5 m/s cruise and 2.5 m/s maximum speed through water. | PRP | A, T |
| SYS-PRP-002 | Thruster allocation shall remain controllable after any single thruster failure or shall declare the degraded axes. | PRP | A, T |
| SYS-PRP-003 | Thrust commands shall be rate-limited and shall fall to a safe state on loss of the control loop or safety interlock. | PRP | A, T |
| SYS-PWR-001 | The main DC bus shall be 48 V nominal with a 40 Ah battery class and a 20 % energy reserve. | PWR | A, T |
| SYS-PWR-002 | The battery system shall provide at least 4 h of nominal mission energy including reserve and end-of-life capacity. | PWR | A, T |
| SYS-PWR-003 | The BMS shall isolate the pack on cell over/under-voltage, over-current, over-temperature or isolation fault. | PWR | A, T |
| SYS-NAV-001 | Navigation shall fuse IMU, DVL, pressure/depth and surface GNSS through an error-state Kalman filter. | NAV | A, T |
| SYS-NAV-002 | Navigation error shall remain below 0.5 % of travelled distance while DVL is available. | NAV | A, T |
| SYS-NAV-003 | The navigation solution shall report validity and uncertainty, and invalid data shall be isolated rather than used. | NAV | A, T |
| SYS-CTL-001 | Depth shall be controlled within ±0.10 m in steady state. | CTL | A, T |
| SYS-CTL-002 | Heading shall be controlled within ±2° in steady state. | CTL | A, T |
| SYS-SWM-001 | The vehicle shall operate as an `UNDERWATER_VEHICLE` member of the Stage 2 swarm contract. | SWM | A, T |
| SYS-SWM-002 | The vehicle shall accept a brain coordinate only after validating its own depth limit, geofence, energy and payload state. | SWM | A, T |
| SYS-SWM-003 | On swarm link loss the vehicle shall execute its own surface-and-beacon plan without waiting for the brain. | SWM | A, T |
| SYS-COM-001 | The vehicle shall support an acoustic modem for underwater command and telemetry with distance-related latency. | COM | A, T |
| SYS-COM-002 | The vehicle shall support RF/Wi-Fi for surface maintenance, data transfer and position reporting. | COM | A, T |
| SYS-PAY-001 | The vehicle shall carry up to 5 kg of non-hazardous civil payload. | PAY | A, I |
| SYS-PAY-002 | Any payload release shall pass through exactly one fail-closed gate with a physical arm state, an interlock set, operator approval and latch-out of a used cell. | PAY | A, T |
| SYS-SAF-001 | The vehicle shall provide an independent emergency ascent path that does not depend on the mission computer. | SAF | A, T |
| SYS-SAF-002 | An independent safety MCU with its own supply shall own leak, over-depth, over-temperature, motor-enable and emergency-ascent functions. | SAF | I, T |

## Requirement policy

- Every SYS is allocated to at least one SWR and at least one SAF in [traceability](../traceability/traceability.csv).
- Numeric targets are preliminary design goals; they are validated by analysis in P3-P7 and by physical test later.
- No requirement implies certification or class approval.
