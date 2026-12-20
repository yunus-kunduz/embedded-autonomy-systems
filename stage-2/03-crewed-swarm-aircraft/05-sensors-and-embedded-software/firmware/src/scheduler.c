#include "csa_scheduler.h"

void csa_scheduler_init(csa_task_t *tasks, size_t count, uint32_t now_ms)
{
    if (tasks == NULL) {
        return;
    }
    for (size_t index = 0u; index < count; index++) {
        tasks[index].next_ms = now_ms;
        tasks[index].runs = 0u;
        tasks[index].deadline_misses = 0u;
    }
}

size_t csa_scheduler_run(csa_task_t *tasks, size_t count, uint32_t now_ms)
{
    size_t executed = 0u;

    if (tasks == NULL) {
        return 0u;
    }
    for (size_t index = 0u; index < count; index++) {
        csa_task_t *task = &tasks[index];
        if (task->period_ms == 0u || task->fn == NULL) {
            continue;
        }
        if ((int32_t)(now_ms - task->next_ms) >= 0) {
            task->fn(now_ms);
            task->runs++;
            task->next_ms += task->period_ms;
            if ((int32_t)(now_ms - task->next_ms) > (int32_t)task->period_ms) {
                task->deadline_misses++;
                task->next_ms = now_ms + task->period_ms;
            }
            executed++;
        }
    }
    return executed;
}
