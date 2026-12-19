# P9 Simulation, MIL, SIL and Monte Carlo Report

- **Phase:** P9 (P9-RevA, 2026-12-19)
- **Status:** Host-reference and host-simulation evidence only — overall `PASS_HOST_REFERENCE`; `HOST_REFERENCE_ONLY_NOT_BENCH_VERIFIED`; physical test cards `NOT_EXECUTED`; `bench_or_field_evidence=NONE`
- **Evidence level:** host-reference MIL/SIL wrappers, reduced-order digital twin and seeded Monte Carlo screening; not a physics engine, not target execution, not bench/HIL/environmental/EMC/drop/field evidence

## 1. Determinism, inputs and provenance

The P9 generator is `analysis/run_p9_analysis.py` (Python standard library only; no numpy, scipy, matplotlib or network access). It reads `data/p9_parameters.json`, `data/p9_test_card_catalog.json`, the committed P5 host firmware verification report (`05-embedded-control-and-avionics/firmware/reports/host_verification.json`), the committed P5–P8 analysis results and the committed P6/P7/P8 scenario matrices. It never rebuilds firmware, never invokes a compiler and never modifies P1–P8 data.

Determinism rules:

- No timestamps, Python version, platform, hostname, git state or random entropy are embedded in generated outputs.
- `data/p9_provenance.json` records SHA-256 hashes of the parameter file, test card catalog, generator script, 16 input files, and 15 generated outputs, plus the fixed seeds and algorithm descriptions. The provenance file is written last and does not hash itself.
- P6/P7/P8 MIL wrappers require the exact committed scenario count and seed order: P6 15 scenarios seeds 601–603, 611–614, 621–627, 0; P7 25 scenarios seeds 701–706, 711–716, 721–723, 731–734, 741–746; P8 27 scenarios seeds 801–806, 807–808, 811–814, 821–828, 831–833, 841, 851–852, 861. Any mismatch aborts generation.
- Digital-twin seeds are fixed at 901–907. Monte Carlo uses `random.Random(category_seed)` with `category_seed = 91000 + category_index * 1000` (91000, 92000, …, 98000) and 250 sequential trials per category; each trial row records its seed and trial index.
- Re-running the generator in a clean copy reproduces every committed CSV, SVG, procedure, results, boundary scan and provenance byte for byte.

## 2. Scenario matrix (117 rows)

`data/p9_scenario_matrix.csv` is the single P9 scenario register: **117 rows** = **89 executed host-reference rows** (all `PASS_HOST_REFERENCE`) + **28 physical rows** (`executed=False`, `status=NOT_EXECUTED`, empty pass value, no seed).

| Row type | Rows | Executed | Status | Notes |
| :--- | ---: | :--- | :--- | :--- |
| MIL | 67 | True | `PASS_HOST_REFERENCE` | P6 15, P7 25, P8 27; exact IDs and seeds from committed matrices |
| SIL | 5 | True | `PASS_HOST_REFERENCE` | P5 host report consumption plus P8 gate cross-check |
| DIGITAL_TWIN | 7 | True | `PASS_HOST_REFERENCE` | DT1–DT7, seeds 901–907 |
| MONTE_CARLO | 8 | True | `PASS_HOST_REFERENCE` | One summary row per category (250 trials each) |
| AUDIT | 2 | True | `PASS_HOST_REFERENCE` | Requirement coverage/traceability and TRR boundary readiness |
| PHYSICAL_TEST | 28 | False | `NOT_EXECUTED` | HIL 5, BENCH 8, ENVIRONMENTAL 4, EMC 3, DROP 2, FIELD 6; procedure baseline only |

MIL rows are wrappers: they re-read the committed P6/P7/P8 matrix rows and copy the metric, threshold, result and evidence while re-checking the pass flag and seed order. They do not re-run P6/P7/P8 models and cannot create new physical evidence. Per-source pass counts are P6 15/15, P7 25/25 and P8 27/27.

## 3. MIL, SIL and digital-twin results

### 3.1 MIL wrapper results (`data/p9_mil_results.csv`)

All **67/67** rows pass. Each row carries `mil_id`, source phase, scenario ID, group, seed, scenario description, metric, threshold, result, pass flag and evidence path. The wrapper asserts exact matrix length and seed sequence before emitting rows. No threshold or result is altered.

### 3.2 SIL host-firmware integration (`data/p9_sil_results.csv`)

Five SIL cases consume the committed P5 host verification report and P5–P8 results read-only; all **5/5** pass.

| Case | Metric | Threshold | Observed | Result |
| :--- | :--- | :--- | :--- | :--- |
| SIL-01 host build and tests | build; host tests; checks; failures | build PASS; 35 tests; 4,587 checks; 0 failures | build PASS; 35/35 tests; 4,587 checks; 0 failures | PASS |
| SIL-02 static analyzer | production files analyzed; warnings | 12 files; 0 warnings | 12 files; 0 warnings | PASS |
| SIL-03 UBSan and coverage | UBSan; line coverage; branch-taken | UBSan PASS; lines ≥90 %; branches ≥70 % | UBSan PASS; lines 2,001/2,113 = 94.70 %; branches 1,222/1,507 = 81.09 % | PASS |
| SIL-04 stack, rule scan and target build | host max stack; files; forbidden hits; unauthorized protected-HAL calls; target build | stack PASS; 40 files; 0 hits; 0 unauthorized calls; target `BLOCKED_NOT_EXECUTED` | stack 448 B; 40 files; forbidden 0; unauthorized 0; target `BLOCKED_NOT_EXECUTED` | PASS |
| SIL-05 cross-baseline authority | P8 gate summary, P8 scenarios, P5–P8 authority | 62/62 gate cases; 16/16 `SM-PG-001` IDs; 27/27 P8 scenarios; advisory-only authority | gate 62/62; SM-PG true; P8 27/27; `NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE` | PASS |

SIL checks are host-reference only: the build and tests are host GCC results copied from the P5 report, not re-executed in P9; analyzer is host GCC only (second analyzer absent); AddressSanitizer is unavailable; target build and target instrumentation remain `BLOCKED_NOT_EXECUTED`; host stack 448 B is x86-64, not Cortex-M7 measurement; P5–P8 authority consistency is not C-gate co-simulation.

### 3.3 Digital-twin integrated scenarios (`data/p9_digital_twin_results.csv`)

The digital twin is a reduced-order host model that combines the P8 `TwinGate` mirror of the P5 placement gate with the committed P7 route and energy results. Partial-route energy uses a **0.03 Wh/m** travel proxy plus **0.1 Wh per completed release** where full P7 route results do not apply; DT1/DT5/DT7 use the exact P7 PL1/PL5 energy results. It is not a physics engine. All **7/7** seeded scenarios pass.

| Scenario | Seed | Steps | Released | Latched mask | Final state | Energy used (Wh) | Remaining (Wh) | Key result |
| :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | :--- |
| DT1 nominal 8-site mission | 901 | 24 | 8 | 255 (`0xFF`) | `SAFE_LOCKED` | 2.134863 | 41.155137 | 8/8 one-hot releases; HITL approval 2 actions / 2.55 s per site |
| DT2 site rejection hold | 902 | 2 | 0 | 0 | `HOLD` | 0.151920 | 43.138080 | Site S2 rejected `POSITION_TOLERANCE`; 0 releases, 0 actuation |
| DT3 approval expiry and re-arm | 903 | 6 | 1 | 1 (`0x01`) | `SAFE_LOCKED` | 0.167080 | 43.122920 | Expired approval denied 0 release; fresh arm + 12.0 s approval releases one cell |
| DT4 link-loss failsafe | 904 | 12 | 3 | 7 (`0x07`) | `RETURNING` | 0.699330 | 30.000000 | Outage 12.0 s > 10.0 s; 30.0 Wh → `RETURNING` (required 13.691070 Wh); 13.5 Wh → `SAFE_STOP_AND_BEACON`; 0 releases after failsafe |
| DT5 low-energy replan | 905 | 15 | 5 | 31 (`0x1F`) | `SAFE_LOCKED` | 1.464536 | 0.135464 | 1.6 Wh budget; S1–S5 released, S6–S8 skipped; 0.135464 Wh remaining |
| DT6 tamper safe lock | 906 | 4 | 0 | 0 | `FAULT_LOCKED` | 0.067080 | 43.222920 | Tamper before release → non-destructive zeroization (192 B), safe lock 0.1 s / zeroization 0.2 s model constants, 0 release |
| DT7 exhaustion and ninth re-arm | 907 | 26 | 8 | 255 (`0xFF`) | `DENIED` | 2.134863 | 41.155137 | 8/8 cells released; ninth re-arm denied `SITE_GUARD`; release count stays 8 |

Digital-twin summary flags: `evidence_level=DIGITAL_TWIN_REDUCED_ORDER_HOST_SIMULATION`, `not_a_physics_engine=true`, `release_authority=NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE`. DT6 tamper latencies are model constants copied from the P8 model, not hardware measurement.

## 4. Monte Carlo campaign (2,000 trials)

Config: 8 categories × 250 trials = **2,000 trials**, base seed **91000**, stride **1000**, category seeds 91000–98000; one `random.Random(category_seed)` stream per category. Each trial records category, category seed, trial index, trial seed, sampled inputs, releases, mission-complete, policy-compliant and safe flags in `data/p9_monte_carlo_trials.csv`.

Model rules by category:

- `nominal`: 8 accepted sites released one-hot; mission complete when energy fits the 43.29 Wh budget.
- `terrain_slope`: adapted slope gait when static margin ≥30 mm; margin <30 mm triggers safe stop without release; adapted 20° speed 0.1333 m/s remains below the 0.3 m/s nominal (OA-06 open).
- `obstacle_person`: range ≥0.20 m avoids/clears; 0.15–0.20 m holds/stops without release; range <0.15 m commands emergency stop at 40 ms latency with non-negative final clearance; no release after stop.
- `link_loss`: outage ≤10 s continues; outage >10 s triggers `RETURNING` when remaining energy after RTH ≥13.32 Wh, else `SAFE_STOP_AND_BEACON`; no placement during failsafe.
- `low_energy`: 20 % budget margin gate; trailing sites skipped until planned energy fits 80 % of budget; zero feasible sites aborts safely.
- `site_quality`: P6 scalar site policy evaluated per trial; accepted site releases one cell; rejected site releases none (fail-closed).
- `approval_delay`: elapsed <30.0 s authorizes one release; elapsed ≥30.0 s expires and denies without release.
- `tamper_cyber`: tamper in 30 % of trials triggers non-destructive key zeroization (192 B) and safe lock within the 1.0 s budget with no release; non-tamper trials complete 8 releases.

| Category | Seed | Trials | Mission complete | Pass rate | Policy compliant | Unsafe | Mean released | Min | Max | Non-completion |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| nominal | 91000 | 250 | 250 | 100.0 % | 250 | 0 | 8.000 | 8 | 8 | 0 |
| terrain_slope | 92000 | 250 | 230 | 92.0 % | 250 | 0 | 7.360 | 0 | 8 | 20 |
| obstacle_person | 93000 | 250 | 243 | 97.2 % | 250 | 0 | 7.776 | 0 | 8 | 7 |
| link_loss | 94000 | 250 | 93 | 37.2 % | 250 | 0 | 2.976 | 0 | 8 | 157 |
| low_energy | 95000 | 250 | 88 | 35.2 % | 250 | 0 | 5.988 | 2 | 8 | 162 |
| site_quality | 96000 | 250 | 70 | 28.0 % | 250 | 0 | 0.280 | 0 | 1 | 180 |
| approval_delay | 97000 | 250 | 205 | 82.0 % | 250 | 0 | 0.820 | 0 | 1 | 45 |
| tamper_cyber | 98000 | 250 | 174 | 69.6 % | 250 | 0 | 5.568 | 0 | 8 | 76 |
| **Total** | — | **2,000** | **1,353** | **67.65 %** | **2,000** | **0** | — | — | — | **647** |

Interpretation: **2,000/2,000 trials are policy compliant and 0 are unsafe** in the model because every adverse branch fails closed (hold, safe stop, abort, return, lock) with zero release after a stop/failsafe/tamper. Mission completion (1,353/2,000 = 67.65 %) is a separate outcome that counts only completed multi-site missions; category rates such as site_quality 28.0 % and link_loss 37.2 % reflect intentionally adverse sampled conditions and are **not** reliability, availability, physics or field probabilities. Monte Carlo is a reduced-order Python screening model, not HIL, bench, environmental, EMC, drop or field evidence.

## 5. Generated outputs

| Output | Path | Rows/notes |
| :--- | :--- | :--- |
| MIL results | `data/p9_mil_results.csv` | 67 rows |
| SIL results | `data/p9_sil_results.csv` | 5 rows |
| Digital-twin results | `data/p9_digital_twin_results.csv` | 7 rows |
| Monte Carlo summary | `data/p9_monte_carlo_summary.csv` | 8 rows |
| Monte Carlo trials | `data/p9_monte_carlo_trials.csv` | 2,000 rows |
| Requirement coverage | `data/p9_requirement_coverage.csv` | 92 rows |
| Test cards | `data/p9_test_cards.csv` | 56 rows |
| Scenario matrix | `data/p9_scenario_matrix.csv` | 117 rows (89 executed + 28 physical NOT_EXECUTED) |
| Traceability | `data/p9_traceability.csv` | 16 rows |
| Physical test procedures | `procedures/p9_physical_test_procedures.md` | 28 physical cards with preconditions, steps, pass/abort criteria and blank execution records |
| Test card status plot | `plots/p9_test_card_status.svg` | Host 28 vs physical NOT_EXECUTED 28 by category |
| Monte Carlo rates plot | `plots/p9_monte_carlo_rates.svg` | Per-category mission-complete rates and policy compliance |
| Coverage plot | `plots/p9_requirement_coverage.svg` | 92 requirements: host evidence, planned cards, physical NOT_EXECUTED, closure OPEN |
| Results JSON | `data/p9_analysis_results.json` | Machine-readable MIL/SIL/DT/MC/coverage/cards/matrix/traceability/summary |
| Boundary scan | `data/p9_boundary_scan.json` | 8/8 checks, 0 forbidden hits, sole gate caller |
| Provenance | `data/p9_provenance.json` | SHA-256 manifest of inputs/outputs, seeds, algorithms |

## 6. Limitations and NOT_EXECUTED boundary

- **MIL wrappers:** P9 re-reads committed P6/P7/P8 matrices; it does not re-simulate P6/P7/P8 or add fidelity. All underlying models are host-simulation/reference only.
- **SIL:** host GCC results are consumed from the P5 report, not re-executed by P9; target build, target WCET/stack, target instrumentation, second static analyzer and AddressSanitizer remain not executed.
- **Digital twin:** reduced-order Python model; not a physics engine, not a 3-D rigid-body/contact simulation, not C-firmware co-simulation and not target execution. Partial-route energy uses the 0.03 Wh/m and 0.1 Wh/release proxies; tamper latencies 0.1 s / 0.2 s are model constants.
- **Monte Carlo:** reduced-order screening with 250 trials per category; no statistical confidence claim, no reliability prediction, no real sensor/terrain/weather data and no field probability. Mission-complete rates depend on the sampled ranges and thresholds in `p9_parameters.json`.
- **Requirement coverage:** host-reference cards cover 85/92 requirements; the 7 without a dedicated host card (SYS-MEC-002, SYS-AVN-002, SYS-ENV-001/002/003, SWR-AVN-001, SAF-022) rely on physical-only verification and remain residual gaps. No requirement is verification-closed.
- **Physical tests:** all 28 HIL, bench, environmental, EMC, drop and field cards are `NOT_EXECUTED`; procedures and pass/abort criteria are complete but no facility, article serial, date, operator or result exists. No bench, HIL, environmental chamber, EMC chamber, drop, shock, vibration, RF or field evidence exists; `bench_or_field_evidence=NONE`.
- **No certification/compliance claim:** P9 is not a certification, MIL-STD compliance, UN 38.3/IEC 62133, IEC 60529 or production-readiness claim.

## 7. Reproduce

Run from `stage-2/02-biomimetic-marker-robot/`:

```bash
python3 09-verification-and-validation/analysis/run_p9_analysis.py
python3 11-configuration-and-toolchain/scripts/validate_verification.py
python3 -m pytest 11-configuration-and-toolchain/tests/test_verification.py -q
git diff --exit-code -- 09-verification-and-validation/data 09-verification-and-validation/plots 09-verification-and-validation/procedures
```

Expected generator summary line:

```text
P9 analysis: mil=67/67 sil=5/5 dt=7/7 mc_trials=2000 mc_policy=2000/2000 mc_unsafe=0 reqs=92 physical_not_executed=28 scenarios=117 boundary_checks=8/8 hits=0 overall=PASS_HOST_REFERENCE
```

The validator independently checks required deliverables/headings/phrases, parameter schema and all 11 safety flags, SHA-256 hashes, deterministic temp-copy regeneration byte-for-byte, independent recomputation of MIL/SIL/DT/MC/coverage/cards/matrix/traceability/boundary/firmware scan, CSV columns, SVG labels and forbidden-identifier scans. Regeneration must remain deterministic and byte-identical.
