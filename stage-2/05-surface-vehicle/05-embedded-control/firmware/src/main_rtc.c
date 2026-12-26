/*
 * main_rtc.c — Real-Time Controller (STM32H743)
 * Proje 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems
 * Host-reference only: fiziksel donanıma yüklenebilir hale getirmek için
 * cross-compile ve donanım testi gereklidir.
 */

#include "rtc.h"
#include "thruster_alloc.h"
#include "watchdog.h"
#include <stdio.h>
#include <math.h>

/* Global state */
static sensor_state_t g_sensor;
static control_output_t g_output;
static rtc_mode_t g_mode = RTC_MODE_OFF;
static uint32_t g_loop_count = 0;

/* Forward declarations */
static void read_sensors(void);
static void compute_control(void);
static void write_outputs(void);

/* -------------------------------------------------------------------------- */
/* Public API                                                                 */
/* -------------------------------------------------------------------------- */

void rtc_init(void)
{
    /* Hardware initialization placeholder (STM32 HAL) */
    /* CAN-FD, UART, PWM, ADC, GPIO init would go here */
    g_mode = RTC_MODE_IDLE;
    g_output.mode = RTC_MODE_IDLE;
    g_output.allocation_valid = false;
    for (int i = 0; i < RTC_THRUSTER_COUNT; i++) {
        g_output.thrusters[i].thrust_percent = 0.0f;
        g_output.thrusters[i].azimuth_deg = 0.0f;
        g_output.thrusters[i].enabled = false;
    }
    printf("[RTC] Initialized. Mode: IDLE\n");
}

void rtc_control_loop(void)
{
    /* 100 Hz control loop entry */
    g_loop_count++;

    /* 1. Read sensors */
    read_sensors();

    /* 2. Watchdog kick (heartbeat to safety MCU) */
    watchdog_kick();

    /* 3. Compute control */
    compute_control();

    /* 4. Write outputs to thrusters / servos */
    write_outputs();

    /* 5. Heartbeat timestamp */
    g_output.timestamp_ms = g_loop_count * RTC_CONTROL_LOOP_MS;
}

void rtc_get_sensor_state(sensor_state_t *state)
{
    if (state) {
        *state = g_sensor;
    }
}

void rtc_set_control_output(const control_output_t *output)
{
    if (output) {
        g_output = *output;
    }
}

bool rtc_allocate_thrusters(float surge_N, float sway_N, float yaw_Nm,
                            thruster_cmd_t *cmds)
{
    return thruster_allocate(surge_N, sway_N, yaw_Nm, cmds);
}

bool rtc_check_thruster_health(void)
{
    /* Placeholder: ESC health check via CAN */
    return true;
}

void rtc_set_mode(rtc_mode_t mode)
{
    g_mode = mode;
    g_output.mode = mode;
}

rtc_mode_t rtc_get_mode(void)
{
    return g_mode;
}

/* -------------------------------------------------------------------------- */
/* Internal                                                                   */
/* -------------------------------------------------------------------------- */

static void read_sensors(void)
{
    /* Placeholder: Read IMU, GNSS, compass, speed log via CAN/UART */
    g_sensor.roll_deg = 0.0f;
    g_sensor.pitch_deg = 0.0f;
    g_sensor.yaw_deg = 0.0f;
    g_sensor.surge_mps = 0.0f;
    g_sensor.sway_mps = 0.0f;
    g_sensor.yaw_rate_dps = 0.0f;
    g_sensor.speed_mps = 0.0f;
    g_sensor.heading_deg = 0.0f;
    g_sensor.latitude_deg = 0.0f;
    g_sensor.longitude_deg = 0.0f;
    g_sensor.timestamp_ms = g_loop_count * RTC_CONTROL_LOOP_MS;
}

static void compute_control(void)
{
    /* Placeholder: Simple heading/speed hold logic */
    float desired_heading = 0.0f;   /* From mission planner */
    float desired_speed = 1.0f;     /* m/s, from mission planner */

    float heading_error = desired_heading - g_sensor.heading_deg;
    /* Normalize to [-180, 180] */
    while (heading_error > 180.0f) heading_error -= 360.0f;
    while (heading_error < -180.0f) heading_error += 360.0f;

    float speed_error = desired_speed - g_sensor.speed_mps;

    /* Simple P control (placeholder; replace with full autopilot) */
    float thrust_cmd = 0.3f * speed_error;   /* 0.0 to 1.0 */
    if (thrust_cmd > 1.0f) thrust_cmd = 1.0f;
    if (thrust_cmd < -1.0f) thrust_cmd = -1.0f;

    float azimuth_cmd = 0.005f * heading_error;  /* deg per deg error */
    if (azimuth_cmd > RTC_AZIMUTH_MAX_DEG) azimuth_cmd = RTC_AZIMUTH_MAX_DEG;
    if (azimuth_cmd < RTC_AZIMUTH_MIN_DEG) azimuth_cmd = RTC_AZIMUTH_MIN_DEG;

    /* Allocate to thrusters */
    float surge_N = thrust_cmd * (float)RTC_THRUSTER_POWER_CONT_W / 1.5f;  /* rough */
    float sway_N = 0.0f;   /* Underactuated: no independent sway */
    float yaw_Nm = azimuth_cmd * 0.1f;           /* rough */

    thruster_cmd_t cmds[RTC_THRUSTER_COUNT];
    bool ok = thruster_allocate(surge_N, sway_N, yaw_Nm, cmds);

    if (ok) {
        g_output.allocation_valid = true;
        for (int i = 0; i < RTC_THRUSTER_COUNT; i++) {
            g_output.thrusters[i] = cmds[i];
            g_output.thrusters[i].enabled = (g_mode == RTC_MODE_ACTIVE);
        }
    } else {
        g_output.allocation_valid = false;
        /* Fail-safe: thrusters to zero */
        for (int i = 0; i < RTC_THRUSTER_COUNT; i++) {
            g_output.thrusters[i].thrust_percent = 0.0f;
            g_output.thrusters[i].enabled = false;
        }
    }
}

static void write_outputs(void)
{
    /* Placeholder: Write PWM/servo commands to ESCs via CAN */
    /* In real hardware: CAN-FD frames to ESCs */
    if (g_output.allocation_valid) {
        /* printf("[RTC] T1: %.2f%% @ %.1f deg | T2: %.2f%% @ %.1f deg\n", */
        /*        g_output.thrusters[0].thrust_percent * 100.0f, */
        /*        g_output.thrusters[0].azimuth_deg, */
        /*        g_output.thrusters[1].thrust_percent * 100.0f, */
        /*        g_output.thrusters[1].azimuth_deg); */
    }
}

/* End of file */