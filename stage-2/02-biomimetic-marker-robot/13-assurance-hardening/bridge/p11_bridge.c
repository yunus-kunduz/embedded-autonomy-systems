/* SPDX-License-Identifier: MIT
 * P11 host-only SIL feasibility bridge to the P5 single placement gate.
 *
 * Flag bit assignment (bit 0 is least significant):
 *   0 inputs_fresh, 1 site_verified, 2 geofence_valid, 3 clearance_clear,
 *   4 cell_present_locked, 5 approval_valid, 6 authority_link_valid,
 *   7 health_ok, 8 localization_valid, 9 stationary_stance,
 *   10 rail_continuity_ok, 11 config_valid, 12 no_critical_fault,
 *   13 tamper_clear, 14 tamper_detected, 15 bay_closed_seal_ok,
 *   16 bms_env_in_limits, 17 payload_count_available, 18 self_test_pass,
 *   19 operator_arm_request, 20 operator_cancel, 21 arrived_at_site,
 *   22 approval_denied, 23 estop, 24 target_cell_valid,
 *   25 service_reset_confirmed.
 */
#include "p11_bridge.h"

#include <string.h>

#include "mkr_hal.h"
#include "mkr_log.h"
#include "mkr_payload_gate.h"

static mkr_pg_t g_gate;
static mkr_log_t g_log;

static bool bridge_flag(uint32_t flags, unsigned bit)
{
    return ((flags >> bit) & 1u) != 0u;
}

void p11_bridge_init(uint64_t now_us, int arm_switch_armed)
{
    hal_init();
    log_init(&g_log);
    pg_init(&g_gate, &g_log, now_us);
    hal_sim_set_input(HAL_PIN_ARM_SWITCH_ARMED, arm_switch_armed != 0);
}

void p11_bridge_set_arm_switch(int arm_switch_armed)
{
    hal_sim_set_input(HAL_PIN_ARM_SWITCH_ARMED, arm_switch_armed != 0);
}

int p11_bridge_step(uint32_t flags, uint8_t target_cell, uint32_t approval_age_ms,
                    uint32_t approval_timeout_ms, uint64_t now_us, uint32_t presence_mask)
{
    mkr_pg_inputs_t in;
    unsigned index = 0u;

    (void)memset(&in, 0, sizeof(in));
    in.inputs_fresh = bridge_flag(flags, 0u);
    in.site_verified = bridge_flag(flags, 1u);
    in.geofence_valid = bridge_flag(flags, 2u);
    in.clearance_clear = bridge_flag(flags, 3u);
    in.cell_present_locked = bridge_flag(flags, 4u);
    in.approval_valid = bridge_flag(flags, 5u);
    in.authority_link_valid = bridge_flag(flags, 6u);
    in.health_ok = bridge_flag(flags, 7u);
    in.localization_valid = bridge_flag(flags, 8u);
    in.stationary_stance = bridge_flag(flags, 9u);
    in.rail_continuity_ok = bridge_flag(flags, 10u);
    in.config_valid = bridge_flag(flags, 11u);
    in.no_critical_fault = bridge_flag(flags, 12u);
    in.tamper_clear = bridge_flag(flags, 13u);
    in.tamper_detected = bridge_flag(flags, 14u);
    in.bay_closed_seal_ok = bridge_flag(flags, 15u);
    in.bms_env_in_limits = bridge_flag(flags, 16u);
    in.payload_count_available = bridge_flag(flags, 17u);
    in.self_test_pass = bridge_flag(flags, 18u);
    in.operator_arm_request = bridge_flag(flags, 19u);
    in.operator_cancel = bridge_flag(flags, 20u);
    in.arrived_at_site = bridge_flag(flags, 21u);
    in.approval_denied = bridge_flag(flags, 22u);
    in.estop = bridge_flag(flags, 23u);
    in.target_cell_valid = bridge_flag(flags, 24u);
    in.service_reset_confirmed = bridge_flag(flags, 25u);
    in.target_cell = target_cell;
    in.approval_age_ms = approval_age_ms;
    in.approval_timeout_ms = approval_timeout_ms;
    for (index = 0u; index < (unsigned)MKR_CELL_COUNT; ++index) {
        in.presence[index] = ((presence_mask >> index) & 1u) != 0u;
    }
    return (int)pg_step(&g_gate, &in, now_us);
}

int p11_bridge_state(void)
{
    return (int)g_gate.state;
}

uint8_t p11_bridge_active_mask(void)
{
    return pg_active_cell_mask(&g_gate);
}

uint8_t p11_bridge_latched_mask(void)
{
    return g_gate.latched_out_mask;
}

uint32_t p11_bridge_release_count(void)
{
    return pg_release_count(&g_gate);
}

uint32_t p11_bridge_deny_count(void)
{
    return g_gate.deny_count;
}

uint32_t p11_bridge_fault_count(void)
{
    return g_gate.fault_count;
}

uint32_t p11_bridge_last_deny_reason(void)
{
    return g_gate.last_deny_reason;
}

uint32_t p11_bridge_last_fault_reason(void)
{
    return g_gate.last_fault_reason;
}

int p11_bridge_rail_powered(void)
{
    return pg_latch_rail_powered(&g_gate) ? 1 : 0;
}

int p11_bridge_any_driver_on(void)
{
    return hal_active_cell_mask() != 0u ? 1 : 0;
}
