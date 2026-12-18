"""ISO creation helpers using Windows ADK Oscdimg."""
from __future__ import annotations

import os
import shutil
from pathlib import Path

from .windows import ToolkitError, is_windows, run_command


def find_oscdimg() -> str:
    if not is_windows():
        raise ToolkitError("ISO creation is available on Windows only.")
    found = shutil.which("oscdimg.exe") or shutil.which("oscdimg")
    if found:
        return found
    roots = [
        Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")),
        Path(os.environ.get("ProgramFiles", r"C:\Program Files")),
    ]
    relative = Path("Windows Kits") / "10" / "Assessment and Deployment Kit" / "Deployment Tools"
    for root in roots:
        for architecture in ("amd64", "x86"):
            candidate = root / relative / architecture / "Oscdimg" / "oscdimg.exe"
            if candidate.is_file():
                return str(candidate)
    raise ToolkitError(
        "oscdimg.exe was not found. Install the Windows ADK Deployment Tools "
        "or add the Oscdimg folder to PATH."
    )


def create_iso(source_dir: str | Path, output_iso: str | Path, *,
               volume_label: str = "WINTOOLKIT",
               bios_boot: str | Path | None = None,
               efi_boot: str | Path | None = None) -> str:
    """Create an ISO from a folder, optionally with BIOS and UEFI boot entries."""
    source = Path(source_dir).expanduser().resolve()
    target = Path(output_iso).expanduser().resolve()
    if not source.is_dir():
        raise ToolkitError(f"ISO source folder does not exist: {source}")
    if target.suffix.lower() != ".iso" or target.exists() or not target.parent.is_dir():
        raise ToolkitError("Output must be a new .iso file in an existing directory.")
    label = volume_label.strip()
    invalid = ('\\', '"', '/', ':', '*', '?', '<', '>', '|')
    if not label or len(label) > 32 or any(c in label for c in invalid):
        raise ToolkitError("Volume label must be 1-32 characters and contain no ISO-invalid characters.")
    if bool(bios_boot) != bool(efi_boot):
        raise ToolkitError("Provide both BIOS and EFI boot image paths, or neither.")
    args = ["-m", "-o", "-u2", "-udfver102", f"-l{label}"]
    if bios_boot and efi_boot:
        bios = Path(bios_boot).expanduser().resolve()
        efi = Path(efi_boot).expanduser().resolve()
        relative_boot = []
        for boot in (bios, efi):
            if not boot.is_file():
                raise ToolkitError(f"Boot image file does not exist: {boot}")
            try:
                relative = boot.relative_to(source)
            except ValueError as exc:
                raise ToolkitError("BIOS and EFI boot files must be inside the source folder.") from exc
            relative_text = str(relative)
            if " " in relative_text:
                raise ToolkitError("Oscdimg boot-file paths cannot contain spaces; move the boot files to space-free subfolders.")
            relative_boot.append(relative_text)
        args.append(f"-bootdata:2#p0,e,b{relative_boot[0]}#pEF,e,b{relative_boot[1]}")
    args.extend([str(source), str(target)])
    return run_command([find_oscdimg(), *args], timeout=60 * 60).stdout.strip()
