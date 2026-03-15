"""Tests for the metadata merger."""

from __future__ import annotations

import pytest
import respx
from httpx import Response

from repro_checker.models.paper import MetadataSource, OpenAccessStatus
from repro_checker.resolvers.merger import resolve_and_merge


@pytest.fixture
def mock_all_apis(
    crossref_response: dict,
    openalex_response: dict,
    datacite_graphql_response: dict,
) -> respx.MockRouter:
    with respx.mock(assert_all_called=False) as router:
        router.get("https://api.crossref.org/works/10.1038/s41586-025-08888-1").mock(
            return_value=Response(200, json=crossref_response)
        )
        router.get(
            "https://api.openalex.org/works/doi:10.1038/s41586-025-08888-1"
        ).mock(return_value=Response(200, json=openalex_response))
        router.post("https://api.datacite.org/graphql").mock(
            return_value=Response(200, json=datacite_graphql_response)
        )
        yield router


@pytest.mark.asyncio
async def test_merge_prefers_crossref_title(mock_all_apis: respx.MockRouter) -> None:
    paper, _ = await resolve_and_merge("10.1038/s41586-025-08888-1")
    assert "Adversarial" in paper.title


@pytest.mark.asyncio
async def test_merge_prefers_openalex_oa(mock_all_apis: respx.MockRouter) -> None:
    paper, _ = await resolve_and_merge("10.1038/s41586-025-08888-1")
    assert paper.open_access_status == OpenAccessStatus.hybrid


@pytest.mark.asyncio
async def test_merge_includes_datacite_in_sources(mock_all_apis: respx.MockRouter) -> None:
    paper, _ = await resolve_and_merge("10.1038/s41586-025-08888-1")
    assert MetadataSource.datacite in paper.metadata_sources


@pytest.mark.asyncio
async def test_merge_deduplicates_resources(mock_all_apis: respx.MockRouter) -> None:
    _, resources = await resolve_and_merge("10.1038/s41586-025-08888-1")
    identifiers = [r.identifier.lower().rstrip("/") for r in resources]
    assert len(identifiers) == len(set(identifiers))


@pytest.mark.asyncio
async def test_merge_one_resolver_failure(
    crossref_response: dict,
    datacite_graphql_response: dict,
) -> None:
    """Merger should still work if one resolver fails."""
    with respx.mock(assert_all_called=False) as router:
        router.get("https://api.crossref.org/works/10.1038/s41586-025-08888-1").mock(
            return_value=Response(200, json=crossref_response)
        )
        router.get(
            "https://api.openalex.org/works/doi:10.1038/s41586-025-08888-1"
        ).mock(return_value=Response(500))
        router.post("https://api.datacite.org/graphql").mock(
            return_value=Response(200, json=datacite_graphql_response)
        )
        paper, resources = await resolve_and_merge("10.1038/s41586-025-08888-1")
        assert paper.title  # CrossRef still provided the title
        assert len(resources) > 0
