"""DataCite metadata resolver using GraphQL and Event Data API."""

from __future__ import annotations

import logging
import re
from typing import Any

from repro_checker.config import get_settings
from repro_checker.http_client import cached_get, post_json
from repro_checker.models.resources import (
    DiscoverySource,
    IdentifierType,
    LinkedResource,
    ResourceType,
)

logger = logging.getLogger(__name__)

_GRAPHQL_URL = "https://api.datacite.org/graphql"
_EVENTS_URL = "https://api.datacite.org/events"
_DOIS_URL = "https://api.datacite.org/dois"

_PREREGISTRATION_RE = re.compile(
    r"preregistration|pre-registration|registered\s+report|protocol\s+registration",
    re.IGNORECASE,
)

# DOI prefix to repository name mapping
_PREFIX_REPOSITORY: dict[str, str] = {
    "10.5281": "zenodo",
    "10.6084": "figshare",
    "10.5061": "dryad",
    "10.17605": "osf",
}


def _doi_prefix(doi: str) -> str:
    """Extract the prefix (registrant code) from a DOI."""
    parts = doi.split("/", 1)
    return parts[0] if parts else ""


def _repository_for_doi(doi: str) -> str:
    """Determine repository name from DOI prefix."""
    prefix = _doi_prefix(doi)
    return _PREFIX_REPOSITORY.get(prefix, "")


def _map_resource_type(
    resource_type_general: str | None,
    doi: str,
    title: str,
) -> ResourceType:
    """Map DataCite resourceTypeGeneral to our ResourceType enum."""
    rtg = (resource_type_general or "").lower()

    if rtg == "software":
        return ResourceType.software
    if rtg == "dataset":
        return ResourceType.dataset

    # Pre-registration detection for Text types
    if rtg == "text":
        doi_prefix = _doi_prefix(doi)
        if doi_prefix == "10.17605":
            return ResourceType.preregistration
        if _PREREGISTRATION_RE.search(title):
            return ResourceType.preregistration
        return ResourceType.article

    return ResourceType.other


def _extract_doi_from_url(url: str) -> str:
    """Extract a bare DOI from a doi.org URL, or return the input unchanged."""
    if url.startswith("https://doi.org/"):
        return url[len("https://doi.org/"):]
    if url.startswith("http://doi.org/"):
        return url[len("http://doi.org/"):]
    return url


def _graphql_query(doi: str) -> dict[str, str]:
    """Build the GraphQL query body for a given DOI."""
    query = f"""
    {{
      work(id: "https://doi.org/{doi}") {{
        titles {{ title }}
        software(first: 50) {{
          nodes {{ id titles {{ title }} publicationYear types {{ resourceTypeGeneral }} }}
        }}
        datasets(first: 50) {{
          nodes {{ id titles {{ title }} publicationYear types {{ resourceTypeGeneral }} }}
        }}
        references(first: 50) {{
          nodes {{ id titles {{ title }} publicationYear types {{ resourceTypeGeneral }} }}
        }}
        citations(first: 50) {{
          nodes {{ id titles {{ title }} publicationYear types {{ resourceTypeGeneral }} }}
        }}
      }}
    }}
    """
    return {"query": query}


def _parse_graphql_nodes(
    nodes: list[dict[str, Any]],
    category: str,
) -> list[LinkedResource]:
    """Parse GraphQL nodes from a single category into LinkedResources."""
    resources: list[LinkedResource] = []
    for node in nodes:
        raw_id = node.get("id", "")
        if not raw_id:
            continue
        doi = _extract_doi_from_url(raw_id)

        titles = node.get("titles") or []
        title = titles[0].get("title", "") if titles else ""

        pub_year = node.get("publicationYear")

        types_info = node.get("types") or {}
        rtg = types_info.get("resourceTypeGeneral", "")

        resource_type = _map_resource_type(rtg, doi, title)
        repository = _repository_for_doi(doi)

        resources.append(
            LinkedResource(
                identifier=doi,
                identifier_type=IdentifierType.doi,
                resource_type=resource_type,
                relation_type=category,
                title=title,
                repository=repository,
                discovery_source=DiscoverySource.datacite_graphql,
                publication_year=pub_year,
            )
        )
    return resources


async def _resolve_graphql(doi: str) -> list[LinkedResource] | None:
    """Try resolving via DataCite GraphQL API.

    Returns a list of LinkedResources, or None if the work was not found
    or the API call failed.
    """
    try:
        body = _graphql_query(doi)
        data = await post_json(_GRAPHQL_URL, body)

        work = (data.get("data") or {}).get("work")
        if work is None:
            return None

        resources: list[LinkedResource] = []
        for category in ("software", "datasets", "references", "citations"):
            nodes_wrapper = work.get(category) or {}
            nodes = nodes_wrapper.get("nodes") or []
            resources.extend(_parse_graphql_nodes(nodes, category))

        return resources
    except Exception:
        logger.exception("DataCite GraphQL failed for DOI %s", doi)
        return None


async def _resolve_events(doi: str) -> list[LinkedResource]:
    """Fallback: resolve via DataCite Event Data REST API."""
    resources: list[LinkedResource] = []
    try:
        get_settings()
        params = {"doi": doi, "page[size]": "200"}
        data = await cached_get(_EVENTS_URL, params=params)

        events = data.get("data", [])
        discovered_dois: set[str] = set()

        doi_lower = doi.lower()
        for event in events:
            attrs = event.get("attributes", {})
            subj_id = attrs.get("subj-id", "")
            obj_id = attrs.get("obj-id", "")

            # Find the related DOI (the one that is NOT our input DOI)
            for candidate in (subj_id, obj_id):
                candidate_doi = _extract_doi_from_url(candidate)
                if candidate_doi.lower() != doi_lower and candidate_doi:
                    discovered_dois.add(candidate_doi)

        # Look up each discovered DOI for metadata
        for disc_doi in discovered_dois:
            resource_type = ResourceType.other
            title = ""
            try:
                doi_data = await cached_get(f"{_DOIS_URL}/{disc_doi}")
                attrs = (doi_data.get("data") or {}).get("attributes") or {}
                types_info = attrs.get("types") or {}
                rtg = types_info.get("resourceTypeGeneral", "")
                titles = attrs.get("titles") or []
                title = titles[0].get("title", "") if titles else ""
                resource_type = _map_resource_type(rtg, disc_doi, title)
            except Exception:
                logger.debug(
                    "Could not fetch metadata for discovered DOI %s", disc_doi
                )

            repository = _repository_for_doi(disc_doi)
            resources.append(
                LinkedResource(
                    identifier=disc_doi,
                    identifier_type=IdentifierType.doi,
                    resource_type=resource_type,
                    relation_type="event",
                    title=title,
                    repository=repository,
                    discovery_source=DiscoverySource.datacite_events,
                )
            )
    except Exception:
        logger.exception("DataCite Events API failed for DOI %s", doi)

    return resources


async def resolve_datacite(doi: str) -> list[LinkedResource]:
    """Resolve linked resources from DataCite.

    Uses the GraphQL API as the primary approach. Falls back to the Event
    Data REST API if GraphQL returns no work or fails.

    Returns a list of LinkedResources. On complete failure, returns [].
    """
    try:
        graphql_results = await _resolve_graphql(doi)
        if graphql_results is not None:
            return graphql_results

        # Fallback to Event Data API
        logger.info(
            "DataCite GraphQL returned no work for %s, trying Events API", doi
        )
        return await _resolve_events(doi)
    except Exception:
        logger.exception("DataCite resolution failed for DOI %s", doi)
        return []
