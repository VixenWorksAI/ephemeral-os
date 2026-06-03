"""Unit tests for OS image integrity and compatibility validation."""

import io
from pathlib import Path

import pytest

from ephemeral_os.image_formats import ImageFormat, OsFamily
from ephemeral_os.image_validator import ValidationOutcome, validate_image_stream


def _iso_stream() -> io.BytesIO:
    data = bytearray(32769 + 5)
    data[32769:32774] = b"CD001"
    return io.BytesIO(bytes(data))


def _qcow2_stream() -> io.BytesIO:
    data = bytearray(4)
    data[0:4] = b"QFI\xfb"
    return io.BytesIO(bytes(data))


def _vmdk_stream() -> io.BytesIO:
    data = bytearray(4)
    data[0:4] = b"KDMV"
    return io.BytesIO(bytes(data))


def _vhd_stream() -> io.BytesIO:
    data = bytearray(8)
    data[0:8] = b"conectix"
    return io.BytesIO(bytes(data))


def _vhdx_stream() -> io.BytesIO:
    data = bytearray(8)
    data[0:8] = b"vhdxfile"
    return io.BytesIO(bytes(data))


def test_valid_iso_linux_image_passes_validation() -> None:
    outcome = validate_image_stream(_iso_stream(), Path("ubuntu.iso"), OsFamily.LINUX)
    assert outcome.valid is True
    assert outcome.format == ImageFormat.ISO9660
    assert outcome.os_family == OsFamily.LINUX
    assert outcome.error is None


def test_valid_iso_windows_image_passes_validation() -> None:
    outcome = validate_image_stream(_iso_stream(), Path("windows-11.iso"), OsFamily.WINDOWS)
    assert outcome.valid is True
    assert outcome.format == ImageFormat.ISO9660
    assert outcome.os_family == OsFamily.WINDOWS


def test_valid_qcow2_linux_image_passes_validation() -> None:
    outcome = validate_image_stream(_qcow2_stream(), Path("fedora.qcow2"), OsFamily.LINUX)
    assert outcome.valid is True
    assert outcome.format == ImageFormat.QCOW2


def test_valid_vmdk_image_passes_validation() -> None:
    outcome = validate_image_stream(_vmdk_stream(), Path("debian.vmdk"), OsFamily.LINUX)
    assert outcome.valid is True
    assert outcome.format == ImageFormat.VMDK


def test_valid_vhd_windows_image_passes_validation() -> None:
    outcome = validate_image_stream(_vhd_stream(), Path("windows.vhd"), OsFamily.WINDOWS)
    assert outcome.valid is True
    assert outcome.format == ImageFormat.VHD


def test_valid_vhdx_windows_image_passes_validation() -> None:
    outcome = validate_image_stream(_vhdx_stream(), Path("windows.vhdx"), OsFamily.WINDOWS)
    assert outcome.valid is True
    assert outcome.format == ImageFormat.VHDX


def test_unsupported_extension_fails_gracefully() -> None:
    stream = io.BytesIO(b"data")
    outcome = validate_image_stream(stream, Path("image.exe"), OsFamily.LINUX)
    assert outcome.valid is False
    assert outcome.error is not None
    assert ".exe" in outcome.error


def test_vhd_with_linux_family_fails_gracefully() -> None:
    outcome = validate_image_stream(_vhd_stream(), Path("disk.vhd"), OsFamily.LINUX)
    assert outcome.valid is False
    assert outcome.error is not None
    assert "linux" in outcome.error.lower() or "vhd" in outcome.error.lower()


def test_vhdx_with_linux_family_fails_gracefully() -> None:
    outcome = validate_image_stream(_vhdx_stream(), Path("disk.vhdx"), OsFamily.LINUX)
    assert outcome.valid is False


def test_corrupt_iso_magic_fails_gracefully() -> None:
    bad_data = bytearray(32769 + 5)
    bad_data[32769:32774] = b"XXXXX"
    stream = io.BytesIO(bytes(bad_data))
    outcome = validate_image_stream(stream, Path("corrupt.iso"), OsFamily.LINUX)
    assert outcome.valid is False
    assert outcome.error is not None


def test_corrupt_qcow2_magic_fails_gracefully() -> None:
    stream = io.BytesIO(b"\x00\x00\x00\x00")
    outcome = validate_image_stream(stream, Path("corrupt.qcow2"), OsFamily.LINUX)
    assert outcome.valid is False


def test_truncated_iso_file_fails_gracefully() -> None:
    stream = io.BytesIO(b"toosmall")
    outcome = validate_image_stream(stream, Path("truncated.iso"), OsFamily.LINUX)
    assert outcome.valid is False


def test_validation_outcome_has_no_error_on_success() -> None:
    outcome = validate_image_stream(_qcow2_stream(), Path("image.qcow2"), OsFamily.LINUX)
    assert outcome.error is None


def test_failed_outcome_has_none_format() -> None:
    stream = io.BytesIO(b"data")
    outcome = validate_image_stream(stream, Path("image.xyz"), OsFamily.LINUX)
    assert outcome.format is None
    assert outcome.os_family is None
