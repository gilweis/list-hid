"""list_hid: Scan and classify connected USB HID devices."""

from list_hid.scanner import (
    GENERIC_DESKTOP_USAGE_PAGE,
    GENERIC_DESKTOP_USAGES,
    get_hid_categories,
    list_hid_devices,
)

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "GENERIC_DESKTOP_USAGE_PAGE",
    "GENERIC_DESKTOP_USAGES",
    "get_hid_categories",
    "list_hid_devices",
]
