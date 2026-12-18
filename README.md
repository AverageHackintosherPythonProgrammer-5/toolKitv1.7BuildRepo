<div align="center">

# WinToolkit

### Python Edition — v0.3.0

A Windows image-servicing and maintenance toolkit, with the original WinToolkit v1 C# project preserved alongside the Python continuation.

[![Release](https://img.shields.io/badge/release-v0.3.0-blue)](https://github.com/AverageHackintosherPythonProgrammer-5/toolKitv1.7BuildRepo/tree/release-v0.3.0)
[![License](https://img.shields.io/badge/license-GPL--3.0-green)](LICENSE)
[![CI](https://github.com/AverageHackintosherPythonProgrammer-5/toolKitv1.7BuildRepo/actions/workflows/python-port.yml/badge.svg?branch=release-v0.3.0)](https://github.com/AverageHackintosherPythonProgrammer-5/toolKitv1.7BuildRepo/actions/workflows/python-port.yml)

</div>

## About this release

**WinToolkit Python 0.3.0** is the first release-preparation snapshot of the Python port, including first-run prerequisite checks and an optional installer flow for Microsoft's ADK Deployment Tools. It is not yet a full feature-for-feature replacement for every legacy WinToolkit form.

This repository keeps the original C# source available. The Python implementation lives in `python_port/`.

## Features

- Inspect, mount, unmount, export and edit WIM/ESD image metadata.
- Split WIM images into SWM parts and export an SWM index to a standalone WIM.
- Inspect devices and drivers, install/remove live drivers, and inject drivers into offline images.
- Install/remove MSU and CAB update packages and extract CAB payloads from MSU files.
- Inspect Windows packages and optional features, with guarded servicing operations.
- Mount/dismount ISO files and create ISO images using Oscdimg.
- Inspect and edit offline registry hives after creating a binary hive backup.
- Generate and import unattended answer files.
- Hash and compare files, search directories, and use common file utilities.
- Run a first-start setup check for Python packaging tools and required Windows utilities.

## Requirements

- Windows 10 or Windows 11, 64-bit recommended.
- Python 3.10 or newer.
- Windows DISM, PnPUtil, and PowerShell for the relevant operations.
- Windows ADK Deployment Tools (Oscdimg) for ISO creation only.
- Administrator elevation for many image-servicing, driver, component and registry operations.

There are no third-party Python runtime dependencies. The first-start manager checks for `pip`, `setuptools` and `wheel`, and can offer to install **only** the ADK Deployment Tools if Oscdimg is missing. The ADK installer download is checked for a valid Microsoft Authenticode signature before launch. The Windows PE add-on and Visual Studio C++ Build Tools are not installed.

## Install and run

From the repository root in PowerShell:

```powershell
py -3 -m pip install .
wintoolkit-py --help
wintoolkit-py-gui
```

Run directly from source without installing the package:

```powershell
py -3 -m python_port --help
py -3 -m python_port gui
```

Check prerequisites or retry the optional ADK setup:

```powershell
wintoolkit-py setup --check-only
wintoolkit-py setup --install-adk
wintoolkit-py setup --skip-adk
```

See [python_port/README.md](python_port/README.md) for more commands and examples.

## Release files and notes

- [Release notes for v0.3.0](RELEASE_NOTES_v0.3.0.md)
- [Changelog](CHANGELOG.md)
- [Porting notes and known gaps](python_port/PORTING_NOTES.md)
- [GitHub releases](https://github.com/AverageHackintosherPythonProgrammer-5/toolKitv1.7BuildRepo/releases)

Once a version tag is published, GitHub can generate source archives for that tag. The release-preparation branch currently contains the full v0.3.0 source and release notes. This release does not include a bundled Windows ADK installer or a prebuilt executable; the setup manager downloads the ADK installer from Microsoft when the user chooses that optional component.

## Compatibility and safety notes

This is a work in progress. Some advanced legacy workflows remain unported, including the complete component-removal catalogue, USB preparation, Addon Maker, language-pack conversion, and some older ImageX/recovery workflows. Read the porting notes before relying on a workflow that matters to you.

The toolkit delegates servicing to Windows-native tools. Passing automated tests does not mean every operation has been validated against every Windows image. Test on disposable images and keep backups. The tool asks for explicit choices for destructive operations and avoids silently overwriting existing outputs.

Unattended answer files may contain plaintext passwords. Store them securely and remove them from installation media when no longer needed.

## License

The repository's license file contains the GNU General Public License, version 3. See [LICENSE](LICENSE) for the full terms. The original C# project and Python continuation are distributed under the repository's GPLv3 licensing. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for notes about external tools and dependencies.
