"""Scoring engine — four FAIR-aligned dimension scorers plus composite roll-up."""

from __future__ import annotations

from typing import TYPE_CHECKING

from repro_checker.models.paper import OpenAccessStatus, Paper
from repro_checker.models.report import Badge, DimensionScore
from repro_checker.models.resources import AccessibilityResult, IdentifierType
from repro_checker.scoring.rubric import DIMENSION_WEIGHTS, get_badge

if TYPE_CHECKING:
    from repro_checker.discovery import DiscoveryResult


# ---------------------------------------------------------------------------
# Dimension 1 — Evidence Completeness (max 100)
# ---------------------------------------------------------------------------

def score_evidence_completeness(
    discovery: DiscoveryResult, paper: Paper
) -> DimensionScore:
    """Score how much reproducibility evidence exists for the paper.

    Rubric (total 100 pts):
        25 — dataset linked
        25 — code/software linked
        15 — Data Availability Statement present
        15 — supplementary material present
        10 — at least one open license
        10 — reference list is non-empty
    """
    score = 0.0
    details: list[str] = []

    if discovery.has_dataset:
        score += 25
        details.append("Dataset linked (+25)")
    else:
        details.append("No dataset linked (0/25)")

    if discovery.has_code:
        score += 25
        details.append("Code/software linked (+25)")
    else:
        details.append("No code/software linked (0/25)")

    if discovery.has_data_availability_statement:
        score += 15
        details.append("Data Availability Statement present (+15)")
    else:
        details.append("No Data Availability Statement found (0/15)")

    if discovery.has_supplementary:
        score += 15
        details.append("Supplementary material present (+15)")
    else:
        details.append("No supplementary material found (0/15)")

    has_open_license = any(lic.is_open for lic in paper.licenses)
    if has_open_license:
        score += 10
        open_labels = [lic.label for lic in paper.licenses if lic.is_open]
        details.append(f"Open license detected: {', '.join(open_labels) or 'yes'} (+10)")
    else:
        details.append("No open license detected (0/10)")

    if paper.reference_count > 0:
        score += 10
        details.append(f"Reference list present ({paper.reference_count} references) (+10)")
    else:
        details.append("No references recorded (0/10)")

    return DimensionScore(
        name="Evidence Completeness",
        score=score,
        max_possible=100.0,
        details=details,
    )


# ---------------------------------------------------------------------------
# Dimension 2 — Accessibility (max 100)
# ---------------------------------------------------------------------------

def score_accessibility(
    paper: Paper,
    accessibility_results: list[AccessibilityResult],
) -> DimensionScore:
    """Score how accessible the paper and its linked resources are.

    Rubric (total 100 pts):
        25 — Open-access status of the paper itself
        25 — Proportion of resources whose URLs resolve successfully
        25 — Proportion of resources identified by a persistent DOI
        25 — Proportion of resources that do not require authentication
    """
    score = 0.0
    details: list[str] = []

    # OA status
    oa_map: dict[OpenAccessStatus, float] = {
        OpenAccessStatus.gold: 25.0,
        OpenAccessStatus.hybrid: 25.0,
        OpenAccessStatus.green: 20.0,
        OpenAccessStatus.bronze: 15.0,
        OpenAccessStatus.closed: 5.0,
        OpenAccessStatus.unknown: 0.0,
    }
    oa_pts = oa_map.get(paper.open_access_status, 0.0)
    score += oa_pts
    details.append(
        f"Open-access status '{paper.open_access_status.value}' (+{oa_pts:.0f}/25)"
    )

    n = len(accessibility_results)
    if n == 0:
        details.append("No linked resources to check for URL resolution (0/25)")
        details.append("No linked resources to check for persistent IDs (0/25)")
        details.append("No linked resources to check for auth requirements (0/25)")
    else:
        # URLs resolve
        accessible_count = sum(1 for r in accessibility_results if r.is_accessible)
        url_pts = (accessible_count / n) * 25.0
        score += url_pts
        details.append(
            f"{accessible_count}/{n} linked resources accessible (+{url_pts:.1f}/25)"
        )

        # Persistent identifiers (DOIs)
        doi_count = sum(
            1 for r in accessibility_results
            if r.resource.identifier_type == IdentifierType.doi
        )
        pid_pts = (doi_count / n) * 25.0
        score += pid_pts
        details.append(
            f"{doi_count}/{n} resources use persistent DOI identifier (+{pid_pts:.1f}/25)"
        )

        # No auth required
        no_auth_count = sum(1 for r in accessibility_results if not r.requires_auth)
        auth_pts = (no_auth_count / n) * 25.0
        score += auth_pts
        details.append(
            f"{no_auth_count}/{n} resources require no authentication (+{auth_pts:.1f}/25)"
        )

    return DimensionScore(
        name="Accessibility",
        score=score,
        max_possible=100.0,
        details=details,
    )


# ---------------------------------------------------------------------------
# Dimension 3 — Interoperability (max 100)
# ---------------------------------------------------------------------------

_STANDARD_SCHEMA_REPOS = frozenset({"zenodo", "figshare", "dryad", "osf"})

# Relation-type keywords that indicate explicit cross-resource references.
_CITATION_RELATION_KEYWORDS = frozenset({"references", "cites", "isreferencedby", "iscitedby"})


def score_interoperability(
    paper: Paper,
    discovery: DiscoveryResult,
) -> DimensionScore:
    """Score how interoperable the paper's metadata and resources are.

    Rubric (total 100 pts):
        30 — Multiple metadata sources indexed (>=2 sources → 30, ==1 → 15)
        30 — Explicit cross-references between resources
        40 — Resources hosted in repositories that use standard metadata schemas
    """
    score = 0.0
    details: list[str] = []

    # Multiple metadata sources
    source_count = len(paper.metadata_sources)
    if source_count >= 2:
        score += 30
        source_names = [s.value for s in paper.metadata_sources]
        names = ", ".join(source_names)
        details.append(f"Indexed in {source_count} metadata sources ({names}) (+30/30)")
    elif source_count == 1:
        score += 15
        details.append(
            f"Indexed in only 1 metadata source ({paper.metadata_sources[0].value}) (+15/30)"
        )
    else:
        details.append("No metadata sources recorded (0/30)")

    # Cross-references between resources
    has_explicit_relation = any(
        any(kw in r.relation_type.lower() for kw in _CITATION_RELATION_KEYWORDS)
        for r in discovery.resources
    )
    if has_explicit_relation:
        score += 30
        details.append("Explicit cross-resource relation types found (+30/30)")
    elif paper.reference_count > 0:
        # Indirect evidence: paper has citations recorded
        score += 15
        details.append(
            f"No explicit resource cross-references, but paper has {paper.reference_count} "
            f"references (+15/30)"
        )
    else:
        details.append("No cross-references between resources detected (0/30)")

    # Standard schema repositories
    standard_repo_resources = [
        r for r in discovery.resources
        if any(kw in r.repository.lower() for kw in _STANDARD_SCHEMA_REPOS)
    ]
    if standard_repo_resources:
        score += 40
        repos_found = {r.repository for r in standard_repo_resources}
        details.append(
            f"Resources in standard-schema repos "
            f"({', '.join(sorted(repos_found))}) (+40/40)"
        )
    else:
        details.append(
            "No resources found in standard-schema repositories (Zenodo/Figshare/Dryad/OSF) (0/40)"
        )

    return DimensionScore(
        name="Interoperability",
        score=score,
        max_possible=100.0,
        details=details,
    )


# ---------------------------------------------------------------------------
# Dimension 4 — Reusability (max 100)
# ---------------------------------------------------------------------------

def score_reusability(
    paper: Paper,
    discovery: DiscoveryResult,
) -> DimensionScore:
    """Score how reusable/reproducible the linked artifacts are.

    Rubric (total 100 pts):
        40 — Open license on the paper
        20 — Environment specification present (placeholder)
        15 — Dependency/version pinning present (placeholder)
        15 — Tests present (placeholder)
        10 — Provenance/pre-registration documented
    """
    score = 0.0
    details: list[str] = []

    # Open license
    has_open_license = any(lic.is_open for lic in paper.licenses)
    if has_open_license:
        score += 40
        open_labels = [lic.label for lic in paper.licenses if lic.is_open]
        details.append(f"Open license present ({', '.join(open_labels) or 'yes'}) (+40/40)")
    else:
        details.append("No open license detected on the paper (0/40)")

    # Environment specification — requires repository inspection; placeholder
    details.append(
        "Environment specification check not yet implemented "
        "— requires repository inspection (0/20)"
    )

    # Version/dependency pinning — requires repository inspection; placeholder
    details.append(
        "Version/dependency pinning check not yet implemented "
        "— requires repository inspection (0/15)"
    )

    # Tests present — requires repository inspection; placeholder
    details.append(
        "Test suite detection not yet implemented — requires repository inspection (0/15)"
    )

    # Provenance via pre-registration
    if discovery.has_preregistration:
        score += 10
        details.append(
            "Pre-registration or protocol found, documenting provenance (+10/10)"
        )
    else:
        details.append("No pre-registration or protocol found (0/10)")

    return DimensionScore(
        name="Reusability",
        score=score,
        max_possible=100.0,
        details=details,
    )


# ---------------------------------------------------------------------------
# Composite roll-up
# ---------------------------------------------------------------------------

def compute_scores(
    paper: Paper,
    discovery: DiscoveryResult,
    accessibility_results: list[AccessibilityResult],
) -> tuple[DimensionScore, DimensionScore, DimensionScore, DimensionScore, float, Badge]:
    """Run all four dimension scorers and return scores, composite, and badge.

    Returns:
        (evidence_completeness, accessibility, interoperability, reusability,
         composite_score, badge)

    Composite formula:
        0.30 × evidence_completeness
      + 0.25 × accessibility
      + 0.20 × interoperability
      + 0.25 × reusability
    """
    evidence = score_evidence_completeness(discovery, paper)
    accessibility = score_accessibility(paper, accessibility_results)
    interoperability = score_interoperability(paper, discovery)
    reusability = score_reusability(paper, discovery)

    composite = (
        DIMENSION_WEIGHTS["evidence_completeness"] * evidence.score
        + DIMENSION_WEIGHTS["accessibility"] * accessibility.score
        + DIMENSION_WEIGHTS["interoperability"] * interoperability.score
        + DIMENSION_WEIGHTS["reusability"] * reusability.score
    )

    badge = get_badge(composite)

    return evidence, accessibility, interoperability, reusability, composite, badge
