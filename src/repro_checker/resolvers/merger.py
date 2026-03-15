"""Merge results from all resolvers into a single Paper and resource list."""

from __future__ import annotations

import asyncio
import logging

from repro_checker.models.paper import MetadataSource, Paper
from repro_checker.models.resources import LinkedResource
from repro_checker.resolvers.crossref import resolve_crossref
from repro_checker.resolvers.datacite import resolve_datacite
from repro_checker.resolvers.openalex import resolve_openalex

logger = logging.getLogger(__name__)


def _merge_papers(crossref_paper: Paper | None, openalex_paper: Paper | None) -> Paper:
    """Merge paper metadata, preferring CrossRef but overlaying OpenAlex OA status."""
    if crossref_paper is None and openalex_paper is None:
        raise ValueError("At least one paper must be provided")

    if crossref_paper is None:
        return openalex_paper  # type: ignore[return-value]
    if openalex_paper is None:
        return crossref_paper

    # Start with CrossRef as base, overlay non-empty OpenAlex fields
    merged = crossref_paper.model_copy()

    # Always prefer OpenAlex OA status
    from repro_checker.models.paper import OpenAccessStatus

    if openalex_paper.open_access_status != OpenAccessStatus.unknown:
        merged.open_access_status = openalex_paper.open_access_status

    # Fill in gaps from OpenAlex where CrossRef is empty
    if not merged.title and openalex_paper.title:
        merged.title = openalex_paper.title
    if not merged.abstract and openalex_paper.abstract:
        merged.abstract = openalex_paper.abstract
    if merged.publication_date is None and openalex_paper.publication_date is not None:
        merged.publication_date = openalex_paper.publication_date

    # Merge links (union, deduplicated)
    all_links = list(dict.fromkeys(merged.links + openalex_paper.links))
    merged.links = all_links

    # Merge metadata sources
    sources = list(
        dict.fromkeys(merged.metadata_sources + openalex_paper.metadata_sources)
    )
    merged.metadata_sources = sources

    return merged


def _deduplicate_resources(
    resources: list[LinkedResource],
) -> list[LinkedResource]:
    """Deduplicate resources by identifier, keeping the first occurrence."""
    seen: set[str] = set()
    unique: list[LinkedResource] = []
    for r in resources:
        key = r.identifier.lower().rstrip("/")
        if key not in seen:
            seen.add(key)
            unique.append(r)
    return unique


async def resolve_and_merge(doi: str) -> tuple[Paper, list[LinkedResource]]:
    """Run all resolvers concurrently and merge results.

    Runs CrossRef, OpenAlex, and DataCite resolvers in parallel. Merges
    Paper metadata (preferring CrossRef, overlaying OpenAlex OA status)
    and deduplicates linked resources.

    Any resolver that fails is logged and skipped; the remaining results
    are still merged and returned.
    """
    results = await asyncio.gather(
        resolve_crossref(doi),
        resolve_openalex(doi),
        resolve_datacite(doi),
        return_exceptions=True,
    )

    crossref_result, openalex_result, datacite_result = results

    # Extract papers and resources, handling exceptions
    crossref_paper: Paper | None = None
    openalex_paper: Paper | None = None
    all_resources: list[LinkedResource] = []

    if isinstance(crossref_result, BaseException):
        logger.warning("CrossRef resolver raised: %s", crossref_result)
    else:
        crossref_paper, cr_resources = crossref_result
        all_resources.extend(cr_resources)

    if isinstance(openalex_result, BaseException):
        logger.warning("OpenAlex resolver raised: %s", openalex_result)
    else:
        openalex_paper, oa_resources = openalex_result
        all_resources.extend(oa_resources)

    if isinstance(datacite_result, BaseException):
        logger.warning("DataCite resolver raised: %s", datacite_result)
    else:
        all_resources.extend(datacite_result)

    # Merge papers
    if crossref_paper is None and openalex_paper is None:
        # Both failed — return a bare paper
        merged_paper = Paper(doi=doi)
    else:
        merged_paper = _merge_papers(crossref_paper, openalex_paper)

    # Add DataCite to metadata sources if it returned results
    if not isinstance(datacite_result, BaseException) and datacite_result:
        if MetadataSource.datacite not in merged_paper.metadata_sources:
            merged_paper.metadata_sources.append(MetadataSource.datacite)

    # Deduplicate resources
    unique_resources = _deduplicate_resources(all_resources)

    return merged_paper, unique_resources
