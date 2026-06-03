"""Unit tests for the OS image loader module."""

import io
from pathlib import Path

import pytest

from ephemeral_os.image_formats import ImageFormat, OsFamily
from ephemeral_os.image_loader import ImageLoadError, LoadedImageBuffer, load_image_from_stream


def _iso_stream() -> io.BytesIO:
    data = bytearray(32769 + 5)
    data[32769:32774] = b"CD001"
    return io.BytesIO(bytes(data))


def _qcow2_stream() -> io.BytesIO:
    data = bytearray(4)
    data[0:4] = b"QFI\xfb"
    return io.BytesIO(bytes(data))


def _vhd_stream() -> io.BytesIO:
    data = bytearray(8)
    data[0:8] = b"conectix"
    return io.BytesIO(bytes(data))


def test_load_linux_iso_produces_loaded_buffer() -> None:
    buffer = load_image_from_stream("ubuntu-22.04", _iso_stream(), Path("ubuntu.iso"), OsFamily.LINUX)
    assert isinstance(buffer, LoadedImageBuffer)


def test_loaded_linux_iso_has_correct_image_id() -> None:
    buffer = load_image_from_stream("ubuntu-22.04", _iso_stream(), Path("ubuntu.iso"), OsFamily.LINUX)
    assert buffer.image_id == "ubuntu-22.04"


def test_loaded_linux_iso_has_correct_format() -> None:
    buffer = load_image_from_stream("ubuntu-22.04", _iso_stream(), Path("ubuntu.iso"), OsFamily.LINUX)
    assert buffer.format == ImageFormat.ISO9660


def test_loaded_linux_iso_has_correct_os_family() -> None:
    buffer = load_image_from_stream("ubuntu-22.04", _iso_stream(), Path("ubuntu.iso"), OsFamily.LINUX)
    assert buffer.os_family == OsFamily.LINUX


def test_loaded_image_has_ram_only_flag() -> None:
    buffer = load_image_from_stream("ubuntu-22.04", _iso_stream(), Path("ubuntu.iso"), OsFamily.LINUX)
    assert buffer.ram_only is True


def test_loaded_image_size_matches_stream_content() -> None:
    stream = _iso_stream()
    expected_size = len(stream.getvalue())
    buffer = load_image_from_stream("test-id", stream, Path("image.iso"), OsFamily.LINUX)
    assert buffer.size_bytes == expected_size
    assert len(buffer.data) == expected_size


def test_load_windows_iso_produces_loaded_buffer() -> None:
    buffer = load_image_from_stream("windows-11", _iso_stream(), Path("windows-11.iso"), OsFamily.WINDOWS)
    assert buffer.os_family == OsFamily.WINDOWS
    assert buffer.ram_only is True


def test_load_windows_vhd_produces_loaded_buffer() -> None:
    buffer = load_image_from_stream("win-server", _vhd_stream(), Path("server.vhd"), OsFamily.WINDOWS)
    assert buffer.format == ImageFormat.VHD
    assert buffer.os_family == OsFamily.WINDOWS


def test_load_qcow2_linux_image_produces_loaded_buffer() -> None:
    buffer = load_image_from_stream("fedora-39", _qcow2_stream(), Path("fedora.qcow2"), OsFamily.LINUX)
    assert buffer.format == ImageFormat.QCOW2


def test_unsupported_format_raises_image_load_error() -> None:
    with pytest.raises(ImageLoadError):
        load_image_from_stream("bad-img", io.BytesIO(b"data"), Path("image.exe"), OsFamily.LINUX)


def test_incompatible_os_family_raises_image_load_error() -> None:
    with pytest.raises(ImageLoadError):
        load_image_from_stream("linux-vhd", _vhd_stream(), Path("disk.vhd"), OsFamily.LINUX)


def test_corrupt_magic_bytes_raises_image_load_error() -> None:
    bad_stream = io.BytesIO(b"\x00\x00\x00\x00")
    with pytest.raises(ImageLoadError):
        load_image_from_stream("bad", bad_stream, Path("image.qcow2"), OsFamily.LINUX)


def test_loaded_buffer_data_is_bytes() -> None:
    buffer = load_image_from_stream("test", _qcow2_stream(), Path("img.qcow2"), OsFamily.LINUX)
    assert isinstance(buffer.data, bytes)


def test_load_preserves_full_stream_content() -> None:
    stream = _qcow2_stream()
    original = stream.getvalue()
    buffer = load_image_from_stream("test", stream, Path("img.qcow2"), OsFamily.LINUX)
    assert buffer.data == original
