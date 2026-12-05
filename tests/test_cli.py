"""Unit tests for list_hid.cli."""

from contextlib import redirect_stdout
import io
import unittest
from unittest.mock import patch

from list_hid import __version__
from list_hid.cli import build_parser, main


class TestCli(unittest.TestCase):
    """Tests for the command-line argument parser and entrypoint."""

    def test_default_arguments_call_list_hid_devices_all(self) -> None:
        """Running with no arguments scans all HID devices and returns 0."""
        with patch("list_hid.cli.list_hid_devices", return_value=0) as mock_list:
            exit_code = main([])

        self.assertEqual(exit_code, 0)
        mock_list.assert_called_once_with(device_type="all")

    def test_type_flag_passes_selected_filter(self) -> None:
        """Short and long --type flags forward the chosen device filter."""
        with patch("list_hid.cli.list_hid_devices", return_value=1) as mock_list:
            self.assertEqual(main(["-t", "keyboard"]), 0)
            mock_list.assert_called_with(device_type="keyboard")

            self.assertEqual(main(["--type", "mouse"]), 0)
            mock_list.assert_called_with(device_type="mouse")

    def test_invalid_type_exits_with_error(self) -> None:
        """Unsupported --type choices fail argument parsing."""
        parser = build_parser()
        with patch("sys.stderr", new=io.StringIO()):
            with self.assertRaises(SystemExit) as ctx:
                parser.parse_args(["--type", "joystick"])
        self.assertNotEqual(ctx.exception.code, 0)

    def test_version_flag_outputs_version(self) -> None:
        """--version prints the package version and exits cleanly."""
        buf = io.StringIO()
        with redirect_stdout(buf):
            with self.assertRaises(SystemExit) as ctx:
                main(["--version"])
        self.assertEqual(ctx.exception.code, 0)
        self.assertIn(__version__, buf.getvalue())


if __name__ == "__main__":
    unittest.main()
