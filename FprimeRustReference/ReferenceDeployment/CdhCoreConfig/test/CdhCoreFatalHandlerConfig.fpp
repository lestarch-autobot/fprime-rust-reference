module CdhCore {

    # F Prime copies this file to F-Prime/Svc/Subtopologies/CdhCore/CdhCoreConfig in the build cache, where the path starts

    @ Lets the flight software run on after a FATAL event, to observe what the event left behind. Unit-test builds only
    instance fatalHandler: Svc.FatalHandler base id CdhCoreConfig.BASE_ID + 0x07000 \
        type "FprimeRustReference::KeepRunning" \
        at "../../../../../FprimeRustReference/ReferenceDeployment/CdhCoreConfig/test/KeepRunning.hpp"

}
