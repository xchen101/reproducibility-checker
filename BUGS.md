# Bugs & Improvements Tracker

> **Last updated:** 2026-03-15

## Bugs

### B-001: `repro-check` CLI entry point not on PATH
- **Severity:** Minor
- **Description:** `repro-check` command is installed via `[project.scripts]` in pyproject.toml but may not be on PATH in some environments (e.g., git bash on Windows). Workaround: use `python -m repro_checker.cli` instead.
- **Status:** Open

### B-002: `has_dataset` flag includes software resources
- **Severity:** Minor
- **File:** `src/repro_checker/discovery.py:217`
- **Description:** `has_dataset` is set to `True` when `ResourceType.software` is present (in addition to `ResourceType.dataset`). This conflates two distinct resource types. The evidence completeness scorer gives 25 pts for "Dataset linked" even when only software is found.
- **Status:** Open

### B-003: Containerization gap always reported
- **Severity:** Minor
- **File:** `src/repro_checker/scoring/gaps.py:93`
- **Description:** The "no containerization" gap is unconditionally added since we don't inspect repositories yet. This creates noise in reports. Should be conditional on having code/software resources, and suppressed with a note when repo inspection isn't implemented.
- **Status:** Open

---

## Improvements

### I-001: Reusability scoring placeholders
- **Priority:** High
- **Description:** Three sub-criteria in `score_reusability()` always score 0: environment specification (20 pts), version pinning (15 pts), and test suite presence (15 pts). These require repository-specific verifiers (GitHub API file listing). Maximum reusability score is currently capped at 50/100.
- **Files:** `src/repro_checker/scoring/engine.py`
- **Status:** Open — blocked on Phase 9 (enhanced verifiers)

### I-002: Live API testing needed
- **Priority:** High
- **Description:** All tests use mocked API responses. Need to validate against real API responses for the test DOIs to catch field name/structure mismatches.
- **Test DOIs:** `10.1038/s41586-025-08888-1`, `10.1101/2023.06.23.546249`
- **Status:** Open

### I-003: Zenodo version grouping not implemented
- **Priority:** Medium
- **Description:** The plan calls for grouping Zenodo software DOIs by concept DOI to avoid counting the same package multiple times. Currently, each version appears as a separate resource. The `concept_doi` field exists on `LinkedResource` but is never populated.
- **Files:** `src/repro_checker/resolvers/datacite.py`, `src/repro_checker/models/resources.py`
- **Status:** Open

### I-004: Add CLI progress indicators
- **Priority:** Medium
- **Description:** The CLI currently shows no progress during the assessment (which takes 5-30 seconds depending on APIs). Should add Rich spinners or progress bars for each pipeline stage.
- **Files:** `src/repro_checker/cli.py`, `src/repro_checker/pipeline.py`
- **Status:** Open

### I-005: Rate limiting per provider
- **Priority:** Medium
- **Description:** The plan specifies per-provider rate limiting (CrossRef polite pool, GitHub token auth, etc.). Currently, only the generic verifier uses a semaphore. Resolvers have no explicit rate limiting beyond the polite-pool `mailto` parameter.
- **Status:** Open

### I-006: DAS extraction from abstract is basic
- **Priority:** Low
- **Description:** The DAS regex scanning works for explicit URLs in abstracts but doesn't handle structured Data Availability Statements that may be in separate metadata fields or require full-text access. Future: integrate with publisher APIs or GROBID.
- **Files:** `src/repro_checker/discovery.py`
- **Status:** Open

### I-007: Interoperability scoring is coarse
- **Priority:** Low
- **Description:** The "standard schemas" check (40 pts) awards full points if *any* resource is in Zenodo/Figshare/Dryad/OSF, regardless of how many resources lack standard schemas. Should be proportional.
- **Files:** `src/repro_checker/scoring/engine.py`
- **Status:** Open

### I-008: Cache cleanup / TTL management
- **Priority:** Low
- **Description:** Cache grows indefinitely. No CLI command to clear cache, view cache stats, or configure per-resource TTL (e.g., shorter TTL for accessibility checks vs. metadata).
- **Files:** `src/repro_checker/cache.py`
- **Status:** Open

### I-009: HTML report output
- **Priority:** Low
- **Description:** The PRD mentions HTML report output. Currently only JSON and Markdown are supported. Could be added via `markdown-it-py` or a separate Jinja2 HTML template.
- **Status:** Open — deferred to v0.3

### I-010: Test coverage for edge cases
- **Priority:** Medium
- **Description:** Current tests cover the happy path well but lack edge case coverage:
  - CrossRef response with no authors
  - OpenAlex response with no abstract_inverted_index
  - DataCite GraphQL returning empty nodes
  - DOIs with unusual characters or encoding
  - Very long reference lists (100+ references)
  - Network timeouts during verification
- **Status:** Open
