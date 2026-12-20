#include "csa_fbw.h"
#include "test_runner.h"
#include "test_suite.h"

void test_fbw_normal_clamps(void)
{
    csa_state_t state = {0};
    csa_fbw_output_t output;
    state.valid = true;
    csa_fbw_init();
    output = csa_fbw_update(&state, 5.0f, 0.0f, 0.0f, 0.005f);
    CHECK(output.valid);
    CHECK_EQ(output.mode, CSA_FBW_NORMAL);
    CHECK(output.elevator <= 1.0f && output.elevator >= -1.0f);
    CHECK_EQ(output.elevator, 1.0f);
}

void test_fbw_direct_clamps(void)
{
    csa_state_t state = {0};
    csa_fbw_output_t output;
    state.valid = true;
    csa_fbw_init();
    csa_fbw_set_mode(CSA_FBW_DIRECT);
    output = csa_fbw_update(&state, 5.0f, 0.0f, 0.0f, 0.005f);
    CHECK_EQ(output.mode, CSA_FBW_DIRECT);
    CHECK_EQ(output.elevator, 0.6f);
}

void test_fbw_takeover_selects_direct(void)
{
    csa_fbw_init();
    csa_fbw_takeover();
    CHECK_EQ(csa_fbw_mode(), CSA_FBW_DIRECT);
}

void test_fbw_invalid_state_is_safe_hold(void)
{
    csa_state_t state = {0};
    csa_fbw_output_t output;
    state.valid = false;
    csa_fbw_init();
    output = csa_fbw_update(&state, 1.0f, 1.0f, 1.0f, 0.005f);
    CHECK(!output.valid);
    CHECK_EQ(output.mode, CSA_FBW_SAFE_HOLD);
    CHECK_EQ(output.elevator, 0.0f);
    CHECK_EQ(output.aileron, 0.0f);
    CHECK_EQ(output.rudder, 0.0f);
}

void test_fbw_alternate_and_zero_dt(void)
{
    csa_state_t state = {0};
    csa_fbw_output_t output;
    state.valid = true;
    csa_fbw_init();
    csa_fbw_set_mode(CSA_FBW_ALTERNATE);
    output = csa_fbw_update(&state, 5.0f, 0.0f, 0.0f, 0.005f);
    CHECK_EQ(output.elevator, 0.8f);
    output = csa_fbw_update(&state, 5.0f, 0.0f, 0.0f, 0.0f);
    CHECK(!output.valid);
    CHECK_EQ(output.mode, CSA_FBW_SAFE_HOLD);
    csa_fbw_set_mode(CSA_FBW_SAFE_HOLD);
    output = csa_fbw_update(&state, 1.0f, 1.0f, 1.0f, 0.005f);
    CHECK_EQ(output.mode, CSA_FBW_SAFE_HOLD);
}
