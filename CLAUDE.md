# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Reproducibility Checker: a Python CLI tool that takes a DOI and produces a multi-dimensional reproducibility readiness assessment of research papers. It queries metadata APIs (CrossRef, DataCite, OpenAlex), discovers and verifies linked resources (datasets, code, protocols), scores reproducibility across four FAIR-aligned dimensions, and generates actionable reports.

**Status:** MVP vertical slice complete — full pipeline implemented and verified (42 tests, ruff clean, mypy strict clean). See `PLAN.md` for implementation status and `BUGS.md` for known issues.

## Commands

```bash
# Install (editable dev install)
pip install -e ".[dev]"

# Run CLI
repro-check <DOI>

# Tests
pytest
pytest tests/test_resolvers/       # single test directory
pytest -k "test_crossref"          # single test by name

# Linting & type checking
ruff check src/ tests/
ruff format src/ tests/
mypy src/
```

## Architecture

Six-layer pipeline, each layer feeds the next:

1. **Resolvers** (`resolvers/`) — Fetch metadata from CrossRef, DataCite, OpenAlex in parallel; merge results (union of related identifiers, prefer OpenAlex for OA status, DataCite for dataset metadata, CrossRef for citations)
2. **Resource Discovery** (`discovery.py`) — URL pattern classification, DAS regex extraction, boolean resource flags
3. **Verifiers** (`verifiers/`) — Generic HTTP HEAD/GET verifier with semaphore rate limiting. Plugin architecture planned for GitHub/Zenodo/Figshare-specific verifiers
4. **Scoring Engine** (`scoring/`) — Score each FAIR dimension: Evidence Completeness, Accessibility, Interoperability, Reusability
5. **Scoring Engine** (`scoring/`) — Weighted composite: 0.30×Evidence + 0.25×Accessibility + 0.20×Interoperability + 0.25×Reusability → badge (Gold/Silver/Bronze/Needs Improvement/Insufficient)
6. **Report Generator** (`reporting/`) — JSON structured output + Markdown/HTML via Jinja2 templates

## Key Design Decisions

- **Async I/O** throughout (`asyncio` + `httpx`) — all external calls are concurrent
- **All AI is optional** — rule-based scoring is authoritative; LLM analysis (via `litellm`) enhances but system works without it
- **Plugin verifiers** — new repository types added by implementing a verifier protocol
- **SQLite caching** (`diskcache`) — metadata rarely changes; respect API rate limits
- **Per-provider rate limiting** — CrossRef polite pool (mailto), GitHub token auth, etc.
- **Graceful degradation** — report which checks couldn't complete, never fail silently

## Tech Stack (MVP)

Python 3.11+, httpx, typer, pydantic v2, pydantic-settings, diskcache, Jinja2, rich, hatchling (packaging), ruff (lint/format), mypy (strict), pytest + pytest-asyncio + respx (testing)

## Data Model

Core entities: `Paper` → `LinkedResource` → `AccessibilityResult` → `AssessmentReport` (with `DimensionScore`, `Gap`, `Recommendation`). All models use pydantic v2 with `StrEnum`. See PRD §8 for full schema.

## Project Layout

Source under `src/repro_checker/`, entry point at `cli.py`. Tests mirror source structure under `tests/` with saved API response fixtures in `tests/fixtures/`.

## Key Files

- `PLAN.md` — Implementation plan with completed/remaining phases
- `BUGS.md` — Known bugs and improvement tracker
- `reproducibility-checker-prd.md` — Full product requirements document
