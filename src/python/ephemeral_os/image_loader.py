"""Loads OS image files into RAM-backed buffers for in-memory hypervisor execution."""

from __future__ import annotations

import io
import logging
from dataclasses import dataclass
from pathlib import Path

from ephemeral_os.image_formats import ImageFormat, OsFamily
from ephemeral_os.image_validator import ValidationOutcome, validate_image_stream

_logger = logging.getLogger(__name__)


class ImageLoadError(Exception):
    """Raised when an OS image cannot be loaded due to validation or I/O failure."""


@dataclass(frozen=True)
class LoadedImageBuffer:
    image_id: str
    format: ImageFormat
    os_family: OsFamily
    data: bytes
    size_bytes: int
    ram_only: bool = True


def _assert_valid_outcome(outcome: ValidationOutcome) -> None:
    if not outcome.valid:
        raise ImageLoadError(outcome.error or "Image validation failed")


def _build_buffer(image_id: str, outcome: ValidationOutcome, data: bytes) -> LoadedImageBuffer:
    return LoadedImageBuffer(
        image_id=image_id,
        format=outcome.format,  # type: ignore[arg-type]
        os_family=outcome.os_family,  # type: ignore[arg-type]
        data=data,
        size_bytes=len(data),
        ram_only=True,
    )


def load_image_from_stream(
    image_id: str,
    stream: io.BufferedIOBase,
    file_path: Path,
    os_family: OsFamily,
) -> LoadedImageBuffer:
    outcome = validate_image_stream(stream, file_path, os_family)
    _assert_valid_outcome(outcome)

    stream.seek(0)
    data = stream.read()

    _logger.info(
        "Image loaded into RAM: id=%s format=%s size=%d bytes",
        image_id,
        outcome.format,
        len(data),
    )
    return _build_buffer(image_id, outcome, data)


def load_image_from_path(
    image_id: str,
    file_path: Path,
    os_family: OsFamily,
) -> LoadedImageBuffer:
    with file_path.open("rb") as fh:
        return load_image_from_stream(image_id, fh, file_path, os_family)
