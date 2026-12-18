"""Windows Setup unattend.xml generation migrated from frmUnattended.cs.

Windows Setup answer files may contain plaintext passwords. Protect the XML
and remove it from installation media after deployment.
"""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path
from typing import Any

UNATTEND_NS = "urn:schemas-microsoft-com:unattend"
WCM_NS = "http://schemas.microsoft.com/WMIConfig/2002/State"
PUBLIC_KEY_TOKEN = "31bf3856ad364e35"
ET.register_namespace("", UNATTEND_NS)
ET.register_namespace("wcm", WCM_NS)


def _q(tag: str) -> str:
    return f"{{{UNATTEND_NS}}}{tag}"


def _wcm(tag: str) -> str:
    return f"{{{WCM_NS}}}{tag}"


@dataclass
class LocalAccount:
    username: str
    password: str = ""
    display_name: str = ""
    group: str = "Users"
    description: str = ""


@dataclass
class UnattendConfig:
    architecture: str = "both"
    accept_eula: bool = False
    product_key: str = ""
    skip_auto_activation: bool = False
    computer_name: str = ""
    time_zone: str = ""
    owner: str = ""
    organization: str = ""
    network_location: str = ""
    protect_your_pc: int | None = None
    hide_wireless_setup: bool = False
    admin_password: str = ""
    autologon_user: str = ""
    autologon_password: str = ""
    logon_count: int | None = None
    profiles_directory: str = ""
    program_data: str = ""
    color_depth: int | None = None
    horizontal_resolution: int | None = None
    vertical_resolution: int | None = None
    refresh_rate: int | None = None
    manufacturer: str = ""
    model: str = ""
    support_hours: str = ""
    support_phone: str = ""
    support_url: str = ""
    logo: str = ""
    local_accounts: list[LocalAccount] = field(default_factory=list)


def config_from_dict(data: dict[str, Any]) -> UnattendConfig:
    values = dict(data)
    account_data = values.pop("local_accounts", [])
    if not isinstance(account_data, list):
        raise ValueError("local_accounts must be a JSON array.")
    account_fields = {item.name for item in fields(LocalAccount)}
    accounts: list[LocalAccount] = []
    for item in account_data:
        if not isinstance(item, dict):
            raise ValueError("Each local_accounts entry must be a JSON object.")
        unknown = set(item) - account_fields
        if unknown:
            raise ValueError(f"Unknown local account field(s): {', '.join(sorted(unknown))}")
        try:
            accounts.append(LocalAccount(**item))
        except TypeError as exc:
            raise ValueError(f"Invalid local account entry: {exc}") from exc
    valid_fields = {item.name for item in fields(UnattendConfig)} - {"local_accounts"}
    unknown = set(values) - valid_fields
    if unknown:
        raise ValueError(f"Unknown unattended setting(s): {', '.join(sorted(unknown))}")
    try:
        return UnattendConfig(**values, local_accounts=accounts)
    except TypeError as exc:
        raise ValueError(f"Invalid unattended config: {exc}") from exc


def load_config(path: str | Path) -> UnattendConfig:
    config_path = Path(path).expanduser()
    try:
        data = json.loads(config_path.read_text(encoding="utf-8-sig"))
    except OSError as exc:
        raise ValueError(f"Could not read config file: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON config at line {exc.lineno}: {exc.msg}") from exc
    if not isinstance(data, dict):
        raise ValueError("Unattend config must be a JSON object.")
    return config_from_dict(data)


def _architectures(value: str) -> tuple[str, ...]:
    mapping = {"both": ("x86", "amd64"), "x86": ("x86",), "amd64": ("amd64",)}
    try:
        return mapping[value.lower()]
    except (AttributeError, KeyError) as exc:
        raise ValueError("architecture must be 'both', 'x86', or 'amd64'.") from exc


def validate_config(config: UnattendConfig) -> None:
    _architectures(config.architecture)
    for key in ("accept_eula", "skip_auto_activation", "hide_wireless_setup"):
        if not isinstance(getattr(config, key), bool):
            raise ValueError(f"{key} must be true or false.")
    if config.skip_auto_activation and not config.product_key:
        raise ValueError("skip_auto_activation requires product_key, matching the original tool's validation.")
    if config.product_key and not re.fullmatch(r"[A-Za-z0-9]{5}(?:-[A-Za-z0-9]{5}){4}", config.product_key):
        raise ValueError("product_key must be in the standard 5x5 product-key format.")
    if config.computer_name and (
        len(config.computer_name) > 15
        or not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,13}[A-Za-z0-9])?", config.computer_name)
    ):
        raise ValueError("computer_name must be 1-15 letters, digits or internal hyphens.")
    if config.network_location and config.network_location not in {"Home", "Work", "Public"}:
        raise ValueError("network_location must be Home, Work, or Public.")
    if config.protect_your_pc is not None and config.protect_your_pc not in {1, 2, 3}:
        raise ValueError("protect_your_pc must be 1, 2, or 3.")
    if config.logon_count is not None and not 1 <= config.logon_count <= 9999999:
        raise ValueError("logon_count must be between 1 and 9,999,999.")
    if config.color_depth is not None and config.color_depth not in {16, 24, 32}:
        raise ValueError("color_depth must be 16, 24, or 32.")
    for key, value in (("horizontal_resolution", config.horizontal_resolution),
                       ("vertical_resolution", config.vertical_resolution)):
        if value is not None and not 640 <= value <= 16384:
            raise ValueError(f"{key} must be between 640 and 16384.")
    if config.refresh_rate is not None and not 1 <= config.refresh_rate <= 1000:
        raise ValueError("refresh_rate must be between 1 and 1000.")
    if (config.horizontal_resolution is None) != (config.vertical_resolution is None):
        raise ValueError("Set both horizontal_resolution and vertical_resolution.")
    if config.autologon_user and not (
        config.autologon_password or config.admin_password
        or any(a.username.casefold() == config.autologon_user.casefold()
               for a in config.local_accounts)
    ):
        raise ValueError("Autologon needs a password or a matching local account.")
    seen: set[str] = set()
    for account in config.local_accounts:
        username = account.username.strip()
        if not username or len(username) > 20 or any(c in username for c in '\\/:*?"<>|'):
            raise ValueError(f"Invalid local account username: {account.username!r}")
        if username.casefold() in seen:
            raise ValueError(f"Duplicate local account username: {username}")
        seen.add(username.casefold())
        if not account.group.strip():
            raise ValueError(f"Local account {username} must have an account group.")


def _text(parent: ET.Element, tag: str, value: object) -> ET.Element:
    node = ET.SubElement(parent, _q(tag))
    node.text = str(value)
    return node


def _component(settings: ET.Element, name: str, architecture: str) -> ET.Element:
    return ET.SubElement(settings, _q("component"), {
        "name": name,
        "processorArchitecture": architecture,
        "publicKeyToken": PUBLIC_KEY_TOKEN,
        "language": "neutral",
        "versionScope": "nonSxS",
    })


def _add_windows_pe(root: ET.Element, config: UnattendConfig,
                    architectures: tuple[str, ...]) -> None:
    settings = ET.SubElement(root, _q("settings"), {"pass": "windowsPE"})
    for architecture in architectures:
        component = _component(settings, "Microsoft-Windows-Setup", architecture)
        user_data = ET.SubElement(component, _q("UserData"))
        _text(user_data, "AcceptEula", str(config.accept_eula).lower())
        if config.product_key:
            product = ET.SubElement(user_data, _q("ProductKey"))
            _text(product, "Key", config.product_key)
            _text(product, "WillShowUI", "Always")


def _add_specialize(root: ET.Element, config: UnattendConfig,
                    architectures: tuple[str, ...]) -> None:
    if not (config.product_key or config.computer_name or config.skip_auto_activation):
        return
    settings = ET.SubElement(root, _q("settings"), {"pass": "specialize"})
    for architecture in architectures:
        if config.product_key or config.computer_name:
            component = _component(settings, "Microsoft-Windows-Shell-Setup", architecture)
            if config.product_key:
                _text(component, "ProductKey", config.product_key)
            if config.computer_name:
                _text(component, "ComputerName", config.computer_name)
        if config.skip_auto_activation:
            component = _component(settings, "Microsoft-Windows-Security-SPP-UX", architecture)
            _text(component, "SkipAutoActivation", "true")


def _add_oobe(root: ET.Element, config: UnattendConfig,
              architectures: tuple[str, ...]) -> None:
    has_oobe = any((
        config.color_depth is not None, config.horizontal_resolution is not None,
        config.refresh_rate is not None, config.manufacturer, config.model,
        config.support_hours, config.support_phone, config.support_url, config.logo,
        config.accept_eula, config.hide_wireless_setup, config.network_location,
        config.protect_your_pc is not None, config.owner, config.organization,
        config.admin_password, config.local_accounts, config.autologon_user,
        config.time_zone, config.profiles_directory, config.program_data,
    ))
    if not has_oobe:
        return
    settings = ET.SubElement(root, _q("settings"), {"pass": "oobeSystem"})
    for architecture in architectures:
        component = _component(settings, "Microsoft-Windows-Shell-Setup", architecture)

        if any((config.color_depth is not None, config.horizontal_resolution is not None,
                config.refresh_rate is not None)):
            display = ET.SubElement(component, _q("Display"))
            if config.color_depth is not None:
                _text(display, "ColorDepth", config.color_depth)
            if config.horizontal_resolution is not None:
                _text(display, "HorizontalResolution", config.horizontal_resolution)
                _text(display, "VerticalResolution", config.vertical_resolution)
            if config.refresh_rate is not None:
                _text(display, "RefreshRate", config.refresh_rate)

        if any((config.manufacturer, config.model, config.support_hours,
                config.support_phone, config.support_url, config.logo)):
            oem = ET.SubElement(component, _q("OEMInformation"))
            for tag, value in (
                ("Model", config.model), ("SupportHours", config.support_hours),
                ("SupportPhone", config.support_phone), ("SupportURL", config.support_url),
                ("Manufacturer", config.manufacturer), ("Logo", config.logo),
            ):
                if value:
                    _text(oem, tag, value)

        if any((config.accept_eula, config.hide_wireless_setup, config.network_location,
                config.protect_your_pc is not None)):
            oobe = ET.SubElement(component, _q("OOBE"))
            if config.accept_eula:
                _text(oobe, "HideEULAPage", "true")
            if config.hide_wireless_setup:
                _text(oobe, "HideWirelessSetupInOOBE", "true")
            if config.network_location:
                _text(oobe, "NetworkLocation", config.network_location)
            if config.protect_your_pc is not None:
                _text(oobe, "ProtectYourPC", config.protect_your_pc)

        if config.owner:
            _text(component, "RegisteredOwner", config.owner)
        if config.organization:
            _text(component, "RegisteredOrganization", config.organization)

        if config.profiles_directory or config.program_data:
            folders = ET.SubElement(component, _q("FolderLocations"))
            if config.profiles_directory:
                _text(folders, "ProfilesDirectory", config.profiles_directory)
            if config.program_data:
                _text(folders, "ProgramData", config.program_data)

        if config.admin_password or config.local_accounts:
            accounts = ET.SubElement(component, _q("UserAccounts"))
            if config.admin_password:
                admin = ET.SubElement(accounts, _q("AdministratorPassword"))
                _text(admin, "Value", config.admin_password)
                _text(admin, "PlainText", "true")
            if config.local_accounts:
                local_accounts = ET.SubElement(accounts, _q("LocalAccounts"))
                for account in config.local_accounts:
                    item = ET.SubElement(local_accounts, _q("LocalAccount"), {_wcm("action"): "add"})
                    _text(item, "Name", account.username)
                    _text(item, "Group", account.group)
                    password = ET.SubElement(item, _q("Password"))
                    value = ET.SubElement(password, _q("Value"))
                    value.text = account.password or None
                    if account.password:
                        _text(password, "PlainText", "true")
                    _text(item, "DisplayName", account.display_name or account.username)
                    _text(item, "Description", account.description or account.username)

        if config.autologon_user:
            autologon = ET.SubElement(component, _q("AutoLogon"))
            password = ET.SubElement(autologon, _q("Password"))
            password_value = config.autologon_password
            if not password_value:
                for account in config.local_accounts:
                    if account.username.casefold() == config.autologon_user.casefold():
                        password_value = account.password
                        break
            if not password_value and config.autologon_user.casefold() == "administrator":
                password_value = config.admin_password
            value = ET.SubElement(password, _q("Value"))
            value.text = password_value or None
            if password_value:
                _text(password, "PlainText", "true")
            _text(autologon, "Enabled", "true")
            _text(autologon, "LogonCount", config.logon_count or 9999999)
            _text(autologon, "Username", config.autologon_user)

        if config.time_zone:
            _text(component, "TimeZone", config.time_zone)


def generate_unattend(config: UnattendConfig) -> str:
    validate_config(config)
    architectures = _architectures(config.architecture)
    root = ET.Element(_q("unattend"))
    _add_windows_pe(root, config, architectures)
    _add_specialize(root, config, architectures)
    _add_oobe(root, config, architectures)
    ET.indent(root, space="    ")
    return '<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(
        root, encoding="unicode", short_empty_elements=True
    ) + "\n"


def write_unattend(config: UnattendConfig, destination: str | Path, *,
                   overwrite: bool = False) -> Path:
    target = Path(destination).expanduser().resolve()
    if target.suffix.lower() != ".xml" or not target.parent.is_dir():
        raise ValueError("Destination must be an .xml file in an existing directory.")
    xml_text = generate_unattend(config)
    ET.fromstring(xml_text)
    if overwrite:
        target.write_text(xml_text, encoding="utf-8", newline="\n")
    else:
        try:
            with target.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(xml_text)
        except FileExistsError as exc:
            raise ValueError(f"Refusing to overwrite existing file: {target}") from exc
    return target


def config_to_dict(config: UnattendConfig) -> dict[str, Any]:
    return asdict(config)


def _first_text(parent: ET.Element | None, path: str, default: str = "") -> str:
    if parent is None:
        return default
    element = parent.find(path)
    if element is None or element.text is None:
        return default
    return element.text.strip()


def _component_for_pass(root: ET.Element, pass_name: str,
                        component_name: str) -> ET.Element | None:
    settings = root.findall(f"./{_q('settings')}[@pass='{pass_name}']")
    for setting in settings:
        for component in setting.findall(_q("component")):
            if component.get("name") == component_name:
                return component
    return None


def import_unattend(path: str | Path) -> UnattendConfig:
    """Read common settings from an existing Autounattend.xml file."""
    source = Path(path).expanduser()
    if not source.is_file():
        raise ValueError(f"Answer file does not exist: {source}")
    try:
        root = ET.parse(source).getroot()
    except (ET.ParseError, OSError) as exc:
        raise ValueError(f"Could not parse unattended XML: {exc}") from exc
    if root.tag != _q("unattend"):
        raise ValueError("The XML root is not a Windows unattended answer file.")

    pe = _component_for_pass(root, "windowsPE", "Microsoft-Windows-Setup")
    specialize_shell = _component_for_pass(root, "specialize", "Microsoft-Windows-Shell-Setup")
    security = _component_for_pass(root, "specialize", "Microsoft-Windows-Security-SPP-UX")
    oobe = _component_for_pass(root, "oobeSystem", "Microsoft-Windows-Shell-Setup")

    config = UnattendConfig()
    if pe is not None:
        user_data = pe.find(_q("UserData"))
        accept = _first_text(user_data, _q("AcceptEula"))
        config.accept_eula = accept.lower() == "true"
        config.product_key = _first_text(user_data, f"{_q('ProductKey')}/{_q('Key')}")
    if specialize_shell is not None:
        # The original creator also writes the product key in specialize.
        config.product_key = _first_text(specialize_shell, _q("ProductKey"), config.product_key)
        config.computer_name = _first_text(specialize_shell, _q("ComputerName"))
    if security is not None:
        config.skip_auto_activation = _first_text(security, _q("SkipAutoActivation")).lower() == "true"
    if oobe is not None:
        config.time_zone = _first_text(oobe, _q("TimeZone"))
        config.owner = _first_text(oobe, _q("RegisteredOwner"))
        config.organization = _first_text(oobe, _q("RegisteredOrganization"))
        config.profiles_directory = _first_text(
            oobe, f"{_q('FolderLocations')}/{_q('ProfilesDirectory')}"
        )
        config.program_data = _first_text(
            oobe, f"{_q('FolderLocations')}/{_q('ProgramData')}"
        )
        config.admin_password = _first_text(
            oobe, f"{_q('UserAccounts')}/{_q('AdministratorPassword')}/{_q('Value')}"
        )
        config.network_location = _first_text(oobe, f"{_q('OOBE')}/{_q('NetworkLocation')}")
        protect = _first_text(oobe, f"{_q('OOBE')}/{_q('ProtectYourPC')}")
        if protect:
            try:
                config.protect_your_pc = int(protect)
            except ValueError:
                pass
        config.hide_wireless_setup = (
            _first_text(oobe, f"{_q('OOBE')}/{_q('HideWirelessSetupInOOBE')}").lower() == "true"
        )

        display = oobe.find(_q("Display"))
        if display is not None:
            for tag, attribute in (
                ("ColorDepth", "color_depth"),
                ("HorizontalResolution", "horizontal_resolution"),
                ("VerticalResolution", "vertical_resolution"),
                ("RefreshRate", "refresh_rate"),
            ):
                value = _first_text(display, _q(tag))
                if value:
                    try:
                        setattr(config, attribute, int(value))
                    except ValueError:
                        pass

        oem = oobe.find(_q("OEMInformation"))
        if oem is not None:
            for tag, attribute in (
                ("Manufacturer", "manufacturer"), ("Model", "model"),
                ("SupportHours", "support_hours"), ("SupportPhone", "support_phone"),
                ("SupportURL", "support_url"), ("Logo", "logo"),
            ):
                setattr(config, attribute, _first_text(oem, _q(tag)))

        local_accounts = oobe.find(f"{_q('UserAccounts')}/{_q('LocalAccounts')}")
        if local_accounts is not None:
            for account in local_accounts.findall(_q("LocalAccount")):
                config.local_accounts.append(LocalAccount(
                    username=_first_text(account, _q("Name")),
                    password=_first_text(account, f"{_q('Password')}/{_q('Value')}"),
                    display_name=_first_text(account, _q("DisplayName")),
                    group=_first_text(account, _q("Group"), "Users"),
                    description=_first_text(account, _q("Description")),
                ))
        autologon = oobe.find(_q("AutoLogon"))
        if autologon is not None:
            config.autologon_user = _first_text(autologon, _q("Username"))
            config.autologon_password = _first_text(
                autologon, f"{_q('Password')}/{_q('Value')}"
            )
            count = _first_text(autologon, _q("LogonCount"))
            if count:
                try:
                    config.logon_count = int(count)
                except ValueError:
                    pass
    # Determine architecture from all source components when possible.
    architectures = {
        component.get("processorArchitecture", "").lower()
        for component in root.findall(f".//{_q('component')}")
    } - {""}
    if architectures == {"x86"}:
        config.architecture = "x86"
    elif architectures == {"amd64"}:
        config.architecture = "amd64"
    else:
        config.architecture = "both"
    return config


def save_config_json(config: UnattendConfig, destination: str | Path, *,
                     overwrite: bool = False) -> Path:
    target = Path(destination).expanduser().resolve()
    if target.suffix.lower() != ".json" or not target.parent.is_dir():
        raise ValueError("Destination must be a .json file in an existing directory.")
    serialized = json.dumps(asdict(config), indent=2, ensure_ascii=False) + "\\n"
    if overwrite:
        target.write_text(serialized, encoding="utf-8", newline="\\n")
    else:
        try:
            with target.open("x", encoding="utf-8", newline="\\n") as stream:
                stream.write(serialized)
        except FileExistsError as exc:
            raise ValueError(f"Refusing to overwrite existing file: {target}") from exc
    return target
