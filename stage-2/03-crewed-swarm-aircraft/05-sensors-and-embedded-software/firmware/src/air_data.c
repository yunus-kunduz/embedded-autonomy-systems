#include <stddef.h>

#include "csa_air_data.h"

#define CSA_AIR_DATA_TIMEOUT_MS 500u
#define CSA_AIR_DATA_ALT_TOL_M 30.0f
#define CSA_AIR_DATA_SPD_TOL_M_S 10.0f

static float median3(float a, float b, float c)
{
    if (a > b) {
        float swap = a;
        a = b;
        b = swap;
    }
    if (b > c) {
        b = c;
    }
    return (a > b) ? a : b;
}

csa_air_data_t csa_air_data_vote(const csa_air_data_samples_t *samples, uint32_t now_ms)
{
    csa_air_data_t result = {0.0f, 0.0f, false, 0u, 0u};
    bool fresh[CSA_AIR_DATA_SOURCES];
    uint8_t count = 0u;

    if (samples == NULL) {
        return result;
    }
    for (uint8_t index = 0u; index < CSA_AIR_DATA_SOURCES; index++) {
        fresh[index] = samples->valid[index] &&
                       ((now_ms - samples->timestamp_ms[index]) <= CSA_AIR_DATA_TIMEOUT_MS);
        if (fresh[index]) {
            count++;
            result.source_mask |= (uint8_t)(1u << index);
        } else {
            result.fault_mask |= (uint8_t)(1u << index);
        }
    }
    if (count < 2u) {
        return result;
    }
    result.altitude_m = median3(
        samples->altitude_m[0],
        samples->altitude_m[1],
        samples->altitude_m[2]
    );
    result.airspeed_m_s = median3(
        samples->airspeed_m_s[0],
        samples->airspeed_m_s[1],
        samples->airspeed_m_s[2]
    );
    for (uint8_t index = 0u; index < CSA_AIR_DATA_SOURCES; index++) {
        if (!fresh[index]) {
            continue;
        }
        if ((samples->altitude_m[index] - result.altitude_m > CSA_AIR_DATA_ALT_TOL_M) ||
            (result.altitude_m - samples->altitude_m[index] > CSA_AIR_DATA_ALT_TOL_M) ||
            (samples->airspeed_m_s[index] - result.airspeed_m_s > CSA_AIR_DATA_SPD_TOL_M_S) ||
            (result.airspeed_m_s - samples->airspeed_m_s[index] > CSA_AIR_DATA_SPD_TOL_M_S)) {
            result.fault_mask |= (uint8_t)(1u << index);
            result.valid = false;
            return result;
        }
    }
    result.valid = true;
    return result;
}
