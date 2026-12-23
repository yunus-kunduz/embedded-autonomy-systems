#ifndef AUV_THRUSTER_ALLOC_H
#define AUV_THRUSTER_ALLOC_H

#include <stdbool.h>

#include "auv_types.h"

#define AUV_THRUSTER_COUNT 8

/* Thrusters 0-3 are horizontal vector units, 4-7 are vertical units.
 * Commands are normalised to [-1, 1]; the allocator reports saturation. */
typedef struct {
    float cmd[AUV_THRUSTER_COUNT];
    bool failed[AUV_THRUSTER_COUNT];
    bool saturated;
    bool degraded;
    int active_count;
} auv_thrust_cmd_t;

void auv_alloc_init(auv_thrust_cmd_t *out);
void auv_alloc_fail_thruster(auv_thrust_cmd_t *out, int index, bool failed);
void auv_alloc_thrust(float surge, float sway, float yaw, float heave, auv_thrust_cmd_t *out);

#endif /* AUV_THRUSTER_ALLOC_H */
