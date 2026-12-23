#ifndef AUV_LEAK_SAFETY_H
#define AUV_LEAK_SAFETY_H

#include "auv_types.h"

#define AUV_OVERDEPTH_M 110.0f
#define AUV_MAX_BATTERY_TEMP_C 60.0f
#define AUV_MIN_BATTERY_PCT 5.0f

typedef enum {
    AUV_SAFETY_NORMAL = 0,
    AUV_SAFETY_ASCENT = 1,
    AUV_SAFETY_LOCKOUT = 2
} auv_safety_state_t;

typedef struct {
    auv_safety_state_t state;
    bool motor_enabled;
    bool payload_locked;
    bool ascent_cmd;
    uint32_t faults;
} auv_safety_out_t;

void auv_safety_init(auv_safety_out_t *out);
void auv_safety_step(const auv_inputs_t *in, bool watchdog_ok, auv_safety_out_t *out);

#endif /* AUV_LEAK_SAFETY_H */
