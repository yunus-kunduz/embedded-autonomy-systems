# Configuration and Toolchain

- **Purpose:** Host toolchain probe, baseline/boundary validation, requirement traceability validation and the P0/P1 test suite for Stage 2 / Project 03.
- **Evidence level:** Host inspection/analysis only.

## Contents

| Path | Purpose |
| :--- | :--- |
| `scripts/check_toolchain.py` | Probes required and optional command-line tools and Python packages; writes Markdown and JSON reports. Supports `--no-timestamp` for byte-identical reruns. |
| `scripts/validate_baseline.py` | Checks the P0/P1 document set, 15 phase directories, boundary statements, roadmap status, 24-risk register, 36-row traceability matrix and forbidden backticked identifiers. |
| `scripts/validate_traceability.py` | Checks SYS/SWR/SAF definitions against the traceability matrix, parent-column consistency, verification codes, and orphan requirements. |
| `tests/` | Toolchain, baseline and traceability tests. |
| `toolchain-verification/` | Generated `toolchain_report.md` and `toolchain_report.json` from the reference host. |

## Commands

From `stage-2/03-crewed-swarm-aircraft/`:

```bash
make check-toolchain   # regenerate the toolchain reports
make validate          # baseline/boundary + traceability validators
make lint typecheck test
make check             # everything
```
