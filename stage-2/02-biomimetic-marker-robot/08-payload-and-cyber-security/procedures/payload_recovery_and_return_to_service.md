# Payload Recovery and Return-to-Service Procedure

- **Baseline:** P8 (2026-12-19), revision P8-RevA
- **Status:** Host-reference procedure and gating model only — not a field trial, not a usability study and not bench evidence
- **Related:** [P8 README](../README.md), [Cassette and release gate](../payload/cassette_and_release_gate.md), [Anti-tamper zeroization and safe lock](../security/anti_tamper_zeroization_safe_lock.md), [`p8_recovery_cases.csv`](../data/p8_recovery_cases.csv), [`p8_parameters.json`](../data/p8_parameters.json)

## 1. Recovery preconditions and safety gates

Placed markers and sensor nodes are **visible**, high-visibility (orange and/or retro-reflective), blunt, labelled with an ID and designed to be **hand-removable** by hand or with **one simple hand tool**. Recovery must never require opening the robot cassette, touching a latch or solenoid, defeating an interlock, or using a tool on the robot's release mechanism. The recovery gating model (`REC2_recovery_blocked_when_armed`, seed 852) allows recovery only when the placement gate is in `SAFE_LOCKED`; the gate must also be disarmed with the physical arm switch SAFE and the motors disabled before any person approaches the robot.

| Gate state | Recovery allowed | Blocked | Keys zeroized | Service reset required |
| :--- | :---: | :---: | :---: | :---: |
| `SAFE_LOCKED` | Yes | No | No | No |
| `ARM_REQUESTED` | No | Yes | No | No |
| `ARMED` | No | Yes | No | No |
| `APPROVAL_PENDING` | No | Yes | No | No |
| `RELEASE_READY` | No | Yes | No | No |
| `FAULT_LOCKED` | No | Yes | Yes | Yes |

All **6/6** gating cases pass: recovery is blocked in all armed-window states and in `FAULT_LOCKED`, and allowed only in `SAFE_LOCKED`. A `FAULT_LOCKED` state (for example after a tamper event or an unconfirmed release) requires a confirmed service reset with the arm switch SAFE before recovery can start, and keys remain zeroized until re-provisioned.

## 2. Recovery procedure (7 steps)

`REC1_payload_recovery_return_to_service` (seed 851) defines a 7-step procedure with preconditions and durations totalling **170.0 s**, well inside the **600 s** budget. The procedure covers recovery of a placed marker and return of the robot and payload to service:

| Step | ID | Name | Duration | Cumulative | Precondition |
| ---: | :--- | :--- | ---: | ---: | :--- |
| 1 | `REC-STEP-01` | Confirm safe and disarmed | 15.0 s | 15.0 s | Gate `SAFE_LOCKED`, physical arm switch SAFE, motors disabled |
| 2 | `REC-STEP-02` | Record site and marker ID | 10.0 s | 25.0 s | Site safe and marker ID visible |
| 3 | `REC-STEP-03` | Approach and visually confirm | 20.0 s | 45.0 s | High-visibility marker located |
| 4 | `REC-STEP-04` | Recover marker by hand or simple tool | 25.0 s | 70.0 s | No robot latch or interlock tool access |
| 5 | `REC-STEP-05` | Inspect marker and label | 30.0 s | 100.0 s | Marker blunt and label legible |
| 6 | `REC-STEP-06` | Clean and battery check | 25.0 s | 125.0 s | Sensor-node cell intact and non-damaged |
| 7 | `REC-STEP-07` | Return-to-service inspection and log | 45.0 s | **170.0 s** | Service reset and re-verification complete |

No step requires latch access or interlock bypass (`requires_latch_access=False`, `requires_interlock_bypass=False` for all seven steps); the procedure uses one simple hand tool (`simple_tool_count=1`) and the marker is hand-removable. If a marker or sensor node is damaged, the cell is not reused until inspected; a damaged battery cell is handled per the battery safety procedure and is never forced. If the robot must be moved before recovery, the gate remains `SAFE_LOCKED`; if tamper is suspected, follow the anti-tamper procedure and service reset before arming.

## 3. Return-to-service and re-provisioning

Return to service after recovery has three distinct levels:

- **Cell reuse after a normal release:** the empty cell is latched out (`latched_out_mask` bit set) and cannot be selected again until a confirmed service reset with the physical arm switch SAFE clears the latch-out; a fresh operator arm request is then required. No key re-provisioning is needed after a normal release.
- **Service reset after a fault or tamper:** `FAULT_LOCKED` → `SAFE_LOCKED` requires `service_reset_confirmed` and arm switch SAFE. After tamper, keys are zeroized and arm remains denied until key re-provisioning through the secure provisioning path; after an unconfirmed-release fault the cell stays physically retained and is inspected and recovered by service personnel before reuse.
- **Reset after recovery steps:** the place-verify-log cycle ends with inspection, cleaning, battery check and a return-to-service log entry; the robot is then re-verified by self-test before a new mission.

Re-provisioning is required only after tamper or key compromise, not after every recovery (`reprovision_only_after_tamper=True`). Service reset for cell reuse remains mandatory (`service_reset_for_cell_reuse=True`).

## 4. Recovery gating results

The recovery results in [`data/p8_recovery_cases.csv`](../data/p8_recovery_cases.csv) contain 13 rows: 7 `REC1` steps (all allowed, visible marker, no latch access, cumulative 15.0 → 170.0 s) and 6 `REC2` state cases. All rows pass. The generator recomputes the step total (15 + 10 + 20 + 25 + 30 + 25 + 45 = 170.0 s) and compares it with the 600.0 s budget; the validator independently recomputes the sum from the parameter file and checks the gating table state by state. Because `REC2` is a procedure-level gate model, it does not command the gate; it only records whether recovery is permitted in each state, and `SAFE_LOCKED` is the sole allowed state.

## 5. Limitations

This is a **host reference** procedure and gating model, not a field trial, not a human-factors or usability study and not bench evidence. No person recovered a marker, no timer was measured with an operator, and no robot, payload cell, marker or simple tool was used. The 170.0 s total is the sum of fixed step durations, not measured task time; the 600 s budget is a requirement. Marker visibility, colour, retro-reflectivity, label legibility, bluntness, hand-removability, sensor-node battery condition, outdoor weather, terrain, lighting and operator glove use were **not executed** and are **not tested**. Recovery time in adverse conditions, multiple markers, contaminated or damaged cells, and recovery while another robot is operating nearby remain open. All physical recovery and usability trials are **not executed** at P8 (OA-19), and **no bench evidence exists**. ECR-0001 remains proposed and the SRS baseline is unchanged.
