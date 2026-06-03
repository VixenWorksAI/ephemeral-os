"""Integrity and compatibility validation for OS image files."""

from __future__ import annotations

import io
import logging
from dataclasses import dataclass
from pathlib import Path

from ephemeral_os.image_formats import (
    FormatSignature,
    ImageFormat,
    OsFamily,
    families_for_format,
    format_from_extension,
    signature_for_format,
)

_logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ValidationOutcome:
    valid: bool
    format: ImageFormat | None
    os_family: OsFamily | None
    error: str | None


def _failed(message: str) -> ValidationOutcome:
    _logger.error("Image validation failed: %s", message)
    return ValidationOutcome(valid=False, format=None, os_family=None, error=message)


def _passed(fmt: ImageFormat, os_family: OsFamily) -> ValidationOutcome:
    _logger.info("Image validated: format=%s family=%s", fmt.value, os_family.value)
    return ValidationOutcome(valid=True, format=fmt, os_family=os_family, error=None)


def _resolve_format(file_path: Path) -> ImageFormat | None:
    return format_from_extension(file_path.suffix)


def _magic_matches(data: bytes, signature: FormatSignature) -> bool:
    end = signature.offset + len(signature.magic)
    if len(data) < end:
        return False
    return data[signature.offset : end] == signature.magic


def _check_magic_bytes(data: bytes, fmt: ImageFormat) -> ValidationOutcome | None:
    signature = signature_for_format(fmt)
    if signature is None:
        return None
    if not _magic_matches(data, signature):
        return _failed(f"Magic bytes check failed for format: {fmt.value}")
    return None


def _check_family_compatibility(fmt: ImageFormat, os_family: OsFamily) -> ValidationOutcome | None:
    if os_family not in families_for_format(fmt):
        return _failed(
            f"Format {fmt.value} is not compatible with OS family: {os_family.value}"
        )
    return None


def validate_image_stream(
    stream: io.RawIOBase | io.BufferedIOBase,
    file_path: Path,
    os_family: OsFamily,
) -> ValidationOutcome:
    fmt = _resolve_format(file_path)
    if fmt is None:
        return _failed(f"Unrecognized image extension: {file_path.suffix!r}")

    family_error = _check_family_compatibility(fmt, os_family)
    if family_error is not None:
        return family_error

    signature = signature_for_format(fmt)
    if signature is not None:
        read_size = signature.offset + len(signature.magic)
        data = stream.read(read_size)
        if not isinstance(data, bytes):
            return _failed("Could not read image header for magic byte verification")
        magic_error = _check_magic_bytes(data, fmt)
        if magic_error is not None:
            return magic_error

    return _passed(fmt, os_family)
