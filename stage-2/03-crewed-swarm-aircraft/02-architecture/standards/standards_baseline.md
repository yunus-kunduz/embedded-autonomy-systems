# Standards Baseline

- **Baseline:** P2 (2026-12-20)
- **Status:** Proposed engineering baseline. No certification or compliance is claimed.

## 1. Lifecycle and safety assessment

| Standard | Application | Status |
| :--- | :--- | :--- |
| SAE ARP4754A/B | Aircraft and systems development process | Applied as process reference |
| SAE ARP4761A | Safety assessment (FHA, PSSA, SSA, FTA, ZSA) | Applied as process reference |
| RTCA DO-178C | Airborne software assurance | Proposed; DAL allocation in [System architecture](../system-architecture/system_architecture.md) |
| RTCA DO-254 | Airborne electronic hardware assurance | Proposed |
| RTCA DO-330 | Tool qualification | Proposed for selected tools |
| RTCA DO-331/333 | Model-based development and formal methods supplements | Proposed where MATLAB/Simulink models are used |
| RTCA DO-160G | Environmental conditions and test procedures | Applied as test-plan reference; external test required |
| RTCA DO-326A / DO-356A | Airworthiness security process and methods | Applied as process reference |
| IEC 61508 / ISO 13849-1 | Payload safety-function integrity (where applicable) | Proposed for the payload gate and inhibit functions |

## 2. Certification basis (open decision)

The final certification basis is not agreed. Candidates:

- **CS-23 / Part 23** for a civil utility/commuter-class aircraft (if the platform class is civil).
- **CS-25 / Part 25** for a large transport-class aircraft (if the size and performance grow into that class).
- A military airworthiness basis (EMAR 21 / MIL-HDBK-516C style) only under an explicit defence programme, which is outside this civil baseline.

The open decision is recorded in the P2 trade study and must be resolved with the product owner and senior engineer before P5. No airworthiness claim is made in any case.

## 3. Interface and software standards

| Standard | Application |
| :--- | :--- |
| ARINC 653 | Partitioned software architecture concept |
| ARINC 664 (AFDX) | Switched Ethernet backbone concept |
| ARINC 429 | Legacy avionics serial buses where selected |
| MISRA C | C11 coding guideline for DAL-A/B |
| IEEE 1588 (PTP) | Time synchronization |
| CAN-FD (ISO 11898-1) | Payload and bay network |

## 3a. Human engineering

| Standard | Application |
| :--- | :--- |
| MIL-STD-1472H | Crew-station human engineering, controls, reach |
| MIL-STD-3009 | NVG-compatible lighting |
| FAA AC 25.1302 / AC 23.1311-style | Crew interface design guidance where the certification basis applies |

## 4. EMC and environment

| Standard | Application |
| :--- | :--- |
| MIL-STD-461G-style methods | EMC applicability matrix (see [EMC matrix](../emc/emc_applicability_matrix.md)); no compliance claim |
| IEC 60529 | IP67 ingress protection target |
| MIL-STD-810H-style methods | Temperature, humidity, salt fog, sand/dust, vibration, shock campaigns |

## 5. Payload, battery and operations

| Standard | Application |
| :--- | :--- |
| UN 38.3 | Battery transport test |
| IEC 62133-2 | Secondary lithium cells/packs |
| ICAO Annex 16 | Noise and emissions planning |
| ASTM D1655 / SAF specification | Fuel compatibility |
| GDPR-equivalent data-protection rules | Camera, LiDAR and site data |
| MIL-STD-1760-style modular interface | Civil payload interface concept only; no energetic/weapon function |

## 6. Tailoring and honesty

- Tailoring is recorded per method with a rationale; a tailored-out method is not a pass.
- No standard below is claimed as satisfied unless evidence exists and is accepted by the authority.
- External test houses, authority engagement and certification are P12 actions.
