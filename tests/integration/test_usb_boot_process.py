"""
Integration tests validating the USB boot process for UEFI and legacy BIOS systems.
Verifies that all required configuration files, scripts, and Python modules are
present and structurally complete for end-to-end USB boot preparation.
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BOOT_LOADERS = PROJECT_ROOT / "boot" / "loaders"
HYPERVISOR_CONFIG = PROJECT_ROOT / "hypervisor" / "config"
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
SRC_PYTHON = PROJECT_ROOT / "src" / "python" / "ephemeral_os"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


# ── Boot loader config presence ───────────────────────────────────────────────


def test_uefi_grub_config_exists() -> None:
    assert (BOOT_LOADERS / "uefi" / "grub.cfg").is_file()


def test_bios_grub_config_exists() -> None:
    assert (BOOT_LOADERS / "bios" / "grub.cfg").is_file()


def test_hypervisor_ram_boot_config_exists() -> None:
    assert (HYPERVISOR_CONFIG / "ram_boot.conf").is_file()


# ── Boot loader UEFI config content ──────────────────────────────────────────


def test_uefi_grub_config_specifies_toram_kernel_param() -> None:
    assert "toram" in read(BOOT_LOADERS / "uefi" / "grub.cfg")


def test_uefi_grub_config_specifies_copytoram_kernel_param() -> None:
    assert "copytoram" in read(BOOT_LOADERS / "uefi" / "grub.cfg")


def test_uefi_grub_config_specifies_rd_live_ram_kernel_param() -> None:
    assert "rd.live.ram=1" in read(BOOT_LOADERS / "uefi" / "grub.cfg")


def test_uefi_grub_config_has_linux_stanza() -> None:
    assert "linux" in read(BOOT_LOADERS / "uefi" / "grub.cfg")


def test_uefi_grub_config_has_initrd_stanza() -> None:
    assert "initrd" in read(BOOT_LOADERS / "uefi" / "grub.cfg")


def test_uefi_grub_config_has_menuentry() -> None:
    assert "menuentry" in read(BOOT_LOADERS / "uefi" / "grub.cfg")


# ── Boot loader BIOS config content ──────────────────────────────────────────


def test_bios_grub_config_specifies_toram_kernel_param() -> None:
    assert "toram" in read(BOOT_LOADERS / "bios" / "grub.cfg")


def test_bios_grub_config_specifies_copytoram_kernel_param() -> None:
    assert "copytoram" in read(BOOT_LOADERS / "bios" / "grub.cfg")


def test_bios_grub_config_specifies_rd_live_ram_kernel_param() -> None:
    assert "rd.live.ram=1" in read(BOOT_LOADERS / "bios" / "grub.cfg")


def test_bios_grub_config_has_linux_stanza() -> None:
    assert "linux" in read(BOOT_LOADERS / "bios" / "grub.cfg")


def test_bios_grub_config_has_initrd_stanza() -> None:
    assert "initrd" in read(BOOT_LOADERS / "bios" / "grub.cfg")


def test_bios_grub_config_has_menuentry() -> None:
    assert "menuentry" in read(BOOT_LOADERS / "bios" / "grub.cfg")


# ── Hypervisor RAM boot config content ───────────────────────────────────────


def test_ram_boot_config_enables_load_into_ram() -> None:
    assert "load_into_ram = true" in read(HYPERVISOR_CONFIG / "ram_boot.conf")


def test_ram_boot_config_enables_copy_to_ram() -> None:
    assert "copy_to_ram = true" in read(HYPERVISOR_CONFIG / "ram_boot.conf")


def test_ram_boot_config_specifies_min_ram() -> None:
    assert "min_ram_mb" in read(HYPERVISOR_CONFIG / "ram_boot.conf")


def test_ram_boot_config_supports_amd_cpu() -> None:
    assert "amd" in read(HYPERVISOR_CONFIG / "ram_boot.conf")


def test_ram_boot_config_supports_intel_cpu() -> None:
    assert "intel" in read(HYPERVISOR_CONFIG / "ram_boot.conf")


def test_ram_boot_config_supports_uefi_boot_mode() -> None:
    assert "uefi" in read(HYPERVISOR_CONFIG / "ram_boot.conf")


def test_ram_boot_config_supports_bios_boot_mode() -> None:
    assert "bios" in read(HYPERVISOR_CONFIG / "ram_boot.conf")


def test_ram_boot_config_specifies_x86_64_arch() -> None:
    assert "x86_64" in read(HYPERVISOR_CONFIG / "ram_boot.conf")


# ── Python module presence ────────────────────────────────────────────────────


def test_usb_device_module_exists() -> None:
    assert (SRC_PYTHON / "usb_device.py").is_file()


def test_bootloader_module_exists() -> None:
    assert (SRC_PYTHON / "bootloader.py").is_file()


def test_usb_boot_prep_module_exists() -> None:
    assert (SRC_PYTHON / "usb_boot_prep.py").is_file()


# ── Python module API completeness ───────────────────────────────────────────


def test_usb_device_module_defines_usb_device_class() -> None:
    assert "class UsbDevice" in read(SRC_PYTHON / "usb_device.py")


def test_usb_device_module_defines_usb_device_error() -> None:
    assert "class UsbDeviceError" in read(SRC_PYTHON / "usb_device.py")


def test_usb_device_module_defines_list_usb_devices() -> None:
    assert "def list_usb_devices" in read(SRC_PYTHON / "usb_device.py")


def test_usb_device_module_defines_resolve_usb_device() -> None:
    assert "def resolve_usb_device" in read(SRC_PYTHON / "usb_device.py")


def test_bootloader_module_defines_boot_mode_enum() -> None:
    assert "class BootMode" in read(SRC_PYTHON / "bootloader.py")


def test_bootloader_module_defines_bootloader_config() -> None:
    assert "class BootloaderConfig" in read(SRC_PYTHON / "bootloader.py")


def test_bootloader_module_defines_detect_current_boot_mode() -> None:
    assert "def detect_current_boot_mode" in read(SRC_PYTHON / "bootloader.py")


def test_bootloader_module_defines_build_bootloader_config() -> None:
    assert "def build_bootloader_config" in read(SRC_PYTHON / "bootloader.py")


def test_usb_boot_prep_module_defines_prep_result() -> None:
    assert "class PrepResult" in read(SRC_PYTHON / "usb_boot_prep.py") or \
           "PrepResult" in read(SRC_PYTHON / "usb_boot_prep.py")


def test_usb_boot_prep_module_defines_prepare_for_uefi() -> None:
    assert "def prepare_usb_for_uefi" in read(SRC_PYTHON / "usb_boot_prep.py")


def test_usb_boot_prep_module_defines_prepare_for_bios() -> None:
    assert "def prepare_usb_for_bios" in read(SRC_PYTHON / "usb_boot_prep.py")


def test_usb_boot_prep_module_defines_prepare_hybrid() -> None:
    assert "def prepare_usb_hybrid" in read(SRC_PYTHON / "usb_boot_prep.py")


# ── Shell script presence and structure ──────────────────────────────────────


def test_prepare_usb_boot_script_exists() -> None:
    assert (SCRIPTS_DIR / "prepare_usb_boot.sh").is_file()


def test_prepare_usb_boot_script_is_executable() -> None:
    script = SCRIPTS_DIR / "prepare_usb_boot.sh"
    assert script.stat().st_mode & 0o111


def test_prepare_usb_boot_script_has_set_euo_pipefail() -> None:
    assert "set -euo pipefail" in read(SCRIPTS_DIR / "prepare_usb_boot.sh")


def test_prepare_usb_boot_script_uses_device_argument() -> None:
    assert "--device" in read(SCRIPTS_DIR / "prepare_usb_boot.sh")


def test_prepare_usb_boot_script_uses_mode_argument() -> None:
    assert "--mode" in read(SCRIPTS_DIR / "prepare_usb_boot.sh")


def test_prepare_usb_boot_script_supports_uefi_mode() -> None:
    assert "uefi" in read(SCRIPTS_DIR / "prepare_usb_boot.sh")


def test_prepare_usb_boot_script_supports_bios_mode() -> None:
    assert "bios" in read(SCRIPTS_DIR / "prepare_usb_boot.sh")


def test_prepare_usb_boot_script_supports_hybrid_mode() -> None:
    assert "hybrid" in read(SCRIPTS_DIR / "prepare_usb_boot.sh")


# ── Python module imports ─────────────────────────────────────────────────────


def test_usb_device_module_is_importable() -> None:
    from ephemeral_os import usb_device  # noqa: F401
    assert usb_device is not None


def test_bootloader_module_is_importable() -> None:
    from ephemeral_os import bootloader  # noqa: F401
    assert bootloader is not None


def test_usb_boot_prep_module_is_importable() -> None:
    from ephemeral_os import usb_boot_prep  # noqa: F401
    assert usb_boot_prep is not None
