# P10 — Safety and Security

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P10 — Safety & Security  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** FMEA/FTA, STRIDE threat model, safety case, compliance roadmap  
**Honesty boundary:** Host-reference assurance only. No certification, no class, no seaworthiness claim.

---

## 1. Purpose

Safety and security architecture for Project 05 USV. Defines FMEA (Failure Mode and Effects Analysis), FTA (Fault Tree Analysis), STRIDE threat model, safety case outline, and compliance roadmap. Consistent with Projects 01–04 and IEC 61508 / ISO 12100 / ISO 13849-1 safety principles.

---

## 2. Sub-modules

| Sub-module | Description |
|---|---|
| `fmea-fta/` | FMEA table (12 failure modes), FTA report (2 trees, 15 basic events, 17 minimal cut sets) |
| `stride/` | STRIDE threat table (6 threats adapted to maritime/USV) |
| `safety-case/` | Safety case outline, SIL targets, PFDavg/PFH |
| `compliance-roadmap/` | Compliance roadmap (11 items, standards mapping to phases) |
| `release-checklist/` | Release checklist (blocking items, release NOT_AUTHORIZED) |

---

## 3. Key standards and references

| Standard | Applicability | Phase |
|---|---|---|
| IEC 61508 | Reference (SIL 2 target) | P2, P5, P7, P10 |
| ISO 12100 | Reference (machinery risk) | P1, P3, P10 |
| ISO 13849-1 | Reference (PL d/e) | P2, P5, P10 |
| IEC 60812 / IEC 61025 | Mandatory method (FMEA/FTA) | P10 |
| IEC 62443 | Advisory (cybersecurity) | P8, P10, P11 |
| IMO MSC.595(111) | Advisory (MASS Code) | P0, P10, P12 |

---

## 4. Out of scope (P10)

- No SIL certification claimed.
- No class certification.
- No seaworthiness claim.
- No physical safety evidence.

---

**Honesty boundary:** P10 outputs are host-reference assurance only. No certification, class, seaworthiness, or operational-release claim is made.