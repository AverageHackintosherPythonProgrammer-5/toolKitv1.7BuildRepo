"""Read-only Windows maintenance and inventory commands."""
from __future__ import annotations

from .windows import ToolkitError, is_windows, run_command


def _windows_only() -> None:
    if not is_windows():
        raise ToolkitError("This operation is available on Windows only.")


def packages(*, online: bool = True) -> str:
    """List Windows packages through DISM; does not remove anything."""
    _windows_only()
    target = "/Online" if online else None
    args = ["/English"]
    if target:
        args.append(target)
    args.append("/Get-Packages")
    return run_command(["dism.exe", *args], timeout=60 * 10).stdout.strip()


def features(*, online: bool = True) -> str:
    """List Windows optional features through DISM."""
    _windows_only()
    args = ["/English"]
    if online:
        args.append("/Online")
    args.append("/Get-Features")
    return run_command(["dism.exe", *args], timeout=60 * 10).stdout.strip()


def volumes() -> str:
    """List volumes using PowerShell's built-in storage cmdlets."""
    _windows_only()
    script = (
        "Get-Volume | Select-Object DriveLetter,FileSystemLabel,FileSystem,"
        "DriveType,HealthStatus,Size,SizeRemaining | Format-Table -AutoSize"
    )
    return run_command([
        "powershell.exe", "-NoProfile", "-NonInteractive",
        "-ExecutionPolicy", "Bypass", "-Command", script,
    ], timeout=60).stdout.strip()


def iso_mount(path: str) -> str:
    """Mount an ISO through PowerShell; returns the assigned drive letter."""
    _windows_only()
    from pathlib import Path

    iso = Path(path).expanduser().resolve()
    if not iso.is_file() or iso.suffix.lower() != ".iso":
        raise ToolkitError(f"ISO file does not exist or is not an ISO: {iso}")
    # Use a literal path in a PowerShell single-quoted string.
    escaped = str(iso).replace("'", "''")
    script = (
        f"$img = Mount-DiskImage -ImagePath '{escaped}' -PassThru; "
        "$vol = $img | Get-Volume; "
        "if ($vol.DriveLetter) { $vol.DriveLetter } "
        "else { throw 'Mounted ISO has no drive letter.' }"
    )
    result = run_command([
        "powershell.exe", "-NoProfile", "-NonInteractive",
        "-ExecutionPolicy", "Bypass", "-Command", script,
    ], timeout=120)
    return result.stdout.strip()


def iso_dismount(path: str) -> str:
    """Dismount an ISO through PowerShell."""
    _windows_only()
    from pathlib import Path

    iso = Path(path).expanduser().resolve()
    if not iso.is_file() or iso.suffix.lower() != ".iso":
        raise ToolkitError(f"ISO file does not exist or is not an ISO: {iso}")
    escaped = str(iso).replace("'", "''")
    script = f"Dismount-DiskImage -ImagePath '{escaped}'"
    result = run_command([
        "powershell.exe", "-NoProfile", "-NonInteractive",
        "-ExecutionPolicy", "Bypass", "-Command", script,
    ], timeout=120)
    return result.stdout.strip() or "ISO dismounted."
