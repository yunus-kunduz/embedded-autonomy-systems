# P11 - Assurance Hardening

Reference assurance-hardening package for the industrial survey AUV, built over the
host-reference P0-P10 baseline. It audits traceability, records a reference SBOM, exercises a
stand-in secure-update verifier, indexes every phase artifact by hash, scans the boundary and
records provenance.

This is host-reference assurance work only. No certification, class approval, seaworthiness or
operational release is claimed, and release is not authorized. External evidence is `NONE`.

## Layout

| Path | Content |
| :--- | :--- |
| `analysis/run_p11_analysis.py` | Deterministic generator; exits non-zero when a check fails. |
| `data/p11_parameters.json` | Inputs, policy flags, SBOM descriptors, update envelopes, boundary tokens. |
| `data/p11_traceability_audit.csv` | All 54 requirements with a disposition. |
| `data/p11_sbom.csv` | Reference SBOM component list. |
| `data/p11_sbom.json` | Reference SBOM document with summary and flags. |
| `data/p11_update_verification.csv` | Six update envelopes and their decisions. |
| `data/p11_artifact_index.csv` | Hashed index of every whitelisted file in phases 00-10. |
| `data/p11_boundary_scan.json` | The ten boundary checks. |
| `data/p11_results.json` | Full results and the check list. |
| `data/p11_provenance.json` | Hashes of parameters, script, inputs and outputs. |
| `verification/p11_report.md` | Human-readable report. |

## Run

```bash
cd 13-assurance-hardening
python3 analysis/run_p11_analysis.py
ruff check --line-length 100 analysis/run_p11_analysis.py
mypy --strict analysis/run_p11_analysis.py
```

## What is covered

1. **Traceability audit.** Every requirement parsed from the SYS, SWR and SAF baselines is
   matched against `09-verification-and-validation/data/p9_requirement_coverage.csv` and the
   P9 test cards. Dispositions are `TRACED_HOST_REFERENCE`, `JUSTIFIED_PHYSICAL_ONLY` or
   `UNEXPLAINED`; zero unexplained entries are required.
2. **Reference SBOM.** Firmware C sources and headers, analysis generators, runtime software,
   development tools and seven hardware placeholders with SHA-256 for every existing file.
   `supplier_qualified=false`, `production_bom=false`, `vulnerability_scan=false`.
3. **Secure-update verifier reference.** An HMAC-SHA256 stand-in with six envelopes: one valid
   envelope is accepted, and rollback, tampered payload, bad signature, unsigned and revoked
   key envelopes are rejected. This is **not** validated cryptography and there is no hardware
   secure boot (`crypto_validation=false`, `hardware_secure_boot_verified=false`).
4. **Artifact index.** Every whitelisted file of phases 00-10 with its size and SHA-256, plus a
   per-phase digest.
5. **Boundary scan.** Ten checks: single payload gate path, no second release path, civil
   scope, no certification or seaworthiness claim, release not authorized, physical execution
   `NOT_EXECUTED`, external evidence `NONE`, crypto validation not claimed, one payload state
   machine, and zero forbidden identifiers (same token policy as the project validator).
6. **Provenance.** SHA-256 of the parameters, the script, 28 input files and the generated
   outputs; no timestamps, hostname, platform or git state.

## Known limitations

- The update verifier is a reference stand-in; production needs a vetted crypto library, a
  secure key store, a hardware root of trust and an accredited validation.
- The SBOM is a reference document, not a production BOM; no supplier is qualified and no
  vulnerability scan exists.
- The artifact index records hashes, not approval or configuration-baseline status.
- All physical verification remains `NOT_EXECUTED`; see P12 for the external campaign plan.
