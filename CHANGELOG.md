# Changelog

All notable changes to therapeutic-sound-space-design will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] — 2026-07-13

### Added

#### Core Skill System
- `skills/main.md` — Production-grade harness orchestrator with 6-step execution protocol, bilingual support (Vietnamese/English), stateful context management, structured error recovery, and 10-point quality gate system (U1–U6 universal + G1–G4 domain).
- `skills/sub-gather-requirements.md` — Intake specialist with therapeutic goal taxonomy (6 goals), user profile dimensions, space parameter reference, structured intake assessment, clarification loop (max 2 questions), constraint/risk assessment, and comprehensive decision tree.
- `skills/sub-evidence-collector.md` — Data librarian with 4-tier evidence source hierarchy, multi-source aggregation, tiered fallback chain (primary → secondary → cached → gap), data quality validation, and conflict detection.
- `skills/sub-core-analysis.md` — Sound-space designer with complete frequency protocol reference (10+ frequencies with evidence tiers), playlist architecture (4-phase arc), acoustic design with Sabine formula and absorption coefficient tables, spatial audio configuration matrix (6 configurations), outcome measurement protocol (8 instruments), safety analysis, and multi-scenario projections.
- `skills/sub-knowledge-updater.md` — Research librarian with evidence tier system, topic-to-knowledge base mapping, coverage rating scale, gap detection triggers, keyword extraction protocol, and design claim coverage matrix.
- `skills/sub-advisor.md` — Senior advisor with 4-category verdict taxonomy, risk assessment framework (probability × impact matrix), domain risk catalog (7 categories), multi-scenario projections, prioritized risk scoring, evidence chain construction, and remediation roadmap.

#### Knowledge Base
- `SECOND-KNOWLEDGE-BRAIN.md` — Comprehensive living knowledge base with 7 sections: therapeutic goals with EEG band mapping, room acoustics with Sabine formula and absorption coefficient tables (12 materials across 6 frequency bands), spatial audio configurations, outcome measurement instruments (8 clinical tools), evidence hierarchy, 10 key research papers with DOIs/tiers, SOTA methods (7 research frontiers), 6 software tools, 6 hardware categories, authoritative organizations (5), academic journals (10), standards (5), therapeutic decision framework, playlist architecture template, room treatment design process (9 steps), and safety protocol (8 risk categories).

#### Python Tools
- `tools/knowledge_updater.py` — Production-grade crawl pipeline with ArXiv API, Semantic Scholar API, and RSS feed integration; SHA256 deduplication; composite scoring (recency + keyword relevance + citation count); exponential backoff retry; structured logging with file rotation; YAML config externalization; `--dry-run`, `--news-only`, `--keywords`, and `--config` CLI flags.
- `tools/validate_project.py` — 8-File Contract + structural integrity validator covering 60+ checks across mandatory files, frontmatter, sections, quality gates, knowledge base content, test scenarios, and open-source documentation.
- `tools/run_test_scenarios.py` — Production-grade structural and content validator with 50+ checks across file structure, frontmatter validation, quality gate coverage, knowledge base validation, scenario coverage, and code integrity.
- `tools/test_knowledge_updater.py` — Unit tests for SHA256 hash dedup, composite scoring (range validation), and entry formatting.

#### Testing & Validation
- `tests/test-scenarios.md` — 5 end-to-end scenarios with gate coverage matrix and verdict coverage.
- `tests/TEST_RESULTS.md` — Comprehensive validation summary covering all test suites.

#### Project Infrastructure
- `config.yaml` — External configuration with knowledge domain config (10 keywords, 5 ArXiv categories, 3 RSS feeds, 10 authoritative sources), scoring weights, logging config, and pipeline parameters.
- `pyproject.toml` — Python packaging with dependencies, optional crawl/dev deps, classifiers, CLI entry points, and tool config (ruff, pytest).
- `LICENSE` — MIT License.
- `progression.json` — Phase completion tracking metadata.
- `CONTRIBUTING.md` — Contributor guidelines with development setup, code standards, testing, PR process, and skill authoring guide.
- `CHANGELOG.md` — This file.
- `.gitignore` — Python project exclusions.
- `requirements.txt` — Core Python dependencies.
- `CLAUDE.md` — Skill identity and harness documentation.
- `PROJECT-detail.md` — Full technical specification with architecture, sub-skill catalog, E2E flow, quality gates, and design decisions.
- `PROJECT-DEVELOPMENT-PHASE-TRACKING.md` — 6-phase build roadmap with 100% completion across all phases.
- `README.md` — Public project overview with features, installation, usage, architecture, testing, and citation.

#### Documentation
- Vietnamese-language domain concept and bilingual translation table for all UI labels, verdicts, and report sections.
- Comprehensive decision trees for therapeutic goal selection and room treatment design.
- Acoustic formulas: Sabine RT60 calculation, quarter-wavelength bass trap design, room mode calculation.

### Quality Gates
- **U1**: ≥3 sources cited, ≥1 academic (Tier 1–3)
- **U2**: Mandatory disclosure before verdict
- **U3**: Evidence hierarchy per source (Tier 1–4)
- **U4**: Output language matches user preference
- **U5**: Output uses declared template
- **U6**: Every claim traceable to source
- **G1**: Goal-aligned frequency curation
- **G2**: Room acoustics designed (RT60, absorption, diffusion)
- **G3**: Outcome measurement + SPL safety limits
- **G4**: Music-therapy evidence cited in chain

### Error Handling
- 5 degradation levels (0–4) with explicit LIMITATION banners
- 8 error types with detection signals, recovery procedures, and retry limits
- Tiered fallback chain for data collection
- Automatic gate enforcement with 2-retry max and limitation fallthrough

---

## Types of Changes

- `Added` — New features
- `Changed` — Changes in existing functionality
- `Deprecated` — Soon-to-be-removed features
- `Removed` — Removed features
- `Fixed` — Bug fixes
- `Security` — Vulnerability fixes
