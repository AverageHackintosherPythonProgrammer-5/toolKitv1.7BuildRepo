# WinToolkit Python

A Python continuation of the original WinToolkit v1 project. The C# project remains in the repository as the reference implementation; this folder contains a modular Python port of its Windows servicing workflows.

The current Python version is **0.5.0**. It includes a command-line interface and an early Tkinter desktop interface. This is a featureful development port, not yet a complete replacement for every WinToolkit form.

## Main features ported so far

| Original toolkit area | Python implementation |
| --- | --- |
| WIM manager | Image info, mount, commit/discard unmount, export, metadata editing |
| WIM split/merge | Split WIM to SWM parts and export an SWM index to a standalone WIM |
| Driver installer | Driver inventory, device inventory, live driver install/removal, offline driver injection |
| Update installer | Install/remove MSU and CAB packages, extract CAB payloads from MSU |
| Component remover groundwork | Package/feature inventory, enable/disable optional features, guarded package removal |
| ISO tools | Mount/dismount ISO and create ISO through Windows ADK Oscdimg |
| Registry tools | Inspect offline hives; edit values only after saving a binary hive backup |
| Core helpers | File hashing/comparison, directory search/copy/move, size formatting and path helpers |

The GUI exposes image, driver, update, component, ISO, unattended setup and offline registry inspection tasks. v0.5.0 expands the Customize Windows tab to 200+ selectable policy and preference customizations, optional Windows 7 OEM logon wallpaper, Release/Debug startup selection, Auto/Light/Dark themes, and saved GUI preferences, and a single START action. Registry hives are backed up before applying selected tweaks. Unsupported or version-incompatible options are reported as skipped.

## Requirements

- Windows 10 or Windows 11 (64-bit recommended).
- Python 3.10 or newer.
- DISM and PnPUtil, included with Windows.
- Windows PowerShell for ISO mounting.
- Windows ADK **Deployment Tools** (Oscdimg) for ISO creation. The GUI opens first, then asks whether to download and install this component if it is missing.
- An elevated PowerShell/Terminal for image mounting, image writes, driver installation/removal, component changes and offline registry operations.

No third-party runtime Python packages are required. The desktop interface uses the Python standard-library Tkinter package. The startup manager checks Python packaging tools (pip, setuptools and wheel), plus the Windows utilities used by the toolkit. It offers to download and install only the ADK Deployment Tools when Oscdimg is missing.

## Install

From the repository root:

```powershell
py -3 -m pip install .
```

Or run directly without installing:

```powershell
py -3 -m python_port --help
```

## First launch and setup

On the first desktop launch, WinToolkit opens the full GUI before starting first-run setup. If Oscdimg is missing, an ADK confirmation dialog appears over the visible window. If pip, setuptools 68+ or wheel are missing, it installs them for the current Python interpreter. If Oscdimg is missing, an interactive terminal asks whether to download the official Microsoft Windows ADK setup and install **Deployment Tools only**. The GUI prompt is no longer launched before the main window is initialized. The download is checked for a valid Microsoft Authenticode signature before the installer is started. Windows may show a UAC prompt.

The ADK is optional for most functions; it is needed for ISO creation. The Windows PE add-on, Visual Studio C++ Build Tools and unrelated ADK components are not installed. The Python port has no compiled third-party extensions.

You can re-run the check at any time:

```powershell
wintoolkit-py setup --check-only
wintoolkit-py setup --install-adk
wintoolkit-py setup --skip-adk
```

Use `--install-adk` to retry after skipping the first-run prompt. Setup downloads the official September 2026 ADK deployment-tools installer, which Microsoft lists as supporting supported Windows 10 and Windows 11 releases. The installer selects `OptionId.DeploymentTools` only.

## Launch

Desktop interface:

```powershell
py -3 -m python_port gui
```

Command line:

```powershell
py -3 -m python_port system
py -3 -m python_port image-info "D:\sources\install.wim"
py -3 -m python_port drivers
py -3 -m python_port devices
py -3 -m python_port packages
py -3 -m python_port features
py -3 -m python_port volumes
```

## Image servicing examples

Create the mount directory first; the toolkit will not erase or empty it for you.

```powershell
mkdir C:\WIMMount
py -3 -m python_port mount "D:\sources\install.wim" 1 C:\WIMMount
py -3 -m python_port image-info "D:\sources\install.wim" --index 1
py -3 -m python_port image-set "D:\sources\install.wim" 1 --name "Windows 10 Pro"
py -3 -m python_port export "D:\sources\install.wim" 1 "D:\output\install-clean.wim"
py -3 -m python_port unmount C:\WIMMount --commit
```

To throw away the changes made to a mounted image, use `--discard` instead of `--commit`. The CLI requires one of these choices; it never guesses which action you intended.

Split a WIM for FAT32 media:

```powershell
py -3 -m python_port split "D:\sources\install.wim" "D:\output\install.swm" --part-size-mb 3800
```

Export one index from a split set into a new WIM:

```powershell
py -3 -m python_port merge-swm "D:\sources\install.swm" "D:\output\install.wim" 1
```

## Drivers and updates

```powershell
py -3 -m python_port driver-add "D:\Drivers\Network"
py -3 -m python_port driver-add "D:\Drivers\Network" --image C:\WIMMount
py -3 -m python_port driver-remove oem42.inf --yes

py -3 -m python_port update-install "D:\Updates\windows-update.msu"
py -3 -m python_port update-install "D:\Updates\update.cab" --image C:\WIMMount
py -3 -m python_port update-extract "D:\Updates\windows-update.msu" "D:\Updates\Extracted"
py -3 -m python_port update-remove "Package_for_KB123456~31bf3856ad364e35~amd64~~10.0.1.0" --yes
```

Published driver names and package identities must be the exact values reported by PnPUtil or DISM. Removal commands require `--yes`.

## Components and optional features

```powershell
py -3 -m python_port packages
py -3 -m python_port features
py -3 -m python_port feature-enable NetFx3 --yes
py -3 -m python_port feature-disable SomeFeature --image C:\WIMMount --yes
py -3 -m python_port package-remove "Exact-Package-Identity" --image C:\WIMMount --yes
```

Be careful with package and feature changes. Removing servicing packages can make an image unserviceable or remove functionality required by Windows.



## Unattended answer files

The port includes a generator based on the original unattended creator. Start with the example JSON configuration, adjust it, and generate an `Autounattend.xml`:

```powershell
py -3 -m python_port unattend-create python_port\unattend.example.json D:\output\Autounattend.xml
```

Existing answer files can be imported into editable JSON settings with `unattend-import`. The desktop interface also has an **Unattended** tab for common setup settings. Advanced local account and password fields are available through JSON. **Windows Setup answer files can contain plaintext passwords.** Store the file securely and remove it from the USB/DVD after installation. The generator refuses to overwrite an existing XML file unless `--overwrite` is supplied.

## ISO creation

ISO creation requires `oscdimg.exe` from the Windows ADK Deployment Tools. A data ISO can be created without boot files:

```powershell
py -3 -m python_port iso-create "D:\ISOFiles" "D:\output\custom.iso" --label CUSTOM
```

For a BIOS + UEFI bootable ISO, supply both boot image files and keep them inside the source directory:

```powershell
py -3 -m python_port iso-create "D:\ISOFiles" "D:\output\bootable.iso" --label CUSTOM --bios-boot "D:\ISOFiles\boot\etfsboot.com" --efi-boot "D:\ISOFiles\efi\microsoft\boot\efisys.bin"
```

## Offline registry

Read a hive:

```powershell
py -3 -m python_port registry-query "D:\WIMMount\Windows\System32\config\SOFTWARE" "Microsoft\Windows NT\CurrentVersion"
```

A registry write saves a binary `.hiv` snapshot before changing the hive:

```powershell
py -3 -m python_port registry-set "D:\WIMMount\Windows\System32\config\SOFTWARE" "Microsoft\Windows NT\CurrentVersion" EditionID Professional --backup "D:\backup\SOFTWARE-before.hiv" --yes
```

Treat offline hive edits as advanced operations. Keep the backup until the image has been checked and boots successfully.

## Safety and implementation notes

- External tools are launched with argument arrays and `shell=False`; input is not interpolated into a shell command.
- The toolkit does not silently elevate itself.
- Mount directories must already exist and be empty.
- WIM/ESD export destinations and ISO outputs must be new files; existing files are not overwritten.
- Image unmount requires an explicit commit or discard choice.
- Driver removal, package removal, feature changes and registry writes require `--yes`.
- Offline registry edits require a binary backup before writing.
- Unsigned-driver injection is an explicit opt-in and is supported only for offline image servicing.
- No Windows servicing operation has been run against your machine from this repository session.

## Testing

Run the standard-library unit tests from the repository root:

```powershell
py -3 -m unittest discover -s python_port/tests -v
```

The tests cover argument handling, safe subprocess invocation, hashing and basic utility behavior. They do not replace testing DISM operations against disposable Windows images.

## License and source

The original repository contains the GNU General Public License v3. This port is licensed under GPL-3.0. Review the repository's `LICENSE` before redistribution. The original C# source is retained as the feature and behavior reference.
\n\n## Offline customization tab (v0.5.0)\n\nSelect the root of a mounted Windows image (not the live `C:\\Windows` folder unless it is an offline image mounted there). Choose tweaks, optionally select a `.jpg`/`.jpeg` for Windows 7 logon background, then press **START**. The logon image must be at most 256 KiB and is installed as `Windows\\System32\\oobe\\info\\backgrounds\\backgroundDefault.jpg`; the tool enables `OEMBackground` in the offline SOFTWARE hive. A copy of the old wallpaper is retained if present. Hive backups are stored in `WinToolkit-Backups`. Normal mode logs applied actions; Debug/verbose adds extra detail. The START button is green for success, yellow if any selection was skipped, and red on error.\n\nThe 200+ options cover Explorer visibility/behavior, AutoPlay, recent-document behavior, selected system restrictions, Windows 10+ suggestions/Spotlight/privacy policies, Cortana/web search policy, and Windows Error Reporting. Version-specific items are skipped when the target build is older. Some options restrict administrative tools or UI functions and should be selected only when intended. The customization engine requires Windows and an elevated process; it modifies only the selected mounted image.\n