"""
E2E tests simulating the dynamic resource allocation journey under variable VM loads.
Verifies that allocation converges toward optimal resource use across heavy and
light workload scenarios, and that changes remain within safe step bounds.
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


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


_BOUNDS = AllocationBounds(min_vcpus=1, max_vcpus=8, min_memory_mb=256, max_memory_mb=4096)


def _heavy_workload(vm_id: str = "vm-1") -> VmWorkload:
    return VmWorkload(vm_id=vm_id, cpu_usage_percent=92.0,
                      memory_used_bytes=900 * 1024 * 1024)


def _light_workload(vm_id: str = "vm-1") -> VmWorkload:
    return VmWorkload(vm_id=vm_id, cpu_usage_percent=5.0,
                      memory_used_bytes=20 * 1024 * 1024)


def _run_allocation_cycles(
    initial: ResourceAllocation,
    workload: VmWorkload,
    cycles: int,
) -> ResourceAllocation:
    current = initial
    for _ in range(cycles):
        current = compute_allocation(workload, current, _BOUNDS)
    return current


# ── Module file presence ──────────────────────────────────────────────────────


def test_python_resource_monitor_module_exists() -> None:
    assert (PROJECT_ROOT / "src" / "python" / "ephemeral_os" / "resource_monitor.py").is_file()


def test_python_resource_allocator_module_exists() -> None:
    assert (PROJECT_ROOT / "src" / "python" / "ephemeral_os" / "resource_allocator.py").is_file()


def test_c_resource_monitor_header_exists() -> None:
    assert (SRC_C_HYPERVISOR / "resource_monitor.h").is_file()


def test_c_resource_allocator_header_exists() -> None:
    assert (SRC_C_HYPERVISOR / "resource_allocator.h").is_file()


# ── Heavy load scenario ───────────────────────────────────────────────────────


def test_heavy_load_drives_vcpu_count_upward_over_cycles() -> None:
    initial = ResourceAllocation(vcpu_count=2, memory_mb=1024)
    final = _run_allocation_cycles(initial, _heavy_workload(), cycles=4)
    assert final.vcpu_count > initial.vcpu_count


def test_heavy_load_drives_memory_upward_over_cycles() -> None:
    initial = ResourceAllocation(vcpu_count=2, memory_mb=1024)
    final = _run_allocation_cycles(initial, _heavy_workload(), cycles=4)
    assert final.memory_mb > initial.memory_mb


def test_heavy_load_vcpu_saturates_at_max_bound() -> None:
    initial = ResourceAllocation(vcpu_count=8, memory_mb=1024)
    final = _run_allocation_cycles(initial, _heavy_workload(), cycles=5)
    assert final.vcpu_count == _BOUNDS.max_vcpus


def test_heavy_load_memory_saturates_at_max_bound() -> None:
    initial = ResourceAllocation(vcpu_count=2, memory_mb=4096)
    final = _run_allocation_cycles(initial, _heavy_workload(), cycles=5)
    assert final.memory_mb == _BOUNDS.max_memory_mb


# ── Light load scenario ───────────────────────────────────────────────────────


def test_light_load_drives_vcpu_count_downward_over_cycles() -> None:
    initial = ResourceAllocation(vcpu_count=8, memory_mb=4096)
    final = _run_allocation_cycles(initial, _light_workload(), cycles=4)
    assert final.vcpu_count < initial.vcpu_count


def test_light_load_drives_memory_downward_over_cycles() -> None:
    initial = ResourceAllocation(vcpu_count=8, memory_mb=4096)
    final = _run_allocation_cycles(initial, _light_workload(), cycles=4)
    assert final.memory_mb < initial.memory_mb


def test_light_load_vcpu_saturates_at_min_bound() -> None:
    initial = ResourceAllocation(vcpu_count=1, memory_mb=4096)
    final = _run_allocation_cycles(initial, _light_workload(), cycles=5)
    assert final.vcpu_count == _BOUNDS.min_vcpus


def test_light_load_memory_saturates_at_min_bound() -> None:
    initial = ResourceAllocation(vcpu_count=8, memory_mb=256)
    final = _run_allocation_cycles(initial, _light_workload(), cycles=5)
    assert final.memory_mb == _BOUNDS.min_memory_mb


# ── Step-size latency guarantee ───────────────────────────────────────────────


def test_every_step_under_heavy_load_is_within_single_step() -> None:
    current = ResourceAllocation(vcpu_count=2, memory_mb=1024)
    workload = _heavy_workload()
    for _ in range(6):
        result = compute_allocation(workload, current, _BOUNDS)
        assert is_within_single_step(current, result)
        current = result


def test_every_step_under_light_load_is_within_single_step() -> None:
    current = ResourceAllocation(vcpu_count=8, memory_mb=4096)
    workload = _light_workload()
    for _ in range(6):
        result = compute_allocation(workload, current, _BOUNDS)
        assert is_within_single_step(current, result)
        current = result


# ── Oscillating workload stabilisation ───────────────────────────────────────


def test_oscillating_workload_does_not_thrash_beyond_bounds() -> None:
    current = ResourceAllocation(vcpu_count=4, memory_mb=2048)
    for cycle in range(10):
        workload = _heavy_workload() if cycle % 2 == 0 else _light_workload()
        result = compute_allocation(workload, current, _BOUNDS)
        assert _BOUNDS.min_vcpus <= result.vcpu_count <= _BOUNDS.max_vcpus
        assert _BOUNDS.min_memory_mb <= result.memory_mb <= _BOUNDS.max_memory_mb
        current = result


def test_moderate_steady_state_workload_stabilises_allocation() -> None:
    current = ResourceAllocation(vcpu_count=4, memory_mb=2048)
    workload = VmWorkload(vm_id="vm-1", cpu_usage_percent=50.0,
                          memory_used_bytes=1024 * 1024 * 1024)
    for _ in range(5):
        result = compute_allocation(workload, current, _BOUNDS)
        assert result == current


def test_workload_classification_drives_consistent_scaling_direction() -> None:
    limit_bytes = 1024 * 1024 * 1024
    heavy = _heavy_workload()
    light = _light_workload()
    assert classify_workload(heavy, limit_bytes) == WorkloadLevel.HEAVY
    assert classify_workload(light, limit_bytes) == WorkloadLevel.LIGHT

    bounds = AllocationBounds(min_vcpus=1, max_vcpus=8, min_memory_mb=256, max_memory_mb=4096)
    mid = ResourceAllocation(vcpu_count=4, memory_mb=2048)

    heavy_result = compute_allocation(heavy, mid, bounds)
    light_result = compute_allocation(light, mid, bounds)

    assert heavy_result.vcpu_count > mid.vcpu_count
    assert light_result.vcpu_count < mid.vcpu_count
