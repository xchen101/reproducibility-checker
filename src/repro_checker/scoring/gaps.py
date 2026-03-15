"""Rule-based gap identification and template-driven recommendation generation."""

from __future__ import annotations

from typing import TYPE_CHECKING

from repro_checker.models.paper import Paper
from repro_checker.models.report import Gap, Priority, Recommendation, Severity
from repro_checker.models.resources import AccessibilityResult

if TYPE_CHECKING:
    from repro_checker.discovery import DiscoveryResult


# ---------------------------------------------------------------------------
# Gap identification
# ---------------------------------------------------------------------------

def identify_gaps(
    discovery: DiscoveryResult,
    paper: Paper,
    accessibility_results: list[AccessibilityResult],
) -> list[Gap]:
    """Identify reproducibility gaps by applying rule-based checks.

    Each rule maps to a FAIR principle:
        F — Findable
        A — Accessible
        I — Interoperable
        R — Reusable
    """
    gaps: list[Gap] = []

    # --- Findability / Evidence gaps ---

    if not discovery.has_dataset:
        gaps.append(
            Gap(
                category="missing_dataset",
                severity=Severity.major,
                description="No linked dataset was found for this paper.",
                fair_principle="F1",
            )
        )

    if not discovery.has_code:
        gaps.append(
            Gap(
                category="missing_code",
                severity=Severity.major,
                description="No linked code or software repository was found for this paper.",
                fair_principle="F1",
            )
        )

    if not discovery.has_data_availability_statement:
        gaps.append(
            Gap(
                category="missing_das",
                severity=Severity.minor,
                description="No Data Availability Statement was found in the paper.",
                fair_principle="F2",
            )
        )

    if not discovery.has_preregistration:
        gaps.append(
            Gap(
                category="missing_preregistration",
                severity=Severity.minor,
                description="No pre-registration or registered protocol was found.",
                fair_principle="F4",
            )
        )

    # --- Reusability gaps ---

    has_open_license = any(lic.is_open for lic in paper.licenses)
    if not has_open_license:
        gaps.append(
            Gap(
                category="missing_open_license",
                severity=Severity.major,
                description=(
                    "No open license was detected on the paper or its linked resources. "
                    "Reuse rights are unclear."
                ),
                fair_principle="R1.1",
            )
        )

    # Containerization — cannot be detected without repository inspection; flag as advisory.
    gaps.append(
        Gap(
            category="no_containerization",
            severity=Severity.minor,
            description=(
                "No containerization specification (e.g. Dockerfile, environment.yml) "
                "was detected. Computational environment reproducibility cannot be confirmed."
            ),
            fair_principle="R1",
        )
    )

    # --- Accessibility gaps — one per inaccessible resource ---

    for result in accessibility_results:
        if not result.is_accessible:
            resource_label = result.resource.title or result.resource.identifier
            error_detail = f" ({result.error})" if result.error else ""
            http_detail = f" [HTTP {result.http_status}]" if result.http_status else ""
            gaps.append(
                Gap(
                    category="inaccessible_resource",
                    severity=Severity.critical,
                    description=(
                        f"Linked resource '{resource_label}' is not accessible"
                        f"{http_detail}{error_detail}."
                    ),
                    fair_principle="A1",
                )
            )

    return gaps


# ---------------------------------------------------------------------------
# Recommendation generation
# ---------------------------------------------------------------------------

# Maps gap category → (action string, priority)
_RECOMMENDATION_TEMPLATES: dict[str, tuple[str, Priority]] = {
    "missing_dataset": (
        "Deposit the underlying dataset in a trusted repository (e.g. Zenodo, Dryad, "
        "Figshare) and add the persistent identifier to the paper's Data Availability Statement.",
        Priority.high,
    ),
    "missing_code": (
        "Publish analysis code in a version-controlled repository (e.g. GitHub) and "
        "archive a citable snapshot with a DOI via Zenodo or Figshare.",
        Priority.high,
    ),
    "missing_das": (
        "Add a Data Availability Statement to the paper explicitly stating where data "
        "can be found, or explaining any restrictions on access.",
        Priority.medium,
    ),
    "missing_preregistration": (
        "Pre-register future studies on OSF, AsPredicted, or a domain-specific registry "
        "to document hypotheses and analysis plans before data collection.",
        Priority.low,
    ),
    "missing_open_license": (
        "Apply an open license (e.g. CC BY 4.0 for data/text, MIT/Apache 2.0 for code) "
        "to all shared artifacts to clarify reuse rights.",
        Priority.high,
    ),
    "no_containerization": (
        "Provide a container specification (Dockerfile or environment.yml / conda lock-file) "
        "so that the computational environment can be exactly reproduced.",
        Priority.medium,
    ),
    "inaccessible_resource": (
        "Verify that all linked resources are publicly reachable. Re-upload or update "
        "broken links, and prefer persistent identifiers (DOIs) over direct URLs.",
        Priority.high,
    ),
}


def generate_recommendations(gaps: list[Gap]) -> list[Recommendation]:
    """Generate one recommendation per unique gap category present.

    Multiple gaps of the same category (e.g. several inaccessible resources) produce
    a single consolidated recommendation.
    """
    seen_categories: set[str] = set()
    recommendations: list[Recommendation] = []

    for gap in gaps:
        if gap.category in seen_categories:
            continue
        seen_categories.add(gap.category)

        if gap.category in _RECOMMENDATION_TEMPLATES:
            action, priority = _RECOMMENDATION_TEMPLATES[gap.category]
        else:
            # Fallback for unknown gap categories
            action = (
                f"Investigate and resolve the '{gap.category}' issue to improve "
                f"reproducibility (FAIR principle: {gap.fair_principle})."
            )
            priority = Priority.medium

        recommendations.append(
            Recommendation(
                gap_category=gap.category,
                action=action,
                priority=priority,
            )
        )

    return recommendations
