# P5 — Firmware Scripts

**Project:** 01 — Autonomous Aircraft (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P5 — Embedded Control  
**Status:** Draft (host-reference only)  
**Date:** 26 December 2026  
**Applies to:** Host check scripts for firmware validation  
**Honesty boundary:** Host-reference planning only.

---

## 1. Purpose

Host check scripts for Project 01 USV firmware validation. Defines host build checks, UBSan validation, and MC/DC coverage targets.

---

## 2. Host check script (`run_host_checks.py`)

| Check | Description | Target |
|---|---|---|
| Host build | C11 compilation with `-Wall -Wextra -Werror -pedantic` | 0 failures |
| UBSan | Undefined behavior sanitizer | 0 violations |
| MC/DC coverage | Modified Condition/Decision Coverage | 100% (IEC 61508 target) |
| WCET estimate | Worst-Case Execution Time analysis | On target hardware |

---

## 3. Execution

```bash
cd stage-2/01-autonomous-aircraft
python3 05-embedded-control-and-avionics/firmware/scripts/run_host_checks.py
```

---

**Honesty boundary:** Host check scripts are host-reference only. Target build is `BLOCKED_NOT_EXECUTED`.