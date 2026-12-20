#ifndef TEST_SUITE_H
#define TEST_SUITE_H

void test_fbw_normal_clamps(void);
void test_fbw_direct_clamps(void);
void test_fbw_takeover_selects_direct(void);
void test_fbw_invalid_state_is_safe_hold(void);
void test_air_data_majority(void);
void test_air_data_one_stale(void);
void test_air_data_disagreement_faults(void);
void test_air_data_insufficient_sources(void);
void test_gate_nominal_release(void);
void test_gate_each_interlock_denies(void);
void test_gate_unconfirmed_release_faults(void);
void test_gate_same_cell_rearm_denied(void);
void test_gate_one_hot_all_cells(void);
void test_gate_service_reset(void);
void test_scheduler_periodic(void);
void test_scheduler_multi_rate(void);
void test_watchdog_detects_missed_kick(void);
void test_ipc_roundtrip(void);
void test_ipc_rejects_corruption(void);
void test_ipc_rejects_sequence(void);
void test_log_ring_buffer(void);
void test_app_runs(void);
void test_hal_sim_interface(void);
void test_gate_denied_clears_to_safe(void);
void test_gate_arm_while_ready_denied(void);
void test_gate_invalid_cell_denied(void);
void test_gate_watchdog_forces_fault(void);
void test_fbw_alternate_and_zero_dt(void);
void test_ipc_edge_cases(void);

#endif /* TEST_SUITE_H */
