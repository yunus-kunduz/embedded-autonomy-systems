# Software Architecture

- **Baseline:** P2 (2026-12-20)
- **Status:** Architecture concept only; no firmware baseline, target build, coverage or HIL evidence.
- **Related:** [Avionics architecture](../avionics-architecture/avionics_architecture.md), [State machines](../state-machines/state-machines.md), [ICD](../icd/icd.md)

## 1. Partitioning

Flight-critical and mission software are separated by an ARINC 653-style time and space partition on the FCCs and by process/memory isolation on the mission computer.

| Partition | Function | Host | Language | DAL (proposed) |
| :--- | :--- | :--- | :--- | :--- |
| PART-FC-01 | Flight-control laws, envelope protection | FCC | C11 (MISRA-aligned) | A |
| PART-FC-02 | Actuator command/monitor, ACE interface | FCC | C11 | A |
| PART-FC-03 | Air-data/inertial voting and redundancy management | FCC | C11 | A |
| PART-ENG-01 | Engine/energy monitoring and command limits | FCC/FADEC | C11 | A |
| PART-PG-01 | Payload gate state machine and interlocks | Payload MCU | C11 | B |
| PART-DAA-01 | Traffic/obstacle avoidance guidance | FCC/DAA | C11/C++ | B |
| PART-HMI-01 | Crew displays, alerts, audio | Mission computer/display | C++17 | B/C |
| PART-MSN-01 | Mission management and swarm task allocation (advisory) | Mission computer | C++17 | C |
| PART-SWM-01 | Formation management and datalink handling | Mission computer | C++17 | C |
| PART-EST-01 | Sensor fusion and confidence index | FCC/mission | C11/C++ | B |
| PART-HLT-01 | Health monitoring, BIT, logging | Multiple | C11/C++ | C |
| PART-SEC-01 | Secure boot/update, key handling, tamper response | Security module | C11 + Python tooling | B |

Python is used for reference models, analysis, validation and test tooling, never as the runtime for flight-critical functions. MATLAB-compatible `.m` models are used for control/estimation reference and are executed in Octave where native MATLAB is unavailable.

## 2. Scheduling and timing

- Fixed-rate cyclic executive: flight control 200 Hz, payload gate 50 Hz, mission 20 Hz, health 10 Hz, display 20 Hz.
- Deadline monitoring per partition; a missed deadline is escalated and may trigger a safe state.
- Independent hardware watchdog with a timeout shorter than the flight-critical safe-state budget.
- IPC is rate-limited and bounded; no dynamic memory allocation in DAL-A/B partitions.

## 3. Inter-processor communication

- Versioned frame: magic, version, message ID, source, length, sequence, timestamp, CRC-32, payload.
- Heartbeat and timeout per peer; invalid or stale frames mark the peer unavailable and the consumer degrades to a safe state.
- The mission processor is advisory: its loss must not remove crew control or the payload fail-closed state.

## 4. Payload gate software

- Single fail-closed state machine (see SM-PG-001) with physical safe/arm state, per-cell inventory, one-payload release, confirmation timeout and latched safe fault.
- The gate controller is the sole caller of latch and cell-driver energy interfaces. No other software partition may call them.
- Crew approval, site verification, envelope, inventory, authority and health interlocks are all required; any unknown or stale input is denial.
- Post-release inventory, mass/CG and energy update with cell latch-out.

## 5. Health, logging and diagnostics

- Built-in test (power-on, continuous, initiated) with fault codes and isolation.
- UTC-timestamped event and telemetry logging with configuration hash; critical events preserved in a crash-protected buffer.
- Maintenance interface with read-only diagnostics and authenticated configuration loading.

## 6. Security

- Secure boot chain from immutable root of trust to signed partitions; anti-rollback; A/B recovery.
- Per-device keys in a secure element/HSM where selected; key rotation/revocation; no plaintext key export.
- Tamper response zeroizes keys and safe-locks actuators without destructive action.
- Supplier binary/runtime audit and SBOM with signed provenance.

## 7. Verification concept

Host unit tests, static analysis, coverage, rule scans, partition timing analysis, payload-gate negative matrix, and SIL/HIL scenarios. Target execution is `BLOCKED_NOT_EXECUTED` until hardware and the ARM toolchain exist.

## 8. Limitations

No source code, build, test, coverage, static analysis or target evidence exists at P2. DAL assignments are proposals. The coding standard, toolchain qualification and independence requirements must be agreed for the certification basis.
