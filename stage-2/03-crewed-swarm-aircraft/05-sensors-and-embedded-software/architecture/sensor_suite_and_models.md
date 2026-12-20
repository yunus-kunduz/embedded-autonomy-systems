# Sensor Suite and Models

- **Status:** Architecture and model definition only; no sensor hardware or real data.
- **Claim:** No certification or airworthiness claim.

## Sensor suite

| Sensor | Channels | Rate Hz | Range | Failure mode | Fusion role |
| :--- | :--- | :--- | :--- | :--- | :--- |
| IMU | 3-axis accel/gyro | 200 | ±16 g, ±2000 dps | stuck, stale, bias | attitude and rate |
| GNSS/RTK | position/velocity | 10 | global | spoof, jam, multipath | position |
| Air data | pitot/static/AoA | 50 | 0-1200 kt | blockage, ice | altitude and airspeed |
| Baro altimeter | static pressure | 50 | -1000..60000 ft | offset, stale | altitude |
| Radar altimeter | range | 20 | 0-5000 ft | loss, false lock | low-altitude altitude |
| Magnetometer | 3-axis field | 50 | ±1000 mG | disturbance | heading |
| LiDAR | range/point cloud | 20 | 0.1-300 m | blind, misalign | obstacle and terrain |
| Camera EO/IR | imagery | 30 | scene | occlusion, glare | visual cue and DAA |
| X-band AESA | tracks/weather | 10 | civil modes | degraded, blind | weather, obstacle and traffic |
| ADS-B/TCAS | traffic | 1 | cooperative | loss | traffic awareness |
| Swarm datalink | member state/intent | 20 | line of sight | jam, auth fail | swarm state |
| Payload sensors | lock/mass/confirm | 50 | per cell | stuck, mismatch | payload state |

## Operating states

Each sensor reports INIT, VALID, DEGRADED, STALE or FAULT with a timestamp and validity flag. Consumers reject STALE/FAULT data. Two or more independent sources are required for air data.

## Fusion concept (P6)

- Attitude/rate: IMU with magnetometer and air-data aiding.
- Position: GNSS/RTK with inertial dead-reckoning and visual/ranging updates.
- Integrity: innovation monitoring, fault isolation and a confidence index.
- DAA: LiDAR, camera and AESA civil tracks (traffic via ADS-B/TCAS).
