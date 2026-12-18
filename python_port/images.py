"""WIM/ESD/SWM image operations backed by DISM."""
from __future__ import annotations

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


def _image_info_args(path: Path) -> list[str]:
    args = ["/English", "/Get-WimInfo", f"/WimFile:{path}"]
    if path.suffix.lower() == ".swm":
        args.append(f"/SWMFile:{path.with_name(path.stem + '*.swm')}")
    return args


def image_info(image: str | Path) -> str:
    require_windows()
    return dism(*_image_info_args(validate_image(image))).stdout.strip()


def image_index_info(image: str | Path, index: int) -> str:
    require_windows()
    if index < 1:
        raise ToolkitError("Image index must be 1 or greater.")
    path = validate_image(image)
    args = _image_info_args(path)
    args.append(f"/Index:{index}")
    return dism(*args).stdout.strip()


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
    if path.suffix.lower() != ".wim":
        raise ToolkitError("DISM mounting currently supports WIM files only. Export an ESD/SWM index to WIM first.")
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


def unmount_image(mount_dir: str | Path, *, commit: bool | None = None) -> str:
    _require_admin()
    if commit is None:
        raise ToolkitError("Choose explicitly: commit changes with --commit or discard them with --discard.")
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
    if target.is_dir():
        raise ToolkitError("Destination must be a file path, not a directory.")
    if target.suffix.lower() not in {".wim", ".esd"}:
        raise ToolkitError("Destination extension must be .wim or .esd.")
    if target.suffix.lower() == ".esd" and compression != "recovery":
        raise ToolkitError("Use --compression recovery when exporting to an .esd file.")
    if not target.parent.is_dir():
        raise ToolkitError(f"Destination folder does not exist: {target.parent}")
    if target.exists():
        raise ToolkitError(f"Destination already exists; refusing to overwrite: {target}")
    args = ["/Export-Image", f"/SourceImageFile:{source}",
            f"/SourceIndex:{index}", f"/DestinationImageFile:{target}",
            f"/Compress:{compression}"]
    if source.suffix.lower() == ".swm":
        args.append(f"/SWMFile:{source.with_name(source.stem + '*.swm')}")
    return dism(*args, timeout=60 * 60).stdout.strip()


def list_mounted_images() -> str:
    require_windows()
    return dism("/English", "/Get-MountedWimInfo").stdout.strip()
