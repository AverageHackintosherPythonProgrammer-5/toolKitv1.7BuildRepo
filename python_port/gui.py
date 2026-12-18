"""Tkinter front end for WinToolkit Python.

The GUI calls the same tested command-layer functions as the CLI. Long-running
DISM and PnPUtil actions run on a worker thread so the window remains responsive.
"""
from __future__ import annotations

import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
from pathlib import Path
from typing import Callable

from . import __version__
from .components import change_feature, list_features, list_packages, remove_package
from .drivers import add_driver, list_devices, list_driver_packages, remove_driver
from .images import export_image, image_info, list_mounted_images, mount_image, unmount_image
from .iso import create_iso
from .maintenance import iso_dismount, iso_mount, volumes
from .registry import query_offline_hive
from .updates import install_update, remove_update
from .unattend import UnattendConfig, import_unattend, save_config_json, write_unattend
from .setup_manager import run_first_start_setup, run_setup
from .windows import ToolkitError, system_summary
from .wim_ops import export_swm_index, set_image_metadata, split_image


class ToolkitGUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        root.title(f"WinToolkit Python {__version__}")
        root.geometry("1000x720")
        root.minsize(820, 580)

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=(10, 4))
        self.output = scrolledtext.ScrolledText(root, height=11, wrap="word",
                                                state="disabled", font=("Consolas", 9))
        self.output.pack(fill="both", expand=False, padx=10, pady=8)
        self.status = tk.StringVar(value="Ready")
        ttk.Label(root, textvariable=self.status, anchor="w").pack(fill="x", padx=12, pady=(0, 8))

        self._dashboard()
        self._images()
        self._drivers()
        self._updates()
        self._components()
        self._iso()
        self._registry()
        self._unattend()

    def _log(self, message: str) -> None:
        self.output.configure(state="normal")
        self.output.insert("end", message.rstrip() + "\n\n")
        self.output.see("end")
        self.output.configure(state="disabled")

    def _run(self, label: str, action: Callable[[], object]) -> None:
        self.status.set(f"Running: {label} ...")

        def worker() -> None:
            try:
                result = action()
                rendered = str(result) if result is not None else "Completed."
                self.root.after(0, lambda: self._finish(label, rendered, None))
            except Exception as exc:
                self.root.after(0, lambda err=exc: self._finish(label, "", err))

        threading.Thread(target=worker, name="WinToolkitWorker", daemon=True).start()

    def _finish(self, label: str, result: str, error: Exception | None) -> None:
        if error is None:
            self.status.set(f"Completed: {label}")
            self._log(f"[{label}]\n{result or 'Completed.'}")
        else:
            self.status.set(f"Failed: {label}")
            self._log(f"[{label}] ERROR: {error}")
            messagebox.showerror(label, str(error), parent=self.root)

    def _tab(self, title: str) -> ttk.Frame:
        frame = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(frame, text=title)
        return frame

    def _field(self, parent: ttk.Frame, row: int, label: str, *,
               browse: str | None = None, default: str = "") -> tk.StringVar:
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=(0, 8), pady=4)
        var = tk.StringVar(value=default)
        ttk.Entry(parent, textvariable=var, width=76).grid(row=row, column=1, sticky="ew", pady=4)
        if browse:
            def choose() -> None:
                if browse == "dir":
                    value = filedialog.askdirectory(parent=self.root)
                elif browse == "save":
                    value = filedialog.asksaveasfilename(parent=self.root)
                elif browse == "iso-save":
                    value = filedialog.asksaveasfilename(parent=self.root, defaultextension=".iso",
                                                         filetypes=[("ISO image", "*.iso")])
                else:
                    value = filedialog.askopenfilename(parent=self.root)
                if value:
                    var.set(value)
            ttk.Button(parent, text="Browse...", command=choose).grid(row=row, column=2, padx=(8, 0))
        parent.columnconfigure(1, weight=1)
        return var

    def _button(self, parent: ttk.Frame, row: int, text: str,
                action: Callable[[], object], *, confirm: str | None = None) -> None:
        def invoke() -> None:
            if confirm and not messagebox.askyesno(text, confirm, parent=self.root):
                return
            self._run(text, action)
        ttk.Button(parent, text=text, command=invoke).grid(row=row, column=0,
                                                           sticky="w", pady=5, padx=(0, 8))


    def _setup_components(self) -> None:
        try:
            result = run_setup(parent=self.root)
            self._log(result)
            self.status.set("Prerequisite check complete")
        except Exception as exc:
            self._log(f"[Setup] ERROR: {exc}")
            messagebox.showerror("WinToolkit setup", str(exc), parent=self.root)

    def _dashboard(self) -> None:
        frame = self._tab("Overview")
        ttk.Label(frame, text="WinToolkit Python", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        ttk.Label(frame, text="Python continuation of the original WinToolkit image and maintenance tools.",
                  wraplength=850).pack(anchor="w", pady=(4, 18))
        ttk.Label(frame, text="System summary", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        ttk.Button(frame, text="Refresh system information",
                   command=lambda: self._run("System information", system_summary)).pack(anchor="w", pady=8)
        ttk.Button(frame, text="Check / install prerequisites",
                   command=self._setup_components).pack(anchor="w", pady=4)
        ttk.Label(frame, text=(
            "Windows servicing operations use the Microsoft DISM, PnPUtil, PowerShell and ADK tools.\n"
            "The application does not silently elevate itself. Open it from an elevated terminal for\n"
            "operations that modify Windows, drivers, registry hives, or mounted images.\n\n"
            "Read each confirmation carefully. Image unmounts must explicitly commit or discard."
        ), justify="left").pack(anchor="w", pady=18)

    def _images(self) -> None:
        frame = self._tab("Images")
        image = self._field(frame, 0, "WIM / ESD / SWM file", browse="file")
        index = self._field(frame, 1, "Image index", default="1")
        mount = self._field(frame, 2, "Mount directory", browse="dir")
        target = self._field(frame, 3, "Export / SWM output", browse="save")
        name = self._field(frame, 4, "Image name")
        desc = self._field(frame, 5, "Description")
        self._button(frame, 7, "Inspect image",
                     lambda: image_info(image.get()))
        self._button(frame, 8, "Mount read-only",
                     lambda: mount_image(image.get(), int(index.get()), mount.get(), read_only=True))
        self._button(frame, 9, "Mount editable",
                     lambda: mount_image(image.get(), int(index.get()), mount.get()))
        self._button(frame, 10, "Unmount and COMMIT",
                     lambda: unmount_image(mount.get(), commit=True),
                     confirm="Commit all changes to the mounted image?")
        self._button(frame, 11, "Unmount and DISCARD",
                     lambda: unmount_image(mount.get(), commit=False),
                     confirm="Discard all changes made to the mounted image?")
        self._button(frame, 12, "Export selected index",
                     lambda: export_image(image.get(), int(index.get()), target.get()))
        self._button(frame, 13, "Update image metadata",
                     lambda: set_image_metadata(image.get(), int(index.get()),
                                                name=name.get() or None,
                                                description=desc.get() or None),
                     confirm="Change the selected image's name/description?")
        self._button(frame, 14, "Split WIM into SWM parts",
                     lambda: split_image(image.get(), target.get()))
        self._button(frame, 15, "List mounted images", list_mounted_images)
        self._button(frame, 16, "Merge selected SWM index into a WIM",
                     lambda: export_swm_index(image.get(), target.get(), int(index.get())))

    def _drivers(self) -> None:
        frame = self._tab("Drivers")
        source = self._field(frame, 0, "INF file / driver folder", browse="file")
        offline = self._field(frame, 1, "Offline image mount (optional)", browse="dir")
        published = self._field(frame, 2, "Published driver name (oem#.inf)")
        self._button(frame, 4, "List driver packages", list_driver_packages)
        self._button(frame, 5, "List devices", list_devices)
        self._button(frame, 6, "Install / add driver",
                     lambda: add_driver(source.get(), offline_image=offline.get() or None))
        self._button(frame, 7, "Remove published driver",
                     lambda: remove_driver(published.get(), confirmed=True),
                     confirm="Remove this published driver package from Windows?")

    def _updates(self) -> None:
        frame = self._tab("Updates")
        package = self._field(frame, 0, "MSU / CAB package", browse="file")
        offline = self._field(frame, 1, "Offline image mount (optional)", browse="dir")
        identity = self._field(frame, 2, "Exact package identity to remove")
        self._button(frame, 4, "Install update",
                     lambda: install_update(package.get(), offline_image=offline.get() or None),
                     confirm="Install this Windows update package?")
        self._button(frame, 5, "List installed packages", list_packages)
        self._button(frame, 6, "Remove package",
                     lambda: remove_update(identity.get(), offline_image=offline.get() or None,
                                           confirmed=True),
                     confirm="Remove this exact package identity? This may affect Windows servicing.")

    def _components(self) -> None:
        frame = self._tab("Components")
        offline = self._field(frame, 0, "Offline image mount (optional)", browse="dir")
        feature = self._field(frame, 1, "Optional feature name")
        package = self._field(frame, 2, "Exact package identity")
        self._button(frame, 4, "List optional features",
                     lambda: list_features(image=offline.get() or None))
        self._button(frame, 5, "List packages",
                     lambda: list_packages(image=offline.get() or None))
        self._button(frame, 6, "Enable feature",
                     lambda: change_feature(feature.get(), enable=True,
                                            image=offline.get() or None, confirmed=True),
                     confirm="Enable this optional Windows feature?")
        self._button(frame, 7, "Disable feature",
                     lambda: change_feature(feature.get(), enable=False,
                                            image=offline.get() or None, confirmed=True),
                     confirm="Disable this optional Windows feature?")
        self._button(frame, 8, "Remove package",
                     lambda: remove_package(package.get(), image=offline.get() or None,
                                             confirmed=True),
                     confirm="Remove this exact Windows package?")

    def _iso(self) -> None:
        frame = self._tab("ISO")
        source = self._field(frame, 0, "Source folder", browse="dir")
        output = self._field(frame, 1, "Output ISO", browse="iso-save")
        label = self._field(frame, 2, "Volume label", default="WINTOOLKIT")
        bios = self._field(frame, 3, "BIOS boot image (optional)", browse="file")
        efi = self._field(frame, 4, "EFI boot image (optional)", browse="file")
        mounted = self._field(frame, 5, "Existing ISO to mount/dismount", browse="file")
        self._button(frame, 7, "Create ISO",
                     lambda: create_iso(source.get(), output.get(), volume_label=label.get(),
                                        bios_boot=bios.get() or None, efi_boot=efi.get() or None))
        self._button(frame, 8, "Mount ISO", lambda: iso_mount(mounted.get()))
        self._button(frame, 9, "Dismount ISO", lambda: iso_dismount(mounted.get()))


    def _unattend(self) -> None:
        frame = self._tab("Unattended")
        architecture = self._field(frame, 0, "Architecture", default="both")
        product_key = self._field(frame, 1, "Product key (optional)")
        computer = self._field(frame, 2, "Computer name")
        timezone = self._field(frame, 3, "Windows time-zone ID")
        owner = self._field(frame, 4, "Registered owner")
        organization = self._field(frame, 5, "Organization")
        network = self._field(frame, 6, "Network location (Home / Work / Public)")
        output = self._field(frame, 7, "Output XML path", browse="save")
        accept = tk.BooleanVar(value=False)
        skip_activation = tk.BooleanVar(value=False)
        hide_wireless = tk.BooleanVar(value=False)
        ttk.Checkbutton(frame, text="Accept EULA", variable=accept).grid(row=8, column=1, sticky="w", pady=4)
        ttk.Checkbutton(frame, text="Skip auto-activation (requires product key)",
                        variable=skip_activation).grid(row=9, column=1, sticky="w", pady=4)
        ttk.Checkbutton(frame, text="Hide wireless setup in OOBE",
                        variable=hide_wireless).grid(row=10, column=1, sticky="w", pady=4)
        ttk.Label(frame, text=(
            "This generates a Windows Setup answer file. For local users and passwords, "
            "use the JSON configuration option in the CLI; passwords are written as plaintext."
        ), wraplength=760).grid(row=11, column=0, columnspan=3, sticky="w", pady=12)

        def create_answer_file() -> Path:
            config = UnattendConfig(
                architecture=architecture.get().strip().lower(),
                accept_eula=accept.get(),
                product_key=product_key.get().strip(),
                skip_auto_activation=skip_activation.get(),
                computer_name=computer.get().strip(),
                time_zone=timezone.get().strip(),
                owner=owner.get().strip(),
                organization=organization.get().strip(),
                network_location=network.get().strip(),
                hide_wireless_setup=hide_wireless.get(),
            )
            return write_unattend(config, output.get())

        self._button(frame, 12, "Create Autounattend.xml", create_answer_file)

        def import_answer_file() -> Path:
            source = filedialog.askopenfilename(
                parent=self.root, title="Select Autounattend.xml",
                filetypes=[("XML answer file", "*.xml"), ("All files", "*.*")]
            )
            if not source:
                raise ToolkitError("No answer file selected.")
            config = import_unattend(source)
            destination = filedialog.asksaveasfilename(
                parent=self.root, title="Save editable JSON settings",
                defaultextension=".json", filetypes=[("JSON config", "*.json")]
            )
            if not destination:
                raise ToolkitError("No JSON destination selected.")
            return save_config_json(config, destination)

        self._button(frame, 13, "Import XML to editable JSON", import_answer_file)

    def _registry(self) -> None:
        frame = self._tab("Offline Registry")
        hive = self._field(frame, 0, "Offline hive file (SOFTWARE / SYSTEM)", browse="file")
        subkey = self._field(frame, 1, "Subkey (relative to loaded hive)")
        ttk.Label(frame, text="This tab is read-only. Use the CLI for edits; it creates a full hive backup first.",
                  wraplength=820).grid(row=2, column=0, columnspan=2, sticky="w", pady=10)
        self._button(frame, 3, "Query offline registry",
                     lambda: query_offline_hive(hive.get(), subkey.get()))


def launch_gui() -> None:
    root = tk.Tk()
    ToolkitGUI(root)

    # Show the complete application first. Previously the root was hidden
    # while first-run setup ran, so the ADK yes/no dialog could appear behind
    # other windows and make startup look frozen.
    root.deiconify()

    def first_run_setup() -> None:
        try:
            setup_result = run_first_start_setup(parent=root)
            if setup_result:
                messagebox.showinfo("WinToolkit first-run setup", setup_result, parent=root)
        except Exception as exc:
            # Missing optional tools must not prevent normal GUI use.
            messagebox.showerror("WinToolkit setup", str(exc), parent=root)

    root.after(350, first_run_setup)
    root.mainloop()
