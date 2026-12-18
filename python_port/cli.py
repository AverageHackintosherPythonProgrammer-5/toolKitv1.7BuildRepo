"""Command-line interface for WinToolkit Python."""
from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .images import (
    export_image,
    image_index_info,
    image_info,
    list_mounted_images,
    mount_image,
    unmount_image,
)
from .windows import ToolkitError, is_windows, run_command, system_summary


def _drivers() -> str:
    if not is_windows():
        raise ToolkitError("Driver inventory is available on Windows only.")
    return run_command(["pnputil.exe", "/enum-drivers"]).stdout.strip()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wintoolkit-py",
        description="Python port of WinToolkit image and Windows maintenance utilities.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("system", help="Show Windows, Python, elevation, and DISM details")
    commands.add_parser("drivers", help="List staged third-party driver packages")
    commands.add_parser("mounted-images", help="List DISM-mounted WIM images")

    info = commands.add_parser("image-info", help="List image indexes in a WIM/ESD/SWM")
    info.add_argument("image")
    info.add_argument("--index", type=int, help="Show details for one index")

    mount = commands.add_parser("mount", help="Mount an image index to an existing empty folder")
    mount.add_argument("image")
    mount.add_argument("index", type=int)
    mount.add_argument("mount_dir")
    mount.add_argument("--read-only", action="store_true")

    unmount = commands.add_parser("unmount", help="Unmount an image")
    unmount.add_argument("mount_dir")
    unmount.add_argument("--commit", action="store_true",
                         help="Commit changes instead of discarding them")

    export = commands.add_parser("export", help="Export one image index to a new WIM/ESD")
    export.add_argument("image")
    export.add_argument("index", type=int)
    export.add_argument("destination")
    export.add_argument("--compression", choices=("max", "fast", "none", "recovery"),
                        default="max")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "system":
            print(json.dumps(system_summary(), indent=2))
        elif args.command == "drivers":
            print(_drivers())
        elif args.command == "mounted-images":
            print(list_mounted_images())
        elif args.command == "image-info":
            print(image_index_info(args.image, args.index) if args.index
                  else image_info(args.image))
        elif args.command == "mount":
            print(mount_image(args.image, args.index, args.mount_dir,
                              read_only=args.read_only))
        elif args.command == "unmount":
            print(unmount_image(args.mount_dir, commit=args.commit))
        elif args.command == "export":
            print(export_image(args.image, args.index, args.destination,
                               compression=args.compression))
        return 0
    except (ToolkitError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
