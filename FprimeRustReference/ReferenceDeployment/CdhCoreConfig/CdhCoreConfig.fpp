# Reference override of Svc/Subtopologies/CdhCore/CdhCoreConfig/CdhCoreConfig.fpp
module CdhCoreConfig {
    #Base ID for the CdhCore Subtopology, all components are offsets from this base ID
    constant BASE_ID = 0x01000000
    
    module QueueSizes {
        # A queued component draining its 10-deep queue answers up to 10 commands in one burst; the dispatcher holds
        # those responses on top of the dispatches in flight
        constant cmdDisp     = 20
        # A sequence issues commands back to back: rust_components logs about 18 events within 0.3 ms
        constant events      = 50
        constant tlmSend     = 10
        constant $health     = 25
    }
    

    module StackSizes {
        constant cmdDisp     = 64 * 1024
        constant events      = 64 * 1024
        constant tlmSend     = 64 * 1024
    }

    module Priorities {
        constant cmdDisp     = 35
        constant $health     = 24
        constant events      = 23
        constant tlmSend     = 22

    }

    module CpuAffinities {
        constant cmdDisp     = Os.TASK_DEFAULT
        constant events      = Os.TASK_DEFAULT
        constant tlmSend     = Os.TASK_DEFAULT
    }
}
