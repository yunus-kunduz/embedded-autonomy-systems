#include <math.h>
#include <stdio.h>
#include <string.h>

#include "depth_control.h"
#include "leak_safety.h"
#include "payload_gate.h"
#include "thruster_alloc.h"
#include "watchdog.h"

static int checks = 0;
static int failures = 0;

#define CHECK(cond)                                                                     \
    do {                                                                                \
        checks++;                                                                       \
        if (!(cond)) {                                                                  \
            failures++;                                                                 \
            printf("FAIL %s:%d: %s\n", __FILE__, __LINE__, #cond);                      \
        }                                                                               \
    } while (0)

#define CHECK_NEAR(actual, expected, tol)                                                \
    do {                                                                                \
        double a_ = (double)(actual);                                                    \
        double e_ = (double)(expected);                                                  \
        checks++;                                                                       \
        if (fabs(a_ - e_) > (tol)) {                                                     \
            failures++;                                                                 \
            printf("FAIL %s:%d: %s = %.6f, expected %.6f\n", __FILE__, __LINE__, #actual, a_, e_); \
        }                                                                               \
    } while (0)

static auv_payload_in_t all_payload_in(void)
{
    auv_payload_in_t in;
    int i;

    in.arm_switch = true;
    in.inhibit = false;
    in.release_trigger = false;
    for (i = 0; i < AUV_PAYLOAD_INTERLOCK_COUNT; i++) {
        in.interlocks[i] = true;
    }
    return in;
}

static void test_depth_control(void)
{
    auv_pid_t pid;
    auv_pid_t outer;
    auv_pid_t inner;
    float thrust;

    auv_pid_init(&pid, 1.0f, 0.0f, 0.0f, -1.0f, 1.0f);
    CHECK_NEAR(auv_pid_step(&pid, 10.0f, 0.0f, 0.1f), 1.0f, 1e-6f);
    CHECK_NEAR(auv_pid_step(&pid, 0.0f, 0.0f, 0.1f), 0.0f, 1e-6f);
    auv_pid_reset(&pid);
    CHECK(auv_pid_step(&pid, 10.0f, 0.0f, 0.0f) == 0.0f);

    auv_pid_init(&outer, 0.05f, 0.0f, 0.0f, -5.0f, 5.0f);
    auv_pid_init(&inner, 1.0f, 0.0f, 0.0f, -1.0f, 1.0f);
    thrust = auv_depth_cascade(10.0f, 20.0f, 0.0f, 0.1f, &outer, &inner);
    CHECK(thrust > 0.0f); /* too deep -> ascend */
    auv_pid_reset(&outer);
    auv_pid_reset(&inner);
    thrust = auv_depth_cascade(20.0f, 10.0f, 0.0f, 0.1f, &outer, &inner);
    CHECK(thrust < 0.0f); /* too shallow -> descend */
}

static void test_allocation(void)
{
    auv_thrust_cmd_t cmd;
    int i;

    auv_alloc_init(&cmd);
    CHECK(cmd.active_count == 8);
    auv_alloc_thrust(0.0f, 0.0f, 0.0f, 2.0f, &cmd);
    for (i = 4; i < 8; i++) {
        CHECK_NEAR(cmd.cmd[i], 0.5f, 1e-6f);
    }
    CHECK(!cmd.saturated);
    auv_alloc_thrust(0.0f, 0.0f, 0.0f, 6.0f, &cmd);
    CHECK(cmd.saturated);
    CHECK_NEAR(cmd.cmd[4], 1.0f, 1e-6f);
    auv_alloc_fail_thruster(&cmd, 4, true);
    CHECK(cmd.degraded);
    CHECK(cmd.active_count == 7);
    auv_alloc_thrust(0.0f, 0.0f, 0.0f, 4.0f, &cmd);
    CHECK_NEAR(cmd.cmd[4], 0.0f, 1e-6f);
    CHECK(cmd.saturated);
    auv_alloc_fail_thruster(&cmd, 99, true);
    CHECK(cmd.active_count == 7);
}

static void test_safety(void)
{
    auv_inputs_t in;
    auv_safety_out_t out;

    memset(&in, 0, sizeof(in));
    in.battery_pct = 80.0f;
    in.battery_temp_c = 25.0f;
    in.ascent_available = true;
    auv_safety_step(&in, true, &out);
    CHECK(out.state == AUV_SAFETY_NORMAL);
    CHECK(out.motor_enabled);
    CHECK(!out.payload_locked);
    CHECK(!out.ascent_cmd);
    CHECK(out.faults == 0u);

    in.leak_detected = true;
    auv_safety_step(&in, true, &out);
    CHECK(out.state == AUV_SAFETY_ASCENT);
    CHECK(!out.motor_enabled);
    CHECK(out.payload_locked);
    CHECK(out.ascent_cmd);
    CHECK((out.faults & AUV_FAULT_LEAK) != 0u);

    in.leak_detected = false;
    in.depth_m = 120.0f;
    auv_safety_step(&in, true, &out);
    CHECK(out.state == AUV_SAFETY_ASCENT);
    CHECK((out.faults & AUV_FAULT_DEPTH) != 0u);

    in.depth_m = 40.0f;
    in.battery_temp_c = 70.0f;
    auv_safety_step(&in, true, &out);
    CHECK(out.state == AUV_SAFETY_LOCKOUT);
    CHECK((out.faults & AUV_FAULT_OVERTEMP) != 0u);

    in.battery_temp_c = 25.0f;
    auv_safety_step(&in, false, &out);
    CHECK(out.state == AUV_SAFETY_LOCKOUT);
    CHECK((out.faults & AUV_FAULT_WATCHDOG) != 0u);

    auv_safety_step(&in, true, &out);
    in.operator_inhibit = true;
    auv_safety_step(&in, true, &out);
    CHECK(out.payload_locked);
}

static void test_payload_gate(void)
{
    auv_payload_in_t in = all_payload_in();
    auv_payload_out_t out;

    auv_payload_init(&out);
    CHECK(out.state == AUV_PAYLOAD_SAFE);
    CHECK(strcmp(auv_payload_interlock_name(0), "operator_approval") == 0);
    CHECK(strcmp(auv_payload_interlock_name(99), "invalid") == 0);

    in.arm_switch = false;
    auv_payload_step(&in, &out);
    CHECK(out.state == AUV_PAYLOAD_SAFE);

    in.arm_switch = true;
    auv_payload_step(&in, &out);
    CHECK(out.state == AUV_PAYLOAD_ARMED);
    CHECK(!out.release_energized);

    in.interlocks[3] = false;
    auv_payload_step(&in, &out);
    CHECK(out.state == AUV_PAYLOAD_SAFE);
    in.interlocks[3] = true;

    in.release_trigger = true;
    auv_payload_step(&in, &out);
    CHECK(out.state == AUV_PAYLOAD_RELEASED);
    CHECK(out.release_energized);
    CHECK(out.latch_used);
    CHECK(out.released_count == 1);

    in.release_trigger = false;
    auv_payload_step(&in, &out);
    CHECK(out.state == AUV_PAYLOAD_FAULT_LOCKED);
    CHECK(!out.release_energized);

    in.release_trigger = true;
    auv_payload_step(&in, &out);
    CHECK(out.released_count == 1);

    auv_payload_init(&out);
    in = all_payload_in();
    in.inhibit = true;
    auv_payload_step(&in, &out);
    CHECK(out.state == AUV_PAYLOAD_SAFE);
    CHECK(!out.release_energized);
}

static void test_watchdog(void)
{
    auv_watchdog_t wd;

    auv_watchdog_init(&wd, 3u);
    CHECK(auv_watchdog_step(&wd));
    auv_watchdog_kick(&wd);
    CHECK(auv_watchdog_step(&wd));
    CHECK(auv_watchdog_step(&wd));
    CHECK(auv_watchdog_step(&wd));
    CHECK(!auv_watchdog_step(&wd));
    auv_watchdog_kick(&wd);
    CHECK(auv_watchdog_step(&wd));
}

int main(void)
{
    test_depth_control();
    test_allocation();
    test_safety();
    test_payload_gate();
    test_watchdog();
    printf("AUV host firmware: %d checks, %d failures\n", checks, failures);
    return failures == 0 ? 0 : 1;
}
