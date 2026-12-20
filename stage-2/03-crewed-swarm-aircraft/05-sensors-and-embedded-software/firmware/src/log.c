#include "csa_log.h"

#define CSA_LOG_CAPACITY 256u

static csa_log_entry_t g_entries[CSA_LOG_CAPACITY];
static size_t g_count;

void csa_log_init(void)
{
    g_count = 0u;
}

bool csa_log_push(uint32_t timestamp_ms, uint16_t event_id, int32_t value)
{
    if (g_count >= CSA_LOG_CAPACITY) {
        return false;
    }
    g_entries[g_count].timestamp_ms = timestamp_ms;
    g_entries[g_count].event_id = event_id;
    g_entries[g_count].value = value;
    g_count++;
    return true;
}

size_t csa_log_count(void)
{
    return g_count;
}

const csa_log_entry_t *csa_log_get(size_t index)
{
    if (index >= g_count) {
        return NULL;
    }
    return &g_entries[index];
}
