"""Driver package inventory backed by Windows PnPUtil."""
from __future__ import annotations

from .windows import ToolkitError, is_windows, run_command


def list_driver_packages() -> str:
    if not is_windows():
        raise ToolkitError("Driver inventory is available on Windows only.")
    return run_command(["pnputil.exe", "/enum-drivers"], timeout=120).stdout.strip()


def list_devices(*, connected_only: bool = False) -> str:
    if not is_windows():
        raise ToolkitError("Device inventory is available on Windows only.")
    args = ["pnputil.exe", "/enum-devices"]
    if connected_only:
        args.append("/connected")
    return run_command(args, timeout=120).stdout.strip()
