# Firmware Architecture

- **Status:** Host-reference C11 baseline; target build `BLOCKED_NOT_EXECUTED`.
- **Claim:** No certification or airworthiness claim.

## Partitions and DAL allocation

| Partition | Function | DAL (proposed) |
| :--- | :--- | :--- |
| PART-FC-01 | Flight-control laws and envelope protection | A |
| PART-FC-02 | Actuator command/monitor and ACE interface | A |
| PART-FC-03 | Air-data voting and redundancy management | A |
| PART-ENG-01 | Engine/energy monitoring and limits | A |
| PART-PG-01 | Payload gate state machine and interlocks | B |
| PART-DAA-01 | Traffic/obstacle avoidance guidance | B |
| PART-HMI-01 | Crew displays, alerts and audio | B |
| PART-MSN-01 | Mission management and swarm advisory | C |
| PART-SWM-01 | Formation management and datalink | C |
| PART-EST-01 | Sensor fusion and confidence index | B |
| PART-HLT-01 | Health monitoring, BIT and logging | C |
| PART-SEC-01 | Secure boot/update, key handling, tamper response | B |

## Scheduling

- 8 tasks; total WCET utilisation **19.78 %**, budget utilisation **33.80 %**, headroom **66.20 %**.
- Minimum per-task headroom: **60 us**; all tasks within budget: **True**.

## Fault handling

- The independent watchdog detects a frozen processor or missed heartbeat and sets a safe-state flag consumed by the payload gate, which de-energises the release rail and cell drivers.
- The payload gate is the sole software caller of latch and cell energy; no other partition can request payload energy.
- Invalid or stale data is marked invalid and never replaced by a plausible value.

## Verification

- Host build: **PASS**; tests: **PASS** (404 checks, 0 failures); analyzer: **PASS**; UBSan: **PASS**; coverage: **91.04 % lines / 78.26 % branch-taken**; stack max **64 B**; target build **BLOCKED_NOT_EXECUTED**.
- No target build, HIL, bench, environmental, EMC or flight evidence exists.
