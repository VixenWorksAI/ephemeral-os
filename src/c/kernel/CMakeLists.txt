add_library(ephemeral_kernel STATIC kernel.c)

target_include_directories(ephemeral_kernel
    PUBLIC
        ${CMAKE_CURRENT_SOURCE_DIR}
        ${EPHEMERAL_OS_INCLUDE_DIR}
)
