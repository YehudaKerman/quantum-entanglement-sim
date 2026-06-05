cmake_minimum_required(VERSION 3.20)
project(quantum_entanglement CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Release build by default
if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release)
endif()
add_compile_options(-O2 -Wall -Wextra)

# Eigen3 — try system install, fall back to local extern/
find_package(Eigen3 3.4 NO_MODULE QUIET)
if(NOT Eigen3_FOUND)
    set(EIGEN3_INCLUDE_DIR "${CMAKE_SOURCE_DIR}/extern")
    add_library(Eigen3::Eigen INTERFACE IMPORTED)
    set_target_properties(Eigen3::Eigen PROPERTIES
        INTERFACE_INCLUDE_DIRECTORIES "${EIGEN3_INCLUDE_DIR}")
    message(STATUS "Using local Eigen3 from extern/")
endif()

# Shared library (callable from Python via ctypes/pybind11)
add_library(quantum_core SHARED
    core/quantum_core.cpp
)
target_include_directories(quantum_core PUBLIC core)
target_link_libraries(quantum_core PUBLIC Eigen3::Eigen)

# CLI executable
add_executable(quantum_sim
    core/main.cpp
)
target_include_directories(quantum_sim PRIVATE core)
target_link_libraries(quantum_sim PRIVATE quantum_core Eigen3::Eigen)
