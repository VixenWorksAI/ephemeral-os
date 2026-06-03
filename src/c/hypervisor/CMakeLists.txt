add_library(ephemeral_hypervisor STATIC hypervisor.c)

target_include_directories(ephemeral_hypervisor
    PUBLIC
        ${CMAKE_CURRENT_SOURCE_DIR}
        ${EPHEMERAL_OS_INCLUDE_DIR}
)
