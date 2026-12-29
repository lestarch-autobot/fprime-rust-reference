// ======================================================================
// \title  KeepRunning.hpp
// \author lestarch-autobot
// \brief  FATAL handler of the unit-test build: does nothing, so that the flight software runs on
// ======================================================================
#ifndef FPRIME_RUST_REFERENCE_KEEP_RUNNING_HPP
#define FPRIME_RUST_REFERENCE_KEEP_RUNNING_HPP

#include <Fw/Logger/Logger.hpp>
#include <Svc/FatalHandler/FatalHandlerComponentAc.hpp>

namespace FprimeRustReference {

class KeepRunning final : public Svc::FatalHandlerComponentBase {
  public:
    explicit KeepRunning(const char* compName) : Svc::FatalHandlerComponentBase(compName) {}

  private:
    void FatalReceive_handler(FwIndexType portNum, FwEventIdType Id) override {
        static_cast<void>(portNum);
        Fw::Logger::log("FATAL %" PRI_FwEventIdType " ignored by the test build.\n", Id);
    }
};

}  // namespace FprimeRustReference

#endif  // FPRIME_RUST_REFERENCE_KEEP_RUNNING_HPP
