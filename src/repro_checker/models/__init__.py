"""Data models for the reproducibility checker."""

from repro_checker.models.paper import Author, License, Paper
from repro_checker.models.report import (
    AssessmentReport,
    DimensionScore,
    Gap,
    Recommendation,
)
from repro_checker.models.resources import AccessibilityResult, LinkedResource

__all__ = [
    "Author",
    "License",
    "Paper",
    "LinkedResource",
    "AccessibilityResult",
    "DimensionScore",
    "Gap",
    "Recommendation",
    "AssessmentReport",
]
