#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
PYTHON="$PROJECT_ROOT/.venv/bin/python"

usage() {
    echo "Usage: $0 --device <device> [--mode uefi|bios|hybrid] [--mount <mount_point>]"
    echo ""
    echo "  --device   Block device path for the USB stick (e.g. /dev/sdb)"
    echo "  --mode     Boot mode to install: uefi, bios, or hybrid (default: hybrid)"
    echo "  --mount    Mount point for the USB filesystem (default: /mnt/ephemeral_usb)"
    exit 1
}

parse_args() {
    DEVICE=""
    BOOT_MODE="hybrid"
    MOUNT_POINT="/mnt/ephemeral_usb"
    while [[ $# -gt 0 ]]; do
        case "$1" in
            --device) DEVICE="$2"; shift 2 ;;
            --mode)   BOOT_MODE="$2"; shift 2 ;;
            --mount)  MOUNT_POINT="$2"; shift 2 ;;
            *) usage ;;
        esac
    done
    [[ -z "$DEVICE" ]] && usage
}

validate_device() {
    if [[ ! -b "$DEVICE" ]]; then
        echo "Error: $DEVICE is not a block device." >&2
        exit 1
    fi
}

validate_boot_mode() {
    case "$BOOT_MODE" in
        uefi|bios|hybrid) ;;
        *) echo "Error: unknown boot mode '$BOOT_MODE'. Use uefi, bios, or hybrid." >&2; exit 1 ;;
    esac
}

ensure_venv() {
    if [[ ! -x "$PYTHON" ]]; then
        echo "Error: Python venv not found. Run scripts/bootstrap.sh first." >&2
        exit 1
    fi
}

run_prep() {
    "$PYTHON" - <<PYEOF
import sys
from pathlib import Path
from ephemeral_os.usb_device import resolve_usb_device, UsbDeviceError
from ephemeral_os.usb_boot_prep import (
    prepare_usb_hybrid,
    prepare_usb_for_uefi,
    prepare_usb_for_bios,
    UsbBootPrepError,
)

device_path = Path("$DEVICE")
mount = Path("$MOUNT_POINT")
mode = "$BOOT_MODE"

try:
    device = resolve_usb_device(device_path)
except UsbDeviceError as exc:
    print(f"Error: {exc}", file=sys.stderr)
    sys.exit(1)

try:
    if mode == "uefi":
        result = prepare_usb_for_uefi(device, mount)
    elif mode == "bios":
        result = prepare_usb_for_bios(device, mount)
    else:
        result = prepare_usb_hybrid(device, mount)
except UsbBootPrepError as exc:
    print(f"Error: {exc}", file=sys.stderr)
    sys.exit(1)

if not result.success:
    print(f"USB boot preparation failed: {result.error}", file=sys.stderr)
    sys.exit(1)

print(f"USB device {device.device_path} successfully prepared for {result.mode.value} boot.")
PYEOF
}

main() {
    parse_args "$@"
    validate_device
    validate_boot_mode
    ensure_venv
    echo "Preparing USB boot for Ephemeral-OS (mode=$BOOT_MODE, device=$DEVICE)..."
    run_prep
    echo "USB boot preparation complete."
}

main "$@"
