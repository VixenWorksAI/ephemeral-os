#ifndef EPHEMERAL_OS_IMAGE_LOADER_H
#define EPHEMERAL_OS_IMAGE_LOADER_H

#include <stddef.h>
#include <stdint.h>

typedef enum {
    IMAGE_FORMAT_ISO9660,
    IMAGE_FORMAT_QCOW2,
    IMAGE_FORMAT_RAW,
    IMAGE_FORMAT_VMDK,
    IMAGE_FORMAT_VHD,
    IMAGE_FORMAT_VHDX,
    IMAGE_FORMAT_UNKNOWN,
} ImageFormat;

typedef enum {
    OS_FAMILY_LINUX,
    OS_FAMILY_WINDOWS,
} OsFamily;

typedef enum {
    IMAGE_LOAD_OK            =  0,
    IMAGE_LOAD_ERR_INVALID   = -1,
    IMAGE_LOAD_ERR_FORMAT    = -2,
    IMAGE_LOAD_ERR_CORRUPT   = -3,
    IMAGE_LOAD_ERR_NO_MEMORY = -4,
} ImageLoadStatus;

typedef struct {
    uint32_t    image_id;
    ImageFormat format;
    OsFamily    os_family;
    void       *data;
    size_t      size_bytes;
    int         ram_only;
} LoadedImage;

ImageFormat    image_detect_format(const uint8_t *header, size_t header_size);
int            image_validate_magic(const uint8_t *data, size_t size, ImageFormat format);
int            image_format_supports_family(ImageFormat format, OsFamily family);
ImageLoadStatus image_load_into_ram(LoadedImage *out, const uint8_t *src, size_t src_size,
                                    ImageFormat format, OsFamily family, uint32_t image_id);
void           image_unload(LoadedImage *image);

#endif /* EPHEMERAL_OS_IMAGE_LOADER_H */
