// ======================================================================
// \title  RollingStatsTester.cpp
// \brief  cpp file for RollingStats component test harness implementation class
// ======================================================================
#include "RollingStatsTester.hpp"

#include <algorithm>
#include <limits>

#include "Fw/Test/UnitTest.hpp"
#include "STest/Pick/Pick.hpp"

namespace RustUtilities {

// ----------------------------------------------------------------------
// Construction and destruction
// ----------------------------------------------------------------------

RollingStatsTester::RollingStatsTester()
    : RollingStatsGTestBase("RollingStatsTester", RollingStatsTester::MAX_HISTORY_SIZE), component("RollingStats") {
    this->initComponents();
    this->connectPorts();
}

RollingStatsTester::~RollingStatsTester() {
    this->component.deinit();
}

// ----------------------------------------------------------------------
// Tests
// ----------------------------------------------------------------------

void RollingStatsTester::samplesUpdateStatistics() {
    REQUIREMENT("REQ-RollingStats-001");
    COMMENT("UT-RS-1: every sample updates and publishes the statistics and is answered with the mean");
    U32 minimum = std::numeric_limits<U32>::max();
    U32 maximum = 0;
    F64 sum = 0.0;
    for (U32 samples = 1; samples <= 100; samples++) {
        const U32 value = STest::Pick::lowerUpper(1, 1000000);
        minimum = std::min(minimum, value);
        maximum = std::max(maximum, value);
        sum += static_cast<F64>(value);
        this->sendSample(value, samples, minimum, maximum, sum / static_cast<F64>(samples));
    }
}

void RollingStatsTester::extremeSamples() {
    REQUIREMENT("REQ-RollingStats-001");
    COMMENT("UT-RS-2: 0 and 4294967295 are ordinary samples");
    const U32 largest = std::numeric_limits<U32>::max();
    this->sendSample(largest, 1, largest, largest, static_cast<F64>(largest));
    this->sendSample(0, 2, 0, largest, static_cast<F64>(largest) / 2.0);
}

void RollingStatsTester::report() {
    REQUIREMENT("REQ-RollingStats-002");
    COMMENT("UT-RS-3: REPORT logs the statistics and leaves them unchanged");
    this->sendSample(2, 1, 2, 2, 2.0);
    this->sendSample(4, 2, 2, 4, 3.0);
    this->clearHistory();
    this->sendCmd_REPORT(0, 10);
    this->sendCmd_REPORT(0, 11);
    ASSERT_EVENTS_SIZE(2);
    ASSERT_EVENTS_Report(0, 2, 2, 4, 3.0);
    ASSERT_EVENTS_Report(1, 2, 2, 4, 3.0);
    ASSERT_CMD_RESPONSE_SIZE(2);
    ASSERT_CMD_RESPONSE(0, RollingStats::OPCODE_REPORT, 10, Fw::CmdResponse::OK);
    ASSERT_CMD_RESPONSE(1, RollingStats::OPCODE_REPORT, 11, Fw::CmdResponse::OK);
}

void RollingStatsTester::reportWithoutSamples() {
    REQUIREMENT("REQ-RollingStats-003");
    COMMENT("UT-RS-4: REPORT without samples logs NoSamples and responds EXECUTION_ERROR");
    this->clearHistory();
    this->sendCmd_REPORT(0, 10);
    ASSERT_EVENTS_SIZE(1);
    ASSERT_EVENTS_NoSamples_SIZE(1);
    ASSERT_CMD_RESPONSE_SIZE(1);
    ASSERT_CMD_RESPONSE(0, RollingStats::OPCODE_REPORT, 10, Fw::CmdResponse::EXECUTION_ERROR);
}

void RollingStatsTester::reset() {
    REQUIREMENT("REQ-RollingStats-004");
    COMMENT("UT-RS-5: RESET publishes zeroes; the next sample starts new statistics, also for the minimum");
    this->sendSample(5, 1, 5, 5, 5.0);
    this->clearHistory();
    this->sendCmd_RESET(0, 10);
    ASSERT_EVENTS_SIZE(1);
    ASSERT_EVENTS_StatsReset(0, 1);
    ASSERT_CMD_RESPONSE_SIZE(1);
    ASSERT_CMD_RESPONSE(0, RollingStats::OPCODE_RESET, 10, Fw::CmdResponse::OK);
    this->assertStatistics(0, 0, 0, 0.0);
    this->sendSample(9, 1, 9, 9, 9.0);
}

// ----------------------------------------------------------------------
// Helper functions
// ----------------------------------------------------------------------

void RollingStatsTester::sendSample(U32 value, U32 samples, U32 minimum, U32 maximum, F64 mean) {
    this->clearHistory();
    const F64 answer = this->invoke_to_sampleIn(0, value);
    ASSERT_NEAR(answer, mean, 1e-3);
    this->assertStatistics(samples, minimum, maximum, answer);
    ASSERT_EVENTS_SIZE(0);
}

void RollingStatsTester::assertStatistics(U32 samples, U32 minimum, U32 maximum, F64 mean) {
    ASSERT_TLM_SIZE(4);
    ASSERT_TLM_SampleCount(0, samples);
    ASSERT_TLM_Minimum(0, minimum);
    ASSERT_TLM_Maximum(0, maximum);
    ASSERT_TLM_Mean(0, mean);
}

}  // namespace RustUtilities
