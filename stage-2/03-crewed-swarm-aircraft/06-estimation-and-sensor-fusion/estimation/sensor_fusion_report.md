# Sensor Fusion Report

- **Status:** Host-reference fusion architecture and seeded simulation.
- **Claim:** No certification or airworthiness claim.

## Sources

| Sensor | Rate | Use | Failure handling |
| :--- | :--- | :--- | :--- |
| IMU | 200 Hz | Propagation and rate | Stale/invalid rejected; covariance grows |
| GNSS/RTK | 10 Hz | Position update | Innovation gate; exclusion after 3 rejects |
| Baro altimeter | 50 Hz | Vertical reference (P7) | Cross-check with GNSS altitude |
| Magnetometer | 50 Hz | Heading aiding | Disturbance rejection |
| Air data | 50 Hz | Airspeed and AoA | Two-source voting required |
| AESA civil tracks | 10 Hz | Weather/obstacle/traffic | Mark invalid; DAA uses other sources |
| ADS-B/TCAS | 1 Hz | Cooperative traffic | Awareness degraded on loss |
| Swarm datalink | 20 Hz | Member state/intent | Member marked lost; break-safe |

## Fusion rules

- Time-stamped, validity-flagged inputs only; invalid is never zero-filled.
- Innovation gating with consecutive-reject exclusion.
- Confidence index derived from the covariance and displayed to the crew.
- DAA and swarm outputs are advisory; the crew retains authority.

## Limitations

No real sensor data, calibration, replay or HIL. Noise is Gaussian and seeded.
