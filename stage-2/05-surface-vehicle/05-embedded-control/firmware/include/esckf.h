#ifndef ESKF_H
#define ESKF_H

#include <stdint.h>
#include <stdbool.h>

/* Error-State Kalman Filter (ESKF) header */
/* 15-state ESKF: position(3), velocity(3), attitude(3), accel_bias(3), gyro_bias(3) */

#define ESKF_STATE_DIM 15
#define ESKF_MEASURE_DIM 6  /* position(3) + attitude(3) from GNSS/compass */

/* State vector layout:
 * [0-2]   : position error (m) in LOCAL_NED
 * [3-5]   : velocity error (m/s)
 * [6-8]   : attitude error (rad) small-angle
 * [9-11]  : accelerometer bias (m/s^2)
 * [12-14] : gyro bias (rad/s)
 */

typedef struct {
    float x[ESKF_STATE_DIM];     /* Error state */
    float P[ESKF_STATE_DIM][ESKF_STATE_DIM];  /* Covariance */
    float position[3];           /* Nominal position (x, y, z) in LOCAL_NED */
    float velocity[3];           /* Nominal velocity (vx, vy, vz) */
    float attitude[3];           /* Nominal attitude (roll, pitch, yaw) */
    float accel_bias[3];         /* Accelerometer bias */
    float gyro_bias[3];          /* Gyro bias */
    uint32_t timestamp_ms;       /* Last update timestamp */
    bool initialized;            /* Filter initialized flag */
} eskf_t;

/* IMU measurement */
typedef struct {
    float accel_x;   /* m/s^2 */
    float accel_y;   /* m/s^2 */
    float accel_z;   /* m/s^2 */
    float gyro_x;    /* rad/s */
    float gyro_y;    /* rad/s */
    float gyro_z;    /* rad/s */
    uint32_t timestamp_ms;
} imu_meas_t;

/* GNSS measurement */
typedef struct {
    float lat;       /* degrees */
    float lon;       /* degrees */
    float alt;       /* meters */
    float vx;        /* m/s */
    float vy;        /* m/s */
    float vz;        /* m/s */
    float yaw;       /* degrees (from GNSS compass) */
    uint32_t timestamp_ms;
} gnss_meas_t;

/* Function prototypes */
void eskf_init(eskf_t *kf);
void eskf_predict(eskf_t *kf, const imu_meas_t *imu, float dt);
void eskf_update_gnss(eskf_t *kf, const gnss_meas_t *gnss);
void eskf_get_position(const eskf_t *kf, float *x, float *y, float *z);
void eskf_get_velocity(const eskf_t *kf, float *vx, float *vy, float *vz);
void eskf_get_attitude(const eskf_t *kf, float *roll, float *pitch, float *yaw);
void eskf_reset(eskf_t *kf);

#endif /* ESKF_H */