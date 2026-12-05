"""Command-line interface for list_hid."""

import argparse
from collections.abc import Sequence

from list_hid import __version__
from list_hid.scanner import list_hid_devices


def build_parser() -> argparse.ArgumentParser:
    """Create and return the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="list-hid",
        description="Scan USB HID devices and evaluate interface category parameters.",
    )
    parser.add_argument(
        "-t",
        "--type",
        choices=["all", "keyboard", "mouse"],
        default="all",
        help="Specify the type of HID device to filter by (default: %(default)s).",
    )
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Parse CLI arguments and run the USB HID device scan."""
    parser = build_parser()
    args = parser.parse_args(argv)
    list_hid_devices(device_type=args.type)
    return 0
