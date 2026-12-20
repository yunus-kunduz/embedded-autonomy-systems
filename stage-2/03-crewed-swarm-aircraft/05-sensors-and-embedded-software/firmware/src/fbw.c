#include "csa_fbw.h"

static csa_fbw_mode_t g_mode;

static float clampf(float value, float limit)
{
    if (value > limit) {
        return limit;
    }
    if (value < -limit) {
        return -limit;
    }
    return value;
}

void csa_fbw_init(void)
{
    g_mode = CSA_FBW_NORMAL;
}

csa_fbw_mode_t csa_fbw_mode(void)
{
    return g_mode;
}

void csa_fbw_set_mode(csa_fbw_mode_t mode)
{
    g_mode = mode;
}

void csa_fbw_takeover(void)
{
    g_mode = CSA_FBW_DIRECT;
}

csa_fbw_output_t csa_fbw_update(
    const csa_state_t *state,
    float pitch_cmd,
    float roll_cmd,
    float yaw_cmd,
    float dt_s
)
{
    csa_fbw_output_t output = {0.0f, 0.0f, 0.0f, g_mode, false};
    float limit;

    if (state == NULL || !state->valid || dt_s <= 0.0f) {
        output.mode = CSA_FBW_SAFE_HOLD;
        return output;
    }
    switch (g_mode) {
    case CSA_FBW_NORMAL:
        limit = 1.0f;
        break;
    case CSA_FBW_ALTERNATE:
        limit = 0.8f;
        break;
    case CSA_FBW_DIRECT:
        limit = 0.6f;
        break;
    case CSA_FBW_SAFE_HOLD:
    default:
        output.mode = CSA_FBW_SAFE_HOLD;
        return output;
    }
    output.elevator = clampf(pitch_cmd - 0.10f * state->q_rad_s, limit);
    output.aileron = clampf(roll_cmd - 0.08f * state->p_rad_s, limit);
    output.rudder = clampf(yaw_cmd - 0.05f * state->r_rad_s, limit);
    output.valid = true;
    return output;
}
