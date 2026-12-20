#ifndef CSA_SCHEDULER_H
#define CSA_SCHEDULER_H

#include <stddef.h>
#include <stdint.h>

typedef void (*csa_task_fn_t)(uint32_t now_ms);

typedef struct {
    const char *name;
    uint32_t period_ms;
    csa_task_fn_t fn;
    uint32_t next_ms;
    uint32_t runs;
    uint32_t deadline_misses;
} csa_task_t;

void csa_scheduler_init(csa_task_t *tasks, size_t count, uint32_t now_ms);
size_t csa_scheduler_run(csa_task_t *tasks, size_t count, uint32_t now_ms);

#endif /* CSA_SCHEDULER_H */
