/*
 * thruster_alloc.c — Differential azimuthing thruster allocation
 * Proje 04 — Autonomous Underwater Vehicle (AUV), Stage 2 Embedded Autonomy Systems
 * Host-reference only: fiziksel donanıma yüklenebilir hale getirmek için
 * cross-compile ve donanım testi gereklidir.
 */

#include "thruster_alloc.h"
#include <stdio.h>
#include <math.h>

/* Thruster geometry (body frame, metres) */
/* 4 azimuthing thrusters + 2 forward thrusters */
static const float THRUSTER_X[THRUSTER_COUNT] = { 0.4f, -0.4f, 0.4f, -0.4f, 0.0f, 0.0f };   /* x position (forward positive) */
static const float THRUSTER_Y[THRUSTER_COUNT] = { 0.3f, -0.3f, -0.3f, 0.3f, 0.0f, 0.0f };  /* y position (starboard positive) */
static const float THRUSTER_MAX_THRUST_N[THRUSTER_COUNT] = { 100.0f, 100.0f, 100.0f, 100.0f, 150.0f, 150.0f };

/* Allocation matrix B (6 x 6): maps thruster commands to [surge, sway, heave, roll, pitch, yaw] */
/* For azimuthing thrusters: B = [cos(azimuth), cos(azimuth), ...] */
/* Simplified: fixed azimuth = 0 deg (forward thrust) for allocation matrix */
static float B[6][THRUSTER_COUNT];

/* Pseudo-inverse of B (6 x 6) */
static float B_pinv[THRUSTER_COUNT][6];

/* Forward declarations */
static void compute_allocation_matrix(float azimuth_deg);
static void compute_pseudo_inverse(void);
static void saturate_commands(float cmds[THRUSTER_COUNT]);

/* -------------------------------------------------------------------------- */
/* Public API                                                                 */
/* -------------------------------------------------------------------------- */

bool thruster_allocate(float fx_N, float fy_N, float fz_N,
                       float mx_Nm, float my_Nm, float mz_Nm,
                       thruster_cmd_t cmds[THRUSTER_COUNT])
{
    if (!cmds) return false;

    /* Check feasibility */
    if (!thruster_check_feasibility(fx_N, fy_N, fz_N, mx_Nm, my_Nm, mz_Nm)) {
        /* Underactuated or saturated */
        printf("[ALLOC] Warning: allocation near limits\n");
    }

    /* Default azimuth = 0 deg (forward) for allocation matrix */
    compute_allocation_matrix(0.0f);
    compute_pseudo_inverse();

    /* Desired generalized force vector */
    float tau[6] = { fx_N, fy_N, fz_N, mx_Nm, my_Nm, mz_Nm };

    /* Compute thruster commands: u = B_pinv * tau */
    float u[THRUSTER_COUNT];
    for (int i = 0; i < THRUSTER_COUNT; i++) {
        u[i] = B_pinv[i][0]*tau[0] + B_pinv[i][1]*tau[1] + B_pinv[i][2]*tau[2] +
               B_pinv[i][3]*tau[3] + B_pinv[i][4]*tau[4] + B_pinv[i][5]*tau[5];
    }

    /* Saturate to thruster limits */
    saturate_commands(u);

    /* Convert to thrust percent and azimuth */
    for (int i = 0; i < THRUSTER_COUNT; i++) {
        cmds[i].thrust_percent = u[i] / THRUSTER_MAX_THRUST_N[i];
        if (cmds[i].thrust_percent > THRUST_MAX) cmds[i].thrust_percent = THRUST_MAX;
        if (cmds[i].thrust_percent < THRUST_MIN) cmds[i].thrust_percent = THRUST_MIN;
        cmds[i].azimuth_deg = 0.0f;   /* Fixed forward for now */
        cmds[i].enabled = true;
    }

    return true;
}

bool thruster_check_feasibility(float fx_N, float fy_N, float fz_N,
                                float mx_Nm, float my_Nm, float mz_Nm)
{
    /* With 6 thrusters, full 6-DOF allocation is possible */
    /* Check thrust limits */
    float total_thrust = fabsf(fx_N) + fabsf(fy_N) + fabsf(fz_N);
    float max_total = 0.0f;
    for (int i = 0; i < THRUSTER_COUNT; i++) max_total += THRUSTER_MAX_THRUST_N[i];

    if (total_thrust > max_total * 0.8f) {
        return false;   /* Near saturation */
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
        /* Heave component: sin(azimuth) for VTOL */
        B[2][i] = sin_az;
        /* Roll moment: -y*sin(azimuth) + x*cos(azimuth) */
        B[3][i] = -THRUSTER_Y[i] * sin_az + THRUSTER_X[i] * cos_az;
        /* Pitch moment: x*sin(azimuth) + y*cos(azimuth) */
        B[4][i] = THRUSTER_X[i] * sin_az + THRUSTER_Y[i] * cos_az;
        /* Yaw moment: x*sin(azimuth) - y*cos(azimuth) */
        B[5][i] = THRUSTER_X[i] * sin_az - THRUSTER_Y[i] * cos_az;
    }
}

static void compute_pseudo_inverse(void)
{
    /* For 6x6 matrix B, pseudo-inverse B^+ = (B^T * B)^-1 * B^T */
    float BtB[6][6] = { {0.0f, 0.0f}, {0.0f, 0.0f}, {0.0f, 0.0f}, {0.0f, 0.0f}, {0.0f, 0.0f}, {0.0f, 0.0f} };
    float Bt[6][6];

    /* Compute B^T */
    for (int i = 0; i < THRUSTER_COUNT; i++) {
        for (int j = 0; j < 6; j++) {
            Bt[i][j] = B[j][i];
        }
    }

    /* Compute B^T * B */
    for (int i = 0; i < 6; i++) {
        for (int j = 0; j < 6; j++) {
            for (int k = 0; k < 6; k++) {
                BtB[i][j] += Bt[i][k] * B[k][j];
            }
        }
    }

    /* Invert 6x6 matrix using Gaussian elimination */
    float aug[6][12];
    memset(aug, 0, sizeof(aug));
    for (int i = 0; i < 6; i++) {
        for (int j = 0; j < 6; j++) {
            aug[i][j] = BtB[i][j];
        }
        aug[i][i + 6] = 1.0f;
    }

    /* Forward elimination */
    for (int col = 0; col < 6; col++) {
        /* Find pivot */
        int pivot = col;
        float max_val = fabsf(aug[col][col]);
        for (int row = col + 1; row < 6; row++) {
            if (fabsf(aug[row][col]) > max_val) {
                max_val = fabsf(aug[row][col]);
                pivot = row;
            }
        }

        if (max_val < 1e-6f) {
            /* Singular: use identity as fallback */
            memset(B_pinv, 0, sizeof(B_pinv));
            for (int i = 0; i < THRUSTER_COUNT; i++) B_pinv[i][i] = 1.0f;
            return;
        }

        /* Swap rows */
        if (pivot != col) {
            for (int j = 0; j < 12; j++) {
                float temp = aug[col][j];
                aug[col][j] = aug[pivot][j];
                aug[pivot][j] = temp;
            }
        }

        /* Normalize pivot row */
        float pivot_val = aug[col][col];
        for (int j = 0; j < 12; j++) {
            aug[col][j] /= pivot_val;
        }

        /* Eliminate other rows */
        for (int row = 0; row < 6; row++) {
            if (row != col) {
                float factor = aug[row][col];
                for (int j = 0; j < 12; j++) {
                    aug[row][j] -= factor * aug[col][j];
                }
            }
        }
    }

    /* Extract inverse */
    float inv[6][6];
    for (int i = 0; i < 6; i++) {
        for (int j = 0; j < 6; j++) {
            inv[i][j] = aug[i][j + 6];
        }
    }

    /* B_pinv = inv * B^T  (6x6 * 6x6) */
    for (int i = 0; i < THRUSTER_COUNT; i++) {
        for (int j = 0; j < 6; j++) {
            B_pinv[i][j] = inv[i][0]*Bt[0][j] + inv[i][1]*Bt[1][j] +
                           inv[i][2]*Bt[2][j] + inv[i][3]*Bt[3][j] +
                           inv[i][4]*Bt[4][j] + inv[i][5]*Bt[5][j];
        }
    }
}

static void saturate_commands(float cmds[THRUSTER_COUNT])
{
    for (int i = 0; i < THRUSTER_COUNT; i++) {
        if (cmds[i] > THRUSTER_MAX_THRUST_N[i]) cmds[i] = THRUSTER_MAX_THRUST_N[i];
        if (cmds[i] < -THRUSTER_MAX_THRUST_N[i]) cmds[i] = -THRUSTER_MAX_THRUST_N[i];
    }
}

/* End of file */