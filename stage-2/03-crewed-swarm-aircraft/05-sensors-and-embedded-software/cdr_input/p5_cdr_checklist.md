# P5 CDR Input Checklist

- **Decision:** CDR input ready at host-reference level with open actions; CDR itself is not held.

| # | Criterion | Status |
| :--- | :--- | :--- |
| 1 | Requirements traced to partitions | PASS |
| 2 | DAL allocation proposed | PASS (proposed) |
| 3 | Scheduling and utilisation | PASS (33.80 % budget) |
| 4 | IPC contract with timeouts | PASS |
| 5 | Memory map, no heap | PASS (heap 0 KiB) |
| 6 | Sensor suite and operating states | PASS |
| 7 | Host build/tests/analyzer/UBSan/coverage | PASS (91.04 % lines) |
| 8 | Rule scan and sole payload energy caller | PASS |
| 9 | Stack usage measured on host | PASS (64 B) |
| 10 | Target build and timing | OPEN - BLOCKED_NOT_EXECUTED |
| 11 | PCB/EDA and hardware | OPEN - design intent only |
| 12 | HIL/bench/environmental/EMC/flight | OPEN - not executed |
| 13 | Independent review and certification basis | OPEN |

Boundary checks: 10/10 passed, 0 forbidden hits.

## Limitations

No target build, target timing, HIL, hardware, chamber, EMC or flight test exists. DAL assignments are proposals and the certification basis is open.
