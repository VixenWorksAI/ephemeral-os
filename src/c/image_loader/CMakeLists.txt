add_library(ephemeral_image_loader STATIC image_loader.c)

target_include_directories(ephemeral_image_loader
    PUBLIC
        ${CMAKE_CURRENT_SOURCE_DIR}
        ${EPHEMERAL_OS_INCLUDE_DIR}
)
