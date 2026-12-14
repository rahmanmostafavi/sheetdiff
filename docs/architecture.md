# Architecture

SheetDiff is organized into three layers:

- **Readers** (`readers.py`): convert CSV and XLSX files into lists of row dictionaries.
- **Core** (`models.py`, `engine.py`): validate keys and compare records without depending on a user interface.
- **Interfaces** (`cli.py`, `gui.py`): expose the core to users.

The core comparison algorithm indexes each input by a tuple made from the selected key columns. It then calculates added keys, removed keys, and shared keys whose non-key values differ.

This separation allows future interfaces and report formats to reuse the same comparison behavior.
