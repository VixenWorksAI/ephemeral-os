#include "resource_monitor.h"
#include <stddef.h>

#define CPU_OVERLOAD_THRESHOLD_PERCENT    80u
#define MEMORY_PRESSURE_THRESHOLD_PERCENT 80u

int resource_monitor_sample_vm(uint32_t vm_id, VmStats *stats)
{
    if (stats == NULL || vm_id == 0) {
        return -1;
    }
    stats->vm_id             = vm_id;
    stats->cpu_usage_percent = 0;
    stats->memory_used_bytes = 0;
    return 0;
}

int resource_monitor_is_cpu_overloaded(const VmStats *stats)
{
    if (stats == NULL) {
        return 0;
    }
    return stats->cpu_usage_percent >= CPU_OVERLOAD_THRESHOLD_PERCENT;
}

int resource_monitor_is_memory_pressure(const VmStats *stats, uint64_t memory_limit_bytes)
{
    if (stats == NULL || memory_limit_bytes == 0) {
        return 0;
    }
    uint64_t threshold = (memory_limit_bytes * MEMORY_PRESSURE_THRESHOLD_PERCENT) / 100u;
    return stats->memory_used_bytes >= threshold;
}
