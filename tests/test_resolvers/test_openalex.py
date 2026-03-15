"""Tests for the OpenAlex resolver."""

from __future__ import annotations

import pytest
import respx
from httpx import Response

from repro_checker.models.paper import OpenAccessStatus
from repro_checker.resolvers.openalex import _reconstruct_abstract, resolve_openalex


def test_reconstruct_abstract_basic() -> None:
    inverted_index = {"Hello": [0], "world": [1], "foo": [2]}
    result = _reconstruct_abstract(inverted_index)
    assert result == "Hello world foo"


def test_reconstruct_abstract_with_gaps() -> None:
    inverted_index = {"The": [0, 5], "quick": [1], "brown": [2], "fox": [3]}
    result = _reconstruct_abstract(inverted_index)
    assert result.startswith("The quick brown fox")


def test_reconstruct_abstract_empty() -> None:
    assert _reconstruct_abstract({}) == ""
    assert _reconstruct_abstract(None) == ""  # type: ignore[arg-type]


@pytest.fixture
def mock_openalex(openalex_response: dict) -> respx.MockRouter:
    with respx.mock(assert_all_called=False) as router:
        router.get(
            "https://api.openalex.org/works/doi:10.1038/s41586-025-08888-1"
        ).mock(return_value=Response(200, json=openalex_response))
        yield router


@pytest.mark.asyncio
async def test_resolve_openalex_oa_status(mock_openalex: respx.MockRouter) -> None:
    paper, _ = await resolve_openalex("10.1038/s41586-025-08888-1")
    assert paper.open_access_status == OpenAccessStatus.hybrid


@pytest.mark.asyncio
async def test_resolve_openalex_abstract(mock_openalex: respx.MockRouter) -> None:
    paper, _ = await resolve_openalex("10.1038/s41586-025-08888-1")
    assert "adversarial" in paper.abstract.lower()


@pytest.mark.asyncio
async def test_resolve_openalex_referenced_works(mock_openalex: respx.MockRouter) -> None:
    _, resources = await resolve_openalex("10.1038/s41586-025-08888-1")
    assert len(resources) >= 2
    assert all(r.resource_type.value == "article" for r in resources)
