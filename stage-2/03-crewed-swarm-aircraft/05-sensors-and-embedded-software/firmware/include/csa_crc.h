#ifndef CSA_CRC_H
#define CSA_CRC_H

#include <stddef.h>
#include <stdint.h>

uint32_t csa_crc32(const void *data, size_t length);

#endif /* CSA_CRC_H */
