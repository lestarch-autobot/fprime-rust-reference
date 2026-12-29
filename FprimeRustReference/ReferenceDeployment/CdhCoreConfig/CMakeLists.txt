#####
# ReferenceDeploymentCdhCoreConfig: overrides the CdhCore subtopology configuration (command dispatcher queue depth).
# In the unit-test build it also replaces Svc.FatalHandler, for test/int/test_build.
#####
set(FATAL_HANDLER_OVERRIDE)
if (BUILD_TESTING)
    set(FATAL_HANDLER_OVERRIDE "${CMAKE_CURRENT_LIST_DIR}/test/CdhCoreFatalHandlerConfig.fpp")
endif()
register_fprime_config(
    "ReferenceDeploymentCdhCoreConfig"
    CONFIGURATION_OVERRIDES
        "${CMAKE_CURRENT_LIST_DIR}/CdhCoreConfig.fpp"
        ${FATAL_HANDLER_OVERRIDE}
    EXCLUDE_FROM_ALL
    INTERFACE
)
