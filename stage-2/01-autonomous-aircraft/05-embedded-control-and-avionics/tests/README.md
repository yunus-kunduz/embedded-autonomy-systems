# P5 — Tests

**Project:** 01 — Autonomous Aircraft (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P5 — Embedded Control  
**Status:** Draft (host-reference only)  
**Date:** 26 December 2026  
**Applies to:** Host-reference tests (UBSan, MC/DC)  
**Honesty boundary:** Host-reference planning only. No physical tests performed.

---

## 1. Purpose

Test structure for Project 01 USV embedded control. Defines host reference test categories and coverage targets.

---

## 2. Test categories

| Category | Description | Target |
|---|---|---|
| Host build checks | C11 compilation, `-Wall -Wextra -Werror -pedantic` | 0 failures |
| UBSan | Undefined behavior sanitizer | 0 violations |
| MC/DC coverage | Modified Condition/Decision Coverage | 100% (IEC 61508 target) |
| Watchdog tests | Heartbeat loss → motor-enable cutoff | 100% pass |
| Fail-safe tests | Thrusters-to-safe-state on fault | 100% pass |
| ESKF tests | Navigation fusion accuracy (±0.5 m RTK) | Seeded simulation |

---

## 3. Test execution

```bash
cd stage-2/01-autonomous-aircraft
python3 -m pytest 05-embedded-control-and-avionics/tests -q
python3 05-embedded-control-and-avionics/firmware/scripts/run_host_checks.py
```

---

**Honesty boundary:** Tests are host-reference only. Target build is `BLOCKED_NOT_EXECUTED`. No physical hardware testing performed.