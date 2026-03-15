"""End-to-end integration test with mocked APIs."""

from __future__ import annotations

import json

import pytest
import respx
from httpx import Response

from repro_checker.pipeline import run_assessment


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
        # Mock HEAD requests for resource verification (Zenodo/OSF DOIs)
        router.route(host="doi.org").mock(
            return_value=Response(200)
        )
        yield router


@pytest.mark.asyncio
async def test_pipeline_markdown_output(mock_all_apis: respx.MockRouter) -> None:
    result = await run_assessment("10.1038/s41586-025-08888-1", "markdown")
    assert "Reproducibility Assessment" in result
    assert "10.1038/s41586-025-08888-1" in result
    assert "Evidence Completeness" in result
    assert "Accessibility" in result
    # Should have discovered software from DataCite
    assert "software" in result.lower() or "Software" in result


@pytest.mark.asyncio
async def test_pipeline_json_output(mock_all_apis: respx.MockRouter) -> None:
    result = await run_assessment("10.1038/s41586-025-08888-1", "json")
    data = json.loads(result)
    assert data["doi"] == "10.1038/s41586-025-08888-1"
    assert "badge" in data
    assert "composite_score" in data
    assert data["composite_score"] > 0


@pytest.mark.asyncio
async def test_pipeline_badge_assigned(mock_all_apis: respx.MockRouter) -> None:
    result = await run_assessment("10.1038/s41586-025-08888-1", "json")
    data = json.loads(result)
    valid_badges = ["GOLD", "SILVER", "BRONZE", "NEEDS IMPROVEMENT", "INSUFFICIENT EVIDENCE"]
    assert data["badge"] in valid_badges


@pytest.mark.asyncio
async def test_pipeline_has_gaps_and_recommendations(mock_all_apis: respx.MockRouter) -> None:
    result = await run_assessment("10.1038/s41586-025-08888-1", "json")
    data = json.loads(result)
    assert len(data["gaps"]) > 0
    assert len(data["recommendations"]) > 0
