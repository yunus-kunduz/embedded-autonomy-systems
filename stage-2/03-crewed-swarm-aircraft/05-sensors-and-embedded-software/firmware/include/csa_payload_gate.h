#ifndef CSA_PAYLOAD_GATE_H
#define CSA_PAYLOAD_GATE_H

#include <stdbool.h>
#include <stdint.h>

typedef enum {
    CSA_GATE_SAFE_LOCKED = 0,
    CSA_GATE_ARM_REQUESTED = 1,
    CSA_GATE_ARMED = 2,
    CSA_GATE_APPROVAL_PENDING = 3,
    CSA_GATE_RELEASE_READY = 4,
    CSA_GATE_RELEASED = 5,
    CSA_GATE_FAULT_LOCKED = 6,
    CSA_GATE_DENIED = 7
} csa_gate_state_t;

typedef enum {
    CSA_DENY_NONE = 0,
    CSA_DENY_NOT_ARMED = 1,
    CSA_DENY_SITE = 2,
    CSA_DENY_ENVELOPE = 3,
    CSA_DENY_INVENTORY = 4,
    CSA_DENY_AUTHORITY = 5,
    CSA_DENY_LINK = 6,
    CSA_DENY_HEALTH = 7,
    CSA_DENY_BAY = 8,
    CSA_DENY_AREA = 9,
    CSA_DENY_APPROVAL = 10,
    CSA_DENY_COUNTDOWN = 11,
    CSA_DENY_CONFIRM = 12,
    CSA_DENY_FAULT = 13,
    CSA_DENY_REARM = 14
} csa_gate_deny_t;

typedef struct {
    bool physical_armed;
    bool crew_approval_valid;
    bool site_verified;
    bool envelope_valid;
    bool inventory_valid;
    bool authority_valid;
    bool link_valid;
    bool health_ok;
    bool bay_open_locked;
    bool area_clear;
    bool countdown_active;
    uint8_t target_cell;
} csa_gate_inputs_t;

typedef struct {
    csa_gate_state_t state;
    uint8_t release_count;
    uint8_t latched_mask;
    uint8_t active_mask;
    uint8_t active_cell;
    uint8_t deny_reason;
    uint32_t state_entry_ms;
} csa_gate_t;

void csa_payload_gate_init(csa_gate_t *gate, uint32_t now_ms);
bool csa_payload_gate_arm(
    csa_gate_t *gate,
    const csa_gate_inputs_t *inputs,
    uint32_t now_ms
);
bool csa_payload_gate_request_release(
    csa_gate_t *gate,
    const csa_gate_inputs_t *inputs,
    uint32_t now_ms
);
void csa_payload_gate_step(
    csa_gate_t *gate,
    const csa_gate_inputs_t *inputs,
    uint32_t now_ms
);
bool csa_payload_gate_service_reset(csa_gate_t *gate, bool safe_verified, uint32_t now_ms);

#endif /* CSA_PAYLOAD_GATE_H */
