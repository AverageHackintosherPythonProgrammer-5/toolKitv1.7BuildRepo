import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from python_port.unattend import (
    LocalAccount, UnattendConfig, generate_unattend, import_unattend, load_config, save_config_json, write_unattend
)


NS = {"u": "urn:schemas-microsoft-com:unattend", "wcm": "http://schemas.microsoft.com/WMIConfig/2002/State"}


class UnattendTests(unittest.TestCase):
    def test_generates_one_section_per_pass_and_both_architectures(self):
        config = UnattendConfig(
            accept_eula=True,
            product_key="AAAAA-BBBBB-CCCCC-DDDDD-EEEEE",
            skip_auto_activation=True,
            computer_name="TEST-PC",
            owner="A & B",
            network_location="Home",
            protect_your_pc=1,
            hide_wireless_setup=True,
            time_zone="Egypt Standard Time",
            admin_password="secret",
            autologon_user="Administrator",
            local_accounts=[LocalAccount("TechUser", "pw", "Tech User", "Users", "Test account")],
        )
        xml_text = generate_unattend(config)
        root = ET.fromstring(xml_text)
        passes = root.findall("u:settings", NS)
        self.assertEqual([x.attrib["pass"] for x in passes],
                         ["windowsPE", "specialize", "oobeSystem"])
        windows_pe = passes[0].findall("u:component", NS)
        self.assertEqual({x.attrib["processorArchitecture"] for x in windows_pe}, {"x86", "amd64"})
        self.assertEqual(len(windows_pe), 2)
        self.assertIn("A &amp; B", xml_text)
        self.assertEqual(len(passes[1].findall("u:component", NS)), 4)
        self.assertEqual(len(passes[2].findall("u:component", NS)), 2)
        self.assertEqual(len(root.findall(".//u:LocalAccount", NS)), 2)

    def test_config_validation_rejects_skip_activation_without_key(self):
        with self.assertRaisesRegex(ValueError, "requires product_key"):
            generate_unattend(UnattendConfig(skip_auto_activation=True))

    def test_config_validation_checks_resolution_pair(self):
        with self.assertRaisesRegex(ValueError, "Set both"):
            generate_unattend(UnattendConfig(horizontal_resolution=1920))

    def test_write_refuses_overwrite_without_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "Autounattend.xml"
            write_unattend(UnattendConfig(accept_eula=True), target)
            with self.assertRaisesRegex(ValueError, "Refusing to overwrite"):
                write_unattend(UnattendConfig(accept_eula=False), target)
            self.assertIn("<AcceptEula>true</AcceptEula>", target.read_text(encoding="utf-8"))


    def test_xml_import_round_trip(self):
        original = UnattendConfig(
            architecture="both",
            accept_eula=True,
            computer_name="PORT-TEST",
            time_zone="Egypt Standard Time",
            owner="Owner",
            network_location="Home",
            hide_wireless_setup=True,
            local_accounts=[LocalAccount("Tech", "pw", "Technician", "Users", "Test account")],
        )
        with tempfile.TemporaryDirectory() as tmp:
            xml_path = Path(tmp) / "Autounattend.xml"
            json_path = Path(tmp) / "settings.json"
            write_unattend(original, xml_path)
            imported = import_unattend(xml_path)
            self.assertEqual(imported.architecture, "both")
            self.assertTrue(imported.accept_eula)
            self.assertEqual(imported.computer_name, "PORT-TEST")
            self.assertEqual(imported.time_zone, "Egypt Standard Time")
            self.assertEqual(imported.local_accounts[0].username, "Tech")
            self.assertEqual(imported.local_accounts[0].password, "pw")
            save_config_json(imported, json_path)
            reloaded = load_config(json_path)
            self.assertEqual(reloaded.local_accounts[0].display_name, "Technician")

    def test_load_json_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_path = Path(tmp) / "config.json"
            config_path.write_text('{"architecture":"x86","accept_eula":true}', encoding="utf-8")
            config = load_config(config_path)
            self.assertEqual(config.architecture, "x86")
            self.assertTrue(config.accept_eula)


if __name__ == "__main__":
    unittest.main()
