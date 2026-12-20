#include "csa_air_data.h"
#include "test_runner.h"
#include "test_suite.h"

static void fill(csa_air_data_samples_t *samples, float altitude, float airspeed)
{
    for (unsigned index = 0; index < CSA_AIR_DATA_SOURCES; index++) {
        samples->altitude_m[index] = altitude;
        samples->airspeed_m_s[index] = airspeed;
        samples->valid[index] = true;
        samples->timestamp_ms[index] = 1000u;
    }
}

void test_air_data_majority(void)
{
    csa_air_data_samples_t samples = {0};
    csa_air_data_t result;
    fill(&samples, 1000.0f, 100.0f);
    samples.altitude_m[2] = 1005.0f;
    result = csa_air_data_vote(&samples, 1100u);
    CHECK(result.valid);
    CHECK_EQ(result.source_mask, 0x07u);
    CHECK_EQ(result.fault_mask, 0x00u);
    CHECK_EQ(result.altitude_m, 1000.0f);
    CHECK_EQ(result.airspeed_m_s, 100.0f);
}

void test_air_data_one_stale(void)
{
    csa_air_data_samples_t samples = {0};
    csa_air_data_t result;
    fill(&samples, 2000.0f, 120.0f);
    samples.timestamp_ms[1] = 100u;
    result = csa_air_data_vote(&samples, 1100u);
    CHECK(result.valid);
    CHECK_EQ(result.source_mask, 0x05u);
    CHECK_EQ(result.fault_mask, 0x02u);
}

void test_air_data_disagreement_faults(void)
{
    csa_air_data_samples_t samples = {0};
    csa_air_data_t result;
    fill(&samples, 3000.0f, 130.0f);
    samples.altitude_m[0] = 3100.0f;
    result = csa_air_data_vote(&samples, 1100u);
    CHECK(!result.valid);
    CHECK(result.fault_mask != 0u);
}

void test_air_data_insufficient_sources(void)
{
    csa_air_data_samples_t samples = {0};
    csa_air_data_t result;
    fill(&samples, 4000.0f, 140.0f);
    samples.valid[0] = false;
    samples.valid[1] = false;
    result = csa_air_data_vote(&samples, 1100u);
    CHECK(!result.valid);
}
