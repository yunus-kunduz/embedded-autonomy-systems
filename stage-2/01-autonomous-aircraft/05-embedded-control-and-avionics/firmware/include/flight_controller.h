#ifndef FLIGHT_CONTROLLER_H
#define FLIGHT_CONTROLLER_H

#include <stdint.h>
#include <stdbool.h>

/* Flight Controller (STM32H743) header */

/* Control loop rate: 100 Hz */
#define FC_CONTROL_LOOP_HZ 100
#define FC_CONTROL_LOOP_MS 10

/* Thruster count: 4 VTOL + 2 forward = 6 total */
#define FC_THRUSTER_COUNT 6
#define FC_VTOL_THRUSTER_COUNT 4
#define FC_FORWARD_THRUSTER_COUNT 2

/* Azimuth limits (degrees) */
#define FC_AZIMUTH_MIN_DEG -30.0f
#define FC_AZIMUTH_MAX_DEG 30.0f

/* Thruster power limits (Watts) */
#define FC_VTOL_THRUSTER_POWER_CONT_W 300
#define FC_VTOL_THRUSTER_POWER_PEAK_W 600
#define FC_FORWARD_THRUSTER_POWER_CONT_W 500
#define FC_FORWARD_THRUSTER_POWER_PEAK_W 1000

/* Flight modes */
typedef enum {
    FC_MODE_DISARMED = 0,
    FC_MODE_ARMED,
    FC_MODE_HOVER,
    FC_MODE_TRANSITION,
    FC_MODE_FORWARD_FLIGHT,
    FC_MODE_LANDING,
    FC_MODE_EMERGENCY,
    FC_MODE_SAFE
} fc_mode_t;

/* Thruster command */
typedef struct {
    float thrust_percent;   /* -1.0 to 1.0 */
    float azimuth_deg;      /* -30 to 30 (VTOL only) */
    bool enabled;
} thruster_cmd_t;

/* Sensor inputs */
typedef struct {
    float roll_deg;
    float pitch_deg;
    float yaw_deg;
    float roll_rate_dps;
    float pitch_rate_dps;
    float yaw_rate_dps;
    float vx_mps;
    float vy_mps;
    float vz_mps;
    float speed_mps;
    float heading_deg;
    float altitude_m;
    float latitude_deg;
    float longitude_deg;
    uint32_t timestamp_ms;
} sensor_state_t;

/* Control output */
typedef struct {
    thruster_cmd_t thrusters[FC_THRUSTER_COUNT];
    fc_mode_t mode;
    bool allocation_valid;
    uint32_t timestamp_ms;
} control_output_t;

/* Function prototypes */
void fc_init(void);
void fc_control_loop(void);
void fc_get_sensor_state(sensor_state_t *state);
void fc_set_control_output(const control_output_t *output);
bool fc_allocate_thrusters(float fx_N, float fy_N, float fz_N, float mx_Nm, float my_Nm, float mz_Nm, thruster_cmd_t *cmds);
bool fc_check_thruster_health(void);
void fc_set_mode(fc_mode_t mode);
fc_mode_t fc_get_mode(void);

#endif /* FLIGHT_CONTROLLER_H */