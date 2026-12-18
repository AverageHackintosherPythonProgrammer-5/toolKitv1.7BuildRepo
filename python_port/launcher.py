"""Safe GUI entry point with a helpful message when Tkinter is unavailable."""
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
    from .gui import launch_gui as _launch
    _launch()
