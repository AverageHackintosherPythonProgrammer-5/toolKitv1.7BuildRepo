# WinToolkit Python v0.4.1

## What's new

- Added a **Customize Windows** GUI tab for mounted/offline Windows images.
- Added 35 selectable customization options across Explorer behavior, AutoPlay, recent-item history, system restrictions, Windows 10+ suggestions and Spotlight, selected privacy policies, Cortana/web search policy, and Windows Error Reporting.
- Added optional Windows 7 logon background replacement using a JPG/JPEG from the user's PC. The image is installed as `Windows\\System32\\oobe\\info\\backgrounds\\backgroundDefault.jpg`, and the offline SOFTWARE hive's `OEMBackground` DWORD is enabled.
- Enforced the Windows 7 wallpaper size limit of 256 KiB and skip the wallpaper if the target image version cannot safely be identified as Windows 7.
- Added Normal (default) and Debug/verbose run modes.
- Added a single START button for the checked options. It is green on success, yellow when one or more options are skipped, and red when an error occurs.
- Added automatic backups of modified offline registry hives under `WinToolkit-Backups`; an existing logon wallpaper is copied aside before replacement.
- Added version/build compatibility checks for newer Windows policy options.
- Updated the README, package version, launcher batch file, and GitHub Actions artifact naming.

## Notes before testing

- This is source code for testing, not a prebuilt standalone EXE.
- Customizations require Windows, an elevated process, and a **mounted offline image**. The feature is designed not to edit the currently running Windows installation.
- Select only the changes you actually want. Some options intentionally restrict tools such as Task Manager, Registry Editor, Control Panel, Run, or shutdown UI.
- Registry backups are created before edits, but test on a disposable Windows image first. We have not run these operations against a real image in this repository session.
- The Windows 7 wallpaper feature expects a JPG/JPEG at or below 256 KiB. Resolution-matched wallpaper variants are not generated; Windows uses `backgroundDefault.jpg` as the fallback.
- GitHub Actions is configured to build the wheel and source archive. Check the Actions page for the actual result; this commit is not a claim that CI already passed.
