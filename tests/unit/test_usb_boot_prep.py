"""Unit tests for the USB boot preparation orchestration module."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from ephemeral_os.bootloader import BootMode
from ephemeral_os.usb_boot_prep import (
    PrepResult,
    UsbBootPrepError,
    _grub_install_bios,
    _grub_install_uefi,
    _write_bootloader_config,
    _write_hypervisor_config,
    prepare_usb_for_bios,
    prepare_usb_for_uefi,
    prepare_usb_hybrid,
)
from ephemeral_os.usb_device import UsbDevice


def _make_device(path: str = "/dev/sdb") -> UsbDevice:
    return UsbDevice(device_path=Path(path), size_bytes=8_000_000_000, vendor="Test", model="USB")


def test_prep_result_has_success_field() -> None:
    device = _make_device()
    result = PrepResult(success=True, mode=BootMode.UEFI, device=device)
    assert result.success is True


def test_prep_result_has_mode_field() -> None:
    device = _make_device()
    result = PrepResult(success=True, mode=BootMode.BIOS, device=device)
    assert result.mode == BootMode.BIOS


def test_prep_result_has_device_field() -> None:
    device = _make_device()
    result = PrepResult(success=True, mode=BootMode.UEFI, device=device)
    assert result.device is device


def test_prep_result_error_defaults_to_none() -> None:
    device = _make_device()
    result = PrepResult(success=True, mode=BootMode.UEFI, device=device)
    assert result.error is None


def test_prep_result_captures_error_message() -> None:
    device = _make_device()
    result = PrepResult(success=False, mode=BootMode.UEFI, device=device, error="grub failed")
    assert result.error == "grub failed"


def test_prep_result_is_frozen() -> None:
    device = _make_device()
    result = PrepResult(success=True, mode=BootMode.UEFI, device=device)
    with pytest.raises(Exception):
        result.success = False  # type: ignore[misc]


def test_grub_install_uefi_invokes_grub_install(tmp_path: Path) -> None:
    device = _make_device()
    mock_result = MagicMock(returncode=0)
    with patch("ephemeral_os.usb_boot_prep._run_command", return_value=mock_result) as mock_run:
        returncode = _grub_install_uefi(device, tmp_path / "EFI")
    args = mock_run.call_args[0][0]
    assert "grub-install" in args
    assert "--target=x86_64-efi" in args
    assert returncode == 0


def test_grub_install_uefi_passes_removable_flag(tmp_path: Path) -> None:
    device = _make_device()
    mock_result = MagicMock(returncode=0)
    with patch("ephemeral_os.usb_boot_prep._run_command", return_value=mock_result) as mock_run:
        _grub_install_uefi(device, tmp_path / "EFI")
    args = mock_run.call_args[0][0]
    assert "--removable" in args


def test_grub_install_bios_invokes_grub_install() -> None:
    device = _make_device()
    mock_result = MagicMock(returncode=0)
    with patch("ephemeral_os.usb_boot_prep._run_command", return_value=mock_result) as mock_run:
        returncode = _grub_install_bios(device)
    args = mock_run.call_args[0][0]
    assert "grub-install" in args
    assert "--target=i386-pc" in args
    assert returncode == 0


def test_grub_install_bios_passes_device_path() -> None:
    device = _make_device("/dev/sdc")
    mock_result = MagicMock(returncode=0)
    with patch("ephemeral_os.usb_boot_prep._run_command", return_value=mock_result) as mock_run:
        _grub_install_bios(device)
    args = mock_run.call_args[0][0]
    assert "/dev/sdc" in args


def test_write_bootloader_config_raises_when_source_missing(tmp_path: Path) -> None:
    from ephemeral_os.bootloader import BootloaderConfig
    config = BootloaderConfig(
        mode=BootMode.UEFI,
        config_path=tmp_path / "nonexistent.cfg",
        kernel_params="toram",
    )
    with pytest.raises(UsbBootPrepError, match="Bootloader config not found"):
        _write_bootloader_config(config, tmp_path / "usb")


def test_write_bootloader_config_writes_to_grub_cfg(tmp_path: Path) -> None:
    from ephemeral_os.bootloader import BootloaderConfig
    source = tmp_path / "grub.cfg"
    source.write_text("set timeout=5\n", encoding="utf-8")
    config = BootloaderConfig(mode=BootMode.UEFI, config_path=source, kernel_params="toram")
    mount = tmp_path / "usb"
    _write_bootloader_config(config, mount)
    assert (mount / "grub" / "grub.cfg").read_text(encoding="utf-8") == "set timeout=5\n"


def test_write_hypervisor_config_raises_when_config_missing(tmp_path: Path) -> None:
    with patch("ephemeral_os.usb_boot_prep._RAM_BOOT_CONFIG", tmp_path / "nonexistent.conf"):
        with pytest.raises(UsbBootPrepError, match="Hypervisor RAM boot config not found"):
            _write_hypervisor_config(tmp_path / "usb")


def test_write_hypervisor_config_writes_to_hypervisor_dir(tmp_path: Path) -> None:
    source = tmp_path / "ram_boot.conf"
    source.write_text("[ram_boot]\nload_into_ram = true\n", encoding="utf-8")
    mount = tmp_path / "usb"
    with patch("ephemeral_os.usb_boot_prep._RAM_BOOT_CONFIG", source):
        _write_hypervisor_config(mount)
    assert (mount / "hypervisor" / "ram_boot.conf").exists()


def test_prepare_usb_for_uefi_returns_success_on_zero_exit(tmp_path: Path) -> None:
    device = _make_device()
    with patch("ephemeral_os.usb_boot_prep._grub_install_uefi", return_value=0), \
         patch("ephemeral_os.usb_boot_prep._write_bootloader_config"), \
         patch("ephemeral_os.usb_boot_prep._write_hypervisor_config"):
        result = prepare_usb_for_uefi(device, tmp_path)
    assert result.success is True
    assert result.mode == BootMode.UEFI


def test_prepare_usb_for_uefi_returns_failure_on_nonzero_exit(tmp_path: Path) -> None:
    device = _make_device()
    with patch("ephemeral_os.usb_boot_prep._grub_install_uefi", return_value=1), \
         patch("ephemeral_os.usb_boot_prep._write_bootloader_config"), \
         patch("ephemeral_os.usb_boot_prep._write_hypervisor_config"):
        result = prepare_usb_for_uefi(device, tmp_path)
    assert result.success is False
    assert result.error is not None


def test_prepare_usb_for_bios_returns_success_on_zero_exit(tmp_path: Path) -> None:
    device = _make_device()
    with patch("ephemeral_os.usb_boot_prep._grub_install_bios", return_value=0), \
         patch("ephemeral_os.usb_boot_prep._write_bootloader_config"), \
         patch("ephemeral_os.usb_boot_prep._write_hypervisor_config"):
        result = prepare_usb_for_bios(device, tmp_path)
    assert result.success is True
    assert result.mode == BootMode.BIOS


def test_prepare_usb_for_bios_returns_failure_on_nonzero_exit(tmp_path: Path) -> None:
    device = _make_device()
    with patch("ephemeral_os.usb_boot_prep._grub_install_bios", return_value=1), \
         patch("ephemeral_os.usb_boot_prep._write_bootloader_config"), \
         patch("ephemeral_os.usb_boot_prep._write_hypervisor_config"):
        result = prepare_usb_for_bios(device, tmp_path)
    assert result.success is False
    assert result.mode == BootMode.BIOS


def test_prepare_usb_hybrid_returns_hybrid_mode_on_success(tmp_path: Path) -> None:
    device = _make_device()
    success_result_uefi = PrepResult(success=True, mode=BootMode.UEFI, device=device)
    success_result_bios = PrepResult(success=True, mode=BootMode.BIOS, device=device)
    with patch("ephemeral_os.usb_boot_prep.prepare_usb_for_uefi", return_value=success_result_uefi), \
         patch("ephemeral_os.usb_boot_prep.prepare_usb_for_bios", return_value=success_result_bios):
        result = prepare_usb_hybrid(device, tmp_path)
    assert result.success is True
    assert result.mode == BootMode.HYBRID


def test_prepare_usb_hybrid_propagates_uefi_failure(tmp_path: Path) -> None:
    device = _make_device()
    failure = PrepResult(success=False, mode=BootMode.UEFI, device=device, error="UEFI failed")
    with patch("ephemeral_os.usb_boot_prep.prepare_usb_for_uefi", return_value=failure):
        result = prepare_usb_hybrid(device, tmp_path)
    assert result.success is False
    assert result.error == "UEFI failed"


def test_prepare_usb_hybrid_propagates_bios_failure(tmp_path: Path) -> None:
    device = _make_device()
    uefi_ok = PrepResult(success=True, mode=BootMode.UEFI, device=device)
    bios_fail = PrepResult(success=False, mode=BootMode.BIOS, device=device, error="BIOS failed")
    with patch("ephemeral_os.usb_boot_prep.prepare_usb_for_uefi", return_value=uefi_ok), \
         patch("ephemeral_os.usb_boot_prep.prepare_usb_for_bios", return_value=bios_fail):
        result = prepare_usb_hybrid(device, tmp_path)
    assert result.success is False
    assert result.error == "BIOS failed"
