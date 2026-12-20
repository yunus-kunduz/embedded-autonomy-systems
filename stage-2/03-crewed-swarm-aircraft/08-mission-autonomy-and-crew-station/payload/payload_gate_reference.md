# Payload Gate Reference

- **Model:** Python host-reference mirror of the P5 C single fail-closed gate (8 states, 8 cells, 11 release interlocks).
- **Claim:** No certification or airworthiness claim; the C gate remains the flight software baseline.

## Required interlocks

```text
- crew_approval
- site_friendly
- envelope
- inventory_lock
- mass_cg
- authority
- link
- health
- bay_door
- area_clear
- countdown
```

## Case matrix

| Case | Category | Detail | Expected | Actual | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| PG-01 | nominal | cell 2 release | release_count=1; latched=0x04 | release_count=1; latched=0x04 | PASS |
| PG-02 | interlock_negative | crew_approval | denied; no energy | state=7; deny=APPROVAL; release=0 | PASS |
| PG-03 | interlock_negative | site_friendly | denied; no energy | state=7; deny=SITE; release=0 | PASS |
| PG-04 | interlock_negative | envelope | denied; no energy | state=7; deny=ENVELOPE; release=0 | PASS |
| PG-05 | interlock_negative | inventory_lock | denied; no energy | state=7; deny=INVENTORY; release=0 | PASS |
| PG-06 | interlock_negative | mass_cg | denied; no energy | state=7; deny=MASS_CG; release=0 | PASS |
| PG-07 | interlock_negative | authority | denied; no energy | state=7; deny=AUTHORITY; release=0 | PASS |
| PG-08 | interlock_negative | link | denied; no energy | state=7; deny=LINK; release=0 | PASS |
| PG-09 | interlock_negative | health | denied; no energy | state=7; deny=HEALTH; release=0 | PASS |
| PG-10 | interlock_negative | bay_door | denied; no energy | state=7; deny=BAY; release=0 | PASS |
| PG-11 | interlock_negative | area_clear | denied; no energy | state=7; deny=AREA; release=0 | PASS |
| PG-12 | interlock_negative | countdown | denied; no energy | state=7; deny=COUNTDOWN; release=0 | PASS |
| PG-13 | unconfirmed | confirmation timeout | FAULT_LOCKED; release=0 | state=6; release=0 | PASS |
| PG-14 | rearm | same cell after release | denied | arm=False; deny=REARM | PASS |
| PG-15 | one_hot | cell 1 | active=0x01; release=1 | active=0x01; latched=0x01; release=1 | PASS |
| PG-16 | one_hot | cell 2 | active=0x02; release=1 | active=0x02; latched=0x02; release=1 | PASS |
| PG-17 | one_hot | cell 3 | active=0x04; release=1 | active=0x04; latched=0x04; release=1 | PASS |
| PG-18 | one_hot | cell 4 | active=0x08; release=1 | active=0x08; latched=0x08; release=1 | PASS |
| PG-19 | one_hot | cell 5 | active=0x10; release=1 | active=0x10; latched=0x10; release=1 | PASS |
| PG-20 | one_hot | cell 6 | active=0x20; release=1 | active=0x20; latched=0x20; release=1 | PASS |
| PG-21 | one_hot | cell 7 | active=0x40; release=1 | active=0x40; latched=0x40; release=1 | PASS |
| PG-22 | one_hot | cell 8 | active=0x80; release=1 | active=0x80; latched=0x80; release=1 | PASS |

Cases **22**, passed **22**, failed **0**; all interlock negatives denied: **True**; one-hot cells: 8.

## Limitations

This is a Python model, not a C co-simulation. The P5 host tests cover the C gate; a C/Python bridge and HIL are external actions.
