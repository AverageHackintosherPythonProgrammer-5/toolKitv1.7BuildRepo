"""Windows update package operations backed by DISM and Expand."""
from __future__ import annotations

from pathlib import Path

from .windows import ToolkitError, dism, is_admin, require_windows, run_command


UPDATE_SUFFIXES = {".msu", ".cab"}


def validate_update(path: str | Path) -> Path:
    update = Path(path).expanduser()
    if not update.is_file() or update.suffix.lower() not in UPDATE_SUFFIXES:
        raise ToolkitError(f"Expected an existing .msu or .cab update package: {update}")
    return update.resolve()


def _require_admin() -> None:
    require_windows()
    if not is_admin():
        raise ToolkitError("Run this operation from an elevated PowerShell or Terminal.")


def install_update(package: str | Path, *, offline_image: str | Path | None = None) -> str:
    """Install an MSU/CAB online, or into an existing mounted Windows image."""
    _require_admin()
    update = validate_update(package)
    if offline_image is None:
        args = ["/Online", "/Add-Package", f"/PackagePath:{update}", "/NoRestart"]
    else:
        image = Path(offline_image).expanduser().resolve()
        if not image.is_dir():
            raise ToolkitError(f"Offline image mount directory does not exist: {image}")
        args = [f"/Image:{image}", "/Add-Package", f"/PackagePath:{update}"]
    return dism(*args, timeout=60 * 60).stdout.strip()


def remove_update(package_name: str, *, offline_image: str | Path | None = None,
                  confirmed: bool = False) -> str:
    """Remove an update by exact DISM package identity; requires explicit confirmation."""
    _require_admin()
    name = package_name.strip()
    if not confirmed:
        raise ToolkitError("Package removal requires the explicit --yes confirmation flag.")
    if not name or any(ch in name for ch in "\r\n\0"):
        raise ToolkitError("A valid exact package identity is required.")
    if offline_image is None:
        args = ["/Online", "/Remove-Package", f"/PackageName:{name}", "/NoRestart"]
    else:
        image = Path(offline_image).expanduser().resolve()
        if not image.is_dir():
            raise ToolkitError(f"Offline image mount directory does not exist: {image}")
        args = [f"/Image:{image}", "/Remove-Package", f"/PackageName:{name}"]
    return dism(*args, timeout=60 * 60).stdout.strip()


def extract_msu_cabs(package: str | Path, destination: str | Path) -> list[Path]:
    """Extract CAB payloads from an MSU to an existing empty folder."""
    require_windows()
    msu = validate_update(package)
    if msu.suffix.lower() != ".msu":
        raise ToolkitError("CAB extraction expects an .msu package.")
    out = Path(destination).expanduser().resolve()
    if not out.is_dir():
        raise ToolkitError(f"Destination directory does not exist: {out}")
    if any(out.iterdir()):
        raise ToolkitError("Destination directory must be empty; refusing to overwrite files.")
    run_command(["expand.exe", "-F:*.cab", str(msu), str(out)], timeout=15 * 60)
    return sorted(p for p in out.glob("*.cab") if p.name.lower() != "wsusscan.cab")
