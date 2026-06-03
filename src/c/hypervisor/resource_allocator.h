#ifndef EPHEMERAL_OS_RESOURCE_ALLOCATOR_H
#define EPHEMERAL_OS_RESOURCE_ALLOCATOR_H

#include "hypervisor.h"
#include "resource_monitor.h"
#include <stdint.h>

typedef struct {
    uint32_t min_vcpus;
    uint32_t max_vcpus;
    uint64_t min_memory_bytes;
    uint64_t max_memory_bytes;
} AllocationPolicy;

typedef struct {
    uint32_t vcpu_count;
    uint64_t memory_bytes;
} ResourceDemand;

ResourceDemand resource_allocator_compute_demand(const VmStats *stats,
                                                  const VirtualMachine *vm,
                                                  const AllocationPolicy *policy);

int resource_allocator_apply_to_vm(VirtualMachine *vm,
                                    const ResourceDemand *demand,
                                    const AllocationPolicy *policy);

#endif /* EPHEMERAL_OS_RESOURCE_ALLOCATOR_H */
