# WinToolkit Python v0.3.0

**Release date:** 2026-12-18  
**Status:** Early Python port / source release

## What's included

- Modular Python CLI and Tkinter desktop interface.
- Windows image servicing, WIM/SWM operations, driver management, update handling, package/feature operations, ISO helpers, offline registry tools, unattended answer files, and file utilities.
- First-start prerequisite checks for Python packaging tools and Windows utilities.
- Optional Microsoft Windows ADK Deployment Tools installation when Oscdimg is missing.
- Authenticode signature validation before the ADK installer is launched.
- Setup commands for checking requirements, retrying ADK installation, or skipping it.
- Unit tests and Windows CI checks for the package, CLI, setup manager, and GUI module import.

## Install

On Windows with Python 3.10 or newer, open PowerShell in the repository folder:

```powershell
py -3 -m pip install .
wintoolkit-py --help
wintoolkit-py-gui
```

For the prerequisite report:

```powershell
wintoolkit-py setup --check-only
```

Oscdimg from the Windows ADK is only needed when creating ISO images. The setup flow offers to install the ADK Deployment Tools component if required; it does not install the Windows PE add-on or unrelated ADK features.

## Compatibility and known gaps

This is an early port, not a complete replacement for the original C# application. The complete component-removal catalogue, USB preparation, Addon Maker, language-pack conversion, and some legacy ImageX/recovery flows remain unported. Real servicing operations should be tested against disposable images before use on important media.

The automated tests passed for the release-preparation commit. CI checks do not substitute for validating all DISM, driver, registry, and ADK workflows on real Windows installations.

## Licensing

The repository includes the full GNU GPL version 3 text in `LICENSE`. Review it before redistributing modified builds. External Windows tools, including DISM, PnPUtil, PowerShell, and the optional Windows ADK, are supplied and licensed by Microsoft; they are not bundled with this source release.

See [CHANGELOG.md](CHANGELOG.md), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), and [python_port/PORTING_NOTES.md](python_port/PORTING_NOTES.md).
