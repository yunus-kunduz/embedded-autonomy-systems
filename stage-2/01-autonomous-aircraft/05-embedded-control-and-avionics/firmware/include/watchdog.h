#ifndef WATCHDOG_H
#define WATCHDOG_H

#include <stdint.h>
#include <stdbool.h>

/* Watchdog header */
/* Independent watchdog for safety MCU communication */

/* Watchdog timeout (ms) */
#define WATCHDOG_TIMEOUT_MS 1000
#define WATCHDOG_KICK_INTERVAL_MS 100

/* Function prototypes */
void watchdog_init(void);
void watchdog_kick(void);
void watchdog_reset(void);
bool watchdog_is_alive(void);
uint32_t watchdog_get_counter(void);
void watchdog_tick(void);

#endif /* WATCHDOG_H */