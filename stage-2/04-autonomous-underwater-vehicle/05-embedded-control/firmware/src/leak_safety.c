#include "leak_safety.h"

#include <stddef.h>

void auv_safety_init(auv_safety_out_t *out)
{
    if (out == NULL) {
        return;
    }
    out->state = AUV_SAFETY_NORMAL;
    out->motor_enabled = true;
    out->payload_locked = false;
    out->ascent_cmd = false;
    out->faults = 0u;
}

void auv_safety_step(const auv_inputs_t *in, bool watchdog_ok, auv_safety_out_t *out)
{
    if (in == NULL || out == NULL) {
        return;
    }
    auv_safety_init(out);

    if (!watchdog_ok) {
        out->faults |= AUV_FAULT_WATCHDOG;
        out->state = AUV_SAFETY_LOCKOUT;
        out->motor_enabled = false;
        out->payload_locked = true;
        out->ascent_cmd = true;
    }
    if (in->battery_temp_c > AUV_MAX_BATTERY_TEMP_C) {
        out->faults |= AUV_FAULT_OVERTEMP;
        out->state = AUV_SAFETY_LOCKOUT;
        out->motor_enabled = false;
        out->payload_locked = true;
        out->ascent_cmd = true;
    }
    if (in->leak_detected) {
        out->faults |= AUV_FAULT_LEAK;
        if (out->state != AUV_SAFETY_LOCKOUT) {
            out->state = AUV_SAFETY_ASCENT;
        }
        out->motor_enabled = false;
        out->payload_locked = true;
        out->ascent_cmd = true;
    }
    if (in->depth_m > AUV_OVERDEPTH_M) {
        out->faults |= AUV_FAULT_DEPTH;
        if (out->state != AUV_SAFETY_LOCKOUT) {
            out->state = AUV_SAFETY_ASCENT;
        }
        out->motor_enabled = false;
        out->ascent_cmd = true;
    }
    if (in->battery_pct < AUV_MIN_BATTERY_PCT) {
        out->faults |= AUV_FAULT_OVERTEMP;
        if (out->state == AUV_SAFETY_NORMAL) {
            out->state = AUV_SAFETY_ASCENT;
        }
        out->ascent_cmd = true;
        out->payload_locked = true;
    }
    if (in->operator_inhibit) {
        out->payload_locked = true;
    }
    if (out->ascent_cmd && !in->ascent_available) {
        /* The command stays recorded; the operator procedure covers blocked ascent. */
        out->faults |= AUV_FAULT_DEPTH;
    }
}
