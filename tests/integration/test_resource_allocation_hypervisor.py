"""
Integration tests verifying the resource allocation module wires correctly
with the hypervisor core — checking both C source file structure and Python
module interactions.
"""

from pathlib import Path

from ephemeral_os.resource_allocator import (
    AllocationBounds,
    ResourceAllocation,
    compute_allocation,
    is_within_single_step,
)
from ephemeral_os.resource_monitor import VmWorkload, WorkloadLevel, classify_workload

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_C_HYPERVISOR = PROJECT_ROOT / "src" / "c" / "hypervisor"

HYPERVISOR_H = SRC_C_HYPERVISOR / "hypervisor.h"
HYPERVISOR_C = SRC_C_HYPERVISOR / "hypervisor.c"
RESOURCE_MONITOR_H = SRC_C_HYPERVISOR / "resource_monitor.h"
RESOURCE_MONITOR_C = SRC_C_HYPERVISOR / "resource_monitor.c"
RESOURCE_ALLOCATOR_H = SRC_C_HYPERVISOR / "resource_allocator.h"
RESOURCE_ALLOCATOR_C = SRC_C_HYPERVISOR / "resource_allocator.c"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


# ── C source file presence ────────────────────────────────────────────────────


def test_resource_monitor_header_exists() -> None:
    assert RESOURCE_MONITOR_H.is_file()


def test_resource_monitor_implementation_exists() -> None:
    assert RESOURCE_MONITOR_C.is_file()


def test_resource_allocator_header_exists() -> None:
    assert RESOURCE_ALLOCATOR_H.is_file()


def test_resource_allocator_implementation_exists() -> None:
    assert RESOURCE_ALLOCATOR_C.is_file()


# ── C resource monitor interface ─────────────────────────────────────────────


def test_resource_monitor_header_defines_vm_stats_struct() -> None:
    assert "VmStats" in read(RESOURCE_MONITOR_H)


def test_resource_monitor_header_declares_sample_vm() -> None:
    assert "resource_monitor_sample_vm" in read(RESOURCE_MONITOR_H)


def test_resource_monitor_header_declares_is_cpu_overloaded() -> None:
    assert "resource_monitor_is_cpu_overloaded" in read(RESOURCE_MONITOR_H)


def test_resource_monitor_header_declares_is_memory_pressure() -> None:
    assert "resource_monitor_is_memory_pressure" in read(RESOURCE_MONITOR_H)


def test_resource_monitor_c_implements_sample_vm() -> None:
    assert "resource_monitor_sample_vm" in read(RESOURCE_MONITOR_C)


def test_resource_monitor_c_implements_is_cpu_overloaded() -> None:
    assert "resource_monitor_is_cpu_overloaded" in read(RESOURCE_MONITOR_C)


def test_resource_monitor_c_implements_is_memory_pressure() -> None:
    assert "resource_monitor_is_memory_pressure" in read(RESOURCE_MONITOR_C)


# ── C resource allocator interface ───────────────────────────────────────────


def test_resource_allocator_header_defines_allocation_policy_struct() -> None:
    assert "AllocationPolicy" in read(RESOURCE_ALLOCATOR_H)


def test_resource_allocator_header_defines_resource_demand_struct() -> None:
    assert "ResourceDemand" in read(RESOURCE_ALLOCATOR_H)


def test_resource_allocator_header_declares_compute_demand() -> None:
    assert "resource_allocator_compute_demand" in read(RESOURCE_ALLOCATOR_H)


def test_resource_allocator_header_declares_apply_to_vm() -> None:
    assert "resource_allocator_apply_to_vm" in read(RESOURCE_ALLOCATOR_H)


def test_resource_allocator_c_implements_compute_demand() -> None:
    assert "resource_allocator_compute_demand" in read(RESOURCE_ALLOCATOR_C)


def test_resource_allocator_c_implements_apply_to_vm() -> None:
    assert "resource_allocator_apply_to_vm" in read(RESOURCE_ALLOCATOR_C)


# ── Hypervisor core wiring ────────────────────────────────────────────────────


def test_hypervisor_h_declares_reallocate_vm_resources() -> None:
    assert "hypervisor_reallocate_vm_resources" in read(HYPERVISOR_H)


def test_hypervisor_c_implements_reallocate_vm_resources() -> None:
    assert "hypervisor_reallocate_vm_resources" in read(HYPERVISOR_C)


def test_hypervisor_c_includes_resource_monitor() -> None:
    assert "resource_monitor.h" in read(HYPERVISOR_C)


def test_hypervisor_c_includes_resource_allocator() -> None:
    assert "resource_allocator.h" in read(HYPERVISOR_C)


def test_hypervisor_c_calls_resource_monitor_sample_vm() -> None:
    assert "resource_monitor_sample_vm" in read(HYPERVISOR_C)


def test_hypervisor_c_calls_resource_allocator_compute_demand() -> None:
    assert "resource_allocator_compute_demand" in read(HYPERVISOR_C)


def test_hypervisor_c_calls_resource_allocator_apply_to_vm() -> None:
    assert "resource_allocator_apply_to_vm" in read(HYPERVISOR_C)


# ── Python module integration ─────────────────────────────────────────────────


def test_classify_workload_interacts_with_compute_allocation_for_heavy_load() -> None:
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=90.0,
                          memory_used_bytes=900 * 1024 * 1024)
    limit_bytes = 1024 * 1024 * 1024
    level = classify_workload(workload, limit_bytes)
    assert level == WorkloadLevel.HEAVY

    bounds = AllocationBounds(min_vcpus=1, max_vcpus=8, min_memory_mb=256, max_memory_mb=4096)
    current = ResourceAllocation(vcpu_count=2, memory_mb=1024)
    result = compute_allocation(workload, current, bounds)

    assert result.vcpu_count > current.vcpu_count
    assert result.memory_mb > current.memory_mb


def test_classify_workload_interacts_with_compute_allocation_for_light_load() -> None:
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=10.0,
                          memory_used_bytes=50 * 1024 * 1024)
    limit_bytes = 1024 * 1024 * 1024
    level = classify_workload(workload, limit_bytes)
    assert level == WorkloadLevel.LIGHT

    bounds = AllocationBounds(min_vcpus=1, max_vcpus=8, min_memory_mb=256, max_memory_mb=4096)
    current = ResourceAllocation(vcpu_count=4, memory_mb=2048)
    result = compute_allocation(workload, current, bounds)

    assert result.vcpu_count < current.vcpu_count
    assert result.memory_mb < current.memory_mb


def test_each_reallocation_step_is_within_latency_bounds() -> None:
    bounds = AllocationBounds(min_vcpus=1, max_vcpus=8, min_memory_mb=256, max_memory_mb=4096)
    current = ResourceAllocation(vcpu_count=4, memory_mb=2048)
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=90.0,
                          memory_used_bytes=900 * 1024 * 1024)

    result = compute_allocation(workload, current, bounds)
    assert is_within_single_step(current, result)
