# WinToolkit Python v0.5.0

A Python-based Windows image-servicing and maintenance toolkit. This branch contains the Python runtime source package; it excludes the original C# project and development-only files.

## Quick start (Windows 10/11)

**No Git or Visual Studio required.**

1. Download the [v0.5.0 source ZIP](https://github.com/AverageHackintosherPythonProgrammer-5/toolKitv1.7BuildRepo/archive/refs/heads/release-v0.5.0.zip).
2. Extract the ZIP.
3. Open the extracted project root. It should contain `Install-and-Run.bat` and `pyproject.toml`.
4. Double-click `Install-and-Run.bat`. It installs the package and starts the GUI.

The GUI includes a **Customize Windows** tab with 200+ selectable offline-image customizations, an optional Windows 7 logon JPG, a Release/Debug startup choice, saved settings, and Auto/Light/Dark themes. In Dark mode, classic Tkinter widgets—including the customization canvas and text inputs—are also recolored to use gray/dark backgrounds instead of bright white.

If Python is missing, install Python 3.10 or newer from [python.org](https://www.python.org/downloads/windows/). Keep the Python launcher and Tcl/Tk options enabled.

**Important:** Run `Install-and-Run.bat` from the extracted project root—the folder containing `pyproject.toml`. Do not run `pip install .` from inside `python_port`.

## Manual setup (PowerShell)

From the extracted project root:

```powershell
py -3 -m pip install .
py -3 -m python_port gui
```

CLI help:

```powershell
py -3 -m python_port --help
```

After installation, these console commands are also available:

```powershell
wintoolkit-py --help
wintoolkit-py-gui
```

If a console command is not found, use the module commands above; they do not depend on the Scripts directory being on PATH.

## Requirements

- Windows 10 or Windows 11.
- Python 3.10 or newer.
- Administrator rights for many servicing operations.
- Microsoft Windows ADK Deployment Tools (Oscdimg) only for ISO creation.

No third-party Python runtime dependencies are declared. DISM, PnPUtil and other Windows-native utilities come from Windows and are not bundled.

## Features

- Inspect, mount, unmount, export and edit WIM/ESD image metadata.
- Split WIM images into SWM parts and export SWM indexes to WIM.
- Inspect devices and drivers, install/remove live drivers, and inject drivers into offline images.
- Install/remove MSU and CAB update packages.
- Inspect Windows packages and optional features.
- Mount/dismount ISO files and create ISO images with Oscdimg.
- Inspect and edit offline registry hives after creating a backup.
- Generate and import unattended answer files.
- Hash and compare files, search directories, and use common file utilities.
- Choose from 200+ opt-in offline Windows customizations, with conservative compatibility checks.
- Configure GUI appearance and preferences; settings are saved under `%APPDATA%\\WinToolkit\\settings.json`.

## Customization tab

Select a mounted Windows image root (the folder containing `Windows\\System32\\config`), tick only the changes you want, optionally choose a Windows 7 logon `.jpg`, and press **START**. Registry hives are backed up under `WinToolkit-Backups` before changes. The Windows 7 logon JPG must be 256 KiB or smaller; this option is skipped if the target is not identified as Windows 7.

Choose the startup **Release/Debug** mode and set **Auto/Light/Dark** under Settings. Dark mode uses gray-toned panels and recolors classic Tk widgets as well as themed controls. Some customization choices are restrictive (for example, disabling Task Manager or Registry Editor), so select them intentionally.

## Status and safety

This project is a work in progress. Some legacy WinToolkit features have not been ported. Test against disposable images and keep backups. The customization engine works on a selected mounted **offline** Windows image; it is not intended to silently modify the running Windows installation. Some operations require an elevated PowerShell session.

## License

GPL-3.0. See [LICENSE](LICENSE).

## More details

- [Changelog](CHANGELOG.md)
- [v0.5.0 release notes](RELEASE_NOTES_v0.5.0.md)
- [Changelog](CHANGELOG.md)
- [Customization research sources](CUSTOMIZATION_SOURCES.md)
- [GitHub Actions build](https://github.com/AverageHackintosherPythonProgrammer-5/toolKitv1.7BuildRepo/actions)
