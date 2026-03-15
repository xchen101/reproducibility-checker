"""Markdown report renderer using a Jinja2 template."""

from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from repro_checker.models.report import AssessmentReport
from repro_checker.models.resources import LinkedResource


def render_markdown(
    report: AssessmentReport,
    resources: list[LinkedResource] | None = None,
) -> str:
    """Render an AssessmentReport as a Markdown string.

    Args:
        report: The completed assessment report.
        resources: Optional list of linked resources discovered during assessment.

    Returns:
        A Markdown-formatted string ready to write to a file or stdout.
    """
    template_dir = Path(__file__).parent / "templates"
    env = Environment(loader=FileSystemLoader(str(template_dir)), keep_trailing_newline=True)
    template = env.get_template("report.md.j2")
    return template.render(report=report, resources=resources or [])
