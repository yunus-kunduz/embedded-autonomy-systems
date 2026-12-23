# Interface Control Document (ICD) - logical interfaces

- **Baseline:** P2-RevA
- **Status:** Host-reference definition only; no harness or hardware exists.

| Signal | Source → Destination | Type | Units / range | Rate | Fail-safe action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `depth_pressure_a/b` | Pressure sensors → RT controller, safety MCU | analog/SPI | 0-20 bar | 50 Hz | Invalid → ascent command |
| `imu_accel_gyro` | IMU 1/2 → RT controller, nav | SPI | ±16 g, ±2000 °/s | 1 kHz | Stale → nav invalid, hold |
| `dvl_velocity` | DVL → nav | RS485 | ±5 m/s | 5 Hz | Dropout → uncertainty grows |
| `mag_field` | Magnetometer → nav | I2C | ±50 mT | 50 Hz | Reject, use gyro |
| `gnss_fix` | GNSS → nav | UART | surface only | 5 Hz | Ignore underwater |
| `altimeter_range` | Altimeter → mission computer | RS485 | 0.2-50 m | 10 Hz | Terrain tasks suspended |
| `sonar_frame` | Forward sonar → mission computer | Ethernet | raw frame | 5 Hz | Obstacle warning only |
| `leak_detect[1..n]` | Leak sensors → safety MCU | GPIO | dry/wet | 100 Hz | Wet → motor disable + ascent |
| `humidity[1..n]` | Humidity sensors → safety MCU | I2C | 0-100 % | 1 Hz | Warning |
| `batt_voltage` | BMS → power controller | CAN FD | 30-60 V | 10 Hz | Under/over → isolate |
| `batt_current` | BMS → power controller | CAN FD | ±80 A | 10 Hz | Over-current → isolate |
| `cell_temp` | BMS → power controller | CAN FD | -20-80 °C | 2 Hz | Over-temp → disconnect |
| `motor_enable` | Safety MCU → thruster interface | GPIO | enable/disable | event | Default disable |
| `thruster_cmd[1..8]` | RT controller → ESC | CAN FD | -100..100 % | 100 Hz | Timeout → 0 |
| `thruster_fb[1..8]` | ESC → RT controller | CAN FD | rpm, current | 50 Hz | Reject faulty thruster |
| `ascent_cmd` | Safety MCU → ascent actuator | GPIO | fire/normal | event | Independent of processors |
| `payload_arm` | Custody panel → gate controller | GPIO (guarded) | safe/armed | event | Default safe |
| `payload_release` | Gate controller → release actuator | GPIO | one-shot | event | Latch-out after use |
| `payload_inhibit` | Operator → gate controller | GPIO | inhibit/enable | event | Default inhibit |
| `acoustic_rx/tx` | Modem → mission computer | UART | frames | variable | Timeout → lost-link plan |
| `rf_wifi` | Surface module → mission computer | Ethernet | frames | variable | Location report only |
| `operator_cmd` | Ground station → mission computer | acoustic/RF | signed frames | variable | Reject if stale/invalid |
| `watchdog_kick` | RT controller → safety MCU | GPIO | pulse | 10 Hz | Miss → safe state <100 ms |
| `event_log` | All controllers → logger | SPI/QSPI | records | event | Persistent store |

## Interface rules

- Every interface has a power source, data direction, latency bound and fail-safe action.
- Safety-critical signals are independent of the mission computer.
- The payload release actuator has exactly one driver, in the gate controller.
