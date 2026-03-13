# Reproducibility Checker — Product Requirements Document

> **Version:** 1.0 | **Date:** 2026-03-12 | **Status:** Draft

---

## Table of Contents

1. [Product Vision & Problem Statement](#1-product-vision--problem-statement)
2. [User Personas](#2-user-personas)
3. [Core Features & User Stories](#3-core-features--user-stories)
4. [System Architecture](#4-system-architecture)
5. [FAIR-Aligned Scoring Framework](#5-fair-aligned-scoring-framework)
6. [API Integration Strategy](#6-api-integration-strategy)
7. [AI Enhancement Strategy](#7-ai-enhancement-strategy)
8. [Data Model](#8-data-model)
9. [MVP Scope & Roadmap](#9-mvp-scope--roadmap)
10. [Risk Analysis & Mitigations](#10-risk-analysis--mitigations)
11. [Success Metrics & KPIs](#11-success-metrics--kpis)
12. [Technical Stack](#12-technical-stack)

---

## 1. Product Vision & Problem Statement

### 1.1 The Reproducibility Crisis

Scientific research faces a systemic credibility challenge:

- **Over 14,000 retractions** occurred in 2023 alone, with 9,000+ in 2024. Fraudulent science publication is outpacing legitimate publication growth.
- A meta-analysis of 75,000 studies found approximately **1 in 7 may contain fabricated results**.
- Only **~40% of attempted replications** succeed across fields.
- Paper mills have contributed an estimated **400,000+ suspect articles** to the literature.

These are not isolated incidents — they represent a failure of verification infrastructure at scale.

### 1.2 The Problem

Researchers, reviewers, funders, and publishers currently lack an **automated, standardized way** to assess whether a given paper provides sufficient supporting evidence — data, code, software, protocols — to enable reproducibility.

Existing tools address fragments of this problem:

| Existing Tool | What It Does | Gap It Leaves |
|---|---|---|
| **CODECHECK** | Manual, human-verified execution certificates | Not scalable; requires human codecheckers |
| **PaperBench / AutoReproduce** | AI agents attempt actual code reproduction | Doesn't assess whether resources *exist* in the first place |
| **FAIR Evaluator** | Assesses FAIR compliance of a single digital object | Doesn't evaluate the *constellation* of resources linked to a paper |
| **Papers with Code** | Links papers to GitHub repositories | Doesn't assess quality, completeness, or accessibility |
| **ACM / COS Badges** | Publisher-specific, manually applied | Not registry-agnostic, not automated, not continuous |

**No single tool provides a unified, AI-enhanced, actionable assessment** that goes from DOI input to a scored reproducibility report with specific recommendations.

### 1.3 Our Vision

**A single command (or API call) that takes a DOI and returns a multi-dimensional reproducibility readiness assessment:** what supporting evidence exists, whether it is accessible, whether it is sufficient, and what specific gaps remain — powered by metadata aggregation across registries and AI-driven analysis of the paper's methodology.

### 1.4 Core Value Proposition

- **Automated**: Instant assessment vs. weeks of manual checking
- **Comprehensive**: Checks metadata, accessibility, interoperability, and reusability in one pass
- **Actionable**: Produces specific, prioritized recommendations — not just a score
- **AI-Enhanced**: Uses LLMs to understand methodology and identify what *should* exist
- **Standards-Aligned**: Scoring maps directly to FAIR principles (Findable, Accessible, Interoperable, Reusable)

---

## 2. User Personas

### 2.1 Research Author (Self-Assessment)

| | |
|---|---|
| **Goal** | Before submission, check if their paper meets reproducibility standards |
| **Pain Point** | Unclear what "sufficient" supporting evidence looks like; different journals have different expectations |
| **Value** | Actionable checklist of what to add/fix before submission |
| **Usage** | Ad hoc, pre-submission. 1–5 papers per month |

### 2.2 Peer Reviewer

| | |
|---|---|
| **Goal** | Quickly assess whether a paper under review has adequate supporting materials |
| **Pain Point** | Manually clicking through supplementary links, checking if datasets exist, verifying code runs — takes hours |
| **Value** | Structured report with verified accessibility of all claimed resources |
| **Usage** | Per-review. 2–10 papers per month |

### 2.3 Funder / Program Officer

| | |
|---|---|
| **Goal** | Portfolio-level assessment of reproducibility compliance across funded projects |
| **Pain Point** | No standardized metric to compare reproducibility readiness across hundreds of publications |
| **Value** | Aggregated scores, trend analysis, compliance dashboards |
| **Usage** | Batch analysis. Hundreds to thousands of DOIs per quarter |

### 2.4 Journal Editor / Publisher

| | |
|---|---|
| **Goal** | Enforce and monitor reproducibility policies at scale |
| **Pain Point** | Policies exist but compliance checking is entirely manual |
| **Value** | Automated screening integrated into submission workflow |
| **Usage** | Continuous. Every submitted manuscript |

### 2.5 Meta-Researcher / Bibliometrician

| | |
|---|---|
| **Goal** | Study reproducibility trends across fields, time periods, publishers |
| **Pain Point** | No structured, machine-readable reproducibility metadata exists |
| **Value** | Batch analysis API, exportable structured data |
| **Usage** | Large-scale batch. Tens of thousands of DOIs |

---

## 3. Core Features & User Stories

### Feature Group A: DOI Resolution & Metadata Retrieval

- **US-A1**: As a user, I can enter a DOI and the system resolves it to a paper with title, authors, abstract, journal, and publication date.
- **US-A2**: The system queries CrossRef, DataCite, and OpenAlex in a cascading strategy to maximize metadata completeness.
- **US-A3**: The system extracts the abstract, identifies methods indicators, and identifies stated results/conclusions.

### Feature Group B: Supporting Evidence Discovery

- **US-B1**: The system identifies all linked resources (datasets, code repositories, software, protocols) from DOI metadata fields — CrossRef `relation` fields, DataCite `relatedIdentifiers` (36 relation types), OpenAlex `referenced_works` and `related_works`.
- **US-B2**: The system checks for Data Availability Statements in metadata or abstract text.
- **US-B3**: The system identifies supplementary material links from publisher metadata.
- **US-B4**: The system checks Papers with Code for known implementations.

### Feature Group C: Supporting Evidence Completeness Score

- **US-C1**: The system produces a 0–100 "Evidence Completeness Score" based on presence/absence of key resources: datasets, code, software dependencies, protocols, statistical analysis plans, pre-registration.
- **US-C2**: The score is broken into sub-dimensions aligned with FAIR principles.
- **US-C3**: The system explains what is present and what is missing, with specific recommendations.

### Feature Group D: Accessibility Verification

- **US-D1**: For each linked resource, the system verifies it resolves (HTTP 200, not 404/403).
- **US-D2**: The system checks if resources require authentication and reports access barriers.
- **US-D3**: The system checks for embargo periods, paywalls, or institutional access requirements.
- **US-D4**: For GitHub repos, the system verifies the repository exists, is public, and has recent activity.
- **US-D5**: For Zenodo/Figshare/Dryad records, the system verifies files are downloadable.

### Feature Group E: Reproducibility Quality Assessment (AI-Enhanced)

- **US-E1**: Using LLM analysis of the abstract and methods, the system identifies what types of supporting evidence would be *expected* for this kind of research.
- **US-E2**: The system compares expected evidence against discovered evidence to identify gaps.
- **US-E3**: For code repositories, the system checks for: README, LICENSE, requirements/environment files, `codemeta.json`, CI configuration, tests.
- **US-E4**: For datasets, the system checks for: metadata completeness, format documentation, data dictionaries, provenance information.

### Feature Group F: Reusability Assessment

- **US-F1**: The system checks licensing of all linked resources (open license present? machine-readable?).
- **US-F2**: The system checks for standard, open formats (CSV vs. proprietary, open file formats).
- **US-F3**: The system checks for version pinning in code dependencies.
- **US-F4**: The system checks for containerization (Dockerfile, Singularity, Binder badge).

### Feature Group G: Report Generation

- **US-G1**: The system produces a structured JSON report with all scores, findings, and recommendations.
- **US-G2**: The system produces a human-readable Markdown/HTML report.
- **US-G3**: Reports include a summary badge (Gold/Silver/Bronze) for quick reference.
- **US-G4**: Reports include specific, actionable mitigations for each identified gap.

---

## 4. System Architecture

### 4.1 High-Level Data Flow

```
[User Input: DOI]
       |
       v
+---------------------------+
| DOI Resolver Layer        |
|  - CrossRef API           |
|  - DataCite API           |
|  - OpenAlex API           |
+---------------------------+
       |
       v
+---------------------------+
| Metadata Normalization    |
|  - Merge & deduplicate    |
|  - Extract abstract,      |
|    methods, resource links |
|  - Normalize relation      |
|    types                   |
+---------------------------+
       |
       v
+---------------------------+
| Resource Discovery        |
|  - Parse relatedIdentifiers|
|  - Check DAS (regex + NLP)|
|  - Query Papers with Code |
|  - Resolve supplementary  |
|    material URLs           |
+---------------------------+
       |
       v
+---------------------------+
| Resource Verification     |  (parallel, async)
|  - HTTP HEAD/GET checks   |
|  - GitHub API: repo meta, |
|    file listing            |
|  - Zenodo/Figshare/Dryad  |
|    API: record checks      |
+---------------------------+
       |
       v
+---------------------------+
| AI Analysis Layer         |
|  - LLM: Classify methods  |
|  - LLM: Expected evidence |
|    profile                 |
|  - LLM: Gap analysis      |
|  - Repo structure analysis |
|    (rule-based + AI)       |
+---------------------------+
       |
       v
+---------------------------+
| Scoring Engine            |
|  - Evidence Completeness  |
|  - Accessibility          |
|  - Interoperability       |
|  - Reusability            |
|  - Composite Score        |
+---------------------------+
       |
       v
+---------------------------+
| Report Generator          |
|  - JSON structured output |
|  - Markdown/HTML report   |
|  - Badge assignment       |
|  - Recommendations        |
+---------------------------+
```

### 4.2 Key Architectural Decisions

| Decision | Rationale |
|---|---|
| **Async I/O** (`asyncio` + `httpx`) | All external API calls happen concurrently; resource verification is embarrassingly parallel |
| **Caching layer** (SQLite-backed `diskcache`) | CrossRef/DataCite metadata rarely changes; avoids redundant API calls and respects rate limits |
| **Plugin architecture** for verifiers | Each resource type (GitHub, Zenodo, Figshare, Dryad, generic URL) has a self-contained verifier plugin — easy to add new repositories |
| **LLM abstraction** via `litellm` | Supports OpenAI, Anthropic, local models (Ollama) through a unified interface; avoids vendor lock-in |
| **Rate limiter** per API provider | Respects CrossRef polite pool, GitHub token limits, Zenodo rate limits |
| **All AI is optional** | The system produces valid (if less nuanced) results with rule-based fallbacks; AI enhances but is not required |

---

## 5. FAIR-Aligned Scoring Framework

### 5.1 Scoring Dimensions

The assessment produces four dimension scores (0–100 each) and a weighted composite score.

### 5.2 Dimension 1: Evidence Completeness (Findability — F)

*Maps to FAIR F1–F4. Measures whether supporting resources exist and are discoverable.*

| Criterion | Weight | 0 (Missing) | 1 (Partial) | 2 (Complete) |
|---|---|---|---|---|
| Dataset linked in metadata | 20% | No dataset reference | Mentioned in text, no persistent ID | DOI/persistent ID in metadata |
| Code/software linked | 20% | No code reference | GitHub URL in text only | DOI'd archive (Zenodo) + repo link in metadata |
| Pre-registration / protocol | 10% | None | Mentioned but not linked | Registered with persistent ID (OSF, AsPredicted) |
| Statistical analysis plan | 5% | None | Described in methods | Separate linked document |
| Supplementary materials | 10% | None | Referenced but inaccessible | Linked and accessible |
| Data Availability Statement | 10% | None | Generic ("available on request") | Specific with identifiers |

### 5.3 Dimension 2: Accessibility (A)

*Maps to FAIR A1–A2. Measures whether discovered resources can actually be accessed.*

| Criterion | Weight | 0 (Poor) | 1 (Partial) | 2 (Good) |
|---|---|---|---|---|
| Resource URL resolves | 30% | 404 / timeout | Redirects or requires login | Direct HTTP 200 |
| Open access (no paywall) | 25% | Paywalled, no alternative | Green OA / preprint available | Gold OA / CC license |
| No authentication required | 20% | Requires institutional access | Free registration required | Fully open |
| Persistent identifier | 15% | URL only, no PID | Handle / ARK | DOI |
| Long-term preservation | 10% | Personal website / Dropbox | Institutional repository | Certified repository (CoreTrustSeal) |

### 5.4 Dimension 3: Interoperability (I)

*Maps to FAIR I1–I3. Measures whether resources use standard, machine-readable formats.*

| Criterion | Weight | 0 (Poor) | 1 (Partial) | 2 (Good) |
|---|---|---|---|---|
| Data in open format | 25% | Proprietary binary | Common but proprietary (Excel) | Open standard (CSV, JSON, HDF5, Parquet) |
| Metadata schema used | 20% | No metadata | Basic metadata | Rich schema (DataCite, Dublin Core, CodeMeta) |
| Vocabulary / ontology used | 15% | No standard terms | Field-specific terms | Linked to ontology (OBO, schema.org) |
| Cross-references between resources | 20% | Isolated resources | One-way links | Bidirectional (paper<->data, data<->paper) |
| Machine-readable documentation | 20% | None | README only | Structured (`codemeta.json`, `CITATION.cff`, `datapackage.json`) |

### 5.5 Dimension 4: Reusability (R)

*Maps to FAIR R1. Measures whether resources can be effectively reused to reproduce or build upon results.*

| Criterion | Weight | 0 (Poor) | 1 (Partial) | 2 (Good) |
|---|---|---|---|---|
| License present and open | 25% | No license | License present but restrictive | OSI-approved / CC-BY |
| Environment reproducibility | 20% | No info | `requirements.txt` / `environment.yml` | Dockerfile / Binder / Nix |
| Dependency version pinning | 15% | No versioning | Unpinned dependencies | Fully pinned with lockfile |
| Tests present | 15% | None | Some tests | CI-integrated test suite |
| Provenance documented | 15% | No provenance | Partial (collection date) | Full (who, what, when, why, how) |
| Community standards compliance | 10% | None | Partial (MIAME, MINSEQE, etc.) | Full compliance documented |

### 5.6 Composite Score & Badge System

```
Reproducibility Readiness Score =
    0.30 x Evidence Completeness
  + 0.25 x Accessibility
  + 0.20 x Interoperability
  + 0.25 x Reusability
```

| Score Range | Badge | Meaning |
|---|---|---|
| **80–100** | **Gold** — Reproducibility Ready | All key resources present, accessible, well-documented |
| **60–79** | **Silver** — Largely Reproducible | Most resources present, minor gaps |
| **40–59** | **Bronze** — Partially Reproducible | Some resources present, significant gaps |
| **20–39** | **Needs Improvement** | Major gaps in supporting evidence |
| **0–19** | **Insufficient Evidence** | Little to no supporting evidence discoverable |

---

## 6. API Integration Strategy

### 6.1 Resolution Order (Cascading with Merge)

**Step 1 — Identify resource type from DOI prefix:**
- `10.5281` (Zenodo), `10.6084` (Figshare), `10.5061` (Dryad) → DataCite primary
- Most `10.xxxx` → CrossRef first (journal articles)
- Universal fallback: DOI content negotiation (`Accept: application/vnd.citationstyles.csl+json`)

**Step 2 — Primary metadata retrieval (parallel):**

| Source | Endpoint | Key Fields Extracted |
|---|---|---|
| **CrossRef** | `GET https://api.crossref.org/works/{doi}` | `relation`, `reference`, `abstract`, `license`, `link`, `funder` |
| **DataCite** | `GET https://api.datacite.org/dois/{doi}` | `relatedIdentifiers` (36 relation types), `types.resourceTypeGeneral`, `rightsList` |
| **OpenAlex** | `GET https://api.openalex.org/works/doi:{doi}` | `open_access`, `locations`, `concepts`, `grants`, `referenced_works`, `related_works` |

**Step 3 — Merge strategy:**
- **Union** of all discovered related identifiers
- Prefer **OpenAlex** for open access status (aggregates Unpaywall)
- Prefer **DataCite** for dataset/software metadata richness
- Prefer **CrossRef** for citation and reference completeness

**Step 4 — Resource-specific deep retrieval:**

| Resource Type | API Used | Checks Performed |
|---|---|---|
| GitHub repos | GitHub REST API | `GET /repos/{owner}/{repo}` — license, topics; contents check for README, LICENSE, `codemeta.json`, Dockerfile, `requirements.txt`, tests/ |
| Zenodo records | Zenodo API | `GET /api/records/{id}` — metadata, files list, access status |
| Figshare articles | Figshare API | `GET /v2/articles/{id}` — metadata, file access |
| Dryad datasets | Dryad API | `GET /api/v2/datasets/{doi}` — metadata, curation status |
| Generic URLs | HTTP | HEAD request with redirect following, status code check |

### 6.2 Rate Limiting & Authentication

| API | Auth Required | Rate Limit Strategy |
|---|---|---|
| CrossRef | No (use `mailto` for polite pool) | Include email in query parameter for faster responses |
| DataCite | No | Generous limits; no special handling needed |
| OpenAlex | No (use `mailto` for polite pool) | Include email for better performance |
| GitHub | Token recommended | 5,000 req/hr with token vs. 60 without. **Required for batch use** |
| Zenodo | Token optional | Increases rate limit for batch operations |

### 6.3 Fallback Strategy

If a primary API returns 404 or incomplete data:
1. Try secondary sources (e.g., if CrossRef misses, try DataCite)
2. Use DOI content negotiation as universal fallback
3. For resources: fall back to URL resolution + HTML scraping of landing page metadata
4. Report which checks could not be completed (graceful degradation, never silent failure)

---

## 7. AI Enhancement Strategy

### 7.1 Rule-Based vs. AI-Enhanced

| Task | Approach | Rationale |
|---|---|---|
| DOI resolution & metadata extraction | **Rule-based** | Structured API responses; deterministic |
| URL accessibility checking | **Rule-based** | HTTP status codes; deterministic |
| License detection | **Rule-based** | SPDX identifiers; regex matching |
| File format identification | **Rule-based** | File extensions and MIME types |
| `codemeta.json` / `CITATION.cff` parsing | **Rule-based** | Structured formats with defined schemas |
| Methodology classification | **AI-enhanced** | Requires understanding of abstract text semantics |
| Expected evidence profiling | **AI-enhanced** | Domain knowledge about what reproducibility requires per methodology type |
| Gap analysis & explanation | **AI-enhanced** | Natural language reasoning about what's missing and why it matters |
| DAS quality assessment | **AI-enhanced** | Parsing and classifying free-text statements |
| README quality assessment | **AI-enhanced** | Evaluating whether documentation enables reproduction |
| Mitigation generation | **AI-enhanced** | Producing specific, contextual recommendations |

### 7.2 AI-Powered Analysis Details

#### Methodology Classification

Given the abstract/methods text, the LLM classifies the research methodology:
- Computational / simulation
- Experimental (wet lab)
- Clinical trial
- Survey / observational study
- Meta-analysis / systematic review
- Theoretical / mathematical
- Mixed methods

This classification drives the **expected evidence profile** — what a fully reproducible paper of this type should include.

#### Expected Evidence Profiling

Examples by methodology:

| Methodology | Expected Evidence |
|---|---|
| **Computational biology** | Source code, input datasets, environment specification, random seeds, output benchmarks |
| **Clinical trial** | Protocol registration, anonymized patient data (or synthetic), statistical analysis plan, CONSORT checklist |
| **Wet lab experiment** | Detailed protocol, raw data, reagent identifiers (RRIDs), analysis code, materials list |
| **Meta-analysis** | Search strategy, inclusion/exclusion criteria, extracted data, analysis code, PRISMA checklist |

#### Gap Analysis

The LLM compares the expected evidence profile against actually discovered resources and generates:
- What is **present** and sufficient
- What is **present but insufficient** (e.g., code exists but has no environment specification)
- What is **missing entirely**
- **Why each gap matters** for reproducibility

#### Mitigation Recommendations

For each identified gap, the LLM generates a specific, actionable recommendation. Example:

> **Gap:** No environment specification found for code repository.
> **Recommendation:** Add a `requirements.txt` (minimal) or preferably a `Dockerfile` / `environment.yml` to enable environment reproduction. Consider using [repo2docker](https://repo2docker.readthedocs.io/) or adding a [Binder](https://mybinder.org/) badge for one-click reproducibility.
> **Effort:** Minimal (30 minutes)
> **Priority:** High

### 7.3 LLM Integration Architecture

```python
class LLMProvider(Protocol):
    async def analyze(self, prompt: str, schema: dict) -> dict: ...

class AnthropicProvider(LLMProvider): ...
class OpenAIProvider(LLMProvider): ...
class LocalProvider(LLMProvider): ...  # Ollama, vLLM
```

Key design decisions:
- **Structured output** (JSON mode / tool use) for all LLM calls to ensure parseable results
- **Prompt templates** stored as versioned YAML files — iterate without code changes
- **All LLM calls are optional** — rule-based fallbacks ensure the system works without AI
- **Token budget**: ~2,000–4,000 tokens per assessment (~$0.002–$0.01 with Haiku-class models)

---

## 8. Data Model

### 8.1 Core Entities

```
Paper
├── doi: str (primary key)
├── title: str
├── authors: list[Author]
├── abstract: str
├── publication_date: date
├── journal: str
├── publisher: str
├── methodology_type: enum
├── open_access_status: enum (gold, green, hybrid, bronze, closed)
├── data_availability_statement: str | None
└── metadata_sources: list[enum(crossref, datacite, openalex)]

LinkedResource
├── id: UUID
├── paper_doi: str (FK → Paper)
├── identifier: str (DOI, URL, or other PID)
├── identifier_type: enum (doi, url, ark, handle, urn)
├── resource_type: enum (dataset, code, software, protocol, preregistration, supplementary, other)
├── relation_type: str (DataCite vocabulary)
├── title: str | None
├── repository: str | None (github, zenodo, figshare, dryad, osf, other)
└── discovery_source: enum (crossref_relation, datacite_related, openalex_referenced, das_extraction, papers_with_code)

AccessibilityCheck
├── id: UUID
├── resource_id: UUID (FK → LinkedResource)
├── checked_at: datetime
├── http_status: int | None
├── is_accessible: bool
├── requires_auth: bool
├── access_type: enum (open, registration, institutional, restricted, unknown)
├── has_persistent_id: bool
└── preservation_status: enum (certified_repo, institutional_repo, commercial, personal, unknown)

ResourceQuality
├── id: UUID
├── resource_id: UUID (FK → LinkedResource)
├── has_license: bool
├── license_type: str | None
├── license_is_open: bool
├── has_readme: bool
├── has_metadata_file: bool (codemeta.json, CITATION.cff, datapackage.json)
├── has_environment_spec: bool (requirements.txt, Dockerfile, environment.yml)
├── has_tests: bool
├── has_ci: bool
├── format_openness: enum (open, common_proprietary, proprietary, unknown)
├── version_pinning: enum (full, partial, none, na)
└── documentation_quality_score: float (0–1, AI-assessed)

AssessmentReport
├── id: UUID
├── paper_doi: str (FK → Paper)
├── assessed_at: datetime
├── evidence_completeness_score: float (0–100)
├── accessibility_score: float (0–100)
├── interoperability_score: float (0–100)
├── reusability_score: float (0–100)
├── composite_score: float (0–100)
├── badge: enum (gold, silver, bronze, needs_improvement, insufficient)
├── methodology_classification: str
├── expected_evidence_profile: dict
├── gaps: list[Gap]
└── recommendations: list[Recommendation]

Gap
├── category: str
├── severity: enum (critical, major, minor)
├── description: str
└── fair_principle: str (F1, F2, A1, I1, R1, etc.)

Recommendation
├── gap_id: reference
├── action: str
├── priority: enum (high, medium, low)
├── effort: enum (minimal, moderate, significant)
└── example: str | None
```

### 8.2 Entity Relationships

```
Paper (1) ──────── (*) LinkedResource
                        │
                        ├── (1) AccessibilityCheck
                        └── (1) ResourceQuality

Paper (1) ──────── (*) AssessmentReport
                        │
                        ├── (*) Gap
                        └── (*) Recommendation
```

---

## 9. MVP Scope & Roadmap

### 9.1 MVP (v0.1) — Python CLI Tool | ~8–10 weeks

**In scope:**
- [x] DOI input via CLI (`repro-check 10.1038/s41586-020-2649-2`)
- [x] CrossRef + DataCite + OpenAlex metadata retrieval and merge
- [x] Related resource discovery from structured metadata fields
- [x] HTTP accessibility checks for all discovered resources
- [x] GitHub repository structure analysis (LICENSE, README, requirements.txt, Dockerfile, tests)
- [x] Rule-based scoring for all four dimensions (no AI required)
- [x] JSON and Markdown report output
- [x] Badge assignment
- [x] Basic template-based recommendations
- [x] SQLite caching of API responses
- [x] Configuration via YAML file (API tokens, LLM provider)
- [x] Python 3.11+, pip-installable package

**Out of scope for MVP:**
- Full-text analysis (abstract only)
- LLM-powered methodology classification (keyword heuristics instead)
- Web UI
- Batch processing
- Publisher API integrations

### 9.2 v0.2 — AI Enhancement | ~4–6 weeks after MVP

- LLM integration for methodology classification
- LLM-powered gap analysis and recommendation generation
- Data Availability Statement extraction from abstracts
- README quality assessment via LLM
- Configurable LLM provider (Anthropic Claude, OpenAI, local via Ollama)

### 9.3 v0.3 — Web UI & API | ~6–8 weeks

- FastAPI REST API (`POST /assess`, `GET /report/{id}`)
- React / Next.js web frontend with DOI input, live progress, visual report
- Interactive score breakdown with drill-down
- PDF report export
- User accounts for saved assessments

### 9.4 v1.0 — Production Release

- Batch assessment API (CSV of DOIs)
- Publisher integration (OJS plugin, editorial manager webhook)
- CI/CD integration (GitHub Action that checks reproducibility on paper repo push)
- Funder dashboard with portfolio-level analytics
- Historical tracking (re-assess same DOI over time, track improvement)
- Community-contributed verifier plugins
- Public API with rate limiting and API keys

### 9.5 Future Vision

- Full-text analysis via GROBID or publisher APIs
- Automated code execution testing (sandboxed, using Binder/repo2docker)
- Cross-paper comparison ("papers in this field average X score")
- Integration with ORCID for author reproducibility profiles
- Machine-readable badges (JSON-LD embedded in paper metadata)
- Certification workflow (CODECHECK-compatible)

---

## 10. Risk Analysis & Mitigations

| # | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| 1 | **Metadata incompleteness** — Many papers lack structured resource links in CrossRef/DataCite | High | High | Use OpenAlex as aggregator; add DAS text extraction; fall back to reference list parsing. Accept and report "insufficient metadata" rather than false negatives |
| 2 | **API rate limiting / downtime** | Medium | Medium | Implement caching (TTL: 24h for metadata, 1h for accessibility checks). Graceful degradation: report which checks could not be completed |
| 3 | **LLM hallucination in gap analysis** | Medium | High | All AI assessments flagged as "AI-suggested" in reports. Rule-based scoring is authoritative; AI provides supplementary analysis only |
| 4 | **False sense of security from high scores** | Medium | High | Explicitly state that scores measure *evidence availability*, not *correctness of results*. Clear disclaimer in every report |
| 5 | **Paywalled full text limits analysis** | High | Medium | MVP uses abstract + metadata only. Future: use Unpaywall for OA versions, GROBID for preprints |
| 6 | **Gaming the score** | Low | Medium | Score methodology published openly. Community governance for rubric evolution. Weight adjustments based on empirical validation |
| 7 | **Scope creep into actual reproduction** | Medium | Medium | Clearly position as "reproducibility *readiness* assessment" — complementary to tools like PaperBench, not a replacement |
| 8 | **Maintaining API integrations** | Medium | Low | Plugin architecture isolates each API. Version-pinned API clients. Integration tests per provider |
| 9 | **Cost of LLM calls at scale** | Medium | Medium | LLM calls are optional. Use small/fast models for classification. Cache LLM results per DOI. Estimated: ~$0.002–$0.01 per assessment |

---

## 11. Success Metrics & KPIs

### 11.1 Product Metrics

| Metric | Target (6 months) | Target (1 year) |
|---|---|---|
| Assessments per month | 1,000 | 10,000 |
| Unique DOIs assessed | 5,000 | 50,000 |
| API response time (P95) | < 30 seconds | < 20 seconds |

### 11.2 Quality Metrics

| Metric | Target |
|---|---|
| Metadata coverage rate (% of papers with at least 1 linked resource discovered) | > 60% |
| Accessibility verification accuracy (vs. manual validation) | > 95% |
| AI methodology classification accuracy (vs. labeled set) | > 85% |

### 11.3 Adoption Metrics

| Metric | Measurement |
|---|---|
| GitHub stars / PyPI downloads | Community traction |
| API integrations by publishers/platforms | Institutional adoption |
| Repeat usage rate (users assessing > 5 papers) | Stickiness |
| Citations in meta-research publications | Academic impact |

### 11.4 Impact Metrics (Long-term)

| Metric | Question Answered |
|---|---|
| Score improvement over time | Do papers from adopting journals show improving scores? |
| Correlation with replication success | Do higher-scored papers replicate more often? |
| Policy adoption | How many funders/publishers incorporate the score into requirements? |

---

## 12. Technical Stack

### 12.1 MVP (Python CLI)

| Component | Technology | Rationale |
|---|---|---|
| Language | Python 3.11+ | Ecosystem for scientific computing; async support |
| HTTP Client | `httpx` | Async support, HTTP/2, modern API |
| CLI Framework | `typer` | Type-hint-based, auto-generated help |
| Configuration | `pydantic-settings` | YAML + env vars, validation built-in |
| Caching | `diskcache` | SQLite-backed, zero config |
| Data Validation | `pydantic` v2 | All API responses and internal models |
| Testing | `pytest` + `pytest-asyncio` + `respx` | Async test support, HTTP mocking |
| LLM Integration | `litellm` | Unified interface to 100+ providers |
| Report Generation | `Jinja2` templates | Markdown/HTML via `markdown-it-py` |
| Packaging | `hatchling` | Modern Python packaging, PyPI publish |
| Linting | `ruff` | Fast, comprehensive |
| Type Checking | `mypy` (strict mode) | Catch type errors early |

### 12.2 Web API (v0.3+)

| Component | Technology |
|---|---|
| API Framework | FastAPI |
| Task Queue | Celery + Redis |
| Database | PostgreSQL (via SQLAlchemy + Alembic) |
| Caching | Redis |
| Auth | API keys → OAuth2 (for publisher integrations) |
| Deployment | Docker → Kubernetes |
| Monitoring | Prometheus + Grafana |

### 12.3 Web Frontend (v0.3+)

| Component | Technology |
|---|---|
| Framework | Next.js 14+ (App Router) |
| Styling | Tailwind CSS |
| Charts | Recharts or D3 |
| State Management | TanStack Query |
| Deployment | Vercel |

### 12.4 Project Structure (MVP)

```
repro-checker/
├── src/
│   └── repro_checker/
│       ├── __init__.py
│       ├── cli.py                      # Typer CLI entry point
│       ├── config.py                   # Pydantic-settings configuration
│       ├── models/
│       │   ├── paper.py                # Paper, LinkedResource, etc.
│       │   ├── scores.py               # Score models and badge logic
│       │   └── report.py               # AssessmentReport model
│       ├── resolvers/
│       │   ├── __init__.py
│       │   ├── crossref.py             # CrossRef API client
│       │   ├── datacite.py             # DataCite API client
│       │   ├── openalex.py             # OpenAlex API client
│       │   └── merger.py               # Metadata merge logic
│       ├── verifiers/
│       │   ├── __init__.py
│       │   ├── base.py                 # Verifier protocol / ABC
│       │   ├── github.py               # GitHub repo verifier
│       │   ├── zenodo.py               # Zenodo record verifier
│       │   ├── figshare.py             # Figshare verifier
│       │   └── generic.py              # HTTP HEAD verifier
│       ├── analyzers/
│       │   ├── __init__.py
│       │   ├── evidence.py             # Evidence completeness analysis
│       │   ├── accessibility.py        # Accessibility scoring
│       │   ├── interoperability.py     # Interoperability scoring
│       │   ├── reusability.py          # Reusability scoring
│       │   └── ai_analyzer.py          # LLM-powered analysis (v0.2)
│       ├── scoring/
│       │   ├── engine.py               # Composite scoring logic
│       │   └── rubric.py               # Rubric definitions (weights, thresholds)
│       ├── reporting/
│       │   ├── json_report.py
│       │   ├── markdown_report.py
│       │   └── templates/              # Jinja2 templates
│       └── cache.py                    # Caching layer
├── tests/
│   ├── fixtures/                       # Saved API responses for testing
│   ├── test_resolvers/
│   ├── test_verifiers/
│   ├── test_analyzers/
│   ├── test_scoring/
│   └── test_integration/
├── pyproject.toml
└── README.md
```

---

## Appendix A: Glossary

| Term | Definition |
|---|---|
| **DOI** | Digital Object Identifier — a persistent identifier for scholarly resources |
| **FAIR** | Findable, Accessible, Interoperable, Reusable — principles for scientific data management |
| **DAS** | Data Availability Statement — a section in papers describing where data can be found |
| **PID** | Persistent Identifier — any long-lived identifier (DOI, Handle, ARK, etc.) |
| **CodeMeta** | A metadata standard (JSON-LD) for describing research software |
| **ORCID** | Open Researcher and Contributor ID — a persistent identifier for researchers |
| **RRID** | Research Resource Identifier — persistent IDs for research resources (antibodies, organisms, tools) |
| **CoreTrustSeal** | A certification for trustworthy data repositories |
| **GROBID** | Machine learning tool for extracting structured information from scholarly PDFs |

## Appendix B: References

- FAIR Principles: https://www.go-fair.org/fair-principles/
- CrossRef API: https://www.crossref.org/categories/apis
- DataCite Metadata Schema: https://datacite-metadata-schema.readthedocs.io/
- OpenAlex API: https://developers.openalex.org/
- CODECHECK: https://codecheck.org.uk/
- CodeMeta: https://codemeta.github.io/
- FAIR Maturity Evaluator: https://fairsharing.github.io/FAIR-Evaluator-FrontEnd/
- Zenodo API: https://developers.zenodo.org/
