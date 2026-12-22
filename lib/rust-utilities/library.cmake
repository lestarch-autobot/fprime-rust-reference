####
# library.cmake:
#
# Entry point of the `rust-utilities` F Prime library: Rust components kept outside the project tree and loaded through
# `library_locations` in `settings.ini`. They reach the deployment's executable in the same Rust archive as the
# project's own Rust components.
####
add_fprime_subdirectory("${CMAKE_CURRENT_LIST_DIR}/RustUtilities/Ports")
add_fprime_subdirectory("${CMAKE_CURRENT_LIST_DIR}/RustUtilities/RollingStats")
