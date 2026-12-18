"""Additional WIM operations ported from WinToolkit's image manager."""
from __future__ import annotations

from pathlib import Path

from .images import validate_image
from .windows import ToolkitError, dism, is_admin, require_windows


def _require_admin() -> None:
    require_windows()
    if not is_admin():
        raise ToolkitError("Run this operation from an elevated PowerShell or Terminal.")


def set_image_metadata(image: str | Path, index: int, *,
                       name: str | None = None,
                       description: str | None = None) -> str:
    _require_admin()
    source = validate_image(image)
    if source.suffix.lower() not in {".wim", ".esd"}:
        raise ToolkitError("Image metadata can only be changed on a WIM or ESD file.")
    if index < 1 or (name is None and description is None):
        raise ToolkitError("Provide a valid image index and at least one metadata field.")
    args = ["/Set-Image", f"/ImageFile:{source}", f"/Index:{index}"]
    if name is not None:
        if not name.strip() or any(c in name for c in "\r\n\0"):
            raise ToolkitError("Image name cannot be empty or contain line breaks.")
        args.append(f"/Name:{name}")
    if description is not None:
        if any(c in description for c in "\r\n\0"):
            raise ToolkitError("Image description cannot contain line breaks.")
        args.append(f"/Description:{description}")
    return dism(*args, timeout=60 * 30).stdout.strip()


def split_image(image: str | Path, output_swm: str | Path, *,
                part_size_mb: int = 3800) -> str:
    _require_admin()
    source = validate_image(image)
    if source.suffix.lower() != ".wim":
        raise ToolkitError("Only WIM files can be split into SWM parts.")
    if not 100 <= part_size_mb <= 65536:
        raise ToolkitError("Part size must be between 100 and 65536 MB.")
    first = Path(output_swm).expanduser().resolve()
    if first.suffix.lower() != ".swm":
        raise ToolkitError("The output pattern must end in .swm (for example install.swm).")
    if not first.parent.is_dir():
        raise ToolkitError(f"Output directory does not exist: {first.parent}")
    # DISM derives install2.swm, install3.swm, etc. from this first-part name.
    pattern = first.with_name(first.stem + "*.swm")
    if list(first.parent.glob(pattern.name)):
        raise ToolkitError("Output SWM parts already exist; choose another output name.")
    return dism("/Split-Image", f"/ImageFile:{source}", f"/SWMFile:{first}",
                f"/FileSize:{part_size_mb}", timeout=60 * 60).stdout.strip()


def export_swm_index(first_part: str | Path, destination_wim: str | Path,
                     index: int, *, compression: str = "max") -> str:
    """Export a selected index from a split SWM set into a standalone WIM."""
    _require_admin()
    first = Path(first_part).expanduser().resolve()
    if not first.is_file() or first.suffix.lower() != ".swm":
        raise ToolkitError(f"First SWM part does not exist: {first}")
    if index < 1:
        raise ToolkitError("Image index must be 1 or greater.")
    if compression not in {"max", "fast", "none", "recovery"}:
        raise ToolkitError("Compression must be max, fast, none, or recovery.")
    target = Path(destination_wim).expanduser().resolve()
    if target.suffix.lower() != ".wim" or target.exists() or not target.parent.is_dir():
        raise ToolkitError("Destination must be a new .wim file in an existing directory.")
    pattern = first.with_name(first.stem + "*.swm")
    parts = list(first.parent.glob(pattern.name))
    if first not in parts or not parts:
        raise ToolkitError("No matching split-WIM parts were found.")
    return dism("/Export-Image", f"/SourceImageFile:{first}",
                f"/SWMFile:{pattern}", f"/SourceIndex:{index}",
                f"/DestinationImageFile:{target}", f"/Compress:{compression}",
                timeout=60 * 60).stdout.strip()
