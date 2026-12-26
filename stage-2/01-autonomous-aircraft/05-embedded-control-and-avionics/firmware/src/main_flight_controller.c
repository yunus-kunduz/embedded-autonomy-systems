/*
 * main_flight_controller.c — Flight Controller (STM32H743)
 * Proje 01 — Autonomous Hybrid VTOL Aircraft, Stage 2 Embedded Autonomy Systems
 * Host-reference only: fiziksel donanıma yüklenebilir hale getirmek için
 * cross-compile ve donanım testi gereklidir.
 */

#include "flight_controller.h"
#include "thruster_alloc.h"
#include "watchdog.h"
#include <stdio.h>
#include <math.h>

/* Global state */
static sensor_state_t g_sensor;
static control_output_t g_output;
static fc_mode_t g_mode = FC_MODE_DISARMED;
static uint32_t g_loop_count = 0;

/* Forward declarations */
static void read_sensors(void);
static void compute_control(void);
static void write_outputs(void);

/* -------------------------------------------------------------------------- */
/* Public API                                                                 */
/* -------------------------------------------------------------------------- */

void fc_init(void)
{
    /* Hardware initialization placeholder (STM32 HAL) */
    /* CAN-FD, UART, PWM, ADC, GPIO init would go here */
    g_mode = FC_MODE_ARMED;
    g_output.mode = FC_MODE_ARMED;
    g_output.allocation_valid = false;
    for (int i = 0; i < FC_THRUSTER_COUNT; i++) {
        g_output.thrusters[i].thrust_percent = 0.0f;
        g_output.thrusters[i].azimuth_deg = 0.0f;
        g_output.thrusters[i].enabled = false;
    }
    printf("[FC] Initialized. Mode: ARMED\n");
}

void fc_control_loop(void)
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
    g_output.timestamp_ms = g_loop_count * FC_CONTROL_LOOP_MS;
}

void fc_get_sensor_state(sensor_state_t *state)
{
    if (state) {
        *state = g_sensor;
    }
}

void fc_set_control_output(const control_output_t *output)
{
    if (output) {
        g_output = *output;
    }
}

bool fc_allocate_thrusters(float fx_N, float fy_N, float fz_N, float mx_Nm, float my_Nm, float mz_Nm, thruster_cmd_t *cmds)
{
    return thruster_allocate(fx_N, fy_N, fz_N, mx_Nm, my_Nm, mz_Nm, cmds);
}

bool fc_check_thruster_health(void)
{
    /* Placeholder: ESC health check via CAN */
    return true;
}

void fc_set_mode(fc_mode_t mode)
{
    g_mode = mode;
    g_output.mode = mode;
}

fc_mode_t fc_get_mode(void)
{
    return g_mode;
}

/* -------------------------------------------------------------------------- */
/* Internal                                                                   */
/* -------------------------------------------------------------------------- */

static void read_sensors(void)
{
    /* Placeholder: Read IMU, GNSS, barometer, compass, speed log via CAN/UART */
    g_sensor.roll_deg = 0.0f;
    g_sensor.pitch_deg = 0.0f;
    g_sensor.yaw_deg = 0.0f;
    g_sensor.roll_rate_dps = 0.0f;
    g_sensor.pitch_rate_dps = 0.0f;
    g_sensor.yaw_rate_dps = 0.0f;
    g_sensor.vx_mps = 0.0f;
    g_sensor.vy_mps = 0.0f;
    g_sensor.vz_mps = 0.0f;
    g_sensor.speed_mps = 0.0f;
    g_sensor.heading_deg = 0.0f;
    g_sensor.altitude_m = 0.0f;
    g_sensor.latitude_deg = 0.0f;
    g_sensor.longitude_deg = 0.0f;
    g_sensor.timestamp_ms = g_loop_count * FC_CONTROL_LOOP_MS;
}

static void compute_control(void)
{
    /* Placeholder: Simple altitude/heading hold logic */
    float desired_altitude = 10.0f;   /* meters, from mission planner */
    float desired_heading = 0.0f;     /* degrees, from mission planner */
    float desired_speed = 15.0f;      /* m/s, from mission planner */

    float altitude_error = desired_altitude - g_sensor.altitude_m;
    float heading_error = desired_heading - g_sensor.yaw_deg;
    float speed_error = desired_speed - g_sensor.speed_mps;

    /* Normalize heading error to [-180, 180] */
    while (heading_error > 180.0f) heading_error -= 360.0f;
    while (heading_error < -180.0f) heading_error += 360.0f;

    /* Simple P control (placeholder; replace with full autopilot) */
    float vertical_thrust_cmd = 0.3f * altitude_error;   /* 0.0 to 1.0 */
    if (vertical_thrust_cmd > 1.0f) vertical_thrust_cmd = 1.0f;
    if (vertical_thrust_cmd < -1.0f) vertical_thrust_cmd = -1.0f;

    float heading_cmd = 0.005f * heading_error;   /* deg per deg error */
    if (heading_cmd > FC_AZIMUTH_MAX_DEG) heading_cmd = FC_AZIMUTH_MAX_DEG;
    if (heading_cmd < FC_AZIMUTH_MIN_DEG) heading_cmd = FC_AZIMUTH_MIN_DEG;

    float forward_thrust_cmd = 0.3f * speed_error;   /* 0.0 to 1.0 */
    if (forward_thrust_cmd > 1.0f) forward_thrust_cmd = 1.0f;
    if (forward_thrust_cmd < -1.0f) forward_thrust_cmd = -1.0f;

    /* Allocate to thrusters */
    float fx_N = forward_thrust_cmd * (float)FC_FORWARD_THRUSTER_POWER_CONT_W / 1.5f;
    float fy_N = 0.0f;   /* Underactuated: no independent lateral */
    float fz_N = vertical_thrust_cmd * (float)FC_VTOL_THRUSTER_POWER_CONT_W / 1.5f;
    float mx_Nm = 0.0f;
    float my_Nm = heading_cmd * 0.1f;
    float mz_Nm = 0.0f;

    thruster_cmd_t cmds[FC_THRUSTER_COUNT];
    bool ok = thruster_allocate(fx_N, fy_N, fz_N, mx_Nm, my_Nm, mz_Nm, cmds);

    if (ok) {
        g_output.allocation_valid = true;
        for (int i = 0; i < FC_THRUSTER_COUNT; i++) {
            g_output.thrusters[i] = cmds[i];
            g_output.thrusters[i].enabled = (g_mode == FC_MODE_ARMED || g_mode == FC_MODE_HOVER || g_mode == FC_MODE_FORWARD_FLIGHT);
        }
    } else {
        g_output.allocation_valid = false;
        /* Fail-safe: thrusters to zero */
        for (int i = 0; i < FC_THRUSTER_COUNT; i++) {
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
        /* printf("[FC] T1: %.2f%% @ %.1f deg | T2: %.2f%% @ %.1f deg | ... */ }
    }
}

/* End of file */