# SheetDiff

**Open-source Excel and CSV comparison tool with Desktop UI and CLI.**

SheetDiff compares two tabular files by one or more key columns. It detects added, removed, and modified records even when row order differs.

## Features

- Compare CSV and XLSX files.
- Match records using a single key or a composite key.
- Detect added, removed, and modified rows.
- Report changed columns with before/after values.
- Select an Excel worksheet.
- Export machine-readable JSON, standalone HTML, and formatted Excel reports.
- Use from the command line or a desktop interface.

## Quick start

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/rahmanmostafavi/sheetdiff.git
cd sheetdiff
uv sync --extra dev
uv run sheetdiff compare old.xlsx new.xlsx --key id --output diff.json\nuv run sheetdiff compare old.xlsx new.xlsx --key id --output diff.html\nuv run sheetdiff compare old.xlsx new.xlsx --key id --output diff.xlsx
```

For CSV files:

```bash
uv run sheetdiff compare old.csv new.csv --key id
```

For a composite key:

```bash
uv run sheetdiff compare old.xlsx new.xlsx --key id --key region
```

Choose a worksheet:

```bash
uv run sheetdiff compare old.xlsx new.xlsx --key id --sheet "Data"
```

Launch the desktop application (install the optional GUI dependency):

```bash
uv sync --extra desktop
uv run sheetdiff-gui
```

## Windows executables

Each successful push to the main branch triggers a Windows build after tests pass. The `sheetdiff-windows` artifact contains the desktop application folder (`SheetDiff/SheetDiff.exe` and its runtime files) and `sheetdiff-cli.exe`. Download it from the workflow run; artifacts are retained for 14 days. A signed installer is not included yet.

## Report formats\n\nUse `--output` with a `.json`, `.html`, or `.xlsx` extension. SheetDiff selects the matching exporter automatically; `--format json|html|xlsx` can also be supplied explicitly. The Excel workbook contains Summary, Added, Removed, and Modified worksheets. The HTML report is self-contained and suitable for sharing.\n\n## JSON output

The report contains three collections:

- `added`: records found only in the new file.
- `removed`: records found only in the old file.
- `modified`: matching records with one or more changed columns.

Each modified field includes its old and new values. The report also includes summary counts and the selected key columns.

## Current limitations

- The desktop UI is intentionally minimal; advanced filtering and large-file progress reporting are not included.
- Matching is exact; fuzzy matching is not included.
- Formula results and cell formatting are not compared.
- CSV encoding is detected as UTF-8 with BOM support; other encodings should be converted to UTF-8.
- XLSX formulas are read as stored values; SheetDiff does not calculate formulas.
- Large-file streaming and progress reporting are not included yet.

## Development

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
```

## Roadmap

- [x] CSV and XLSX readers
- [x] Key-based comparison
- [x] Added, removed, and modified record detection
- [x] CLI and JSON report
- [x] Desktop comparison workflow and JSON export
- [x] HTML and Excel reports
- [ ] Large-file optimization

## License

MIT. See [LICENSE](LICENSE).
