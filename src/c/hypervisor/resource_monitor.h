#ifndef EPHEMERAL_OS_RESOURCE_MONITOR_H
#define EPHEMERAL_OS_RESOURCE_MONITOR_H

#include <stdint.h>

typedef struct {
    uint32_t vm_id;
    uint32_t cpu_usage_percent;   /* 0 - 100 */
    uint64_t memory_used_bytes;
} VmStats;

int resource_monitor_sample_vm(uint32_t vm_id, VmStats *stats);
int resource_monitor_is_cpu_overloaded(const VmStats *stats);
int resource_monitor_is_memory_pressure(const VmStats *stats, uint64_t memory_limit_bytes);

#endif /* EPHEMERAL_OS_RESOURCE_MONITOR_H */
