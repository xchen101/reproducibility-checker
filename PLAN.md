# Implementation Plan — Reproducibility Checker

> **Last updated:** 2026-03-15

## Status: MVP Vertical Slice Complete

The thinnest end-to-end path is implemented and verified: DOI input → metadata retrieval → resource discovery → scoring → report output.

---

## Completed

### Phase 0: Project Scaffolding
- [x] `pyproject.toml` — hatchling build, all deps, dev deps, CLI entry point, ruff/mypy/pytest config
- [x] `src/repro_checker/__init__.py` — version 0.1.0
- [x] `src/repro_checker/cli.py` — Typer app with `check` command, `--format json|markdown`
- [x] `src/repro_checker/pipeline.py` — Full orchestration: resolve → discover → verify → score → gaps → report → render
- [x] `pip install -e ".[dev]"` works, `repro-check --help` works

### Phase 1: Models
- [x] `models/paper.py` — `Author`, `License`, `Paper` with `OpenAccessStatus`, `MetadataSource` enums
- [x] `models/resources.py` — `LinkedResource`, `AccessibilityResult` with `IdentifierType`, `ResourceType`, `DiscoverySource` enums
- [x] `models/report.py` — `DimensionScore`, `Gap`, `Recommendation`, `AssessmentReport` with `Badge`, `Severity`, `Priority` enums
- [x] `models/__init__.py` — re-exports all models

### Phase 2: Config + HTTP Client + Cache
- [x] `config.py` — `Settings(BaseSettings)` with env prefix `REPRO_`, `get_settings()` cached
- [x] `cache.py` — diskcache wrapper with SHA-256 cache keys
- [x] `http_client.py` — `cached_get()`, `post_json()` (for GraphQL), shared client factory with polite-pool headers

### Phase 3: Resolvers
- [x] `resolvers/crossref.py` — JATS tag stripping, ORCID extraction, license CC detection, date parsing, relation/link/reference extraction
- [x] `resolvers/openalex.py` — Abstract reconstruction from inverted index, OA status mapping, PDF URL extraction
- [x] `resolvers/datacite.py` — GraphQL API primary (software/datasets/references/citations), Event Data REST API fallback, pre-registration detection (OSF prefix + title keywords), repository mapping by DOI prefix
- [x] `resolvers/merger.py` — Parallel `asyncio.gather`, CrossRef-preferred paper merge, OpenAlex OA overlay, resource deduplication by normalized identifier, graceful degradation on resolver failure

### Phase 4: Discovery + Verification
- [x] `discovery.py` — URL pattern classification (GitHub→code, Zenodo→dataset/software, OSF→preregistration, etc.), DAS regex scanning with DOI/URL extraction, `DiscoveryResult` dataclass with boolean flags
- [x] `verifiers/generic.py` — HTTP HEAD with GET fallback on 405, asyncio.Semaphore(10) rate limiting, auth detection (401/403)

### Phase 5: Scoring + Gaps
- [x] `scoring/rubric.py` — Dimension weights (0.30/0.25/0.20/0.25), badge thresholds (Gold≥80, Silver≥60, Bronze≥40, NI≥20, IE<20)
- [x] `scoring/engine.py` — Four FAIR-aligned dimension scorers + weighted composite + badge assignment
- [x] `scoring/gaps.py` — Rule-based gap identification (7 gap categories) + template-based recommendations

### Phase 6: Reporting
- [x] `reporting/json_report.py` — `model_dump_json(indent=2)`
- [x] `reporting/markdown_report.py` — Jinja2 template rendering with resource list
- [x] `reporting/templates/report.md.j2` — Score table, dimension details, linked resources, gaps, recommendations, errors

### Phase 7: Tests
- [x] 3 JSON fixtures (CrossRef, OpenAlex, DataCite GraphQL responses)
- [x] `test_resolvers/test_crossref.py` — 6 tests (title, JATS stripping, authors/ORCIDs, licenses, references, failure)
- [x] `test_resolvers/test_openalex.py` — 6 tests (abstract reconstruction, empty index, OA status, abstract content, referenced works)
- [x] `test_resolvers/test_datacite.py` — 7 tests (software, datasets, preregistration, Zenodo repo, OSF detection, type mapping, failure)
- [x] `test_resolvers/test_merger.py` — 5 tests (CrossRef title preference, OpenAlex OA preference, DataCite sources, deduplication, one-resolver failure)
- [x] `test_discovery.py` — 8 tests (Zenodo/GitHub/OSF classification, DAS extraction, boolean flags, type preservation)
- [x] `test_scoring/test_engine.py` — 6 tests (badge thresholds, full/zero evidence scores, OA accessibility, resource accessibility, composite)
- [x] `test_integration/test_pipeline.py` — 4 tests (markdown output, JSON output, badge assignment, gaps+recommendations)

### Verification
- [x] `pytest` — 42/42 passed
- [x] `ruff check` — all checks passed
- [x] `mypy --strict` — 0 errors in 25 source files

---

## Not Yet Started

### Phase 8: Live Testing & Hardening
- [ ] Run against real test DOIs (`10.1038/s41586-025-08888-1`, `10.1101/2023.06.23.546249`) and verify output matches expectations
- [ ] Handle edge cases discovered from live API responses
- [ ] Add `--verbose` / `--debug` logging flags to CLI
- [ ] Add progress indicators (Rich spinners/progress bars)

### Phase 9: Enhanced Verifiers (from PRD §3 Feature Group D)
- [ ] GitHub-specific verifier — check repo exists, is public, has README/LICENSE/requirements.txt/Dockerfile/tests
- [ ] Zenodo verifier — check record metadata, file list, access status via Zenodo API
- [ ] Figshare verifier — check article metadata, file access
- [ ] Verifier plugin protocol/ABC for extensibility

### Phase 10: Deeper Scoring (from PRD §5)
- [ ] Environment specification detection (requirements.txt, Dockerfile, environment.yml in repos)
- [ ] Version pinning detection (lockfiles, pinned deps)
- [ ] Test suite detection (tests/, CI config)
- [ ] `codemeta.json`, `CITATION.cff`, `datapackage.json` detection
- [ ] Data format assessment (open vs proprietary)

### Phase 11: Papers with Code Integration (from PRD §3 US-B4)
- [ ] Query Papers with Code API for known implementations
- [ ] Add as additional discovery source

### Phase 12: AI Enhancement (v0.2 scope)
- [ ] LLM integration via `litellm` for methodology classification
- [ ] Expected evidence profiling by methodology type
- [ ] AI-powered gap analysis and recommendation generation
- [ ] DAS quality assessment
- [ ] README quality assessment

### Phase 13: Batch & API (v0.3 scope)
- [ ] FastAPI REST API (`POST /assess`, `GET /report/{id}`)
- [ ] Batch processing (CSV of DOIs)
- [ ] Web frontend

---

## Architecture Notes

### Six-Layer Pipeline
```
DOI → Resolvers (CrossRef+OpenAlex+DataCite) → Discovery → Verification → Scoring → Reporting
```

### File Count
- 25 source files (src/repro_checker/)
- 10 test files + 3 fixtures
- ~2,700 lines of code total

### Key Design Decisions Implemented
- **Async I/O** throughout (httpx + asyncio.gather)
- **All AI is optional** — fully rule-based scoring works without LLM
- **Plugin-ready verifiers** — generic HTTP verifier now, specific ones planned
- **SQLite caching** via diskcache — respects API rate limits
- **Graceful degradation** — any resolver can fail without breaking the pipeline
- **DataCite GraphQL as primary** with Event Data REST fallback — this is what discovers resources that CrossRef/OpenAlex miss
