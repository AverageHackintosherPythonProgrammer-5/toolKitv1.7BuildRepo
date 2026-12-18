# C# to Python porting notes

The Python code is a behavioral migration of selected WinToolkit workflows. It does not try to translate WinForms widgets or native Windows servicing engines line-by-line. The original C# project remains intact on `main`; the Python work is isolated on `python-port`.

| C# source | Migrated Python area | Current parity |
| --- | --- | --- |
| `cMain.cs` | `windows.py`, `utilities.py` | Common process, platform, file hashing, file comparison, search, size formatting, directory copy/move and path helpers. WinForms-only helpers and product-key extraction are not ported. |
| `cMount.cs` | `images.py`, `wim_ops.py` | DISM-based image info, mount/unmount, export, split, SWM export and metadata. Legacy ImageX-specific fallbacks and RunOnce remount recovery are not ported. |
| `frmWIMManager.cs` | `images.py`, `wim_ops.py` | Core image servicing operations. The old interactive image list and background worker UI are replaced by CLI/GUI calls. |
| `frmDrvInstaller.cs` | `drivers.py` | Driver inventory, device inventory, live PnPUtil installation/removal, and offline DISM injection. |
| `frmUpdInstaller.cs` | `updates.py`, `components.py` | Install/remove MSU/CAB packages, MSU CAB extraction, package inventory and feature/package operations. Legacy metadata parsing and supersedence analysis are not yet ported. |
| `frmMSUtoCAB.cs` | `updates.py` | Extract CAB files from MSU containers. |
| `frmISO.cs` | `iso.py`, `maintenance.py` | ISO creation via ADK Oscdimg and ISO mount/dismount via PowerShell. Date stamping, EI.cfg generation and custom boot editing remain unported. |
| `cComponents.cs` | `components.py` | Package/feature inventory and explicit DISM feature/package changes. The original large component-removal rule set is not ported yet. |
| `cReg.cs`-style operations | `registry.py` | Offline hive query and value edits with a binary backup snapshot before writes. Not a replacement for the full original registry helper set. |
| `frmWIMSplitter.cs`, `frmWIMMerger.cs` | `wim_ops.py` | WIM split and SWM-index export to a regular WIM. |

## Intentional differences

- Windows servicing is delegated to DISM/PnPUtil/PowerShell/ADK tools already installed on the host.
- Commands avoid shell-string execution and validate paths before invoking native tools.
- The CLI never chooses commit versus discard for image unmounts.
- Destructive driver/package/feature/registry actions require explicit confirmation.
- Existing output files and mount-directory contents are never silently overwritten or deleted.
- A native Windows test environment is still required to verify DISM/ADK/PnPUtil behavior against real disposable images.
