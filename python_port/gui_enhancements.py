"""Small UI layer for launch-mode selection, appearance and persisted preferences."""
from __future__ import annotations

import json
import os
import sys
import tkinter as tk
from tkinter import messagebox, ttk
from pathlib import Path

SETTINGS_PATH = Path(os.environ.get("APPDATA", str(Path.home()))) / "WinToolkit" / "settings.json"
LAUNCH_MODE = "release"
SETTINGS: dict[str, object] = {
    "theme": "Auto",
    "confirm_actions": True,
    "show_output": True,
    "compact_layout": False,
    "ui_scale": 1.0,
    "default_run_mode": "Normal",
}


def load_settings() -> dict[str, object]:
    result = dict(SETTINGS)
    try:
        saved = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
        if isinstance(saved, dict):
            result.update({k: v for k, v in saved.items() if k in result})
    except (OSError, ValueError, TypeError):
        pass
    return result


def save_settings(settings: dict[str, object]) -> None:
    SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS_PATH.write_text(json.dumps(settings, indent=2), encoding="utf-8")


def detect_windows_app_mode() -> str:
    """Return Light/Dark from the Windows AppsUseLightTheme preference; fail open to Light."""
    if sys.platform != "win32":
        return "Light"
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as key:
            value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
        return "Light" if int(value) == 1 else "Dark"
    except (OSError, ValueError, TypeError):
        return "Light"


def choose_launch_mode() -> str:
    """Show a visible Release/Debug choice before opening the main GUI.

    Use the Tk root itself as the dialog. A withdrawn root with a transient
    Toplevel can be hidden behind other windows on some Windows/Tk builds.
    """
    dialog = tk.Tk()
    dialog.title("WinToolkit startup mode")
    dialog.resizable(False, False)
    dialog.configure(padx=24, pady=20)
    result = {"mode": "release"}

    ttk.Label(
        dialog,
        text="How should WinToolkit run?",
        font=("Segoe UI", 12, "bold"),
    ).pack(anchor="w", pady=(0, 6))
    ttk.Label(
        dialog,
        text="Release is quieter. Debug adds verbose diagnostic output.",
        wraplength=340,
    ).pack(anchor="w", pady=(0, 16))

    row = ttk.Frame(dialog)
    row.pack(fill="x")

    def choose(mode: str) -> None:
        result["mode"] = mode
        dialog.quit()
        dialog.destroy()

    ttk.Button(row, text="Release", command=lambda: choose("release")).pack(
        side="left", expand=True, fill="x", padx=(0, 6)
    )
    ttk.Button(row, text="Debug", command=lambda: choose("debug")).pack(
        side="left", expand=True, fill="x", padx=(6, 0)
    )
    dialog.protocol("WM_DELETE_WINDOW", lambda: choose("release"))
    dialog.update_idletasks()
    x = (dialog.winfo_screenwidth() - dialog.winfo_width()) // 2
    y = (dialog.winfo_screenheight() - dialog.winfo_height()) // 2
    dialog.geometry(f"+{x}+{y}")
    dialog.lift()
    dialog.focus_force()
    dialog.mainloop()
    return result["mode"]


def _palette(root: tk.Tk, mode: str) -> None:
    dark = mode == "Dark"
    bg, panel, fg = ("#17191c", "#2b3036", "#f1f3f5") if dark else ("#f4f6f8", "#ffffff", "#20252b")
    muted = "#b8c0ca" if dark else "#59636e"
    accent = "#4f8cff"
    root.configure(background=bg)
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure(".", background=bg, foreground=fg, font=("Segoe UI", 10))
    style.configure("TFrame", background=bg)
    style.configure("TLabel", background=bg, foreground=fg)
    style.configure("Muted.TLabel", background=bg, foreground=muted)
    style.configure("TNotebook", background=bg, borderwidth=0)
    style.configure("TNotebook.Tab", padding=(14, 8), background=panel, foreground=fg)
    style.map("TNotebook.Tab", background=[("selected", accent)], foreground=[("selected", "#ffffff")])
    style.configure("TButton", padding=(10, 6), background=panel, foreground=fg, borderwidth=0)
    style.map("TButton", background=[("active", accent)], foreground=[("active", "#ffffff")])
    style.configure("TEntry", fieldbackground=panel, foreground=fg, insertcolor=fg)
    style.configure("TCheckbutton", background=bg, foreground=fg)
    style.configure("TRadiobutton", background=bg, foreground=fg)
    style.configure("TCombobox", fieldbackground=panel, foreground=fg, background=panel)
    style.configure("Treeview", background=panel, fieldbackground=panel, foreground=fg)
    style.configure("Treeview.Heading", background=bg, foreground=fg)
    root.option_add("*Text.background", panel)
    root.option_add("*Text.foreground", fg)
    root.option_add("*Text.insertBackground", fg)
    root.option_add("*Text.selectBackground", accent)
    root.option_add("*Entry.background", panel)
    root.option_add("*Entry.foreground", fg)


def _walk_apply(widget: tk.Misc, dark: bool) -> None:
    bg = "#17191c" if dark else "#f4f6f8"
    panel = "#2b3036" if dark else "#ffffff"
    fg = "#f1f3f5" if dark else "#20252b"
    try:
        if isinstance(widget, (tk.Frame, tk.LabelFrame)):
            widget.configure(background=bg)
        elif isinstance(widget, tk.Label):
            widget.configure(background=bg, foreground=fg)
        elif isinstance(widget, (tk.Text, tk.Listbox, tk.Canvas)):
            widget.configure(background=panel, foreground=fg)
            if isinstance(widget, (tk.Text, tk.Listbox)):
                widget.configure(insertbackground=fg)
        elif isinstance(widget, tk.Entry):
            widget.configure(background=panel, foreground=fg, insertbackground=fg)
    except tk.TclError:
        pass
    for child in widget.winfo_children():
        _walk_apply(child, dark)


def install() -> None:
    """Install preferences on the existing Tkinter GUI without replacing toolkit actions."""
    from .gui import ToolkitGUI
    original_init = ToolkitGUI.__init__
    original_button = ToolkitGUI._button

    def enhanced_init(self, root: tk.Tk) -> None:
        settings = load_settings()
        mode = str(settings.get("theme", "Auto"))
        if mode == "Auto":
            mode = detect_windows_app_mode()
        try:
            root.tk.call("tk", "scaling", float(settings.get("ui_scale", 1.0)))
        except (tk.TclError, ValueError, TypeError):
            pass
        _palette(root, mode)
        original_init(self, root)
        # Recolor classic Tk widgets too; ttk styles alone leave Canvas and
        # some entry/log surfaces bright white in Dark mode.
        _walk_apply(root, dark=(mode == "Dark"))
        if settings.get("compact_layout"):
            root.geometry("900x650")
        self._wt_settings = settings
        self._wt_theme_mode = mode
        self._wt_theme_var = tk.StringVar(value=str(settings.get("theme", "Auto")))
        self._wt_confirm_var = tk.BooleanVar(value=bool(settings.get("confirm_actions", True)))
        self._wt_output_var = tk.BooleanVar(value=bool(settings.get("show_output", True)))
        self._wt_compact_var = tk.BooleanVar(value=bool(settings.get("compact_layout", False)))
        self._wt_scale_var = tk.StringVar(value=str(settings.get("ui_scale", 1.0)))
        self._wt_default_mode_var = tk.StringVar(value=str(settings.get("default_run_mode", "Normal")))
        if hasattr(self, "custom_debug"):
            self.custom_debug.set("debug" if LAUNCH_MODE == "debug" else "normal")
        self._add_settings_tab()
        self.status.set(f"Ready · {LAUNCH_MODE.title()} mode · {mode} theme")
        self._log(f"WinToolkit {LAUNCH_MODE.title()} mode started. Theme: {mode}.")
        if not self._wt_output_var.get():
            self.output.pack_forget()

    ToolkitGUI.__init__ = enhanced_init

    def preference_aware_button(self, parent, row, text, action, *, confirm=None):
        settings = getattr(self, "_wt_settings", {})
        if not settings.get("confirm_actions", True):
            confirm = None
        return original_button(self, parent, row, text, action, confirm=confirm)

    ToolkitGUI._button = preference_aware_button

    def add_settings_tab(self) -> None:
        frame = self._tab("Settings")
        ttk.Label(frame, text="Appearance & preferences", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(frame, text="These settings are saved to your user profile and apply on the next launch where noted.",
                  wraplength=800, style="Muted.TLabel").pack(anchor="w", pady=(4, 18))
        theme_box = ttk.LabelFrame(frame, text="Theme", padding=12)
        theme_box.pack(fill="x", pady=6)
        ttk.Label(theme_box, text="Application appearance").grid(row=0, column=0, sticky="w", padx=(0, 12), pady=4)
        ttk.Combobox(theme_box, textvariable=self._wt_theme_var,
                     values=("Auto", "Light", "Dark"), state="readonly", width=18).grid(row=0, column=1, sticky="w", pady=4)
        ttk.Label(theme_box, text="Auto follows Windows app mode; if Windows mode cannot be read, Light is used.",
                  style="Muted.TLabel", wraplength=780).grid(row=1, column=0, columnspan=2, sticky="w", pady=(4, 0))
        prefs = ttk.LabelFrame(frame, text="Behavior", padding=12)
        prefs.pack(fill="x", pady=6)
        ttk.Checkbutton(prefs, text="Confirm potentially destructive actions", variable=self._wt_confirm_var).pack(anchor="w", pady=3)
        ttk.Checkbutton(prefs, text="Show the output/log panel", variable=self._wt_output_var).pack(anchor="w", pady=3)
        ttk.Checkbutton(prefs, text="Use a compact layout", variable=self._wt_compact_var).pack(anchor="w", pady=3)
        ttk.Label(prefs, text="Default customization mode").pack(anchor="w", pady=(8, 2))
        ttk.Combobox(prefs, textvariable=self._wt_default_mode_var, values=("Normal", "Debug"),
                     state="readonly", width=18).pack(anchor="w")
        ttk.Label(prefs, text="UI scale (applies on next launch)").pack(anchor="w", pady=(8, 2))
        ttk.Combobox(prefs, textvariable=self._wt_scale_var, values=("0.9", "1.0", "1.1", "1.2", "1.3"),
                     state="readonly", width=18).pack(anchor="w")
        ttk.Button(frame, text="Save settings", command=self._wt_save_settings).pack(anchor="w", pady=14)
        ttk.Label(frame, text=f"Current effective theme: {self._wt_theme_mode}",
                  style="Muted.TLabel").pack(anchor="w", pady=4)

    def save_settings_ui(self) -> None:
        settings = {
            "theme": self._wt_theme_var.get(),
            "confirm_actions": self._wt_confirm_var.get(),
            "show_output": self._wt_output_var.get(),
            "compact_layout": self._wt_compact_var.get(),
            "ui_scale": float(self._wt_scale_var.get()),
            "default_run_mode": self._wt_default_mode_var.get(),
        }
        try:
            save_settings(settings)
            self._wt_settings = settings
            messagebox.showinfo("Settings saved", "Preferences saved. Theme and UI scale are applied on the next launch.",
                                parent=self.root)
            if settings["show_output"] and not self.output.winfo_manager():
                self.output.pack(fill="both", expand=False, padx=10, pady=8)
            elif not settings["show_output"] and self.output.winfo_manager():
                self.output.pack_forget()
        except OSError as exc:
            messagebox.showerror("Could not save settings", str(exc), parent=self.root)

    ToolkitGUI._add_settings_tab = add_settings_tab
    ToolkitGUI._wt_save_settings = save_settings_ui
