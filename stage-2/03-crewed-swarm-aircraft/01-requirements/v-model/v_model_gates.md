# V-Model Process, Review Gates and TRL Progression

- **Baseline:** P1 (2026-12-20)
- **Scope:** Stage 2 / 03 Crewed Swarm Aircraft

## 1. Lifecycle stages and phase mapping

| V-model stage | Phase | Primary artefacts |
| :--- | :--- | :--- |
| Programme setup / toolchain | P0 | Skeleton, toolchain probe, CI, roadmap, risk register, ADR-0001 |
| Stakeholder needs / CONOPS | P1 | CONOPS, SYS/SWR/SAF requirements, acceptance criteria, ADR-0002, traceability |
| System architecture / preliminary design (PDR) | P2 | System, airframe, power, avionics, software and crew-station architecture, ICD, state machines, EMC matrix, standards baseline |
| Detailed design (CDR) | P3–P5 | Aerodynamics/performance/structures/CAD/manufacturing, propulsion/power/thermal, sensors/embedded software |
| Integration and verification | P6–P9 | Estimation/fusion, GNC/FBW, swarm/mission/HMI/payload, MIL/SIL/digital twin/HIL/bench/environmental/EMC/drop/flight readiness |
| Safety, security and release | P10 | FMEA/FTA, STRIDE, safety/security case, compliance roadmap, release checklist |
| Assurance hardening | P11 | Traceability audit, SBOM, secure-update verifier, SIL bridge, boundary audit |
| External validation readiness | P12 | Campaign dossiers, toolchain/qualification plan, security roadmap, regulatory tracker, readiness gates |

The left side defines requirements and design; the right side verifies and validates them. Every right-side artefact traces to a left-side ID.

## 2. Review gates

| Gate | When | Entry criteria | Exit criteria |
| :--- | :--- | :--- | :--- |
| SRR — System Requirements Review | End of P1 | CONOPS, SYS/SWR/SAF drafts, ADR-0001/0002 | Requirements unambiguous, traceable, every SYS linked to SWR and SAF, boundary validator PASS |
| PDR — Preliminary Design Review | End of P2 | Architecture, ICD, state machines, EMC matrix, budgets, DFM plan | Interfaces, modes and failure behaviour traced; PDR checklist PASS; boundary audit clean |
| CDR — Critical Design Review | End of P5 | Detailed mechanical/power/embedded design, CAD, analysis, firmware baseline | Design reproducible; host firmware tests/static analysis/coverage PASS; open actions dispositioned |
| TRR — Test Readiness Review | End of P9 | MIL/SIL/digital twin evidence, test cards and procedures | Every requirement has coverage or a justified physical-only gap; physical cards have pass/abort criteria and are `NOT_EXECUTED` until run |
| PRR — Production/Qualification Readiness Review | End of P12 | External campaign results, qualification reports, pilot-production readiness, authority/insurance approvals | External evidence accepted; production/qualification decision made by the programme |

At P1 only SRR is complete. The remaining gates are planned and not claimed.

## 3. TRL planning estimates

| Gate | TRL planning estimate (internal, not independent) |
| :--- | :--- |
| SRR (P1) | TRL 2 — technology concept and requirements formulated |
| PDR (P2) | TRL 3 — analytical/experimental proof of concept |
| CDR (P5) | TRL 4 — component/subsystem validation in laboratory |
| TRR (P9) | TRL 5–6 — relevant environment; external execution required for higher |
| PRR (P12) | TRL 7–9 require externally executed prototype, environmental/EMC and flight evidence; not claimed by this baseline |

These estimates are internal planning judgements and are not an independent assessment.

## 4. Verification and validation rules

- Requirements carry a verification method (A/I/S/T/D). A requirement with no method is invalid.
- Simulation and host-reference results are labelled as such and are never presented as bench, environmental, EMC or flight evidence.
- Physical test cards carry pass/abort criteria, preconditions, steps, a blank execution record and `NOT_EXECUTED` until an authorised crew or laboratory records article serial, facility, procedure, date, operator and result.
- A negative or degraded case that fails open is a defect, not a pass.
- Every claim in a phase report must resolve to a committed artefact or an explicit limitation.

## 5. Configuration and change control

- The P1 baseline is under configuration control; IDs are stable and never reused.
- A change to a requirement, threshold, interface or scope requires a change request with impact analysis on SWR/SAF, traceability, architecture, tests and evidence.
- Payload, crew-authority or safety-boundary changes additionally require an ADR update and a boundary audit.
- Generated artefacts are deterministic and reproducible; hand edits to generated files are prohibited.

## 6. Industrial manufacturing integration

Manufacturing and production considerations enter the V-model progressively: DFM/DFA and material selection at P2/P3, process tree and inspection at P3, production test and supplier qualification at P9/P12. No mass-production claim is made until pilot-batch and first-article evidence exists.
