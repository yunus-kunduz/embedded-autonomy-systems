#include "csa_config.h"
#include "csa_hal.h"
#include "csa_payload_gate.h"
#include "csa_watchdog.h"
#include "test_runner.h"
#include "test_suite.h"

static csa_gate_inputs_t good_inputs(void)
{
    csa_gate_inputs_t inputs;
    inputs.physical_armed = true;
    inputs.crew_approval_valid = true;
    inputs.site_verified = true;
    inputs.envelope_valid = true;
    inputs.inventory_valid = true;
    inputs.authority_valid = true;
    inputs.link_valid = true;
    inputs.health_ok = true;
    inputs.bay_open_locked = true;
    inputs.area_clear = true;
    inputs.countdown_active = true;
    inputs.target_cell = 2u;
    return inputs;
}

static void all_energy_off(void)
{
    CHECK(!csa_hal_release_rail());
    for (uint8_t cell = 0u; cell < CSA_GATE_CELLS; cell++) {
        CHECK(!csa_hal_cell_driver(cell));
    }
}

static void prepare(void)
{
    (void)csa_hal_init();
    csa_hal_set_physical_arm(true);
    csa_watchdog_init(0u);
}

static void run_to_pending(csa_gate_t *gate, csa_gate_inputs_t *inputs, uint32_t now)
{
    csa_payload_gate_init(gate, now);
    CHECK(csa_payload_gate_arm(gate, inputs, now));
    csa_payload_gate_step(gate, inputs, now);
    CHECK_EQ(gate->state, CSA_GATE_ARMED);
    CHECK(csa_payload_gate_request_release(gate, inputs, now));
    CHECK_EQ(gate->state, CSA_GATE_APPROVAL_PENDING);
}

static void run_to_ready(csa_gate_t *gate, csa_gate_inputs_t *inputs, uint32_t now)
{
    run_to_pending(gate, inputs, now);
    csa_payload_gate_step(gate, inputs, now);
    CHECK_EQ(gate->state, CSA_GATE_RELEASE_READY);
}

void test_gate_nominal_release(void)
{
    csa_gate_inputs_t inputs = good_inputs();
    csa_gate_t gate;
    const uint32_t now = 0u;
    prepare();
    run_to_ready(&gate, &inputs, now);
    csa_payload_gate_step(&gate, &inputs, now);
    CHECK_EQ(gate.active_mask, 0x04u);
    CHECK(csa_hal_release_rail());
    CHECK(csa_hal_cell_driver(2u));
    csa_hal_set_release_confirm(2u, true);
    csa_payload_gate_step(&gate, &inputs, now + CSA_RELEASE_PULSE_MS);
    CHECK_EQ(gate.state, CSA_GATE_RELEASED);
    CHECK_EQ(gate.release_count, 1u);
    CHECK_EQ(gate.latched_mask, 0x04u);
    CHECK(!csa_hal_release_rail());
    csa_payload_gate_step(&gate, &inputs, now + CSA_RELEASE_PULSE_MS + 1u);
    CHECK_EQ(gate.state, CSA_GATE_SAFE_LOCKED);
}

void test_gate_each_interlock_denies(void)
{
    for (unsigned field = 0u; field < CSA_GATE_INTERLOCKS; field++) {
        csa_gate_inputs_t inputs = good_inputs();
        csa_gate_t gate;
        const uint32_t now = 0u;
        prepare();
        run_to_pending(&gate, &inputs, now);
        switch (field) {
        case 0u:
            inputs.physical_armed = false;
            break;
        case 1u:
            inputs.crew_approval_valid = false;
            break;
        case 2u:
            inputs.site_verified = false;
            break;
        case 3u:
            inputs.envelope_valid = false;
            break;
        case 4u:
            inputs.inventory_valid = false;
            break;
        case 5u:
            inputs.authority_valid = false;
            break;
        case 6u:
            inputs.link_valid = false;
            break;
        case 7u:
            inputs.health_ok = false;
            break;
        case 8u:
            inputs.bay_open_locked = false;
            break;
        case 9u:
            inputs.area_clear = false;
            break;
        default:
            inputs.countdown_active = false;
            break;
        }
        csa_payload_gate_step(&gate, &inputs, now);
        CHECK(gate.state != CSA_GATE_RELEASE_READY);
        CHECK(gate.state == CSA_GATE_DENIED || gate.state == CSA_GATE_SAFE_LOCKED);
        CHECK(gate.deny_reason != 0u);
        CHECK_EQ(gate.release_count, 0u);
        all_energy_off();
    }
}

void test_gate_unconfirmed_release_faults(void)
{
    csa_gate_inputs_t inputs = good_inputs();
    csa_gate_t gate;
    const uint32_t now = 0u;
    prepare();
    run_to_ready(&gate, &inputs, now);
    csa_payload_gate_step(&gate, &inputs, now);
    CHECK_EQ(gate.active_mask, 0x04u);
    csa_payload_gate_step(&gate, &inputs, now + CSA_RELEASE_PULSE_MS);
    CHECK_EQ(gate.state, CSA_GATE_FAULT_LOCKED);
    CHECK_EQ(gate.release_count, 0u);
    CHECK_EQ(gate.deny_reason, (uint8_t)CSA_DENY_CONFIRM);
    all_energy_off();
}

void test_gate_same_cell_rearm_denied(void)
{
    csa_gate_inputs_t inputs = good_inputs();
    csa_gate_t gate;
    const uint32_t now = 0u;
    prepare();
    run_to_ready(&gate, &inputs, now);
    csa_payload_gate_step(&gate, &inputs, now);
    csa_hal_set_release_confirm(2u, true);
    csa_payload_gate_step(&gate, &inputs, now + CSA_RELEASE_PULSE_MS);
    csa_payload_gate_step(&gate, &inputs, now + CSA_RELEASE_PULSE_MS + 1u);
    CHECK_EQ(gate.state, CSA_GATE_SAFE_LOCKED);
    CHECK(!csa_payload_gate_arm(&gate, &inputs, now + 2u));
    CHECK_EQ(gate.deny_reason, (uint8_t)CSA_DENY_REARM);
}

void test_gate_one_hot_all_cells(void)
{
    for (uint8_t cell = 0u; cell < CSA_GATE_CELLS; cell++) {
        csa_gate_inputs_t inputs = good_inputs();
        csa_gate_t gate;
        const uint32_t now = 0u;
        inputs.target_cell = cell;
        prepare();
        run_to_ready(&gate, &inputs, now);
        csa_payload_gate_step(&gate, &inputs, now);
        CHECK_EQ(gate.active_mask, (uint8_t)(1u << cell));
        CHECK(csa_hal_cell_driver(cell));
        csa_hal_set_release_confirm(cell, true);
        csa_payload_gate_step(&gate, &inputs, now + CSA_RELEASE_PULSE_MS);
        CHECK_EQ(gate.release_count, 1u);
        CHECK_EQ(gate.latched_mask, (uint8_t)(1u << cell));
    }
}

void test_gate_service_reset(void)
{
    csa_gate_inputs_t inputs = good_inputs();
    csa_gate_t gate;
    const uint32_t now = 0u;
    prepare();
    run_to_ready(&gate, &inputs, now);
    csa_payload_gate_step(&gate, &inputs, now);
    csa_payload_gate_step(&gate, &inputs, now + CSA_RELEASE_PULSE_MS);
    CHECK_EQ(gate.state, CSA_GATE_FAULT_LOCKED);
    CHECK(!csa_payload_gate_service_reset(&gate, false, now + 2u));
    CHECK_EQ(gate.state, CSA_GATE_FAULT_LOCKED);
    CHECK(csa_payload_gate_service_reset(&gate, true, now + 3u));
    CHECK_EQ(gate.state, CSA_GATE_SAFE_LOCKED);
    CHECK_EQ(gate.deny_reason, (uint8_t)CSA_DENY_NONE);
}

void test_gate_denied_clears_to_safe(void)
{
    csa_gate_inputs_t inputs = good_inputs();
    csa_gate_t gate;
    const uint32_t now = 0u;
    prepare();
    run_to_pending(&gate, &inputs, now);
    inputs.crew_approval_valid = false;
    csa_payload_gate_step(&gate, &inputs, now);
    CHECK_EQ(gate.state, CSA_GATE_DENIED);
    csa_payload_gate_step(&gate, &inputs, now + 1u);
    CHECK_EQ(gate.state, CSA_GATE_SAFE_LOCKED);
}

void test_gate_arm_while_ready_denied(void)
{
    csa_gate_inputs_t inputs = good_inputs();
    csa_gate_t gate;
    const uint32_t now = 0u;
    prepare();
    run_to_ready(&gate, &inputs, now);
    CHECK(!csa_payload_gate_arm(&gate, &inputs, now));
    CHECK_EQ(gate.deny_reason, (uint8_t)CSA_DENY_CONFIRM);
}

void test_gate_invalid_cell_denied(void)
{
    csa_gate_inputs_t inputs = good_inputs();
    csa_gate_t gate;
    const uint32_t now = 0u;
    inputs.target_cell = 9u;
    prepare();
    csa_payload_gate_init(&gate, now);
    CHECK(!csa_payload_gate_arm(&gate, &inputs, now));
    CHECK_EQ(gate.deny_reason, (uint8_t)CSA_DENY_INVENTORY);
}

void test_gate_watchdog_forces_fault(void)
{
    csa_gate_inputs_t inputs = good_inputs();
    csa_gate_t gate;
    const uint32_t now = 0u;
    prepare();
    run_to_ready(&gate, &inputs, now);
    csa_payload_gate_step(&gate, &inputs, now);
    CHECK_EQ(gate.active_mask, 0x04u);
    csa_watchdog_force_safe();
    csa_payload_gate_step(&gate, &inputs, now + 1u);
    CHECK_EQ(gate.state, CSA_GATE_FAULT_LOCKED);
    CHECK_EQ(gate.active_mask, 0u);
    CHECK(!csa_hal_release_rail());
    csa_watchdog_init(0u);
}
