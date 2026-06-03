"""Boot loader type definitions and configuration resolution for UEFI and BIOS systems."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path


class BootMode(str, Enum):
    UEFI = "uefi"
    BIOS = "bios"
    HYBRID = "hybrid"


@dataclass(frozen=True)
class BootloaderConfig:
    mode: BootMode
    config_path: Path
    kernel_params: str


_LOADERS_ROOT = Path(__file__).resolve().parents[4] / "boot" / "loaders"

_UEFI_EFI_DIR = Path("/sys/firmware/efi")

_MODE_CONFIG_SUBPATHS: dict[BootMode, str] = {
    BootMode.UEFI: "uefi/grub.cfg",
    BootMode.BIOS: "bios/grub.cfg",
    BootMode.HYBRID: "uefi/grub.cfg",
}

_RAM_KERNEL_PARAMS = "toram copytoram root=live:CDLABEL=EPHEMERAL_OS rd.live.ram=1"


def detect_current_boot_mode() -> BootMode:
    return BootMode.UEFI if _UEFI_EFI_DIR.is_dir() else BootMode.BIOS


def config_path_for_mode(mode: BootMode) -> Path:
    subpath = _MODE_CONFIG_SUBPATHS[mode]
    return _LOADERS_ROOT / subpath


def build_bootloader_config(mode: BootMode) -> BootloaderConfig:
    return BootloaderConfig(
        mode=mode,
        config_path=config_path_for_mode(mode),
        kernel_params=_RAM_KERNEL_PARAMS,
    )
