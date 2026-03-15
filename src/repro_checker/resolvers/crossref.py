"""CrossRef metadata resolver."""

from __future__ import annotations

import logging
import re
from datetime import date
from typing import Any

from repro_checker.config import get_settings
from repro_checker.http_client import cached_get
from repro_checker.models.paper import (
    Author,
    License,
    MetadataSource,
    Paper,
)
from repro_checker.models.resources import (
    DiscoverySource,
    IdentifierType,
    LinkedResource,
    ResourceType,
)

logger = logging.getLogger(__name__)

_JATS_TAG_RE = re.compile(r"<[^>]+>")
_CROSSREF_API = "https://api.crossref.org/works"


def _strip_jats(text: str) -> str:
    """Remove JATS XML tags from abstract text."""
    return _JATS_TAG_RE.sub("", text).strip()


def _parse_date(date_parts_container: dict[str, Any]) -> date | None:
    """Parse a CrossRef date-parts structure into a date."""
    parts = date_parts_container.get("date-parts", [[]])
    if not parts or not parts[0]:
        return None
    ymd = parts[0]
    year = ymd[0] if len(ymd) > 0 else None
    if year is None:
        return None
    month = ymd[1] if len(ymd) > 1 else 1
    day = ymd[2] if len(ymd) > 2 else 1
    try:
        return date(year, month, day)
    except (ValueError, TypeError):
        return None


def _map_id_type(id_type: str) -> IdentifierType:
    """Map CrossRef id-type string to IdentifierType enum."""
    mapping = {
        "doi": IdentifierType.doi,
        "url": IdentifierType.url,
        "ark": IdentifierType.ark,
        "handle": IdentifierType.handle,
        "urn": IdentifierType.urn,
    }
    return mapping.get(id_type.lower(), IdentifierType.url)


def _parse_paper(msg: dict[str, Any], doi: str) -> Paper:
    """Parse CrossRef message into a Paper model."""
    # Title
    titles = msg.get("title", [])
    title = titles[0] if titles else ""

    # Authors
    authors = []
    for a in msg.get("author", []):
        orcid_url = a.get("ORCID", "")
        # ORCID comes as full URL, extract the ID
        orcid = orcid_url.rstrip("/").split("/")[-1] if orcid_url else None
        authors.append(
            Author(
                given=a.get("given", ""),
                family=a.get("family", ""),
                orcid=orcid if orcid else None,
            )
        )

    # Abstract
    abstract = _strip_jats(msg.get("abstract", ""))

    # Publication date — prefer print, fall back to online
    pub_date = None
    for key in ("published-print", "published-online", "published"):
        if key in msg:
            pub_date = _parse_date(msg[key])
            if pub_date:
                break

    # Journal
    containers = msg.get("container-title", [])
    journal = containers[0] if containers else ""

    # Publisher
    publisher = msg.get("publisher", "")

    # Licenses
    licenses = []
    for lic in msg.get("license", []):
        url = lic.get("URL", "")
        is_open = "creativecommons" in url.lower()
        licenses.append(
            License(
                url=url,
                label=lic.get("content-version", ""),
                is_open=is_open,
            )
        )

    # Links
    links = [lnk.get("URL", "") for lnk in msg.get("link", []) if lnk.get("URL")]

    # Reference count
    reference_count = msg.get("reference-count", 0)

    return Paper(
        doi=doi,
        title=title,
        authors=authors,
        abstract=abstract,
        publication_date=pub_date,
        journal=journal,
        publisher=publisher,
        licenses=licenses,
        links=links,
        reference_count=reference_count,
        metadata_sources=[MetadataSource.crossref],
    )


def _parse_resources(msg: dict[str, Any]) -> list[LinkedResource]:
    """Extract LinkedResources from CrossRef message."""
    resources: list[LinkedResource] = []

    # 1. From relation field
    relation = msg.get("relation", {})
    for relation_type, items in relation.items():
        if not isinstance(items, list):
            continue
        for item in items:
            identifier = item.get("id", "")
            if not identifier:
                continue
            id_type_str = item.get("id-type", "doi")
            resources.append(
                LinkedResource(
                    identifier=identifier,
                    identifier_type=_map_id_type(id_type_str),
                    relation_type=relation_type,
                    discovery_source=DiscoverySource.crossref_relation,
                )
            )

    # 2. From link array
    for lnk in msg.get("link", []):
        url = lnk.get("URL", "")
        if not url:
            continue
        content_type = lnk.get("content-type", "")
        resources.append(
            LinkedResource(
                identifier=url,
                identifier_type=IdentifierType.url,
                relation_type=f"link ({content_type})" if content_type else "link",
                discovery_source=DiscoverySource.crossref_relation,
            )
        )

    # 3. From references (DOIs only)
    for ref in msg.get("reference", []):
        ref_doi = ref.get("DOI")
        if not ref_doi:
            continue
        resources.append(
            LinkedResource(
                identifier=ref_doi,
                identifier_type=IdentifierType.doi,
                resource_type=ResourceType.article,
                relation_type="reference",
                discovery_source=DiscoverySource.crossref_reference,
            )
        )

    return resources


async def resolve_crossref(doi: str) -> tuple[Paper, list[LinkedResource]]:
    """Resolve paper metadata and linked resources from CrossRef.

    Returns a Paper and list of LinkedResources. On failure, returns an
    empty Paper (with only the DOI set) and an empty resource list.
    """
    try:
        settings = get_settings()
        url = f"{_CROSSREF_API}/{doi}"
        params = {"mailto": settings.mailto_email}
        data = await cached_get(url, params=params)
        msg = data.get("message", {})
        paper = _parse_paper(msg, doi)
        resources = _parse_resources(msg)
        return paper, resources
    except Exception:
        logger.exception("CrossRef resolution failed for DOI %s", doi)
        return Paper(doi=doi, metadata_sources=[MetadataSource.crossref]), []
