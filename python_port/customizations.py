"""Selectable offline Windows image customizations.

These tweaks target a mounted Windows directory, never the currently running OS.
Registry changes are backed up before editing. Unsupported options are reported as skips.
"""
from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from .windows import ToolkitError, is_admin, is_windows
from .extended_tweaks import EXTENDED_ROWS, EXTENDED_LABELS


LOGON_KEY = r"Microsoft\Windows\CurrentVersion\Authentication\LogonUI\Background"
EXPLORER = r"Microsoft\Windows\CurrentVersion\Policies\Explorer"
SYSTEM_POLICIES = r"Microsoft\Windows\CurrentVersion\Policies\System"
CONTENT_DELIVERY = r"Microsoft\Windows\CurrentVersion\ContentDeliveryManager"
PERSONALIZE = r"Policies\Microsoft\Windows\Personalization"
OEM_INFO = r"Microsoft\Windows\CurrentVersion\OEMInformation"
ADVANCED = r"Microsoft\Windows\CurrentVersion\Explorer\Advanced"
DESKTOP = r"Control Panel\Desktop"
THEMES = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"


@dataclass(frozen=True)
class Tweak:
    key: str
    hive: str
    subkey: str
    name: str
    kind: str
    value: str
    minimum_build: int = 7600


# The list is deliberately explicit: no shell commands or arbitrary registry paths
# are accepted from UI input.
TWEAKS: tuple[Tweak, ...] = (
    Tweak("show_file_extensions", "DEFAULT", ADVANCED, "HideFileExt", "REG_DWORD", "0"),
    Tweak("show_hidden_files", "DEFAULT", ADVANCED, "Hidden", "REG_DWORD", "1"),
    Tweak("show_system_files", "DEFAULT", ADVANCED, "ShowSuperHidden", "REG_DWORD", "1"),
    Tweak("launch_folder_windows_separately", "DEFAULT", ADVANCED, "SeparateProcess", "REG_DWORD", "1"),
    Tweak("disable_thumbnail_cache", "DEFAULT", ADVANCED, "DisableThumbnailCache", "REG_DWORD", "1"),
    Tweak("disable_thumbnail_previews", "DEFAULT", ADVANCED, "IconsOnly", "REG_DWORD", "1"),
    Tweak("classic_full_path_title", "DEFAULT", ADVANCED, "FullPath", "REG_DWORD", "1"),
    Tweak("show_drive_letters_first", "DEFAULT", ADVANCED, "ShowDriveLettersFirst", "REG_DWORD", "4"),
    Tweak("disable_search_suggestions", "SOFTWARE", EXPLORER, "DisableSearchBoxSuggestions", "REG_DWORD", "1"),
    Tweak("disable_balloon_tips", "SOFTWARE", EXPLORER, "EnableBalloonTips", "REG_DWORD", "0"),
    Tweak("disable_low_disk_space_checks", "SOFTWARE", EXPLORER, "NoLowDiskSpaceChecks", "REG_DWORD", "1"),
    Tweak("disable_autoplay", "SOFTWARE", r"Microsoft\Windows\CurrentVersion\Policies\Explorer", "NoDriveTypeAutoRun", "REG_DWORD", "255"),
    Tweak("hide_recent_documents", "DEFAULT", r"Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\Explorer", "NoRecentDocsHistory", "REG_DWORD", "1"),
    Tweak("hide_recent_items_menu", "DEFAULT", r"Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\Explorer", "NoRecentDocsMenu", "REG_DWORD", "1"),
    Tweak("disable_personalized_menus", "DEFAULT", r"Software\\Microsoft\\Windows\\CurrentVersion\\Policies\\Explorer", "NoInstrumentation", "REG_DWORD", "1"),
    Tweak("disable_lock_workstation", "SOFTWARE", SYSTEM_POLICIES, "DisableLockWorkstation", "REG_DWORD", "1"),
    Tweak("disable_task_manager", "SOFTWARE", SYSTEM_POLICIES, "DisableTaskMgr", "REG_DWORD", "1"),
    Tweak("disable_registry_tools", "SOFTWARE", SYSTEM_POLICIES, "DisableRegistryTools", "REG_DWORD", "1"),
    Tweak("disable_control_panel", "SOFTWARE", EXPLORER, "NoControlPanel", "REG_DWORD", "1"),
    Tweak("disable_run_dialog", "SOFTWARE", EXPLORER, "NoRun", "REG_DWORD", "1"),
    Tweak("disable_shutdown_ui", "SOFTWARE", EXPLORER, "NoClose", "REG_DWORD", "1"),
    Tweak("disable_windows_tips", "SOFTWARE", CONTENT_DELIVERY, "SoftLandingEnabled", "REG_DWORD", "0", 10240),
    Tweak("disable_consumer_features", "SOFTWARE", CONTENT_DELIVERY, "SystemPaneSuggestionsEnabled", "REG_DWORD", "0", 10240),
    Tweak("disable_silent_app_install", "SOFTWARE", CONTENT_DELIVERY, "SilentInstalledAppsEnabled", "REG_DWORD", "0", 10240),
    Tweak("disable_preinstalled_apps_suggestions", "SOFTWARE", CONTENT_DELIVERY, "PreInstalledAppsEnabled", "REG_DWORD", "0", 10240),
    Tweak("disable_oem_app_suggestions", "SOFTWARE", CONTENT_DELIVERY, "OemPreInstalledAppsEnabled", "REG_DWORD", "0", 10240),
    Tweak("disable_spotlight_features", "SOFTWARE", CONTENT_DELIVERY, "RotatingLockScreenEnabled", "REG_DWORD", "0", 10240),
    Tweak("disable_lock_screen_spotlight", "SOFTWARE", CONTENT_DELIVERY, "RotatingLockScreenOverlayEnabled", "REG_DWORD", "0", 10240),
    Tweak("disable_advertising_id", "SOFTWARE", r"Policies\Microsoft\Windows\AdvertisingInfo", "DisabledByGroupPolicy", "REG_DWORD", "1", 10240),
    Tweak("disable_activity_history", "SOFTWARE", r"Policies\Microsoft\Windows\System", "EnableActivityFeed", "REG_DWORD", "0", 16299),
    Tweak("disable_clipboard_history", "SOFTWARE", r"Policies\Microsoft\Windows\System", "AllowClipboardHistory", "REG_DWORD", "0", 17763),
    Tweak("disable_cloud_clipboard", "SOFTWARE", r"Policies\Microsoft\Windows\System", "AllowCrossDeviceClipboard", "REG_DWORD", "0", 17763),
    Tweak("disable_cortana_policy", "SOFTWARE", r"Policies\Microsoft\Windows\Windows Search", "AllowCortana", "REG_DWORD", "0", 10240),
    Tweak("disable_web_search", "SOFTWARE", r"Policies\Microsoft\Windows\Windows Search", "DisableWebSearch", "REG_DWORD", "1", 10240),
    Tweak("disable_windows_error_reporting", "SOFTWARE", r"Microsoft\Windows\Windows Error Reporting", "Disabled", "REG_DWORD", "1"),
)

# Extend the original v0.4.1 set with the researched policy catalog.
TWEAKS = TWEAKS + tuple(Tweak(*row) for row in EXTENDED_ROWS)


def customization_catalog() -> list[dict[str, str | int]]:
    """Return stable IDs and descriptions for the GUI."""
    labels = {
        "show_file_extensions": "Show file extensions",
        "show_hidden_files": "Show hidden files",
        "show_system_files": "Show protected system files",
        "launch_folder_windows_separately": "Open folder windows in separate processes",
        "disable_thumbnail_cache": "Disable thumbnail caching",
        "disable_thumbnail_previews": "Use icons instead of thumbnail previews",
        "classic_full_path_title": "Show full path in Explorer title bar",
        "show_drive_letters_first": "Show drive letters before drive labels",
        "disable_search_suggestions": "Disable Explorer search suggestions",
        "disable_balloon_tips": "Disable Explorer balloon tips",
        "disable_low_disk_space_checks": "Disable low-disk-space notifications",
        "disable_autoplay": "Disable AutoPlay for all drives",
        "hide_recent_documents": "Do not keep recent document history",
        "hide_recent_items_menu": "Hide Recent Documents menu",
        "disable_personalized_menus": "Disable personalized menus",
        "disable_lock_workstation": "Disable Lock Workstation (restrictive)",
        "disable_task_manager": "Disable Task Manager (restrictive)",
        "disable_registry_tools": "Disable Registry Editor (restrictive)",
        "disable_control_panel": "Disable Control Panel (restrictive)",
        "disable_run_dialog": "Disable Run dialog (restrictive)",
        "disable_shutdown_ui": "Hide shutdown commands (restrictive)",
        "disable_windows_tips": "Disable Windows tips (Windows 10+)",
        "disable_consumer_features": "Disable consumer suggestions (Windows 10+)",
        "disable_silent_app_install": "Disable silent suggested app installs (Windows 10+)",
        "disable_preinstalled_apps_suggestions": "Disable preinstalled app suggestions (Windows 10+)",
        "disable_oem_app_suggestions": "Disable OEM app suggestions (Windows 10+)",
        "disable_spotlight_features": "Disable rotating lock-screen suggestions (Windows 10+)",
        "disable_lock_screen_spotlight": "Disable lock-screen Spotlight overlay (Windows 10+)",
        "disable_advertising_id": "Disable advertising ID policy (Windows 10+)",
        "disable_activity_history": "Disable Activity Feed policy (newer Windows 10+)",
        "disable_clipboard_history": "Disable clipboard history (Windows 10 1809+)",
        "disable_cloud_clipboard": "Disable cloud clipboard sync (Windows 10 1809+)",
        "disable_cortana_policy": "Disable Cortana policy (Windows 10+)",
        "disable_web_search": "Disable web search policy (Windows 10+)",
        "disable_windows_error_reporting": "Disable Windows Error Reporting",
    }
    labels.update(EXTENDED_LABELS)
    return [{"id": t.key, "label": labels[t.key], "minimum_build": t.minimum_build,
             "scope": "Default user" if t.hive == "DEFAULT" else "Machine"}
            for t in TWEAKS]


def _run_reg(*args: str, check: bool = True) -> str:
    result = subprocess.run(["reg.exe", *args], capture_output=True, text=True,
                            encoding="utf-8", errors="replace", shell=False)
    if check and result.returncode:
        raise ToolkitError((result.stderr or result.stdout or "reg.exe failed").strip())
    return (result.stdout or "").strip()


def _load_hive(hive_file: Path, mount_name: str) -> str:
    _run_reg("load", f"HKLM\\{mount_name}", str(hive_file))
    return f"HKLM\\{mount_name}"


def _save_backup(root: str, backup: Path) -> None:
    _run_reg("save", root, str(backup), "/y")


def _add_value(root: str, tweak: Tweak) -> None:
    key = root + "\\" + tweak.subkey
    _run_reg("add", key, "/v", tweak.name, "/t", tweak.kind, "/d", tweak.value, "/f")


def _image_version(software_hive: Path) -> tuple[int | None, str]:
    mount = "WTK_READ_" + datetime.now().strftime("%H%M%S%f")
    root = _load_hive(software_hive, mount)
    try:
        output = _run_reg("query", root + r"\Microsoft\Windows NT\CurrentVersion")
        values: dict[str, str] = {}
        for line in output.splitlines():
            parts = line.strip().split(None, 2)
            if len(parts) == 3:
                values[parts[0].lower()] = parts[2]
        product = values.get("productname", "Unknown Windows")
        build_text = values.get("currentbuildnumber", values.get("currentbuild", "7600"))
        try:
            build = int(build_text)
        except ValueError:
            build = None
        return build, product
    finally:
        _run_reg("unload", root, check=False)


def apply_customizations(image_root: str | Path, selected_ids: list[str],
                         wallpaper: str | Path | None = None,
                         *, debug: bool = False) -> dict[str, object]:
    """Apply selected tweaks to a mounted image; never edit the live host OS."""
    if not is_windows():
        raise ToolkitError("Offline image customization requires Windows and reg.exe.")
    if not is_admin():
        raise ToolkitError("Run WinToolkit from an elevated PowerShell/Terminal to customize images.")
    root_path = Path(image_root).expanduser().resolve()
    windows = root_path / "Windows"
    software = windows / "System32" / "config" / "SOFTWARE"
    default_hive = windows / "System32" / "config" / "DEFAULT"
    oobe = windows / "System32" / "oobe"
    if not windows.is_dir() or not software.is_file():
        raise ToolkitError("Select a mounted Windows image root containing Windows\\System32\\config\\SOFTWARE.")
    if not selected_ids and not wallpaper:
        raise ToolkitError("Select at least one customization or choose a wallpaper.")
    build, product = _image_version(software)
    by_id = {item.key: item for item in TWEAKS}
    unknown = set(selected_ids) - set(by_id)
    if unknown:
        raise ToolkitError("Unknown customization IDs: " + ", ".join(sorted(unknown)))
    results: list[str] = []
    skipped: list[str] = []
    backup_dir = root_path / "WinToolkit-Backups"
    backup_dir.mkdir(exist_ok=True)
    loaded: dict[str, str] = {}
    try:
        needed_hives = {by_id[item].hive for item in selected_ids if item in by_id}
        if wallpaper:
            needed_hives.add("SOFTWARE")
        for hive_name in needed_hives:
            hive_file = software if hive_name == "SOFTWARE" else default_hive
            if not hive_file.is_file():
                skipped.append(f"{hive_name} hive not present; related tweaks skipped.")
                continue
            mount_name = "WTK_" + hive_name + "_" + datetime.now().strftime("%H%M%S%f")
            loaded[hive_name] = _load_hive(hive_file, mount_name)
            backup = backup_dir / f"{hive_name}-before-{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}.hiv"
            _save_backup(loaded[hive_name], backup)
            results.append(f"Backup saved: {backup}")
        for item_id in selected_ids:
            tweak = by_id[item_id]
            if build is not None and build < tweak.minimum_build:
                skipped.append(f"{item_id}: needs Windows build {tweak.minimum_build}+; detected {product} build {build}.")
                continue
            if tweak.hive not in loaded:
                skipped.append(f"{item_id}: {tweak.hive} hive unavailable.")
                continue
            _add_value(loaded[tweak.hive], tweak)
            results.append(f"Applied: {item_id} = {tweak.value}")
            if debug:
                results.append(f"DEBUG: HKLM\\{loaded[tweak.hive].split(chr(92), 1)[-1]}\\{tweak.subkey}\\{tweak.name} ({tweak.kind})")
        if wallpaper:
            source = Path(wallpaper).expanduser().resolve()
            if build is None:
                skipped.append("Windows 7 logon wallpaper skipped: could not identify the target Windows build safely.")
            elif build > 7601:
                skipped.append(f"Windows 7 logon wallpaper skipped: target looks like {product} build {build}, not Windows 7.")
            elif not source.is_file() or source.suffix.lower() not in {".jpg", ".jpeg"}:
                skipped.append("Logon wallpaper skipped: choose an existing JPG/JPEG file.")
            elif source.stat().st_size > 256 * 1024:
                skipped.append("Logon wallpaper skipped: Windows 7 OEM background must be 256 KiB or smaller.")
            elif "SOFTWARE" not in loaded:
                skipped.append("Logon wallpaper skipped: SOFTWARE hive unavailable.")
            else:
                destination_dir = oobe / "info" / "backgrounds"
                destination_dir.mkdir(parents=True, exist_ok=True)
                destination = destination_dir / "backgroundDefault.jpg"
                if destination.exists():
                    backup_image = backup_dir / f"backgroundDefault-before-{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}.jpg"
                    shutil.copy2(destination, backup_image)
                    results.append(f"Previous wallpaper backed up: {backup_image}")
                shutil.copy2(source, destination)
                _run_reg("add", loaded["SOFTWARE"] + "\\" + LOGON_KEY, "/v", "OEMBackground",
                         "/t", "REG_DWORD", "/d", "1", "/f")
                results.append(f"Applied Windows 7 logon wallpaper: {destination}")
                if debug:
                    results.append(f"DEBUG: source={source}; bytes={source.stat().st_size}; OEMBackground=1")
    finally:
        for mount in reversed(list(loaded.values())):
            _run_reg("unload", mount, check=False)
    if skipped:
        results.append("NOTICE: some selected items were skipped as incompatible or unavailable.")
    return {"target": str(root_path), "product": product, "build": build,
            "applied": results, "skipped": skipped, "debug": debug}
