# P11 Host-Only C SIL Bridge Feasibility Report

- **Baseline:** P11 (2026-12-19), revision P11-RevA
- **Bridge status:** HOST_C_SIL_BRIDGE_FEASIBLE_NOT_TARGET_BUILD
- **Overall:** PASS_HOST_REFERENCE
- **Claim status:** NO_CERTIFICATION_OR_COMPLIANCE_CLAIM
- **Release authority:** NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE
- **Honesty boundary:** Host-only GCC C11 feasibility evidence. This is not a target build, not hardware SIL, not HIL, not bench or field evidence (`bench_or_field_evidence=NONE`), and no cryptographic validation, certification or compliance claim is made. The bridge adds no release path and no release authority; the unmodified P5 single placement gate in `payload_gate.c` remains the sole release path.

## Method

The generator compiles `13-assurance-hardening/bridge/p11_bridge.c` together with the unmodified P5 firmware sources (`hal_sim.c`, `log.c`, `crc.c`, `payload_gate.c`) as a temporary shared library with strict GCC C11 warning-as-error flags, loads it through Python `ctypes` and drives the P5 `pg_step()` state machine. The temporary binary is deleted when the generator exits; no shared object, object file or target artifact is committed. Compiler version and stack usage are not embedded; only fixed flags, source SHA-256 hashes and observed decision outputs are recorded.

| Bridge source | SHA-256 |
| :--- | :--- |
| 13-assurance-hardening/bridge/p11_bridge.c | a122f28ac940d0894f2ae53dba2d105f4720660c474f7d545fe3accddc396f02 |
| 13-assurance-hardening/bridge/p11_bridge.h | 93fea4e9074223b88d72f033298b6007c79532ce9ffe1933c32b51511fba8379 |

| Firmware source compiled into host bridge | SHA-256 |
| :--- | :--- |
| 05-embedded-control-and-avionics/firmware/src/hal_sim.c | 356d97f578a3bec9f65d659ed091b61f76a3b6a74e3f256e64c573efcbb8616c |
| 05-embedded-control-and-avionics/firmware/src/log.c | fe18b70ab0af88f862ff3b8ce0d4a2d3e60ca4bcdce9184ea046d4754349d173 |
| 05-embedded-control-and-avionics/firmware/src/crc.c | 643127d3f9cc5a9804a97561e7a3b1be6eb0c41e81c27c00702d217dfb2a7e6b |
| 05-embedded-control-and-avionics/firmware/src/payload_gate.c | 496c9f3c0bbf9260004da6402d97a5081c136ce7ed825e729e6ba3cc1c6017b0 |

GCC flags: `-std=c11 -Wall -Wextra -Werror -Wpedantic -Wconversion -Wshadow -Wstrict-prototypes -Wmissing-prototypes -Wdouble-promotion -Wundef -Wformat=2 -Wcast-qual -Wswitch-enum` plus `-fPIC -shared`.

## Scenario summary

| Metric | Value |
| :--- | :--- |
| Scenarios | 8 |
| Passed / failed | 8 / 0 |
| Total steps | 44 |
| Host-only / ctypes loaded | true / true |
| Target build executed | false |
| Hardware SIL / HIL executed | false / false |
| Physical execution | NOT_EXECUTED |
| Bench or field evidence | NONE |

| Scenario | Title | Steps | Expected states | Actual states | Release count | Deny reason | Fault reason | Latched mask | Pass |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| BR-01_nominal_release_cell2 | Nominal release of target cell 2 through ARM_REQUESTED, ARMED, APPROVAL_PENDING, RELEASE_READY, RELEASED and SAFE_LOCKED | 7 | 1; 2; 3; 4; 4; 5; 0 | 1; 2; 3; 4; 4; 5; 0 | 1 | 0 | 0 | 4 | true |
| BR-02_approval_expiry_denied | Approval timeout expiry in APPROVAL_PENDING denies with EXPIRED (6) and preserves zero releases | 5 | 1; 2; 3; 6; 0 | 1; 2; 3; 6; 0 | 0 | 6 | 0 | 0 | true |
| BR-03_approval_denied | Operator/HITL approval denial in APPROVAL_PENDING denies with APPROVAL (4) | 5 | 1; 2; 3; 6; 0 | 1; 2; 3; 6; 0 | 0 | 4 | 0 | 0 | true |
| BR-04_estop_in_armed | Emergency stop while ARMED clears latch rail and returns to SAFE_LOCKED with deny CRITICAL (8) | 3 | 1; 2; 0 | 1; 2; 0 | 0 | 8 | 0 | 0 | true |
| BR-05_tamper_fault_and_service_reset | Tamper enters FAULT_LOCKED with TAMPER (1); disarmed service reset returns SAFE_LOCKED without release | 2 | 7; 0 | 7; 0 | 0 | 0 | 1 | 0 | true |
| BR-06_same_cell_rearm_denied_site_guard | Rearming and arriving for the latched-out cell 2 is denied with SITE_GUARD (3) and no second release | 11 | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 1 | 3 | 0 | 4 | true |
| BR-07_wrong_cell_lost_during_pulse | Loss of a non-target cell during the release pulse enters FAULT_LOCKED with WRONG_CELL (3) and zero releases | 6 | 1; 2; 3; 4; 4; 7 | 1; 2; 3; 4; 4; 7 | 0 | 0 | 3 | 0 | true |
| BR-08_stale_approval_age_interlock_denied | Approval age 30001 ms above the 30000 ms timeout in APPROVAL_PENDING denies with INTERLOCK (5) | 5 | 1; 2; 3; 6; 0 | 1; 2; 3; 6; 0 | 0 | 5 | 0 | 0 | true |

## Step-level results

| Scenario | Step | Label | Expected states | Actual states | State | Return | Active mask | Releases | Deny reason | Fault reason | Rail | Driver | Pass |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| BR-01_nominal_release_cell2 | 1 | arm_request | 1; 2; 3; 4; 4; 5; 0 | 1; 2; 3; 4; 4; 5; 0 | 1 | 0 | 0 | 0 | 0 | 0 | false | false | true |
| BR-01_nominal_release_cell2 | 2 | armed | 1; 2; 3; 4; 4; 5; 0 | 1; 2; 3; 4; 4; 5; 0 | 2 | 0 | 0 | 0 | 0 | 0 | true | false | true |
| BR-01_nominal_release_cell2 | 3 | arrived_at_site | 1; 2; 3; 4; 4; 5; 0 | 1; 2; 3; 4; 4; 5; 0 | 3 | 0 | 0 | 0 | 0 | 0 | true | false | true |
| BR-01_nominal_release_cell2 | 4 | release_ready | 1; 2; 3; 4; 4; 5; 0 | 1; 2; 3; 4; 4; 5; 0 | 4 | 0 | 0 | 0 | 0 | 0 | true | false | true |
| BR-01_nominal_release_cell2 | 5 | pulse_cell_2 | 1; 2; 3; 4; 4; 5; 0 | 1; 2; 3; 4; 4; 5; 0 | 4 | 0 | 4 | 0 | 0 | 0 | true | true | true |
| BR-01_nominal_release_cell2 | 6 | release_confirmed | 1; 2; 3; 4; 4; 5; 0 | 1; 2; 3; 4; 4; 5; 0 | 5 | 0 | 0 | 1 | 0 | 0 | false | false | true |
| BR-01_nominal_release_cell2 | 7 | safe_locked_after_release | 1; 2; 3; 4; 4; 5; 0 | 1; 2; 3; 4; 4; 5; 0 | 0 | 0 | 0 | 1 | 0 | 0 | false | false | true |
| BR-02_approval_expiry_denied | 1 | arm_request | 1; 2; 3; 6; 0 | 1; 2; 3; 6; 0 | 1 | 0 | 0 | 0 | 0 | 0 | false | false | true |
| BR-02_approval_expiry_denied | 2 | armed | 1; 2; 3; 6; 0 | 1; 2; 3; 6; 0 | 2 | 0 | 0 | 0 | 0 | 0 | true | false | true |
| BR-02_approval_expiry_denied | 3 | arrived_at_site | 1; 2; 3; 6; 0 | 1; 2; 3; 6; 0 | 3 | 0 | 0 | 0 | 0 | 0 | true | false | true |
| BR-02_approval_expiry_denied | 4 | approval_elapsed_timeout | 1; 2; 3; 6; 0 | 1; 2; 3; 6; 0 | 6 | -6 | 0 | 0 | 6 | 0 | false | false | true |
| BR-02_approval_expiry_denied | 5 | safe_locked_after_expiry | 1; 2; 3; 6; 0 | 1; 2; 3; 6; 0 | 0 | 0 | 0 | 0 | 6 | 0 | false | false | true |
| BR-03_approval_denied | 1 | arm_request | 1; 2; 3; 6; 0 | 1; 2; 3; 6; 0 | 1 | 0 | 0 | 0 | 0 | 0 | false | false | true |
| BR-03_approval_denied | 2 | armed | 1; 2; 3; 6; 0 | 1; 2; 3; 6; 0 | 2 | 0 | 0 | 0 | 0 | 0 | true | false | true |
| BR-03_approval_denied | 3 | arrived_at_site | 1; 2; 3; 6; 0 | 1; 2; 3; 6; 0 | 3 | 0 | 0 | 0 | 0 | 0 | true | false | true |
| BR-03_approval_denied | 4 | approval_denied_bit | 1; 2; 3; 6; 0 | 1; 2; 3; 6; 0 | 6 | -6 | 0 | 0 | 4 | 0 | false | false | true |
| BR-03_approval_denied | 5 | safe_locked_after_denial | 1; 2; 3; 6; 0 | 1; 2; 3; 6; 0 | 0 | 0 | 0 | 0 | 4 | 0 | false | false | true |
| BR-04_estop_in_armed | 1 | arm_request | 1; 2; 0 | 1; 2; 0 | 1 | 0 | 0 | 0 | 0 | 0 | false | false | true |
| BR-04_estop_in_armed | 2 | armed | 1; 2; 0 | 1; 2; 0 | 2 | 0 | 0 | 0 | 0 | 0 | true | false | true |
| BR-04_estop_in_armed | 3 | estop_in_armed | 1; 2; 0 | 1; 2; 0 | 0 | -6 | 0 | 0 | 8 | 0 | false | false | true |
| BR-05_tamper_fault_and_service_reset | 1 | tamper_detected | 7; 0 | 7; 0 | 7 | -5 | 0 | 0 | 0 | 1 | false | false | true |
| BR-05_tamper_fault_and_service_reset | 2 | service_reset_disarmed | 7; 0 | 7; 0 | 0 | 0 | 0 | 0 | 0 | 1 | false | false | true |
| BR-06_same_cell_rearm_denied_site_guard | 1 | arm_request | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 1 | 0 | 0 | 0 | 0 | 0 | false | false | true |
| BR-06_same_cell_rearm_denied_site_guard | 2 | armed | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 2 | 0 | 0 | 0 | 0 | 0 | true | false | true |
| BR-06_same_cell_rearm_denied_site_guard | 3 | arrived_at_site | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 3 | 0 | 0 | 0 | 0 | 0 | true | false | true |
| BR-06_same_cell_rearm_denied_site_guard | 4 | release_ready | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 4 | 0 | 0 | 0 | 0 | 0 | true | false | true |
| BR-06_same_cell_rearm_denied_site_guard | 5 | pulse_cell_2 | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 4 | 0 | 4 | 0 | 0 | 0 | true | true | true |
| BR-06_same_cell_rearm_denied_site_guard | 6 | release_confirmed | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 5 | 0 | 0 | 1 | 0 | 0 | false | false | true |
| BR-06_same_cell_rearm_denied_site_guard | 7 | safe_locked_after_release | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 0 | 0 | 0 | 1 | 0 | 0 | false | false | true |
| BR-06_same_cell_rearm_denied_site_guard | 8 | rearm_request_after_release | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 1 | 0 | 0 | 1 | 0 | 0 | false | false | true |
| BR-06_same_cell_rearm_denied_site_guard | 9 | rearmed_after_release | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 2 | 0 | 0 | 1 | 0 | 0 | true | false | true |
| BR-06_same_cell_rearm_denied_site_guard | 10 | arrived_latched_cell_denied | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 6 | -6 | 0 | 1 | 3 | 0 | false | false | true |
| BR-06_same_cell_rearm_denied_site_guard | 11 | safe_locked_after_site_guard | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 1; 2; 3; 4; 4; 5; 0; 1; 2; 6; 0 | 0 | 0 | 0 | 1 | 3 | 0 | false | false | true |
| BR-07_wrong_cell_lost_during_pulse | 1 | arm_request | 1; 2; 3; 4; 4; 7 | 1; 2; 3; 4; 4; 7 | 1 | 0 | 0 | 0 | 0 | 0 | false | false | true |
| BR-07_wrong_cell_lost_during_pulse | 2 | armed | 1; 2; 3; 4; 4; 7 | 1; 2; 3; 4; 4; 7 | 2 | 0 | 0 | 0 | 0 | 0 | true | false | true |
| BR-07_wrong_cell_lost_during_pulse | 3 | arrived_at_site | 1; 2; 3; 4; 4; 7 | 1; 2; 3; 4; 4; 7 | 3 | 0 | 0 | 0 | 0 | 0 | true | false | true |
| BR-07_wrong_cell_lost_during_pulse | 4 | release_ready | 1; 2; 3; 4; 4; 7 | 1; 2; 3; 4; 4; 7 | 4 | 0 | 0 | 0 | 0 | 0 | true | false | true |
| BR-07_wrong_cell_lost_during_pulse | 5 | pulse_cell_2 | 1; 2; 3; 4; 4; 7 | 1; 2; 3; 4; 4; 7 | 4 | 0 | 4 | 0 | 0 | 0 | true | true | true |
| BR-07_wrong_cell_lost_during_pulse | 6 | wrong_cell_lost_during_pulse | 1; 2; 3; 4; 4; 7 | 1; 2; 3; 4; 4; 7 | 7 | -5 | 0 | 0 | 0 | 3 | false | false | true |
| BR-08_stale_approval_age_interlock_denied | 1 | arm_request | 1; 2; 3; 6; 0 | 1; 2; 3; 6; 0 | 1 | 0 | 0 | 0 | 0 | 0 | false | false | true |
| BR-08_stale_approval_age_interlock_denied | 2 | armed | 1; 2; 3; 6; 0 | 1; 2; 3; 6; 0 | 2 | 0 | 0 | 0 | 0 | 0 | true | false | true |
| BR-08_stale_approval_age_interlock_denied | 3 | arrived_at_site | 1; 2; 3; 6; 0 | 1; 2; 3; 6; 0 | 3 | 0 | 0 | 0 | 0 | 0 | true | false | true |
| BR-08_stale_approval_age_interlock_denied | 4 | approval_age_over_timeout | 1; 2; 3; 6; 0 | 1; 2; 3; 6; 0 | 6 | -6 | 0 | 0 | 5 | 0 | false | false | true |
| BR-08_stale_approval_age_interlock_denied | 5 | safe_locked_after_interlock | 1; 2; 3; 6; 0 | 1; 2; 3; 6; 0 | 0 | 0 | 0 | 0 | 5 | 0 | false | false | true |

## State and reason enumeration verified

| Symbol | Value |
| :--- | :--- |
| PG_STATE_SAFE_LOCKED | 0 |
| PG_STATE_ARM_REQUESTED | 1 |
| PG_STATE_ARMED | 2 |
| PG_STATE_APPROVAL_PENDING | 3 |
| PG_STATE_RELEASE_READY | 4 |
| PG_STATE_RELEASED | 5 |
| PG_STATE_DENIED | 6 |
| PG_STATE_FAULT_LOCKED | 7 |
| PG_DENY_SITE_GUARD | 3 |
| PG_DENY_APPROVAL | 4 |
| PG_DENY_INTERLOCK | 5 |
| PG_DENY_EXPIRED | 6 |
| PG_DENY_CRITICAL | 8 |
| PG_FAULT_TAMPER | 1 |
| PG_FAULT_WRONG_CELL | 3 |
| MKR_ERR_DENIED | -6 |
| MKR_ERR_FAULT | -5 |

## Boundary and limitations

- The bridge is a thin host adapter only; it calls the P5 simulated HAL and P5 gate, adds no latch/cell caller and no second release path, and cannot bypass any fail-closed interlock.
- No ARM cross-compiler, STM32H7 target build, target timing analysis, hardware SIL, HIL, bench, environmental, EMC, drop or field execution exists.
- The nominal, expiry, denial, emergency-stop, tamper/reset, same-cell rearm, wrong-cell and stale-approval scenarios demonstrate decision-logic feasibility on the host only; they are not physical evidence.
- No certification, compliance, production or operational-release claim is made; release authority remains `NONE_ADVISORY_ONLY_TO_P5_PLACEMENT_GATE`.
