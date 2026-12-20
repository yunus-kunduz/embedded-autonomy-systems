#ifndef CSA_HAL_H
#define CSA_HAL_H

#include <stdbool.h>
#include <stdint.h>

#include "csa_types.h"

bool csa_hal_init(void);
bool csa_hal_read_state(csa_state_t *state);
void csa_hal_write_surface(uint8_t channel, float command);
bool csa_hal_release_rail_set(bool enabled);
bool csa_hal_set_cell_driver(uint8_t cell, bool enabled);
bool csa_hal_read_release_confirm(uint8_t cell);
bool csa_hal_physical_arm(void);
void csa_hal_set_physical_arm(bool armed);
void csa_hal_set_release_confirm(uint8_t cell, bool confirmed);
bool csa_hal_release_rail(void);
bool csa_hal_cell_driver(uint8_t cell);
void csa_hal_inject_state(float pitch_rate, bool valid);

#endif /* CSA_HAL_H */
