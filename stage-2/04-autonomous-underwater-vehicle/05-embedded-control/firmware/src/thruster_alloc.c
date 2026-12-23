#include "thruster_alloc.h"

#include <math.h>
#include <stddef.h>

static float alloc_clamp(float value, float low, float high)
{
    if (value < low) {
        return low;
    }
    if (value > high) {
        return high;
    }
    return value;
}

void auv_alloc_init(auv_thrust_cmd_t *out)
{
    int i;

    if (out == NULL) {
        return;
    }
    for (i = 0; i < AUV_THRUSTER_COUNT; i++) {
        out->cmd[i] = 0.0f;
        out->failed[i] = false;
    }
    out->saturated = false;
    out->degraded = false;
    out->active_count = AUV_THRUSTER_COUNT;
}

void auv_alloc_fail_thruster(auv_thrust_cmd_t *out, int index, bool failed)
{
    int active = 0;
    int i;

    if (out == NULL || index < 0 || index >= AUV_THRUSTER_COUNT) {
        return;
    }
    out->failed[index] = failed;
    for (i = 0; i < AUV_THRUSTER_COUNT; i++) {
        if (!out->failed[i]) {
            active++;
        }
    }
    out->active_count = active;
    out->degraded = active < AUV_THRUSTER_COUNT;
}

void auv_alloc_thrust(float surge, float sway, float yaw, float heave, auv_thrust_cmd_t *out)
{
    float horiz[4];
    float max_h = 0.0f;
    float scale = 1.0f;
    int vertical_active = 0;
    int i;

    if (out == NULL || !isfinite(surge) || !isfinite(sway) || !isfinite(yaw) || !isfinite(heave)) {
        return;
    }
    out->saturated = false;
    horiz[0] = surge + sway - yaw;
    horiz[1] = surge - sway - yaw;
    horiz[2] = surge - sway + yaw;
    horiz[3] = surge + sway + yaw;
    for (i = 0; i < 4; i++) {
        if (!out->failed[i]) {
            max_h = fmaxf(max_h, fabsf(horiz[i]));
        }
    }
    if (max_h > 1.0f) {
        scale = 1.0f / max_h;
        out->saturated = true;
    }
    for (i = 0; i < 4; i++) {
        out->cmd[i] = out->failed[i] ? 0.0f : alloc_clamp(horiz[i] * scale, -1.0f, 1.0f);
    }
    for (i = 4; i < AUV_THRUSTER_COUNT; i++) {
        out->cmd[i] = 0.0f;
        if (!out->failed[i]) {
            vertical_active++;
        }
    }
    if (vertical_active > 0) {
        float share = heave / (float)vertical_active;
        if (fabsf(share) > 1.0f) {
            out->saturated = true;
        }
        for (i = 4; i < AUV_THRUSTER_COUNT; i++) {
            out->cmd[i] = out->failed[i] ? 0.0f : alloc_clamp(share, -1.0f, 1.0f);
        }
    } else if (fabsf(heave) > 0.0f) {
        out->saturated = true;
    }
}
