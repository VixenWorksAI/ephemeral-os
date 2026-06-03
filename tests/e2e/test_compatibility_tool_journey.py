"""
E2E tests simulating user journeys through the system compatibility verification tool.
Validates that users receive accurate diagnostics and actionable optimization suggestions
for varying hardware configurations.
"""

from __future__ import annotations

from unittest.mock import patch

from ephemeral_os.compatibility_checker import CheckStatus, run_all_checks
from ephemeral_os.compatibility_report import build_report, format_report
from ephemeral_os.system_info import CpuInfo, MemoryInfo, SystemInfo

_2GB = 2048 * 1024 * 1024
_4GB = 4096 * 1024 * 1024
_1GB = 1024 * 1024 * 1024


def _make_system_info(
    model_name: str,
    architecture: str,
    total_bytes: int,
    available_bytes: int,
    boot_mode: str,
) -> SystemInfo:
    return SystemInfo(
        cpu=CpuInfo(model_name=model_name, core_count=4, architecture=architecture),
        memory=MemoryInfo(total_bytes=total_bytes, available_bytes=available_bytes),
        boot_mode=boot_mode,
    )


def _run_full_tool(system_info: SystemInfo) -> str:
    results = run_all_checks(system_info)
    report = build_report(results)
    return format_report(report)


# ── Ideal hardware: Intel x86_64 with ample RAM on UEFI ──────────────────────


def test_ideal_intel_uefi_system_reports_ready() -> None:
    info = _make_system_info(
        model_name="Intel(R) Core(TM) i9-12900K CPU @ 3.20GHz",
        architecture="x86_64",
        total_bytes=32 * 1024 ** 3,
        available_bytes=_4GB,
        boot_mode="uefi",
    )
    output = _run_full_tool(info)
    assert "READY" in output


def test_ideal_intel_uefi_system_all_checks_pass() -> None:
    info = _make_system_info(
        model_name="Intel(R) Core(TM) i9-12900K CPU @ 3.20GHz",
        architecture="x86_64",
        total_bytes=32 * 1024 ** 3,
        available_bytes=_4GB,
        boot_mode="uefi",
    )
    results = run_all_checks(info)
    assert all(r.status == CheckStatus.PASS for r in results)


# ── Ideal hardware: AMD x86_64 with ample RAM on BIOS ─────────────────────────


def test_ideal_amd_bios_system_reports_ready() -> None:
    info = _make_system_info(
        model_name="AMD Ryzen 9 5950X 16-Core Processor",
        architecture="x86_64",
        total_bytes=64 * 1024 ** 3,
        available_bytes=_4GB,
        boot_mode="bios",
    )
    output = _run_full_tool(info)
    assert "READY" in output


def test_ideal_amd_bios_system_all_checks_pass() -> None:
    info = _make_system_info(
        model_name="AMD Ryzen 9 5950X 16-Core Processor",
        architecture="x86_64",
        total_bytes=64 * 1024 ** 3,
        available_bytes=_4GB,
        boot_mode="bios",
    )
    results = run_all_checks(info)
    assert all(r.status == CheckStatus.PASS for r in results)


# ── Marginal hardware: sufficient total RAM, low available ────────────────────


def test_marginal_ram_system_reports_ready_with_warnings() -> None:
    info = _make_system_info(
        model_name="Intel(R) Xeon(R) CPU E5-2670",
        architecture="x86_64",
        total_bytes=_4GB,
        available_bytes=_2GB,
        boot_mode="uefi",
    )
    output = _run_full_tool(info)
    assert "READY" in output


def test_marginal_ram_system_available_ram_check_is_warn() -> None:
    info = _make_system_info(
        model_name="Intel(R) Xeon(R) CPU E5-2670",
        architecture="x86_64",
        total_bytes=_4GB,
        available_bytes=_2GB,
        boot_mode="uefi",
    )
    results = run_all_checks(info)
    available_ram_check = next(r for r in results if r.name == "Available RAM")
    assert available_ram_check.status == CheckStatus.WARN


def test_marginal_ram_system_includes_optimization_suggestion() -> None:
    info = _make_system_info(
        model_name="Intel(R) Xeon(R) CPU E5-2670",
        architecture="x86_64",
        total_bytes=_4GB,
        available_bytes=_2GB,
        boot_mode="uefi",
    )
    output = _run_full_tool(info)
    assert "→" in output


# ── Incompatible hardware: insufficient total RAM ─────────────────────────────


def test_insufficient_ram_system_reports_not_compatible() -> None:
    info = _make_system_info(
        model_name="Intel(R) Core(TM) i5-2400 CPU @ 3.10GHz",
        architecture="x86_64",
        total_bytes=_1GB,
        available_bytes=_1GB // 2,
        boot_mode="bios",
    )
    output = _run_full_tool(info)
    assert "NOT COMPATIBLE" in output


def test_insufficient_ram_system_total_ram_check_fails() -> None:
    info = _make_system_info(
        model_name="Intel(R) Core(TM) i5-2400 CPU @ 3.10GHz",
        architecture="x86_64",
        total_bytes=_1GB,
        available_bytes=_1GB // 2,
        boot_mode="bios",
    )
    results = run_all_checks(info)
    total_ram_check = next(r for r in results if r.name == "Total RAM")
    assert total_ram_check.status == CheckStatus.FAIL


def test_insufficient_ram_system_provides_actionable_suggestion() -> None:
    info = _make_system_info(
        model_name="Intel(R) Core(TM) i5-2400 CPU @ 3.10GHz",
        architecture="x86_64",
        total_bytes=_1GB,
        available_bytes=_1GB // 2,
        boot_mode="bios",
    )
    results = run_all_checks(info)
    total_ram_check = next(r for r in results if r.name == "Total RAM")
    assert total_ram_check.suggestion is not None
    assert "2048" in total_ram_check.suggestion or "RAM" in total_ram_check.suggestion


# ── Incompatible hardware: unsupported architecture ───────────────────────────


def test_arm_architecture_system_reports_not_compatible() -> None:
    info = _make_system_info(
        model_name="ARM Cortex-A72",
        architecture="aarch64",
        total_bytes=_4GB,
        available_bytes=_4GB,
        boot_mode="uefi",
    )
    output = _run_full_tool(info)
    assert "NOT COMPATIBLE" in output


def test_arm_architecture_cpu_check_fails() -> None:
    info = _make_system_info(
        model_name="ARM Cortex-A72",
        architecture="aarch64",
        total_bytes=_4GB,
        available_bytes=_4GB,
        boot_mode="uefi",
    )
    results = run_all_checks(info)
    arch_check = next(r for r in results if r.name == "CPU Architecture")
    assert arch_check.status == CheckStatus.FAIL


# ── Unknown CPU family: warning but still potentially usable ─────────────────


def test_unknown_cpu_family_system_warns_with_suggestion() -> None:
    info = _make_system_info(
        model_name="VIA Nano U3500",
        architecture="x86_64",
        total_bytes=_4GB,
        available_bytes=_4GB,
        boot_mode="bios",
    )
    results = run_all_checks(info)
    cpu_family_check = next(r for r in results if r.name == "CPU Family")
    assert cpu_family_check.status == CheckStatus.WARN
    assert cpu_family_check.suggestion is not None


# ── run_compatibility_tool integration ───────────────────────────────────────


def test_run_compatibility_tool_executes_and_prints_report(capsys) -> None:
    from hypervisor.compatibilityTool.compatibility_tool import run_compatibility_tool

    mock_cpu = CpuInfo(model_name="Intel Core i7", core_count=4, architecture="x86_64")
    mock_mem = MemoryInfo(total_bytes=_4GB, available_bytes=_4GB)
    mock_info = SystemInfo(cpu=mock_cpu, memory=mock_mem, boot_mode="uefi")
    with patch("hypervisor.compatibilityTool.compatibility_tool.collect_system_info",
               return_value=mock_info):
        run_compatibility_tool()
    captured = capsys.readouterr()
    assert "System Compatibility Report" in captured.out


def test_run_compatibility_tool_output_contains_overall_status(capsys) -> None:
    from hypervisor.compatibilityTool.compatibility_tool import run_compatibility_tool

    mock_cpu = CpuInfo(model_name="Intel Core i7", core_count=4, architecture="x86_64")
    mock_mem = MemoryInfo(total_bytes=_4GB, available_bytes=_4GB)
    mock_info = SystemInfo(cpu=mock_cpu, memory=mock_mem, boot_mode="uefi")
    with patch("hypervisor.compatibilityTool.compatibility_tool.collect_system_info",
               return_value=mock_info):
        run_compatibility_tool()
    captured = capsys.readouterr()
    assert "Overall:" in captured.out
