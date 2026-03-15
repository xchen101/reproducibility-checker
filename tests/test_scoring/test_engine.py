"""Tests for the scoring engine."""

from __future__ import annotations

from repro_checker.discovery import DiscoveryResult
from repro_checker.models.paper import License, MetadataSource, OpenAccessStatus, Paper
from repro_checker.models.report import Badge
from repro_checker.models.resources import (
    AccessibilityResult,
    IdentifierType,
    LinkedResource,
    ResourceType,
)
from repro_checker.scoring.engine import (
    compute_scores,
    score_accessibility,
    score_evidence_completeness,
)
from repro_checker.scoring.rubric import get_badge


def _paper(**kwargs) -> Paper:  # type: ignore[no-untyped-def]
    defaults = {"doi": "10.1234/test"}
    defaults.update(kwargs)
    return Paper(**defaults)


def _discovery(**kwargs) -> DiscoveryResult:  # type: ignore[no-untyped-def]
    defaults = {"resources": []}
    defaults.update(kwargs)
    return DiscoveryResult(**defaults)


def test_badge_thresholds() -> None:
    assert get_badge(85) == Badge.gold
    assert get_badge(65) == Badge.silver
    assert get_badge(45) == Badge.bronze
    assert get_badge(25) == Badge.needs_improvement
    assert get_badge(10) == Badge.insufficient


def test_evidence_completeness_full_score() -> None:
    discovery = _discovery(
        has_dataset=True,
        has_code=True,
        has_data_availability_statement=True,
        has_supplementary=True,
    )
    paper = _paper(
        licenses=[License(url="https://creativecommons.org/licenses/by/4.0", is_open=True)],
        reference_count=50,
    )
    score = score_evidence_completeness(discovery, paper)
    assert score.score == 100.0


def test_evidence_completeness_zero() -> None:
    discovery = _discovery()
    paper = _paper()
    score = score_evidence_completeness(discovery, paper)
    assert score.score == 0.0


def test_accessibility_gold_oa() -> None:
    paper = _paper(open_access_status=OpenAccessStatus.gold)
    score = score_accessibility(paper, [])
    assert score.score == 25.0  # OA points only, no resources


def test_accessibility_with_resources() -> None:
    resource = LinkedResource(
        identifier="10.5281/zenodo.123",
        identifier_type=IdentifierType.doi,
        resource_type=ResourceType.dataset,
    )
    results = [
        AccessibilityResult(resource=resource, http_status=200, is_accessible=True)
    ]
    paper = _paper(open_access_status=OpenAccessStatus.gold)
    score = score_accessibility(paper, results)
    # 25 (OA) + 25 (accessible) + 25 (DOI) + 25 (no auth) = 100
    assert score.score == 100.0


def test_compute_scores_returns_all() -> None:
    paper = _paper(
        open_access_status=OpenAccessStatus.hybrid,
        licenses=[License(url="https://creativecommons.org/licenses/by/4.0", is_open=True)],
        reference_count=130,
        metadata_sources=[
            MetadataSource.crossref, MetadataSource.openalex, MetadataSource.datacite,
        ],
    )
    discovery = _discovery(
        has_dataset=True,
        has_code=True,
        has_data_availability_statement=True,
        has_preregistration=True,
    )
    evidence, accessibility, interop, reuse, composite, badge = compute_scores(
        paper, discovery, []
    )
    assert evidence.score > 0
    assert composite > 0
    assert badge in Badge
