# P9 - Verification and Validation

Verification and validation evidence set for the industrial survey AUV
(`stage-2/04-autonomous-underwater-vehicle`). The module wraps the committed
phase evidence read-only, builds a seeded reduced-order Monte Carlo screening,
and defines the host and physical test cards. It is the P9 entry of the V-model
and it feeds requirement traceability and the test readiness review.

## Purpose

- Re-assert the key P3/P4/P6/P7 results through MIL wrappers that keep the
  original check IDs, without re-simulating those phases.
- Capture the P5 host firmware result as SIL rows.
- Screen mission outcomes under randomized current, DVL dropout, initial energy
  and leak faults with a seeded, reduced-order 2-D simulation.
- Define test cards for every evidence need, including the physical procedures
  that are **NOT_EXECUTED** at this baseline.
- Map all 24 SYS, 18 SWR and 12 SAF requirements to at least one card, keeping
  closure **OPEN**.
- Enforce the scope boundary: a single payload gate path, zero physical
  execution, no certification or seaworthiness claim and an all-false release
  manifest.

## Method

| Layer | Source | What P9 does |
| :--- | :--- | :--- |
| MIL | `03-mechanical-and-hydrodynamics/data/p3_results.json`, `04-power-and-energy/data/p4_results.json`, `06-navigation-and-fusion/data/p6_results.json`, `07-guidance-and-control/data/p7_results.json` | Reads the committed matrices read-only, recomputes each key value independently (pressure, drag, energy margin, ESKF percentage, control errors, allocation rank) and compares with the source check preserved. |
| SIL | `05-embedded-control/firmware/reports/host_verification.md` | Parses host build `PASS`, 57 checks, 0 failures, UBSan active and target build `BLOCKED_NOT_EXECUTED`. |
| MC | P3/P4/P6 derived power, drift and ascent-energy terms | Runs 500 seeded trials of a 2-D survey mission; every trial must end in a documented safe outcome. |
| PHYSICAL | Procedures only | Nine cards (pressure, leak, pool, sea trial, EMC, battery abuse, vibration, HIL, launch/recovery) with blank execution records. |

The Monte Carlo is a **screening** tool. It uses a kinematic 2-D path, a
constant current per trial, a reduced-order energy model and a simplified
navigation-error model. A zero unsafe count does not bound the real failure
rate; the report gives the rule-of-three 95 % upper bound as a screening number
only. It is not a reliability or safety proof.

## Layout

```text
09-verification-and-validation/
├── README.md
├── analysis/
│   └── run_p9_analysis.py           # deterministic generator
├── data/
│   ├── p9_parameters.json          # inputs, ranges, requirement map, manifest
│   ├── p9_mil_results.csv          # generated
│   ├── p9_sil_results.csv          # generated
│   ├── p9_monte_carlo_summary.csv  # generated
│   ├── p9_requirement_coverage.csv # generated
│   ├── p9_test_cards.csv           # generated
│   ├── p9_scenario_matrix.csv      # generated
│   └── p9_results.json             # generated, includes the checks list
├── procedures/
│   └── p9_test_procedures.md       # generated host and physical procedures
└── verification/
    └── p9_verification_report.md   # generated report
```

## Run

```bash
cd 09-verification-and-validation
python3 analysis/run_p9_analysis.py    # exits 0 only if every required check passes
```

The script is deterministic: fixed seeds, no timestamps, hostname, platform or
git state in any output. It writes only inside this module.

## Test cards

- **Host-executed (9):** P3 pressure/strength, P3 drag, P4 energy, P4 BMS,
  P5 firmware, P6 ESKF, P6 dropout, P7 control, P7 allocation.
- **Physical, NOT_EXECUTED (9):** `HYDROSTATIC_PRESSURE`, `LEAK`, `POOL`,
  `SEA_TRIAL`, `EMC`, `BATTERY_ABUSE`, `VIBRATION`, `HIL`, `LAUNCH_RECOVERY`.

Physical execution fields (`executed_by`, `executed_at`, `location`) stay blank
and every physical result is `NOT_EXECUTED`. Executing any of them requires a
qualified facility, a safety review and a signed record.

## Honesty boundary

All evidence here is host-reference software or documentation. There is no
pressure-chamber, pool, sea, EMC, battery-abuse, vibration, HIL or
launch/recovery execution. Requirement closure stays OPEN. No certification,
class approval, seaworthiness or airworthiness claim is made, and the vehicle is
not released for operational use.

Civil, unarmed industrial-survey scope: no military content.
