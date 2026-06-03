"""Unit tests for the boot loader type and configuration module."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from ephemeral_os.bootloader import (
    BootMode,
    BootloaderConfig,
    _RAM_KERNEL_PARAMS,
    build_bootloader_config,
    config_path_for_mode,
    detect_current_boot_mode,
)


def test_boot_mode_has_uefi_value() -> None:
    assert BootMode.UEFI == "uefi"


def test_boot_mode_has_bios_value() -> None:
    assert BootMode.BIOS == "bios"


def test_boot_mode_has_hybrid_value() -> None:
    assert BootMode.HYBRID == "hybrid"


def test_bootloader_config_has_mode_field() -> None:
    config = BootloaderConfig(mode=BootMode.UEFI, config_path=Path("/boot"), kernel_params="")
    assert config.mode == BootMode.UEFI


def test_bootloader_config_has_config_path_field() -> None:
    config = BootloaderConfig(mode=BootMode.BIOS, config_path=Path("/boot/grub.cfg"), kernel_params="")
    assert config.config_path == Path("/boot/grub.cfg")


def test_bootloader_config_has_kernel_params_field() -> None:
    config = BootloaderConfig(mode=BootMode.UEFI, config_path=Path("/"), kernel_params="toram")
    assert config.kernel_params == "toram"


def test_bootloader_config_is_frozen() -> None:
    config = BootloaderConfig(mode=BootMode.UEFI, config_path=Path("/"), kernel_params="")
    with pytest.raises(Exception):
        config.mode = BootMode.BIOS  # type: ignore[misc]


def test_detect_current_boot_mode_returns_uefi_when_efi_dir_exists() -> None:
    with patch("ephemeral_os.bootloader._UEFI_EFI_DIR") as mock_dir:
        mock_dir.is_dir.return_value = True
        result = detect_current_boot_mode()
    assert result == BootMode.UEFI


def test_detect_current_boot_mode_returns_bios_when_efi_dir_absent() -> None:
    with patch("ephemeral_os.bootloader._UEFI_EFI_DIR") as mock_dir:
        mock_dir.is_dir.return_value = False
        result = detect_current_boot_mode()
    assert result == BootMode.BIOS


def test_config_path_for_uefi_mode_ends_with_uefi_grub_cfg() -> None:
    path = config_path_for_mode(BootMode.UEFI)
    assert path.parts[-2] == "uefi"
    assert path.name == "grub.cfg"


def test_config_path_for_bios_mode_ends_with_bios_grub_cfg() -> None:
    path = config_path_for_mode(BootMode.BIOS)
    assert path.parts[-2] == "bios"
    assert path.name == "grub.cfg"


def test_config_path_for_hybrid_mode_returns_uefi_config() -> None:
    path = config_path_for_mode(BootMode.HYBRID)
    assert path.parts[-2] == "uefi"
    assert path.name == "grub.cfg"


def test_config_path_includes_boot_loaders_directory() -> None:
    path = config_path_for_mode(BootMode.UEFI)
    assert "boot" in path.parts
    assert "loaders" in path.parts


def test_ram_kernel_params_contains_toram_flag() -> None:
    assert "toram" in _RAM_KERNEL_PARAMS


def test_ram_kernel_params_contains_copytoram_flag() -> None:
    assert "copytoram" in _RAM_KERNEL_PARAMS


def test_ram_kernel_params_contains_rd_live_ram_flag() -> None:
    assert "rd.live.ram=1" in _RAM_KERNEL_PARAMS


def test_ram_kernel_params_contains_ephemeral_os_label() -> None:
    assert "EPHEMERAL_OS" in _RAM_KERNEL_PARAMS


def test_build_bootloader_config_for_uefi_has_correct_mode() -> None:
    config = build_bootloader_config(BootMode.UEFI)
    assert config.mode == BootMode.UEFI


def test_build_bootloader_config_for_bios_has_correct_mode() -> None:
    config = build_bootloader_config(BootMode.BIOS)
    assert config.mode == BootMode.BIOS


def test_build_bootloader_config_includes_ram_kernel_params() -> None:
    config = build_bootloader_config(BootMode.UEFI)
    assert "toram" in config.kernel_params
    assert "rd.live.ram=1" in config.kernel_params


def test_build_bootloader_config_config_path_is_path_instance() -> None:
    config = build_bootloader_config(BootMode.BIOS)
    assert isinstance(config.config_path, Path)
