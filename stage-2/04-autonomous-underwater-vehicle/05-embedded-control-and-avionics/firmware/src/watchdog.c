/*
 * watchdog.c — Watchdog for safety MCU communication
 * Proje 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems
 * Host-reference only: fiziksel donanıma yüklenebilir hale getirmek için
 * cross-compile ve donanım testi gereklidir.
 */

#include "watchdog.h"
#include <stdio.h>

/* Global state */
static uint32_t g_watchdog_counter = 0u;
static bool g_watchdog_alive = false;

/* -------------------------------------------------------------------------- */
/* Public API                                                                 */
/* -------------------------------------------------------------------------- */

void watchdog_init(void)
{
    g_watchdog_counter = 0u;
    g_watchdog_alive = false;
    printf("[WD] Watchdog initialized. Timeout: %d ms\n", WATCHDOG_TIMEOUT_MS);
}

void watchdog_kick(void)
{
    g_watchdog_counter = 0u;
    g_watchdog_alive = true;
}

void watchdog_reset(void)
{
    g_watchdog_counter = 0u;
    g_watchdog_alive = false;
}

bool watchdog_is_alive(void)
{
    return g_watchdog_alive;
}

uint32_t watchdog_get_counter(void)
{
    return g_watchdog_counter;
}

/* Called periodically (e.g., every 100 ms) to check timeout */
void watchdog_tick(void)
{
    g_watchdog_counter += WATCHDOG_KICK_INTERVAL_MS;
    if (g_watchdog_counter >= WATCHDOG_TIMEOUT_MS) {
        g_watchdog_alive = false;
        printf("[WD] Watchdog timeout! Counter: %d ms\n", g_watchdog_counter);
    }
}

/* End of file */