"""Unit tests for the dynamic resource allocation module."""

import pytest

from ephemeral_os.resource_allocator import (
    AllocationBounds,
    ResourceAllocation,
    compute_allocation,
    is_within_single_step,
)
from ephemeral_os.resource_monitor import VmWorkload, WorkloadLevel, classify_workload


# ── AllocationBounds fixtures ────────────────────────────────────────────────


def _bounds(min_vcpus: int = 1, max_vcpus: int = 8,
             min_memory_mb: int = 256, max_memory_mb: int = 4096) -> AllocationBounds:
    return AllocationBounds(
        min_vcpus=min_vcpus,
        max_vcpus=max_vcpus,
        min_memory_mb=min_memory_mb,
        max_memory_mb=max_memory_mb,
    )


def _current(vcpu_count: int = 2, memory_mb: int = 1024) -> ResourceAllocation:
    return ResourceAllocation(vcpu_count=vcpu_count, memory_mb=memory_mb)


# ── classify_workload unit tests ─────────────────────────────────────────────


def test_classify_heavy_cpu_workload_returns_heavy() -> None:
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=90.0, memory_used_bytes=0)
    level = classify_workload(workload, memory_limit_bytes=1024 * 1024 * 1024)
    assert level == WorkloadLevel.HEAVY


def test_classify_light_cpu_workload_with_light_memory_returns_light() -> None:
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=10.0, memory_used_bytes=0)
    level = classify_workload(workload, memory_limit_bytes=1024 * 1024 * 1024)
    assert level == WorkloadLevel.LIGHT


def test_classify_moderate_cpu_workload_returns_moderate() -> None:
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=50.0,
                          memory_used_bytes=512 * 1024 * 1024)
    level = classify_workload(workload, memory_limit_bytes=1024 * 1024 * 1024)
    assert level == WorkloadLevel.MODERATE


def test_classify_heavy_memory_workload_returns_heavy() -> None:
    limit = 1024 * 1024 * 1024
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=10.0,
                          memory_used_bytes=int(limit * 0.9))
    level = classify_workload(workload, memory_limit_bytes=limit)
    assert level == WorkloadLevel.HEAVY


def test_classify_workload_with_zero_memory_limit_uses_cpu_only() -> None:
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=10.0, memory_used_bytes=0)
    level = classify_workload(workload, memory_limit_bytes=0)
    assert level == WorkloadLevel.LIGHT


def test_classify_at_exact_cpu_heavy_threshold_is_heavy() -> None:
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=80.0, memory_used_bytes=0)
    level = classify_workload(workload, memory_limit_bytes=1024 * 1024 * 1024)
    assert level == WorkloadLevel.HEAVY


def test_classify_at_exact_cpu_light_threshold_is_light() -> None:
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=30.0, memory_used_bytes=0)
    level = classify_workload(workload, memory_limit_bytes=1024 * 1024 * 1024)
    assert level == WorkloadLevel.LIGHT


# ── compute_allocation unit tests ────────────────────────────────────────────


def test_heavy_workload_increases_vcpu_count() -> None:
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=90.0, memory_used_bytes=0)
    result = compute_allocation(workload, _current(vcpu_count=2), _bounds())
    assert result.vcpu_count == 3


def test_heavy_workload_increases_memory() -> None:
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=90.0,
                          memory_used_bytes=900 * 1024 * 1024)
    result = compute_allocation(workload, _current(vcpu_count=2, memory_mb=1024), _bounds())
    assert result.memory_mb == 1024 + 64


def test_light_workload_decreases_vcpu_count() -> None:
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=10.0, memory_used_bytes=0)
    result = compute_allocation(workload, _current(vcpu_count=4), _bounds())
    assert result.vcpu_count == 3


def test_light_workload_decreases_memory() -> None:
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=10.0, memory_used_bytes=0)
    result = compute_allocation(workload, _current(memory_mb=1024), _bounds())
    assert result.memory_mb == 1024 - 64


def test_moderate_workload_does_not_change_vcpu_count() -> None:
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=50.0,
                          memory_used_bytes=512 * 1024 * 1024)
    result = compute_allocation(workload, _current(vcpu_count=2, memory_mb=1024), _bounds())
    assert result.vcpu_count == 2


def test_moderate_workload_does_not_change_memory() -> None:
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=50.0,
                          memory_used_bytes=512 * 1024 * 1024)
    result = compute_allocation(workload, _current(vcpu_count=2, memory_mb=1024), _bounds())
    assert result.memory_mb == 1024


def test_compute_allocation_respects_max_vcpus_bound() -> None:
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=95.0, memory_used_bytes=0)
    result = compute_allocation(workload, _current(vcpu_count=8), _bounds(max_vcpus=8))
    assert result.vcpu_count == 8


def test_compute_allocation_respects_min_vcpus_bound() -> None:
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=5.0, memory_used_bytes=0)
    result = compute_allocation(workload, _current(vcpu_count=1), _bounds(min_vcpus=1))
    assert result.vcpu_count == 1


def test_compute_allocation_respects_max_memory_bound() -> None:
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=95.0,
                          memory_used_bytes=3500 * 1024 * 1024)
    result = compute_allocation(workload, _current(memory_mb=4096),
                                 _bounds(max_memory_mb=4096))
    assert result.memory_mb == 4096


def test_compute_allocation_respects_min_memory_bound() -> None:
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=5.0, memory_used_bytes=0)
    result = compute_allocation(workload, _current(memory_mb=256),
                                 _bounds(min_memory_mb=256))
    assert result.memory_mb == 256


# ── is_within_single_step unit tests ─────────────────────────────────────────


def test_single_vcpu_increase_is_within_step() -> None:
    before = ResourceAllocation(vcpu_count=2, memory_mb=1024)
    after = ResourceAllocation(vcpu_count=3, memory_mb=1024)
    assert is_within_single_step(before, after) is True


def test_single_memory_increase_is_within_step() -> None:
    before = ResourceAllocation(vcpu_count=2, memory_mb=1024)
    after = ResourceAllocation(vcpu_count=2, memory_mb=1088)
    assert is_within_single_step(before, after) is True


def test_no_change_is_within_step() -> None:
    alloc = ResourceAllocation(vcpu_count=2, memory_mb=1024)
    assert is_within_single_step(alloc, alloc) is True


def test_two_vcpu_jump_exceeds_single_step() -> None:
    before = ResourceAllocation(vcpu_count=2, memory_mb=1024)
    after = ResourceAllocation(vcpu_count=4, memory_mb=1024)
    assert is_within_single_step(before, after) is False


def test_memory_jump_larger_than_step_exceeds_single_step() -> None:
    before = ResourceAllocation(vcpu_count=2, memory_mb=1024)
    after = ResourceAllocation(vcpu_count=2, memory_mb=1200)
    assert is_within_single_step(before, after) is False


def test_compute_allocation_result_is_always_within_single_step() -> None:
    current = _current(vcpu_count=4, memory_mb=2048)
    for cpu in (5.0, 50.0, 95.0):
        workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=cpu,
                               memory_used_bytes=1024 * 1024 * 1024)
        result = compute_allocation(workload, current, _bounds())
        assert is_within_single_step(current, result)
