"""Command-line interface."""

import json
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from sheetdiff.engine import ComparisonError, compare_records
from sheetdiff.readers import InputFileError, read_table

app = typer.Typer(help="Compare CSV and Excel files by key columns.")
console = Console()


@app.command()
def compare(
    old_file: Path = typer.Argument(..., exists=True, readable=True),
    new_file: Path = typer.Argument(..., exists=True, readable=True),
    key: list[str] = typer.Option(..., "--key", "-k", help="Key column; repeat for composite keys."),
    sheet: str | None = typer.Option(None, "--sheet", help="Worksheet name for XLSX files."),
    output: Path | None = typer.Option(None, "--output", "-o", help="Write JSON report to this path."),
) -> None:
    """Compare two tabular files."""
    try:
        old_rows = read_table(old_file, sheet)
        new_rows = read_table(new_file, sheet)
        result = compare_records(old_rows, new_rows, key)
    except (InputFileError, ComparisonError) as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(code=2) from exc

    report = json.dumps(result.to_dict(), ensure_ascii=False, indent=2, default=str)
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(report + "\n", encoding="utf-8")
        console.print(f"JSON report written to {output}")
    else:
        table = Table(title="SheetDiff summary")
        table.add_column("Change")
        table.add_column("Rows", justify="right")
        table.add_row("Added", str(len(result.added)))
        table.add_row("Removed", str(len(result.removed)))
        table.add_row("Modified", str(len(result.modified)))
        console.print(table)
        console.print(report)


if __name__ == "__main__":
    app()
