# Changelog

Notable changes for the WinToolkit Python port. For implementation details and testing notes, see the versioned release notes.

## v0.5.0 — 2026-12-18

- Expanded the opt-in Windows customization catalog to 200+ entries.
- Added Release/Debug selection at startup and a Settings tab with Auto/Light/Dark themes and saved preferences.
- Fixed startup mode selection so its dialog is visible rather than appearing to hang before the main window.
- Improved Dark mode styling for classic Tkinter widgets, including the customization canvas and text-entry controls; replaced bright white backgrounds with gray/dark palette colors.
- Updated the README and release notes to document the dark-mode behavior and current setup steps.
- Kept Windows customization changes targeted at mounted offline images, with registry hive backups and compatibility checks.

### Testing notes

The source includes unit tests and a GitHub Actions workflow. Do not treat a build as verified until the latest workflow run completes successfully. Windows image servicing should be tested against disposable images with backups retained.

