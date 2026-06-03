#include "resource_allocator.h"
#include <stddef.h>

#define CPU_SCALE_UP_THRESHOLD    80u
#define CPU_SCALE_DOWN_THRESHOLD  30u
#define MEM_SCALE_UP_THRESHOLD    80u
#define MEM_SCALE_DOWN_THRESHOLD  30u
#define VCPU_STEP                  1u
#define MEMORY_STEP_BYTES         (64u * 1024u * 1024u)   /* 64 MiB */

static uint32_t clamp_vcpus(uint32_t vcpus, const AllocationPolicy *policy)
{
    if (vcpus < policy->min_vcpus) return policy->min_vcpus;
    if (vcpus > policy->max_vcpus) return policy->max_vcpus;
    return vcpus;
}

static uint64_t clamp_memory(uint64_t mem, const AllocationPolicy *policy)
{
    if (mem < policy->min_memory_bytes) return policy->min_memory_bytes;
    if (mem > policy->max_memory_bytes) return policy->max_memory_bytes;
    return mem;
}

static uint32_t compute_vcpu_demand(const VmStats *stats,
                                     const VirtualMachine *vm,
                                     const AllocationPolicy *policy)
{
    if (stats->cpu_usage_percent >= CPU_SCALE_UP_THRESHOLD) {
        return clamp_vcpus(vm->vcpu_count + VCPU_STEP, policy);
    }
    if (stats->cpu_usage_percent <= CPU_SCALE_DOWN_THRESHOLD) {
        uint32_t reduced = vm->vcpu_count > VCPU_STEP
            ? vm->vcpu_count - VCPU_STEP : policy->min_vcpus;
        return clamp_vcpus(reduced, policy);
    }
    return vm->vcpu_count;
}

static uint64_t compute_memory_demand(const VmStats *stats,
                                       const VirtualMachine *vm,
                                       const AllocationPolicy *policy)
{
    uint64_t pressure_threshold = (vm->memory_bytes * MEM_SCALE_UP_THRESHOLD) / 100u;
    uint64_t idle_threshold     = (vm->memory_bytes * MEM_SCALE_DOWN_THRESHOLD) / 100u;

    if (stats->memory_used_bytes >= pressure_threshold) {
        return clamp_memory(vm->memory_bytes + MEMORY_STEP_BYTES, policy);
    }
    if (stats->memory_used_bytes <= idle_threshold) {
        uint64_t reduced = vm->memory_bytes > MEMORY_STEP_BYTES
            ? vm->memory_bytes - MEMORY_STEP_BYTES : policy->min_memory_bytes;
        return clamp_memory(reduced, policy);
    }
    return vm->memory_bytes;
}

ResourceDemand resource_allocator_compute_demand(const VmStats *stats,
                                                  const VirtualMachine *vm,
                                                  const AllocationPolicy *policy)
{
    ResourceDemand demand = {0, 0};
    if (stats == NULL || vm == NULL || policy == NULL) {
        return demand;
    }
    demand.vcpu_count   = compute_vcpu_demand(stats, vm, policy);
    demand.memory_bytes = compute_memory_demand(stats, vm, policy);
    return demand;
}

int resource_allocator_apply_to_vm(VirtualMachine *vm,
                                    const ResourceDemand *demand,
                                    const AllocationPolicy *policy)
{
    if (vm == NULL || demand == NULL || policy == NULL) {
        return -1;
    }
    vm->vcpu_count   = demand->vcpu_count;
    vm->memory_bytes = demand->memory_bytes;
    return 0;
}
