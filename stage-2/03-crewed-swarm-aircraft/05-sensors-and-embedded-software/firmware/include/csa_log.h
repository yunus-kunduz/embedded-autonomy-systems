#ifndef CSA_LOG_H
#define CSA_LOG_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

typedef struct {
    uint32_t timestamp_ms;
    uint16_t event_id;
    int32_t value;
} csa_log_entry_t;

void csa_log_init(void);
bool csa_log_push(uint32_t timestamp_ms, uint16_t event_id, int32_t value);
size_t csa_log_count(void);
const csa_log_entry_t *csa_log_get(size_t index);

#endif /* CSA_LOG_H */
