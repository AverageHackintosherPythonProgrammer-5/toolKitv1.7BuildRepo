# WinToolkit Python v0.5.0

A Python-based Windows image-servicing and maintenance toolkit. This is the minimal runtime source package; it excludes the original C# project and development-only files.

## Easiest setup (Windows 10/11)

**You don't need Git or Visual Studio.**

1. Download this branch as a ZIP: [Download WinToolkit Python v0.5.0](https://github.com/AverageHackintosherPythonProgrammer-5/toolKitv1.7BuildRepo/archive/refs/heads/release-v0.5.0.zip).
2. Right-click the ZIP and choose **Extract All**.
3. Open the extracted folder. You should see `Install-and-Run.bat` and `pyproject.toml` together.
4. Double-click `Install-and-Run.bat`. It installs the package and starts the GUI. The GUI now includes a **Customize Windows** tab with 200+ selectable offline-image customizations, optional Windows 7 logon JPG, Release/Debug startup choice, theme auto-detection and saved GUI settings, and a START button that turns green on success, yellow when options are skipped, or red on error.

If Windows reports that Python is missing, install Python 3.10 or newer from [python.org](https://www.python.org/downloads/windows/). Keep the Python launcher and Tcl/Tk options enabled during installation. Then double-click the batch file again.

**Important:** Run `Install-and-Run.bat` from the extracted project root—the folder containing `pyproject.toml`. Do not run `pip install .` from inside the `python_port` subfolder.

## Manual setup (PowerShell)

Open PowerShell in the extracted root folder and run:

```powershell
py -3 -m pip install .
py -3 -m python_port gui
```

To use the CLI instead of the GUI:

```powershell
py -3 -m python_port --help
```

After a successful installation, the console commands are also available:

```powershell
wintoolkit-py --help
wintoolkit-py-gui
```

If a console command is not found, the Python module commands above do not depend on the Scripts directory being on your PATH.

## Requirements

- Windows 10 or Windows 11.
- Python 3.10 or newer.
- Administrator rights for many servicing operations.
- Microsoft's Windows ADK Deployment Tools (Oscdimg) only for ISO creation.

No third-party Python runtime dependencies are declared. DISM, PnPUtil, and other Windows-native tools are provided by Windows, not bundled here.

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

This is still a work in progress. Some legacy WinToolkit features have not been ported. Test on disposable images and keep backups. Some operations require an elevated PowerShell session.

## License

GPL-3.0. See [LICENSE](LICENSE).


## Customization tab (v0.5.0)

Select a mounted Windows image root (the folder containing `Windows\\System32\\config`), tick only the changes you want, optionally choose a Windows 7 logon `.jpg`, choose choose the startup Release/Debug dialog, set Auto/Light/Dark theme in Settings, and press **START**. Registry hives are backed up under `WinToolkit-Backups` before changes. The Windows 7 logon JPG must be 256 KiB or smaller; the feature is skipped if the target is not identified as Windows 7. Some choices are restrictive (such as disabling Task Manager or Registry Editor), so only select them intentionally.


## More details

- [v0.5.0 release notes](RELEASE_NOTES_v0.5.0.md)
- [Customization research sources](CUSTOMIZATION_SOURCES.md)
- [GitHub Actions build](https://github.com/AverageHackintosherPythonProgrammer-5/toolKitv1.7BuildRepo/actions)
