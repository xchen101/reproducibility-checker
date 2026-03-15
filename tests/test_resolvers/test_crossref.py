"""Tests for the CrossRef resolver."""

from __future__ import annotations

import pytest
import respx
from httpx import Response

from repro_checker.resolvers.crossref import resolve_crossref


@pytest.fixture
def mock_crossref(crossref_response: dict) -> respx.MockRouter:
    with respx.mock(assert_all_called=False) as router:
        router.get("https://api.crossref.org/works/10.1038/s41586-025-08888-1").mock(
            return_value=Response(200, json=crossref_response)
        )
        yield router


@pytest.mark.asyncio
async def test_resolve_crossref_title(
    mock_crossref: respx.MockRouter, crossref_response: dict,
) -> None:
    paper, resources = await resolve_crossref("10.1038/s41586-025-08888-1")
    assert "Adversarial" in paper.title


@pytest.mark.asyncio
async def test_resolve_crossref_jats_stripping(mock_crossref: respx.MockRouter) -> None:
    paper, _ = await resolve_crossref("10.1038/s41586-025-08888-1")
    assert "<jats:" not in paper.abstract
    assert "adversarial" in paper.abstract.lower()


@pytest.mark.asyncio
async def test_resolve_crossref_authors(mock_crossref: respx.MockRouter) -> None:
    paper, _ = await resolve_crossref("10.1038/s41586-025-08888-1")
    assert len(paper.authors) >= 2
    # Check ORCID extraction (should not include URL prefix)
    orcids = [a.orcid for a in paper.authors if a.orcid]
    for orcid in orcids:
        assert not orcid.startswith("http")


@pytest.mark.asyncio
async def test_resolve_crossref_license(mock_crossref: respx.MockRouter) -> None:
    paper, _ = await resolve_crossref("10.1038/s41586-025-08888-1")
    assert len(paper.licenses) >= 1
    assert any(lic.is_open for lic in paper.licenses)


@pytest.mark.asyncio
async def test_resolve_crossref_references(mock_crossref: respx.MockRouter) -> None:
    _, resources = await resolve_crossref("10.1038/s41586-025-08888-1")
    ref_resources = [r for r in resources if r.relation_type == "reference"]
    assert len(ref_resources) >= 2


@pytest.mark.asyncio
async def test_resolve_crossref_failure() -> None:
    with respx.mock() as router:
        router.get("https://api.crossref.org/works/10.9999/nonexistent").mock(
            return_value=Response(404)
        )
        paper, resources = await resolve_crossref("10.9999/nonexistent")
        assert paper.doi == "10.9999/nonexistent"
        assert resources == []
