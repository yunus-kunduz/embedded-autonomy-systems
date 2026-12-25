# P4 — DC-DC Converters

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P4 — Power & Energy  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** 48V→24V/12V/5V/19V isolated buck converters  
**Honesty boundary:** Host-reference planning only. No physical converters tested.

---

## 1. Purpose

DC-DC converter design for Project 05 USV. Defines isolated buck converters for stepping down 48 V DC bus to lower voltages for house loads, electronics, and mission computer.

---

## 2. Converter specifications

| Converter | Input | Output | Power | Protection | Devices |
|---|---|---|---|---|---|
| DC-DC 1 | 48 V DC | 24 V DC | 200 W | Fuse per branch | Thruster/servo |
| DC-DC 2 | 48 V DC | 12 V/5 V | 100 W | Fuse per branch | Electronics |
| DC-DC 3 | 48 V DC | 19 V/12 V | 150 W | Fuse; isolated | Mission computer |

---

## 3. Design requirements

| Requirement | Baseline value | Notes |
|---|---|---|
| Isolation | Galvanic isolated | Between 48 V bus and low-voltage loads |
| Efficiency | >85% | Host-reference estimate |
| Derating | <80% of rated power | Thermal margin |
| Protection | Per-branch fuse | Selective coordination |
| Mounting | PDU-integrated | IP67 enclosure |

---

## 4. Out of scope (DC-DC)

- No physical converters built; target build blocked.
- No efficiency testing performed.
- No EMC testing.

---

**Honesty boundary:** DC-DC converter design is host-reference only. No physical converters exist; external lab testing required for EMC and marine compliance.