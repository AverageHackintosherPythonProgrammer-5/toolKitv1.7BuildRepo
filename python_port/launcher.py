"""GUI launcher with an explicit Release/Debug choice before the main window."""
from __future__ import annotations

import importlib.util
import sys


def launch_gui() -> None:
    if importlib.util.find_spec("tkinter") is None:
        print(
            "Tkinter is not available in this Python installation. "
            "Install the standard Tcl/Tk component with the official Windows Python installer, "
            "then run 'wintoolkit-py-gui' again. The command-line interface remains available.",
            file=sys.stderr,
        )
        raise SystemExit(2)

    from . import gui_enhancements
    gui_enhancements.LAUNCH_MODE = gui_enhancements.choose_launch_mode()
    gui_enhancements.install()

    from .gui import launch_gui as _launch
    _launch()
