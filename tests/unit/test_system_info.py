"""Unit tests for the system hardware information collection module."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from ephemeral_os.system_info import (
    CpuInfo,
    MemoryInfo,
    SystemInfo,
    _parse_cpu_core_count,
    _parse_cpu_model,
    _parse_meminfo_kb,
    _read_proc_file,
    collect_cpu_info,
    collect_memory_info,
    collect_system_info,
    detect_boot_mode,
)

_SAMPLE_CPUINFO = """\
processor\t: 0
vendor_id\t: GenuineIntel
model name\t: Intel(R) Core(TM) i7-9750H CPU @ 2.60GHz
processor\t: 1
vendor_id\t: GenuineIntel
model name\t: Intel(R) Core(TM) i7-9750H CPU @ 2.60GHz
"""

_SAMPLE_MEMINFO = """\
MemTotal:       16384000 kB
MemFree:         4096000 kB
MemAvailable:    8192000 kB
Buffers:          512000 kB
"""


def test_read_proc_file_returns_empty_string_for_missing_file() -> None:
    result = _read_proc_file(Path("/nonexistent/proc/file"))
    assert result == ""


def test_read_proc_file_returns_content_for_existing_file(tmp_path: Path) -> None:
    f = tmp_path / "testfile"
    f.write_text("hello\n", encoding="utf-8")
    assert _read_proc_file(f) == "hello\n"


def test_parse_cpu_model_extracts_model_name_from_cpuinfo() -> None:
    result = _parse_cpu_model(_SAMPLE_CPUINFO)
    assert result == "Intel(R) Core(TM) i7-9750H CPU @ 2.60GHz"


def test_parse_cpu_model_returns_fallback_for_empty_text() -> None:
    result = _parse_cpu_model("")
    assert isinstance(result, str)


def test_parse_cpu_core_count_counts_processor_entries() -> None:
    assert _parse_cpu_core_count(_SAMPLE_CPUINFO) == 2


def test_parse_cpu_core_count_returns_one_for_empty_text() -> None:
    assert _parse_cpu_core_count("") == 1


def test_parse_meminfo_kb_converts_kb_to_bytes() -> None:
    total = _parse_meminfo_kb(_SAMPLE_MEMINFO, "MemTotal")
    assert total == 16384000 * 1024


def test_parse_meminfo_kb_extracts_available_memory() -> None:
    available = _parse_meminfo_kb(_SAMPLE_MEMINFO, "MemAvailable")
    assert available == 8192000 * 1024


def test_parse_meminfo_kb_returns_zero_for_missing_key() -> None:
    assert _parse_meminfo_kb(_SAMPLE_MEMINFO, "NonExistentKey") == 0


def test_collect_cpu_info_returns_cpu_info_dataclass() -> None:
    with patch("ephemeral_os.system_info._read_proc_file", return_value=_SAMPLE_CPUINFO):
        result = collect_cpu_info()
    assert isinstance(result, CpuInfo)


def test_collect_cpu_info_populates_model_name() -> None:
    with patch("ephemeral_os.system_info._read_proc_file", return_value=_SAMPLE_CPUINFO):
        result = collect_cpu_info()
    assert "Intel" in result.model_name


def test_collect_cpu_info_populates_core_count() -> None:
    with patch("ephemeral_os.system_info._read_proc_file", return_value=_SAMPLE_CPUINFO):
        result = collect_cpu_info()
    assert result.core_count == 2


def test_collect_cpu_info_populates_architecture() -> None:
    with patch("ephemeral_os.system_info._read_proc_file", return_value=_SAMPLE_CPUINFO), \
         patch("ephemeral_os.system_info.platform.machine", return_value="x86_64"):
        result = collect_cpu_info()
    assert result.architecture == "x86_64"


def test_collect_memory_info_returns_memory_info_dataclass() -> None:
    with patch("ephemeral_os.system_info._read_proc_file", return_value=_SAMPLE_MEMINFO):
        result = collect_memory_info()
    assert isinstance(result, MemoryInfo)


def test_collect_memory_info_populates_total_bytes() -> None:
    with patch("ephemeral_os.system_info._read_proc_file", return_value=_SAMPLE_MEMINFO):
        result = collect_memory_info()
    assert result.total_bytes == 16384000 * 1024


def test_collect_memory_info_populates_available_bytes() -> None:
    with patch("ephemeral_os.system_info._read_proc_file", return_value=_SAMPLE_MEMINFO):
        result = collect_memory_info()
    assert result.available_bytes == 8192000 * 1024


def test_detect_boot_mode_returns_uefi_when_efi_dir_exists() -> None:
    with patch("ephemeral_os.system_info._EFI_FIRMWARE_DIR") as mock_dir:
        mock_dir.is_dir.return_value = True
        assert detect_boot_mode() == "uefi"


def test_detect_boot_mode_returns_bios_when_efi_dir_absent() -> None:
    with patch("ephemeral_os.system_info._EFI_FIRMWARE_DIR") as mock_dir:
        mock_dir.is_dir.return_value = False
        assert detect_boot_mode() == "bios"


def test_collect_system_info_returns_system_info_dataclass() -> None:
    mock_cpu = CpuInfo(model_name="Intel Core i7", core_count=4, architecture="x86_64")
    mock_mem = MemoryInfo(total_bytes=8 * 1024 ** 3, available_bytes=4 * 1024 ** 3)
    with patch("ephemeral_os.system_info.collect_cpu_info", return_value=mock_cpu), \
         patch("ephemeral_os.system_info.collect_memory_info", return_value=mock_mem), \
         patch("ephemeral_os.system_info.detect_boot_mode", return_value="uefi"):
        result = collect_system_info()
    assert isinstance(result, SystemInfo)
    assert result.cpu is mock_cpu
    assert result.memory is mock_mem
    assert result.boot_mode == "uefi"
