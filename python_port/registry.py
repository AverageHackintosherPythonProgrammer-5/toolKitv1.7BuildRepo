"""Offline registry hive helpers with binary backups before write operations."""
from __future__ import annotations

import contextlib
import uuid
from pathlib import Path
from typing import Iterator

from .windows import ToolkitError, is_admin, require_windows, run_command


def _require_admin() -> None:
    require_windows()
    if not is_admin():
        raise ToolkitError("Offline registry operations require an elevated terminal.")


def _reg(*args: str, check: bool = True) -> str:
    return run_command(["reg.exe", *args], timeout=120, check=check).stdout.strip()


@contextlib.contextmanager
def loaded_hive(hive_file: str | Path) -> Iterator[str]:
    """Load a recognized offline Windows hive under a unique HKLM subkey."""
    _require_admin()
    hive = Path(hive_file).expanduser().resolve()
    if not hive.is_file():
        raise ToolkitError(f"Registry hive file does not exist: {hive}")
    if hive.name.lower() not in {"software", "system", "default", "sam", "security"}:
        raise ToolkitError("Only recognized offline Windows registry hive filenames are accepted.")
    mount = f"WTK_{uuid.uuid4().hex[:8].upper()}"
    _reg("load", f"HKLM\\{mount}", str(hive))
    try:
        yield f"HKLM\\{mount}"
    finally:
        _reg("unload", f"HKLM\\{mount}", check=False)


def _mounted_key(root: str, subkey: str) -> str:
    key = subkey.strip("\\/")
    if any(part in {"..", "."} for part in key.replace("/", "\\").split("\\")):
        raise ToolkitError("Registry subkey cannot contain relative path segments.")
    if any(ch in key for ch in "\r\n\0"):
        raise ToolkitError("Invalid registry subkey.")
    return root + (f"\\{key}" if key else "")


def query_offline_hive(hive_file: str | Path, subkey: str = "") -> str:
    with loaded_hive(hive_file) as root:
        return _reg("query", _mounted_key(root, subkey))


def _backup_hive(root: str, backup_file: str | Path) -> Path:
    backup = Path(backup_file).expanduser().resolve()
    if backup.exists() or not backup.parent.is_dir() or backup.suffix.lower() != ".hiv":
        raise ToolkitError("Backup must be a new .hiv file in an existing directory.")
    # reg save captures a consistent binary hive snapshot, including recovery
    # performed by reg load, unlike exporting a partial .reg text representation.
    _reg("save", root, str(backup), "/y")
    return backup


def set_offline_value(hive_file: str | Path, subkey: str, value_name: str,
                      value_data: str, *, value_type: str = "REG_SZ",
                      backup_file: str | Path, confirmed: bool = False) -> str:
    if not confirmed:
        raise ToolkitError("Registry writes require the explicit --yes confirmation flag.")
    allowed = {"REG_SZ", "REG_EXPAND_SZ", "REG_DWORD", "REG_QWORD", "REG_MULTI_SZ"}
    if value_type.upper() not in allowed:
        raise ToolkitError(f"Unsupported registry type: {value_type}")
    if not value_name or any(ch in value_name for ch in "\r\n\0"):
        raise ToolkitError("A valid registry value name is required.")
    with loaded_hive(hive_file) as root:
        backup = _backup_hive(root, backup_file)
        _reg("add", _mounted_key(root, subkey), "/v", value_name,
             "/t", value_type.upper(), "/d", value_data, "/f")
    return f"Registry value updated. Binary hive backup saved to {backup}"


def delete_offline_value(hive_file: str | Path, subkey: str, value_name: str,
                         *, backup_file: str | Path,
                         confirmed: bool = False) -> str:
    if not confirmed:
        raise ToolkitError("Registry writes require the explicit --yes confirmation flag.")
    if not value_name or any(ch in value_name for ch in "\r\n\0"):
        raise ToolkitError("A valid registry value name is required.")
    with loaded_hive(hive_file) as root:
        backup = _backup_hive(root, backup_file)
        _reg("delete", _mounted_key(root, subkey), "/v", value_name, "/f")
    return f"Registry value deleted. Binary hive backup saved to {backup}"
