# P4 — DC-DC Converters

**Project:** 01 — Autonomous Aircraft (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P4 — Power & Energy  
**Status:** Draft (host-reference only)  
**Date:** 26 December 2026  
**Applies to:** 48V→24V/12V/5V/19V isolated buck converters  
**Honesty boundary:** Host-reference planning only. No physical converters tested.

---

## 1. Purpose

DC-DC converter design for Project 01 USV. Defines isolated buck converters for stepping down 48V DC bus to lower voltages for house loads, electronics, and mission computer.

---

## 2. Converter specifications

| Converter | Input | Output | Power | Protection | Devices |
|---|---|---|---|---|---|
| DC-DC 1 | 48V DC | 24V DC | 200W | Fuse per branch | Thruster/servo |
| DC-DC 2 | 48V DC | 12V/5V | 100W | Fuse per branch | Electronics |
| DC-DC 3 | 48V DC | 19V/12V | 150W | Fuse; isolated | Mission computer |

---

## 3. Design requirements

| Requirement | Baseline value | Notes |
|---|---|---|
| Isolation | Galvanic isolated | Between 48V bus and low-voltage loads |
| Efficiency | >85% | Host-reference estimate |
| Derating | <80% of rated power | Thermal margin |
| Protection | Per-branch fuse | Selective coordination |
| Mounting | PDU-integrated | IP67 enclosure |

---

## 4. Out of scope

- No physical converters built; target build blocked.
- No efficiency testing performed.
- No EMC testing.

---

**Honesty boundary:** DC-DC converter design is host-reference only. No physical converters exist; external lab testing required for EMC and marine compliance.