####
# F prime CMakeLists.txt for the ReferenceDeployment topology.
####
add_compile_options(
  -Wno-shadow
)

register_fprime_module(
  AUTOCODER_INPUTS
    "${CMAKE_CURRENT_LIST_DIR}/instances.fpp"
    "${CMAKE_CURRENT_LIST_DIR}/system.fpp"
    "${CMAKE_CURRENT_LIST_DIR}/topology.fpp"
  SOURCES
    "${CMAKE_CURRENT_LIST_DIR}/ReferenceDeploymentTopology.cpp"
  DEPENDS
    ReferenceDeploymentCdhCoreConfig
    Fw_Logger
    Svc_PosixTime
    Svc_TlmPacketizer_config_TlmPacketizerConfig # Supports packet autocoding w/o TlmPacketizer
)
