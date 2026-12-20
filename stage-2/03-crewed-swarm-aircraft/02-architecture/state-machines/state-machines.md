# State Machines

- **Baseline:** P2 (2026-12-20)
- **Data:** [state_machines.json](state_machines.json)
- **Status:** Reference state models only; no executable implementation or HIL evidence at P2.

| Machine | Purpose | States | Transitions | Global transitions | Release interlocks |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SM-AUTH-001` | Crew/autonomy authority manager | 7 | 14 | 2 | - |
| `SM-FBW-001` | Fly-by-wire mode manager | 6 | 12 | 2 | - |
| `SM-PG-001` | Single fail-closed payload release gate | 8 | 13 | 3 | 11 |
| `SM-SWM-001` | Swarm coordination manager | 7 | 12 | 2 | - |

## SM-AUTH-001 authority

States: `CREW_DIRECT`, `HOTL`, `HITL_REQUEST`, `HITL_APPROVED`, `CONTINGENCY`, `SAFE_HOLD`, `INVALID_FAILSAFE`.

- The crew can always take over (`GT-01` to `CREW_DIRECT`).
- HITL requests carry a countdown; expiry or denial goes to `SAFE_HOLD`, never to silent continuation.
- Invalid or ambiguous authority data goes to `INVALID_FAILSAFE`.

## SM-FBW-001 fly-by-wire mode

States: `NORMAL`, `ALTERNATE`, `DIRECT`, `DEGRADED`, `SAFE_HOLD`, `DISCONNECTED`.

- Normal law includes envelope protection; alternate law reconfigures; direct law has reduced protection and is explicitly annunciated.
- Crew disconnect always works (`GT-01`), and an independent monitor can force `SAFE_HOLD` (`GT-02`).
- Reset to normal is only possible on the ground after a self-test pass.

## SM-PG-001 payload gate

States: `SAFE_LOCKED`, `ARM_REQUESTED`, `ARMED`, `APPROVAL_PENDING`, `RELEASE_READY`, `RELEASED`, `FAULT_LOCKED`, `DENIED`.

Required release interlocks (all 11 must be valid):

```text
IL-01 crew two-step approval valid
IL-02 friendly site verified (multi-cue)
IL-03 release envelope valid
IL-04 payload lock and inventory valid
IL-05 mass/CG model valid
IL-06 authority state valid
IL-07 datalink state valid or crew-local
IL-08 no critical health fault
IL-09 bay door open and locked
IL-10 drop area clear
IL-11 approval countdown not expired
```

- The gate is normally closed and spring-biased; the physical safe/arm is independent of software.
- One cell pulse per release; confirmation required; the released cell is latched out.
- Any tamper, fault, mismatch or invalid/stale critical input goes to `FAULT_LOCKED` or `DENIED`; service reset is the only exit from `FAULT_LOCKED`.
- The gate is the only path to latch and cell energy. No swarm or mission function can command it directly.

## SM-SWM-001 swarm coordination

States: `DISCONNECTED`, `JOINING`, `FORMATION`, `TASK_ASSIGNED`, `PAYLOAD_PROPOSED`, `BREAK_SAFE`, `LOST_LINK`.

- Payload delegation is a proposal (`PAYLOAD_PROPOSED`) that returns to formation after crew resolution.
- A predicted separation conflict goes to `BREAK_SAFE`; authentication failure goes to `LOST_LINK`.
- The crew can disable the swarm at any time.

## Verification

The JSON is checked for unique IDs, existing state references, reachable states, and the required counts and release interlocks. Runtime verification is P8/P9 work and is `NOT_EXECUTED` at P2.
