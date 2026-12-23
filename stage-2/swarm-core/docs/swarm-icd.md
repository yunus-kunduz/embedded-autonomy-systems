# Stage 2 Swarm Interface Control Document (ICD)

- **Schema:** `stage2.swarm.v1`
- **Status:** Host-reference software contract; not validated cryptography and not certification evidence.
- **Participants:** Project 03 `CS-01` (crewed coordination brain), Project 01 uncrewed aircraft, Project 02 ground robot, optional relay node.

## 1. Purpose and scope

This ICD defines how the Stage 2 projects navigate and coordinate as one civil swarm. It fixes one coordinate frame, one message envelope, one reference authenticated link, one task-allocation rule and one payload-authority rule. The swarm is civil and unarmed: no weapon, effector, targeting or engagement interface exists, and the payload path remains the single fail-closed gate on the carrying platform.

## 2. Roles

| Role | Project | Responsibility |
| :--- | :--- | :--- |
| `CREWED_BRAIN` | 03 | Coordinate, propose tasks and delegation, record crew decisions. Never releases. |
| `UNCREWED_AIRCRAFT` | 01 | Autonomous member: validate, execute, report, own lost-link plan. |
| `GROUND_ROBOT` | 02 | Autonomous member: validate coordinates, run its placement gate, propose placement. |
| `UNDERWATER_VEHICLE` | 04 | Autonomous underwater member: validate depth/geofence/energy, run its payload gate, surface on lost link. |
| `RELAY_NODE` | any | Optional communication relay with no release authority. |

## 3. Navigation frame

- The contract frame is `LOCAL_NED` (metres, x east, y north, z up).
- Project 01's WGS-84 coordinates are bridged with a shared tangent-plane origin (`GeoOrigin`) using `M_PER_DEG_LAT = 111320` and the cosine of the origin latitude. Round-trip error is below 1e-6 m in the reference tests.
- Every member's position in a `MEMBER_STATE` uses the same frame and origin.

## 4. Message envelope

```json
{
  "message": {
    "schema": "stage2.swarm.v1",
    "kind": "TASK_DIRECTIVE",
    "message_id": "CS-01-MSG-000001",
    "sequence": 1,
    "timestamp_s": 12.5,
    "sender_id": "CS-01",
    "recipient_id": "SW-01",
    "body": {}
  },
  "auth": { "alg": "HMAC-SHA256-REFERENCE", "key_id": "brain-key-1", "tag": "..." }
}
```

### Kinds

| Kind | Sender | Required body keys |
| :--- | :--- | :--- |
| `TASK_DIRECTIVE` | Brain | `task_id task_kind target radius_m payload_required crew_approved authority_mode expires_at_s priority` |
| `TASK_ACK` | Member | `task_id accepted reason eta_s` |
| `MEMBER_STATE` | Member | `role position heading_deg speed_mps link_quality energy_pct active_task_id payload_available status` |
| `PAYLOAD_PROPOSAL` | Member | `proposal_id target payload_count site_verified interlocks` |
| `PAYLOAD_DECISION` | Brain | `proposal_id approved reason authority` |
| `LOST_LINK_PLAN` | Member | `plan_id action rally_point max_duration_s autonomous` |
| `BRAIN_HEARTBEAT` | Brain | `position heading_deg authority_mode swarm_mode members_expected` |

Task kinds: `INSPECT MAP RELAY PAYLOAD_DROP HANDOFF RETURN_HOME SCREEN`. Authority modes: `AUTONOMOUS HITL HOTL MANUAL CONTINGENCY`. Lost-link actions: `RETURN_HOME HOLD LAND SURFACE` (`SURFACE` is the underwater member default).

## 5. Authentication and anti-replay

- Reference `HMAC-SHA256` over canonical JSON (sorted keys, compact separators) with per-endpoint key IDs.
- The receiver rejects `AUTH_FAILED`, `STALE` (older than 30 s by default), `REPLAY` (sequence not increasing per sender), `DUPLICATE` (seen message ID), `WRONG_RECIPIENT` and `SCHEMA_MISMATCH`.
- `crypto_validation=false`: this is a stand-in. Validated cryptography, hardware key storage and secure boot are external actions.

## 6. Authority and payload rules

1. The brain issues payload tasks only with `crew_approved=true`; otherwise the issue is refused.
2. A member proposes a payload action with its physical interlocks; the brain records the crew decision.
3. The crew decision is advisory to the carrying platform's single gate; the brain has `NONE_ADVISORY_ONLY_TO_CARRYING_PLATFORM_GATE`.
4. Every member validates its own geofence, task expiry, capability and payload inventory. A bad directive is acknowledged as rejected, never executed.
5. The swarm has no release authority. A used cell latches out and a new crew cycle is required.

## 7. Lost link

- Each member keeps a heartbeat age. After its own timeout it computes and executes its own plan without waiting for the brain: `RETURN_HOME` for air/ground members and `SURFACE` for the underwater member, whose rally point is at the surface.
- The brain detects lost links independently and records them; it never assumes a member is following.
- On link restoration the member resumes normal operation; the plan is cleared.

## 7.1 Defensive threat priority (simulator reference)

When an inbound threat is declared, every autonomous member suspends its current task and either intercepts the threat or screens the brain. Counter-objects are carried by uncrewed members first; the crewed node is the last resort. The reference simulator demonstrates this behaviour. It is a defensive simulation only: the civil vehicle baseline carries no effector, and the single payload gate remains the only release path.

## 8. Task allocation

Deterministic scoring over capable members: proximity (500 m scale), link quality, energy and payload availability, tie-broken by member ID. The brain is never allocated a release task. Payload delegation proposes `UNCREWED` when an uncrewed member has enough payload, otherwise `CREWED`; the crew always approves.

## 9. Project integration map

| Project | Adapter | Test |
| :--- | :--- | :--- |
| 01 | `07-mission-autonomy-and-failsafe/src/mission_autonomy/swarm_link.py` | `07-mission-autonomy-and-failsafe/tests/test_p7_swarm_link.py` |
| 02 | `07-mission-comms-and-hmi/swarm/robot_link.py` | `11-configuration-and-toolchain/tests/test_swarm_link.py` |
| 03 | `08-mission-autonomy-and-crew-station/swarm/crewed_brain.py` | `08-mission-autonomy-and-crew-station/swarm/tests/test_crewed_brain.py` |
| 04 | `08-mission-and-swarm/swarm/auv_link.py` | `08-mission-and-swarm/tests/test_auv_link.py` |

Shared package: `stage-2/swarm-core/` (`swarm_core`). Cross-project scenarios: `swarm_core.scenarios` and `evidence/swarm_scenarios.json`.

## 10. Honesty boundary

Host-reference software only. No hardware, HIL, bench, environmental, EMC, flight or certification evidence exists. The reference link is not validated cryptography. No certification, airworthiness or operational-release claim is made, and the project remains civil and unarmed.
