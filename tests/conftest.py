"""Shared test fixtures."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def crossref_response() -> dict:
    return json.loads((FIXTURES_DIR / "crossref_response.json").read_text())


@pytest.fixture
def openalex_response() -> dict:
    return json.loads((FIXTURES_DIR / "openalex_response.json").read_text())


@pytest.fixture
def datacite_graphql_response() -> dict:
    return json.loads((FIXTURES_DIR / "datacite_graphql_response.json").read_text())
