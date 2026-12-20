# EMC Applicability Matrix

- **Baseline:** P2 (2026-12-20)
- **Data:** [emc_applicability_matrix.csv](emc_applicability_matrix.csv)
- **Status:** Applicability planning only. **No EMC compliance is claimed.**
- **Companion standards:** DO-160G (aircraft environmental/EMC categories) and the MIL-STD-461-style method list below.

## Applicability

| Method | Description | Applicability | Status |
| :--- | :--- | :--- | :--- |
| CE102 | Conducted emissions, power leads | Applicable | `PLANNED_NOT_EXECUTED` |
| CE106 | Conducted emissions, antenna port | Tailored | `PLANNED_NOT_EXECUTED` |
| CE107 | Power-line spikes | Tailored | `PLANNED_NOT_EXECUTED` |
| CS101 | Conducted susceptibility, power leads | Applicable | `PLANNED_NOT_EXECUTED` |
| CS103 | Intermodulation, antenna port | Tailored | `PLANNED_NOT_EXECUTED` |
| CS114 | Conducted susceptibility, bulk cable injection | Applicable | `PLANNED_NOT_EXECUTED` |
| CS115 | Conducted susceptibility, impulse excitation | Applicable | `PLANNED_NOT_EXECUTED` |
| CS116 | Conducted susceptibility, damped sinusoidal | Applicable | `PLANNED_NOT_EXECUTED` |
| RE101 | Radiated emissions, magnetic field | Applicable | `PLANNED_NOT_EXECUTED` |
| RE102 | Radiated emissions, electric field | Applicable | `PLANNED_NOT_EXECUTED` |
| RS101 | Radiated susceptibility, magnetic field | Applicable | `PLANNED_NOT_EXECUTED` |
| RS103 | Radiated susceptibility, electric field | Applicable | `PLANNED_NOT_EXECUTED` |
| RS105 | Radiated susceptibility, transient electromagnetic field | Tailored | `NOT_APPLICABLE_TAILORED_OUT` (DO-160G lightning/HIRF route) |

## Design controls (P2 intent)

- 270 V/28 V power domains with isolated converters, shielded harnesses, star grounding and return-path control.
- FCC and payload-gate enclosures with filtering and transient suppression on hard-wired safe/arm lines.
- AESA and datalink antennas separated from sensitive receivers; spectrum and spurious-emission limits are design targets.
- Payload safe/arm and watchdog lines are hard-wired, filtered and monitored.
- Testing is performed in defined operating modes with the release rail disabled or monitored.

## Honesty boundary

The matrix records intent, not results. No EMC chamber, LISN, injection probe or accredited laboratory has been used. No CE mark, FCC ID, MIL-STD compliance or airworthiness claim is made. External EMC testing is a P12 campaign action.

## External actions

- Accredited EMC test campaign for all applicable methods.
- Spectrum and radio-equipment authorisation for the C2, swarm and AESA antennas.
- Lightning/HIRF assessment per DO-160G and the certification basis.
