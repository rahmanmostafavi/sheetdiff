"""Command-line interface."""

import json
from pathlib import Path
from typing import Literal

import typer
from rich.console import Console
from rich.table import Table

from sheetdiff.engine import ComparisonError, compare_records
from sheetdiff.readers import InputFileError, read_table
from sheetdiff.reports import export_html, export_xlsx
from pathlib import Path
from typing import Literal
import typer
from rich.console import Console
from rich.table import Table
from sheetdiff.engine import ComparisonError, compare_records
from sheetdiff.readers import InputFileError, read_table
from sheetdiff.reports import export_html, export_xlsx

app = typer.Typer(help="Compare CSV and Excel files by key columns.")
console = Console()


@app.command()
def compare(
    old_file: Path = typer.Argument(..., exists=True, readable=True),
    new_file: Path = typer.Argument(..., exists=True, readable=True),
    key: list[str] = typer.Option(..., "--key", "-k", help="Key column; repeat for composite keys."),
    sheet: str | None = typer.Option(None, "--sheet", help="Worksheet name for XLSX files."),
    output: Path | None = typer.Option(None, "--output", "-o", help="Write a report to this path."),
    format: Literal["auto", "json", "html", "xlsx"] = typer.Option(
        "auto", "--format", help="Report format; auto uses the output extension."
    ),
) -> None:
    """Compare two tabular files."""
    try:
        result = compare_records(read_table(old_file, sheet), read_table(new_file, sheet), key)
    except (InputFileError, ComparisonError) as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(code=2) from exc

    selected = format
    if selected == "auto":
        selected = output.suffix.lower().lstrip(".") if output else "json"
    if selected not in {"json", "html", "xlsx"}:
        console.print("[red]Error:[/red] Use .json, .html, or .xlsx for the output file.")
        raise typer.Exit(code=2)
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        if selected == "json":
            output.write_text(json.dumps(result.to_dict(), ensure_ascii=False,
                                         indent=2, default=str) + "\n", encoding="utf-8")
        elif selected == "html":
            export_html(result, output)
        else:
            export_xlsx(result, output)
        console.print(f"{selected.upper()} report written to {output}")
        return
    table = Table(title="SheetDiff summary")
    table.add_column("Change")
    table.add_column("Rows", justify="right")
    table.add_row("Added", str(len(result.added)))
    table.add_row("Removed", str(len(result.removed)))
    table.add_row("Modified", str(len(result.modified)))
    console.print(table)


if __name__ == "__main__":
    app()
