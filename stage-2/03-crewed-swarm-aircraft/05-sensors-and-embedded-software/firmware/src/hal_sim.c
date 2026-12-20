#include <string.h>

#include "csa_config.h"
#include "csa_hal.h"

static csa_state_t g_state;
static bool g_rail;
static bool g_cell[CSA_GATE_CELLS];
static bool g_confirm[CSA_GATE_CELLS];
static bool g_physical_arm;
static float g_surface[4];

bool csa_hal_init(void)
{
    (void)memset(&g_state, 0, sizeof(g_state));
    (void)memset(g_cell, 0, sizeof(g_cell));
    (void)memset(g_confirm, 0, sizeof(g_confirm));
    (void)memset(g_surface, 0, sizeof(g_surface));
    g_rail = false;
    g_physical_arm = false;
    g_state.valid = true;
    return true;
}

bool csa_hal_read_state(csa_state_t *state)
{
    if (state == NULL) {
        return false;
    }
    *state = g_state;
    return g_state.valid;
}

void csa_hal_write_surface(uint8_t channel, float command)
{
    if (channel < 4u) {
        g_surface[channel] = command;
    }
}

bool csa_hal_release_rail_set(bool enabled)
{
    g_rail = enabled;
    return true;
}

bool csa_hal_set_cell_driver(uint8_t cell, bool enabled)
{
    if (cell >= CSA_GATE_CELLS) {
        return false;
    }
    g_cell[cell] = enabled;
    return true;
}

bool csa_hal_read_release_confirm(uint8_t cell)
{
    if (cell >= CSA_GATE_CELLS) {
        return false;
    }
    return g_confirm[cell];
}

bool csa_hal_physical_arm(void)
{
    return g_physical_arm;
}

void csa_hal_set_physical_arm(bool armed)
{
    g_physical_arm = armed;
}

void csa_hal_set_release_confirm(uint8_t cell, bool confirmed)
{
    if (cell < CSA_GATE_CELLS) {
        g_confirm[cell] = confirmed;
    }
}

bool csa_hal_release_rail(void)
{
    return g_rail;
}

bool csa_hal_cell_driver(uint8_t cell)
{
    if (cell >= CSA_GATE_CELLS) {
        return false;
    }
    return g_cell[cell];
}

void csa_hal_inject_state(float pitch_rate, bool valid)
{
    g_state.q_rad_s = pitch_rate;
    g_state.valid = valid;
}
