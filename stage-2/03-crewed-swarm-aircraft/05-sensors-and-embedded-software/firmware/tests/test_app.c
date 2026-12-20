#include "csa_app.h"
#include "csa_log.h"
#include "test_runner.h"
#include "test_suite.h"

void test_app_runs(void)
{
    csa_app_init();
    for (unsigned index = 0u; index < 100u; index++) {
        csa_app_step();
    }
    CHECK_EQ(csa_log_count(), 0u);
}
