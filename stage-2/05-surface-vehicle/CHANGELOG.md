# Changelog — Stage 2 / Project 05

All notable changes to the Autonomous Surface Vehicle (USV) baseline are recorded here. The project follows a phase-gated V-model; each phase adds a reviewable artefact set.

## [P8] — 2026-12-23

### Added — P8 mission autonomy, swarm, crew station and payload baseline (host-reference)

- [P8 package](08-mission-autonomy-and-crew-station/README.md), [usv_dynamics](08-mission-autonomy-and-crew-station/swarm/usv_dynamics.py), [usv_energy](08-mission-autonomy-and-crew-station/swarm/usv_energy.py), [usv_safety](08-mission-autonomy-and-crew-station/swarm/usv_safety.py), [usv_payload_gate](08-mission-autonomy-and-crew-station/swarm/usv_payload_gate.py), [usv_sim](08-mission-autonomy-and-crew-station/swarm/usv_sim.py), [usv_link](08-mission-autonomy-and-crew-station/swarm/usv_link.py), [mission_manager](08-mission-autonomy-and-crew-station/mission/mission_manager.py), [operator_station](08-mission-autonomy-and-crew-station/crew-station/operator_station.py).
- **USV platform:** catamaran, 3.5 m LOA × 1.55 m beam, 0.35 m draft, 2× electric azimuthing thrusters on 48 V bus, ~150 kg / 15 kg payload, 2.5 m/s cruise / 4.0 m/s max, ≈6 h cruise endurance.
- **Swarm and authority:** SURFACE_VEHICLE role over swarm-core contract; 3 authority modes (AUTO/MANUAL/RETURN_HOME) with two-step 30 s approval and DENY on expiry; crew approval required in every release proposal; USV continues on lost-link with own RETURN_HOME plan.
- **Payload gate:** 22-case Python mirror of the P5-style single fail-closed gate - nominal release (cell 0, release_count 1, latched 0x01), 10/10 interlock negatives denied with zero energy, unconfirmed release fault, same-cell re-arm denial and 2/2 one-hot cells.
- **Dynamics and energy:** surface kinematics (3-DOF surge/sway/yaw), differential thruster allocation, battery Wh budget, voltage/temperature/endurance model, leak/grounding safety monitor with emergency return-home.
- **Datalink and operator station:** 6 messages / 24.256 kbit/s, duty 2.5 % <= 5 %, EIRP 18 <= 20 dBm, reference AEAD stand-in (`crypto_validation=false`); operator station with 8 display fields, stale-telemetry denial and latched return-home/abort.
- **SBOM:** 10 reference components, 0 supplier-qualified, no vulnerability scan or licence audit.
- **Verification:** `validate_mission.py` PASS; 42 tests in `08-mission-and-swarm/tests/`; boundary 10/10 with 0 forbidden identifier hits and one payload-gate state machine.
- **Honesty boundary:** no hull, no sea trial, no class certification, no EMC chamber, no battery-abuse test was executed; no certification, compliance or seaworthiness claim is made.

## [P0–P7] — Planned

Phases P0–P7 are planned for future execution. No artefacts exist yet for these phases.
