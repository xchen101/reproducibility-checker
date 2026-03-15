"""Tests for the DataCite resolver."""

from __future__ import annotations

import pytest
import respx
from httpx import Response

from repro_checker.models.resources import ResourceType
from repro_checker.resolvers.datacite import resolve_datacite


@pytest.fixture
def mock_datacite_graphql(datacite_graphql_response: dict) -> respx.MockRouter:
    with respx.mock(assert_all_called=False) as router:
        router.post("https://api.datacite.org/graphql").mock(
            return_value=Response(200, json=datacite_graphql_response)
        )
        yield router


@pytest.mark.asyncio
async def test_resolve_datacite_software(mock_datacite_graphql: respx.MockRouter) -> None:
    resources = await resolve_datacite("10.1038/s41586-025-08888-1")
    software = [r for r in resources if r.resource_type == ResourceType.software]
    assert len(software) >= 2  # Multiple Zenodo software DOIs


@pytest.mark.asyncio
async def test_resolve_datacite_datasets(mock_datacite_graphql: respx.MockRouter) -> None:
    resources = await resolve_datacite("10.1038/s41586-025-08888-1")
    datasets = [r for r in resources if r.resource_type == ResourceType.dataset]
    assert len(datasets) >= 1


@pytest.mark.asyncio
async def test_resolve_datacite_preregistration(mock_datacite_graphql: respx.MockRouter) -> None:
    resources = await resolve_datacite("10.1038/s41586-025-08888-1")
    prereg = [r for r in resources if r.resource_type == ResourceType.preregistration]
    assert len(prereg) >= 1
    assert any("preregistration" in r.title.lower() for r in prereg)


@pytest.mark.asyncio
async def test_resolve_datacite_zenodo_repository(mock_datacite_graphql: respx.MockRouter) -> None:
    resources = await resolve_datacite("10.1038/s41586-025-08888-1")
    zenodo = [r for r in resources if r.repository == "zenodo"]
    assert len(zenodo) >= 1


@pytest.mark.asyncio
async def test_resolve_datacite_osf_detection(mock_datacite_graphql: respx.MockRouter) -> None:
    resources = await resolve_datacite("10.1038/s41586-025-08888-1")
    osf = [r for r in resources if r.repository == "osf"]
    assert len(osf) >= 1


@pytest.mark.asyncio
async def test_resolve_datacite_resource_type_mapping(
    mock_datacite_graphql: respx.MockRouter,
) -> None:
    """Verify resourceTypeGeneral is correctly mapped to ResourceType."""
    resources = await resolve_datacite("10.1038/s41586-025-08888-1")
    types = {r.resource_type for r in resources}
    assert ResourceType.software in types
    assert ResourceType.dataset in types


@pytest.mark.asyncio
async def test_resolve_datacite_failure() -> None:
    with respx.mock() as router:
        router.post("https://api.datacite.org/graphql").mock(
            return_value=Response(500)
        )
        router.get("https://api.datacite.org/events").mock(
            return_value=Response(500)
        )
        resources = await resolve_datacite("10.9999/nonexistent")
        assert resources == []
