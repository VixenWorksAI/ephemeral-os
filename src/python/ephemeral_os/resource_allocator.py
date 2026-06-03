"""Computes optimal CPU and memory allocations based on observed VM workload."""

from __future__ import annotations

from dataclasses import dataclass

from ephemeral_os.resource_monitor import VmWorkload, WorkloadLevel, classify_workload


@dataclass(frozen=True)
class AllocationBounds:
    min_vcpus: int
    max_vcpus: int
    min_memory_mb: int
    max_memory_mb: int


@dataclass(frozen=True)
class ResourceAllocation:
    vcpu_count: int
    memory_mb: int


_VCPU_SCALE_STEP = 1
_MEMORY_SCALE_STEP_MB = 64


def _scale_vcpus(current: int, level: WorkloadLevel, bounds: AllocationBounds) -> int:
    if level == WorkloadLevel.HEAVY:
        target = current + _VCPU_SCALE_STEP
    elif level == WorkloadLevel.LIGHT:
        target = current - _VCPU_SCALE_STEP
    else:
        return current
    return max(bounds.min_vcpus, min(bounds.max_vcpus, target))


def _scale_memory(current_mb: int, level: WorkloadLevel, bounds: AllocationBounds) -> int:
    if level == WorkloadLevel.HEAVY:
        target = current_mb + _MEMORY_SCALE_STEP_MB
    elif level == WorkloadLevel.LIGHT:
        target = current_mb - _MEMORY_SCALE_STEP_MB
    else:
        return current_mb
    return max(bounds.min_memory_mb, min(bounds.max_memory_mb, target))


def compute_allocation(
    workload: VmWorkload,
    current: ResourceAllocation,
    bounds: AllocationBounds,
) -> ResourceAllocation:
    memory_limit_bytes = current.memory_mb * 1024 * 1024
    level = classify_workload(workload, memory_limit_bytes)
    new_vcpus = _scale_vcpus(current.vcpu_count, level, bounds)
    new_memory_mb = _scale_memory(current.memory_mb, level, bounds)
    return ResourceAllocation(vcpu_count=new_vcpus, memory_mb=new_memory_mb)


def is_within_single_step(before: ResourceAllocation, after: ResourceAllocation) -> bool:
    vcpu_diff = abs(after.vcpu_count - before.vcpu_count)
    memory_diff = abs(after.memory_mb - before.memory_mb)
    return vcpu_diff <= _VCPU_SCALE_STEP and memory_diff <= _MEMORY_SCALE_STEP_MB
