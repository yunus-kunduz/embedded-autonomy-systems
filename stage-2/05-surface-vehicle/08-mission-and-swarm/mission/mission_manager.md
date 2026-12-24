# USV Mission State Machine

- **Status:** Host-reference decision model; no HIL or sea data.
- **Claim:** No certification or seaworthiness claim.

## Phases

- SURFACE -> TRANSIT -> WORKING -> EMERGENCY
- Global: safety_return_home -> EMERGENCY; operator_abort -> TERMINATED
- Payload action only allowed in WORKING phase

## Limitations

The mission model is a deterministic state machine; no hydrodynamic interaction, no real datalink, no sea trial.
