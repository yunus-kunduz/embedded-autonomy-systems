# P7 - Guidance, Navigation, Control and Fly-by-Wire

- **Status:** Complete at host-reference simulation level (2026-12-20), revision P7-RevA
- **Overall:** `PASS_HOST_REFERENCE`
- **Status code:** `HOST_REFERENCE_SIMULATION_ONLY_NOT_TESTED`
- **Disposition:** `P7_HOST_REFERENCE_BASELINE_COMPLETE_WITH_OPEN_ACTIONS`
- **Claim status:** `NO_CERTIFICATION_OR_AIRWORTHINESS_CLAIM`
- **Release authority:** `NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE`

## Honesty boundary

All P7 outputs are host-reference linear analysis only. No pilot-in-the-loop simulator, HIL, Iron Bird, chamber, EMC laboratory or flight test was used. No certification claim and no airworthiness claim is made.

## Scope boundary

The project is civil and unarmed. The payload gate remains the single fail-closed release path under crew authority, with no excluded interface or second release path.

## Verified results

| Area | Result |
| :--- | :--- |
| Stability margins | 6 loops: 5 GM pass, 5 PM pass; min GM 4.5 dB, min PM 23.84 deg |
| Envelope protection | 6/6 commands limited |
| Autopilot modes | 9 modes, 16 transition rows, 12/81 matrix cells allowed |
| Crew takeover | 3/4 pass; max 0.33 s vs 0.30 s |
| MATLAB models | 2 MATLAB/Octave-compatible scripts (recorded Octave execution) |
| PIL/HIL | 6 scenarios, all NOT_EXECUTED |
| Boundary | 10/10 checks, 0 forbidden hits |

## Contents

- `analysis/run_p7_analysis.py` - deterministic analysis and report generator
- `control/` - control-law, stability-margin, autopilot-mode and crew-takeover reports
- `matlab/` - MATLAB/Octave-compatible reference scripts and recorded output
- `verification/p7_exit_checklist.md`
- `data/` - parameters, results, margins/modes/transitions/protection/takeover/HIL/traceability tables, boundary and provenance
- `plots/` - 3 SVG plots

## Reproduce

```bash
cd stage-2/03-crewed-swarm-aircraft
python3 07-guidance-navigation-control/analysis/run_p7_analysis.py
python3 11-configuration-and-toolchain/scripts/validate_gnc.py
python3 -m pytest 11-configuration-and-toolchain/tests/test_gnc.py -q
```

## Limitations and external actions

PIL/HIL, Iron Bird, chamber, EMC and flight campaigns are external actions. The models are linear and the certification basis and DAL are open.
