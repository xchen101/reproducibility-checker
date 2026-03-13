# Reproducibility Checker

An AI-enhanced application that assesses the reproducibility readiness of research papers by analyzing their DOI metadata, linked resources, and supporting evidence.

## What It Does

Given a DOI (or persistent identifier), the Reproducibility Checker:

1. **Retrieves metadata** (abstract, methods, results) from CrossRef, DataCite, and OpenAlex
2. **Discovers linked resources** — datasets, code, software, protocols — from DOI metadata
3. **Verifies accessibility** — checks if linked resources actually resolve and are openly available
4. **Scores reproducibility readiness** across four FAIR-aligned dimensions:
   - **Evidence Completeness** (Findability)
   - **Accessibility**
   - **Interoperability**
   - **Reusability**
5. **Identifies barriers** — missing licenses, broken links, proprietary formats, lack of containerization
6. **Generates actionable recommendations** for improving reproducibility

## Scoring & Badges

| Score | Badge | Meaning |
|-------|-------|---------|
| 80-100 | **Gold** | Reproducibility Ready |
| 60-79 | **Silver** | Largely Reproducible |
| 40-59 | **Bronze** | Partially Reproducible |
| 20-39 | Needs Improvement | Major gaps |
| 0-19 | Insufficient Evidence | Little to no supporting evidence |

## Project Status

This project is currently in the **planning phase**. See [`reproducibility-checker-prd.md`](reproducibility-checker-prd.md) for the full product requirements document covering:

- Product vision and problem statement
- User personas (researchers, reviewers, funders, publishers)
- Core features and user stories
- System architecture
- FAIR-aligned scoring framework
- API integration strategy (CrossRef, DataCite, OpenAlex, GitHub, Zenodo, Figshare, Dryad)
- AI enhancement strategy (LLM-powered methodology classification, gap analysis)
- Data model
- MVP scope and roadmap
- Risk analysis
- Success metrics and KPIs
- Technical stack recommendations

## Planned Tech Stack (MVP)

- **Language:** Python 3.11+
- **HTTP Client:** httpx (async)
- **CLI Framework:** typer
- **Data Validation:** pydantic v2
- **LLM Integration:** litellm
- **Caching:** diskcache (SQLite-backed)
- **Report Generation:** Jinja2 templates

## Getting Started

> Coming soon — the MVP CLI tool is under development.

```bash
# Future usage (planned)
pip install repro-checker
repro-check 10.1038/s41586-020-2649-2
```

## Contributing

This project is in early development. Contributions, feedback, and ideas are welcome! Please open an issue to discuss proposed changes.

## License

TBD
