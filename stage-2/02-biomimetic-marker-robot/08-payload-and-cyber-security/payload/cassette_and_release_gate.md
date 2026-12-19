# Cassette and Single Placement Gate

- **Baseline:** P8 (2026-12-19), revision P8-RevA
- **Status:** Host-reference state model only — Python mirror of the P5 C11 single placement gate; not firmware target execution, not hardware-in-the-loop, not bench evidence
- **Related:** [P8 README](../README.md), [Retention and inverted release](retention_and_inverted_release.md), [Anti-tamper zeroization and safe lock](../security/anti_tamper_zeroization_safe_lock.md), [`p8_parameters.json`](../data/p8_parameters.json), [`p8_gate_transitions.csv`](../data/p8_gate_transitions.csv), [`p8_negative_case_matrix.csv`](../data/p8_negative_case_matrix.csv)

## 1. Scope and single release path

The payload is a non-pyrotechnic cassette of 8 individually keyed and identified marker/sensor-node cells (design range 6–12). Each cell is held by a normally-closed, spring-return pawl latch with two Ø2 mm pins; an unpowered latch stays closed. Release is possible only through `SM-PG-001`, the single placement gate: no other P5 module, SoC service, planner, operator command, link frame or P8 reference function can energize the latch rail or a cell driver. The P5 `payload_gate.c` is verified by the P8 boundary audit as the sole firmware caller of `hal_latch_enable_set` and `hal_set_cell_driver` (9 call sites); the rail is hardware-ANDed from the physical arm switch and the MCU latch enable.

The P8 host reference (`PlacementGate` in [`analysis/run_p8_analysis.py`](../analysis/run_p8_analysis.py)) mirrors the P5 C state machine to exercise transitions, guards, interlocks, one-hot selection, confirmation and latch-out under seeded scenarios. The gate is fail-closed: every missing input, failed guard, failed interlock, timeout, tamper event or unexpected driver state removes energy and denies or locks out release. It is a Python model that reads the same parameter values as P5/P3: 8 cells (`MKR_CELL_COUNT=8`), 11 release interlocks, pulse limits 1.0 s / 0.5 A / 5 V (2.5 J electrical maximum), confirmation timeout 2.0 s and approval timeout 30.0 s. The model is not linked against the C firmware, and no target or HIL test is claimed.

The cassette carries only visible, blunt, recoverable, non-hazardous markers and sensor nodes. It has no energetic material, no active launch, no hidden or injury-causing debris, no second release path, no test bypass and no debug command that can assert the latch rail. All operation is visible; there is no covert placement mode.

## 2. Gate states, transitions and interlocks

`SM-PG-001` has **8 states**: `SAFE_LOCKED`, `ARM_REQUESTED`, `ARMED`, `APPROVAL_PENDING`, `RELEASE_READY`, `RELEASED`, `DENIED` and `FAULT_LOCKED`. There are **13 numbered transitions** (`PG-T01`…`PG-T13`) and **3 global transitions** (`PG-G01` physical arm switch to SAFE from any non-safe state; `PG-G02` critical fault/e-stop in the armed window, `RELEASED` or `DENIED` → `SAFE_LOCKED`; `PG-G03` tamper detection from any state → `FAULT_LOCKED` with key zeroization). All 16 IDs are observed in the 286-row transition trace.

| ID | From → To | Trigger / meaning |
| :--- | :--- | :--- |
| `PG-T01` | `SAFE_LOCKED` → `ARM_REQUESTED` | Operator arm request with all arm guards true |
| `PG-T03` | `ARM_REQUESTED` → `DENIED` | Cancel, failed arm guard, failed self-test, or arm request denied in `SAFE_LOCKED` |
| `PG-T02` | `ARM_REQUESTED` → `ARMED` | Self-test and rail continuity pass; latch rail enabled |
| `PG-T05` | `ARMED` → `DENIED` | Cancel, arm guard lost, or site guard fails on arrival |
| `PG-T04` | `ARMED` → `APPROVAL_PENDING` | Arrival at verified site with site guards true; target cell latched and presence snapshotted; approval timer starts |
| `PG-T06` | `APPROVAL_PENDING` → `RELEASE_READY` | All release interlocks true, approval unexpired, active cell mask zero, latch rail enabled |
| `PG-T07` | `APPROVAL_PENDING` → `DENIED` | Cancel, approval denied, approval expired, or interlock lost |
| `PG-T08` | `RELEASE_READY` → `RELEASED` | One-hot single-cell pulse bounded to ≤1.0 s, then target-cell absence confirmed within 2.0 s with all other cells unchanged; latch-out set, release counted |
| `PG-T09` | `RELEASE_READY` → `DENIED` | Cancel/deny, interlock loss or presence snapshot mismatch before actuation |
| `PG-T10` | armed window → `FAULT_LOCKED` | Driver fault, unconfirmed release, wrong cell, count mismatch, interlock lost during pulse |
| `PG-T11` | `RELEASED` → `SAFE_LOCKED` | Release logged and cell latched out; re-arm required |
| `PG-T12` | `DENIED` → `SAFE_LOCKED` | Deny logged; fresh arm request required |
| `PG-T13` | `FAULT_LOCKED` → `SAFE_LOCKED` | Service reset confirmed **and** physical arm switch SAFE |
| `PG-G01` | any non-safe → `SAFE_LOCKED` | Physical arm switch moved to SAFE; energy removed |
| `PG-G02` | armed window/`RELEASED`/`DENIED` → `SAFE_LOCKED` | E-stop, critical fault or tamper-clear lost; deny `CRITICAL` |
| `PG-G03` | any → `FAULT_LOCKED` | Tamper detected; keys zeroized, energy removed |

The **11 release interlocks** evaluated in `RELEASE_READY` are: `site_verified_within_0p15m`, `geofence_valid`, `clearance_zone_clear`, `payload_cell_present_locked`, `physical_arm_switch_armed`, `hitl_approval_valid_unexpired`, `authority_and_link_valid`, `health_battery_seal_tamper_ok`, `localization_valid`, `stationary_stance` and `actuator_rail_enabled_continuity_ok`. Every interlock ANDs an `inputs_fresh` requirement except the physical arm switch, which is read directly; a stale input set therefore also blocks release. Target-cell presence, target range and latch-out are checked both in the site guards and in the release guards, so a released cell cannot be selected again.

## 3. Nominal release, re-arm and latch-out

`PG1_nominal_single_release` (seed 801) drives the gate from `SAFE_LOCKED` through `ARM_REQUESTED`, `ARMED`, `APPROVAL_PENDING` and `RELEASE_READY` to a single release of the nominal target cell 2:

| Step | Result |
| :--- | :--- |
| Arm and self-test | `SAFE_LOCKED` → `ARM_REQUESTED` (`PG-T01`) → `ARMED` (`PG-T02`); latch rail enabled on `PG-T02` |
| Arrival at verified site | Target cell 2 selected; presence snapshot taken; `APPROVAL_PENDING` (`PG-T04`) |
| All interlocks valid | `RELEASE_READY` (`PG-T06`); approval age 1.0 s ≤30.0 s |
| Pulse and confirmation | Only driver 2 is enabled; observed one-hot active mask **0x04** (`1 << 2`); electrical energy **2.5 J** at the 5 V / 0.5 A / 1.0 s limit; presence[2] disappears while other cells are unchanged → `RELEASED` (`PG-T08`) |
| Latch-out | `release_count=1`; `latched_out_mask=0x04`; rail disabled, all drivers off |
| Logged | `RELEASED` → `SAFE_LOCKED` (`PG-T11`) |
| Same-cell re-arm attempt | Arm succeeds (`PG-T01`/`PG-T02`), arrival with target cell 2 is denied `SITE_GUARD` (`DENIED` → `PG-T05`, then `PG-T12`); no new release, no rail energy |
| Alternate cell | Fresh arm and arrival with cell 5: one-hot mask **0x20** (`1 << 5`); releases once → `release_count=2`, `latched_out_mask=0x24` (**36**) |

`PG6_one_hot_claim_all_cells` (seed 806) repeats the single-release sequence for cells 0–7: every pulse mask is one of `0x01`, `0x02`, `0x04`, `0x08`, `0x10`, `0x20`, `0x40`, `0x80` (8/8 one-hot), one release per arm sequence, final `release_count=8`, final `latched_out_mask=0xFF`; a ninth re-arm with any cell is denied `SITE_GUARD`. In every denial, fault and post-release state, the trace shows `active_mask=0`, `rail_enabled=False` and `driver_energy=False`; energy is cleared by the gate before any transition to `DENIED`, `FAULT_LOCKED`, `RELEASED` or `SAFE_LOCKED`.

## 4. Negative-case matrix

The P8 negative-case matrix is [`data/p8_negative_case_matrix.csv`](../data/p8_negative_case_matrix.csv) (99 rows: 63 gate rows `PG2`–`PG5`, 13 tamper rows, 13 secure-boot rows, 3 key rows, 1 SBOM row and 6 recovery rows). Gate rows are:

| Scenario (seed) | Cases | Result |
| :--- | ---: | :--- |
| `PG2_release_interlock_negative_matrix` (802) | 12 (11 interlocks + stale inputs) | **12/12** fail closed. Ten interlock failures at `RELEASE_READY` → `DENIED`/`INTERLOCK`; arm switch moved to SAFE → `SAFE_LOCKED`/`ARM_SWITCH_SAFE`; all with release_count 0 and zero actuator energy |
| `PG3_arm_and_site_guard_negative_matrix` (803) | 29 (17 arm, 12 site) | **29/29** fail closed. 13 arm-request guard failures → `DENIED`/`ARM_GUARD`; no arm request stays `SAFE_LOCKED`; three critical assertions in the armed window → `SAFE_LOCKED`/`CRITICAL` (`PG-G02`); tamper in armed window → `FAULT_LOCKED`/`TAMPER` (`PG-G03`); site guards: 4 overlapping guards present earlier (`inputs_fresh`, `stationary_stance`, `localization_valid`, `cell_present_locked`) deny as `ARM_GUARD` in the `ARMED` branch and the other 8 deny as `SITE_GUARD` (including target out of range, target presence false and target cell already latched out) |
| `PG4_approval_and_ready_negative_matrix` (804) | 14 (13 negative + 1 positive control) | **14/14** pass. Cancels in `ARM_REQUESTED`, `ARMED`, `APPROVAL_PENDING`; approval denied, invalid, timeout zero, expiry at 30.0 s and 30.1 s → `DENIED`/`APPROVAL` or `EXPIRED`; stale approval, invalid config, stale inputs and pre-actuation presence mismatch at `RELEASE_READY` → `DENIED`/`INTERLOCK`; unexpected active mask at `APPROVAL_PENDING` → `FAULT_LOCKED`/`DRIVER`; the 29.999 s positive control reaches `RELEASE_READY` with rail powered, no cell driver on and release_count 0 |
| `PG5_confirmation_fault_latch_and_service_reset` (805) | 7 | **7/7** pass. Unconfirmed 2.0 s → `FAULT_LOCKED`/`UNCONFIRMED`; wrong cell lost → `WRONG_CELL`; extra cell appeared → `COUNT_MISMATCH`; two cells missing → `WRONG_CELL`; interlock lost during pulse → `INTERLOCK_LOST`; all fault cases remove energy and keep release_count 0. The bounded-pulse case removes driver energy at 1.0 s and reaches `RELEASED` only after target-cell confirmation (`release_count=1`). Service reset is accepted only with `service_reset_confirmed` and the physical arm switch SAFE |

The negative-case matrix rows record `release_count`, `active_mask`, `rail_powered` and `fail_closed` for each case. Every negative case has `fail_closed=True`; the only gate rows with a non-zero release count are the legitimate latched-out cell 2 in the already-latched-out site-guard case and the confirmed bounded-pulse case. No negative case energizes a cell driver or releases a cell.

## 5. Limitations and not-executed scope

This is a **host reference** state model, not the C firmware executed on a target, not a HIL bench and not a physical release test. It mirrors the P5 semantics and parameter values, but scheduling, interrupt latency, driver rise time, solenoid dynamics, sensor debounce and physical latch behavior are not modelled. The P8 generator is not compiled into firmware and adding it to the robot is prohibited by the boundary audit (the single placement gate remains the only release path).

Every P9 hardware activity is **not executed**: no solenoid, latch, rail switch, cell presence sensor, physical arm switch or MCU target was energized. No shock, vibration, temperature, contamination, endurance or inverted-release test exists and **no bench evidence exists**. The pulse energy is a rail-limited electrical bound, not a measured solenoid energy; the firmware must still be tested on target under OA-12, OA-18 and OA-19. ECR-0001 remains proposed and the SRS baseline is unchanged.
