"""JSON report renderer."""

from __future__ import annotations

from repro_checker.models.report import AssessmentReport


def render_json(report: AssessmentReport) -> str:
    """Serialize an AssessmentReport to a pretty-printed JSON string."""
    return report.model_dump_json(indent=2)
