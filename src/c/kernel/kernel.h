#ifndef EPHEMERAL_OS_KERNEL_H
#define EPHEMERAL_OS_KERNEL_H

#include <stdint.h>

typedef struct {
    uint64_t base_address;
    uint64_t size_bytes;
} MemoryRegion;

int  kernel_init(void);
void kernel_shutdown(void);
int  kernel_allocate_region(MemoryRegion *region, uint64_t size_bytes);
void kernel_free_region(MemoryRegion *region);

#endif /* EPHEMERAL_OS_KERNEL_H */
