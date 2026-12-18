# WinToolkit Python v0.5.0

## Highlights

- Expanded the Windows customization catalog from 35 to **200+ selectable entries** spanning Explorer and shell behavior, privacy policy, Windows search, consumer content, Windows Update, OneDrive, Microsoft Store, app permissions, Windows Installer, diagnostics, Defender policy defaults, desktop preferences and more.
- Added an explicit **Release / Debug** dialog before the main GUI appears. Debug mode adds startup diagnostics; Release is quieter.
- Added a **Settings** tab with Auto / Light / Dark appearance, output-panel visibility, confirmation preference, compact layout, UI scale and default customization mode.
- Auto theme reads AppsUseLightTheme from the current user's Windows personalization settings. If reading the setting fails, the GUI defaults to Light.
- Settings are saved in the current user's %APPDATA%\\WinToolkit\\settings.json.
- Added a catalog test requiring at least 200 unique IDs and retained the Windows build compatibility checks.

## GUI appearance follow-up

- Fixed Dark mode coverage for classic Tkinter widgets that were keeping white backgrounds, especially the customization canvas and entry/text controls.
- Applied the selected palette after the main GUI widgets are created, so the classic controls inherit the right colors too.
- Dark-mode panels now use a softer charcoal gray (`#2b3036`); Light mode is unchanged.

## Research and source policy

The expanded policy list is based primarily on Microsoft Learn's Policy CSP and ADMX policy documentation. Each item is opt-in; the GUI does not apply all options automatically. Registry policies can have edition/build requirements, and some deliberately restrictive options can hide system tools, limit app permissions, or change update behavior. Review the label before selecting it.

The project does not claim that every registry value is supported by every Windows edition or build. Version guards are conservative, and offline-image testing is still required. See CUSTOMIZATION_SOURCES.md for the research starting points.

## Latest UI fix

- Dark mode now applies its palette after the main GUI is constructed, including classic Tkinter Canvas and Entry widgets, plus Text/Listbox foreground and cursor colors. Panel backgrounds use a softer gray (`#2b3036`) to reduce bright white areas. Light mode is unchanged.

## Important testing notes

- The customization engine still requires Windows, elevation and a mounted **offline** Windows image.
- Registry hives are backed up before writes. Test with a disposable image and keep the backup folder.
- This is source code, not a standalone EXE. The GitHub Actions build must complete successfully before treating the wheel/source archive as verified.
- No Windows servicing operation has been run against the user's machine from this repository session.
