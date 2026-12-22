#####
# 'ReferenceDeployment' Deployment:
#
# Links the Rust components of the project and of lib/rust-utilities, and Svc.WasmSequencer, into one F Prime topology.
#####

# Svc.WasmSequencer is disabled without a usable Rust toolchain
if (NOT TARGET Svc_WasmSequencer)
    fprime_cmake_fatal_error(
        "ReferenceDeployment requires Rust 1.87 or newer (cargo and rustc on PATH) for Svc_WasmSequencer.\n"
        "Install or update Rust: https://www.rust-lang.org/tools/install\n"
    )
endif()

add_fprime_subdirectory("${CMAKE_CURRENT_LIST_DIR}/CdhCoreConfig/")
add_fprime_subdirectory("${CMAKE_CURRENT_LIST_DIR}/Top/")

register_fprime_deployment(
    SOURCES
        "${CMAKE_CURRENT_LIST_DIR}/Main.cpp"
    DEPENDS
        ${FPRIME_CURRENT_MODULE}_Top
)
