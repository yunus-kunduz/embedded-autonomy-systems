#ifndef THRUSTER_ALLOC_H
#define THRUSTER_ALLOC_H

#include <stdint.h>
#include <stdbool.h>

/* Thruster Allocation header */
/* Differential azimuthing thrusters + forward thrusters: 6 thrusters total, rank 6 allocation */

#define THRUSTER_COUNT 6
#define FC_VTOL_THRUSTER_COUNT 4
#define FC_FORWARD_THRUSTER_COUNT 2
#define ALLOCATION_RANK 6
#define AZIMUTH_MIN_DEG -30.0f
#define AZIMUTH_MAX_DEG 30.0f
#define THRUST_MIN -1.0f
#define THRUST_MAX 1.0f

/* Thruster command */
typedef struct {
    float thrust_percent;   /* -1.0 to 1.0 */
    float azimuth_deg;      /* -30 to 30 (VTOL only) */
    bool enabled;
} thruster_cmd_t;

/* Function prototypes */
/* Allocate thrust for desired forces (N) and moments (Nm) */
/* Returns true if allocation successful, false if infeasible */
bool thruster_allocate(float fx_N, float fy_N, float fz_N,
                       float mx_Nm, float my_Nm, float mz_Nm,
                       thruster_cmd_t cmds[THRUSTER_COUNT]);

/* Check if allocation is feasible (rank check) */
bool thruster_check_feasibility(float fx_N, float fy_N, float fz_N,
                                float mx_Nm, float my_Nm, float mz_Nm);

/* Get allocation rank */
int thruster_get_rank(void);

/* End of file */
#endif /* THRUSTER_ALLOC_H */