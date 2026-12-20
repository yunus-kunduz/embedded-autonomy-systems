#ifndef CSA_TYPES_H
#define CSA_TYPES_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

typedef enum {
    CSA_OK = 0,
    CSA_ERR_INVALID = 1,
    CSA_ERR_STALE = 2,
    CSA_ERR_DENIED = 3,
    CSA_ERR_FAULT = 4
} csa_status_t;

typedef struct {
    float roll_rad;
    float pitch_rad;
    float yaw_rad;
    float p_rad_s;
    float q_rad_s;
    float r_rad_s;
    float altitude_m;
    float airspeed_m_s;
    uint32_t timestamp_ms;
    bool valid;
} csa_state_t;

#endif /* CSA_TYPES_H */
