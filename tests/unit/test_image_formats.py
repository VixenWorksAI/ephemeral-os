"""Unit tests for OS image format definitions and recognition utilities."""

from ephemeral_os.image_formats import (
    ImageFormat,
    OsFamily,
    families_for_format,
    format_from_extension,
    signature_for_format,
    supported_formats,
)


def test_supported_formats_includes_all_enum_values() -> None:
    assert set(supported_formats()) == set(ImageFormat)


def test_format_from_extension_iso() -> None:
    assert format_from_extension(".iso") == ImageFormat.ISO9660


def test_format_from_extension_qcow2() -> None:
    assert format_from_extension(".qcow2") == ImageFormat.QCOW2


def test_format_from_extension_vmdk() -> None:
    assert format_from_extension(".vmdk") == ImageFormat.VMDK


def test_format_from_extension_vhd() -> None:
    assert format_from_extension(".vhd") == ImageFormat.VHD


def test_format_from_extension_vhdx() -> None:
    assert format_from_extension(".vhdx") == ImageFormat.VHDX


def test_format_from_extension_img() -> None:
    assert format_from_extension(".img") == ImageFormat.RAW


def test_format_from_extension_raw() -> None:
    assert format_from_extension(".raw") == ImageFormat.RAW


def test_format_from_extension_uppercase_is_case_insensitive() -> None:
    assert format_from_extension(".ISO") == ImageFormat.ISO9660


def test_format_from_extension_unknown_returns_none() -> None:
    assert format_from_extension(".exe") is None


def test_format_from_extension_empty_returns_none() -> None:
    assert format_from_extension("") is None


def test_signature_for_iso9660_has_cd001_magic() -> None:
    sig = signature_for_format(ImageFormat.ISO9660)
    assert sig is not None
    assert sig.magic == b"CD001"


def test_signature_for_qcow2_has_correct_magic() -> None:
    sig = signature_for_format(ImageFormat.QCOW2)
    assert sig is not None
    assert sig.magic == b"QFI\xfb"


def test_signature_for_vmdk_has_correct_magic() -> None:
    sig = signature_for_format(ImageFormat.VMDK)
    assert sig is not None
    assert sig.magic == b"KDMV"


def test_signature_for_vhd_has_correct_magic() -> None:
    sig = signature_for_format(ImageFormat.VHD)
    assert sig is not None
    assert sig.magic == b"conectix"


def test_signature_for_vhdx_has_correct_magic() -> None:
    sig = signature_for_format(ImageFormat.VHDX)
    assert sig is not None
    assert sig.magic == b"vhdxfile"


def test_signature_for_raw_is_none() -> None:
    assert signature_for_format(ImageFormat.RAW) is None


def test_families_for_iso9660_supports_linux_and_windows() -> None:
    families = families_for_format(ImageFormat.ISO9660)
    assert OsFamily.LINUX in families
    assert OsFamily.WINDOWS in families


def test_families_for_qcow2_supports_linux_and_windows() -> None:
    families = families_for_format(ImageFormat.QCOW2)
    assert OsFamily.LINUX in families
    assert OsFamily.WINDOWS in families


def test_families_for_vhd_only_supports_windows() -> None:
    families = families_for_format(ImageFormat.VHD)
    assert OsFamily.WINDOWS in families
    assert OsFamily.LINUX not in families


def test_families_for_vhdx_only_supports_windows() -> None:
    families = families_for_format(ImageFormat.VHDX)
    assert OsFamily.WINDOWS in families
    assert OsFamily.LINUX not in families


def test_families_for_raw_returns_empty_frozenset() -> None:
    assert families_for_format(ImageFormat.RAW) == frozenset()
