"""Unit tests for list_hid.scanner."""

from contextlib import redirect_stdout
import io
import unittest
from unittest.mock import patch

from list_hid.scanner import get_hid_categories, list_hid_devices


class TestGetHidCategories(unittest.TestCase):
    """Tests for USB HID category detection."""

    def test_generic_desktop_usage_mappings(self) -> None:
        """Standard Usage Page 0x01 IDs map to expected category names."""
        cases = (
            (1, "Pointer"),
            (2, "Mouse"),
            (4, "Joystick"),
            (5, "Gamepad"),
            (6, "Keyboard"),
            (7, "Keypad"),
            (8, "Multi-axis Controller"),
        )
        for usage_id, label in cases:
            with self.subTest(usage_id=usage_id):
                self.assertEqual(get_hid_categories(1, usage_id, "Generic Device"), [label])

    def test_text_fallback_matches_without_generic_usage(self) -> None:
        """Non-standard usage pages fall back to product name keyword matching."""
        self.assertEqual(
            get_hid_categories(0xFF00, 1, "Custom Mechanical Keyboard"),
            ["Keyboard (Detected via text match)"],
        )
        self.assertEqual(
            get_hid_categories(0xFF00, 1, "Wireless Trackball Pointer"),
            ["Mouse (Detected via text match)"],
        )
        self.assertEqual(
            get_hid_categories(0xFF00, 1, "Pro Flight Controller"),
            ["Gaming Controller (Detected via text match)"],
        )

    def test_no_duplicate_text_fallback_when_usage_already_matches(self) -> None:
        """Text fallback is skipped when the standard usage already provides the category."""
        self.assertEqual(get_hid_categories(1, 6, "USB Keyboard"), ["Keyboard"])
        self.assertEqual(get_hid_categories(1, 2, "Gaming Mouse"), ["Mouse"])
        self.assertEqual(get_hid_categories(1, 5, "USB Gamepad Controller"), ["Gamepad"])

    def test_unknown_device_and_none_product_name(self) -> None:
        """Unrecognized devices return the generic category safely even for None names."""
        self.assertEqual(
            get_hid_categories(0xFF00, 0x99, None),
            ["Generic / Other HID Device"],
        )


class TestListHidDevices(unittest.TestCase):
    """Tests for HID enumeration, filtering, and output formatting."""

    def test_no_devices_found(self) -> None:
        """Empty enumeration prints a clear message and returns zero."""
        buf = io.StringIO()
        with patch("list_hid.scanner.hid.enumerate", return_value=[]):
            with redirect_stdout(buf):
                count = list_hid_devices()

        self.assertEqual(count, 0)
        self.assertIn("No HID devices found.", buf.getvalue())

    def test_filtering_and_formatting(self) -> None:
        """Devices are filtered by category and formatted with hex IDs and decoded paths."""
        sample_devices = [
            {
                "product_string": "Keychron K2",
                "usage_page": 1,
                "usage": 6,
                "vendor_id": 0x1234,
                "product_id": 0x00AB,
                "path": b"\\dev\\hid0\xff",
            },
            {
                "product_string": "Logitech MX Master",
                "usage_page": 1,
                "usage": 2,
                "vendor_id": 0x046D,
                "product_id": 0xB023,
                "path": b"\\dev\\hid1",
            },
            {
                "product_string": "",
                "usage_page": 0xFF00,
                "usage": 1,
                "vendor_id": 100,
                "product_id": 200,
                "path": b"\\dev\\hid2",
            },
        ]

        with patch("list_hid.scanner.hid.enumerate", return_value=sample_devices):
            all_buf = io.StringIO()
            with redirect_stdout(all_buf):
                all_count = list_hid_devices("all")
            all_output = all_buf.getvalue()
            self.assertEqual(all_count, 3)
            self.assertIn("DEVICE #1: Keychron K2", all_output)
            self.assertIn("4660 (0x1234)", all_output)
            self.assertIn("171 (0x00AB)", all_output)
            self.assertIn("\\dev\\hid0", all_output)
            self.assertIn("DEVICE #3: Unknown Product", all_output)

            kb_buf = io.StringIO()
            with redirect_stdout(kb_buf):
                kb_count = list_hid_devices("keyboard")
            kb_output = kb_buf.getvalue()
            self.assertEqual(kb_count, 1)
            self.assertIn("Keychron K2", kb_output)
            self.assertNotIn("Logitech MX Master", kb_output)

            mouse_buf = io.StringIO()
            with redirect_stdout(mouse_buf):
                mouse_count = list_hid_devices("MOUSE")
            mouse_output = mouse_buf.getvalue()
            self.assertEqual(mouse_count, 1)
            self.assertIn("Logitech MX Master", mouse_output)
            self.assertNotIn("Keychron K2", mouse_output)

    def test_no_matching_devices_for_filter(self) -> None:
        """Filtering out all devices prints the no-match message and returns zero."""
        sample_devices = [
            {
                "product_string": "Logitech Mouse",
                "usage_page": 1,
                "usage": 2,
                "vendor_id": 0x046D,
                "product_id": 0xC077,
            }
        ]
        buf = io.StringIO()
        with patch("list_hid.scanner.hid.enumerate", return_value=sample_devices):
            with redirect_stdout(buf):
                count = list_hid_devices("keyboard")

        self.assertEqual(count, 0)
        self.assertIn("No devices found matching the 'keyboard' filter.", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
