# WinToolkit Python v0.3.1

## What's changed

- Fixed the first-launch flow so the main WinToolkit GUI is created and shown before prerequisite setup starts.
- Moved GUI startup setup out of the CLI pre-launch path. This prevents setup from running before the window exists.
- The optional Microsoft ADK Deployment Tools prompt now appears after the GUI is visible, instead of being hidden behind an invisible startup window.
- Bumped the Python package and application version to 0.3.1.
- Updated the one-click launcher and documentation.

## ADK behavior

The ADK is optional and is used for ISO creation through Oscdimg. If Oscdimg is not found, WinToolkit asks whether to install Microsoft's **Deployment Tools only**. Choosing No should leave the rest of the toolkit available; ISO creation will require Oscdimg later.

## Rebuild

Install Python 3.10+ on Windows, extract the source ZIP, open PowerShell in the folder containing `pyproject.toml`, and run:

```powershell
py -3 -m pip install --upgrade build
py -3 -m build
```

The distributable wheel and source archive are created in the `dist` folder. To install directly from the source tree instead, run `py -3 -m pip install .`.

## Notes

This is a source release, not a standalone executable. Windows servicing features may require an elevated terminal. Test image operations on disposable images and keep backups.
