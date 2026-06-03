"""
Integration tests verifying the image loader wiring with core hypervisor services.
Validates structural completeness of loader-to-hypervisor interface files and
tests the Python loader module under different RAM configurations.
"""

import io
from pathlib import Path

import pytest

from ephemeral_os.image_formats import OsFamily
from ephemeral_os.image_loader import ImageLoadError, load_image_from_stream

PROJECT_ROOT = Path(__file__).resolve().parents[2]
LIB_DIR = PROJECT_ROOT / "lib"
TOOLS_DIR = PROJECT_ROOT / "tools"

HYPERVISOR_CORE = LIB_DIR / "hypervisor-core.ts"
IMAGE_VALIDATION = TOOLS_DIR / "image-validation.ts"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


# ── Hypervisor core wiring ────────────────────────────────────────────────────


def test_hypervisor_core_file_exists() -> None:
    assert HYPERVISOR_CORE.is_file()


def test_hypervisor_core_exports_load_image_into_ram() -> None:
    assert "export function loadImageIntoRam" in read(HYPERVISOR_CORE)


def test_hypervisor_core_exports_loaded_image_interface() -> None:
    assert "export interface LoadedImage" in read(HYPERVISOR_CORE)


def test_hypervisor_core_exports_image_load_request_interface() -> None:
    assert "export interface ImageLoadRequest" in read(HYPERVISOR_CORE)


def test_hypervisor_core_loaded_image_has_ram_only_field() -> None:
    assert "ramOnly: true" in read(HYPERVISOR_CORE)


def test_hypervisor_core_exports_validate_ram_capacity() -> None:
    assert "export function validateRamCapacity" in read(HYPERVISOR_CORE)


def test_hypervisor_core_exports_get_loaded_image() -> None:
    assert "export function getLoadedImage" in read(HYPERVISOR_CORE)


def test_hypervisor_core_exports_unload_image() -> None:
    assert "export function unloadImage" in read(HYPERVISOR_CORE)


def test_hypervisor_core_exports_list_loaded_images() -> None:
    assert "export function listLoadedImages" in read(HYPERVISOR_CORE)


def test_hypervisor_core_uses_in_memory_map() -> None:
    assert "Map" in read(HYPERVISOR_CORE)


def test_hypervisor_core_does_not_persist_to_storage() -> None:
    source = read(HYPERVISOR_CORE)
    assert "localStorage" not in source
    assert "sessionStorage" not in source
    assert "fs.write" not in source


def test_hypervisor_core_imports_os_images() -> None:
    assert "os-images" in read(HYPERVISOR_CORE)


def test_hypervisor_core_imports_image_validation() -> None:
    assert "image-validation" in read(HYPERVISOR_CORE)


# ── Image validation wiring ───────────────────────────────────────────────────


def test_image_validation_file_exists() -> None:
    assert IMAGE_VALIDATION.is_file()


def test_image_validation_exports_validate_image_format() -> None:
    assert "export function validateImageFormat" in read(IMAGE_VALIDATION)


def test_image_validation_exports_supported_formats() -> None:
    assert "export const SUPPORTED_FORMATS" in read(IMAGE_VALIDATION)


def test_image_validation_exports_validation_result_interface() -> None:
    assert "export interface ValidationResult" in read(IMAGE_VALIDATION)


def test_image_validation_exports_image_format_type() -> None:
    assert "export type ImageFormat" in read(IMAGE_VALIDATION)


def test_image_validation_supports_linux() -> None:
    assert '"linux"' in read(IMAGE_VALIDATION)


def test_image_validation_supports_windows() -> None:
    assert '"windows"' in read(IMAGE_VALIDATION)


def test_image_validation_exports_format_from_extension() -> None:
    assert "export function formatFromExtension" in read(IMAGE_VALIDATION)


def test_image_validation_exports_families_for_format() -> None:
    assert "export function familiesForFormat" in read(IMAGE_VALIDATION)


# ── Python loader under different RAM configurations ──────────────────────────


def _make_iso_stream(size_kb: int = 33) -> io.BytesIO:
    data = bytearray(max(32769 + 5, size_kb * 1024))
    data[32769:32774] = b"CD001"
    return io.BytesIO(bytes(data))


def test_loader_succeeds_with_minimal_image() -> None:
    stream = _make_iso_stream(33)
    buffer = load_image_from_stream("small-linux", stream, Path("small.iso"), OsFamily.LINUX)
    assert buffer.ram_only is True


def test_loader_succeeds_with_larger_image() -> None:
    stream = _make_iso_stream(512)
    buffer = load_image_from_stream("medium-linux", stream, Path("medium.iso"), OsFamily.LINUX)
    assert buffer.size_bytes == 512 * 1024


def test_loader_rejects_corrupt_image_regardless_of_size() -> None:
    data = bytearray(512 * 1024)
    stream = io.BytesIO(bytes(data))
    with pytest.raises(ImageLoadError):
        load_image_from_stream("corrupt", stream, Path("corrupt.iso"), OsFamily.LINUX)


def test_loader_handles_multiple_distributions_sequentially() -> None:
    images = [
        ("ubuntu-22.04", Path("ubuntu.iso"), OsFamily.LINUX),
        ("fedora-39", Path("fedora.iso"), OsFamily.LINUX),
        ("debian-12", Path("debian.iso"), OsFamily.LINUX),
    ]
    for image_id, path, family in images:
        buffer = load_image_from_stream(image_id, _make_iso_stream(), path, family)
        assert buffer.image_id == image_id
        assert buffer.os_family == OsFamily.LINUX


def test_loader_handles_windows_image_alongside_linux() -> None:
    linux_buffer = load_image_from_stream(
        "ubuntu", _make_iso_stream(), Path("ubuntu.iso"), OsFamily.LINUX
    )
    windows_buffer = load_image_from_stream(
        "windows-11", _make_iso_stream(), Path("windows.iso"), OsFamily.WINDOWS
    )
    assert linux_buffer.os_family == OsFamily.LINUX
    assert windows_buffer.os_family == OsFamily.WINDOWS
