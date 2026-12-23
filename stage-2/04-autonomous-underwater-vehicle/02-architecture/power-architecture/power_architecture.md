# Power Architecture

- **Baseline:** P2-RevA
- **Status:** Host-reference architecture only.

## Distribution tree

```text
48 V battery + BMS
  -> main fuse
  -> precharge + contactor
  -> power distribution
       -> motor rail / ESCs
       -> 24 V DC-DC  -> sonar, DVL
       -> 12 V DC-DC  -> camera, auxiliary
       -> 5 V / 3.3 V -> control electronics
  -> backup battery -> safety MCU -> emergency ascent, beacon, payload lock
```

## Boards

| Board | Function |
| :--- | :--- |
| Main Control Board | STM32 real-time control |
| Power Distribution Board | Distribution and protection |
| Battery Management Board | Cell monitoring, balancing, contactor |
| Safety Board | Independent leak/depth/thermal/enable/ascent |
| Sensor Interface Board | IMU, DVL, pressure, magnetometer, leak inputs |
| Communication Board | Galvanically isolated acoustic/RF interfaces |
| Thruster Interface Board | ESC command and feedback |
| Data Logger Board | Persistent critical records |
| Leak Detection Board | Compartment leak/humidity |

## Protection and sizing

- Precharge limits contactor inrush; the main fuse and contactor are coordinated with the 61 A peak current at minimum voltage.
- Cable sizing is computed in `04-power-and-energy/` (voltage drop <3 %, I²R loss, thermal rise).
- The emergency ascent reserve is excluded from the mission energy budget.
- BMS hard trips isolate the pack; the safety battery keeps ascent and beacon alive.

## Honesty

No battery abuse test, thermal chamber, EMC test or short-circuit test was executed. The 48 V architecture is a preliminary reference.
