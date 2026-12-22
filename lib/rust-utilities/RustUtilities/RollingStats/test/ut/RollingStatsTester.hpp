// ======================================================================
// \title  RollingStatsTester.hpp
// \brief  hpp file for RollingStats component test harness implementation class
// ======================================================================
#ifndef RustUtilities_RollingStatsTester_HPP
#define RustUtilities_RollingStatsTester_HPP

#include "RustUtilities/RollingStats/RollingStats.hpp"
#include "RustUtilities/RollingStats/RollingStatsGTestBase.hpp"

namespace RustUtilities {

class RollingStatsTester final : public RollingStatsGTestBase {
  public:
    // ----------------------------------------------------------------------
    // Constants
    // ----------------------------------------------------------------------

    // Maximum size of histories storing events, telemetry, and port outputs
    static const FwSizeType MAX_HISTORY_SIZE = 200;

    // Instance ID supplied to the component instance under test
    static const FwEnumStoreType TEST_INSTANCE_ID = 0;

  public:
    // ----------------------------------------------------------------------
    // Construction and destruction
    // ----------------------------------------------------------------------

    //! Construct object RollingStatsTester
    RollingStatsTester();

    //! Destroy object RollingStatsTester
    ~RollingStatsTester();

  public:
    // ----------------------------------------------------------------------
    // Tests
    // ----------------------------------------------------------------------

    //! UT-RS-1: random samples against statistics computed here
    void samplesUpdateStatistics();
    //! UT-RS-2: extreme sample values
    void extremeSamples();
    //! UT-RS-3: REPORT after samples
    void report();
    //! UT-RS-4: REPORT without samples
    void reportWithoutSamples();
    //! UT-RS-5: RESET forgets every sample
    void reset();

  private:
    // ----------------------------------------------------------------------
    // Helper functions
    // ----------------------------------------------------------------------

    //! Send one sample; check the answer and the telemetry written for it
    void sendSample(U32 value, U32 samples, U32 minimum, U32 maximum, F64 mean);

    //! Check the only sample of every channel written since the history was cleared
    void assertStatistics(U32 samples, U32 minimum, U32 maximum, F64 mean);

    //! Connect ports
    void connectPorts();

    //! Initialize components
    void initComponents();

  private:
    // ----------------------------------------------------------------------
    // Member variables
    // ----------------------------------------------------------------------

    //! The component under test
    RollingStats component;
};

}  // namespace RustUtilities

#endif
