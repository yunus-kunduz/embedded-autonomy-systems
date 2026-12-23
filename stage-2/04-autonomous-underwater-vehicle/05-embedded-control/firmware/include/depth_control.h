#ifndef AUV_DEPTH_CONTROL_H
#define AUV_DEPTH_CONTROL_H

#include "auv_types.h"

void auv_pid_init(auv_pid_t *pid, float kp, float ki, float kd, float out_min, float out_max);
void auv_pid_reset(auv_pid_t *pid);
float auv_pid_step(auv_pid_t *pid, float setpoint, float measured, float dt);

/* Cascade: depth error -> vertical velocity demand -> collective thrust.
 * Positive output commands ascent (toward the surface). */
float auv_depth_cascade(float depth_setpoint_m, float depth_m, float depth_rate_mps,
                        float dt, auv_pid_t *outer, auv_pid_t *inner);

#endif /* AUV_DEPTH_CONTROL_H */
