# WinToolkit Python

A Python-based continuation of the WinToolkit v1 project. This is a **port**, not a line-for-line rewrite: the original C# project remains available as the behavioral reference, while Windows-specific operations are being moved into small Python modules.

## Current scope

- Windows environment and DISM detection
- List Windows image indexes in WIM/ESD files
- Mount, unmount, and export images through Microsoft's DISM tooling
- Inspect and mount ISO images using Windows PowerShell
- Driver package inventory and staged-driver listing
- Component inventory groundwork (read-only first; removal is intentionally not automated yet)
- CLI with clear command output and checked subprocess calls

The first release focuses on getting the command layer reliable before adding a GUI. It uses the Windows tools already present on supported Windows installations instead of bundling DISM or redistributing Windows components.

## Requirements

- Windows 10 or Windows 11
- Python 3.10+
- DISM (included with supported Windows installations)
- Administrator terminal for image mounting, driver operations, and other system-level actions

No third-party Python packages are required for the current CLI.

## Run

From the repository root:

```powershell
py -3.11 -m python_port --help
py -3.11 -m python_port system
py -3.11 -m python_port image-info "D:\sources\install.wim"
py -3.11 -m python_port drivers
```

Mounting or modifying images requires an elevated PowerShell/Terminal. The CLI will not silently elevate itself.

## Design notes

- External commands are passed as argument arrays, not shell-interpolated strings.
- Commands that change the system are explicit and report the exact action.
- Image mount directories must be empty and are never automatically deleted.
- Unmounting with discard is an explicit option; changes are not discarded by default.
- Component removal and unattended image modification will be implemented only after the read-only inventory and image workflow are tested.

## Source and license

The original repository is licensed under GNU GPL v3. This port is intended to remain GPL-3.0-or-later; see the repository's `LICENSE`. Original C# source remains the reference for feature parity.
