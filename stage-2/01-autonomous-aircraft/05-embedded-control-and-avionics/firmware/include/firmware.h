#ifndef FIRMWARE_H
#define FIRMWARE_H

#include <stdint.h>
#include <stdbool.h>

/* Firmware header — Proje 01 Autonomous Hybrid VTOL Aircraft */
/* Common definitions for firmware modules */

#define RT_THRUSTER_COUNT 2
#define RT_AZIMUTH_MIN_DEG -30.0f
#define AZIMUTH_MAX_DEG 30.0f

/* Sensor state */
typedef struct {
    float roll_deg;
    float pitch_deg;
    float yaw_deg;
    float roll_rate_dps;
    float pitch_rate_dps;
    float yaw_rate_dps;
    float surge_mps;
    float sway_mps;
    float yaw_rate_dps;
    float speed_mps;
    float heading_deg;
    float latitude_deg;
    float longitude_deg;
    uint32_t timestamp_ms;
} sensor_state_t;

/* Control output */
typedef struct {
    thruster_cmd_t thrusters[RT_THRUSTER_COUNT];
    fc_mode_t mode;
    bool allocation_valid;
    uint32_t timestamp_ms;
} control_output_t;

/* Control modes */
typedef enum {
    RT_MODE_IDLE = 0,
    RT_MODE_ARMED,
    RT_MODE_ACTIVE,
    RT_MODE_DEGRADED,
    RT_MODE_SAFE
} fc_mode_t;

/* Function prototypes */
void rtc_init(void);
void rtc_control_loop(void);
void rtc_get_sensor_state(sensor_state_t *state);
void rtc_set_control_output(const control_output_t *output);
bool rtc_allocate_thrusters(float surge_N, float sway_N, float yaw_Nm, thruster_cmd_t *cmds);
bool rtc_check_thruster_health(void);
void rtc_set_mode(fc_mode_t mode);
fc_mode_t rtc_get_mode(void);

#endif /* FIRMWARE_H */