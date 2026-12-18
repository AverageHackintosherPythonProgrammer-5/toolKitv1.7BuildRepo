"""Windows command helpers used by the WinToolkit Python port.

This module deliberately wraps native Windows utilities instead of trying to
reimplement DISM's image servicing engine in Python.
"""
from __future__ import annotations

import ctypes
import os
import platform
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence


class ToolkitError(RuntimeError):
    """An expected, user-facing toolkit error."""


@dataclass(frozen=True)
class CommandResult:
    argv: tuple[str, ...]
    returncode: int
    stdout: str
    stderr: str


def is_windows() -> bool:
    return os.name == "nt"


def is_admin() -> bool:
    if not is_windows():
        return False
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except (AttributeError, OSError):
        return False


def require_windows() -> None:
    if not is_windows():
        raise ToolkitError("This operation is available on Windows only.")


def run_command(
    argv: Sequence[str],
    *,
    timeout: int | None = None,
    check: bool = True,
) -> CommandResult:
    """Run a native command without shell expansion and capture its output."""
    if not argv:
        raise ValueError("argv cannot be empty")
    try:
        proc = subprocess.run(
            [str(part) for part in argv],
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
            timeout=timeout,
            shell=False,
            check=False,
        )
    except FileNotFoundError as exc:
        raise ToolkitError(f"Required command was not found: {argv[0]}") from exc
    except subprocess.TimeoutExpired as exc:
        raise ToolkitError(f"Command timed out: {argv[0]}") from exc

    result = CommandResult(tuple(str(part) for part in argv), proc.returncode,
                           proc.stdout, proc.stderr)
    if check and proc.returncode:
        details = (proc.stderr or proc.stdout).strip()
        raise ToolkitError(
            f"{argv[0]} exited with code {proc.returncode}"
            + (f":\n{details}" if details else "")
        )
    return result


def find_dism() -> str:
    require_windows()
    candidates = [
        Path(os.environ.get("WINDIR", r"C:\Windows")) / "System32" / "dism.exe",
        Path(os.environ.get("WINDIR", r"C:\Windows")) / "Sysnative" / "dism.exe",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    found = shutil.which("dism.exe") or shutil.which("dism")
    if found:
        return found
    raise ToolkitError("DISM was not found. Check that this is a supported Windows installation.")


def dism(*arguments: str, timeout: int | None = None) -> CommandResult:
    return run_command([find_dism(), *arguments], timeout=timeout)


def system_summary() -> dict[str, str | bool]:
    return {
        "os": platform.platform(),
        "windows": is_windows(),
        "python": platform.python_version(),
        "architecture": platform.machine(),
        "administrator": is_admin(),
        "dism": shutil.which("dism.exe") or (
            str(Path(os.environ.get("WINDIR", r"C:\Windows")) / "System32" / "dism.exe")
            if is_windows() else "not applicable"
        ),
    }
