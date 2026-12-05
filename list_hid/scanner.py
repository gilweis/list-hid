"""USB HID device enumeration, classification, and formatting helpers."""

from collections.abc import Mapping
from typing import Any

import hid

GENERIC_DESKTOP_USAGE_PAGE = 0x01

GENERIC_DESKTOP_USAGES: dict[int, str] = {
    1: "Pointer",
    2: "Mouse",
    4: "Joystick",
    5: "Gamepad",
    6: "Keyboard",
    7: "Keypad",
    8: "Multi-axis Controller",
}

_GAMING_KEYWORDS = ("gamepad", "controller", "joystick")


def get_hid_categories(
    usage_page: int,
    usage: int,
    product_name: str | None,
) -> list[str]:
    """Identify device categories from USB-IF Usage IDs and product name fallbacks."""
    categories: list[str] = []
    product_lower = (product_name or "").lower()

    if usage_page == GENERIC_DESKTOP_USAGE_PAGE and usage in GENERIC_DESKTOP_USAGES:
        categories.append(GENERIC_DESKTOP_USAGES[usage])

    if "keyboard" in product_lower and "Keyboard" not in categories:
        categories.append("Keyboard (Detected via text match)")
    if (
        ("mouse" in product_lower or "pointer" in product_lower)
        and "Mouse" not in categories
    ):
        categories.append("Mouse (Detected via text match)")
    if (
        any(keyword in product_lower for keyword in _GAMING_KEYWORDS)
        and not any(category in categories for category in ("Joystick", "Gamepad"))
    ):
        categories.append("Gaming Controller (Detected via text match)")

    return categories if categories else ["Generic / Other HID Device"]


def _matches_filter(categories: list[str], filter_choice: str) -> bool:
    """Return whether detected categories match the requested CLI filter."""
    if filter_choice == "keyboard":
        return any("keyboard" in category.lower() for category in categories)
    if filter_choice == "mouse":
        return any("mouse" in category.lower() for category in categories)
    return True


def _format_property_value(key: str, value: Any) -> str:
    """Format a device metadata value for console output."""
    if isinstance(value, bytes):
        value = value.decode("utf-8", errors="ignore")

    if (
        key in ("vendor_id", "product_id")
        and isinstance(value, int)
        and not isinstance(value, bool)
    ):
        return f"{value} (0x{value:04X})"

    return str(value)


def _print_device(
    index: int,
    product_name: str,
    categories: list[str],
    device: Mapping[str, Any],
) -> None:
    """Print formatted category and metadata details for a single HID device."""
    print(f"📦 DEVICE #{index}: {product_name}")
    print("-" * 40)
    print(f"  {'[Device Categories]':<25} : {', '.join(categories)}")
    print("-" * 40)

    for key, value in sorted(device.items()):
        formatted_value = _format_property_value(key, value)
        print(f"  {key:<25} : {formatted_value}")

    print("=" * 60)


def list_hid_devices(device_type: str = "all") -> int:
    """Scan USB HID devices, classify interfaces, and print device metadata.

    Returns the number of matching devices printed.
    """
    filter_choice = device_type.lower().strip()
    print(
        f"Scanning for {filter_choice} USB HID devices (including categories)...\n"
        + "=" * 60
    )

    devices = hid.enumerate()
    if not devices:
        print("No HID devices found.")
        return 0

    found_count = 0
    for device in devices:
        product_name = device.get("product_string", "Unknown Product") or "Unknown Product"
        usage_page = device.get("usage_page", 0)
        usage = device.get("usage", 0)

        detected_categories = get_hid_categories(usage_page, usage, product_name)
        if not _matches_filter(detected_categories, filter_choice):
            continue

        found_count += 1
        _print_device(found_count, product_name, detected_categories, device)

    if found_count == 0:
        print(f"No devices found matching the '{filter_choice}' filter.")

    return found_count
