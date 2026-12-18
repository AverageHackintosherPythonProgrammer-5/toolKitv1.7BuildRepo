# Changelog

Notable changes for WinToolkit Python are recorded here.

## [0.3.0] - 2026-12-18

### Added
- First-start prerequisite manager for Python, pip, setuptools, wheel, Tkinter, and Windows-native tools.
- Optional Windows ADK Deployment Tools setup when Oscdimg is not found.
- Microsoft Authenticode signature verification for the downloaded ADK installer before it is launched.
- Setup CLI options: `setup --check-only`, `setup --install-adk`, and `setup --skip-adk`.
- A safer GUI launcher with a useful error when Tkinter is unavailable.
- A GUI overview action to check or install prerequisites again.
- Automated setup-manager tests and expanded Windows CI checks.

### Changed
- Version bumped to 0.3.0.
- First-run setup checks are documented in the root and Python-port READMEs.
- Non-interactive CLI startup defers the optional ADK prompt until GUI launch.
- Build metadata explicitly includes setuptools and wheel.

### Notes
- The ADK is optional and is only required for ISO creation through Oscdimg.
- No Visual Studio C++ Build Tools are required by this Python port.
- This release is source-only; it does not ship a compiled executable or Microsoft ADK binaries.
- Several legacy WinToolkit workflows are still not ported. See `python_port/PORTING_NOTES.md`.
