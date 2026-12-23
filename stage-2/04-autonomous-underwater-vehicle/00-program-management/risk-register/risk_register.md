# Risk Register

- **Baseline:** P1 (2026-12-23)
- Likelihood (L) and severity (S): H/M/L. All risks are OPEN; none is accepted or closed.

| ID | Risk | L | S | Mitigation / owner |
| :--- | :--- | :--- | :--- | :--- |
| RISK-001 | Pressure-hull failure or seal leak at depth | M | H | Closed-form SF, nonlinear FEA, hydrostatic test, leak sensors (Mechanical) |
| RISK-002 | Over-depth excursion due to control or sensor fault | M | H | Independent depth limit at 110 m, ascent command (Safety) |
| RISK-003 | Battery thermal runaway or short circuit | M | H | BMS isolation, contactor, precharge, thermal analysis (Power) |
| RISK-004 | Buoyancy/CG change breaches trim or stability | M | M | Mass/CG tracking, trim analysis (Mechanical) |
| RISK-005 | DVL dropout causes navigation divergence | H | M | ESKF uncertainty, invalid flag, surface plan (Navigation) |
| RISK-006 | Control instability or saturation in current | M | M | Cascade limits, allocation saturation reporting (Control) |
| RISK-007 | Thruster failure or stuck-on | M | H | Controllability check, safe state, motor enable (Propulsion) |
| RISK-008 | Acoustic link loss or long latency | H | M | Own lost-link plan, latency model (Comms) |
| RISK-009 | Payload gate unintended release or no-release | L | H | Single fail-closed path, interlocks, latch-out (Payload) |
| RISK-010 | Mission computer compromise or crash | M | M | Advisory partition, safety MCU, watchdog (Embedded) |
| RISK-011 | Sea traffic or obstruction during ascent | M | H | Surface procedure, beacon, operator watch (Operations) |
| RISK-012 | Missing permits, insurance or vessel support | H | M | Harbour authority engagement, insurance (Programme) |
| RISK-013 | Baseline mistaken for seaworthy design | M | H | Explicit honesty boundary in every report (Quality) |
| RISK-014 | Battery energy insufficient in counter-current | H | M | Power analysis finding; larger pack or mission limit (Power) |

## Policy

Every risk has an owner, a mitigation and a status. Residual risk after host-reference mitigation is HIGH for the pressure, ascent, battery and payload risks until physical evidence exists.
