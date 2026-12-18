import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from python_port.cli import build_parser
from python_port.utilities import file_hash, files_equal, format_bytes, is_network_path
from python_port.windows import ToolkitError, run_command


class UtilityTests(unittest.TestCase):
    def test_format_bytes(self):
        self.assertEqual(format_bytes(1024), "1.00 KB")
        self.assertEqual(format_bytes(0), "0.00 B")

    def test_hash_and_file_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = Path(tmp) / "a.txt"
            b = Path(tmp) / "b.txt"
            a.write_text("hello", encoding="utf-8")
            b.write_text("hello", encoding="utf-8")
            self.assertEqual(file_hash(a), "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824")
            self.assertTrue(files_equal(a, b))
            b.write_text("different", encoding="utf-8")
            self.assertFalse(files_equal(a, b))

    def test_network_paths(self):
        with patch("python_port.utilities.os.name", "nt"):
            self.assertTrue(is_network_path(r"\\server\share"))
            self.assertFalse(is_network_path(r"C:\Windows"))

    def test_invalid_hash_file(self):
        with self.assertRaises(ToolkitError):
            file_hash("missing-file-does-not-exist.txt")

    def test_command_never_uses_shell(self):
        with patch("python_port.windows.subprocess.run") as run:
            run.return_value.returncode = 0
            run.return_value.stdout = "ok"
            run.return_value.stderr = ""
            self.assertEqual(run_command(["example.exe", "argument with spaces"]).stdout, "ok")
            self.assertFalse(run.call_args.kwargs["shell"])

    def test_command_errors_include_tool_output(self):
        with patch("python_port.windows.subprocess.run") as run:
            run.return_value.returncode = 5
            run.return_value.stdout = ""
            run.return_value.stderr = "access denied"
            with self.assertRaisesRegex(ToolkitError, "access denied"):
                run_command(["example.exe"])

    def test_unmount_requires_explicit_action(self):
        args = build_parser().parse_args(["unmount", "C:/mount", "--discard"])
        self.assertTrue(args.discard)
        with self.assertRaises(SystemExit):
            build_parser().parse_args(["unmount", "C:/mount"])

    def test_driver_removal_requires_yes_switch(self):
        args = build_parser().parse_args(["driver-remove", "oem12.inf", "--yes"])
        self.assertTrue(args.yes)


if __name__ == "__main__":
    unittest.main()
