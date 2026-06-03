cmake_minimum_required(VERSION 3.25)

project(
    EphemeralOS
    VERSION 0.1.0
    DESCRIPTION "Lightweight hypervisor OS"
    LANGUAGES C
)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)

set(EPHEMERAL_OS_INCLUDE_DIR ${CMAKE_SOURCE_DIR}/include)

add_subdirectory(src/c)
