"""WIM/ESD image operations backed by DISM."""
from __future__ import annotations

import re
from pathlib import Path

from .windows import ToolkitError, dism, is_admin, require_windows


IMAGE_SUFFIXES = {".wim", ".esd", ".swm"}


def validate_image(image: str | Path) -> Path:
    path = Path(image).expanduser()
    if not path.is_file():
        raise ToolkitError(f"Image file does not exist: {path}")
    if path.suffix.lower() not in IMAGE_SUFFIXES:
        raise ToolkitError(f"Expected a WIM, ESD, or SWM file: {path}")
    return path.resolve()


def image_info(image: str | Path) -> str:
    require_windows()
    path = validate_image(image)
    result = dism("/English", "/Get-WimInfo", f"/WimFile:{path}")
    return result.stdout.strip()


def image_index_info(image: str | Path, index: int) -> str:
    require_windows()
    if index < 1:
        raise ToolkitError("Image index must be 1 or greater.")
    path = validate_image(image)
    result = dism("/English", "/Get-WimInfo", f"/WimFile:{path}", f"/Index:{index}")
    return result.stdout.strip()


def _require_admin() -> None:
    require_windows()
    if not is_admin():
        raise ToolkitError("Run this command from an elevated PowerShell or Terminal.")


def mount_image(image: str | Path, index: int, mount_dir: str | Path,
                *, read_only: bool = False) -> str:
    _require_admin()
    if index < 1:
        raise ToolkitError("Image index must be 1 or greater.")
    path = validate_image(image)
    mount = Path(mount_dir).expanduser().resolve()
    if not mount.exists():
        raise ToolkitError(f"Mount directory must already exist: {mount}")
    if not mount.is_dir():
        raise ToolkitError(f"Mount path is not a directory: {mount}")
    if any(mount.iterdir()):
        raise ToolkitError(f"Mount directory must be empty: {mount}")
    args = ["/Mount-Image", f"/ImageFile:{path}", f"/Index:{index}",
            f"/MountDir:{mount}"]
    if read_only:
        args.append("/ReadOnly")
    return dism(*args, timeout=60 * 60).stdout.strip()


def unmount_image(mount_dir: str | Path, *, commit: bool = False) -> str:
    _require_admin()
    mount = Path(mount_dir).expanduser().resolve()
    if not mount.exists() or not mount.is_dir():
        raise ToolkitError(f"Mount directory does not exist: {mount}")
    action = "/Commit" if commit else "/Discard"
    return dism("/Unmount-Image", f"/MountDir:{mount}", action,
                timeout=60 * 60).stdout.strip()


def export_image(image: str | Path, index: int, destination: str | Path,
                 *, compression: str = "max") -> str:
    _require_admin()
    if index < 1:
        raise ToolkitError("Image index must be 1 or greater.")
    if compression not in {"max", "fast", "none", "recovery"}:
        raise ToolkitError("Compression must be max, fast, none, or recovery.")
    source = validate_image(image)
    target = Path(destination).expanduser().resolve()
    if target.exists() and target.is_dir():
        raise ToolkitError("Destination must be a file path, not a directory.")
    if target.suffix.lower() not in {".wim", ".esd"}:
        raise ToolkitError("Destination extension must be .wim or .esd.")
    if not target.parent.is_dir():
        raise ToolkitError(f"Destination folder does not exist: {target.parent}")
    if target.exists():
        raise ToolkitError(f"Destination already exists; refusing to overwrite: {target}")
    return dism(
        "/Export-Image", f"/SourceImageFile:{source}", f"/SourceIndex:{index}",
        f"/DestinationImageFile:{target}", f"/Compress:{compression}",
        timeout=60 * 60,
    ).stdout.strip()


def list_mounted_images() -> str:
    require_windows()
    return dism("/English", "/Get-MountedWimInfo").stdout.strip()
