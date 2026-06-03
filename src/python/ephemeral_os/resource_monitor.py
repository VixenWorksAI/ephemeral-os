"""Monitors virtual machine workload statistics for resource allocation decisions."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


@dataclass(frozen=True)
class VmWorkload:
    vm_id: str
    cpu_usage_percent: float
    memory_used_bytes: int


class WorkloadLevel(Enum):
    LIGHT = "light"
    MODERATE = "moderate"
    HEAVY = "heavy"


_CPU_HEAVY_THRESHOLD = 80.0
_CPU_LIGHT_THRESHOLD = 30.0
_MEMORY_HEAVY_THRESHOLD = 80.0
_MEMORY_LIGHT_THRESHOLD = 30.0


def _cpu_workload_level(cpu_usage_percent: float) -> WorkloadLevel:
    if cpu_usage_percent >= _CPU_HEAVY_THRESHOLD:
        return WorkloadLevel.HEAVY
    if cpu_usage_percent <= _CPU_LIGHT_THRESHOLD:
        return WorkloadLevel.LIGHT
    return WorkloadLevel.MODERATE


def _memory_workload_level(memory_used_bytes: int, memory_limit_bytes: int) -> WorkloadLevel:
    if memory_limit_bytes == 0:
        return WorkloadLevel.LIGHT
    usage_percent = (memory_used_bytes / memory_limit_bytes) * 100.0
    if usage_percent >= _MEMORY_HEAVY_THRESHOLD:
        return WorkloadLevel.HEAVY
    if usage_percent <= _MEMORY_LIGHT_THRESHOLD:
        return WorkloadLevel.LIGHT
    return WorkloadLevel.MODERATE


def _dominant_level(cpu_level: WorkloadLevel, memory_level: WorkloadLevel) -> WorkloadLevel:
    if WorkloadLevel.HEAVY in (cpu_level, memory_level):
        return WorkloadLevel.HEAVY
    if cpu_level == WorkloadLevel.LIGHT and memory_level == WorkloadLevel.LIGHT:
        return WorkloadLevel.LIGHT
    return WorkloadLevel.MODERATE


def classify_workload(workload: VmWorkload, memory_limit_bytes: int) -> WorkloadLevel:
    cpu_level = _cpu_workload_level(workload.cpu_usage_percent)
    memory_level = _memory_workload_level(workload.memory_used_bytes, memory_limit_bytes)
    return _dominant_level(cpu_level, memory_level)
