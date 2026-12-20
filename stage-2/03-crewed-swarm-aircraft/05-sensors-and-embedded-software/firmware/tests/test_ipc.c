#include <string.h>

#include "csa_ipc.h"
#include "test_runner.h"
#include "test_suite.h"

void test_ipc_roundtrip(void)
{
    const uint8_t payload[4] = {1u, 2u, 3u, 4u};
    csa_ipc_frame_t frame = {0};
    uint8_t output[CSA_IPC_MAX_PAYLOAD] = {0};
    uint16_t length = 0u;
    CHECK(csa_ipc_encode(7u, 42u, payload, 4u, &frame));
    CHECK(csa_ipc_decode(&frame, 7u, 42u, output, &length));
    CHECK_EQ(length, 4u);
    CHECK(memcmp(output, payload, 4u) == 0);
}

void test_ipc_rejects_corruption(void)
{
    const uint8_t payload[2] = {9u, 8u};
    csa_ipc_frame_t frame = {0};
    uint8_t output[CSA_IPC_MAX_PAYLOAD] = {0};
    uint16_t length = 0u;
    CHECK(csa_ipc_encode(1u, 1u, payload, 2u, &frame));
    frame.payload[0] ^= 0xFFu;
    CHECK(!csa_ipc_decode(&frame, 1u, 1u, output, &length));
}

void test_ipc_rejects_sequence(void)
{
    const uint8_t payload[1] = {5u};
    csa_ipc_frame_t frame = {0};
    uint8_t output[CSA_IPC_MAX_PAYLOAD] = {0};
    uint16_t length = 0u;
    CHECK(csa_ipc_encode(2u, 10u, payload, 1u, &frame));
    CHECK(!csa_ipc_decode(&frame, 2u, 11u, output, &length));
    CHECK(!csa_ipc_decode(&frame, 3u, 10u, output, &length));
}

void test_ipc_edge_cases(void)
{
    csa_ipc_frame_t frame = {0};
    uint8_t payload[CSA_IPC_MAX_PAYLOAD + 1u] = {0};
    uint8_t output[CSA_IPC_MAX_PAYLOAD] = {0};
    uint16_t length = 0u;
    CHECK(!csa_ipc_encode(1u, 1u, payload, (uint16_t)(CSA_IPC_MAX_PAYLOAD + 1u), &frame));
    CHECK(!csa_ipc_encode(1u, 1u, NULL, 1u, &frame));
    CHECK(csa_ipc_encode(1u, 1u, NULL, 0u, &frame));
    CHECK(csa_ipc_decode(&frame, 1u, 1u, NULL, &length));
    CHECK_EQ(length, 0u);
    CHECK(!csa_ipc_decode(&frame, 1u, 1u, output, NULL));
    frame.magic = 0u;
    CHECK(!csa_ipc_decode(&frame, 1u, 1u, output, &length));
}
