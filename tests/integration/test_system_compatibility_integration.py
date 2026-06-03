"""
Integration tests for the system compatibility tool against real system info APIs.
Verifies that all modules compose correctly and produce coherent output when
using actual hardware data from the running system.
"""

from __future__ import annotations

from pathlib import Path

from ephemeral_os.compatibility_checker import CheckResult, CheckStatus, run_all_checks
from ephemeral_os.compatibility_report import CompatibilityReport, build_report, format_report
from ephemeral_os.system_info import (
    CpuInfo,
    MemoryInfo,
    SystemInfo,
    collect_cpu_info,
    collect_memory_info,
    collect_system_info,
    detect_boot_mode,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_PYTHON = PROJECT_ROOT / "src" / "python" / "ephemeral_os"
HYPERVISOR_TOOL = PROJECT_ROOT / "hypervisor" / "compatibilityTool"


# ── Module presence ───────────────────────────────────────────────────────────


def test_system_info_module_exists() -> None:
    assert (SRC_PYTHON / "system_info.py").is_file()


def test_compatibility_checker_module_exists() -> None:
    assert (SRC_PYTHON / "compatibility_checker.py").is_file()


def test_compatibility_report_module_exists() -> None:
    assert (SRC_PYTHON / "compatibility_report.py").is_file()


def test_compatibility_tool_entry_point_exists() -> None:
    assert (HYPERVISOR_TOOL / "compatibility_tool.py").is_file()


# ── Real system info collection ───────────────────────────────────────────────


def test_collect_cpu_info_returns_valid_cpu_info() -> None:
    result = collect_cpu_info()
    assert isinstance(result, CpuInfo)
    assert isinstance(result.model_name, str)
    assert result.core_count >= 1
    assert isinstance(result.architecture, str)


def test_collect_memory_info_returns_valid_memory_info() -> None:
    result = collect_memory_info()
    assert isinstance(result, MemoryInfo)
    assert result.total_bytes > 0
    assert result.available_bytes >= 0


def test_collect_memory_info_available_does_not_exceed_total() -> None:
    result = collect_memory_info()
    assert result.available_bytes <= result.total_bytes


def test_detect_boot_mode_returns_known_value() -> None:
    mode = detect_boot_mode()
    assert mode in {"uefi", "bios"}


def test_collect_system_info_returns_coherent_system_info() -> None:
    result = collect_system_info()
    assert isinstance(result, SystemInfo)
    assert isinstance(result.cpu, CpuInfo)
    assert isinstance(result.memory, MemoryInfo)
    assert result.boot_mode in {"uefi", "bios"}


# ── Checks on real system data ────────────────────────────────────────────────


def test_run_all_checks_produces_five_results_for_real_system() -> None:
    system_info = collect_system_info()
    results = run_all_checks(system_info)
    assert len(results) == 5


def test_run_all_checks_all_results_have_valid_statuses() -> None:
    system_info = collect_system_info()
    results = run_all_checks(system_info)
    valid_statuses = {CheckStatus.PASS, CheckStatus.WARN, CheckStatus.FAIL}
    assert all(r.status in valid_statuses for r in results)


def test_run_all_checks_all_results_have_non_empty_messages() -> None:
    system_info = collect_system_info()
    results = run_all_checks(system_info)
    assert all(len(r.message) > 0 for r in results)


def test_run_all_checks_suggestions_are_strings_when_present() -> None:
    system_info = collect_system_info()
    results = run_all_checks(system_info)
    for result in results:
        if result.suggestion is not None:
            assert isinstance(result.suggestion, str)
            assert len(result.suggestion) > 0


# ── Report building and formatting ────────────────────────────────────────────


def test_build_report_from_real_checks_returns_compatibility_report() -> None:
    system_info = collect_system_info()
    results = run_all_checks(system_info)
    report = build_report(results)
    assert isinstance(report, CompatibilityReport)


def test_format_report_from_real_system_returns_non_empty_string() -> None:
    system_info = collect_system_info()
    results = run_all_checks(system_info)
    report = build_report(results)
    output = format_report(report)
    assert len(output) > 0


def test_format_report_from_real_system_contains_title() -> None:
    system_info = collect_system_info()
    results = run_all_checks(system_info)
    report = build_report(results)
    output = format_report(report)
    assert "System Compatibility Report" in output


def test_format_report_from_real_system_contains_overall_status() -> None:
    system_info = collect_system_info()
    results = run_all_checks(system_info)
    report = build_report(results)
    output = format_report(report)
    assert "Overall:" in output


# ── Module API completeness ───────────────────────────────────────────────────


def test_system_info_module_defines_collect_system_info() -> None:
    content = (SRC_PYTHON / "system_info.py").read_text(encoding="utf-8")
    assert "def collect_system_info" in content


def test_compatibility_checker_module_defines_run_all_checks() -> None:
    content = (SRC_PYTHON / "compatibility_checker.py").read_text(encoding="utf-8")
    assert "def run_all_checks" in content


def test_compatibility_report_module_defines_build_report() -> None:
    content = (SRC_PYTHON / "compatibility_report.py").read_text(encoding="utf-8")
    assert "def build_report" in content


def test_compatibility_report_module_defines_format_report() -> None:
    content = (SRC_PYTHON / "compatibility_report.py").read_text(encoding="utf-8")
    assert "def format_report" in content


def test_compatibility_tool_defines_run_compatibility_tool() -> None:
    content = (HYPERVISOR_TOOL / "compatibility_tool.py").read_text(encoding="utf-8")
    assert "def run_compatibility_tool" in content
