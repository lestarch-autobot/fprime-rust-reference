module RustUtilities {

  @ Running statistics of a stream of samples, implemented in Rust
  @ fprime-rust
  passive component RollingStats {

    # ----------------------------------------------------------------------
    # General ports
    # ----------------------------------------------------------------------

    @ Receives one sample and returns the mean since the last reset
    guarded input port sampleIn: RustUtilities.Sample

    # ----------------------------------------------------------------------
    # Special ports
    # ----------------------------------------------------------------------

    @ Time stamping for events and telemetry
    time get port timeCaller

    @ Standard command interfaces
    import Fw.Command

    @ Standard event interfaces
    import Fw.Event

    @ Standard telemetry interface
    import Fw.Channel

    # ----------------------------------------------------------------------
    # Commands
    # ----------------------------------------------------------------------

    @ Report the statistics as an event; fails when no sample was received since the last reset
    guarded command REPORT opcode 0

    @ Forget every sample
    guarded command RESET opcode 1

    # ----------------------------------------------------------------------
    # Events
    # ----------------------------------------------------------------------

    @ Statistics since the last reset
    event Report(
      samples: U32 @< Number of samples
      minimum: U32 @< Smallest sample
      maximum: U32 @< Largest sample
      mean: F64 @< Mean of the samples
    ) severity activity high id 0 format "RollingStats: {} samples, min {}, max {}, mean {.3f}"

    @ REPORT was commanded before any sample arrived
    event NoSamples severity warning low id 1 format "RollingStats has no samples to report"

    @ The samples were forgotten
    event StatsReset(
      discarded: U32 @< Number of samples forgotten
    ) severity activity low id 2 format "RollingStats reset, {} samples discarded"

    # ----------------------------------------------------------------------
    # Telemetry
    # ----------------------------------------------------------------------

    @ Number of samples since the last reset
    telemetry SampleCount: U32 id 0

    @ Smallest sample since the last reset
    telemetry Minimum: U32 id 1

    @ Largest sample since the last reset
    telemetry Maximum: U32 id 2

    @ Mean of the samples since the last reset
    telemetry Mean: F64 id 3

  }

}
