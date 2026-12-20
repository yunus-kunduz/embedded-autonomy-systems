# P8 - Mission Autonomy, Swarm, Crew Station and Payload

- **Status:** Complete at host-reference simulation level (2026-12-20), revision P8-RevA
- **Overall:** `PASS_HOST_REFERENCE`
- **Status code:** `HOST_REFERENCE_SIMULATION_ONLY_NOT_TESTED`
- **Disposition:** `P8_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`
- **Claim status:** `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`
- **Release authority:** `NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE`

## Honesty boundary

All P8 outputs are host-reference models and documents only. No cockpit mock-up, human-factors trial, HIL, bench, environmental chamber, EMC laboratory or flight test was used; all physical campaigns are NOT_EXECUTED. No certification claim and no airworthiness claim is made.

## Scope boundary

The project is civil and unarmed. The payload gate is the single fail-closed release path under crew authority; the swarm has no release authority; no excluded interface or second release path exists.

## Verified results

| Area | Result |
| :--- | :--- |
| Swarm | 6 scenarios, min separation 50.0 m (limit 50.0 m), break-safe 1, crew approval required everywhere |
| Payload gate | 22 cases, 22 PASS / 0 FAIL; negatives denied True |
| Authority | 4 modes; two-step approval True; countdown 30 s; default DENY |
| Datalink | 6 messages, 24.26 kbit/s; duty True; EIRP True; crypto validation False |
| Cockpit | 12 controls; max reach 650 mm; critical physical True |
| SBOM | 10 components; supplier-qualified 0; reference only |
| Boundary | 10/10 checks; 0 forbidden hits |

## Contents

- `analysis/run_p8_analysis.py` - deterministic models and report generator
- `swarm/`, `comms/`, `crew_station/`, `payload/`, `security/` - reports
- `verification/p8_exit_checklist.md`
- `data/` - parameters, results, swarm/payload/authority/link/cockpit/SBOM/traceability tables, boundary and provenance
- `plots/` - 3 SVG plots

## Reproduce

```bash
cd stage-2/03-crewed-swarm-aircraft
python3 08-mission-autonomy-and-crew-station/analysis/run_p8_analysis.py
python3 11-configuration-and-toolchain/scripts/validate_mission.py
python3 -m pytest 11-configuration-and-toolchain/tests/test_mission.py -q
```

## Limitations and external actions

Human-factors trials, cryptographic validation, SBOM supplier qualification, HIL, Iron Bird, chamber, EMC and flight campaigns are external actions. The certification basis and DAL are open.
