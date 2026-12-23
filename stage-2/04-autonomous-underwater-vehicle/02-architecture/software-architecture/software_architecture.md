# Software Architecture

- **Baseline:** P2-RevA
- **Status:** Reference architecture; target build `BLOCKED_NOT_EXECUTED`.

## Layers

| Layer | Content | Runtime |
| :--- | :--- | :--- |
| Drivers / BSP | IMU, DVL, pressure, thruster, GNSS, power, leak | Embedded C |
| Real-time services | Control, allocation, navigation, safety, diagnostics, logger | FreeRTOS on STM32 |
| Mission services | ROS 2, perception, path planning, mission manager | Embedded Linux on mission computer |
| Ground station | Operator UI, telemetry, approval | Qt / Python |
| Test and analysis | Python, MATLAB/Simulink-compatible models | Host |

## Task plan (reference)

| Task | Rate | Priority |
| :--- | :--- | :--- |
| SafetyMonitorTask | 500 Hz | Critical |
| IMUAcquisitionTask | 1000 Hz | Very high |
| AttitudeControlTask | 400 Hz | Very high |
| MotorControlTask | 200 Hz | Very high |
| SensorFusionTask | 200 Hz | High |
| DepthControlTask | 100 Hz | High |
| CANCommunicationTask | event | High |
| PressureSensorTask | 50 Hz | High |
| VelocityControlTask | 50 Hz | High |
| DVLTask | sensor-driven | Medium |
| PowerManagementTask | 20 Hz | Medium |
| HealthMonitoringTask | 10 Hz | Medium |
| TelemetryTask | 10 Hz | Medium |
| DataLoggerTask | asynchronous | Low |
| DiagnosticsTask | 1 Hz | Low |

## Timing policy

CPU utilisation `U = Σ(Ci/Ti)`. The reference example is 26 %; that alone does not prove schedulability. Response time, deadline misses, interrupt latency, priority inversion, stack usage and DMA/cache coherency must be measured on the target.

## Partition and authority

- Mission computer: advisory, no actuator or release authority.
- Real-time controller: control and the single payload gate.
- Safety MCU: independent inhibit and ascent.
- RTOS mechanisms: notifications, queues, semaphores, mutexes, event groups, timers, stream buffers, static allocation, stack-overflow detection and watchdog supervision.

## Swarm

The swarm adapter `08-mission-and-swarm/swarm/auv_link.py` uses the shared `swarm-core` contract. It runs at task level, not in the control loop.
