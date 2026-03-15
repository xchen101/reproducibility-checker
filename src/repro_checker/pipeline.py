"""Pipeline orchestrator — runs the full assessment workflow."""

from __future__ import annotations

import logging

from repro_checker.discovery import DiscoveryResult, discover_resources
from repro_checker.models.report import AssessmentReport
from repro_checker.reporting import render_json, render_markdown
from repro_checker.resolvers import resolve_and_merge
from repro_checker.scoring.engine import compute_scores
from repro_checker.scoring.gaps import generate_recommendations, identify_gaps
from repro_checker.verifiers.generic import verify_resources

logger = logging.getLogger(__name__)


async def run_assessment(doi: str, output_format: str) -> str:
    """Run the full reproducibility assessment pipeline.

    Steps: resolve → discover → verify → score → gaps → report → render
    """
    errors: list[str] = []

    # 1. Resolve metadata from CrossRef, OpenAlex, DataCite
    paper, resources = await resolve_and_merge(doi)

    if not paper.title:
        errors.append(f"Could not retrieve title for DOI {doi}")

    # 2. Discover and classify resources
    discovery: DiscoveryResult = discover_resources(paper, resources)

    # 3. Verify accessibility of linked resources
    non_article_resources = [
        r for r in discovery.resources if r.resource_type.value != "article"
    ]
    accessibility_results = await verify_resources(non_article_resources)

    # 4. Score all dimensions
    evidence, accessibility, interoperability, reusability, composite, badge = (
        compute_scores(paper, discovery, accessibility_results)
    )

    # 5. Identify gaps and generate recommendations
    gaps = identify_gaps(discovery, paper, accessibility_results)
    recommendations = generate_recommendations(gaps)

    # 6. Build report
    report = AssessmentReport(
        doi=doi,
        title=paper.title,
        evidence_completeness=evidence,
        accessibility=accessibility,
        interoperability=interoperability,
        reusability=reusability,
        composite_score=composite,
        badge=badge,
        gaps=gaps,
        recommendations=recommendations,
        errors=errors,
    )

    # 7. Render output
    if output_format == "json":
        return render_json(report)
    return render_markdown(report, resources=discovery.resources)
