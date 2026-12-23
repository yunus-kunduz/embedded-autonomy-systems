# P12 Campaign Dossiers

- Status: `PLANNED_NOT_EXECUTED` / `EXECUTION_BLOCKED_EXTERNAL`
- Campaigns: **29** planned, **0** executed
- P9 physical card coverage: **22/22**

## Campaign summary

| Category | Campaigns | Executed |
| :--- | :--- | :--- |
| BENCH | 5 | 0 |
| DROP | 3 | 0 |
| EMC | 3 | 0 |
| ENVIRONMENTAL | 4 | 0 |
| FIELD | 4 | 0 |
| FLIGHT | 2 | 0 |
| HIL | 4 | 0 |
| IRON_BIRD | 2 | 0 |
| PROPULSION | 1 | 0 |
| WIND_TUNNEL | 1 | 0 |

Every campaign requires a facility, a serialized article, calibrated instrumentation, a trained crew, a safety plan, insurance and approvals. None is in place, so no campaign can be executed at this baseline.

## Campaign dossiers

| Campaign | Category | Source | Requirements | Gate | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| CAM-SAF-004 | HIL | P9-SAF-004 | SAF-004 | RG-02 | PLANNED_NOT_EXECUTED |
| CAM-SAF-012 | BENCH | P9-SAF-012 | SAF-012 | RG-02 | PLANNED_NOT_EXECUTED |
| CAM-SAF-015 | ENVIRONMENTAL | P9-SAF-015 | SAF-015 | RG-03 | PLANNED_NOT_EXECUTED |
| CAM-SAF-017 | EMC | P9-SAF-017 | SAF-017 | RG-03 | PLANNED_NOT_EXECUTED |
| CAM-SAF-018 | DROP | P9-SAF-018 | SAF-018 | RG-04 | PLANNED_NOT_EXECUTED |
| CAM-SAF-019 | FIELD | P9-SAF-019 | SAF-019 | RG-05 | PLANNED_NOT_EXECUTED |
| CAM-SAF-022 | FLIGHT | P9-SAF-022 | SAF-022 | RG-04 | PLANNED_NOT_EXECUTED |
| CAM-SWR-COM-003 | IRON_BIRD | P9-SWR-COM-003 | SWR-COM-003 | RG-04 | PLANNED_NOT_EXECUTED |
| CAM-SWR-GNC-004 | HIL | P9-SWR-GNC-004 | SWR-GNC-004 | RG-02 | PLANNED_NOT_EXECUTED |
| CAM-SWR-HLT-002 | BENCH | P9-SWR-HLT-002 | SWR-HLT-002 | RG-02 | PLANNED_NOT_EXECUTED |
| CAM-SWR-PAY-003 | ENVIRONMENTAL | P9-SWR-PAY-003 | SWR-PAY-003 | RG-03 | PLANNED_NOT_EXECUTED |
| CAM-SWR-PRP-001 | EMC | P9-SWR-PRP-001 | SWR-PRP-001 | RG-03 | PLANNED_NOT_EXECUTED |
| CAM-SYS-COM-002 | DROP | P9-SYS-COM-002 | SYS-COM-002 | RG-04 | PLANNED_NOT_EXECUTED |
| CAM-SYS-ENV-001 | FIELD | P9-SYS-ENV-001 | SYS-ENV-001 | RG-05 | PLANNED_NOT_EXECUTED |
| CAM-SYS-GNC-004 | FLIGHT | P9-SYS-GNC-004 | SYS-GNC-004 | RG-04 | PLANNED_NOT_EXECUTED |
| CAM-SYS-HMI-003 | IRON_BIRD | P9-SYS-HMI-003 | SYS-HMI-003 | RG-04 | PLANNED_NOT_EXECUTED |
| CAM-SYS-NAV-001 | HIL | P9-SYS-NAV-001 | SYS-NAV-001 | RG-02 | PLANNED_NOT_EXECUTED |
| CAM-SYS-PLT-003 | BENCH | P9-SYS-PLT-003 | SYS-PLT-003 | RG-02 | PLANNED_NOT_EXECUTED |
| CAM-SYS-PLT-004 | ENVIRONMENTAL | P9-SYS-PLT-004 | SYS-PLT-004 | RG-03 | PLANNED_NOT_EXECUTED |
| CAM-SYS-PLT-006 | EMC | P9-SYS-PLT-006 | SYS-PLT-006 | RG-03 | PLANNED_NOT_EXECUTED |
| CAM-SYS-PRP-001 | DROP | P9-SYS-PRP-001 | SYS-PRP-001 | RG-04 | PLANNED_NOT_EXECUTED |
| CAM-SYS-PRP-002 | FIELD | P9-SYS-PRP-002 | SYS-PRP-002 | RG-05 | PLANNED_NOT_EXECUTED |
| CAM-EXT-HIL-01 | HIL | EXT-HIL-INTEGRATION | SYS-PLT-003;SYS-NAV-001;SWR-PAY-003 | RG-02 | PLANNED_NOT_EXECUTED |
| CAM-EXT-BENCH-01 | BENCH | EXT-SECURE-BOOT-BENCH | SWR-SEC-001;SWR-SEC-002 | RG-07 | PLANNED_NOT_EXECUTED |
| CAM-EXT-BENCH-02 | BENCH | EXT-PAYLOAD-GATE-BENCH | SAF-006;SAF-007;SWR-PAY-001;SWR-PAY-002 | RG-02 | PLANNED_NOT_EXECUTED |
| CAM-EXT-FIELD-01 | FIELD | EXT-HUMAN-FACTORS | SYS-HMI-003 | RG-05 | PLANNED_NOT_EXECUTED |
| CAM-EXT-WT-01 | WIND_TUNNEL | EXT-WIND-TUNNEL | SYS-GNC-004;SWR-GNC-004 | RG-04 | PLANNED_NOT_EXECUTED |
| CAM-EXT-ENG-01 | PROPULSION | EXT-ENGINE-CELL | SYS-PRP-001;SWR-PRP-001 | RG-04 | PLANNED_NOT_EXECUTED |
| CAM-EXT-FUEL-01 | ENVIRONMENTAL | EXT-FUEL-RIG | SYS-PRP-002 | RG-03 | PLANNED_NOT_EXECUTED |

Each dossier in `data/p12_campaign_plan.csv` records the facility class, article serial (TBD), instrumentation, procedure reference, approvals, preconditions, pass and abort criteria, data package, gate and blocking reason.

## Honesty

Planning dossiers only: no campaign was executed and no physical evidence exists. Host-reference results are never labelled as physical evidence. No certification or airworthiness claim is made.
