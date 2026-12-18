import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from python_port.setup_manager import (
    ADK_INSTALL_ARGUMENTS,
    Prerequisite,
    _powershell_quote,
    load_state,
    render_report,
    run_first_start_setup,
    save_state,
)


class SetupManagerTests(unittest.TestCase):
    def test_adk_setup_selects_deployment_tools_only(self):
        self.assertIn("OptionId.DeploymentTools", ADK_INSTALL_ARGUMENTS)
        self.assertEqual(ADK_INSTALL_ARGUMENTS[0], "/quiet")

    def test_powershell_single_quote_escaping(self):
        self.assertEqual(_powershell_quote("C:\\Program Files\\O'Brien"), "'C:\\Program Files\\O''Brien'")

    def test_prerequisite_report_marks_required_and_optional_items(self):
        report = render_report([
            Prerequisite("DISM", True, True, "C:/Windows/System32/dism.exe"),
            Prerequisite("Oscdimg", False, False, "ISO creation only"),
        ])
        self.assertIn("[OK] DISM", report)
        self.assertIn("[OPTIONAL] Oscdimg", report)

    def test_setup_state_round_trips(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "bootstrap.json"
            save_state({"first_run_setup_version": "0.3.0"}, target)
            self.assertEqual(load_state(target)["first_run_setup_version"], "0.3.0")

    def test_noninteractive_first_run_defers_adk_prompt_until_gui(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "bootstrap.json"
            setup_result = "Build tools ready"
            with ExitStack() as stack:
                stack.enter_context(patch("python_port.setup_manager.state_file", return_value=target))
                stack.enter_context(patch("python_port.setup_manager.is_windows", return_value=True))
                stack.enter_context(patch("python_port.setup_manager.sys.stdin.isatty", return_value=False))
                stack.enter_context(patch(
                    "python_port.setup_manager.detect_prerequisites",
                    return_value=[Prerequisite("Oscdimg (Windows ADK)", False, False, "ISO creation")]
                ))
                setup = stack.enter_context(patch(
                    "python_port.setup_manager.run_setup", return_value=setup_result
                ))
                self.assertEqual(run_first_start_setup(), setup_result)
                self.assertTrue(load_state(target)["adk_prompt_deferred"])
                gui_parent = object()
                self.assertEqual(run_first_start_setup(parent=gui_parent), setup_result)
                self.assertEqual(setup.call_count, 2)
                self.assertFalse(load_state(target)["adk_prompt_deferred"])

    def test_first_start_setup_runs_once_per_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "bootstrap.json"
            with patch("python_port.setup_manager.state_file", return_value=target), \
                 patch("python_port.setup_manager.run_setup", return_value="Setup complete") as setup:
                self.assertEqual(run_first_start_setup(), "Setup complete")
                self.assertIsNone(run_first_start_setup())
                setup.assert_called_once_with(parent=None)


if __name__ == "__main__":
    unittest.main()
