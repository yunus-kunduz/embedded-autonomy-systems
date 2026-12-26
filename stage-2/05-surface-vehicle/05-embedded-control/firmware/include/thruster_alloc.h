#ifndef THRUSTER_ALLOC_H
#define THRUSTER_ALLOC_H

#include <stdint.h>
#include <stdbool.h>

/* Thruster Allocation header */
/* Differential azimuthing thrusters: 2 thrusters, rank 2 allocation */

#define THRUSTER_COUNT 2
#define ALLOCATION_RANK 2
#define AZIMUTH_MIN_DEG -30.0f
#define AZIMUTH_MAX_DEG 30.0f
#define THRUST_MIN -1.0f
#define THRUST_MAX 1.0f

/* Thruster command */
typedef struct {
    float thrust_percent;   /* -1.0 to 1.0 */
    float azimuth_deg;      /* -30 to 30 */
    bool enabled;
} thruster_cmd_t;

/* Function prototypes */
/* Allocate thrust for desired surge (N), sway (N), yaw moment (Nm) */
/* Returns true if allocation successful, false if underactuated/infeasible */
bool thruster_allocate(float surge_N, float sway_N, float yaw_Nm,
                       thruster_cmd_t cmds[THRUSTER_COUNT]);

/* Check if allocation is feasible (rank check) */
bool thruster_check_feasibility(float surge_N, float sway_N, float yaw_Nm);

/* Get allocation rank */
int thruster_get_rank(void);

/* End of file */
#endif /* THRUSTER_ALLOC_H */