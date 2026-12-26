/*
 * esckf.c — Error-State Kalman Filter (15-state)
 * Proje 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems
 * Host-reference only: fiziksel donanıma yüklenebilir hale getirmek için
 * cross-compile ve donanım testi gereklidir.
 */

#include "esckf.h"
#include <stdio.h>
#include <math.h>
#include <string.h>

/* Process noise covariance (tuning values) */
#define ESKF_Q_POS  0.01f
#define ESKF_Q_VEL  0.1f
#define ESKF_Q_ATT  0.01f
#define ESKF_Q_ACC_BIAS 0.001f
#define ESKF_Q_GYRO_BIAS 0.0001f

/* Measurement noise covariance */
#define ESKF_R_POS  0.25f   /* GNSS position noise (m^2) */
#define ESKF_R_ATT  0.01f   /* Compass heading noise (rad^2) */

/* Gravity */
#define ESKF_GRAVITY 9.81f

/* Helper: matrix-vector multiply (3x3 * 3x1) */
static void mat33_vec3_mul(const float A[3][3], const float v[3], float out[3])
{
    for (int i = 0; i < 3; i++) {
        out[i] = A[i][0]*v[0] + A[i][1]*v[1] + A[i][2]*v[2];
    }
}

/* Helper: 3x3 skew-symmetric matrix from vector */
static void vec3_skew(const float v[3], float S[3][3])
{
    S[0][0] = 0.0f;   S[0][1] = -v[2]; S[0][2] =  v[1];
    S[1][0] =  v[2];   S[1][1] = 0.0f;   S[1][2] = -v[0];
    S[2][0] = -v[1];   S[2][1] =  v[0];   S[2][2] = 0.0f;
}

/* Helper: identity matrix */
static void mat_identity(float A[ESKF_STATE_DIM][ESKF_STATE_DIM])
{
    memset(A, 0, sizeof(float)*ESKF_STATE_DIM*ESKF_STATE_DIM);
    for (int i = 0; i < ESKF_STATE_DIM; i++) A[i][i] = 1.0f;
}

/* Helper: matrix add C = A + B */
static void mat_add(float A[ESKF_STATE_DIM][ESKF_STATE_DIM],
                    float B[ESKF_STATE_DIM][ESKF_STATE_DIM],
                    float C[ESKF_STATE_DIM][ESKF_STATE_DIM])
{
    for (int i = 0; i < ESKF_STATE_DIM; i++)
        for (int j = 0; j < ESKF_STATE_DIM; j++)
            C[i][j] = A[i][j] + B[i][j];
}

/* Helper: matrix multiply C = A * B (square) */
static void mat_mul(float A[ESKF_STATE_DIM][ESKF_STATE_DIM],
                    float B[ESKF_STATE_DIM][ESKF_STATE_DIM],
                    float C[ESKF_STATE_DIM][ESKF_STATE_DIM])
{
    float tmp[ESKF_STATE_DIM][ESKF_STATE_DIM];
    memset(tmp, 0, sizeof(tmp));
    for (int i = 0; i < ESKF_STATE_DIM; i++)
        for (int j = 0; j < ESKF_STATE_DIM; j++)
            for (int k = 0; k < ESKF_STATE_DIM; k++)
                tmp[i][j] += A[i][k] * B[k][j];
    memcpy(C, tmp, sizeof(tmp));
}

/* Helper: matrix transpose */
static void mat_transpose(float A[ESKF_STATE_DIM][ESKF_STATE_DIM],
                          float At[ESKF_STATE_DIM][ESKF_STATE_DIM])
{
    for (int i = 0; i < ESKF_STATE_DIM; i++)
        for (int j = 0; j < ESKF_STATE_DIM; j++)
            At[j][i] = A[i][j];
}

/* Helper: vector copy */
static void vec_copy(const float *src, float *dst, int n)
{
    for (int i = 0; i < n; i++) dst[i] = src[i];
}

/* -------------------------------------------------------------------------- */
/* Public API                                                                 */
/* -------------------------------------------------------------------------- */

void eskf_init(eskf_t *kf)
{
    if (!kf) return;
    memset(kf, 0, sizeof(*kf));
    mat_identity(kf->P);
    /* Initialize covariance with reasonable values */
    for (int i = 0; i < 3; i++) {
        kf->P[i][i] = ESKF_Q_POS;      /* position */
        kf->P[i+3][i+3] = ESKF_Q_VEL;  /* velocity */
        kf->P[i+6][i+6] = ESKF_Q_ATT;  /* attitude */
        kf->P[i+9][i+9] = ESKF_Q_ACC_BIAS;
        kf->P[i+12][i+12] = ESKF_Q_GYRO_BIAS;
    }
    kf->initialized = true;
    kf->timestamp_ms = 0;
    printf("[ESKF] Initialized. State dimension: %d\n", ESKF_STATE_DIM);
}

void eskf_predict(eskf_t *kf, const imu_meas_t *imu, float dt)
{
    if (!kf || !imu || !kf->initialized || dt <= 0.0f) return;

    /* 1. Predict nominal state (simple kinematic model) */
    /* Position update: p = p + v*dt + 0.5*a*dt^2 */
    for (int i = 0; i < 3; i++) {
        kf->position[i] += kf->velocity[i] * dt +
                           0.5f * (imu->accel_x - kf->accel_bias[i]) * dt * dt;
        kf->velocity[i] += (imu->accel_x - kf->accel_bias[i]) * dt;
        kf->attitude[i] += (imu->gyro_x - kf->gyro_bias[i]) * dt;
    }

    /* 2. Predict covariance: P = F*P*F^T + Q */
    /* Simplified: diagonal Q addition */
    float Q[ESKF_STATE_DIM][ESKF_STATE_DIM];
    memset(Q, 0, sizeof(Q));
    for (int i = 0; i < 3; i++) {
        Q[i][i] = ESKF_Q_POS * dt;
        Q[i+3][i+3] = ESKF_Q_VEL * dt;
        Q[i+6][i+6] = ESKF_Q_ATT * dt;
        Q[i+9][i+9] = ESKF_Q_ACC_BIAS * dt;
        Q[i+12][i+12] = ESKF_Q_GYRO_BIAS * dt;
    }

    /* F*P*F^T approximated as P + Q for small dt (simplified host-reference) */
    float P_new[ESKF_STATE_DIM][ESKF_STATE_DIM];
    mat_add(kf->P, Q, P_new);
    memcpy(kf->P, P_new, sizeof(P_new));

    kf->timestamp_ms = imu->timestamp_ms;
}

void eskf_update_gnss(eskf_t *kf, const gnss_meas_t *gnss)
{
    if (!kf || !gnss || !kf->initialized) return;

    /* Measurement vector: position (lat/lon converted to local NED approx) + yaw */
    float z[ESKF_MEASURE_DIM];
    z[0] = gnss->lat;   /* Simplified: treat as local x */
    z[1] = gnss->lon;   /* Simplified: treat as local y */
    z[2] = gnss->alt;   /* local z */
    z[3] = gnss->vx;
    z[4] = gnss->vy;
    z[5] = gnss->yaw;

    /* Measurement model H: maps state to measurement */
    /* Simplified: H is identity for position/velocity/attitude components */
    float H[ESKF_MEASURE_DIM][ESKF_STATE_DIM];
    memset(H, 0, sizeof(H));
    for (int i = 0; i < 3; i++) {
        H[i][i] = 1.0f;           /* position */
        H[i+3][i+3] = 1.0f;       /* velocity */
    }
    H[5][6] = 1.0f;               /* yaw from attitude */

    /* Innovation: y = z - H*x */
    float y[ESKF_MEASURE_DIM];
    memset(y, 0, sizeof(y));
    y[0] = z[0] - kf->position[0];
    y[1] = z[1] - kf->position[1];
    y[2] = z[2] - kf->position[2];
    y[3] = z[3] - kf->velocity[0];
    y[4] = z[4] - kf->velocity[1];
    y[5] = z[5] - kf->attitude[2];

    /* Innovation covariance: S = H*P*H^T + R */
    float R[ESKF_MEASURE_DIM][ESKF_MEASURE_DIM];
    memset(R, 0, sizeof(R));
    for (int i = 0; i < 3; i++) R[i][i] = ESKF_R_POS;
    for (int i = 3; i < 5; i++) R[i][i] = ESKF_R_POS;
    R[5][5] = ESKF_R_ATT;

    /* Simplified Kalman gain (host-reference, diagonal approximation) */
    float K[ESKF_STATE_DIM][ESKF_MEASURE_DIM];
    memset(K, 0, sizeof(K));
    for (int i = 0; i < ESKF_MEASURE_DIM; i++) {
        /* K[i][i] = P[i][i] / (P[i][i] + R[i][i]) */
        float denom = kf->P[i][i] + R[i][i];
        if (denom > 0.0f) {
            K[i][i] = kf->P[i][i] / denom;
        }
    }

    /* Update state: x = x + K*y */
    for (int i = 0; i < ESKF_STATE_DIM; i++) {
        float correction = 0.0f;
        for (int j = 0; j < ESKF_MEASURE_DIM; j++) {
            correction += K[i][j] * y[j];
        }
        kf->x[i] += correction;
    }

    /* Fold error state into nominal state */
    kf->position[0] += kf->x[0];
    kf->position[1] += kf->x[1];
    kf->position[2] += kf->x[2];
    kf->velocity[0] += kf->x[3];
    kf->velocity[1] += kf->x[4];
    kf->velocity[2] += kf->x[5];
    kf->attitude[0] += kf->x[6];
    kf->attitude[1] += kf->x[7];
    kf->attitude[2] += kf->x[8];
    kf->accel_bias[0] += kf->x[9];
    kf->accel_bias[1] += kf->x[10];
    kf->accel_bias[2] += kf->x[11];
    kf->gyro_bias[0] += kf->x[12];
    kf->gyro_bias[1] += kf->x[13];
    kf->gyro_bias[2] += kf->x[14];

    /* Reset error state */
    memset(kf->x, 0, sizeof(kf->x));

    /* Update covariance: P = (I - K*H)*P (simplified) */
    float KH[ESKF_STATE_DIM][ESKF_STATE_DIM];
    memset(KH, 0, sizeof(KH));
    for (int i = 0; i < ESKF_STATE_DIM; i++)
        for (int j = 0; j < ESKF_MEASURE_DIM; j++)
            if (K[i][j] != 0.0f && H[j][i] != 0.0f)
                KH[i][i] = K[i][j] * H[j][i];

    float P_new[ESKF_STATE_DIM][ESKF_STATE_DIM];
    for (int i = 0; i < ESKF_STATE_DIM; i++)
        for (int j = 0; j < ESKF_STATE_DIM; j++)
            P_new[i][j] = kf->P[i][j] * (1.0f - KH[i][j]);
    memcpy(kf->P, P_new, sizeof(P_new));

    kf->timestamp_ms = gnss->timestamp_ms;
}

void eskf_get_position(const eskf_t *kf, float *x, float *y, float *z)
{
    if (!kf) return;
    if (x) *x = kf->position[0];
    if (y) *y = kf->position[1];
    if (z) *z = kf->position[2];
}

void eskf_get_velocity(const eskf_t *kf, float *vx, float *vy, float *vz)
{
    if (!kf) return;
    if (vx) *vx = kf->velocity[0];
    if (vy) *vy = kf->velocity[1];
    if (vz) *vz = kf->velocity[2];
}

void eskf_get_attitude(const eskf_t *kf, float *roll, float *pitch, float *yaw)
{
    if (!kf) return;
    if (roll) *roll = kf->attitude[0];
    if (pitch) *pitch = kf->attitude[1];
    if (yaw) *yaw = kf->attitude[2];
}

void eskf_reset(eskf_t *kf)
{
    if (!kf) return;
    memset(kf->x, 0, sizeof(kf->x));
    mat_identity(kf->P);
    for (int i = 0; i < 3; i++) {
        kf->P[i][i] = ESKF_Q_POS;
        kf->P[i+3][i+3] = ESKF_Q_VEL;
        kf->P[i+6][i+6] = ESKF_Q_ATT;
        kf->P[i+9][i+9] = ESKF_Q_ACC_BIAS;
        kf->P[i+12][i+12] = ESKF_Q_GYRO_BIAS;
    }
    memset(kf->position, 0, sizeof(kf->position));
    memset(kf->velocity, 0, sizeof(kf->velocity));
    memset(kf->attitude, 0, sizeof(kf->attitude));
    memset(kf->accel_bias, 0, sizeof(kf->accel_bias));
    memset(kf->gyro_bias, 0, sizeof(kf->gyro_bias));
    kf->timestamp_ms = 0;
}

/* End of file */