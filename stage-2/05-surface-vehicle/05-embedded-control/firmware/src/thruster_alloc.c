/*
 * thruster_alloc.c — Differential azimuthing thruster allocation
 * Proje 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems
 * Host-reference only: fiziksel donanıma yüklenebilir hale getirmek için
 * cross-compile ve donanım testi gereklidir.
 */

#include "thruster_alloc.h"
#include <stdio.h>
#include <math.h>

/* Thruster geometry (body frame, metres) */
/* Thruster 1: front-left, Thruster 2: front-right (simplified catamaran) */
static const float THRUSTER_X[THRUSTER_COUNT] = { 0.5f, 0.5f };   /* x position (forward positive) */
static const float THRUSTER_Y[THRUSTER_COUNT] = { 0.4f, -0.4f };  /* y position (starboard positive) */
static const float THRUSTER_MAX_THRUST_N = 100.0f;                /* per thruster max thrust */

/* Allocation matrix B (3 x 2): maps thruster commands to [surge, sway, yaw] */
/* For azimuthing thrusters: B = [cos(azimuth), cos(azimuth);
                                  sin(azimuth), sin(azimuth);
                                  -y*sin(azimuth)+x*cos(azimuth), ...] */
/* Simplified: fixed azimuth = 0 deg (forward thrust) for allocation matrix */
static float B[3][THRUSTER_COUNT];

/* Pseudo-inverse of B (2 x 3) */
static float B_pinv[THRUSTER_COUNT][3];

/* Forward declarations */
static void compute_allocation_matrix(float azimuth_deg);
static void compute_pseudo_inverse(void);
static void saturate_commands(float cmds[THRUSTER_COUNT]);

/* -------------------------------------------------------------------------- */
/* Public API                                                                 */
/* -------------------------------------------------------------------------- */

bool thruster_allocate(float surge_N, float sway_N, float yaw_Nm,
                       thruster_cmd_t cmds[THRUSTER_COUNT])
{
    if (!cmds) return false;

    /* Check feasibility */
    if (!thruster_check_feasibility(surge_N, sway_N, yaw_Nm)) {
        /* Underactuated: cannot produce independent sway */
        /* Return best-effort: surge + yaw only */
        printf("[ALLOC] Warning: underactuated, sway not controllable\n");
    }

    /* Default azimuth = 0 deg (forward) for allocation */
    compute_allocation_matrix(0.0f);
    compute_pseudo_inverse();

    /* Desired generalized force vector */
    float tau[3] = { surge_N, sway_N, yaw_Nm };

    /* Compute thruster commands: u = B_pinv * tau */
    float u[THRUSTER_COUNT];
    for (int i = 0; i < THRUSTER_COUNT; i++) {
        u[i] = B_pinv[i][0]*tau[0] + B_pinv[i][1]*tau[1] + B_pinv[i][2]*tau[2];
    }

    /* Saturate to thruster limits */
    saturate_commands(u);

    /* Convert to thrust percent and azimuth */
    for (int i = 0; i < THRUSTER_COUNT; i++) {
        cmds[i].thrust_percent = u[i] / THRUSTER_MAX_THRUST_N;
        if (cmds[i].thrust_percent > THRUST_MAX) cmds[i].thrust_percent = THRUST_MAX;
        if (cmds[i].thrust_percent < THRUST_MIN) cmds[i].thrust_percent = THRUST_MIN;
        cmds[i].azimuth_deg = 0.0f;   /* Fixed forward for now */
        cmds[i].enabled = true;
    }

    return true;
}

bool thruster_check_feasibility(float surge_N, float sway_N, float yaw_Nm)
{
    /* Underactuated system: rank 2 means we cannot independently control
     * surge, sway, and yaw simultaneously. Sway cannot be controlled
     * independently with 2 azimuthing thrusters at fixed forward azimuth. */
    (void)surge_N;
    (void)yaw_Nm;
    /* We can control surge and yaw, but sway is coupled */
    if (fabsf(sway_N) > 1.0f) {
        return false;   /* Sway demand too high for underactuated system */
    }
    return true;
}

int thruster_get_rank(void)
{
    return ALLOCATION_RANK;
}

/* -------------------------------------------------------------------------- */
/* Internal                                                                   */
/* -------------------------------------------------------------------------- */

static void compute_allocation_matrix(float azimuth_deg)
{
    float az = azimuth_deg * M_PI / 180.0f;
    float cos_az = cosf(az);
    float sin_az = sinf(az);

    for (int i = 0; i < THRUSTER_COUNT; i++) {
        /* Surge component: cos(azimuth) */
        B[0][i] = cos_az;
        /* Sway component: sin(azimuth) */
        B[1][i] = sin_az;
        /* Yaw moment: -y*sin(azimuth) + x*cos(azimuth) */
        B[2][i] = -THRUSTER_Y[i] * sin_az + THRUSTER_X[i] * cos_az;
    }
}

static void compute_pseudo_inverse(void)
{
    /* For 3x2 matrix B, pseudo-inverse B^+ = (B^T * B)^-1 * B^T */
    /* B^T * B is 2x2 */
    float BtB[2][2] = { {0.0f, 0.0f}, {0.0f, 0.0f} };
    float Bt[2][3];

    /* Compute B^T */
    for (int i = 0; i < THRUSTER_COUNT; i++) {
        for (int j = 0; j < 3; j++) {
            Bt[i][j] = B[j][i];
        }
    }

    /* Compute B^T * B */
    for (int i = 0; i < 2; i++) {
        for (int j = 0; j < 2; j++) {
            for (int k = 0; k < 3; k++) {
                BtB[i][j] += Bt[i][k] * B[k][j];
            }
        }
    }

    /* Invert 2x2 matrix */
    float det = BtB[0][0]*BtB[1][1] - BtB[0][1]*BtB[1][0];
    if (fabsf(det) < 1e-6f) {
        /* Singular: use identity as fallback */
        memset(B_pinv, 0, sizeof(B_pinv));
        for (int i = 0; i < THRUSTER_COUNT; i++) B_pinv[i][i] = 1.0f;
        return;
    }

    float inv[2][2] = {
        { BtB[1][1]/det, -BtB[0][1]/det },
        { -BtB[1][0]/det, BtB[0][0]/det }
    };

    /* B_pinv = inv * B^T  (2x2 * 2x3 = 2x3) */
    for (int i = 0; i < THRUSTER_COUNT; i++) {
        for (int j = 0; j < 3; j++) {
            B_pinv[i][j] = inv[i][0]*Bt[0][j] + inv[i][1]*Bt[1][j];
        }
    }
}

static void saturate_commands(float cmds[THRUSTER_COUNT])
{
    for (int i = 0; i < THRUSTER_COUNT; i++) {
        if (cmds[i] > THRUSTER_MAX_THRUST_N) cmds[i] = THRUSTER_MAX_THRUST_N;
        if (cmds[i] < -THRUSTER_MAX_THRUST_N) cmds[i] = -THRUSTER_MAX_THRUST_N;
    }
}

/* End of file */