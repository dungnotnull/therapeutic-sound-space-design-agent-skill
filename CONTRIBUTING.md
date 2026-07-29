# Contributing to therapeutic-sound-space-design

Thank you for your interest in contributing! This document outlines the process for contributing to this Claude Code skill and its supporting Python tools.

## Code of Conduct

This project adheres to a standard open-source code of conduct. Be respectful, constructive, and collaborative.

## How to Contribute

### Bug Reports & Feature Requests

Open an issue on the repository with:
- A clear title and description
- Steps to reproduce (for bugs)
- Expected vs. actual behavior
- Environment details (OS, Python version, Claude Code version)
- Relevant logs or error messages

### Pull Request Process

1. **Fork** the repository and create a feature branch from `main`.
2. **Implement** your changes following the code standards below.
3. **Test** thoroughly — run all validators:
   ```bash
   python tools/validate_project.py
   python tools/run_test_scenarios.py
   python tools/test_knowledge_updater.py
   ```
4. **Document** any new features, configuration options, or behavioral changes.
5. **Update `CHANGELOG.md`** under an `[Unreleased]` section.
6. **Submit a PR** with a clear description of the changes and why they're needed.

### Development Setup

```bash
git clone <repo-url>
cd 224-therapeutic-sound-space-design
pip install -r requirements.txt
pip install pyyaml  # for config.yaml support
```

### Code Standards

#### Python
- Python 3.11+ required
- Type hints on all public functions
- 4-space indentation, max 100 chars per line
- Docstrings for public functions (Google style)
- Use `pathlib.Path` for file operations
- Use `logging` module (no `print` for informational output)
- Handle exceptions explicitly; never bare `except:`

#### Skill Markdown (.md files)
- All skill files must have YAML frontmatter with `name` and `description`
- Required sections: `## Role & Persona`, `## Workflow`, `## Tools`, `## Output Format`, `## Quality Gates`
- Domain knowledge should be concrete and evidence-backed (cite sources)
- Decision trees should be clear and actionable
- Output formats should specify exact structure

### Skill Authoring Guide

When creating or modifying sub-skills:

1. **Role clarity**: Define a specific persona with clear domain expertise boundaries.
2. **Input/Output contracts**: Specify exactly what data enters and exits the skill.
3. **Domain specificity**: Include real reference data, formulas, taxonomies, and thresholds relevant to Therapeutic Sound-Space Design.
4. **Quality gates**: Define at least 3 specific checks the skill's output must pass.
5. **Error handling**: Specify what happens when inputs are missing or invalid.
6. **Evidence discipline**: Every claim should be traceable — include citation templates.

### Project Structure

```
224-therapeutic-sound-space-design/
├── skills/                  # Claude Code skill definitions (.md)
│   ├── main.md              # Harness orchestrator
│   ├── sub-gather-requirements.md
│   ├── sub-evidence-collector.md
│   ├── sub-core-analysis.md
│   ├── sub-knowledge-updater.md
│   └── sub-advisor.md
├── tools/                   # Python tools
│   ├── knowledge_updater.py # Crawl pipeline
│   ├── test_knowledge_updater.py
│   ├── run_test_scenarios.py
│   └── validate_project.py
├── tests/                   # Test scenarios & results
│   ├── test-scenarios.md
│   └── TEST_RESULTS.md
├── config.yaml              # External configuration
├── pyproject.toml           # Python packaging
├── SECOND-KNOWLEDGE-BRAIN.md # Living knowledge base
└── *.md                     # Documentation
```

### Testing

All changes must pass the full validation suite:

```bash
# 8-File Contract + structural integrity (60+ checks)
python tools/validate_project.py

# Full structural + content validation (50+ checks)
python tools/run_test_scenarios.py

# Knowledge updater unit tests
python tools/test_knowledge_updater.py
```

### Knowledge Base Contributions

To add a research paper to the knowledge base:
1. Add the entry to Section 2 of `SECOND-KNOWLEDGE-BRAIN.md` using the table format.
2. Include: Title, Authors, Year, Venue, DOI/URL, Tier (1–4), and Key Finding.
3. Ensure the DOI resolves to the actual paper.
4. For Tier 1–2 papers, include a brief explanation of why the tier applies.

### Release Process

1. All tests pass on `main`.
2. `CHANGELOG.md` is updated with the new version.
3. `pyproject.toml` version is bumped.
4. Tag the release: `git tag vX.Y.Z`
5. Push the tag and create a GitHub release.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
