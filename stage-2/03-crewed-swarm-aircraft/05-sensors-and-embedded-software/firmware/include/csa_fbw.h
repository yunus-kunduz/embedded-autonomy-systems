#ifndef CSA_FBW_H
#define CSA_FBW_H

#include <stdbool.h>

#include "csa_types.h"

typedef enum {
    CSA_FBW_NORMAL = 0,
    CSA_FBW_ALTERNATE = 1,
    CSA_FBW_DIRECT = 2,
    CSA_FBW_SAFE_HOLD = 3
} csa_fbw_mode_t;

typedef struct {
    float elevator;
    float aileron;
    float rudder;
    csa_fbw_mode_t mode;
    bool valid;
} csa_fbw_output_t;

void csa_fbw_init(void);
csa_fbw_mode_t csa_fbw_mode(void);
void csa_fbw_set_mode(csa_fbw_mode_t mode);
void csa_fbw_takeover(void);
csa_fbw_output_t csa_fbw_update(
    const csa_state_t *state,
    float pitch_cmd,
    float roll_cmd,
    float yaw_cmd,
    float dt_s
);

#endif /* CSA_FBW_H */
