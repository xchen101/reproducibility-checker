"""OpenAlex metadata resolver."""

from __future__ import annotations

import logging
from datetime import date

from repro_checker.config import get_settings
from repro_checker.http_client import cached_get
from repro_checker.models.paper import (
    MetadataSource,
    OpenAccessStatus,
    Paper,
)
from repro_checker.models.resources import (
    DiscoverySource,
    IdentifierType,
    LinkedResource,
    ResourceType,
)

logger = logging.getLogger(__name__)

_OPENALEX_API = "https://api.openalex.org/works/doi:"

# Map OpenAlex OA status strings to our enum
_OA_STATUS_MAP = {
    "gold": OpenAccessStatus.gold,
    "green": OpenAccessStatus.green,
    "hybrid": OpenAccessStatus.hybrid,
    "bronze": OpenAccessStatus.bronze,
    "closed": OpenAccessStatus.closed,
}


def _reconstruct_abstract(inverted_index: dict[str, list[int]]) -> str:
    """Reconstruct abstract text from OpenAlex abstract_inverted_index.

    The inverted index maps each word to a list of positions. We invert it
    to get position -> word, then join all words in order.
    """
    if not inverted_index:
        return ""
    position_word: dict[int, str] = {}
    for word, positions in inverted_index.items():
        for pos in positions:
            position_word[pos] = word
    if not position_word:
        return ""
    max_pos = max(position_word.keys())
    words = [position_word.get(i, "") for i in range(max_pos + 1)]
    return " ".join(w for w in words if w)


def _parse_pub_date(date_str: str | None) -> date | None:
    """Parse an ISO date string to a date object."""
    if not date_str:
        return None
    try:
        return date.fromisoformat(date_str)
    except (ValueError, TypeError):
        return None


async def resolve_openalex(doi: str) -> tuple[Paper, list[LinkedResource]]:
    """Resolve paper metadata and linked resources from OpenAlex.

    Returns a Paper and list of LinkedResources. On failure, returns an
    empty Paper (with only the DOI set) and an empty resource list.
    """
    try:
        settings = get_settings()
        url = f"{_OPENALEX_API}{doi}"
        params = {"mailto": settings.mailto_email}
        data = await cached_get(url, params=params)

        # Title
        title = data.get("title", "") or ""

        # OA status
        oa_info = data.get("open_access", {}) or {}
        oa_status_str = oa_info.get("oa_status", "")
        oa_status = _OA_STATUS_MAP.get(oa_status_str, OpenAccessStatus.unknown)

        # Abstract
        abstract = _reconstruct_abstract(data.get("abstract_inverted_index") or {})

        # Publication date
        pub_date = _parse_pub_date(data.get("publication_date"))

        # Links — PDF URLs from locations
        links: list[str] = []
        for loc in data.get("locations", []) or []:
            pdf_url = loc.get("pdf_url")
            if pdf_url:
                links.append(pdf_url)

        paper = Paper(
            doi=doi,
            title=title,
            abstract=abstract,
            publication_date=pub_date,
            open_access_status=oa_status,
            links=links,
            metadata_sources=[MetadataSource.openalex],
        )

        # Linked resources from referenced_works
        resources: list[LinkedResource] = []
        for ref_id in data.get("referenced_works", []) or []:
            if not ref_id:
                continue
            resources.append(
                LinkedResource(
                    identifier=ref_id,
                    identifier_type=IdentifierType.url,
                    resource_type=ResourceType.article,
                    relation_type="referenced_work",
                    discovery_source=DiscoverySource.openalex_referenced,
                )
            )

        return paper, resources
    except Exception:
        logger.exception("OpenAlex resolution failed for DOI %s", doi)
        return Paper(doi=doi, metadata_sources=[MetadataSource.openalex]), []
