# Swarm Coordination and Mission Autonomy

- **Status:** Host-reference scenario model; no HIL or flight data.
- **Claim:** No certification or airworthiness claim.

## Roles

- The crewed aircraft is the coordination node; it proposes formation, tasks and payload delegation.
- Project 01 uncrewed aircraft execute assigned tasks and follow their own lost-link plan.
- The crew approves every payload release; the swarm has no release authority.

## Scenarios

| ID | Name | Kind | Min sep m | Break-safe | Task | Proposal | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| SW-01 | formation join | join | 80.0 | False | none | none | PASS_HOST_REFERENCE |
| SW-02 | separation conflict | conflict | 50.0 | True | none | none | PASS_HOST_REFERENCE |
| SW-03 | task allocation | task | 80.0 | False | drop->crewed; inspect/relay/map->uncrewed | none | PASS_HOST_REFERENCE |
| SW-04 | payload delegation sufficient | delegation_sufficient | 80.0 | False | none | UNCREWED | PASS_HOST_REFERENCE |
| SW-05 | payload delegation insufficient | delegation_insufficient | 80.0 | False | none | CREWED | PASS_HOST_REFERENCE |
| SW-06 | lost link and auth failure | lost_link | 64.0 | False | none | none | PASS_HOST_REFERENCE |

Minimum separation **50.0 m** against the 50.0 m limit; break-safe in 1 scenario(s); all payload proposals require crew approval: **True**; the crewed aircraft continues in every scenario: **True**.

## Authority

| Mode | Description | Default action | Crew required |
| :--- | :--- | :--- | :--- |
| CREWED_DIRECT | PIC flies; autonomy off | hold | True |
| MANUAL | Direct control: arrow keys for throttle and bank | manual flight | True |
| HOTL | Autonomy executes; crew may intervene | continue within envelope | True |
| HITL | Listed actions require two-step approval | deny on expiry | True |
| CONTINGENCY | Autonomous contingency (RTB/descent) with crew override | return to base | True |

Approval: two-step=True, countdown=30 s, default on expiry=DENY.

## Limitations

The swarm model is 2-D kinematic; it has no aerodynamic interaction, no real datalink, no time delays beyond the budget and no human-in-the-loop trial.

## Drone Statuses

| Status | Meaning | Behaviour |
| :--- | :--- | :--- |
| ACTIVE | Nominal operation | Executes assigned task (ESCORT/RELAY/MAP/INSPECT/HANDOFF). |
| DAMAGED | Yellow impact | Reduced control/thrust; returns home if recoverable. |
| CRITICAL | Red impact | Severe degradation; returns home if recoverable, otherwise ditches. |
| DOWN | Forced landing | No control authority; stays listed and drawn in red; recovery beacon active. |
| LOST_LINK | C2 link lost | Executes own return-home plan; brain handover not required. |

## Damage Model (shared with brain CS-01)

Impact point, severity (speed + criticality) and recovery probability (remaining control, glide range to base/home, altitude). Damage level is monotonic: RED never falls back to YELLOW.

| Platform | Impact points | Critical points |
| :--- | :--- | :--- |
| Crewed brain (CS-01) | right wing, left wing, engine nacelle, cockpit, payload bay, aft fuselage | engine nacelle, cockpit |
| Uncrewed drone | rotor, wing, battery bay, avionics, fuselage | rotor, battery bay, avionics |

Outcome: recoverable -> return to base; not recoverable -> forced landing in empty terrain. Drones have no cockpit ejection (uncrewed); all other behaviour matches CS-01.

## Threat Model (defensive only)

Inbound missile track from 2300 m with proximity fuse / terminal evaluation at < 150 m. Impact ends the track at range < 22 m or closeTime > 1.5 s (no endless pursuit orbit). Decoy screening diverts threat from brain; defensive interceptor defeats threat at < 45 m.

## Scenarios

| ID | Name | Description |
| :--- | :--- | :--- |
| patrol | Default route | Waypoint route with swarm escort and payload gate. |
| sar | SAR supply drop | Airborne at survey site; bay open; drop package on crew approval. |
| lost_link | C2 link loss | Link decays; swarm executes own lost-link plan; brain retains authority. |
| spoof | GNSS spoof | GNSS error rises; integrity alert; site verification not trusted. |
| interlock | Interlock negative | Link/health degraded; payload gate interlocks fail-safe deny. |
| takeover | Crew takeover | Autopilot mismatch; PIC takes manual control. |
| missile | Inbound missile | Defensive threat track; escort screening, interceptor, evasion. |
