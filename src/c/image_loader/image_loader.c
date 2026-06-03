#include "image_loader.h"
#include <stdlib.h>
#include <string.h>

/* ISO 9660: "CD001" at byte offset 32769 */
static const uint8_t ISO9660_MAGIC[]  = { 0x43, 0x44, 0x30, 0x30, 0x31 };
#define ISO9660_MAGIC_LEN    5
#define ISO9660_MAGIC_OFFSET 32769

/* QCOW2: "QFI\xfb" at offset 0 */
static const uint8_t QCOW2_MAGIC[] = { 0x51, 0x46, 0x49, 0xFB };
#define QCOW2_MAGIC_LEN 4

/* VMDK: "KDMV" at offset 0 */
static const uint8_t VMDK_MAGIC[] = { 0x4B, 0x44, 0x4D, 0x56 };
#define VMDK_MAGIC_LEN 4

/* VHD: "conectix" at offset 0 */
static const uint8_t VHD_MAGIC[] = { 0x63, 0x6F, 0x6E, 0x65, 0x63, 0x74, 0x69, 0x78 };
#define VHD_MAGIC_LEN 8

/* VHDX: "vhdxfile" at offset 0 */
static const uint8_t VHDX_MAGIC[] = { 0x76, 0x68, 0x64, 0x78, 0x66, 0x69, 0x6C, 0x65 };
#define VHDX_MAGIC_LEN 8

static int match_magic(const uint8_t *data, size_t size,
                       const uint8_t *magic, size_t magic_len, size_t offset)
{
    if (size < offset + magic_len) {
        return 0;
    }
    return memcmp(data + offset, magic, magic_len) == 0;
}

ImageFormat image_detect_format(const uint8_t *header, size_t header_size)
{
    if (match_magic(header, header_size, ISO9660_MAGIC, ISO9660_MAGIC_LEN, ISO9660_MAGIC_OFFSET)) {
        return IMAGE_FORMAT_ISO9660;
    }
    if (match_magic(header, header_size, QCOW2_MAGIC, QCOW2_MAGIC_LEN, 0)) {
        return IMAGE_FORMAT_QCOW2;
    }
    if (match_magic(header, header_size, VMDK_MAGIC, VMDK_MAGIC_LEN, 0)) {
        return IMAGE_FORMAT_VMDK;
    }
    if (match_magic(header, header_size, VHDX_MAGIC, VHDX_MAGIC_LEN, 0)) {
        return IMAGE_FORMAT_VHDX;
    }
    if (match_magic(header, header_size, VHD_MAGIC, VHD_MAGIC_LEN, 0)) {
        return IMAGE_FORMAT_VHD;
    }
    return IMAGE_FORMAT_UNKNOWN;
}

int image_validate_magic(const uint8_t *data, size_t size, ImageFormat format)
{
    switch (format) {
        case IMAGE_FORMAT_ISO9660:
            return match_magic(data, size, ISO9660_MAGIC, ISO9660_MAGIC_LEN, ISO9660_MAGIC_OFFSET);
        case IMAGE_FORMAT_QCOW2:
            return match_magic(data, size, QCOW2_MAGIC, QCOW2_MAGIC_LEN, 0);
        case IMAGE_FORMAT_VMDK:
            return match_magic(data, size, VMDK_MAGIC, VMDK_MAGIC_LEN, 0);
        case IMAGE_FORMAT_VHD:
            return match_magic(data, size, VHD_MAGIC, VHD_MAGIC_LEN, 0);
        case IMAGE_FORMAT_VHDX:
            return match_magic(data, size, VHDX_MAGIC, VHDX_MAGIC_LEN, 0);
        case IMAGE_FORMAT_RAW:
            return 1;
        default:
            return 0;
    }
}

int image_format_supports_family(ImageFormat format, OsFamily family)
{
    switch (format) {
        case IMAGE_FORMAT_ISO9660:
        case IMAGE_FORMAT_QCOW2:
        case IMAGE_FORMAT_VMDK:
        case IMAGE_FORMAT_RAW:
            (void)family;
            return 1;
        case IMAGE_FORMAT_VHD:
        case IMAGE_FORMAT_VHDX:
            return family == OS_FAMILY_WINDOWS;
        default:
            return 0;
    }
}

ImageLoadStatus image_load_into_ram(LoadedImage *out, const uint8_t *src, size_t src_size,
                                    ImageFormat format, OsFamily family, uint32_t image_id)
{
    if (out == NULL || src == NULL || src_size == 0) {
        return IMAGE_LOAD_ERR_INVALID;
    }
    if (format == IMAGE_FORMAT_UNKNOWN) {
        return IMAGE_LOAD_ERR_FORMAT;
    }
    if (!image_format_supports_family(format, family)) {
        return IMAGE_LOAD_ERR_FORMAT;
    }
    if (!image_validate_magic(src, src_size, format)) {
        return IMAGE_LOAD_ERR_CORRUPT;
    }
    void *buffer = malloc(src_size);
    if (buffer == NULL) {
        return IMAGE_LOAD_ERR_NO_MEMORY;
    }
    memcpy(buffer, src, src_size);
    out->image_id   = image_id;
    out->format     = format;
    out->os_family  = family;
    out->data       = buffer;
    out->size_bytes = src_size;
    out->ram_only   = 1;
    return IMAGE_LOAD_OK;
}

void image_unload(LoadedImage *image)
{
    if (image == NULL) {
        return;
    }
    free(image->data);
    image->data       = NULL;
    image->size_bytes = 0;
    image->ram_only   = 0;
}
