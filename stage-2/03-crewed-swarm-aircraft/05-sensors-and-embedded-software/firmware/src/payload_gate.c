#include "csa_payload_gate.h"

#include "csa_config.h"
#include "csa_hal.h"
#include "csa_watchdog.h"

static uint8_t cell_bit(uint8_t cell)
{
    return (uint8_t)(1u << cell);
}

static uint8_t interlock_reason(const csa_gate_inputs_t *inputs)
{
    if (!inputs->physical_armed) {
        return (uint8_t)CSA_DENY_NOT_ARMED;
    }
    if (!inputs->site_verified) {
        return (uint8_t)CSA_DENY_SITE;
    }
    if (!inputs->envelope_valid) {
        return (uint8_t)CSA_DENY_ENVELOPE;
    }
    if (!inputs->inventory_valid) {
        return (uint8_t)CSA_DENY_INVENTORY;
    }
    if (!inputs->authority_valid) {
        return (uint8_t)CSA_DENY_AUTHORITY;
    }
    if (!inputs->link_valid) {
        return (uint8_t)CSA_DENY_LINK;
    }
    if (!inputs->health_ok) {
        return (uint8_t)CSA_DENY_HEALTH;
    }
    if (!inputs->bay_open_locked) {
        return (uint8_t)CSA_DENY_BAY;
    }
    if (!inputs->area_clear) {
        return (uint8_t)CSA_DENY_AREA;
    }
    if (!inputs->crew_approval_valid) {
        return (uint8_t)CSA_DENY_APPROVAL;
    }
    if (!inputs->countdown_active) {
        return (uint8_t)CSA_DENY_COUNTDOWN;
    }
    return (uint8_t)CSA_DENY_NONE;
}

static void deenergize(csa_gate_t *gate)
{
    (void)csa_hal_release_rail_set(false);
    for (uint8_t cell = 0u; cell < CSA_GATE_CELLS; cell++) {
        (void)csa_hal_set_cell_driver(cell, false);
    }
    gate->active_mask = 0u;
    gate->active_cell = 0u;
}

static void enter(csa_gate_t *gate, csa_gate_state_t state, uint32_t now_ms)
{
    gate->state = state;
    gate->state_entry_ms = now_ms;
    if ((state != CSA_GATE_RELEASE_READY) && (state != CSA_GATE_FAULT_LOCKED)) {
        deenergize(gate);
    }
}

void csa_payload_gate_init(csa_gate_t *gate, uint32_t now_ms)
{
    if (gate == NULL) {
        return;
    }
    gate->state = CSA_GATE_SAFE_LOCKED;
    gate->release_count = 0u;
    gate->latched_mask = 0u;
    gate->active_mask = 0u;
    gate->active_cell = 0u;
    gate->deny_reason = (uint8_t)CSA_DENY_NONE;
    gate->state_entry_ms = now_ms;
    deenergize(gate);
}

bool csa_payload_gate_arm(
    csa_gate_t *gate,
    const csa_gate_inputs_t *inputs,
    uint32_t now_ms
)
{
    if (gate == NULL || inputs == NULL) {
        return false;
    }
    if (gate->state == CSA_GATE_FAULT_LOCKED) {
        gate->deny_reason = (uint8_t)CSA_DENY_FAULT;
        return false;
    }
    if (gate->state == CSA_GATE_RELEASE_READY) {
        gate->deny_reason = (uint8_t)CSA_DENY_CONFIRM;
        return false;
    }
    if (inputs->target_cell >= CSA_GATE_CELLS) {
        gate->deny_reason = (uint8_t)CSA_DENY_INVENTORY;
        return false;
    }
    if ((gate->latched_mask & cell_bit(inputs->target_cell)) != 0u) {
        gate->deny_reason = (uint8_t)CSA_DENY_REARM;
        enter(gate, CSA_GATE_DENIED, now_ms);
        return false;
    }
    if (!inputs->physical_armed) {
        gate->deny_reason = (uint8_t)CSA_DENY_NOT_ARMED;
        enter(gate, CSA_GATE_DENIED, now_ms);
        return false;
    }
    if (!inputs->site_verified || !inputs->inventory_valid ||
        !inputs->authority_valid || !inputs->health_ok) {
        gate->deny_reason = interlock_reason(inputs);
        enter(gate, CSA_GATE_DENIED, now_ms);
        return false;
    }
    gate->deny_reason = (uint8_t)CSA_DENY_NONE;
    enter(gate, CSA_GATE_ARM_REQUESTED, now_ms);
    return true;
}

bool csa_payload_gate_request_release(
    csa_gate_t *gate,
    const csa_gate_inputs_t *inputs,
    uint32_t now_ms
)
{
    if (gate == NULL || inputs == NULL) {
        return false;
    }
    if (gate->state != CSA_GATE_ARMED) {
        gate->deny_reason = (uint8_t)CSA_DENY_NOT_ARMED;
        return false;
    }
    if (!inputs->crew_approval_valid) {
        gate->deny_reason = (uint8_t)CSA_DENY_APPROVAL;
        enter(gate, CSA_GATE_DENIED, now_ms);
        return false;
    }
    gate->deny_reason = (uint8_t)CSA_DENY_NONE;
    enter(gate, CSA_GATE_APPROVAL_PENDING, now_ms);
    return true;
}

void csa_payload_gate_step(
    csa_gate_t *gate,
    const csa_gate_inputs_t *inputs,
    uint32_t now_ms
)
{
    uint8_t reason;

    if (gate == NULL || inputs == NULL) {
        return;
    }
    if (csa_watchdog_safe_state()) {
        deenergize(gate);
        gate->deny_reason = (uint8_t)CSA_DENY_FAULT;
        gate->state = CSA_GATE_FAULT_LOCKED;
        return;
    }
    if (gate->state == CSA_GATE_FAULT_LOCKED) {
        deenergize(gate);
        return;
    }
    if (!inputs->physical_armed) {
        gate->deny_reason = (uint8_t)CSA_DENY_NOT_ARMED;
        enter(gate, CSA_GATE_SAFE_LOCKED, now_ms);
        return;
    }
    switch (gate->state) {
    case CSA_GATE_ARM_REQUESTED:
        if (!inputs->site_verified || !inputs->inventory_valid ||
            !inputs->authority_valid || !inputs->health_ok) {
            gate->deny_reason = interlock_reason(inputs);
            enter(gate, CSA_GATE_DENIED, now_ms);
        } else {
            enter(gate, CSA_GATE_ARMED, now_ms);
        }
        break;
    case CSA_GATE_APPROVAL_PENDING:
        reason = interlock_reason(inputs);
        if (reason != (uint8_t)CSA_DENY_NONE) {
            gate->deny_reason = reason;
            enter(gate, CSA_GATE_DENIED, now_ms);
        } else {
            enter(gate, CSA_GATE_RELEASE_READY, now_ms);
        }
        break;
    case CSA_GATE_RELEASE_READY:
        if (gate->active_mask == 0u) {
            if (inputs->target_cell >= CSA_GATE_CELLS ||
                (gate->latched_mask & cell_bit(inputs->target_cell)) != 0u) {
                gate->deny_reason = (uint8_t)CSA_DENY_REARM;
                enter(gate, CSA_GATE_FAULT_LOCKED, now_ms);
                break;
            }
            (void)csa_hal_release_rail_set(true);
            (void)csa_hal_set_cell_driver(inputs->target_cell, true);
            gate->active_mask = cell_bit(inputs->target_cell);
            gate->active_cell = inputs->target_cell;
            gate->state_entry_ms = now_ms;
        } else if ((now_ms - gate->state_entry_ms) >= CSA_RELEASE_PULSE_MS) {
            bool confirmed = csa_hal_read_release_confirm(gate->active_cell);
            deenergize(gate);
            if (confirmed) {
                gate->release_count++;
                gate->latched_mask |= cell_bit(inputs->target_cell);
                enter(gate, CSA_GATE_RELEASED, now_ms);
            } else {
                gate->deny_reason = (uint8_t)CSA_DENY_CONFIRM;
                enter(gate, CSA_GATE_FAULT_LOCKED, now_ms);
            }
        } else {
            /* Pulse in progress. */
        }
        break;
    case CSA_GATE_RELEASED:
        enter(gate, CSA_GATE_SAFE_LOCKED, now_ms);
        break;
    case CSA_GATE_DENIED:
        if (!inputs->crew_approval_valid) {
            enter(gate, CSA_GATE_SAFE_LOCKED, now_ms);
        }
        break;
    case CSA_GATE_FAULT_LOCKED:
    case CSA_GATE_SAFE_LOCKED:
    case CSA_GATE_ARMED:
    default:
        deenergize(gate);
        break;
    }
}

bool csa_payload_gate_service_reset(csa_gate_t *gate, bool safe_verified, uint32_t now_ms)
{
    if (gate == NULL || gate->state != CSA_GATE_FAULT_LOCKED || !safe_verified) {
        return false;
    }
    gate->deny_reason = (uint8_t)CSA_DENY_NONE;
    enter(gate, CSA_GATE_SAFE_LOCKED, now_ms);
    return true;
}
