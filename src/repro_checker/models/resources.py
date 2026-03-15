"""Linked resource and accessibility models."""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum

from pydantic import BaseModel, Field


class IdentifierType(StrEnum):
    doi = "doi"
    url = "url"
    ark = "ark"
    handle = "handle"
    urn = "urn"


class ResourceType(StrEnum):
    dataset = "dataset"
    code = "code"
    software = "software"
    protocol = "protocol"
    preregistration = "preregistration"
    supplementary = "supplementary"
    article = "article"
    other = "other"


class DiscoverySource(StrEnum):
    crossref_relation = "crossref_relation"
    crossref_reference = "crossref_reference"
    datacite_graphql = "datacite_graphql"
    datacite_events = "datacite_events"
    openalex_referenced = "openalex_referenced"
    das_extraction = "das_extraction"


class LinkedResource(BaseModel):
    identifier: str
    identifier_type: IdentifierType = IdentifierType.doi
    resource_type: ResourceType = ResourceType.other
    relation_type: str = ""
    title: str = ""
    repository: str = ""
    discovery_source: DiscoverySource = DiscoverySource.crossref_relation
    concept_doi: str | None = Field(
        default=None, description="Zenodo concept DOI for version grouping"
    )
    publication_year: int | None = None


class AccessibilityResult(BaseModel):
    resource: LinkedResource
    checked_at: datetime = Field(default_factory=lambda: datetime.now(tz=UTC))
    http_status: int | None = None
    is_accessible: bool = False
    requires_auth: bool = False
    error: str | None = None
