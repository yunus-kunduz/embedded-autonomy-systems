# P6 — ESKF (Error-State Kalman Filter)

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P6 — Navigation & Fusion  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** ESKF algorithm and C code structure  
**Honesty boundary:** Host-reference planning only.

---

## 1. Purpose

ESKF design for Project 05 USV. Defines the 12–15 state error-state Kalman filter fusing IMU, RTK-GNSS, compass, and speed log for surface navigation.

---

## 2. ESKF state vector

| State index | State | Description |
|---|---|---|
| 0–2 | Position error | δx, δy, δz (m) in LOCAL_NED |
| 3–5 | Velocity error | δvx, δvy, δvz (m/s) |
| 6–8 | Attitude error | δφ, δθ, δψ (rad) — small-angle |
| 9–11 | Accelerometer bias | δba_x, δba_y, δba_z (m/s²) |
| 12–14 | Gyro bias | δbg_x, δbg_y, δbg_z (rad/s) |
| 15 (optional) | Compass bias | δψ_compass (rad) |

**Total:** 12–15 states depending on compass bias inclusion.

---

## 3. Processing pipeline (algorithm)

```
1. IMU prediction (high rate, 100–1000 Hz):
   - Integrate accelerometer and gyroscope measurements
   - Propagate state and covariance
   - Add process noise

2. GNSS/RTK update (low rate, 1–10 Hz):
   - Receive position fix from RTK-GNSS
   - Compute innovation (measured - predicted)
   - Update state and covariance via Kalman gain

3. Compass integration:
   - Absolute yaw reference from electronic compass
   - Bound attitude drift

4. Error-state feedback:
   - Fold corrected error state back into nominal state
   - Reset error state to zero
   - Continue prediction
```

---

## 4. C code structure

| File | Purpose |
|---|---|
| `eskf.h` | State vector struct, function declarations, constants |
| `eskf.c` | Core ESKF implementation (predict, update, feedback) |
| `matrix.c` / `matrix.h` | Matrix operations (multiply, transpose, inverse, Cholesky) |
| `quaternion.c` / `quaternion.h` | Attitude representation and small-angle conversions |
| `port_stm32h743.c` | STM32H743-specific port (timers, interrupts, DMA) |
| `eskf_config.h` | Tunable parameters (noise covariances, update rates) |

---

## 5. Hardware requirements

| Attribute | Baseline value | Notes |
|---|---|---|
| MCU | STM32H743 (Cortex-M7, 480 MHz, FPU) | Sufficient for 12–15 state ESKF at 100 Hz |
| RAM | < 100 KB | ESKF matrix operations |
| Flash | < 256 KB | Code and configuration |
| Update rate | 100 Hz | Control loop synchronized |
| Float FPU | Hardware FPU required | Fast matrix multiplications |

---

## 6. Sensor interfaces

| Sensor | Interface | Rate | Role |
|---|---|---|---|
| IMU (9-DOF) | SPI / I2C / UART | 100–1000 Hz | Angular rate, acceleration |
| RTK-GNSS | UART (NMEA/UBX) | 1–10 Hz | Absolute position fix |
| Electronic compass | I2C / UART | 1–10 Hz | Absolute yaw reference |
| Speed log | Serial / Ethernet | 1–10 Hz | Speed over ground/water |

---

## 7. Time synchronization

- **PPS (Pulse Per Second)** from GNSS synchronizes all sensors.
- Timestamps on all sensor measurements for multi-rate fusion.
- IMU and GNSS measurements aligned to common time base.

---

## 8. Out of scope (ESKF)

- No real GNSS receiver; simulation only.
- No RTK base station; corrections simulated.
- No physical sensor calibration data.

---

**Honesty boundary:** ESKF design is host-reference only. No physical sensor fusion tested.