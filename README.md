# list_hid

A command-line utility and Python package to scan connected USB HID (Human Interface Device) devices, classify their interface categories using official USB-IF Generic Desktop Usage IDs (`0x01`) and product-name fallbacks, and display all available metadata properties.

## Features

- Enumerates connected USB HID devices via `hidapi`.
- Maps USB-IF Generic Desktop Controls (`Usage Page 0x01`) usage IDs (`Pointer`, `Mouse`, `Joystick`, `Gamepad`, `Keyboard`, `Keypad`, `Multi-axis Controller`).
- Falls back to product-name keyword detection for non-standard or custom-driver HID devices.
- Filters results by device type: `all`, `keyboard`, or `mouse`.
- Formats `vendor_id` and `product_id` in both decimal and hexadecimal (`0xXXXX`), and safely decodes byte-string properties.

## Installation

Create/activate a virtual environment and install dependencies:

```bash
pip install -r requirements.txt
```

To install the package in editable mode with development tools:

```bash
pip install -e ".[dev]"
```

## Usage

Run via the installed console script or module runner:

```bash
list-hid
python -m list_hid
```

Filter by device category:

```bash
list-hid --type keyboard
list-hid -t mouse
list-hid -t all
```

Check version or help:

```bash
list-hid --version
list-hid --help
```

## Project Structure

```text
hid_list/
├── list_hid/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   └── scanner.py
├── tests/
│   ├── __init__.py
│   ├── test_cli.py
│   └── test_scanner.py
├── CHANGELOG.md
├── LICENSE
├── README.md
├── pyproject.toml
└── requirements.txt
```

## Development

Run the test suite:

```bash
pytest
```

Run `pylint`:

```bash
pylint list_hid tests
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
