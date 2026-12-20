#include "csa_scheduler.h"
#include "csa_watchdog.h"
#include "test_runner.h"
#include "test_suite.h"

static unsigned g_count;

static void counter_task(uint32_t now_ms)
{
    (void)now_ms;
    g_count++;
}

void test_scheduler_periodic(void)
{
    csa_task_t tasks[1] = {{"counter", 10u, counter_task, 0u, 0u, 0u}};
    g_count = 0u;
    csa_scheduler_init(tasks, 1u, 0u);
    for (uint32_t now = 0u; now <= 100u; now++) {
        (void)csa_scheduler_run(tasks, 1u, now);
    }
    CHECK(g_count >= 10u);
    CHECK(tasks[0].runs == g_count);
}

void test_scheduler_multi_rate(void)
{
    csa_task_t tasks[2] = {
        {"fast", 5u, counter_task, 0u, 0u, 0u},
        {"slow", 20u, counter_task, 0u, 0u, 0u},
    };
    g_count = 0u;
    csa_scheduler_init(tasks, 2u, 0u);
    for (uint32_t now = 0u; now <= 100u; now++) {
        (void)csa_scheduler_run(tasks, 2u, now);
    }
    CHECK(tasks[0].runs > tasks[1].runs);
    CHECK(tasks[1].runs >= 5u);
}

void test_watchdog_detects_missed_kick(void)
{
    csa_watchdog_init(0u);
    csa_watchdog_kick(0u, 0u);
    CHECK(csa_watchdog_check(10u));
    CHECK(!csa_watchdog_check(100u));
    CHECK(csa_watchdog_safe_state());
}
