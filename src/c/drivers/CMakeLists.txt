add_library(ephemeral_drivers STATIC drivers.c)

target_include_directories(ephemeral_drivers
    PUBLIC
        ${CMAKE_CURRENT_SOURCE_DIR}
        ${EPHEMERAL_OS_INCLUDE_DIR}
)
