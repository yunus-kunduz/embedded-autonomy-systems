#ifndef AUV_PAYLOAD_GATE_H
#define AUV_PAYLOAD_GATE_H

#include <stdbool.h>

#include "auv_types.h"

#define AUV_PAYLOAD_INTERLOCK_COUNT 10

/* Interlock order matches the project swarm adapter:
 * 0 operator_approval, 1 site_surveyed, 2 depth_envelope, 3 inventory_cell,
 * 4 mass_cg, 5 navigation_valid, 6 link_or_local_authority, 7 vehicle_health,
 * 8 payload_door, 9 area_clear. */
typedef enum {
    AUV_PAYLOAD_SAFE = 0,
    AUV_PAYLOAD_ARMED = 1,
    AUV_PAYLOAD_RELEASED = 2,
    AUV_PAYLOAD_FAULT_LOCKED = 3
} auv_payload_state_t;

typedef struct {
    bool arm_switch;
    bool inhibit;
    bool release_trigger;
    bool interlocks[AUV_PAYLOAD_INTERLOCK_COUNT];
} auv_payload_in_t;

typedef struct {
    auv_payload_state_t state;
    bool release_energized;
    bool latch_used;
    int released_count;
} auv_payload_out_t;

void auv_payload_init(auv_payload_out_t *out);
void auv_payload_step(const auv_payload_in_t *in, auv_payload_out_t *out);
const char *auv_payload_interlock_name(int index);

#endif /* AUV_PAYLOAD_GATE_H */
