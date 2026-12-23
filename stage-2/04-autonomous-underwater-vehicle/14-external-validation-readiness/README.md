# P12 - External Validation Readiness

External-validation readiness package for the industrial survey AUV: a complete campaign plan,
toolchain plan, security roadmap, regulatory tracker, ten readiness gates and the PRR input.
Everything here is **planned only**: no campaign has been executed and external evidence is
`NONE`.

The PRR recommendation is `PRR_NOT_READY_EXTERNAL_EXECUTION_REQUIRED`. Release is not
authorized, and no certification, class approval, seaworthiness or operational release is
claimed.

## Layout

| Path | Content |
| :--- | :--- |
| `analysis/run_p12_analysis.py` | Deterministic generator; exits non-zero when a check fails. |
| `data/p12_parameters.json` | Policy flags, input paths, expected counts, facilities, boundary tokens. |
| `data/p12_campaign_plan.csv` | 21 campaigns: 9 P9 physical cards + 12 external campaigns. |
| `data/p12_toolchain_plan.csv` | 11 toolchain and qualification items. |
| `data/p12_security_roadmap.csv` | 18 STRIDE threats + crypto validation, secure boot, SBOM provenance, penetration test. |
| `data/p12_regulatory_tracker.csv` | 21 P10 compliance items + partner, insurance 2, authority 2, legal, operations, independent review. |
| `data/p12_readiness_gates.csv` | 10 gates, all `BLOCKED_EXTERNAL`. |
| `data/p12_results.json` | Full results and the check list. |
| `data/p12_provenance.json` | Hashes of parameters, script, inputs and outputs. |
| `readiness/p12_prr_input.md` | PRR input with the gate table and top residual risks. |
| `verification/p12_readiness_report.md` | Human-readable readiness report. |

## Run

```bash
cd 14-external-validation-readiness
python3 analysis/run_p12_analysis.py
ruff check --line-length 100 analysis/run_p12_analysis.py
mypy --strict analysis/run_p12_analysis.py
```

## Coverage

- **Campaigns (21).** One campaign per P9 physical `NOT_EXECUTED` card (hydrostatic pressure,
  leak, pool, sea trial, EMC, battery abuse, vibration, HIL, launch recovery) plus external
  campaigns for the pressure test house, pool, sea trial support vessel, EMC laboratory,
  battery abuse laboratory, vibration laboratory, HIL rig, cryptographic validation, supplier
  audit, authority contact, insurance survey and human factors. Every campaign is
  `PLANNED_NOT_EXECUTED` with a facility, article `TBD`, procedure, pass and abort criteria and
  a blocking reason.
- **Toolchain (11).** Pressure chamber, pool, sea vessel, EMC, battery abuse, vibration, HIL,
  target ARM toolchain, crypto laboratory, DO-330 style qualification and FEA. None is
  qualified.
- **Security (22).** Every P10 STRIDE threat is carried, including the 7 residual HIGH ones,
  plus cryptographic validation, secure boot, SBOM provenance and a penetration test. Zero
  implemented.
- **Regulatory (29).** Every P10 compliance item plus partner, two insurance actions, two
  authority actions, legal, operations and independent review. Zero completed.
- **Gates (10).** Each gate requires campaigns and actions and shows 0 executed and 0 closed;
  all are `BLOCKED_EXTERNAL`.
- **Boundary (12).** Card coverage, zero execution, blocked gates, PRR readiness, claim scope,
  single payload path, local-gate-only release authority, threat coverage, compliance coverage,
  toolchain presence, forbidden identifiers and external evidence.

## Known limitations

- The plan is not evidence: facility availability, laboratory accreditation, supplier
  participation and authority approval are unconfirmed.
- Residual HIGH risks stay open until the corresponding campaigns and actions are executed and
  independently reviewed.
- Host-reference analysis cannot substitute for physical test, crypto validation or supplier
  audit.
