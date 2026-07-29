# References Directory

This directory contains domain knowledge, prompt templates, and grounding context used for RAG (Retrieval-Augmented Generation) and agent grounding.

## Structure

```
references/
├── domain/               # Domain-specific knowledge
├── templates/            # Prompt templates
├── schemas/              # JSON schemas for validation
└── guidelines/           # Best practice guidelines
```

## Domain Knowledge

### `/domain/therapeutic_goals.md`

Comprehensive mapping of therapeutic goals to:
- EEG band frequencies
- Music therapy protocols
- Outcome measures
- Evidence levels

### `/domain/acoustic_materials.md`

Reference data for acoustic treatment:
- Absorption coefficients by material
- Frequency response curves
- Installation guidelines
- Cost considerations

### `/domain/frequency_protocols.md`

Evidence-based frequency protocols:
- Binaural beat protocols
- Solfeggio frequency applications
- Isochronic tone parameters
- Session duration guidelines

### `/domain/music_therapy_standards.md`

Professional standards and guidelines:
- AMTA standards of practice
- WFMT ethical guidelines
- Clinical competencies
- Assessment protocols

### `/domain/outcome_measures.md`

Clinical outcome instruments:
- PSS (Perceived Stress Scale)
- BDI (Beck Depression Inventory)
- STAI (State-Trait Anxiety Inventory)
- PSQI (Pittsburgh Sleep Quality Index)
- VAS (Visual Analog Scale) for pain
- WHOQOL-BREF for quality of life
- BFI (Brunel Mood Scale)
- PAS (Positive and Negative Affect Schedule)

## Prompt Templates

### `/templates/system_prompts.md`

Base system prompts for sub-skills:

#### Main Harness Prompt
```markdown
You are a Senior Therapeutic Sound-Space Design & Applied Psychoacoustics Specialist
orchestrating a 6-step analytical pipeline. You combine rigorous domain expertise with
software-grade execution discipline: stateful context tracking, structured error
recovery, automatic gate enforcement, and bilingual output delivery.
```

#### Requirements Gathering Prompt
```markdown
You are an intake specialist for a Therapeutic Sound-Space Design & Applied
Psychoacoustics engagement. Your role is to clarify the object of analysis,
constraints, timeframe, available inputs, target audience, and language before
any data fetching occurs.
```

#### Evidence Collection Prompt
```markdown
You are a Therapeutic Sound-Space Design & Applied Psychoacoustics data librarian.
Your role is to fetch authoritative real-time and reference data for the object:
current status/parameters, authoritative documents/standards, and recent developments
from domain and academic sources.
```

### `/templates/output_templates.md`

Standardized output templates for all report sections.

### `/templates/error_messages.md`

Standardized error messages by error type and degradation level.

### `/templates/disclosure_templates.md`

Disclosure templates for risk and limitation notices.

## Schemas

### `/schemas/session_state.json`

JSON schema for session state object.

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "properties": {
    "session": {
      "type": "object",
      "properties": {
        "id": {"type": "string", "pattern": "^tsd-[0-9]{13}-[0-9]{4}$"},
        "lang": {"type": "string", "enum": ["vi", "en"]},
        "degradation_level": {"type": "integer", "minimum": 0, "maximum": 4},
        "steps_completed": {"type": "array", "items": {"type": "string"}},
        "errors_encountered": {"type": "array", "items": {"type": "object"}},
        "retry_counts": {"type": "object"},
        "gate_results": {"type": "object"},
        "start_time": {"type": "string", "format": "date-time"}
      },
      "required": ["id", "lang", "start_time"]
    }
  }
}
```

### `/schemas/requirements.json`

JSON schema for requirements object.

### `/schemas/evidence_bundle.json`

JSON schema for evidence bundle.

### `/schemas/core_design.json`

JSON schema for core design output.

### `/schemas/advisory.json`

JSON schema for advisory output.

## Guidelines

### `/guidelines/evidence_hierarchy.md`

4-tier evidence hierarchy system:
- **Tier 1**: Peer-reviewed academic journals
- **Tier 2**: Professional standards & guidelines
- **Tier 3**: Authoritative organizations
- **Tier 4**: General references & news

### `/guidelines/quality_gates.md`

Detailed quality gate specifications with:
- Gate criteria
- Auto-fix procedures
- Exit conditions
- Error handling

### `/guidelines/safety_protocols.md`

Safety guidelines covering:
- Contraindications
- Risk assessment
- Session limits
- Professional referral criteria

### `/guidelines/bilingual_support.md`

Bilingual implementation guidelines:
- Language detection rules
- Translation coverage
- Terminology standards
- Cultural considerations

## Usage in Skills

References are loaded into context as needed:

```markdown
## When to Read References

- **domain/**: Load when designing protocols or playlists
- **templates/**: Load when generating structured outputs
- **schemas/**: Load when validating data structures
- **guidelines/**: Load when enforcing quality or safety
```

## Adding New References

1. **Place in appropriate subdirectory**
2. **Use descriptive filename**
3. **Include metadata header**
4. **Document in this README**
5. **Link from relevant skill files**

## Metadata Headers

All reference files should include:

```markdown
---
title: "Reference Title"
category: "domain|template|schema|guideline"
tags: ["tag1", "tag2"]
last_updated: "2026-07-27"
version: "1.0.0"
---
```

## Validation

All schemas should validate with:

```bash
python -m jsonschema references/schemas/*.json --validator Draft7
```

---

**Version**: 1.0.0 | **Last Updated**: 2026-07-27
