"""Scoring rubric: dimension weights, badge thresholds, and badge assignment."""

from __future__ import annotations

from repro_checker.models.report import Badge

# Weights must sum to 1.0.
DIMENSION_WEIGHTS: dict[str, float] = {
    "evidence_completeness": 0.30,
    "accessibility": 0.25,
    "interoperability": 0.20,
    "reusability": 0.25,
}

# Ordered from highest threshold to lowest; first match wins.
BADGE_THRESHOLDS: list[tuple[float, Badge]] = [
    (80.0, Badge.gold),
    (60.0, Badge.silver),
    (40.0, Badge.bronze),
    (20.0, Badge.needs_improvement),
    (0.0, Badge.insufficient),
]


def get_badge(composite_score: float) -> Badge:
    """Return the badge corresponding to *composite_score* (0–100)."""
    for threshold, badge in BADGE_THRESHOLDS:
        if composite_score >= threshold:
            return badge
    return Badge.insufficient
