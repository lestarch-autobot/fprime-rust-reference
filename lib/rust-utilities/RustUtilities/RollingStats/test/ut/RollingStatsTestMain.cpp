// ======================================================================
// \title  RollingStatsTestMain.cpp
// \brief  cpp file for RollingStats component test main function
// ======================================================================
#include "RollingStatsTester.hpp"
#include "STest/Random/Random.hpp"

TEST(Nominal, UT_RS_1_samplesUpdateStatistics) {
    RustUtilities::RollingStatsTester().samplesUpdateStatistics();
}
TEST(Nominal, UT_RS_2_extremeSamples) {
    RustUtilities::RollingStatsTester().extremeSamples();
}
TEST(Nominal, UT_RS_3_report) {
    RustUtilities::RollingStatsTester().report();
}
TEST(OffNominal, UT_RS_4_reportWithoutSamples) {
    RustUtilities::RollingStatsTester().reportWithoutSamples();
}
TEST(Nominal, UT_RS_5_reset) {
    RustUtilities::RollingStatsTester().reset();
}

int main(int argc, char** argv) {
    ::testing::InitGoogleTest(&argc, argv);
    STest::Random::seed();
    return RUN_ALL_TESTS();
}
