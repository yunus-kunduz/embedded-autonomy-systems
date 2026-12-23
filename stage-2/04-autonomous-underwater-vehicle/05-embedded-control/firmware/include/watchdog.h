#ifndef AUV_WATCHDOG_H
#define AUV_WATCHDOG_H

#include <stdbool.h>
#include <stdint.h>

typedef struct {
    uint32_t ticks;
    uint32_t timeout_ticks;
    bool kicked;
} auv_watchdog_t;

void auv_watchdog_init(auv_watchdog_t *wd, uint32_t timeout_ticks);
void auv_watchdog_kick(auv_watchdog_t *wd);
bool auv_watchdog_step(auv_watchdog_t *wd);

#endif /* AUV_WATCHDOG_H */
