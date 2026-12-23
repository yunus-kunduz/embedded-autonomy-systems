#ifndef AUV_TYPES_H
#define AUV_TYPES_H

#include <stdbool.h>
#include <stdint.h>

typedef enum {
    AUV_OK = 0,
    AUV_ERR_INVALID = 1,
    AUV_ERR_LIMIT = 2,
    AUV_ERR_INTERLOCK = 3
} auv_status_t;

typedef struct {
    float kp;
    float ki;
    float kd;
    float integ;
    float prev_err;
    float out_min;
    float out_max;
} auv_pid_t;

/* Hardware fault bits, sticky until a service reset. */
#define AUV_FAULT_LEAK      (1u << 0)
#define AUV_FAULT_DEPTH     (1u << 1)
#define AUV_FAULT_OVERTEMP  (1u << 2)
#define AUV_FAULT_WATCHDOG  (1u << 3)
#define AUV_FAULT_NAV       (1u << 4)
#define AUV_FAULT_THRUSTER  (1u << 5)
#define AUV_FAULT_PAYLOAD   (1u << 6)

typedef struct {
    float depth_m;
    float depth_rate_mps;
    float depth_setpoint_m;
    float battery_pct;
    float battery_temp_c;
    bool leak_detected;
    bool operator_inhibit;
    bool ascent_available;
} auv_inputs_t;

typedef struct {
    float vertical_thrust;
    float yaw_thrust;
    float surge_thrust;
    bool motor_enabled;
    bool payload_locked;
    bool ascent_cmd;
    uint32_t faults;
} auv_outputs_t;

#endif /* AUV_TYPES_H */
