####
# fprime-rust-reference root CMakeLists.txt
#
# Sets up the build for the FprimeRustReference project, which runs components written in Rust, from the project and from
# a second library, next to C++ components and ``Svc.WasmSequencer`` in one F Prime topology.
####
cmake_minimum_required(VERSION 3.24.2)
project(FprimeRustReference C CXX)


###
# F' Core Setup
# Pulls in F Prime's CMake API (FPrime.cmake) which is responsible for
# loading ``settings.ini`` and arranging the build graph.
###
include("${CMAKE_CURRENT_LIST_DIR}/lib/fprime/cmake/FPrime.cmake")

# F Prime installs the deployment of every build cache into build-artifacts. Keep the one ``fprime-util check --all``
# builds in the unit-test build cache, so that it does not replace the deployment of ``fprime-util build``.
if (BUILD_TESTING)
    set(FPRIME_INSTALL_DEST "${CMAKE_BINARY_DIR}/build-artifacts")
endif()

# Set up the Rust integration: registers the fprime_rust build target.  This must happen *between*
# ``FPrime.cmake`` and ``fprime_setup_included_code()``, the same shape as fprime-python-reference's
# ``include(FprimePython)``.  No FPRIME_ENABLE_JSON_MODEL_GENERATION: fprime-rust reads the FPP model
# in-process (fprime-fpp-python); no JSON model is generated or read.
include(FprimeRust)


# NOTE: register custom targets between these two lines
fprime_setup_included_code()


# This includes project-wide objects
add_fprime_subdirectory("${CMAKE_CURRENT_LIST_DIR}/FprimeRustReference")
