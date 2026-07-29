# therapeutic-sound-space-design

**Sound Therapy Space Design (Curated Playlists & Frequencies)**

[![Claude Skill](https://img.shields.io/badge/Claude-Skill-blue)](https://claude.ai/claude-code)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Production Ready](https://img.shields.io/badge/Production-Ready-brightgreen.svg)](https://github.com/contributors/therapeutic-sound-space-design)
[![Version](https://img.shields.io/badge/Version-1.0.1--enhanced-blue.svg)](https://github.com/contributors/therapeutic-sound-space-design)
[![Open Source](https://img.shields.io/badge/Open%20Source-Yes-blue.svg)](https://github.com/contributors/therapeutic-sound-space-design)

A **production-grade** Claude Code harness for **Therapeutic Sound-Space Design & Applied Psychoacoustics** — gathers real-time
authoritative data, applies recognized domain methods, integrates academic
research, and delivers evidence-backed, risk-disclosed outputs with enterprise-grade
reliability and observability.

## 🌟 Production-Grade Features

### Core Functionality
- **Real-time data aggregation** from authoritative Therapeutic Sound-Space Design & Applied Psychoacoustics sources
- **Systematic domain analysis methods** with evidence-backed protocols
- **Academic research integration** with auto-updating knowledge base
- **Risk/limitation-disclosed outputs** with scenario coverage
- **Self-improving knowledge pipeline** (weekly crawl)

### Production Enhancements ✨
- **State Management** — Persistent session state with recovery and context budget management
- **Error Handling** — Circuit breakers, retry mechanisms, and structured error classification
- **Monitoring** — Prometheus metrics, health checks, and performance monitoring
- **Configuration Management** — Environment variable support, validation, and secrets management
- **Testing Infrastructure** — Integration tests, performance tests, and load testing
- **Comprehensive Documentation** — API reference, deployment guides, and monitoring runbooks

## 📦 Installation

### From Source
```bash
# Clone repository
git clone https://github.com/contributors/therapeutic-sound-space-design.git
cd therapeutic-sound-space-design

# Install dependencies
pip install -r requirements.txt

# Install in development mode
pip install -e .
```

### Using Docker
```bash
# Build image
docker build -t therapeutic-sound-space-design:latest .

# Run container
docker run -p 8080:8080 -p 9090:9090 therapeutic-sound-space-design:latest
```

## 🚀 Usage

### Claude Code Skill
```bash
/therapeutic-sound-space-design Design a relaxation space for stress reduction
```

### CLI Tools
```bash
# State management
python tools/state_manager.py summary

# Error handling
python tools/error_handler.py circuit-breakers

# Monitoring
python tools/monitoring.py health --export health.json
python tools/monitoring.py metrics --format prometheus

# Configuration
python tools/config_manager.py validate
python tools/config_manager.py export --include-secrets

# Testing
python tools/integration_tests.py
python tools/performance_tests.py --quick
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Main Harness                             │
│  6-step pipeline: requirements → evidence → analysis →     │
│  knowledge → synthesis → quality gates                      │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│              Production-Grade Infrastructure                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │ State        │  │ Error        │  │ Monitoring    │    │
│  │ Management   │  │ Handling     │  │ Framework     │    │
│  └──────────────┘  └──────────────┘  └──────────────┘    │
│  ┌──────────────┐  ┌──────────────┐                      │
│  │ Config       │  │ Testing      │                      │
│  │ Management   │  │ Infrastructure│                     │
│  └──────────────┘  └──────────────┘                      │
└─────────────────────────────────────────────────────────────┘
```

## 🔍 Quality Gates

### Universal Gates (U1–U6)
- **U1**: ≥3 sources cited, ≥1 academic/authoritative
- **U2**: Mandatory disclosure before recommendation
- **U3**: Evidence hierarchy per source (Tier 1–4)
- **U4**: Output language matches user preference
- **U5**: Complete output template (all sections present)
- **U6**: All claims traceable to sources or flagged as judgment

### Domain Gates (G1–G4)
- **G1**: Goal-aligned frequency protocol selection
- **G2**: Room acoustics designed with RT60 and absorption strategy
- **G3**: Outcome measurement protocol with safety limits
- **G4**: Music-therapy/psychoacoustics academic evidence cited

## 📊 Data Sources

### Authoritative Sources
- Music therapy references (AMTA, WFMT)
- Cochrane music-therapy reviews
- ISO/psychoacoustics standards
- Acoustic treatment references
- Relaxation-platform trend data
- Solfeggio/binaural references

### Academic Sources
- Journal of Music Therapy — Oxford
- Nordic Journal of Music Therapy — Taylor & Francis
- Music & Science — SAGE
- Frontiers in Psychology
- Applied Acoustics — Elsevier

## 🧪 Testing

### Unit Tests
```bash
python tools/test_knowledge_updater.py
```

### Integration Tests
```bash
python tools/integration_tests.py --output test_results.json
```

### Performance Tests
```bash
python tools/performance_tests.py --quick
```

### Scenario Tests
```bash
python tools/run_test_scenarios.py --all
```

## 📈 Monitoring

### Health Checks
```bash
# Overall health
python tools/monitoring.py health

# Specific check
python tools/monitoring.py health --check disk_space

# Export results
python tools/monitoring.py health --export health.json
```

### Metrics
```bash
# JSON format
python tools/monitoring.py metrics --format json

# Prometheus format
python tools/monitoring.py metrics --format prometheus

# Export to file
python tools/monitoring.py metrics --export metrics.prom
```

## 📚 Documentation

- **[API Documentation](docs/API_DOCUMENTATION.md)** — Complete API reference
- **[Deployment Guide](docs/DEPLOYMENT_GUIDE.md)** — Production deployment procedures
- **[Monitoring Runbook](docs/MONITORING_RUNBOOK.md)** — Operational procedures
- **[Contributing Guide](CONTRIBUTING.md)** — Development guidelines
- **[Architecture](PROJECT-detail.md)** — Full technical specification

## 🔄 Knowledge Base

`SECOND-KNOWLEDGE-BRAIN.md` is auto-updated weekly via `tools/knowledge_updater.py`.

**Manual update:**
```bash
python tools/knowledge_updater.py --dry-run  # Preview
python tools/knowledge_updater.py            # Update
```

## 🗺️ Roadmap

### Completed ✅
- [x] **Phase 0**: Research & Skill Architecture
- [x] **Phase 1**: Core Sub-Skills (5 domain experts)
- [x] **Phase 2**: Main Harness + Quality Gates
- [x] **Phase 3**: SECOND-KNOWLEDGE-BRAIN Pipeline
- [x] **Phase 4**: Testing & Validation
- [x] **Phase 5**: Integration & Polish — **PRODUCTION READY v1.0.0**
- [x] **Phase 6**: Production-Grade Architecture Enhancements — **PRODUCTION READY v1.0.1 ENHANCED**

### Production Enhancements ✅
- [x] **Phase 5 Enhancements**:
  - State Management System
  - Structured Error Handling
  - Monitoring & Observability Framework
  - Configuration Management System
  - Integration & Performance Testing
  - Comprehensive Documentation
- [x] **Phase 6 Enhancements**:
  - Root SKILL.md with skill registry
  - Modular directory structure (scripts/, references/, assets/, config/)
  - Hooks system (lifecycle, state sync, events, validation)
  - Tool definitions with JSON schemas
  - Agent architecture patterns documentation
  - Placeholder verification (100% clean codebase)
  - Type-safe configuration management

## 💡 Why This Skill

Therapeutic Sound-Space Design & Applied Psychoacoustics practitioners face:
- Fragmented data across multiple sources
- Inconsistent methodology and protocols
- Tools that don't self-improve or adapt
- Lack of production-grade reliability
- Limited monitoring and observability

**This skill provides:**
- Unified authoritative real-time data aggregation
- Recognized domain methods with evidence protocols
- Continuously-updated academic knowledge base
- Production-grade state management and error handling
- Comprehensive monitoring and observability
- Open-source, enterprise-ready deployment

## 🏢 Production Deployment

See [DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md) for:
- System requirements and prerequisites
- Installation methods (direct, Docker, systemd)
- Configuration management
- Monitoring setup
- Maintenance procedures
- Troubleshooting guides

## 🤝 Contributing

Contributions welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📄 License

MIT — see [LICENSE](LICENSE).

## 📖 Citation

```bibtex
@software{therapeutic-sound-space-design,
  title = {therapeutic-sound-space-design: Sound Therapy Space Design (Curated Playlists & Frequencies)},
  author = {therapeutic-sound-space-design contributors},
  year = {2026},
  version = {1.0.0},
  url = {https://github.com/contributors/therapeutic-sound-space-design}
}
```

---

**Status**: ✅ Production Ready | 📖 Open Source | 🔧 Enterprise-Grade

**Version**: 1.0.1 Enhanced | **Last Updated**: 2026-07-27
