"""Driver package inventory and integration backed by PnPUtil and DISM."""
from __future__ import annotations

import re
from pathlib import Path

from .windows import ToolkitError, dism, is_admin, is_windows, run_command


def _require_admin() -> None:
    if not is_windows():
        raise ToolkitError("Driver operations are available on Windows only.")
    if not is_admin():
        raise ToolkitError("Run this operation from an elevated PowerShell or Terminal.")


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


def add_driver(path: str | Path, *, offline_image: str | Path | None = None,
               recursive: bool = True, force_unsigned: bool = False) -> str:
    """Install a live driver or add an INF package to an offline mounted image."""
    _require_admin()
    source = Path(path).expanduser().resolve()
    if not source.exists():
        raise ToolkitError(f"Driver path does not exist: {source}")
    if source.is_file() and source.suffix.lower() != ".inf":
        raise ToolkitError("Driver file must be an .inf package.")
    if source.is_dir() and not list(source.rglob("*.inf")):
        raise ToolkitError(f"No INF driver packages were found in: {source}")

    if offline_image is not None:
        image = Path(offline_image).expanduser().resolve()
        if not image.is_dir():
            raise ToolkitError(f"Offline image mount directory does not exist: {image}")
        args = [f"/Image:{image}", "/Add-Driver", f"/Driver:{source}"]
        if recursive and source.is_dir():
            args.append("/Recurse")
        if force_unsigned:
            args.append("/ForceUnsigned")
        return dism(*args, timeout=60 * 60).stdout.strip()

    if force_unsigned:
        raise ToolkitError("PnPUtil does not expose DISM's ForceUnsigned option for live driver installs.")
    args = ["pnputil.exe", "/add-driver", str(source)]
    if source.is_dir() and recursive:
        args.append("/subdirs")
    args.append("/install")
    return run_command(args, timeout=60 * 60).stdout.strip()


def remove_driver(published_name: str, *, force: bool = False,
                  confirmed: bool = False) -> str:
    """Remove a published OEM INF; never accepts a vendor/source INF filename."""
    _require_admin()
    name = published_name.strip()
    if not confirmed:
        raise ToolkitError("Driver removal requires the explicit --yes confirmation flag.")
    if not re.fullmatch(r"oem\d+\.inf", name, flags=re.IGNORECASE):
        raise ToolkitError("Use the exact published name shown by PnPUtil (for example oem42.inf).")
    args = ["pnputil.exe", "/delete-driver", name, "/uninstall"]
    if force:
        args.append("/force")
    return run_command(args, timeout=10 * 60).stdout.strip()
