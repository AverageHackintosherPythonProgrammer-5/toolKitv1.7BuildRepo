"""Component inventory and guarded DISM feature/package changes."""
from __future__ import annotations

from pathlib import Path

from .windows import ToolkitError, dism, is_admin, require_windows


def _target(image: str | Path | None) -> str:
    if image is None:
        return "/Online"
    mount = Path(image).expanduser().resolve()
    if not mount.is_dir():
        raise ToolkitError(f"Offline image mount directory does not exist: {mount}")
    return f"/Image:{mount}"


def _require_admin() -> None:
    require_windows()
    if not is_admin():
        raise ToolkitError("Run this operation from an elevated PowerShell or Terminal.")


def list_packages(*, image: str | Path | None = None) -> str:
    require_windows()
    return dism("/English", _target(image), "/Get-Packages").stdout.strip()


def list_features(*, image: str | Path | None = None) -> str:
    require_windows()
    return dism("/English", _target(image), "/Get-Features").stdout.strip()


def change_feature(feature_name: str, *, enable: bool,
                   image: str | Path | None = None,
                   confirmed: bool = False) -> str:
    _require_admin()
    if not confirmed:
        raise ToolkitError("Feature changes require the explicit --yes confirmation flag.")
    name = feature_name.strip()
    if not name or any(c in name for c in "\r\n\0"):
        raise ToolkitError("A valid exact feature name is required.")
    args = [_target(image), "/Enable-Feature" if enable else "/Disable-Feature",
            f"/FeatureName:{name}"]
    if image is None:
        args.append("/NoRestart")
    return dism(*args, timeout=60 * 60).stdout.strip()


def remove_package(package_name: str, *, image: str | Path | None = None,
                   confirmed: bool = False) -> str:
    _require_admin()
    if not confirmed:
        raise ToolkitError("Package removal requires the explicit --yes confirmation flag.")
    name = package_name.strip()
    if not name or any(c in name for c in "\r\n\0"):
        raise ToolkitError("A valid exact package identity is required.")
    args = [_target(image), "/Remove-Package", f"/PackageName:{name}"]
    if image is None:
        args.append("/NoRestart")
    return dism(*args, timeout=60 * 60).stdout.strip()
