#include "watchdog.h"

#include <stddef.h>

void auv_watchdog_init(auv_watchdog_t *wd, uint32_t timeout_ticks)
{
    if (wd == NULL) {
        return;
    }
    wd->ticks = 0u;
    wd->timeout_ticks = timeout_ticks;
    wd->kicked = false;
}

void auv_watchdog_kick(auv_watchdog_t *wd)
{
    if (wd == NULL) {
        return;
    }
    wd->kicked = true;
}

bool auv_watchdog_step(auv_watchdog_t *wd)
{
    if (wd == NULL || wd->timeout_ticks == 0u) {
        return false;
    }
    if (wd->kicked) {
        wd->kicked = false;
        wd->ticks = 0u;
        return true;
    }
    wd->ticks++;
    return wd->ticks < wd->timeout_ticks;
}
