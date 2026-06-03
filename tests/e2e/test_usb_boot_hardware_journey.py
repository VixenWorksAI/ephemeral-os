"""
E2E tests simulating the USB boot hardware journey for AMD and Intel machines.
Validates structural completeness for loading the hypervisor into RAM from USB
across UEFI and legacy BIOS environments on x86_64 hardware.
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from ephemeral_os.bootloader import BootMode, build_bootloader_config, detect_current_boot_mode
from ephemeral_os.usb_boot_prep import PrepResult, prepare_usb_hybrid

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BOOT_LOADERS = PROJECT_ROOT / "boot" / "loaders"
HYPERVISOR_CONFIG = PROJECT_ROOT / "hypervisor" / "config"
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
SRC_PYTHON = PROJECT_ROOT / "src" / "python" / "ephemeral_os"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


# ── File structure completeness ───────────────────────────────────────────────


def test_boot_loaders_directory_exists() -> None:
    assert BOOT_LOADERS.is_dir()


def test_uefi_loader_directory_exists() -> None:
    assert (BOOT_LOADERS / "uefi").is_dir()


def test_bios_loader_directory_exists() -> None:
    assert (BOOT_LOADERS / "bios").is_dir()


def test_uefi_grub_config_file_exists() -> None:
    assert (BOOT_LOADERS / "uefi" / "grub.cfg").is_file()


def test_bios_grub_config_file_exists() -> None:
    assert (BOOT_LOADERS / "bios" / "grub.cfg").is_file()


def test_hypervisor_config_directory_exists() -> None:
    assert HYPERVISOR_CONFIG.is_dir()


def test_hypervisor_ram_boot_config_file_exists() -> None:
    assert (HYPERVISOR_CONFIG / "ram_boot.conf").is_file()


def test_prepare_usb_boot_script_exists() -> None:
    assert (SCRIPTS_DIR / "prepare_usb_boot.sh").is_file()


# ── RAM-only boot enforcement across hardware ────────────────────────────────


def test_uefi_grub_config_enforces_ram_only_boot() -> None:
    content = read(BOOT_LOADERS / "uefi" / "grub.cfg")
    assert "rd.live.ram=1" in content
    assert "toram" in content


def test_bios_grub_config_enforces_ram_only_boot() -> None:
    content = read(BOOT_LOADERS / "bios" / "grub.cfg")
    assert "rd.live.ram=1" in content
    assert "toram" in content


def test_hypervisor_config_enforces_ram_only_loading() -> None:
    content = read(HYPERVISOR_CONFIG / "ram_boot.conf")
    assert "load_into_ram = true" in content
    assert "copy_to_ram = true" in content


# ── AMD and Intel x86_64 compatibility ───────────────────────────────────────


def test_hypervisor_config_declares_amd_cpu_family_support() -> None:
    assert "amd" in read(HYPERVISOR_CONFIG / "ram_boot.conf")


def test_hypervisor_config_declares_intel_cpu_family_support() -> None:
    assert "intel" in read(HYPERVISOR_CONFIG / "ram_boot.conf")


def test_hypervisor_config_declares_x86_64_architecture() -> None:
    assert "x86_64" in read(HYPERVISOR_CONFIG / "ram_boot.conf")


def test_uefi_grub_config_targets_x86_64_kernel() -> None:
    content = read(BOOT_LOADERS / "uefi" / "grub.cfg")
    assert "vmlinuz" in content


def test_bios_grub_config_targets_x86_64_kernel() -> None:
    content = read(BOOT_LOADERS / "bios" / "grub.cfg")
    assert "vmlinuz" in content


# ── UEFI boot journey ─────────────────────────────────────────────────────────


def test_detect_boot_mode_returns_uefi_on_efi_firmware() -> None:
    with patch("ephemeral_os.bootloader._UEFI_EFI_DIR") as mock_dir:
        mock_dir.is_dir.return_value = True
        assert detect_current_boot_mode() == BootMode.UEFI


def test_uefi_bootloader_config_points_to_existing_file() -> None:
    config = build_bootloader_config(BootMode.UEFI)
    assert config.config_path.is_file()


def test_uefi_bootloader_config_kernel_params_contain_ram_flags() -> None:
    config = build_bootloader_config(BootMode.UEFI)
    assert "toram" in config.kernel_params
    assert "rd.live.ram=1" in config.kernel_params


# ── BIOS boot journey ─────────────────────────────────────────────────────────


def test_detect_boot_mode_returns_bios_without_efi_firmware() -> None:
    with patch("ephemeral_os.bootloader._UEFI_EFI_DIR") as mock_dir:
        mock_dir.is_dir.return_value = False
        assert detect_current_boot_mode() == BootMode.BIOS


def test_bios_bootloader_config_points_to_existing_file() -> None:
    config = build_bootloader_config(BootMode.BIOS)
    assert config.config_path.is_file()


def test_bios_bootloader_config_kernel_params_contain_ram_flags() -> None:
    config = build_bootloader_config(BootMode.BIOS)
    assert "toram" in config.kernel_params
    assert "rd.live.ram=1" in config.kernel_params


# ── Hybrid boot journey (UEFI + BIOS) ────────────────────────────────────────


def test_prepare_usb_hybrid_calls_both_uefi_and_bios_prep(tmp_path: Path) -> None:
    from ephemeral_os.usb_device import UsbDevice
    device = UsbDevice(device_path=Path("/dev/sdb"), size_bytes=8_000_000_000,
                       vendor="Test", model="USB")
    uefi_ok = PrepResult(success=True, mode=BootMode.UEFI, device=device)
    bios_ok = PrepResult(success=True, mode=BootMode.BIOS, device=device)
    with patch("ephemeral_os.usb_boot_prep.prepare_usb_for_uefi", return_value=uefi_ok) as uefi_mock, \
         patch("ephemeral_os.usb_boot_prep.prepare_usb_for_bios", return_value=bios_ok) as bios_mock:
        result = prepare_usb_hybrid(device, tmp_path)
    uefi_mock.assert_called_once()
    bios_mock.assert_called_once()
    assert result.success is True
    assert result.mode == BootMode.HYBRID


def test_prepare_usb_hybrid_produces_hybrid_mode_result(tmp_path: Path) -> None:
    from ephemeral_os.usb_device import UsbDevice
    device = UsbDevice(device_path=Path("/dev/sdb"), size_bytes=0, vendor="", model="")
    uefi_ok = PrepResult(success=True, mode=BootMode.UEFI, device=device)
    bios_ok = PrepResult(success=True, mode=BootMode.BIOS, device=device)
    with patch("ephemeral_os.usb_boot_prep.prepare_usb_for_uefi", return_value=uefi_ok), \
         patch("ephemeral_os.usb_boot_prep.prepare_usb_for_bios", return_value=bios_ok):
        result = prepare_usb_hybrid(device, tmp_path)
    assert result.mode == BootMode.HYBRID


# ── Python module structural completeness ────────────────────────────────────


def test_usb_device_module_file_present() -> None:
    assert (SRC_PYTHON / "usb_device.py").is_file()


def test_bootloader_module_file_present() -> None:
    assert (SRC_PYTHON / "bootloader.py").is_file()


def test_usb_boot_prep_module_file_present() -> None:
    assert (SRC_PYTHON / "usb_boot_prep.py").is_file()


def test_usb_device_module_exports_usb_device_class() -> None:
    from ephemeral_os.usb_device import UsbDevice
    assert UsbDevice is not None


def test_bootloader_module_exports_boot_mode_enum() -> None:
    from ephemeral_os.bootloader import BootMode
    assert BootMode.UEFI is not None
    assert BootMode.BIOS is not None


def test_usb_boot_prep_module_exports_prepare_functions() -> None:
    from ephemeral_os.usb_boot_prep import (
        prepare_usb_for_bios,
        prepare_usb_for_uefi,
        prepare_usb_hybrid,
    )
    assert callable(prepare_usb_for_uefi)
    assert callable(prepare_usb_for_bios)
    assert callable(prepare_usb_hybrid)
