/*
 * payload_gate.c — Single fail-closed payload gate
 * Proje 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems
 * Host-reference only: fiziksel donanıma yüklenebilir hale getirmek için
 * cross-compile ve donanım testi gereklidir.
 */

#include "payload_gate.h"
#include <stdio.h>
#include <string.h>

/* Global state */
static gate_state_t g_gate_state = GATE_STATE_LOCKED;
static gate_interlocks_t g_interlocks;
static payload_cell_t g_cells[2] = {
    { .cell_id = 1, .available = true, .latched_out = false, .release_count = 0 },
    { .cell_id = 2, .available = true, .latched_out = false, .release_count = 0 }
};
static uint32_t g_release_attempts = 0u;
static uint32_t g_release_successes = 0u;

/* Forward declarations */
static bool all_interlocks_ok(void);

/* -------------------------------------------------------------------------- */
/* Public API                                                                 */
/* -------------------------------------------------------------------------- */

void gate_init(void)
{
    g_gate_state = GATE_STATE_LOCKED;
    memset(&g_interlocks, 0, sizeof(g_interlocks));
    g_release_attempts = 0u;
    g_release_successes = 0u;
    for (int i = 0; i < 2; i++) {
        g_cells[i].available = true;
        g_cells[i].latched_out = false;
        g_cells[i].release_count = 0u;
    }
    printf("[GATE] Initialized. State: LOCKED. Cells available: 2\n");
}

gate_state_t gate_get_state(void)
{
    return g_gate_state;
}

bool gate_evaluate_interlocks(const gate_interlocks_t *interlocks)
{
    if (!interlocks) return false;

    g_interlocks = *interlocks;

    if (all_interlocks_ok()) {
        g_gate_state = GATE_STATE_ARMED;
        printf("[GATE] All interlocks OK. State: ARMED\n");
        return true;
    } else {
        g_gate_state = GATE_STATE_LOCKED;
        printf("[GATE] Interlocks not OK. State: LOCKED\n");
        return false;
    }
}

bool gate_arm(void)
{
    if (g_gate_state != GATE_STATE_ARMED) {
        printf("[GATE] Cannot arm: not in ARMED state\n");
        return false;
    }
    /* Arm is automatic when interlocks are OK */
    printf("[GATE] Armed. Waiting for crew approval...\n");
    return true;
}

bool gate_approve_crew(bool crew_approved)
{
    if (g_gate_state != GATE_STATE_ARMED) {
        printf("[GATE] Cannot approve: not in ARMED state\n");
        return false;
    }

    if (crew_approved) {
        g_gate_state = GATE_STATE_APPROVED;
        printf("[GATE] Crew approved. State: APPROVED\n");
        return true;
    } else {
        g_gate_state = GATE_STATE_LOCKED;
        printf("[GATE] Crew not approved. State: LOCKED\n");
        return false;
    }
}

bool gate_release(void)
{
    g_release_attempts++;

    if (g_gate_state != GATE_STATE_APPROVED) {
        printf("[GATE] Release denied: not in APPROVED state\n");
        return false;
    }

    /* Find first available cell */
    for (int i = 0; i < 2; i++) {
        if (g_cells[i].available && !g_cells[i].latched_out) {
            g_cells[i].available = false;
            g_cells[i].latched_out = true;
            g_cells[i].release_count++;
            g_release_successes++;
            g_gate_state = GATE_STATE_RELEASED;
            printf("[GATE] Payload released from cell %d. State: RELEASED. Latched out.\n",
                   g_cells[i].cell_id);
            return true;
        }
    }

    /* No available cells */
    printf("[GATE] Release denied: no available cells\n");
    g_gate_state = GATE_STATE_LOCKED;
    return false;
}

void gate_lock(void)
{
    g_gate_state = GATE_STATE_LOCKED;
    printf("[GATE] Locked. State: LOCKED\n");
}

bool gate_is_latched_out(uint8_t cell_id)
{
    if (cell_id < 1 || cell_id > 2) return false;
    return g_cells[cell_id - 1].latched_out;
}

uint8_t gate_get_available_cells(void)
{
    uint8_t count = 0;
    for (int i = 0; i < 2; i++) {
        if (g_cells[i].available && !g_cells[i].latched_out) count++;
    }
    return count;
}

/* -------------------------------------------------------------------------- */
/* Interlock check functions                                                  */
/* -------------------------------------------------------------------------- */

bool gate_check_operator_approval(void)
{
    return g_interlocks.operator_approval;
}

bool gate_check_site_surveyed(void)
{
    return g_interlocks.site_surveyed;
}

bool gate_check_draft_envelope(void)
{
    return g_interlocks.draft_envelope_ok;
}

bool gate_check_inventory_cell(void)
{
    return g_interlocks.inventory_cell_ok;
}

bool gate_check_mass_cg(void)
{
    return g_interlocks.mass_cg_ok;
}

bool gate_check_navigation_valid(void)
{
    return g_interlocks.navigation_valid;
}

bool gate_check_link_or_local(void)
{
    return g_interlocks.link_or_local_ok;
}

bool gate_check_vehicle_health(void)
{
    return g_interlocks.vehicle_health_ok;
}

bool gate_check_payload_door(void)
{
    return g_interlocks.payload_door_ok;
}

bool gate_check_area_clear(void)
{
    return g_interlocks.area_clear;
}

/* -------------------------------------------------------------------------- */
/* Internal                                                                   */
/* -------------------------------------------------------------------------- */

static bool all_interlocks_ok(void)
{
    return g_interlocks.operator_approval &&
           g_interlocks.site_surveyed &&
           g_interlocks.draft_envelope_ok &&
           g_interlocks.inventory_cell_ok &&
           g_interlocks.mass_cg_ok &&
           g_interlocks.navigation_valid &&
           g_interlocks.link_or_local_ok &&
           g_interlocks.vehicle_health_ok &&
           g_interlocks.payload_door_ok &&
           g_interlocks.area_clear;
}

/* End of file */