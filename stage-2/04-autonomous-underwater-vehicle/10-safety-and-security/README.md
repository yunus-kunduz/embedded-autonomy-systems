# P10 - Safety and Security (Industrial Survey AUV)

- **Status:** Complete at host-reference assurance level - `PASS_WITH_LIMITATION`
- **Vehicle:** civil unarmed industrial survey AUV, 100 m operating depth, 110 m depth limit, 4 h mission
- **Release:** `NOT_AUTHORIZED` - external evidence is `NONE`
- **Evidence:** [`data/p10_results.json`](data/p10_results.json), [`verification/p10_report.md`](verification/p10_report.md), [`analysis/p10_safety_case.md`](analysis/p10_safety_case.md)

## Purpose

This module builds the P10 safety and security argument for the AUV: an FMEA over the
12 engineering subsystems mapped to the 12 SAF requirements, fault-tree analysis of
"unintended payload release" and "loss of emergency ascent", a STRIDE threat model, a
standards compliance roadmap and a release checklist. It is a host-reference assurance
package - deterministic analysis artifacts for design review - and not a certification
package.

## Inputs

- **SAF baseline:** the 12 safety requirements are parsed at run time from
  [`01-requirements/safety-requirements/safety_requirements.md`](../01-requirements/safety-requirements/safety_requirements.md)
  (read-only; the file is the source of the SAF IDs, text, category and verification method).
- **Analysis data:** [`data/p10_parameters.json`](data/p10_parameters.json) holds the
  29 FMEA rows, the 15 FTA basic events and 2 boolean trees, the 18 STRIDE threats, the
  21 compliance items, the 17 release checklist items and the safety-case claims.

## Method

`analysis/run_p10_analysis.py` (Python 3.10+, standard library only) performs, deterministically:

1. Parses the SAF requirement table and checks that all 12 IDs are present.
2. Computes each FMEA row's RPN (`severity x occurrence x detection`), its residual RPN
   and the residual band (LOW <= 40, MEDIUM <= 100, HIGH <= 200, CRITICAL > 200).
3. Checks that every SAF requirement is mapped by at least one FMEA row, that every row
   maps to exactly one SAF ID, and that all 12 subsystems and all 25 required
   failure-mode keys are covered.
4. Parses each fault-tree boolean expression (`&`, `|`, parentheses), enumerates every
   subset of the tree's basic events and keeps the minimal cut sets exactly. It computes
   the exact top-event probability under independent basic events (Shannon expansion)
   and the rare-event approximation from the cut sets.
5. Assembles the STRIDE threat model with initial and residual bands, the compliance
   roadmap (every item `NOT_EXECUTED`, external gap, no certification claim) and the
   release checklist (release `NOT_AUTHORIZED` while any blocking item is open).
6. Runs 22 method checks and 8 boundary checks; it exits non-zero if any check fails.
7. Writes the five CSV tables, `p10_results.json`, the safety case and this module's
   verification report.

## Key results

| Quantity | Result |
| :--- | :--- |
| SAF requirements parsed | **12/12** (SAF-001 .. SAF-012) |
| FMEA failure modes | **29** across 12/12 subsystems and 12/12 SAF requirements |
| FMEA bands (initial) | 1 CRITICAL, 11 HIGH, 17 MEDIUM, 0 LOW |
| FMEA bands (residual) | 0 CRITICAL, **4 HIGH**, 14 MEDIUM, 11 LOW |
| Max residual RPN | **120** (hull leak, thermal runaway) |
| FTA top events | **2** (FTA-01 payload, FTA-02 ascent); 15 basic events |
| FTA minimal cut sets | **17** in total (12 payload order-2, 5 ascent: 4 order-2 + 1 order-4) |
| FTA order-1 cut sets | **0** - zero in the payload tree, which is the required result for the protected single path |
| Exact top-event probability (illustrative) | 2.447e-07 (payload), 1.280e-08 (ascent) per 4 h mission with unvalidated rates |
| STRIDE threats | **18** across all 6 categories; **7 residual HIGH**, 0 residual CRITICAL |
| Compliance roadmap | **21 items**, all `NOT_EXECUTED`, all external gaps, 0 certification claims |
| Release checklist | **17 items**: 4 host-reference pass, 1 limitation, 11 external, 1 blocked |
| Release blocking items | **13**: RC-04, RC-06 .. RC-17 |
| Checks | **30/30 pass** (22 method + 8 boundary), exit code 0 |

## FMEA mapping convention

Each FMEA row carries exactly one `requirement_id`, so the mapping is one-to-one per
failure mode; the 12 SAF requirements are each covered by at least one row (SAF-001 x3,
SAF-002 x3, SAF-003 x4, SAF-004 x3, SAF-005 x2, SAF-006 x3, SAF-007 x1, SAF-008 x2,
SAF-009 x2, SAF-010 x4, SAF-011 x1, SAF-012 x1). The per-requirement and per-subsystem
coverage index is in `p10_results.json` under `fmea.coverage`.

## FTA

| Tree | Top event | Basic events | Cut sets | Order-1 |
| :--- | :--- | :--- | :--- | :--- |
| FTA-01 | unintended payload release | 7 | 12 (all order 2) | **0** |
| FTA-02 | loss of emergency ascent | 8 | 5 (4 order 2, 1 order 4) | **0** |

The payload tree is `(PE-01 | PE-02 | PE-03) & (PE-04 | PE-05 | PE-06 | PE-07)`: a release
demand must combine with a loss of gate integrity, so no single event releases the
payload. A hypothetical second release path is deliberately not a basic event - the
architecture forbids it and boundary checks BND-01/BND-02 verify the single path.
The ascent tree requires passive buoyancy to be lost and commanded ascent to be
unavailable. Basic-event rates are preliminary engineering estimates, not reliability data;
only the cut-set structure is exact under the stated boolean model.

## Boundary checks

| ID | Boundary | Result |
| :--- | :--- | :--- |
| BND-01 | Exactly one payload release path | PASS (1 path, PG-1) |
| BND-02 | No second release path or hidden actuator | PASS (0 hidden actuators) |
| BND-03 | No certification/seaworthiness claim appears affirmatively | PASS (token scan) |
| BND-04 | Release is not authorized | PASS (`NOT_AUTHORIZED`) |
| BND-05 | Every SAF appears in the generated FMEA artifact | PASS (12/12) |
| BND-06 | Every threat has a residual band | PASS (18/18) |
| BND-07 | Civil scope tokens clean | PASS (token scan) |
| BND-08 | External evidence `NONE` | PASS (external status and 21/21 compliance rows) |

## Deliverables

| Deliverable | Path |
| :--- | :--- |
| This README | [`README.md`](README.md) |
| Parameters and assumptions | [`data/p10_parameters.json`](data/p10_parameters.json) |
| Analysis script | [`analysis/run_p10_analysis.py`](analysis/run_p10_analysis.py) |
| FMEA table | [`data/p10_fmea.csv`](data/p10_fmea.csv) |
| FTA summary and cut sets | [`data/p10_fta_summary.csv`](data/p10_fta_summary.csv) |
| STRIDE threat model | [`data/p10_threat_model.csv`](data/p10_threat_model.csv) |
| Compliance roadmap | [`data/p10_compliance_roadmap.csv`](data/p10_compliance_roadmap.csv) |
| Release checklist | [`data/p10_release_checklist.csv`](data/p10_release_checklist.csv) |
| Machine-readable results | [`data/p10_results.json`](data/p10_results.json) |
| Safety case | [`analysis/p10_safety_case.md`](analysis/p10_safety_case.md) |
| Generated report | [`verification/p10_report.md`](verification/p10_report.md) |

## Reproduce

```bash
cd stage-2/04-autonomous-underwater-vehicle/10-safety-and-security
python3 analysis/run_p10_analysis.py
ruff check --line-length 100 analysis/run_p10_analysis.py
ruff format --check --line-length 100 analysis/run_p10_analysis.py
mypy --strict analysis/run_p10_analysis.py
```

The script is deterministic: it uses no clock, hostname, platform, randomness or git state, so
repeated runs produce byte-identical artifacts.

## Honesty boundary

This is **host-reference assurance only**. The FMEA ratings, threat bands and fault-tree
rates are engineering judgement without field data; the cut-set enumeration is exact for
the stated boolean model but the model itself is unvalidated. No pressure-chamber, leak,
battery-abuse, EMC, environmental, HIL, pool or sea trial was performed, no penetration test
exists, and no class society, authority or customer has reviewed this work.

No certification, class approval or seaworthiness is claimed, and release is not authorized.
The vehicle is a civil unarmed industrial survey platform; this module contains no weapon,
effector or targeting content.
