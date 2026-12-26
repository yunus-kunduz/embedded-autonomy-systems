#ifndef RTC_H
#define RTC_H

#include <stdint.h>
#include <stdbool.h>

/* Real-Time Controller (STM32H743) header */

/* Control loop rate: 100 Hz */
#define RTC_CONTROL_LOOP_HZ 100
#define RTC_CONTROL_LOOP_MS 10

/* Thruster allocation rank */
#define RTC_THRUSTER_COUNT 2
#define RTC_ALLOCATION_RANK 2

/* Azimuth limits (degrees) */
#define RTC_AZIMUTH_MIN_DEG -30.0f
#define RTC_AZIMUTH_MAX_DEG 30.0f

/* Thruster power limits (Watts) */
#define RTC_THRUSTER_POWER_CONT_W 300
#define RTC_THRUSTER_POWER_PEAK_W 600

/* Control modes */
typedef enum {
    RTC_MODE_OFF = 0,
    RTC_MODE_IDLE,
    RTC_MODE_ACTIVE,
    RTC_MODE_DEGRADED,
    RTC_MODE_SAFE
} rtc_mode_t;

/* Thruster command structure */
typedef struct {
    float thrust_percent;   /* -1.0 to 1.0 */
    float azimuth_deg;      /* -30 to 30 */
    bool enabled;
} thruster_cmd_t;

/* Sensor inputs */
typedef struct {
    float roll_deg;
    float pitch_deg;
    float yaw_deg;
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
    thruster_cmd_t thrusters[RTC_THRUSTER_COUNT];
    rtc_mode_t mode;
    bool allocation_valid;
    uint32_t timestamp_ms;
} control_output_t;

/* Function prototypes */
void rtc_init(void);
void rtc_control_loop(void);
void rtc_get_sensor_state(sensor_state_t *state);
void rtc_set_control_output(const control_output_t *output);
bool rtc_allocate_thrusters(float surge_N, float sway_N, float yaw_Nm,
                            thruster_cmd_t *cmds);
bool rtc_check_thruster_health(void);
void rtc_set_mode(rtc_mode_t mode);
rtc_mode_t rtc_get_mode(void);

#endif /* RTC_H */