"""Unit tests for compatibility checks targeting various hardware specifications."""

from __future__ import annotations

from ephemeral_os.compatibility_checker import (
    CheckResult,
    CheckStatus,
    check_available_ram,
    check_boot_mode,
    check_cpu_architecture,
    check_cpu_family,
    check_total_ram,
    run_all_checks,
)
from ephemeral_os.system_info import CpuInfo, MemoryInfo, SystemInfo

_2GB = 2048 * 1024 * 1024
_4GB = 4096 * 1024 * 1024
_1GB = 1024 * 1024 * 1024


def _make_memory(total_bytes: int, available_bytes: int) -> MemoryInfo:
    return MemoryInfo(total_bytes=total_bytes, available_bytes=available_bytes)


def _make_cpu(model_name: str = "Intel Core i7", architecture: str = "x86_64") -> CpuInfo:
    return CpuInfo(model_name=model_name, core_count=4, architecture=architecture)


def _make_system_info(
    cpu: CpuInfo | None = None,
    memory: MemoryInfo | None = None,
    boot_mode: str = "uefi",
) -> SystemInfo:
    return SystemInfo(
        cpu=cpu or _make_cpu(),
        memory=memory or _make_memory(_4GB, _4GB),
        boot_mode=boot_mode,
    )


# ── CheckResult dataclass ─────────────────────────────────────────────────────


def test_check_result_is_frozen() -> None:
    result = CheckResult(name="test", status=CheckStatus.PASS, message="ok")
    try:
        result.name = "other"  # type: ignore[misc]
        assert False, "Expected FrozenInstanceError"
    except Exception:
        pass


def test_check_result_suggestion_defaults_to_none() -> None:
    result = CheckResult(name="test", status=CheckStatus.PASS, message="ok")
    assert result.suggestion is None


# ── Total RAM checks ──────────────────────────────────────────────────────────


def test_check_total_ram_passes_for_exactly_minimum() -> None:
    mem = _make_memory(total_bytes=_2GB, available_bytes=_2GB)
    result = check_total_ram(mem)
    assert result.status == CheckStatus.PASS


def test_check_total_ram_passes_for_ample_ram() -> None:
    mem = _make_memory(total_bytes=16 * 1024 ** 3, available_bytes=_4GB)
    result = check_total_ram(mem)
    assert result.status == CheckStatus.PASS


def test_check_total_ram_fails_for_below_minimum() -> None:
    mem = _make_memory(total_bytes=_1GB, available_bytes=_1GB)
    result = check_total_ram(mem)
    assert result.status == CheckStatus.FAIL


def test_check_total_ram_fail_includes_suggestion() -> None:
    mem = _make_memory(total_bytes=_1GB, available_bytes=_1GB)
    result = check_total_ram(mem)
    assert result.suggestion is not None
    assert len(result.suggestion) > 0


def test_check_total_ram_pass_has_no_suggestion() -> None:
    mem = _make_memory(total_bytes=_4GB, available_bytes=_4GB)
    result = check_total_ram(mem)
    assert result.suggestion is None


def test_check_total_ram_message_contains_mb_value() -> None:
    mem = _make_memory(total_bytes=_2GB, available_bytes=_2GB)
    result = check_total_ram(mem)
    assert "2048" in result.message


# ── Available RAM checks ──────────────────────────────────────────────────────


def test_check_available_ram_passes_above_recommendation() -> None:
    mem = _make_memory(total_bytes=16 * 1024 ** 3, available_bytes=_4GB)
    result = check_available_ram(mem)
    assert result.status == CheckStatus.PASS


def test_check_available_ram_warns_between_min_and_recommendation() -> None:
    mem = _make_memory(total_bytes=_4GB, available_bytes=_2GB)
    result = check_available_ram(mem)
    assert result.status == CheckStatus.WARN


def test_check_available_ram_fails_below_minimum() -> None:
    mem = _make_memory(total_bytes=_4GB, available_bytes=_1GB)
    result = check_available_ram(mem)
    assert result.status == CheckStatus.FAIL


def test_check_available_ram_warn_includes_suggestion() -> None:
    mem = _make_memory(total_bytes=_4GB, available_bytes=_2GB)
    result = check_available_ram(mem)
    assert result.suggestion is not None


def test_check_available_ram_fail_includes_suggestion() -> None:
    mem = _make_memory(total_bytes=_4GB, available_bytes=_1GB)
    result = check_available_ram(mem)
    assert result.suggestion is not None


# ── CPU architecture checks ───────────────────────────────────────────────────


def test_check_cpu_architecture_passes_for_x86_64() -> None:
    cpu = _make_cpu(architecture="x86_64")
    result = check_cpu_architecture(cpu)
    assert result.status == CheckStatus.PASS


def test_check_cpu_architecture_fails_for_aarch64() -> None:
    cpu = _make_cpu(architecture="aarch64")
    result = check_cpu_architecture(cpu)
    assert result.status == CheckStatus.FAIL


def test_check_cpu_architecture_fails_for_armv7l() -> None:
    cpu = _make_cpu(architecture="armv7l")
    result = check_cpu_architecture(cpu)
    assert result.status == CheckStatus.FAIL


def test_check_cpu_architecture_fail_includes_suggestion() -> None:
    cpu = _make_cpu(architecture="aarch64")
    result = check_cpu_architecture(cpu)
    assert result.suggestion is not None


def test_check_cpu_architecture_pass_has_no_suggestion() -> None:
    cpu = _make_cpu(architecture="x86_64")
    result = check_cpu_architecture(cpu)
    assert result.suggestion is None


# ── CPU family checks ─────────────────────────────────────────────────────────


def test_check_cpu_family_passes_for_intel_processor() -> None:
    cpu = _make_cpu(model_name="Intel(R) Core(TM) i7-9750H CPU @ 2.60GHz")
    result = check_cpu_family(cpu)
    assert result.status == CheckStatus.PASS


def test_check_cpu_family_passes_for_amd_processor() -> None:
    cpu = _make_cpu(model_name="AMD Ryzen 9 5900X 12-Core Processor")
    result = check_cpu_family(cpu)
    assert result.status == CheckStatus.PASS


def test_check_cpu_family_warns_for_unknown_processor() -> None:
    cpu = _make_cpu(model_name="AppleSilicon M2")
    result = check_cpu_family(cpu)
    assert result.status == CheckStatus.WARN


def test_check_cpu_family_warn_includes_suggestion() -> None:
    cpu = _make_cpu(model_name="Unknown Processor")
    result = check_cpu_family(cpu)
    assert result.suggestion is not None


def test_check_cpu_family_passes_for_case_insensitive_match() -> None:
    cpu = _make_cpu(model_name="INTEL XEON E5-2670")
    result = check_cpu_family(cpu)
    assert result.status == CheckStatus.PASS


# ── Boot mode checks ──────────────────────────────────────────────────────────


def test_check_boot_mode_passes_for_uefi() -> None:
    result = check_boot_mode("uefi")
    assert result.status == CheckStatus.PASS


def test_check_boot_mode_passes_for_bios() -> None:
    result = check_boot_mode("bios")
    assert result.status == CheckStatus.PASS


def test_check_boot_mode_warns_for_unknown_mode() -> None:
    result = check_boot_mode("secure_boot")
    assert result.status == CheckStatus.WARN


def test_check_boot_mode_warn_includes_suggestion() -> None:
    result = check_boot_mode("unknown")
    assert result.suggestion is not None


def test_check_boot_mode_pass_has_no_suggestion() -> None:
    result = check_boot_mode("uefi")
    assert result.suggestion is None


# ── run_all_checks ────────────────────────────────────────────────────────────


def test_run_all_checks_returns_list_of_check_results() -> None:
    system_info = _make_system_info()
    results = run_all_checks(system_info)
    assert all(isinstance(r, CheckResult) for r in results)


def test_run_all_checks_returns_five_results() -> None:
    system_info = _make_system_info()
    results = run_all_checks(system_info)
    assert len(results) == 5


def test_run_all_checks_all_pass_for_ideal_hardware() -> None:
    cpu = _make_cpu(model_name="Intel(R) Core(TM) i9", architecture="x86_64")
    mem = _make_memory(total_bytes=16 * 1024 ** 3, available_bytes=_4GB)
    system_info = _make_system_info(cpu=cpu, memory=mem, boot_mode="uefi")
    results = run_all_checks(system_info)
    assert all(r.status == CheckStatus.PASS for r in results)


def test_run_all_checks_total_ram_check_is_included() -> None:
    system_info = _make_system_info()
    results = run_all_checks(system_info)
    names = [r.name for r in results]
    assert "Total RAM" in names


def test_run_all_checks_available_ram_check_is_included() -> None:
    system_info = _make_system_info()
    results = run_all_checks(system_info)
    names = [r.name for r in results]
    assert "Available RAM" in names


def test_run_all_checks_cpu_architecture_check_is_included() -> None:
    system_info = _make_system_info()
    results = run_all_checks(system_info)
    names = [r.name for r in results]
    assert "CPU Architecture" in names


def test_run_all_checks_cpu_family_check_is_included() -> None:
    system_info = _make_system_info()
    results = run_all_checks(system_info)
    names = [r.name for r in results]
    assert "CPU Family" in names


def test_run_all_checks_boot_mode_check_is_included() -> None:
    system_info = _make_system_info()
    results = run_all_checks(system_info)
    names = [r.name for r in results]
    assert "Boot Mode" in names
