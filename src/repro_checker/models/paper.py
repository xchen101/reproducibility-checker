"""Paper and author models."""

from __future__ import annotations

from datetime import date
from enum import StrEnum

from pydantic import BaseModel, Field


class OpenAccessStatus(StrEnum):
    gold = "gold"
    green = "green"
    hybrid = "hybrid"
    bronze = "bronze"
    closed = "closed"
    unknown = "unknown"


class MetadataSource(StrEnum):
    crossref = "crossref"
    datacite = "datacite"
    openalex = "openalex"


class Author(BaseModel):
    given: str = ""
    family: str = ""
    orcid: str | None = None

    @property
    def full_name(self) -> str:
        return f"{self.given} {self.family}".strip()


class License(BaseModel):
    url: str = ""
    label: str = ""
    is_open: bool = False


class Paper(BaseModel):
    doi: str
    title: str = ""
    authors: list[Author] = Field(default_factory=list)
    abstract: str = ""
    publication_date: date | None = None
    journal: str = ""
    publisher: str = ""
    open_access_status: OpenAccessStatus = OpenAccessStatus.unknown
    licenses: list[License] = Field(default_factory=list)
    links: list[str] = Field(default_factory=list)
    metadata_sources: list[MetadataSource] = Field(default_factory=list)
    data_availability_statement: str | None = None
    reference_count: int = 0
