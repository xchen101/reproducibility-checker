"""CLI entry point for repro-checker."""

from __future__ import annotations

import asyncio
from enum import StrEnum

import typer
from rich.console import Console

from repro_checker.pipeline import run_assessment

app = typer.Typer(
    name="repro-check",
    help="Assess reproducibility readiness of a research paper from its DOI.",
)
console = Console()


class OutputFormat(StrEnum):
    json = "json"
    markdown = "markdown"


@app.command()
def check(
    doi: str = typer.Argument(help="DOI of the paper to assess (e.g. 10.1038/s41586-025-08888-1)"),
    format: OutputFormat = typer.Option(
        OutputFormat.markdown, "--format", "-f", help="Output format"
    ),
) -> None:
    """Assess reproducibility readiness of a research paper."""
    console.print(f"[bold]Assessing DOI:[/bold] {doi}")
    result = asyncio.run(run_assessment(doi, format.value))
    console.print(result)


if __name__ == "__main__":
    app()
