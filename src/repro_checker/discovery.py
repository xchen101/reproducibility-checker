"""Resource discovery: classify resources by URL/identifier pattern and extract DAS links."""

from __future__ import annotations

import re
from dataclasses import dataclass

from repro_checker.models.paper import Paper
from repro_checker.models.resources import (
    DiscoverySource,
    IdentifierType,
    LinkedResource,
    ResourceType,
)

# ---------------------------------------------------------------------------
# Patterns for URL/DOI-based resource type classification
# ---------------------------------------------------------------------------

_CODE_URL = re.compile(r"github\.com|gitlab\.com", re.IGNORECASE)
_ZENODO_URL = re.compile(r"zenodo\.org", re.IGNORECASE)
_ZENODO_DOI = re.compile(r"^10\.5281/", re.IGNORECASE)
_FIGSHARE_URL = re.compile(r"figshare\.com", re.IGNORECASE)
_FIGSHARE_DOI = re.compile(r"^10\.6084/", re.IGNORECASE)
_DRYAD_URL = re.compile(r"dryad\.org", re.IGNORECASE)
_DRYAD_DOI = re.compile(r"^10\.5061/", re.IGNORECASE)
_PROTOCOLS_URL = re.compile(r"protocols\.io", re.IGNORECASE)
_OSF_URL = re.compile(r"osf\.io", re.IGNORECASE)
_OSF_DOI = re.compile(r"^10\.17605/", re.IGNORECASE)

_PREREGISTRATION_KEYWORDS = re.compile(
    r"preregist|pre-regist|registered report|study protocol|analysis plan",
    re.IGNORECASE,
)

# ---------------------------------------------------------------------------
# Patterns for DAS scanning
# ---------------------------------------------------------------------------

_DAS_PATTERNS = re.compile(
    r"data\s+availab|code\s+availab|deposited\s+in|available\s+at"
    r"|github\.com/|zenodo\.org/|figshare\.com/|doi\.org/10\.",
    re.IGNORECASE,
)

# Extract bare URLs from text
_URL_EXTRACT = re.compile(
    r"https?://[^\s\)\]\>,\"\']+",
    re.IGNORECASE,
)

# Extract inline DOIs such as doi.org/10.xxxx/yyyy
_DOI_EXTRACT = re.compile(
    r"(?:https?://(?:dx\.)?doi\.org/|doi:\s*)(10\.\d{4,}/\S+)",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _classify_identifier(
    identifier: str, identifier_type: IdentifierType, title: str,
) -> ResourceType:
    """Infer a ResourceType from an identifier string and optional title."""
    ident_lower = identifier.lower()
    title_lower = title.lower()

    if identifier_type == IdentifierType.doi:
        # Strip leading "https://doi.org/" if present
        doi_part = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", ident_lower)
        if _ZENODO_DOI.match(doi_part):
            # Zenodo hosts both datasets and software — prefer software label when title says so
            if "software" in title_lower:
                return ResourceType.software
            return ResourceType.dataset
        if _FIGSHARE_DOI.match(doi_part):
            return ResourceType.dataset
        if _DRYAD_DOI.match(doi_part):
            return ResourceType.dataset
        if _OSF_DOI.match(doi_part):
            if _PREREGISTRATION_KEYWORDS.search(title_lower):
                return ResourceType.preregistration
            return ResourceType.other

    # URL-based heuristics
    if _CODE_URL.search(ident_lower):
        return ResourceType.code
    if _ZENODO_URL.search(ident_lower):
        if "software" in title_lower:
            return ResourceType.software
        return ResourceType.dataset
    if _FIGSHARE_URL.search(ident_lower):
        return ResourceType.dataset
    if _DRYAD_URL.search(ident_lower):
        return ResourceType.dataset
    if _PROTOCOLS_URL.search(ident_lower):
        return ResourceType.protocol
    if _OSF_URL.search(ident_lower):
        if _PREREGISTRATION_KEYWORDS.search(title_lower):
            return ResourceType.preregistration
        return ResourceType.other

    return ResourceType.other


def _classify_url_resource_type(url: str) -> ResourceType:
    """Classify a raw URL extracted from DAS text."""
    url_lower = url.lower()
    if _CODE_URL.search(url_lower):
        return ResourceType.code
    if _ZENODO_URL.search(url_lower):
        return ResourceType.dataset
    if _FIGSHARE_URL.search(url_lower):
        return ResourceType.dataset
    if _DRYAD_URL.search(url_lower):
        return ResourceType.dataset
    if _PROTOCOLS_URL.search(url_lower):
        return ResourceType.protocol
    if _OSF_URL.search(url_lower):
        return ResourceType.other
    return ResourceType.other


# ---------------------------------------------------------------------------
# Main dataclass and function
# ---------------------------------------------------------------------------


@dataclass
class DiscoveryResult:
    resources: list[LinkedResource]
    has_dataset: bool = False
    has_code: bool = False
    has_protocol: bool = False
    has_preregistration: bool = False
    has_supplementary: bool = False
    has_data_availability_statement: bool = False


def discover_resources(paper: Paper, resources: list[LinkedResource]) -> DiscoveryResult:
    """Classify resources and extract additional ones from the DAS.

    Steps:
    1. For each resource whose type is ``other``, attempt to infer the type
       from its identifier / URL pattern.
    2. Scan ``abstract`` and ``data_availability_statement`` for DAS signals;
       extract any new URLs/DOIs and create additional ``LinkedResource``
       objects with ``discovery_source=das_extraction``.
    3. Set convenience boolean flags and return a ``DiscoveryResult``.
    """
    # --- Step 1: Classify "other" resources ---
    classified: list[LinkedResource] = []
    for res in resources:
        if res.resource_type == ResourceType.other:
            inferred = _classify_identifier(res.identifier, res.identifier_type, res.title)
            if inferred != ResourceType.other:
                res = res.model_copy(update={"resource_type": inferred})
        classified.append(res)

    # --- Step 2: DAS scanning ---
    das_text_parts: list[str] = []
    if paper.abstract:
        das_text_parts.append(paper.abstract)
    if paper.data_availability_statement:
        das_text_parts.append(paper.data_availability_statement)

    das_text = " ".join(das_text_parts)
    has_das = bool(_DAS_PATTERNS.search(das_text))

    # Collect identifiers already known so we avoid duplicates
    existing_identifiers: set[str] = {r.identifier.lower() for r in classified}
    das_resources: list[LinkedResource] = []

    if has_das:
        # Extract explicit DOIs first (more structured)
        for doi_match in _DOI_EXTRACT.finditer(das_text):
            doi_val = doi_match.group(1).rstrip(".,;)")
            if doi_val.lower() not in existing_identifiers:
                existing_identifiers.add(doi_val.lower())
                rtype = _classify_identifier(doi_val, IdentifierType.doi, "")
                das_resources.append(
                    LinkedResource(
                        identifier=doi_val,
                        identifier_type=IdentifierType.doi,
                        resource_type=rtype,
                        discovery_source=DiscoverySource.das_extraction,
                    )
                )

        # Extract remaining bare URLs
        for url_match in _URL_EXTRACT.finditer(das_text):
            url_val = url_match.group(0).rstrip(".,;)")
            # Skip if this URL is a doi.org link — already handled above
            if re.search(r"doi\.org", url_val, re.IGNORECASE):
                continue
            if url_val.lower() not in existing_identifiers:
                existing_identifiers.add(url_val.lower())
                rtype = _classify_url_resource_type(url_val)
                das_resources.append(
                    LinkedResource(
                        identifier=url_val,
                        identifier_type=IdentifierType.url,
                        resource_type=rtype,
                        discovery_source=DiscoverySource.das_extraction,
                    )
                )

    all_resources = classified + das_resources

    # --- Step 3: Set boolean flags ---
    types_present = {r.resource_type for r in all_resources}

    return DiscoveryResult(
        resources=all_resources,
        has_dataset=(
            ResourceType.dataset in types_present
            or ResourceType.software in types_present
        ),
        has_code=ResourceType.code in types_present,
        has_protocol=ResourceType.protocol in types_present,
        has_preregistration=ResourceType.preregistration in types_present,
        has_supplementary=ResourceType.supplementary in types_present,
        has_data_availability_statement=has_das,
    )
