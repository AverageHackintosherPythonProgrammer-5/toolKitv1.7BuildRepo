<div align="center">

# WinToolkit

### Python Edition — v0.3.0

A Windows maintenance and image-servicing toolkit, with a Python-based edition for Windows 10 and Windows 11.

**Want the Python version? You do not need Git or Visual Studio.** Download the ZIP, extract it, and run the setup file.

[Download Python Runtime ZIP](https://github.com/AverageHackintosherPythonProgrammer-5/toolKitv1.7BuildRepo/archive/refs/heads/python-runtime-v0.3.0.zip) · [Python Runtime Files](https://github.com/AverageHackintosherPythonProgrammer-5/toolKitv1.7BuildRepo/tree/python-runtime-v0.3.0)

</div>

## Quick setup (Windows)

### 1. Download the Python version

[**Download WinToolkit Python v0.3.0 (ZIP)**](https://github.com/AverageHackintosherPythonProgrammer-5/toolKitv1.7BuildRepo/archive/refs/heads/python-runtime-v0.3.0.zip)

### 2. Extract the ZIP

In File Explorer, right-click the downloaded ZIP and choose **Extract All**. Open the extracted folder.

Find `Install-and-Run.bat` and `pyproject.toml` in the same folder. **Do not run setup from inside the nested `python_port` folder.**

### 3. Install and launch

Double-click **`Install-and-Run.bat`**. It installs the Python package and opens the GUI.

If Windows says Python is missing, install Python 3.10 or newer from [python.org](https://www.python.org/downloads/windows/). During installation, keep the Python launcher and Tcl/Tk options enabled, then run `Install-and-Run.bat` again.

### Manual setup (optional)

If you prefer PowerShell, open it in the extracted folder containing `pyproject.toml`, then run:

```powershell
py -3 -m pip install .
py -3 -m python_port gui
```

If the command-line interface is what you need, use:

```powershell
py -3 -m python_port --help
```

## What it does

- Inspect, mount, export and service Windows WIM/ESD images.
- Work with drivers and Windows update packages.
- Inspect and edit offline registry hives, with backup precautions.
- Generate and import unattended answer files.
- Perform file checks, hashes and other maintenance tasks.
- Create ISO images when Microsoft's Windows ADK Deployment Tools (Oscdimg) are installed.

## Requirements

- Windows 10 or Windows 11.
- Python 3.10 or newer for the Python edition.
- Administrator permission for some servicing operations.
- Windows ADK Deployment Tools only for ISO creation.

Some features rely on Windows utilities such as DISM and PnPUtil. This is a work in progress, and not every feature from the original C# WinToolkit has been ported. Test on disposable images and keep backups before servicing important systems.

## Source and project notes

- [Python runtime branch](https://github.com/AverageHackintosherPythonProgrammer-5/toolKitv1.7BuildRepo/tree/python-runtime-v0.3.0)
- [Full source / release-preparation branch](https://github.com/AverageHackintosherPythonProgrammer-5/toolKitv1.7BuildRepo/tree/release-v0.3.0)
- [Release notes](https://github.com/AverageHackintosherPythonProgrammer-5/toolKitv1.7BuildRepo/blob/release-v0.3.0/RELEASE_NOTES_v0.3.0.md)
- [Changelog](https://github.com/AverageHackintosherPythonProgrammer-5/toolKitv1.7BuildRepo/blob/release-v0.3.0/CHANGELOG.md)
- [License (GPL-3.0)](https://github.com/AverageHackintosherPythonProgrammer-5/toolKitv1.7BuildRepo/blob/release-v0.3.0/LICENSE)

The Python edition is distributed under GPL-3.0. Review the license and test workflows carefully before using the toolkit on important Windows installations.
