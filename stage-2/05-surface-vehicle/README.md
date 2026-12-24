# P8 - Mission Autonomy, Swarm, Crew Station and Payload (USV)

- **Status:** Complete at host-reference simulation level (2026-12-23), revision P8-RevA
- **Overall:** `PASS_HOST_REFERENCE`
- **Status code:** `HOST_REFERENCE_SIMULATION_ONLY_NOT_TESTED`
- **Disposition:** `P8_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`
- **Claim status:** `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`
- **Release authority:** `NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE`

## Honesty boundary

All P8 outputs are host-reference models and documents only. No hull, sea trial, class certification, EMC chamber or battery-abuse test was used; all physical campaigns are NOT_EXECUTED. No certification, no airworthiness and no seaworthiness claim is made.

## Scope boundary

The project is civil and unarmed. The payload gate is the single fail-closed release path under crew authority; the swarm has no release authority; no excluded interface or second release path exists.

## Verified results

| Area | Result |
| :--- | :--- |
| Payload gate | 15 cases, 15 PASS / 0 FAIL; negatives denied True |
| Authority | 3 modes; two-step True; countdown 30 s; default DENY |
| Datalink | 6 messages, 24.26 kbit/s; duty True; EIRP True; crypto validation False |
| SBOM | 10 components; supplier-qualified 0; reference only |
| Boundary | 10/10 checks; 0 forbidden hits |

## Contents

- `analysis/run_p8_analysis.py` - deterministic models and report generator
- `swarm/`, `mission/`, `crew-station/` - reports and models
- `verification/p8_exit_checklist.md`
- `data/` - parameters, results, payload/authority/link/SBOM/traceability tables, boundary and provenance
- `plots/` - 2 SVG plots

## Reproduce

```bash
cd stage-2/05-surface-vehicle
python3 08-mission-autonomy-and-crew-station/analysis/run_p8_analysis.py
python3 11-configuration-and-toolchain/scripts/validate_mission.py
python3 -m pytest 11-configuration-and-toolchain/tests 08-mission-and-swarm/tests -q
```

## Limitations and external actions

Hull construction, sea trials, class certification, EMC chamber and battery-abuse campaigns are external actions. The certification basis and class rules are open.
