<div align="center">

# WinToolkit

### Original C# toolkit + Python continuation

A Windows image servicing and deployment toolkit. The original WinToolkit v1 C# project is preserved in this repository, and a modular Python implementation is being built alongside it.

[![Python Port](https://img.shields.io/badge/Python%20port-0.3.0-blue)](python_port/)
[![License](https://img.shields.io/badge/license-GPL--3.0--or--later-green)](LICENSE)
[![CI](https://github.com/AverageHackintosherPythonProgrammer-5/toolKitv1.7BuildRepo/actions/workflows/python-port.yml/badge.svg?branch=python-port)](https://github.com/AverageHackintosherPythonProgrammer-5/toolKitv1.7BuildRepo/actions/workflows/python-port.yml)

</div>

## What is here?

- **Original WinToolkit v1:** the existing C# source and project files.
- **WinToolkit Python:** a Python 3.10+ port with a command-line interface and a Tkinter desktop UI.
- **Migration notes:** a mapping of original C# areas to the Python modules and the remaining gaps.

## Python port

The Python port currently covers WIM/ESD/SWM inspection and servicing, driver inventory and injection, MSU/CAB update handling, optional Windows feature/package servicing, ISO creation and mounting, offline registry inspection/editing, unattended answer-file generation/import, and shared file utilities.

It uses Windows' own DISM, PnPUtil, PowerShell, and (for ISO creation) Oscdimg from the Windows ADK. It does not bundle Microsoft's servicing tools.

### Quick start

From the repository root, on Windows with Python 3.10 or newer:

```powershell
py -3 -m pip install .
wintoolkit-py --help
wintoolkit-py-gui
```

On the first application launch, WinToolkit checks its prerequisites and installs missing Python packaging tools. It offers Microsoft's ADK Deployment Tools if Oscdimg is missing; non-interactive CLI runs defer that optional prompt until the GUI opens. The installer is downloaded from Microsoft, its Authenticode signature is validated, and UAC approval is requested for installation.

To check again later:

```powershell
wintoolkit-py setup --check-only
wintoolkit-py setup --install-adk
wintoolkit-py setup --skip-adk
```

Or run from source without installing:

```powershell
py -3 -m python_port --help
py -3 -m python_port gui
```

Start with [the Python port README](python_port/README.md) for setup, commands, and examples. See [PORTING_NOTES.md](python_port/PORTING_NOTES.md) for what has been migrated and what has not.

## Compatibility and safety

The Python implementation is a modernized port, not a byte-for-byte translation or a complete replacement for every legacy form. Some old workflows remain unported. The Windows ADK Deployment Tools are optional and only needed for ISO creation. The Windows PE add-on and Visual Studio C++ Build Tools are not installed; this Python port has no compiled third-party extensions.

The project uses explicit confirmation for destructive operations, never silently commits/discards a mounted image, and refuses to overwrite existing image/ISO output files by default. Unattended answer files can contain plaintext passwords; protect them and remove them from installation media after setup.

## Testing

The Python branch includes Windows CI for syntax compilation, unit tests, CLI startup, prerequisite detection, package installation, and GUI module import. Passing CI does not replace testing real DISM operations against disposable Windows images.

## License

The original repository is licensed under GNU GPL v3. The Python continuation is intended to remain GPL-3.0-or-later. See [LICENSE](LICENSE).
