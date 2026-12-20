#include "csa_crc.h"

uint32_t csa_crc32(const void *data, size_t length)
{
    const uint8_t *bytes = (const uint8_t *)data;
    uint32_t crc = 0xFFFFFFFFu;

    if (bytes == NULL) {
        return 0u;
    }
    for (size_t index = 0u; index < length; index++) {
        crc ^= (uint32_t)bytes[index];
        for (uint8_t bit = 0u; bit < 8u; bit++) {
            if ((crc & 1u) != 0u) {
                crc = (crc >> 1u) ^ 0xEDB88320u;
            } else {
                crc >>= 1u;
            }
        }
    }
    return crc ^ 0xFFFFFFFFu;
}
