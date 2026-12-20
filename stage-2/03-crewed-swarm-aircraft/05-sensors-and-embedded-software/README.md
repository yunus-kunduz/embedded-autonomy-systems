# P5 - Sensors, Avionics, Embedded Software and CDR

- **Status:** Complete at host-reference firmware level (2026-12-20), revision P5-RevA
- **Overall:** `PASS_HOST_REFERENCE`
- **Status code:** `HOST_REFERENCE_FIRMWARE_ONLY_NOT_TARGET_BUILD`
- **Disposition:** `P5_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`
- **Claim status:** `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`
- **Release authority:** `NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE`

## Honesty boundary

All P5 outputs are host-reference firmware and architecture evidence only. No ARM target build, target timing measurement, HIL, bench, environmental chamber, EMC laboratory or flight test was used. No certification claim and no airworthiness claim is made, and operational release is not authorized.

## Scope boundary

The project is civil and unarmed. The payload gate remains the single fail-closed release path under crew authority, with no excluded interface or second release path.

## Verified results

| Area | Result |
| :--- | :--- |
| Host firmware | build PASS; tests PASS (404 checks); analyzer PASS; UBSan PASS |
| Coverage | 91.04 % lines / 78.26 % branch-taken (host only) |
| Stack | 64 B host reference |
| Rule scan | PASS; 0 forbidden; sole payload caller preserved |
| Target build | BLOCKED_NOT_EXECUTED |
| Scheduling | 8 tasks, 33.80 % budget, 66.20 % headroom |
| IPC | 6 messages, 44.48 kbit/s |
| Memory | 146 / 768 KiB, heap 0 KiB |
| Boundary | 10/10 checks, 0 forbidden hits |

## Contents

- `firmware/` - C11 host-reference firmware, tests, target HAL intent and host verification report
- `architecture/` - firmware architecture, sensor suite and dual-processor IPC
- `electronics/pcb_design_intent.md`
- `data/` - parameters, results, task/IPC/memory/sensor/traceability tables, boundary and provenance
- `cdr_input/p5_cdr_checklist.md`

## Reproduce

```bash
cd stage-2/03-crewed-swarm-aircraft
python3 05-sensors-and-embedded-software/firmware/scripts/run_host_checks.py
python3 05-sensors-and-embedded-software/analysis/run_p5_analysis.py
python3 11-configuration-and-toolchain/scripts/validate_embedded.py
python3 -m pytest 11-configuration-and-toolchain/tests/test_embedded.py -q
```

## Limitations and external actions

Target build/timing, HIL, bench, environmental, EMC, cryptographic validation, independent review and flight test are external actions. DAL assignments are proposals and the certification basis is open.
