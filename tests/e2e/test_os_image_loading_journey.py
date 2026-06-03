"""
E2E tests simulating the full OS image loading journey.
Validates structural completeness of all components required for loading,
validating, and executing OS images in RAM, including failure scenarios.
"""

import io
from pathlib import Path

import pytest

from ephemeral_os.image_formats import ImageFormat, OsFamily
from ephemeral_os.image_loader import ImageLoadError, load_image_from_stream
from ephemeral_os.image_validator import validate_image_stream

PROJECT_ROOT = Path(__file__).resolve().parents[2]
LIB_DIR = PROJECT_ROOT / "lib"
TOOLS_DIR = PROJECT_ROOT / "tools"
SRC_C_DIR = PROJECT_ROOT / "src" / "c"

HYPERVISOR_CORE = LIB_DIR / "hypervisor-core.ts"
IMAGE_VALIDATION = TOOLS_DIR / "image-validation.ts"
IMAGE_LOADER_H = SRC_C_DIR / "image_loader" / "image_loader.h"
IMAGE_LOADER_C = SRC_C_DIR / "image_loader" / "image_loader.c"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


# ── File presence ─────────────────────────────────────────────────────────────


def test_hypervisor_core_lib_exists() -> None:
    assert HYPERVISOR_CORE.is_file()


def test_image_validation_tools_exists() -> None:
    assert IMAGE_VALIDATION.is_file()


def test_c_image_loader_header_exists() -> None:
    assert IMAGE_LOADER_H.is_file()


def test_c_image_loader_implementation_exists() -> None:
    assert IMAGE_LOADER_C.is_file()


def test_python_image_loader_module_exists() -> None:
    assert (PROJECT_ROOT / "src" / "python" / "ephemeral_os" / "image_loader.py").is_file()


def test_python_image_formats_module_exists() -> None:
    assert (PROJECT_ROOT / "src" / "python" / "ephemeral_os" / "image_formats.py").is_file()


def test_python_image_validator_module_exists() -> None:
    assert (PROJECT_ROOT / "src" / "python" / "ephemeral_os" / "image_validator.py").is_file()


# ── Linux image loading journey ───────────────────────────────────────────────


def _iso_stream() -> io.BytesIO:
    data = bytearray(32769 + 5)
    data[32769:32774] = b"CD001"
    return io.BytesIO(bytes(data))


def _qcow2_stream() -> io.BytesIO:
    data = bytearray(4)
    data[0:4] = b"QFI\xfb"
    return io.BytesIO(bytes(data))


def test_ubuntu_iso_loads_successfully() -> None:
    buffer = load_image_from_stream("ubuntu-22.04", _iso_stream(), Path("ubuntu-22.04.iso"), OsFamily.LINUX)
    assert buffer.image_id == "ubuntu-22.04"
    assert buffer.ram_only is True


def test_fedora_qcow2_loads_successfully() -> None:
    buffer = load_image_from_stream("fedora-39", _qcow2_stream(), Path("fedora-39.qcow2"), OsFamily.LINUX)
    assert buffer.format == ImageFormat.QCOW2
    assert buffer.ram_only is True


def test_debian_iso_loads_successfully() -> None:
    buffer = load_image_from_stream("debian-12", _iso_stream(), Path("debian-12.iso"), OsFamily.LINUX)
    assert buffer.os_family == OsFamily.LINUX


# ── Windows image loading journey ────────────────────────────────────────────


def _vhd_stream() -> io.BytesIO:
    data = bytearray(8)
    data[0:8] = b"conectix"
    return io.BytesIO(bytes(data))


def test_windows_iso_loads_successfully() -> None:
    buffer = load_image_from_stream("windows-11", _iso_stream(), Path("windows-11.iso"), OsFamily.WINDOWS)
    assert buffer.image_id == "windows-11"
    assert buffer.ram_only is True


def test_windows_vhd_loads_successfully() -> None:
    buffer = load_image_from_stream("windows-server-2022", _vhd_stream(), Path("ws2022.vhd"), OsFamily.WINDOWS)
    assert buffer.format == ImageFormat.VHD
    assert buffer.os_family == OsFamily.WINDOWS


# ── RAM-only execution verification ──────────────────────────────────────────


def test_loaded_image_is_always_ram_only() -> None:
    buffer = load_image_from_stream("test", _iso_stream(), Path("test.iso"), OsFamily.LINUX)
    assert buffer.ram_only is True


def test_loaded_image_data_is_not_empty() -> None:
    buffer = load_image_from_stream("test", _iso_stream(), Path("test.iso"), OsFamily.LINUX)
    assert len(buffer.data) > 0


def test_hypervisor_core_marks_loaded_images_ram_only() -> None:
    source = read(HYPERVISOR_CORE)
    assert "ramOnly: true" in source


def test_hypervisor_core_does_not_write_to_disk() -> None:
    source = read(HYPERVISOR_CORE)
    assert "fs.write" not in source
    assert "writeFile" not in source
    assert "localStorage" not in source


# ── Corrupted image failure scenarios ────────────────────────────────────────


def test_corrupted_iso_raises_load_error() -> None:
    corrupt = io.BytesIO(bytearray(32769 + 5))
    with pytest.raises(ImageLoadError):
        load_image_from_stream("corrupt-iso", corrupt, Path("corrupt.iso"), OsFamily.LINUX)


def test_corrupted_qcow2_raises_load_error() -> None:
    corrupt = io.BytesIO(b"\x00\x00\x00\x00")
    with pytest.raises(ImageLoadError):
        load_image_from_stream("corrupt-qcow2", corrupt, Path("corrupt.qcow2"), OsFamily.LINUX)


def test_unknown_format_raises_load_error() -> None:
    with pytest.raises(ImageLoadError):
        load_image_from_stream("bad", io.BytesIO(b"garbage"), Path("image.xyz"), OsFamily.LINUX)


def test_unsupported_extension_fails_without_exception_in_validator() -> None:
    outcome = validate_image_stream(io.BytesIO(b"data"), Path("image.dmg"), OsFamily.LINUX)
    assert outcome.valid is False
    assert outcome.error is not None


def test_incompatible_family_fails_without_exception_in_validator() -> None:
    data = bytearray(8)
    data[0:8] = b"conectix"
    outcome = validate_image_stream(io.BytesIO(bytes(data)), Path("disk.vhd"), OsFamily.LINUX)
    assert outcome.valid is False


def test_truncated_image_fails_gracefully() -> None:
    with pytest.raises(ImageLoadError):
        load_image_from_stream("truncated", io.BytesIO(b"short"), Path("truncated.iso"), OsFamily.LINUX)


# ── C loader interface completeness ──────────────────────────────────────────


def test_c_loader_header_defines_image_format_enum() -> None:
    assert "ImageFormat" in read(IMAGE_LOADER_H)


def test_c_loader_header_defines_os_family_enum() -> None:
    assert "OsFamily" in read(IMAGE_LOADER_H)


def test_c_loader_header_declares_image_load_into_ram() -> None:
    assert "image_load_into_ram" in read(IMAGE_LOADER_H)


def test_c_loader_header_declares_image_unload() -> None:
    assert "image_unload" in read(IMAGE_LOADER_H)


def test_c_loader_header_declares_image_validate_magic() -> None:
    assert "image_validate_magic" in read(IMAGE_LOADER_H)


def test_c_loader_header_declares_image_detect_format() -> None:
    assert "image_detect_format" in read(IMAGE_LOADER_H)


def test_c_loader_loaded_image_has_ram_only_field() -> None:
    assert "ram_only" in read(IMAGE_LOADER_H)


def test_c_loader_implements_image_load_into_ram() -> None:
    assert "image_load_into_ram" in read(IMAGE_LOADER_C)


def test_c_loader_uses_malloc_for_in_memory_loading() -> None:
    assert "malloc" in read(IMAGE_LOADER_C)


def test_c_loader_frees_memory_on_unload() -> None:
    assert "free(" in read(IMAGE_LOADER_C)


def test_c_loader_validates_magic_bytes_for_iso() -> None:
    source = read(IMAGE_LOADER_C)
    assert "CD001" in source or "ISO9660" in source.upper()


def test_c_loader_validates_magic_bytes_for_qcow2() -> None:
    assert "QCOW2" in read(IMAGE_LOADER_C) or "0x51" in read(IMAGE_LOADER_C)


def test_c_loader_returns_error_for_unknown_format() -> None:
    assert "IMAGE_LOAD_ERR_FORMAT" in read(IMAGE_LOADER_C)


def test_c_loader_returns_error_for_corrupt_magic() -> None:
    assert "IMAGE_LOAD_ERR_CORRUPT" in read(IMAGE_LOADER_C)
