#include "csa_log.h"
#include "test_runner.h"
#include "test_suite.h"

void test_log_ring_buffer(void)
{
    const csa_log_entry_t *entry;
    csa_log_init();
    CHECK_EQ(csa_log_count(), 0u);
    CHECK(csa_log_push(10u, 1u, 5));
    CHECK_EQ(csa_log_count(), 1u);
    entry = csa_log_get(0u);
    CHECK(entry != NULL);
    if (entry != NULL) {
        CHECK_EQ(entry->timestamp_ms, 10u);
        CHECK_EQ(entry->event_id, 1u);
        CHECK_EQ(entry->value, 5);
    }
    CHECK(csa_log_get(5u) == NULL);
    for (unsigned index = 0u; index < 300u; index++) {
        (void)csa_log_push(index, 2u, 0);
    }
    CHECK_EQ(csa_log_count(), 256u);
    CHECK(!csa_log_push(0u, 3u, 0));
}
