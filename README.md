# WinToolkit Python v0.3.0 — Runtime Source

This is the **minimal Python source package** for running the WinToolkit Python port. It excludes the original C# project, Visual Studio workspace files, and development-only tests.

## Requirements
- Windows 10 or Windows 11
- Python 3.10 or newer
- Administrator rights for many Windows servicing operations
- Microsoft Windows ADK Deployment Tools only if you need ISO creation

## Install
Open PowerShell in this folder and run:

```powershell
py -3 -m pip install .
wintoolkit-py --help
wintoolkit-py-gui
```

To run directly from source:

```powershell
py -3 -m python_port --help
py -3 -m python_port gui
```

The project uses the Python standard library; no third-party runtime packages are declared. Windows-native tools such as DISM and PnPUtil are provided by Windows, not bundled here.

See `python_port/README.md` for usage examples and `LICENSE` for the GPL-3.0 terms.
