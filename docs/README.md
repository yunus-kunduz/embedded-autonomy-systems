# Documentation

Program-level documentation for the Stage 1 subsystem projects and the shared
engineering baseline. Stage 2 project documentation lives with each project
(see [Stage 2 index](../stage-2/README.md)).

## Contents

- [System requirements and acceptance criteria](requirements.md)
- [Architecture and safety invariants](architecture.md)
- [Validation and evidence plan](validation_plan.md)
- [Risk register](risk_register.md)
- [FMEA](fmea.md)
- Architecture decision records:
  - [ADR-0001 — Modular architecture](adr/0001-modular-architecture.md)
  - [ADR-0002 — UGV safety architecture](adr/0002-ugv-safety-architecture.md)
  - [ADR-0003 — Passive RF safety architecture](adr/0003-passive-rf-safety-architecture.md)
  - [ADR-0004 — Navigation integrity safety architecture](adr/0004-navigation-integrity-safety-architecture.md)
  - [ADR-0005 — Timing integrity safety architecture](adr/0005-timing-integrity-safety-architecture.md)
  - [ADR-0006 — Acoustic-bearing safety architecture](adr/0006-acoustic-bearing-safety-architecture.md)
  - [ADR-0007 — Magnetic-heading safety architecture](adr/0007-magnetic-heading-safety-architecture.md)
  - [ADR-0008 — Altitude-integrity safety architecture](adr/0008-altitude-integrity-safety-architecture.md)
  - [ADR-0009 — Attitude-integrity safety architecture](adr/0009-attitude-integrity-safety-architecture.md)
- [Hardware calibration and BOM practice](hardware/calibration_and_bom.md)
- [Model/replay evaluation protocol](ml/evaluation_protocol.md)
- Interactive host-reference simulators under [`simulator/`](simulator/index.html)
  (hybrid VTOL, robot, aircraft, AUV and USV pages; simulation only, no hardware claim)

## Related indexes

- [Repository README](../README.md) — project overview, quick start and quality gates
- [Stage 1 projects](../stage-1/README.md)
- [Stage 2 projects](../stage-2/README.md)
- [Roadmap](../ROADMAP.md) and [changelog](../CHANGELOG.md)

## Honesty boundary

Documents in this directory describe host-reference prototypes and simulation
evidence. No certification, airworthiness, seaworthiness, compliance or
operational-release claim is made; see each document's evidence labels.
