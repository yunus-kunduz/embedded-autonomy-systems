#include "test_runner.h"
#include "test_suite.h"

unsigned g_checks;
unsigned g_failures;

int main(void)
{
    RUN_TEST(test_fbw_normal_clamps);
    RUN_TEST(test_fbw_direct_clamps);
    RUN_TEST(test_fbw_takeover_selects_direct);
    RUN_TEST(test_fbw_invalid_state_is_safe_hold);
    RUN_TEST(test_air_data_majority);
    RUN_TEST(test_air_data_one_stale);
    RUN_TEST(test_air_data_disagreement_faults);
    RUN_TEST(test_air_data_insufficient_sources);
    RUN_TEST(test_gate_nominal_release);
    RUN_TEST(test_gate_each_interlock_denies);
    RUN_TEST(test_gate_unconfirmed_release_faults);
    RUN_TEST(test_gate_same_cell_rearm_denied);
    RUN_TEST(test_gate_one_hot_all_cells);
    RUN_TEST(test_gate_service_reset);
    RUN_TEST(test_scheduler_periodic);
    RUN_TEST(test_scheduler_multi_rate);
    RUN_TEST(test_watchdog_detects_missed_kick);
    RUN_TEST(test_ipc_roundtrip);
    RUN_TEST(test_ipc_rejects_corruption);
    RUN_TEST(test_ipc_rejects_sequence);
    RUN_TEST(test_ipc_edge_cases);
    RUN_TEST(test_log_ring_buffer);
    RUN_TEST(test_app_runs);
    RUN_TEST(test_hal_sim_interface);
    RUN_TEST(test_gate_denied_clears_to_safe);
    RUN_TEST(test_gate_arm_while_ready_denied);
    RUN_TEST(test_gate_invalid_cell_denied);
    RUN_TEST(test_gate_watchdog_forces_fault);
    RUN_TEST(test_fbw_alternate_and_zero_dt);
    (void)printf("TEST_SUMMARY checks=%u failures=%u failed_tests=%u\n", g_checks, g_failures, g_failures);
    return (g_failures == 0u) ? 0 : 1;
}
