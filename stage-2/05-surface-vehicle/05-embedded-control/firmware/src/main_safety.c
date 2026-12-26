/*
 * main_safety.c — Safety MCU (STM32L476 / TMS570LC43x)
 * Proje 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems
 * Host-reference only: fiziksel donanıma yüklenebilir hale getirmek için
 * cross-compile ve donanım testi gereklidir.
 */

#include "safety.h"
#include "payload_gate.h"
#include <stdio.h>
#include <math.h>

/* Global state */
static safety_state_t g_state = SAFETY_STATE_NORMAL;
static uint32_t g_faults = 0u;
static motor_enable_t g_motor_enable = MOTOR_ENABLE_OFF;
static uint32_t g_watchdog_counter = 0u;
static float g_battery_voltage = 48.0f;
static float g_depth_m = 0.0f;
static bool g_leak_detected = false;
static bool g_grounding_risk = false;

/* Forward declarations */
static void read_safety_sensors(void);
static void evaluate_faults(void);
static void update_motor_enable(void);
static void execute_safe_state(void);

/* -------------------------------------------------------------------------- */
/* Public API                                                                 */
/* -------------------------------------------------------------------------- */

void safety_init(void)
{
    /* Hardware initialization placeholder (STM32 HAL / TMS570 init) */
    /* GPIO, ADC, watchdog, relay init would go here */
    g_state = SAFETY_STATE_NORMAL;
    g_faults = 0u;
    g_motor_enable = MOTOR_ENABLE_OFF;
    g_watchdog_counter = 0u;
    g_battery_voltage = 48.0f;
    g_depth_m = 0.0f;
    g_leak_detected = false;
    g_grounding_risk = false;

    /* Motor-enable starts OFF (fail-safe) */
    safety_set_motor_enable(MOTOR_ENABLE_OFF);

    printf("[SAFETY] Initialized. State: NORMAL. Motor-enable: OFF\n");
}

void safety_run(void)
{
    /* Main safety loop (called at lower frequency than RTC, e.g., 10 Hz) */

    /* 1. Read safety sensors */
    read_safety_sensors();

    /* 2. Evaluate faults */
    evaluate_faults();

    /* 3. Update motor-enable based on faults */
    update_motor_enable();

    /* 4. Execute safe state if needed */
    if (g_state == SAFETY_STATE_SAFE_STATE) {
        execute_safe_state();
    }

    /* 5. Watchdog: expect kick from RTC */
    g_watchdog_counter++;
    if (g_watchdog_counter > (SAFETY_WATCHDOG_TIMEOUT_MS / 100)) {
        /* No kick received within timeout */
        safety_report_fault(SAFETY_FAULT_WATCHDOG);
    }
}

void safety_kick_watchdog(void)
{
    /* Called by RTC via UART/RS485 heartbeat */
    g_watchdog_counter = 0u;
}

void safety_report_fault(uint32_t fault_mask)
{
    g_faults |= fault_mask;

    /* Determine safety state based on fault severity */
    if (fault_mask & (SAFETY_FAULT_LEAK | SAFETY_FAULT_OVER_DEPTH |
                      SAFETY_FAULT_GROUNDING)) {
        g_state = SAFETY_STATE_EMERGENCY;
    } else if (fault_mask & (SAFETY_FAULT_WATCHDOG |
                             SAFETY_FAULT_BATTERY_LOW |
                             SAFETY_FAULT_THRUSTER_FAIL)) {
        g_state = SAFETY_STATE_ALERT;
    }

    printf("[SAFETY] Fault reported: 0x%08X. State: %d\n",
           g_faults, (int)g_state);
}

void safety_clear_fault(uint32_t fault_mask)
{
    g_faults &= ~fault_mask;

    /* If no critical faults remain, return to normal */
    if ((g_faults & (SAFETY_FAULT_LEAK | SAFETY_FAULT_OVER_DEPTH |
                     SAFETY_FAULT_GROUNDING | SAFETY_FAULT_WATCHDOG)) == 0u) {
        g_state = SAFETY_STATE_NORMAL;
    }
}

uint32_t safety_get_faults(void)
{
    return g_faults;
}

safety_state_t safety_get_state(void)
{
    return g_state;
}

motor_enable_t safety_get_motor_enable(void)
{
    return g_motor_enable;
}

void safety_set_motor_enable(motor_enable_t enable)
{
    g_motor_enable = enable;
    /* Hardware: physical relay control would go here */
    /* Normally-energized signal + NO contact: power loss = OFF */
    printf("[SAFETY] Motor-enable set to: %s\n",
           enable == MOTOR_ENABLE_ON ? "ON" : "OFF");
}

bool safety_is_safe_state(void)
{
    return (g_state == SAFETY_STATE_SAFE_STATE);
}

/* -------------------------------------------------------------------------- */
/* Internal                                                                   */
/* -------------------------------------------------------------------------- */

static void read_safety_sensors(void)
{
    /* Placeholder: Read leak sensors, depth sensor, battery voltage */
    g_leak_detected = false;       /* Placeholder */
    g_grounding_risk = false;      /* Placeholder */
    g_battery_voltage = 48.0f;     /* Placeholder: nominal */
    g_depth_m = 0.0f;              /* Placeholder: surface */
}

static void evaluate_faults(void)
{
    /* Leak detection */
    if (g_leak_detected) {
        safety_report_fault(SAFETY_FAULT_LEAK);
    }

    /* Over-depth / grounding */
    if (g_depth_m > SAFETY_DEPTH_MAX_M) {
        safety_report_fault(SAFETY_FAULT_OVER_DEPTH);
    }
    if (g_grounding_risk) {
        safety_report_fault(SAFETY_FAULT_GROUNDING);
    }

    /* Battery low */
    if (g_battery_voltage < SAFETY_BATTERY_LOW_V) {
        safety_report_fault(SAFETY_FAULT_BATTERY_LOW);
    }
}

static void update_motor_enable(void)
{
    /* Fail-safe logic: motor-enable ON only if normal state */
    if (g_state == SAFETY_STATE_NORMAL) {
        safety_set_motor_enable(MOTOR_ENABLE_ON);
    } else {
        /* Any alert or emergency -> cut motor-enable */
        safety_set_motor_enable(MOTOR_ENABLE_OFF);
    }

    /* If emergency, go to safe state */
    if (g_state == SAFETY_STATE_EMERGENCY) {
        g_state = SAFETY_STATE_SAFE_STATE;
    }
}

static void execute_safe_state(void)
{
    /* Thrusters to safe state: thrust = 0, azimuth to centre */
    printf("[SAFETY] Executing safe state: thrusters OFF, payload locked\n");

    /* Payload gate: lock payload */
    payload_gate_lock();

    /* Motor-enable already OFF */
    safety_set_motor_enable(MOTOR_ENABLE_OFF);

    /* Alert: sound alarm, beacon */
    /* Hardware: activate alarm LED / buzzer would go here */
}

/* End of file */