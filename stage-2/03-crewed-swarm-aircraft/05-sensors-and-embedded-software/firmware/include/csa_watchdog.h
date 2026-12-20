#ifndef CSA_WATCHDOG_H
#define CSA_WATCHDOG_H

#include <stdbool.h>
#include <stdint.h>

#define CSA_WATCHDOG_TASKS 8u

void csa_watchdog_init(uint32_t now_ms);
void csa_watchdog_kick(uint8_t task, uint32_t now_ms);
bool csa_watchdog_check(uint32_t now_ms);
bool csa_watchdog_safe_state(void);
void csa_watchdog_force_safe(void);

#endif /* CSA_WATCHDOG_H */
