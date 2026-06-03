"""USB block device detection and representation for boot preparation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


class UsbDeviceError(Exception):
    """Raised when a USB device cannot be found or identified."""


@dataclass(frozen=True)
class UsbDevice:
    device_path: Path
    size_bytes: int
    vendor: str
    model: str


def _read_sys_attribute(sys_path: Path) -> str:
    try:
        return sys_path.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def _is_removable(device_name: str) -> bool:
    removable = _read_sys_attribute(Path(f"/sys/block/{device_name}/removable"))
    return removable == "1"


def _device_size_bytes(device_name: str) -> int:
    size_sectors = _read_sys_attribute(Path(f"/sys/block/{device_name}/size"))
    return int(size_sectors) * 512 if size_sectors.isdigit() else 0


def _device_vendor(device_name: str) -> str:
    return _read_sys_attribute(Path(f"/sys/block/{device_name}/device/vendor"))


def _device_model(device_name: str) -> str:
    return _read_sys_attribute(Path(f"/sys/block/{device_name}/device/model"))


def _build_usb_device(device_name: str) -> UsbDevice:
    return UsbDevice(
        device_path=Path(f"/dev/{device_name}"),
        size_bytes=_device_size_bytes(device_name),
        vendor=_device_vendor(device_name),
        model=_device_model(device_name),
    )


def list_usb_devices() -> list[UsbDevice]:
    sys_block = Path("/sys/block")
    if not sys_block.is_dir():
        return []
    return [
        _build_usb_device(dev.name)
        for dev in sys_block.iterdir()
        if _is_removable(dev.name)
    ]


def resolve_usb_device(device_path: Path) -> UsbDevice:
    device_name = device_path.name
    if not _is_removable(device_name):
        raise UsbDeviceError(f"Device is not a removable USB device: {device_path}")
    return _build_usb_device(device_name)
