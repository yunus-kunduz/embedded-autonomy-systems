#ifndef PAYLOAD_GATE_H
#define PAYLOAD_GATE_H

#include <stdint.h>
#include <stdbool.h>

/* Payload Gate header */
/* Single fail-closed payload gate under crew authority */

/* Gate states */
typedef enum {
    GATE_STATE_LOCKED = 0,      /* Gate locked, no release */
    GATE_STATE_ARMED,           /* Gate armed, awaiting crew approval */
    GATE_STATE_APPROVED,        /* Crew approved, ready to release */
    GATE_STATE_RELEASED,        /* Payload released, latched out */
    GATE_STATE_FAULT            /* Gate fault, locked */
} gate_state_t;

/* Interlock status */
typedef struct {
    bool operator_approval;
    bool site_surveyed;
    bool draft_envelope_ok;
    bool inventory_cell_ok;
    bool mass_cg_ok;
    bool navigation_valid;
    bool link_or_local_ok;
    bool vehicle_health_ok;
    bool payload_door_ok;
    bool area_clear;
} gate_interlocks_t;

/* Payload cell */
typedef struct {
    uint8_t cell_id;
    bool available;
    bool latched_out;
    uint32_t release_count;
} payload_cell_t;

/* Function prototypes */
void gate_init(void);
gate_state_t gate_get_state(void);
bool gate_evaluate_interlocks(const gate_interlocks_t *interlocks);
bool gate_arm(void);
bool gate_approve_crew(bool crew_approved);
bool gate_release(void);
void gate_lock(void);
bool gate_is_latched_out(uint8_t cell_id);
uint8_t gate_get_available_cells(void);

/* Interlock check functions */
bool gate_check_operator_approval(void);
bool gate_check_site_surveyed(void);
bool gate_check_draft_envelope(void);
bool gate_check_inventory_cell(void);
bool gate_check_mass_cg(void);
bool gate_check_navigation_valid(void);
bool gate_check_link_or_local(void);
bool gate_check_vehicle_health(void);
bool gate_check_payload_door(void);
bool gate_check_area_clear(void);

/* End of file */
#endif /* PAYLOAD_GATE_H */