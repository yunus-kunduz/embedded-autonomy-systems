#include "depth_control.h"

#include <math.h>
#include <stddef.h>

static float auv_clamp(float value, float low, float high)
{
    if (value < low) {
        return low;
    }
    if (value > high) {
        return high;
    }
    return value;
}

void auv_pid_init(auv_pid_t *pid, float kp, float ki, float kd, float out_min, float out_max)
{
    if (pid == NULL) {
        return;
    }
    pid->kp = kp;
    pid->ki = ki;
    pid->kd = kd;
    pid->integ = 0.0f;
    pid->prev_err = 0.0f;
    pid->out_min = out_min;
    pid->out_max = out_max;
}

void auv_pid_reset(auv_pid_t *pid)
{
    if (pid == NULL) {
        return;
    }
    pid->integ = 0.0f;
    pid->prev_err = 0.0f;
}

float auv_pid_step(auv_pid_t *pid, float setpoint, float measured, float dt)
{
    float err;
    float deriv;
    float out;
    float candidate;

    if (pid == NULL || !(dt > 0.0f) || !isfinite(setpoint) || !isfinite(measured)) {
        return 0.0f;
    }
    err = setpoint - measured;
    deriv = (err - pid->prev_err) / dt;
    pid->prev_err = err;
    out = pid->kp * err + pid->ki * pid->integ + pid->kd * deriv;
    candidate = out + pid->ki * err * dt;
    /* Conditional integration: only wind up when the output is not saturated
       in the direction of the error. */
    if ((candidate <= pid->out_max && candidate >= pid->out_min) ||
        (candidate > pid->out_max && err < 0.0f) ||
        (candidate < pid->out_min && err > 0.0f)) {
        pid->integ += err * dt;
    }
    out = pid->kp * err + pid->ki * pid->integ + pid->kd * deriv;
    return auv_clamp(out, pid->out_min, pid->out_max);
}

float auv_depth_cascade(float depth_setpoint_m, float depth_m, float depth_rate_mps,
                        float dt, auv_pid_t *outer, auv_pid_t *inner)
{
    float rate_demand;

    if (outer == NULL || inner == NULL || !(dt > 0.0f)) {
        return 0.0f;
    }
    /* Depth is positive downward: a positive outer output means descend.
       Vertical thrust is positive upward, so the inner output is inverted. */
    rate_demand = auv_pid_step(outer, depth_setpoint_m, depth_m, dt);
    return -auv_pid_step(inner, rate_demand, depth_rate_mps, dt);
}
