add_subdirectory(kernel)
add_subdirectory(hypervisor)
add_subdirectory(drivers)
add_subdirectory(image_loader)

add_executable(ephemeral-os main.c)

target_include_directories(ephemeral-os PRIVATE ${EPHEMERAL_OS_INCLUDE_DIR})

target_link_libraries(ephemeral-os
    PRIVATE
        ephemeral_kernel
        ephemeral_hypervisor
        ephemeral_drivers
        ephemeral_image_loader
)
