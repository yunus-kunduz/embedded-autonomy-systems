#include "csa_watchdog.h"

#include "csa_config.h"

static uint32_t g_last_kick[CSA_WATCHDOG_TASKS];
static bool g_safe_state;

void csa_watchdog_init(uint32_t now_ms)
{
    for (uint8_t index = 0u; index < CSA_WATCHDOG_TASKS; index++) {
        g_last_kick[index] = now_ms;
    }
    g_safe_state = false;
}

void csa_watchdog_kick(uint8_t task, uint32_t now_ms)
{
    if (task < CSA_WATCHDOG_TASKS) {
        g_last_kick[task] = now_ms;
    }
}

void csa_watchdog_force_safe(void)
{
    /* The hardware watchdog removes actuator and payload energy directly.
     * In the host model this flag is consumed by the payload gate, which is
     * the sole software caller of latch and cell energy. */
    g_safe_state = true;
}

bool csa_watchdog_check(uint32_t now_ms)
{
    for (uint8_t index = 0u; index < CSA_WATCHDOG_TASKS; index++) {
        if ((now_ms - g_last_kick[index]) > CSA_WATCHDOG_TIMEOUT_MS) {
            csa_watchdog_force_safe();
            return false;
        }
    }
    return true;
}

bool csa_watchdog_safe_state(void)
{
    return g_safe_state;
}
