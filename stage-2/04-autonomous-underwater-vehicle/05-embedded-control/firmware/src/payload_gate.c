#include "payload_gate.h"

#include <stddef.h>

static const char *const INTERLOCK_NAMES[AUV_PAYLOAD_INTERLOCK_COUNT] = {
    "operator_approval",
    "site_surveyed",
    "depth_envelope",
    "inventory_cell",
    "mass_cg",
    "navigation_valid",
    "link_or_local_authority",
    "vehicle_health",
    "payload_door",
    "area_clear"
};

void auv_payload_init(auv_payload_out_t *out)
{
    if (out == NULL) {
        return;
    }
    out->state = AUV_PAYLOAD_SAFE;
    out->release_energized = false;
    out->latch_used = false;
    out->released_count = 0;
}

const char *auv_payload_interlock_name(int index)
{
    if (index < 0 || index >= AUV_PAYLOAD_INTERLOCK_COUNT) {
        return "invalid";
    }
    return INTERLOCK_NAMES[index];
}

void auv_payload_step(const auv_payload_in_t *in, auv_payload_out_t *out)
{
    bool all = true;
    int i;

    if (in == NULL || out == NULL) {
        return;
    }
    out->release_energized = false;
    if (out->latch_used) {
        out->state = AUV_PAYLOAD_FAULT_LOCKED;
        return;
    }
    for (i = 0; i < AUV_PAYLOAD_INTERLOCK_COUNT; i++) {
        if (!in->interlocks[i]) {
            all = false;
        }
    }
    if (!in->arm_switch || in->inhibit || !all) {
        out->state = AUV_PAYLOAD_SAFE;
        return;
    }
    out->state = AUV_PAYLOAD_ARMED;
    if (in->release_trigger) {
        out->state = AUV_PAYLOAD_RELEASED;
        out->release_energized = true;
        out->latch_used = true;
        out->released_count++;
    }
}
