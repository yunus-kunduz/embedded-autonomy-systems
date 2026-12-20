#ifndef CSA_AIR_DATA_H
#define CSA_AIR_DATA_H

#include <stdbool.h>
#include <stdint.h>

#define CSA_AIR_DATA_SOURCES 3u

typedef struct {
    float altitude_m[CSA_AIR_DATA_SOURCES];
    float airspeed_m_s[CSA_AIR_DATA_SOURCES];
    bool valid[CSA_AIR_DATA_SOURCES];
    uint32_t timestamp_ms[CSA_AIR_DATA_SOURCES];
} csa_air_data_samples_t;

typedef struct {
    float altitude_m;
    float airspeed_m_s;
    bool valid;
    uint8_t source_mask;
    uint8_t fault_mask;
} csa_air_data_t;

csa_air_data_t csa_air_data_vote(const csa_air_data_samples_t *samples, uint32_t now_ms);

#endif /* CSA_AIR_DATA_H */
