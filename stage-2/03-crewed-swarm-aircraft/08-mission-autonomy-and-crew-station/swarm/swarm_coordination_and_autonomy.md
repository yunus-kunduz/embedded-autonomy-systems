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
| HOTL | Autonomy executes; crew may intervene | continue within envelope | True |
| HITL | Listed actions require two-step approval | deny on expiry | True |
| CONTINGENCY | Autonomous contingency (RTB/descent) with crew override | return to base | True |

Approval: two-step=True, countdown=30 s, default on expiry=DENY.

## Limitations

The swarm model is 2-D kinematic; it has no aerodynamic interaction, no real datalink, no time delays beyond the budget and no human-in-the-loop trial.
