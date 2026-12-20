#include "csa_app.h"

#include "csa_fbw.h"
#include "csa_hal.h"
#include "csa_log.h"
#include "csa_scheduler.h"
#include "csa_types.h"
#include "csa_watchdog.h"

static csa_state_t g_state;
static uint32_t g_now_ms;

static void task_fbw(uint32_t now_ms)
{
    csa_fbw_output_t output;
    (void)now_ms;
    (void)csa_hal_read_state(&g_state);
    output = csa_fbw_update(&g_state, 0.1f, 0.0f, 0.0f, 0.005f);
    if (output.valid) {
        csa_hal_write_surface(0u, output.elevator);
    }
}

static void task_supervisor(uint32_t now_ms)
{
    csa_watchdog_kick(0u, now_ms);
    (void)csa_watchdog_check(now_ms);
}

static csa_task_t g_tasks[] = {
    {"fbw", 5u, task_fbw, 0u, 0u, 0u},
    {"supervisor", 20u, task_supervisor, 0u, 0u, 0u},
};

void csa_app_init(void)
{
    (void)csa_hal_init();
    csa_log_init();
    csa_fbw_init();
    csa_watchdog_init(0u);
    csa_scheduler_init(g_tasks, sizeof(g_tasks) / sizeof(g_tasks[0]), 0u);
    g_now_ms = 0u;
}

void csa_app_step(void)
{
    (void)csa_scheduler_run(g_tasks, sizeof(g_tasks) / sizeof(g_tasks[0]), g_now_ms);
    g_now_ms++;
}
