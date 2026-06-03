"""System hardware information collection for compatibility verification."""

from __future__ import annotations

import platform
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class CpuInfo:
    model_name: str
    core_count: int
    architecture: str


@dataclass(frozen=True)
class MemoryInfo:
    total_bytes: int
    available_bytes: int


@dataclass(frozen=True)
class SystemInfo:
    cpu: CpuInfo
    memory: MemoryInfo
    boot_mode: str


_PROC_CPUINFO = Path("/proc/cpuinfo")
_PROC_MEMINFO = Path("/proc/meminfo")
_EFI_FIRMWARE_DIR = Path("/sys/firmware/efi")


def _read_proc_file(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def _parse_cpu_model(cpuinfo_text: str) -> str:
    match = re.search(r"model name\s*:\s*(.+)", cpuinfo_text)
    return match.group(1).strip() if match else platform.processor() or "Unknown"


def _parse_cpu_core_count(cpuinfo_text: str) -> int:
    cores = re.findall(r"^processor\s*:", cpuinfo_text, re.MULTILINE)
    return len(cores) if cores else 1


def _parse_meminfo_kb(meminfo_text: str, key: str) -> int:
    match = re.search(rf"^{key}\s*:\s*(\d+)\s*kB", meminfo_text, re.MULTILINE)
    return int(match.group(1)) * 1024 if match else 0


def collect_cpu_info() -> CpuInfo:
    cpuinfo = _read_proc_file(_PROC_CPUINFO)
    return CpuInfo(
        model_name=_parse_cpu_model(cpuinfo),
        core_count=_parse_cpu_core_count(cpuinfo),
        architecture=platform.machine(),
    )


def collect_memory_info() -> MemoryInfo:
    meminfo = _read_proc_file(_PROC_MEMINFO)
    return MemoryInfo(
        total_bytes=_parse_meminfo_kb(meminfo, "MemTotal"),
        available_bytes=_parse_meminfo_kb(meminfo, "MemAvailable"),
    )


def detect_boot_mode() -> str:
    return "uefi" if _EFI_FIRMWARE_DIR.is_dir() else "bios"


def collect_system_info() -> SystemInfo:
    return SystemInfo(
        cpu=collect_cpu_info(),
        memory=collect_memory_info(),
        boot_mode=detect_boot_mode(),
    )
