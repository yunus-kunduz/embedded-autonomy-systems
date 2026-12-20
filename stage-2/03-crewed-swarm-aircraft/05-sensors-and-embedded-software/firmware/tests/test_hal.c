#include "csa_hal.h"
#include "test_runner.h"
#include "test_suite.h"

void test_hal_sim_interface(void)
{
    csa_state_t state = {0};
    CHECK(csa_hal_init());
    csa_hal_set_physical_arm(true);
    CHECK(csa_hal_physical_arm());
    CHECK(!csa_hal_release_rail());
    CHECK(!csa_hal_cell_driver(3u));
    CHECK(!csa_hal_cell_driver(9u));
    csa_hal_set_release_confirm(3u, true);
    CHECK(csa_hal_read_release_confirm(3u));
    CHECK(!csa_hal_read_release_confirm(9u));
    csa_hal_write_surface(0u, 0.5f);
    csa_hal_write_surface(9u, 0.5f);
    csa_hal_inject_state(0.2f, true);
    CHECK(csa_hal_read_state(&state));
    CHECK(state.valid);
    CHECK(!csa_hal_read_state(NULL));
}
