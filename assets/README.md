# Assets Directory

This directory contains static resources, system diagrams, schemas, and visual assets used throughout the therapeutic-sound-space-design skill.

## Structure

```
assets/
├── static/              # Static resources (fonts, icons, images)
├── diagrams/            # System architecture and flow diagrams
├── schemas/            # Visual schema representations
└── templates/           # Output template files
```

## Static Resources

### `/static/icons/`

Icon resources for:
- Quality gate status (pass/fail/warning)
- Therapeutic goal categories
- Evidence tier indicators
- Language flags (EN/VI)
- Error type badges

### `/static/fonts/`

Font resources for:
- Report generation
- Diagram rendering
- UI elements (if applicable)

**Note**: Includes licensing information for all fonts.

### `/static/images/`

Image assets for:
- Example room layouts
- Acoustic treatment diagrams
- Speaker configuration examples
- Equipment reference photos

## Diagrams

### `/diagrams/architecture/`

#### `overall_architecture.svg`

High-level system architecture showing:
- Main harness orchestration
- Sub-skill interactions
- Data flow between components
- Quality gate enforcement points
- State management integration

#### `harness_flow.svg`

Detailed 6-step harness flow diagram:
1. Requirements Gathering
2. Evidence Collection
3. Core Analysis
4. Knowledge Query
5. Advisory Synthesis
6. Quality Gate Enforcement

#### `error_handling_flow.svg`

Error recovery and graceful degradation flow:
- Error detection
- Circuit breaker triggers
- Recovery procedures
- Degradation level assignment
- Limitation banner generation

#### `knowledge_pipeline.svg`

Knowledge base update pipeline:
- Source crawling
- Deduplication
- Scoring
- Formatting
- Integration

### `/diagrams/data_flow/`

#### `session_state_lifecycle.svg`

Session state object lifecycle:
- Initialization
- Updates through pipeline
- Persistence
- Recovery
- Cleanup

#### `evidence_flow.svg`

Evidence collection and processing:
- Source fetching
- Tier assignment
- Quality validation
- Citation formatting
- Integration into output

#### `quality_gate_flow.svg`

Quality gate enforcement flow:
- Gate evaluation
- Auto-fix attempts
- Retry logic
- Degradation triggers
- Final verification

## Schemas

### `/schemas/visual/`

#### `session_state_structure.drawio`

Visual representation of session state object structure.

#### `evidence_bundle_structure.drawio`

Visual representation of evidence bundle with tier labels.

#### `output_template_structure.drawio`

Visual representation of complete output template structure.

## Templates

### `/templates/output/`

#### `report_template.md`

Master template for analysis reports with all 14 sections.

#### `executive_summary_template.md`

Template for executive summary section.

#### `limitation_banner_template.md`

Template for limitation banners by degradation level.

### `/templates/prompts/`

#### `sub_skill_prompts.md`

Base prompts for all sub-skills.

#### `quality_gate_prompts.md`

Prompts used during quality gate enforcement.

#### `error_recovery_prompts.md`

Prompts used during error recovery procedures.

## Diagram Conventions

All diagrams follow these conventions:

### Color Scheme
- **Blue**: User-facing components
- **Green**: Successful flows
- **Red**: Error flows
- **Yellow**: Warning/Retry states
- **Gray**: Infrastructure components

### Shapes
- **Rectangle**: Process/Component
- **Diamond**: Decision point
- **Cylinder**: Data storage
- **Document**: Output/Report
- **Cloud**: External service

### Connectors
- **Solid line**: Direct flow
- **Dashed line**: Conditional flow
- **Dotted line**: Data dependency
- **Arrow**: Directional flow

## File Formats

### SVG (Scalable Vector Graphics)
- Architecture diagrams
- Flow charts
- System layouts

**Benefits**: Scalable, editable, lightweight

### DrawIO
- Structure diagrams
- Schema representations
- Complex layouts

**Benefits**: Editable in DrawIO, exportable to multiple formats

### PNG
- Examples
- Reference photos
- Equipment images

**Benefits**: Universal compatibility, high quality

## Usage in Documentation

Diagrams are referenced in documentation using relative paths:

```markdown
## System Architecture

![Overall Architecture](assets/diagrams/architecture/overall_architecture.svg)

The main harness orchestrates six sub-skills...
```

## Diagram Maintenance

When updating diagrams:

1. **Update source file** (SVG or DrawIO)
2. **Export to alternative formats** if needed
3. **Update documentation references**
4. **Test rendering** in different contexts
5. **Version control** with descriptive commit messages

## Asset Optimization

### SVG Optimization
```bash
svgo assets/diagrams/**/*.svg --output assets/diagrams/optimized/
```

### Image Optimization
```bash
# PNG optimization
pngquant --quality=80-95 assets/static/images/*.png

# JPEG optimization
jpegoptim --max-quality=85 --strip-all assets/static/images/*.jpg
```

## Asset Loading in Skills

Assets can be referenced in skill files:

```markdown
## Visual Reference

For room layout examples, see:
[Room Layout Diagram](assets/diagrams/examples/room_layout.svg)

For acoustic treatment patterns, see:
[Absorption Patterns](assets/static/images/absorption_patterns.png)
```

## Adding New Assets

When adding new assets:

1. **Choose appropriate subdirectory**
2. **Use descriptive filename**
3. **Optimize file size**
4. **Include alt text descriptions**
5. **Update this README**
6. **Link from relevant documentation**

## Asset Metadata

Maintain an `assets/metadata.json` file:

```json
{
  "version": "1.0.0",
  "last_updated": "2026-07-27",
  "assets": [
    {
      "path": "diagrams/architecture/overall_architecture.svg",
      "type": "diagram",
      "description": "High-level system architecture",
      "formats": ["svg", "png"],
      "last_modified": "2026-07-27"
    }
  ]
}
```

## Asset Versioning

- **Major version**: Breaking changes to asset structure
- **Minor version**: New assets added
- **Patch version**: Asset updates or improvements

Update `assets/VERSION` file on each release:

```
1.0.0
```

---

**Version**: 1.0.0 | **Last Updated**: 2026-07-27
