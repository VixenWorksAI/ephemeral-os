"""Compatibility checks for in-RAM hypervisor execution requirements."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from ephemeral_os.system_info import CpuInfo, MemoryInfo, SystemInfo

_MIN_TOTAL_RAM_BYTES = 2048 * 1024 * 1024
_RECOMMENDED_AVAILABLE_RAM_BYTES = 4096 * 1024 * 1024
_SUPPORTED_ARCHITECTURES = frozenset({"x86_64"})
_SUPPORTED_CPU_FAMILIES = frozenset({"amd", "intel"})
_SUPPORTED_BOOT_MODES = frozenset({"uefi", "bios"})


class CheckStatus(str, Enum):
    PASS = "pass"
    WARN = "warn"
    FAIL = "fail"


@dataclass(frozen=True)
class CheckResult:
    name: str
    status: CheckStatus
    message: str
    suggestion: str | None = None


def check_total_ram(memory: MemoryInfo) -> CheckResult:
    total_mb = memory.total_bytes // (1024 * 1024)
    if memory.total_bytes >= _MIN_TOTAL_RAM_BYTES:
        return CheckResult(
            name="Total RAM",
            status=CheckStatus.PASS,
            message=f"Total RAM {total_mb} MB meets the 2048 MB minimum",
        )
    return CheckResult(
        name="Total RAM",
        status=CheckStatus.FAIL,
        message=f"Total RAM {total_mb} MB is below the 2048 MB minimum",
        suggestion="Install additional RAM to reach the 2048 MB minimum required for in-RAM execution.",
    )


def check_available_ram(memory: MemoryInfo) -> CheckResult:
    available_mb = memory.available_bytes // (1024 * 1024)
    if memory.available_bytes >= _RECOMMENDED_AVAILABLE_RAM_BYTES:
        return CheckResult(
            name="Available RAM",
            status=CheckStatus.PASS,
            message=f"Available RAM {available_mb} MB exceeds the 4096 MB recommendation",
        )
    if memory.available_bytes >= _MIN_TOTAL_RAM_BYTES:
        return CheckResult(
            name="Available RAM",
            status=CheckStatus.WARN,
            message=f"Available RAM {available_mb} MB is below the recommended 4096 MB",
            suggestion="Close background applications to free memory and improve VM execution performance.",
        )
    return CheckResult(
        name="Available RAM",
        status=CheckStatus.FAIL,
        message=f"Available RAM {available_mb} MB is below the 2048 MB minimum",
        suggestion="Free at least 2048 MB by closing running applications before launching the VM.",
    )


def check_cpu_architecture(cpu: CpuInfo) -> CheckResult:
    if cpu.architecture in _SUPPORTED_ARCHITECTURES:
        return CheckResult(
            name="CPU Architecture",
            status=CheckStatus.PASS,
            message=f"Architecture {cpu.architecture} is supported",
        )
    return CheckResult(
        name="CPU Architecture",
        status=CheckStatus.FAIL,
        message=f"Architecture {cpu.architecture} is not supported (requires x86_64)",
        suggestion="In-RAM hypervisor execution requires an x86_64 CPU.",
    )


def check_cpu_family(cpu: CpuInfo) -> CheckResult:
    model_lower = cpu.model_name.lower()
    detected_family = next((f for f in _SUPPORTED_CPU_FAMILIES if f in model_lower), None)
    if detected_family:
        return CheckResult(
            name="CPU Family",
            status=CheckStatus.PASS,
            message=f"CPU {cpu.model_name!r} is a supported {detected_family.upper()} processor",
        )
    return CheckResult(
        name="CPU Family",
        status=CheckStatus.WARN,
        message=f"CPU {cpu.model_name!r} is not a recognized AMD or Intel processor",
        suggestion="Verify your CPU is x86_64 compatible. AMD and Intel processors are fully validated.",
    )


def check_boot_mode(boot_mode: str) -> CheckResult:
    if boot_mode in _SUPPORTED_BOOT_MODES:
        return CheckResult(
            name="Boot Mode",
            status=CheckStatus.PASS,
            message=f"Boot mode {boot_mode.upper()} is supported",
        )
    return CheckResult(
        name="Boot Mode",
        status=CheckStatus.WARN,
        message=f"Boot mode {boot_mode!r} is unrecognized",
        suggestion="Configure the system firmware to boot in UEFI or legacy BIOS mode.",
    )


def run_all_checks(system_info: SystemInfo) -> list[CheckResult]:
    return [
        check_total_ram(system_info.memory),
        check_available_ram(system_info.memory),
        check_cpu_architecture(system_info.cpu),
        check_cpu_family(system_info.cpu),
        check_boot_mode(system_info.boot_mode),
    ]
