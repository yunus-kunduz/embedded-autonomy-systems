# ADR-0001 - Product scope and safety boundary

- **Status:** Accepted
- **Date:** 2026-12-23
- **Phase:** P0

## Context

Stage 2 / Project 04 is an industrial autonomous underwater vehicle derived from a preliminary design document. Underwater operation at 100 m combines stored pressure energy, stored electrical energy, limited communication and a hostile environment, so the scope and the safety boundary must be fixed before any design detail.

## Decision

1. **Civil and unarmed scope.** The vehicle performs seabed mapping, research and underwater inspection. It carries no weapon, effector, munition, warhead, explosive, incendiary or pyrotechnic device, no targeting or engagement function and no covert placement function. Any change requires a new ADR and safety/legal review.
2. **Pressure boundary.** The dry hull is designed for 100 m with a documented yield safety factor of at least 1.5 and a buckling factor of at least 2.0 in the closed-form analysis. Sealing is verified by hydrostatic testing before any wet operation; the closed-form result is not a substitute for nonlinear FEA or a physical pressure test.
3. **Independent safety path.** An independent safety MCU with its own supply owns leak detection, over-depth protection, emergency ascent and the motor-enable line. It does not depend on the mission computer or the real-time controller.
4. **Safe outcome on fault.** A leak, over-depth, over-temperature, isolation or power fault drives thrusters to a safe state, locks the payload and triggers an independent ascent where the environment allows it. Natural positive buoyancy is preserved as the passive last resort.
5. **Single payload path.** Any payload release goes through exactly one fail-closed gate with a physical arm state, an interlock set and operator approval. A used cell latches out; there is no second release path.
6. **No authority claim.** The project does not claim certification, class approval, seaworthiness or operational release. Standards are applicability references until a conformity assessment exists.

## Consequences

- Analyses and firmware must be verifiable without hardware; the project records what has and has not been tested.
- The safety MCU interface is a hard architectural constraint, not an option.
- Physical pressure, leak, pool and sea tests remain external actions recorded as `NOT_EXECUTED` until real evidence exists.
