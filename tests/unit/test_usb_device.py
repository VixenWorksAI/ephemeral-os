"""Unit tests for the USB device detection module."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from ephemeral_os.usb_device import (
    UsbDevice,
    UsbDeviceError,
    _build_usb_device,
    _device_model,
    _device_size_bytes,
    _device_vendor,
    _is_removable,
    _read_sys_attribute,
    list_usb_devices,
    resolve_usb_device,
)


def test_usb_device_has_device_path_field() -> None:
    device = UsbDevice(device_path=Path("/dev/sdb"), size_bytes=0, vendor="", model="")
    assert device.device_path == Path("/dev/sdb")


def test_usb_device_has_size_bytes_field() -> None:
    device = UsbDevice(device_path=Path("/dev/sdb"), size_bytes=8_000_000_000, vendor="", model="")
    assert device.size_bytes == 8_000_000_000


def test_usb_device_has_vendor_field() -> None:
    device = UsbDevice(device_path=Path("/dev/sdb"), size_bytes=0, vendor="SanDisk", model="")
    assert device.vendor == "SanDisk"


def test_usb_device_has_model_field() -> None:
    device = UsbDevice(device_path=Path("/dev/sdb"), size_bytes=0, vendor="", model="Ultra")
    assert device.model == "Ultra"


def test_usb_device_is_frozen() -> None:
    device = UsbDevice(device_path=Path("/dev/sdb"), size_bytes=0, vendor="", model="")
    with pytest.raises(Exception):
        device.size_bytes = 1  # type: ignore[misc]


def test_read_sys_attribute_returns_empty_on_missing_file() -> None:
    result = _read_sys_attribute(Path("/nonexistent/path/attribute"))
    assert result == ""


def test_read_sys_attribute_returns_stripped_content(tmp_path: Path) -> None:
    attr_file = tmp_path / "removable"
    attr_file.write_text("1\n", encoding="utf-8")
    result = _read_sys_attribute(attr_file)
    assert result == "1"


def test_is_removable_returns_true_when_attribute_is_one() -> None:
    with patch("ephemeral_os.usb_device._read_sys_attribute", return_value="1"):
        assert _is_removable("sdb") is True


def test_is_removable_returns_false_when_attribute_is_zero() -> None:
    with patch("ephemeral_os.usb_device._read_sys_attribute", return_value="0"):
        assert _is_removable("sda") is False


def test_is_removable_returns_false_when_attribute_is_missing() -> None:
    with patch("ephemeral_os.usb_device._read_sys_attribute", return_value=""):
        assert _is_removable("sda") is False


def test_device_size_bytes_converts_sectors_to_bytes() -> None:
    with patch("ephemeral_os.usb_device._read_sys_attribute", return_value="15728640"):
        assert _device_size_bytes("sdb") == 15728640 * 512


def test_device_size_bytes_returns_zero_for_empty_attribute() -> None:
    with patch("ephemeral_os.usb_device._read_sys_attribute", return_value=""):
        assert _device_size_bytes("sdb") == 0


def test_device_vendor_returns_vendor_string() -> None:
    with patch("ephemeral_os.usb_device._read_sys_attribute", return_value="SanDisk"):
        assert _device_vendor("sdb") == "SanDisk"


def test_device_model_returns_model_string() -> None:
    with patch("ephemeral_os.usb_device._read_sys_attribute", return_value="Ultra USB 3.0"):
        assert _device_model("sdb") == "Ultra USB 3.0"


def test_build_usb_device_constructs_device_with_correct_path() -> None:
    with patch("ephemeral_os.usb_device._device_size_bytes", return_value=0), \
         patch("ephemeral_os.usb_device._device_vendor", return_value=""), \
         patch("ephemeral_os.usb_device._device_model", return_value=""):
        device = _build_usb_device("sdb")
    assert device.device_path == Path("/dev/sdb")


def test_build_usb_device_includes_size_vendor_model() -> None:
    with patch("ephemeral_os.usb_device._device_size_bytes", return_value=16_000_000_000), \
         patch("ephemeral_os.usb_device._device_vendor", return_value="Kingston"), \
         patch("ephemeral_os.usb_device._device_model", return_value="DataTraveler"):
        device = _build_usb_device("sdb")
    assert device.size_bytes == 16_000_000_000
    assert device.vendor == "Kingston"
    assert device.model == "DataTraveler"


def test_list_usb_devices_returns_list_type() -> None:
    result = list_usb_devices()
    assert isinstance(result, list)


def test_list_usb_devices_filters_non_removable_devices() -> None:
    mock_dev = MagicMock()
    mock_dev.name = "sda"
    mock_sys_block = MagicMock()
    mock_sys_block.is_dir.return_value = True
    mock_sys_block.iterdir.return_value = [mock_dev]
    with patch("ephemeral_os.usb_device._is_removable", return_value=False), \
         patch("ephemeral_os.usb_device.Path", return_value=mock_sys_block):
        result = list_usb_devices()
    assert result == []


def test_resolve_usb_device_raises_for_non_removable_device() -> None:
    with patch("ephemeral_os.usb_device._is_removable", return_value=False):
        with pytest.raises(UsbDeviceError, match="not a removable"):
            resolve_usb_device(Path("/dev/sda"))


def test_resolve_usb_device_returns_device_for_removable() -> None:
    with patch("ephemeral_os.usb_device._is_removable", return_value=True), \
         patch("ephemeral_os.usb_device._build_usb_device") as mock_build:
        mock_build.return_value = UsbDevice(Path("/dev/sdb"), 0, "Test", "Drive")
        device = resolve_usb_device(Path("/dev/sdb"))
    assert device.device_path == Path("/dev/sdb")
