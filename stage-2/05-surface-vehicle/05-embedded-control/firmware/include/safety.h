#ifndef SAFETY_H
#define SAFETY_H

#include <stdint.h>
#include <stdbool.h>

/* Safety MCU (STM32L476 / TMS570LC43x) header */

/* Safety states */
typedef enum {
    SAFETY_STATE_NORMAL = 0,
    SAFETY_STATE_ALERT,
    SAFETY_STATE_EMERGENCY,
    SAFETY_STATE_SAFE_STATE
} safety_state_t;

/* Fault sources */
#define SAFETY_FAULT_LEAK          (1u << 0)
#define SAFETY_FAULT_GROUNDING     (1u << 1)
#define SAFETY_FAULT_OVER_DEPTH    (1u << 2)
#define SAFETY_FAULT_WATCHDOG      (1u << 3)
#define SAFETY_FAULT_BATTERY_LOW   (1u << 4)
#define SAFETY_FAULT_THRUSTER_FAIL (1u << 5)

/* Motor-enable state */
typedef enum {
    MOTOR_ENABLE_OFF = 0,
    MOTOR_ENABLE_ON
} motor_enable_t;

/* Function prototypes */
void safety_init(void);
void safety_run(void);
void safety_kick_watchdog(void);
void safety_report_fault(uint32_t fault_mask);
void safety_clear_fault(uint32_t fault_mask);
uint32_t safety_get_faults(void);
safety_state_t safety_get_state(void);
motor_enable_t safety_get_motor_enable(void);
void safety_set_motor_enable(motor_enable_t enable);
bool safety_is_safe_state(void);

/* Thresholds (planning values) */
#define SAFETY_BATTERY_LOW_V     40.0f   /* V, BMS cut-off */
#define SAFETY_DEPTH_MAX_M       30.0f   /* m, over-depth limit */
#define SAFETY_DRAFT_MAX_M       0.55f   /* m, appendage draft limit */
#define SAFETY_WATCHDOG_TIMEOUT_MS 1000  /* ms */

#endif /* SAFETY_H */