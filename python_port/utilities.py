"""File and path utilities ported from the original WinToolkit core."""
from __future__ import annotations

import filecmp
import hashlib
import os
import shutil
import stat
from pathlib import Path
from typing import Iterator

from .windows import ToolkitError


def file_hash(path: str | Path, algorithm: str = "sha256") -> str:
    file_path = Path(path).expanduser()
    if not file_path.is_file():
        raise ToolkitError(f"File does not exist: {file_path}")
    if algorithm.lower() not in {"sha256", "sha1", "md5"}:
        raise ToolkitError("Supported hash algorithms are sha256, sha1, and md5.")
    digest = hashlib.new(algorithm.lower())
    with file_path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def format_bytes(size: int, *, precision: int = 2) -> str:
    if size < 0:
        raise ValueError("size cannot be negative")
    units = ("B", "KB", "MB", "GB", "TB", "PB")
    value = float(size)
    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.{precision}f} {unit}"
        value /= 1024
    return f"{value:.{precision}f} PB"


def files_equal(first: str | Path, second: str | Path) -> bool:
    a, b = Path(first).expanduser(), Path(second).expanduser()
    if not a.is_file() or not b.is_file():
        raise ToolkitError("Both paths must be existing files.")
    return filecmp.cmp(a, b, shallow=False)


def search_files(root: str | Path, pattern: str = "*", *,
                 recursive: bool = True) -> Iterator[Path]:
    base = Path(root).expanduser()
    if not base.is_dir():
        raise ToolkitError(f"Search directory does not exist: {base}")
    matches = base.rglob(pattern) if recursive else base.glob(pattern)
    for path in matches:
        try:
            if path.is_file():
                yield path
        except OSError:
            continue


def clear_readonly(path: str | Path, *, recursive: bool = False) -> int:
    """Remove the read-only bit from a file or tree; returns the count changed."""
    target = Path(path).expanduser()
    if not target.exists():
        raise ToolkitError(f"Path does not exist: {target}")
    candidates = [target]
    if recursive and target.is_dir():
        candidates.extend(p for p in target.rglob("*"))
    changed = 0
    for item in candidates:
        try:
            mode = item.stat().st_mode
            if not mode & stat.S_IWUSR:
                item.chmod(mode | stat.S_IWUSR)
                changed += 1
        except OSError as exc:
            raise ToolkitError(f"Could not change file attributes for {item}: {exc}") from exc
    return changed


def copy_directory(source: str | Path, destination: str | Path) -> Path:
    src = Path(source).expanduser().resolve()
    dst = Path(destination).expanduser().resolve()
    if not src.is_dir():
        raise ToolkitError(f"Source directory does not exist: {src}")
    if dst.exists():
        raise ToolkitError(f"Destination already exists; refusing to overwrite: {dst}")
    if dst == src or src in dst.parents:
        raise ToolkitError("Destination cannot be the source directory or inside it.")
    if not dst.parent.is_dir():
        raise ToolkitError(f"Destination parent does not exist: {dst.parent}")
    shutil.copytree(src, dst, symlinks=True)
    return dst


def move_directory(source: str | Path, destination: str | Path) -> Path:
    src = Path(source).expanduser().resolve()
    dst = Path(destination).expanduser().resolve()
    if not src.is_dir():
        raise ToolkitError(f"Source directory does not exist: {src}")
    if dst.exists():
        raise ToolkitError(f"Destination already exists; refusing to overwrite: {dst}")
    if dst == src or src in dst.parents:
        raise ToolkitError("Destination cannot be the source directory or inside it.")
    if not dst.parent.is_dir():
        raise ToolkitError(f"Destination parent does not exist: {dst.parent}")
    shutil.move(str(src), str(dst))
    return dst


def is_network_path(path: str | Path) -> bool:
    raw = os.fspath(path)
    if os.name == "nt":
        return raw.startswith("\\\\") or raw.startswith("//")
    return raw.startswith("//") or raw.startswith("/net/")


def largest_drive() -> tuple[str, int]:
    """Return the accessible drive with the largest free space."""
    candidates: list[tuple[str, int]] = []
    if os.name == "nt":
        import string
        for letter in string.ascii_uppercase:
            drive = f"{letter}:\\"
            if os.path.exists(drive):
                try:
                    candidates.append((drive, shutil.disk_usage(drive).free))
                except OSError:
                    continue
    else:
        candidates.append(("/", shutil.disk_usage("/").free))
    if not candidates:
        raise ToolkitError("No accessible drives were found.")
    return max(candidates, key=lambda item: item[1])
