#include <stddef.h>
#include <string.h>

#include "csa_crc.h"
#include "csa_ipc.h"

static uint32_t frame_crc(const csa_ipc_frame_t *frame)
{
    return csa_crc32(frame, offsetof(csa_ipc_frame_t, crc));
}

bool csa_ipc_encode(
    uint16_t message_id,
    uint32_t sequence,
    const uint8_t *payload,
    uint16_t length,
    csa_ipc_frame_t *frame
)
{
    if (frame == NULL || length > CSA_IPC_MAX_PAYLOAD || (payload == NULL && length > 0u)) {
        return false;
    }
    (void)memset(frame, 0, sizeof(*frame));
    frame->magic = CSA_IPC_MAGIC;
    frame->version = CSA_IPC_VERSION;
    frame->message_id = message_id;
    frame->sequence = sequence;
    frame->length = length;
    if (length > 0u) {
        (void)memcpy(frame->payload, payload, length);
    }
    frame->crc = frame_crc(frame);
    return true;
}

bool csa_ipc_decode(
    const csa_ipc_frame_t *frame,
    uint16_t expected_id,
    uint32_t expected_sequence,
    uint8_t *payload,
    uint16_t *length
)
{
    if (frame == NULL || length == NULL || (payload == NULL && frame->length > 0u)) {
        return false;
    }
    if (frame->magic != CSA_IPC_MAGIC || frame->version != CSA_IPC_VERSION) {
        return false;
    }
    if (frame->message_id != expected_id || frame->sequence != expected_sequence) {
        return false;
    }
    if (frame->length > CSA_IPC_MAX_PAYLOAD || frame->crc != frame_crc(frame)) {
        return false;
    }
    if (frame->length > 0u) {
        (void)memcpy(payload, frame->payload, frame->length);
    }
    *length = frame->length;
    return true;
}
