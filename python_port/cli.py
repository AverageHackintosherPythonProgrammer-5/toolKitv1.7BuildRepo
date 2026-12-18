"""Command-line interface for the WinToolkit Python port."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from . import __version__
from .components import change_feature, list_features, list_packages, remove_package
from .drivers import add_driver, list_devices, list_driver_packages, remove_driver
from .images import (
    export_image, image_index_info, image_info, list_mounted_images,
    mount_image, unmount_image,
)
from .iso import create_iso
from .maintenance import features, iso_dismount, iso_mount, packages, volumes
from .registry import delete_offline_value, query_offline_hive, set_offline_value
from .updates import extract_msu_cabs, install_update, remove_update
from .wim_ops import export_swm_index, set_image_metadata, split_image
from .windows import ToolkitError, system_summary


def _confirmation(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--yes", action="store_true",
                        help="Confirm this explicitly destructive operation")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wintoolkit-py",
        description="Python port of WinToolkit Windows image and maintenance utilities.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("system", help="Show OS, Python, elevation, and DISM details")
    commands.add_parser("drivers", help="List staged third-party driver packages")
    devices = commands.add_parser("devices", help="List devices known to PnPUtil")
    devices.add_argument("--connected", action="store_true")
    commands.add_parser("mounted-images", help="List DISM-mounted WIM images")
    commands.add_parser("packages", help="List Windows packages")
    commands.add_parser("features", help="List optional Windows features")
    for name in ("packages", "features"):
        pass
    volume_cmd = commands.add_parser("volumes", help="List local storage volumes")

    info = commands.add_parser("image-info", help="List indexes in a WIM/ESD/SWM")
    info.add_argument("image")
    info.add_argument("--index", type=int, help="Show details for one index")

    mount = commands.add_parser("mount", help="Mount an image index to an existing empty folder")
    mount.add_argument("image")
    mount.add_argument("index", type=int)
    mount.add_argument("mount_dir")
    mount.add_argument("--read-only", action="store_true")

    unmount = commands.add_parser("unmount", help="Unmount an image")
    unmount.add_argument("mount_dir")
    action = unmount.add_mutually_exclusive_group(required=True)
    action.add_argument("--commit", action="store_true", help="Save image changes")
    action.add_argument("--discard", action="store_true", help="Throw away image changes")

    export = commands.add_parser("export", help="Export an index to a new WIM/ESD")
    export.add_argument("image")
    export.add_argument("index", type=int)
    export.add_argument("destination")
    export.add_argument("--compression", choices=("max", "fast", "none", "recovery"),
                        default="max")

    metadata = commands.add_parser("image-set", help="Change a WIM/ESD index name or description")
    metadata.add_argument("image")
    metadata.add_argument("index", type=int)
    metadata.add_argument("--name")
    metadata.add_argument("--description")

    split = commands.add_parser("split", help="Split a WIM into install.swm parts")
    split.add_argument("image")
    split.add_argument("output_swm")
    split.add_argument("--part-size-mb", type=int, default=3800)

    merge = commands.add_parser("merge-swm", help="Export an SWM index into a standalone WIM")
    merge.add_argument("first_part")
    merge.add_argument("destination_wim")
    merge.add_argument("index", type=int)
    merge.add_argument("--compression", choices=("max", "fast", "none", "recovery"),
                       default="max")

    driver_add = commands.add_parser("driver-add", help="Install a driver or add it to an offline image")
    driver_add.add_argument("path", help="INF file or folder containing INF files")
    driver_add.add_argument("--image", help="Existing offline image mount directory")
    driver_add.add_argument("--no-recurse", action="store_true")
    driver_add.add_argument("--force-unsigned", action="store_true")

    driver_remove = commands.add_parser("driver-remove", help="Remove a published OEM driver")
    driver_remove.add_argument("published_name", help="Exact name such as oem42.inf")
    driver_remove.add_argument("--force", action="store_true")
    _confirmation(driver_remove)

    update_install = commands.add_parser("update-install", help="Install an MSU/CAB online or offline")
    update_install.add_argument("package")
    update_install.add_argument("--image", help="Existing offline image mount directory")

    update_remove = commands.add_parser("update-remove", help="Remove a package by exact DISM identity")
    update_remove.add_argument("package_name")
    update_remove.add_argument("--image", help="Existing offline image mount directory")
    _confirmation(update_remove)

    extract = commands.add_parser("update-extract", help="Extract CAB payloads from an MSU")
    extract.add_argument("package")
    extract.add_argument("destination", help="Existing empty directory")

    feature_enable = commands.add_parser("feature-enable", help="Enable a Windows optional feature")
    feature_enable.add_argument("feature_name")
    feature_enable.add_argument("--image", help="Existing offline image mount directory")
    _confirmation(feature_enable)

    feature_disable = commands.add_parser("feature-disable", help="Disable a Windows optional feature")
    feature_disable.add_argument("feature_name")
    feature_disable.add_argument("--image", help="Existing offline image mount directory")
    _confirmation(feature_disable)

    package_remove = commands.add_parser("package-remove", help="Remove a package by exact DISM identity")
    package_remove.add_argument("package_name")
    package_remove.add_argument("--image", help="Existing offline image mount directory")
    _confirmation(package_remove)

    commands.add_parser("iso-mount", help="Mount an ISO using Windows PowerShell").add_argument("iso")
    commands.add_parser("iso-unmount", help="Dismount an ISO using Windows PowerShell").add_argument("iso")
    iso = commands.add_parser("iso-create", help="Create an ISO using Windows ADK Oscdimg")
    iso.add_argument("source_dir")
    iso.add_argument("output_iso")
    iso.add_argument("--label", default="WINTOOLKIT")
    iso.add_argument("--bios-boot")
    iso.add_argument("--efi-boot")

    reg_query = commands.add_parser("registry-query", help="Inspect a key in an offline registry hive")
    reg_query.add_argument("hive")
    reg_query.add_argument("subkey", nargs="?", default="")

    reg_set = commands.add_parser("registry-set", help="Set an offline registry value (exports a backup first)")
    reg_set.add_argument("hive")
    reg_set.add_argument("subkey")
    reg_set.add_argument("value_name")
    reg_set.add_argument("value_data")
    reg_set.add_argument("--type", default="REG_SZ",
                         choices=("REG_SZ", "REG_EXPAND_SZ", "REG_DWORD", "REG_QWORD", "REG_MULTI_SZ"))
    reg_set.add_argument("--backup", required=True)
    _confirmation(reg_set)

    reg_delete = commands.add_parser("registry-delete", help="Delete an offline registry value (exports a backup first)")
    reg_delete.add_argument("hive")
    reg_delete.add_argument("subkey")
    reg_delete.add_argument("value_name")
    reg_delete.add_argument("--backup", required=True)
    _confirmation(reg_delete)

    digest = commands.add_parser("hash", help="Calculate a file checksum")
    digest.add_argument("file")
    digest.add_argument("--algorithm", choices=("sha256", "sha1", "md5"), default="sha256")

    return parser


def _hash_file(path: str, algorithm: str) -> str:
    file_path = Path(path).expanduser()
    if not file_path.is_file():
        raise ToolkitError(f"File does not exist: {file_path}")
    digest = hashlib.new(algorithm)
    with file_path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "system":
            print(json.dumps(system_summary(), indent=2))
        elif args.command == "drivers":
            print(list_driver_packages())
        elif args.command == "devices":
            print(list_devices(connected_only=args.connected))
        elif args.command == "mounted-images":
            print(list_mounted_images())
        elif args.command == "packages":
            print(list_packages())
        elif args.command == "features":
            print(list_features())
        elif args.command == "volumes":
            print(volumes())
        elif args.command == "image-info":
            print(image_index_info(args.image, args.index) if args.index else image_info(args.image))
        elif args.command == "mount":
            print(mount_image(args.image, args.index, args.mount_dir, read_only=args.read_only))
        elif args.command == "unmount":
            print(unmount_image(args.mount_dir, commit=args.commit))
        elif args.command == "export":
            print(export_image(args.image, args.index, args.destination, compression=args.compression))
        elif args.command == "image-set":
            print(set_image_metadata(args.image, args.index, name=args.name, description=args.description))
        elif args.command == "split":
            print(split_image(args.image, args.output_swm, part_size_mb=args.part_size_mb))
        elif args.command == "merge-swm":
            print(export_swm_index(args.first_part, args.destination_wim,
                                   args.index, compression=args.compression))
        elif args.command == "driver-add":
            print(add_driver(args.path, offline_image=args.image,
                             recursive=not args.no_recurse, force_unsigned=args.force_unsigned))
        elif args.command == "driver-remove":
            print(remove_driver(args.published_name, force=args.force, confirmed=args.yes))
        elif args.command == "update-install":
            print(install_update(args.package, offline_image=args.image))
        elif args.command == "update-remove":
            print(remove_update(args.package_name, offline_image=args.image, confirmed=args.yes))
        elif args.command == "update-extract":
            print("\n".join(str(p) for p in extract_msu_cabs(args.package, args.destination)))
        elif args.command == "feature-enable":
            print(change_feature(args.feature_name, enable=True, image=args.image, confirmed=args.yes))
        elif args.command == "feature-disable":
            print(change_feature(args.feature_name, enable=False, image=args.image, confirmed=args.yes))
        elif args.command == "package-remove":
            print(remove_package(args.package_name, image=args.image, confirmed=args.yes))
        elif args.command == "iso-mount":
            print(iso_mount(args.iso))
        elif args.command == "iso-unmount":
            print(iso_dismount(args.iso))
        elif args.command == "iso-create":
            print(create_iso(args.source_dir, args.output_iso, volume_label=args.label,
                             bios_boot=args.bios_boot, efi_boot=args.efi_boot))
        elif args.command == "registry-query":
            print(query_offline_hive(args.hive, args.subkey))
        elif args.command == "registry-set":
            print(set_offline_value(args.hive, args.subkey, args.value_name, args.value_data,
                                    value_type=args.type, backup_file=args.backup, confirmed=args.yes))
        elif args.command == "registry-delete":
            print(delete_offline_value(args.hive, args.subkey, args.value_name,
                                       backup_file=args.backup, confirmed=args.yes))
        elif args.command == "hash":
            print(_hash_file(args.file, args.algorithm))
        return 0
    except (ToolkitError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
