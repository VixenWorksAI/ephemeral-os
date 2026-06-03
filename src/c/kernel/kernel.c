#include "kernel.h"
#include <stddef.h>

static int kernel_initialized = 0;

int kernel_init(void) {
    kernel_initialized = 1;
    return 0;
}

void kernel_shutdown(void) {
    kernel_initialized = 0;
}

int kernel_allocate_region(MemoryRegion *region, uint64_t size_bytes) {
    if (!kernel_initialized || region == NULL || size_bytes == 0) {
        return -1;
    }
    region->base_address = 0;
    region->size_bytes   = size_bytes;
    return 0;
}

void kernel_free_region(MemoryRegion *region) {
    if (region == NULL) {
        return;
    }
    region->base_address = 0;
    region->size_bytes   = 0;
}
