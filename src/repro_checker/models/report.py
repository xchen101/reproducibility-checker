"""Assessment report models."""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum

from pydantic import BaseModel, Field


class Badge(StrEnum):
    gold = "GOLD"
    silver = "SILVER"
    bronze = "BRONZE"
    needs_improvement = "NEEDS IMPROVEMENT"
    insufficient = "INSUFFICIENT EVIDENCE"


class Severity(StrEnum):
    critical = "critical"
    major = "major"
    minor = "minor"


class Priority(StrEnum):
    high = "high"
    medium = "medium"
    low = "low"


class DimensionScore(BaseModel):
    name: str
    score: float
    max_possible: float = 100.0
    details: list[str] = Field(default_factory=list)


class Gap(BaseModel):
    category: str
    severity: Severity = Severity.minor
    description: str = ""
    fair_principle: str = ""


class Recommendation(BaseModel):
    gap_category: str
    action: str
    priority: Priority = Priority.medium


class AssessmentReport(BaseModel):
    doi: str
    title: str = ""
    assessed_at: datetime = Field(default_factory=lambda: datetime.now(tz=UTC))
    evidence_completeness: DimensionScore = Field(
        default_factory=lambda: DimensionScore(name="Evidence Completeness", score=0)
    )
    accessibility: DimensionScore = Field(
        default_factory=lambda: DimensionScore(name="Accessibility", score=0)
    )
    interoperability: DimensionScore = Field(
        default_factory=lambda: DimensionScore(name="Interoperability", score=0)
    )
    reusability: DimensionScore = Field(
        default_factory=lambda: DimensionScore(name="Reusability", score=0)
    )
    composite_score: float = 0.0
    badge: Badge = Badge.insufficient
    gaps: list[Gap] = Field(default_factory=list)
    recommendations: list[Recommendation] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
