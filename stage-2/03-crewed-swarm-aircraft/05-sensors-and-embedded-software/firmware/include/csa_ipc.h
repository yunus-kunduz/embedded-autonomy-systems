#ifndef CSA_IPC_H
#define CSA_IPC_H

#include <stdbool.h>
#include <stdint.h>

#include "csa_config.h"

typedef struct {
    uint32_t magic;
    uint16_t version;
    uint16_t message_id;
    uint32_t sequence;
    uint16_t length;
    uint8_t payload[CSA_IPC_MAX_PAYLOAD];
    uint32_t crc;
} csa_ipc_frame_t;

bool csa_ipc_encode(
    uint16_t message_id,
    uint32_t sequence,
    const uint8_t *payload,
    uint16_t length,
    csa_ipc_frame_t *frame
);
bool csa_ipc_decode(
    const csa_ipc_frame_t *frame,
    uint16_t expected_id,
    uint32_t expected_sequence,
    uint8_t *payload,
    uint16_t *length
);

#endif /* CSA_IPC_H */
