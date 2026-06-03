"""USB boot preparation orchestration for the RAM-based hypervisor."""

from __future__ import annotations

import logging
import subprocess
from dataclasses import dataclass
from pathlib import Path

from ephemeral_os.bootloader import BootMode, BootloaderConfig, build_bootloader_config
from ephemeral_os.usb_device import UsbDevice

_logger = logging.getLogger(__name__)

_HYPERVISOR_CONFIG_ROOT = Path(__file__).resolve().parents[4] / "hypervisor" / "config"
_RAM_BOOT_CONFIG = _HYPERVISOR_CONFIG_ROOT / "ram_boot.conf"


class UsbBootPrepError(Exception):
    """Raised when USB boot preparation fails."""


@dataclass(frozen=True)
class PrepResult:
    success: bool
    mode: BootMode
    device: UsbDevice
    error: str | None = None


def _run_command(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, capture_output=True, text=True)


def _grub_install_uefi(device: UsbDevice, efi_dir: Path) -> int:
    result = _run_command([
        "grub-install",
        "--target=x86_64-efi",
        f"--efi-directory={efi_dir}",
        "--removable",
        str(device.device_path),
    ])
    return result.returncode


def _grub_install_bios(device: UsbDevice) -> int:
    result = _run_command([
        "grub-install",
        "--target=i386-pc",
        str(device.device_path),
    ])
    return result.returncode


def _write_bootloader_config(config: BootloaderConfig, target_dir: Path) -> None:
    if not config.config_path.is_file():
        raise UsbBootPrepError(f"Bootloader config not found: {config.config_path}")
    target = target_dir / "grub" / "grub.cfg"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(config.config_path.read_bytes())
    _logger.info("Wrote bootloader config to %s", target)


def _write_hypervisor_config(target_dir: Path) -> None:
    if not _RAM_BOOT_CONFIG.is_file():
        raise UsbBootPrepError(f"Hypervisor RAM boot config not found: {_RAM_BOOT_CONFIG}")
    target = target_dir / "hypervisor" / "ram_boot.conf"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(_RAM_BOOT_CONFIG.read_bytes())
    _logger.info("Wrote hypervisor RAM boot config to %s", target)


def prepare_usb_for_uefi(device: UsbDevice, mount_point: Path) -> PrepResult:
    config = build_bootloader_config(BootMode.UEFI)
    efi_dir = mount_point / "EFI"
    efi_dir.mkdir(parents=True, exist_ok=True)
    returncode = _grub_install_uefi(device, efi_dir)
    if returncode != 0:
        return PrepResult(
            success=False, mode=BootMode.UEFI, device=device,
            error="grub-install (UEFI) exited with non-zero status",
        )
    _write_bootloader_config(config, mount_point)
    _write_hypervisor_config(mount_point)
    _logger.info("USB %s prepared for UEFI boot", device.device_path)
    return PrepResult(success=True, mode=BootMode.UEFI, device=device)


def prepare_usb_for_bios(device: UsbDevice, mount_point: Path) -> PrepResult:
    config = build_bootloader_config(BootMode.BIOS)
    returncode = _grub_install_bios(device)
    if returncode != 0:
        return PrepResult(
            success=False, mode=BootMode.BIOS, device=device,
            error="grub-install (BIOS) exited with non-zero status",
        )
    _write_bootloader_config(config, mount_point)
    _write_hypervisor_config(mount_point)
    _logger.info("USB %s prepared for BIOS boot", device.device_path)
    return PrepResult(success=True, mode=BootMode.BIOS, device=device)


def prepare_usb_hybrid(device: UsbDevice, mount_point: Path) -> PrepResult:
    uefi_result = prepare_usb_for_uefi(device, mount_point)
    if not uefi_result.success:
        return uefi_result
    bios_result = prepare_usb_for_bios(device, mount_point)
    if not bios_result.success:
        return bios_result
    _logger.info("USB %s prepared for HYBRID (UEFI+BIOS) boot", device.device_path)
    return PrepResult(success=True, mode=BootMode.HYBRID, device=device)
