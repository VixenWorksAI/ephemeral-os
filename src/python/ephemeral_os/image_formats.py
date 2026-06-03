"""Supported OS image format definitions and recognition utilities."""

from dataclasses import dataclass
from enum import Enum


class ImageFormat(str, Enum):
    ISO9660 = "iso9660"
    QCOW2 = "qcow2"
    RAW = "raw"
    VMDK = "vmdk"
    VHD = "vhd"
    VHDX = "vhdx"


class OsFamily(str, Enum):
    LINUX = "linux"
    WINDOWS = "windows"


@dataclass(frozen=True)
class FormatSignature:
    format: ImageFormat
    magic: bytes
    offset: int
    supported_families: frozenset[OsFamily]


_SIGNATURES: tuple[FormatSignature, ...] = (
    FormatSignature(
        format=ImageFormat.ISO9660,
        magic=b"CD001",
        offset=32769,
        supported_families=frozenset({OsFamily.LINUX, OsFamily.WINDOWS}),
    ),
    FormatSignature(
        format=ImageFormat.QCOW2,
        magic=b"QFI\xfb",
        offset=0,
        supported_families=frozenset({OsFamily.LINUX, OsFamily.WINDOWS}),
    ),
    FormatSignature(
        format=ImageFormat.VMDK,
        magic=b"KDMV",
        offset=0,
        supported_families=frozenset({OsFamily.LINUX, OsFamily.WINDOWS}),
    ),
    FormatSignature(
        format=ImageFormat.VHD,
        magic=b"conectix",
        offset=0,
        supported_families=frozenset({OsFamily.WINDOWS}),
    ),
    FormatSignature(
        format=ImageFormat.VHDX,
        magic=b"vhdxfile",
        offset=0,
        supported_families=frozenset({OsFamily.WINDOWS}),
    ),
)

_EXTENSION_MAP: dict[str, ImageFormat] = {
    ".iso": ImageFormat.ISO9660,
    ".qcow2": ImageFormat.QCOW2,
    ".vmdk": ImageFormat.VMDK,
    ".vhd": ImageFormat.VHD,
    ".vhdx": ImageFormat.VHDX,
    ".img": ImageFormat.RAW,
    ".raw": ImageFormat.RAW,
}


def supported_formats() -> tuple[ImageFormat, ...]:
    return tuple(ImageFormat)


def format_from_extension(extension: str) -> ImageFormat | None:
    return _EXTENSION_MAP.get(extension.lower())


def signature_for_format(fmt: ImageFormat) -> FormatSignature | None:
    return next((s for s in _SIGNATURES if s.format == fmt), None)


def families_for_format(fmt: ImageFormat) -> frozenset[OsFamily]:
    sig = signature_for_format(fmt)
    return sig.supported_families if sig else frozenset()
