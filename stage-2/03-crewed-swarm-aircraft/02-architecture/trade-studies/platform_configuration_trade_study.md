# Platform Configuration Trade Study

- **Baseline:** P2 (2026-12-20)
- **Status:** Engineering judgement at concept level; no quantitative optimisation solver or test data.
- **Scale:** 1 (poor) to 5 (best), weighted by importance.

## 1. Crew complement: single pilot vs tandem two-crew

| Option | Safety | Mission workload | Mass/space | Certification risk | Weighted score |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Single pilot (OPV) | 3 | 2 | 5 | 2 | **2.85** |
| Tandem 2 crew | 4 | 5 | 3 | 4 | **4.15** |
| Weight | 0.4 | 0.3 | 0.15 | 0.15 | |

**Decision:** tandem 2 crew for the development and mission baseline (PIC front, mission/swarm operator rear), retaining single-pilot OPV capability. A second crew member reduces payload-release and swarm-management workload; the rear station can later be reconfigured for avionics/fuel volume.

## 2. Propulsion architecture

| Option | Speed/altitude | Efficiency | Complexity | Electrical generation | Weighted score |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Twin low-bypass turbofan + ISG | 5 | 3 | 3 | 5 | **4.15** |
| Turboprop + electric | 1 | 4 | 4 | 3 | **2.55** |
| Piston + hybrid electric | 1 | 3 | 2 | 4 | **2.15** |
| Weight | 0.4 | 0.2 | 0.2 | 0.2 | |

**Decision:** twin low-bypass turbofan with ISG. Turboprops and piston engines cannot meet the high-speed/high-altitude supercruise envelope; the ISG provides 180 kW for AESA and mission loads. Afterburning is excluded from the civil baseline.

## 3. Wing planform

| Option | Transonic efficiency | Structural efficiency | Internal volume | Weighted score |
| :--- | ---: | ---: | ---: | ---: |
| Trapezoidal wing + LERX, blended body | 4 | 4 | 5 | **4.25** |
| Conventional swept wing + fuselage | 3 | 5 | 3 | **3.70** |
| Delta wing | 4 | 3 | 4 | **3.70** |
| Weight | 0.4 | 0.3 | 0.3 | |

**Decision:** blended wing-body with trapezoidal wing and LERX for volume, transonic efficiency and a compact span. P3 will validate aeroelasticity and supersonic drag.

## 4. Payload bay location

| Option | Mass/CG | Clearance | Door/acoustic complexity | Weighted score |
| :--- | ---: | ---: | ---: | ---: |
| Internal centre fuselage | 4 | 5 | 3 | **4.10** |
| Ventral conformal pod | 3 | 3 | 5 | **3.55** |
| External pylons | 5 | 4 | 5 | **4.70** (but drag/RCS/noise penalty) |
| Weight | 0.3 | 0.4 | 0.3 | |

**Decision:** internal centre-fuselage bay. External carriage is retained only as a civil pod option if a mission requires it; the internal bay is quieter, cleaner and protects the payload.

## 5. Control type

| Option | High-G ergonomics | FBW integration | Crew familiarity | Weighted score |
| :--- | ---: | ---: | ---: | ---: |
| Side stick + HOTAS | 5 | 5 | 3 | **4.50** |
| Conventional yoke | 2 | 3 | 5 | **3.15** |
| Weight | 0.4 | 0.3 | 0.3 | |

**Decision:** active-feedback FBW side stick and HOTAS, with guarded physical switches for payload safe/arm, release inhibit, swarm disable, emergency descent and egress.

## 6. Certification basis (open)

| Option | Fit to platform | Evidence burden | Risk | Weighted score |
| :--- | ---: | ---: | ---: | ---: |
| CS-23 / Part 23 civil | 3 | 4 | 3 | **3.30** |
| CS-25 / Part 25 civil | 4 | 2 | 4 | **3.40** |
| Military airworthiness | 5 | 3 | 5 | **4.30** (outside civil baseline) |

The certification basis is **open** and must be agreed with the product owner, senior engineer and authority. This project remains a civil baseline; a military basis would require a separate programme decision and is not implemented.

## 7. Summary of decisions

- Tandem 2 crew (OPV-capable).
- Twin dry low-bypass turbofan + ISG, 270/28 V DC.
- Blended wing-body, trapezoidal wing, LERX.
- Internal payload bay with a single non-pyrotechnic fail-closed gate.
- FBW side stick + HOTAS, physical guarded safety switches.
- Certification basis unresolved (P2 open action OA-01).
