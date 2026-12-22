# Project components: two implemented in Rust and the C++ component relaying counts between them
add_fprime_subdirectory("${CMAKE_CURRENT_LIST_DIR}/RustCounter")
add_fprime_subdirectory("${CMAKE_CURRENT_LIST_DIR}/RustMonitor")
add_fprime_subdirectory("${CMAKE_CURRENT_LIST_DIR}/Relay")
