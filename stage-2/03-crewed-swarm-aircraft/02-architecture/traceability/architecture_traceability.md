# Architecture Traceability

- **Baseline:** P2 (2026-12-20)
- **Data:** [component_traceability.csv](component_traceability.csv)
- **Method:** each of the 36 architecture components declares the P1 SYS requirements it participates in; the component's SWR and SAF links are derived from the P1 traceability matrix so that a component cannot claim a link the P1 baseline does not have.

## Coverage

| Requirement set | Total | Covered by architecture | Uncovered |
| :--- | ---: | ---: | ---: |
| SYS | 36 | 36 | 0 |
| SWR | 33 | 33 | 0 |
| SAF | 23 | 23 | 0 |

## DAL allocation (proposed)

| DAL | Components |
| :--- | ---: |
| A | 14 |
| B | 15 |
| C | 7 |
| D | 0 |

DAL allocation is a proposal for the certification basis and is not approved by any authority.

## Component summary

| Component | Type | DAL | Primary requirements |
| :--- | :--- | :--- | :--- |
| ARCH-HW-01 | HW | A | SYS-PLT-003 |
| ARCH-HW-02 | HW | A | SYS-PLT-003 |
| ARCH-HW-03 | HW | A | SYS-PLT-003, SYS-GNC-004 |
| ARCH-HW-04 | HW | A | SYS-PLT-003 |
| ARCH-HW-05 | HW | A | SYS-PLT-003 |
| ARCH-HW-06 | HW | B | SYS-PLT-004 |
| ARCH-HW-07 | HW | B | SYS-PLT-005 |
| ARCH-HW-08 | HW | B | SYS-PLT-006 |
| ARCH-HW-09 | HW | A | SYS-PRP-001 |
| ARCH-HW-10 | HW | A | SYS-PRP-001, SYS-PRP-002 |
| ARCH-HW-11 | HW | A | SYS-PRP-001, SYS-PRP-003 |
| ARCH-HW-12 | HW | A | SYS-PRP-002 |
| ARCH-HW-13 | HW | A | SYS-GNC-001, SYS-GNC-003 |
| ARCH-HW-14 | HW | A | SYS-GNC-004 |
| ARCH-HW-15 | HW | A | SYS-AUT-002 |
| ARCH-HW-16 | HW | A | SYS-NAV-001, SYS-NAV-002 |
| ARCH-HW-17 | HW | B | SYS-NAV-001, SYS-NAV-003 |
| ARCH-HW-18 | HW | B | SYS-NAV-001, SYS-NAV-004 |
| ARCH-HW-19 | HW | C | SYS-NAV-001, SYS-NAV-004, SYS-NAV-005 |
| ARCH-HW-20 | HW | B | SYS-SWM-001, SYS-COM-001 |
| ARCH-HW-21 | HW | C | SYS-HMI-001, SYS-OPS-003 |
| ARCH-HW-22 | HW | B | SYS-PLT-005, SYS-PLT-008 |
| ARCH-HW-23 | HW | B | SYS-HMI-001 |
| ARCH-HW-24 | HW | B | SYS-GNC-002 |
| ARCH-HW-25 | HW | B | SYS-HMI-002, SYS-HMI-003 |
| ARCH-HW-26 | HW | B | SYS-HMI-003, SYS-OPS-001 |
| ARCH-HW-27 | HW | B | SYS-COM-002 |
| ARCH-HW-28 | HW | C | SYS-ENV-001, SYS-OPS-002, SYS-OPS-003 |
| ARCH-SW-01 | SW | A | SYS-GNC-001, SYS-GNC-002, SYS-GNC-003 |
| ARCH-SW-02 | SW | B | SYS-NAV-002, SYS-NAV-003, SYS-AUT-003 |
| ARCH-SW-03 | SW | C | SYS-PLT-001, SYS-PLT-007, SYS-AUT-001, SYS-SWM-002 |
| ARCH-SW-04 | SW | C | SYS-SWM-002, SYS-SWM-003 |
| ARCH-SW-05 | SW | B | SYS-PLT-008 |
| ARCH-SW-06 | SW | C | SYS-NAV-004, SYS-NAV-005, SYS-HMI-001 |
| ARCH-SW-07 | SW | C | SYS-PLT-002, SYS-PRP-003, SYS-OPS-001, SYS-OPS-002 |
| ARCH-SW-08 | SW | B | SYS-COM-002, SYS-SEC-001 |

## Limitations

No code, hardware, CAD, EDA or test exists for these components. The allocation proves document-level coverage only; it does not prove that the architecture satisfies the requirements. Implementation and verification are P5–P9 work.
