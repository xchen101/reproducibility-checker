"""Tests for resource discovery and classification."""

from __future__ import annotations

from repro_checker.discovery import discover_resources
from repro_checker.models.paper import Paper
from repro_checker.models.resources import (
    DiscoverySource,
    IdentifierType,
    LinkedResource,
    ResourceType,
)


def _make_resource(
    identifier: str,
    identifier_type: IdentifierType = IdentifierType.doi,
    resource_type: ResourceType = ResourceType.other,
    title: str = "",
) -> LinkedResource:
    return LinkedResource(
        identifier=identifier,
        identifier_type=identifier_type,
        resource_type=resource_type,
        title=title,
        discovery_source=DiscoverySource.crossref_relation,
    )


def test_classify_zenodo_doi_as_dataset() -> None:
    resources = [_make_resource("10.5281/zenodo.123456")]
    paper = Paper(doi="10.1234/test")
    result = discover_resources(paper, resources)
    assert result.resources[0].resource_type == ResourceType.dataset


def test_classify_zenodo_software_by_title() -> None:
    resources = [_make_resource("10.5281/zenodo.123456", title="My Software v1.0")]
    paper = Paper(doi="10.1234/test")
    result = discover_resources(paper, resources)
    assert result.resources[0].resource_type == ResourceType.software


def test_classify_github_url_as_code() -> None:
    resources = [
        _make_resource(
            "https://github.com/user/repo",
            identifier_type=IdentifierType.url,
        )
    ]
    paper = Paper(doi="10.1234/test")
    result = discover_resources(paper, resources)
    assert result.resources[0].resource_type == ResourceType.code
    assert result.has_code


def test_classify_osf_preregistration() -> None:
    resources = [
        _make_resource("10.17605/OSF.IO/ABC123", title="Study preregistration plan")
    ]
    paper = Paper(doi="10.1234/test")
    result = discover_resources(paper, resources)
    assert result.resources[0].resource_type == ResourceType.preregistration
    assert result.has_preregistration


def test_das_regex_extracts_urls() -> None:
    paper = Paper(
        doi="10.1234/test",
        abstract="Data available at https://github.com/user/repo and https://zenodo.org/record/123",
    )
    result = discover_resources(paper, [])
    assert result.has_data_availability_statement
    assert len(result.resources) >= 2
    types = {r.resource_type for r in result.resources}
    assert ResourceType.code in types


def test_das_extracts_doi() -> None:
    paper = Paper(
        doi="10.1234/test",
        abstract="Code is available at https://doi.org/10.5281/zenodo.999999",
    )
    result = discover_resources(paper, [])
    assert any(r.identifier == "10.5281/zenodo.999999" for r in result.resources)


def test_boolean_flags() -> None:
    resources = [
        _make_resource("10.5281/zenodo.1", title="Dataset A"),
        _make_resource("https://github.com/x/y", identifier_type=IdentifierType.url),
        _make_resource("10.17605/OSF.IO/X", title="Preregistration v1"),
    ]
    paper = Paper(doi="10.1234/test")
    result = discover_resources(paper, resources)
    assert result.has_dataset
    assert result.has_code
    assert result.has_preregistration
    assert not result.has_protocol
    assert not result.has_supplementary


def test_preserves_already_typed_resources() -> None:
    """Resources that already have a type should keep it."""
    resources = [
        _make_resource("10.1234/something", resource_type=ResourceType.dataset)
    ]
    paper = Paper(doi="10.1234/test")
    result = discover_resources(paper, resources)
    assert result.resources[0].resource_type == ResourceType.dataset
