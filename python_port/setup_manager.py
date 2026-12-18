"""First-run prerequisite checks and optional Microsoft ADK setup.

The Python application itself has no third-party runtime dependencies. This
module prepares Python packaging tools and can install the ADK Deployment Tools
used by the ISO builder. Windows servicing utilities (DISM, PnPUtil, PowerShell,
Expand) are part of Windows and are detected, not downloaded from third parties.
"""
from __future__ import annotations

import importlib.metadata
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from . import __version__
from .windows import ToolkitError, is_admin, is_windows, run_command


# Microsoft Learn lists this as the September 2026 ADK release, supporting
# current supported Windows 10/11 versions. Link ID is Microsoft's official
# download link for adksetup.exe.
ADK_SETUP_URL = "https://go.microsoft.com/fwlink/?linkid=2289980"
ADK_FEATURES = ("OptionId.DeploymentTools",)
ADK_INSTALL_ARGUMENTS = ("/quiet", "/features", *ADK_FEATURES)
MIN_PYTHON = (3, 10)
MIN_SETUPTOOLS = (68, 0)


@dataclass(frozen=True)
class Prerequisite:
    name: str
    available: bool
    required: bool
    detail: str


def _command_path(name: str) -> str | None:
    return shutil.which(name) or shutil.which(name + ".exe")


def _package_version(name: str) -> tuple[int, ...] | None:
    try:
        raw = importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None
    numbers: list[int] = []
    for part in raw.split("."):
        digits = "".join(ch for ch in part if ch.isdigit())
        if not digits:
            break
        numbers.append(int(digits))
    return tuple(numbers)


def state_file() -> Path:
    base = os.environ.get("LOCALAPPDATA")
    if base:
        return Path(base) / "WinToolkitPython" / "bootstrap.json"
    return Path.home() / ".wintoolkit-python" / "bootstrap.json"


def load_state(path: Path | None = None) -> dict[str, Any]:
    file_path = path or state_file()
    try:
        value = json.loads(file_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return value if isinstance(value, dict) else {}


def save_state(values: dict[str, Any], path: Path | None = None) -> None:
    file_path = path or state_file()
    file_path.parent.mkdir(parents=True, exist_ok=True)
    temp = file_path.with_suffix(".tmp")
    temp.write_text(json.dumps(values, indent=2) + "\n", encoding="utf-8")
    os.replace(temp, file_path)


def detect_prerequisites() -> list[Prerequisite]:
    """Detect Python/build tools and the Windows utilities used by the port."""
    python_ok = sys.version_info >= MIN_PYTHON
    is_win = is_windows()
    items = [
        Prerequisite(
            "Python 3.10+",
            python_ok,
            True,
            f"Detected Python {platform.python_version()}",
        ),
        Prerequisite(
            "pip",
            importlib.util.find_spec("pip") is not None,
            True,
            "Python package installer",
        ),
        Prerequisite(
            "setuptools 68+",
            (_package_version("setuptools") or ()) >= MIN_SETUPTOOLS,
            True,
            "Required to build/install the Python project",
        ),
        Prerequisite(
            "wheel",
            _package_version("wheel") is not None,
            True,
            "Python wheel packaging support",
        ),
        Prerequisite(
            "Tkinter",
            importlib.util.find_spec("tkinter") is not None,
            False,
            "Desktop interface support; CLI can still run without it",
        ),
    ]
    windows_tools = (
        ("DISM", ("dism", "dism.exe"), True, "WIM/ESD servicing"),
        ("PnPUtil", ("pnputil", "pnputil.exe"), True, "Driver inventory and installation"),
        ("PowerShell", ("powershell", "powershell.exe", "pwsh"), True, "ISO mount/dismount and Windows scripting"),
        ("Expand", ("expand", "expand.exe"), False, "Extract CAB payloads from MSU packages"),
        ("Oscdimg (Windows ADK)", ("oscdimg", "oscdimg.exe"), False, "Create ISO images"),
    )
    if is_win:
        for label, names, required, detail in windows_tools:
            found = next((_command_path(name) for name in names if _command_path(name)), None)
            if label == "Oscdimg (Windows ADK)" and not found:
                try:
                    from .iso import find_oscdimg
                    found = find_oscdimg()
                except ToolkitError:
                    found = None
            items.append(Prerequisite(label, bool(found), required, found or detail))
    else:
        for label, _, required, detail in windows_tools:
            items.append(Prerequisite(label, False, required, "Windows only: " + detail))
    return items


def _powershell_quote(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def verify_microsoft_signature(executable: Path) -> None:
    """Reject installers without a valid Authenticode signature from Microsoft."""
    if not is_windows():
        raise ToolkitError("Authenticode validation is only available on Windows.")
    powershell = _command_path("powershell") or _command_path("pwsh")
    if not powershell:
        raise ToolkitError("PowerShell is required to validate the Microsoft installer signature.")
    script = (
        "$sig = Get-AuthenticodeSignature -LiteralPath "
        + _powershell_quote(str(executable))
        + "; if ($sig.Status -ne 'Valid' -or "
        + "$sig.SignerCertificate.Subject -notmatch 'Microsoft Corporation') { "
        + "Write-Error ('Invalid or non-Microsoft signature: ' + $sig.Status); exit 23 }; "
        + "Write-Output $sig.SignerCertificate.Subject"
    )
    result = run_command([powershell, "-NoProfile", "-NonInteractive", "-Command", script],
                         timeout=90)
    if "Microsoft Corporation" not in result.stdout:
        raise ToolkitError("The downloaded ADK setup did not pass Microsoft publisher validation.")


def download_adk_setup(destination_dir: Path | None = None) -> Path:
    """Download the official ADK bootstrapper and verify its Microsoft signature."""
    if not is_windows():
        raise ToolkitError("The Windows ADK can only be installed on Windows.")
    target_dir = destination_dir or (Path(tempfile.gettempdir()) / "WinToolkitPython" / "installers")
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "adksetup.exe"
    request = urllib.request.Request(
        ADK_SETUP_URL,
        headers={"User-Agent": f"WinToolkit-Python/{__version__}"},
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            final_host = (response.geturl().split("/", 3)[2]).lower()
            if not (final_host == "microsoft.com" or final_host.endswith(".microsoft.com")):
                raise ToolkitError(f"ADK download redirected to an unexpected host: {final_host}")
            with target.open("wb") as output:
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    output.write(chunk)
    except ToolkitError:
        raise
    except Exception as exc:
        target.unlink(missing_ok=True)
        raise ToolkitError(f"Could not download the official Microsoft ADK setup: {exc}") from exc
    if target.stat().st_size < 100_000:
        target.unlink(missing_ok=True)
        raise ToolkitError("The ADK download is unexpectedly small; refusing to run it.")
    try:
        verify_microsoft_signature(target)
    except Exception:
        target.unlink(missing_ok=True)
        raise
    return target


def install_adk_deployment_tools(installer: Path | None = None) -> str:
    """Install only the ADK Deployment Tools, using UAC when elevation is needed."""
    if not is_windows():
        raise ToolkitError("The Windows ADK can only be installed on Windows.")
    setup = installer or download_adk_setup()
    if not setup.is_file():
        raise ToolkitError(f"ADK setup executable does not exist: {setup}")
    verify_microsoft_signature(setup)

    if is_admin():
        result = run_command([str(setup), *ADK_INSTALL_ARGUMENTS], timeout=3 * 60 * 60,
                             check=False)
    else:
        powershell = _command_path("powershell") or _command_path("pwsh")
        if not powershell:
            raise ToolkitError("PowerShell is required to request administrator approval for ADK setup.")
        args_array = ", ".join(_powershell_quote(arg) for arg in ADK_INSTALL_ARGUMENTS)
        script = (
            "$p = Start-Process -FilePath " + _powershell_quote(str(setup))
            + " -ArgumentList @(" + args_array + ") -Verb RunAs -Wait -PassThru; "
            + "exit $p.ExitCode"
        )
        result = run_command([powershell, "-NoProfile", "-NonInteractive", "-Command", script],
                             timeout=3 * 60 * 60, check=False)

    if result.returncode != 0:
        raise ToolkitError(
            "Windows ADK setup did not complete successfully "
            f"(exit code {result.returncode}). Approve the UAC prompt and try again."
        )
    try:
        from .iso import find_oscdimg
        executable = find_oscdimg()
    except ToolkitError as exc:
        raise ToolkitError(
            "The ADK installer returned success, but oscdimg.exe was not found. "
            "Check the ADK install options and PATH."
        ) from exc
    return f"Windows ADK Deployment Tools installed. Oscdimg: {executable}"


def ensure_python_build_tools() -> list[str]:
    """Ensure pip, setuptools>=68 and wheel are available to this interpreter."""
    actions: list[str] = []
    if importlib.util.find_spec("pip") is None:
        if importlib.util.find_spec("ensurepip") is None:
            raise ToolkitError(
                "pip is missing and this Python build does not include ensurepip. "
                "Install Python from https://www.python.org/downloads/windows/ with pip enabled."
            )
        result = run_command([sys.executable, "-m", "ensurepip", "--upgrade"],
                             timeout=10 * 60, check=False)
        if result.returncode:
            raise ToolkitError("Could not bootstrap pip: " + (result.stderr or result.stdout))
        actions.append("Bootstrapped pip with ensurepip.")

    need_setuptools = (_package_version("setuptools") or ()) < MIN_SETUPTOOLS
    need_wheel = _package_version("wheel") is None
    if need_setuptools or need_wheel:
        packages: list[str] = []
        if need_setuptools:
            packages.append("setuptools>=68")
        if need_wheel:
            packages.append("wheel")
        command = [sys.executable, "-m", "pip", "install", "--upgrade",
                   "--disable-pip-version-check"]
        if sys.prefix == sys.base_prefix:
            command.append("--user")
        command.extend(packages)
        result = run_command(command, timeout=30 * 60, check=False)
        if result.returncode:
            details = (result.stderr or result.stdout).strip()
            raise ToolkitError("Could not install Python build tools: " + details)
        actions.append("Installed " + ", ".join(packages) + ".")
    if not actions:
        actions.append("Python packaging tools are already installed.")
    return actions


def render_report(items: list[Prerequisite]) -> str:
    lines = ["WinToolkit Python prerequisite check:"]
    for item in items:
        state = "OK" if item.available else ("MISSING" if item.required else "OPTIONAL")
        lines.append(f"  [{state}] {item.name} — {item.detail}")
    return "\n".join(lines)


def run_setup(*, parent: Any = None, install_adk: bool | None = None,
              check_only: bool = False) -> str:
    """Run the setup process. None for install_adk means ask the user."""
    items = detect_prerequisites()
    if sys.version_info < MIN_PYTHON:
        raise ToolkitError(
            f"Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]}+ is required; "
            f"this interpreter is {platform.python_version()}."
        )

    if check_only:
        return render_report(items)

    build_actions = ensure_python_build_tools()
    report = render_report(detect_prerequisites())
    adk = next((item for item in detect_prerequisites()
                if item.name == "Oscdimg (Windows ADK)"), None)
    if is_windows() and adk and not adk.available:
        should_install = install_adk
        if should_install is None and parent is not None:
            from tkinter import messagebox
            should_install = messagebox.askyesno(
                "Install Windows deployment tools?",
                "WinToolkit can install Microsoft's Windows ADK Deployment Tools now.\n\n"
                "These provide Oscdimg for creating ISO files. Only Deployment Tools are selected; "
                "the Windows PE add-on and unrelated ADK components are not installed.\n\n"
                "The official Microsoft setup will be downloaded, its digital signature checked, "
                "and Windows may ask for administrator approval.",
                parent=parent,
            )
        elif should_install is None:
            if sys.stdin.isatty():
                answer = input("Install Microsoft Windows ADK Deployment Tools for ISO creation? [y/N] ")
                should_install = answer.strip().lower() in {"y", "yes"}
            else:
                should_install = False
        if should_install:
            build_actions.append(install_adk_deployment_tools())
        else:
            build_actions.append(
                "Skipped optional Windows ADK Deployment Tools. ISO creation needs Oscdimg."
            )

    final_items = detect_prerequisites()
    missing_required = [item.name for item in final_items if item.required and not item.available]
    if missing_required:
        build_actions.append("Required Windows components missing: " + ", ".join(missing_required))
    return "\n".join(build_actions) + "\n\n" + render_report(final_items)


def run_first_start_setup(parent: Any = None) -> str | None:
    """Run once per user, deferring the optional ADK prompt in non-interactive shells."""
    state = load_state()
    needs_gui_prompt = parent is not None and state.get("adk_prompt_deferred", False)
    if state.get("first_run_setup_version") == __version__ and not needs_gui_prompt:
        return None

    deferred = False
    if parent is None and is_windows() and not sys.stdin.isatty():
        adk = next((item for item in detect_prerequisites()
                    if item.name == "Oscdimg (Windows ADK)"), None)
        deferred = bool(adk and not adk.available)

    result = run_setup(parent=parent)
    state["first_run_setup_version"] = __version__
    state["adk_prompt_deferred"] = deferred
    state["last_setup_result"] = result
    save_state(state)
    return result
