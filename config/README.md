# Configuration Management

This directory contains type-safe configuration management for the therapeutic-sound-space-design skill, handling environment variables, LLM parameters, and system-wide feature flags.

## Configuration Files

### `knowledge.yaml`

Knowledge pipeline configuration:
- ArXiv categories for academic crawling
- RSS feed URLs for news updates
- Authoritative source domains
- Keyword lists for relevance scoring
- Scoring weights and thresholds

### `monitoring.yaml`

Monitoring and observability configuration:
- Prometheus metrics configuration
- Health check intervals and thresholds
- Alert rules and conditions
- Logging levels and outputs
- Performance baselines

### `state.yaml`

State management configuration:
- Session TTL and cleanup intervals
- State persistence options
- Recovery parameters
- Token budget settings

### `error_handling.yaml`

Error handling and circuit breaker configuration:
- Circuit breaker thresholds
- Retry attempt limits
- Cooldown periods
- Degradation triggers
- Error classification rules

### `quality_gates.yaml`

Quality gate configuration:
- Gate definitions and criteria
- Auto-fix procedures
- Retry limits per gate
- Degradation level mappings
- Validation rules

### `features.yaml`

Feature flag configuration:
- Experimental features toggles
- Beta functionality flags
- A/B test configurations
- Gradual rollout settings

## Configuration Hierarchy

Configuration is loaded in the following order (later configs override earlier):

1. **Default values** (in code)
2. **Base config files** (in `config/`)
3. **Environment-specific configs** (`config/environments/`)
4. **Environment variables** (highest priority)

## Environment-Specific Configurations

### `config/environments/development.yaml`

Development environment overrides:
- Debug logging enabled
- Local state persistence
- Mock API endpoints
- Relaxed circuit breakers

### `config/environments/production.yaml`

Production environment overrides:
- Info logging only
- Persistent state storage
- Production API endpoints
- Strict circuit breakers
- Performance monitoring enabled

### `config/environments/testing.yaml`

Testing environment overrides:
- Test database
- Fixed session IDs
- Deterministic random seeds
- All gates enforced

## Configuration Loading

### Python API

```python
from tools.config_manager import ConfigManager

# Load configuration
config = ConfigManager.load()

# Access configuration values
api_key = config.get("knowledge.api_key")
timeout = config.get("monitoring.timeout", default=30)

# Get environment-specific config
env_config = ConfigManager.load_environment("production")
```

### Environment Variables

Environment variables override config files:

```bash
# Knowledge Pipeline
export TSD_KNOWLEDGE_API_KEY="your-key"
export TSD_KNOWLEDGE_UPDATE_ENABLED=true
export TSD_KNOWLEDGE_UPDATE_INTERVAL="weekly"

# State Management
export TSD_STATE_DIR="./state"
export TSD_STATE_TTL=86400

# Monitoring
export TSD_METRICS_ENABLED=true
export TSD_PROMETHEUS_PORT=9090
export TSD_HEALTH_CHECK_INTERVAL=60

# Error Handling
export TSD_CIRCUIT_BREAKER_THRESHOLD=5
export TSD_CIRCUIT_BREAKER_COOLDOWN=30
export TSD_MAX_RETRY_ATTEMPTS=2
```

## Configuration Validation

### Schema Validation

All config files are validated against JSON schemas:

```bash
python tools/config_manager.py validate --all
```

### Type Safety

Configuration values are type-checked:
- **Strings**: Validated against allowed values
- **Integers**: Range-checked
- **Booleans**: Strict true/false
- **Lists**: Item validation
- **Objects**: Schema validation

## Secrets Management

### Secrets File (`config/secrets.yaml`)

**Never commit secrets to version control.**

```yaml
# secrets.yaml (gitignored)
secrets:
  knowledge_api_key: "your-key-here"
  database_url: "postgresql://user:pass@host/db"
  encryption_key: "your-encryption-key"
```

### Environment-Based Secrets

```bash
# Load secrets from environment
export TSD_KNOWLEDGE_API_KEY=$(aws secretsmanager get-secret-value --secret-id tsd/api-key --query SecretString --output text)
```

### Secrets in Production

For production deployments:
- Use AWS Secrets Manager, HashiCorp Vault, or equivalent
- Inject secrets via environment variables
- Rotate credentials regularly
- Audit secret access

## Configuration Best Practices

### 1. Keep Configs Simple
- Use sensible defaults
- Minimize required configuration
- Document all options
- Provide examples

### 2. Validate Early
- Validate on load
- Fail fast on invalid config
- Provide clear error messages
- Include fix suggestions

### 3. Secure Secrets
- Never commit secrets
- Use environment variables
- Encrypt at rest
- Audit access

### 4. Version Control
- Track config schema changes
- Document breaking changes
- Provide migration guides
- Maintain backwards compatibility

### 5. Environment Parity
- Keep dev/stage/prod configs similar
- Use feature flags for differences
- Test with production-like configs
- Document environment-specific settings

## Configuration Schema

### Base Configuration Schema

```yaml
# Base configuration structure
version: "1.0.0"
environment: "development"  # development | staging | production

knowledge:
  api_key: null  # Load from environment
  update_enabled: true
  update_interval: "weekly"  # daily | weekly | monthly
  sources:
    arxiv_categories: []
    rss_feeds: []
    authoritative_domains: []
  keywords: []
  scoring:
    recency_weight: 0.4
    relevance_weight: 0.4
    citation_weight: 0.2

monitoring:
  metrics_enabled: true
  prometheus_port: 9090
  health_check_interval: 60
  log_level: "INFO"  # DEBUG | INFO | WARNING | ERROR | CRITICAL

state:
  directory: "./state"
  ttl: 86400  # seconds
  persistence: true
  token_budget: 100000

error_handling:
  circuit_breaker_threshold: 5
  circuit_breaker_cooldown: 30
  max_retry_attempts: 2
  degradation_enabled: true

quality_gates:
  universal_gates: true  # U1-U6
  domain_gates: true  # G1-G4
  auto_fix_enabled: true
  strict_mode: false

features:
  experimental_kg: false
  beta_ui: false
  advanced_analytics: false
```

## Configuration Testing

### Validate Current Configuration

```bash
python tools/config_manager.py validate
```

### Test Environment Configuration

```bash
python tools/config_manager.py test-env --environment production
```

### Export Configuration

```bash
# Export without secrets
python tools/config_manager.py export --output config-export.yaml

# Export with secrets (use with caution)
python tools/config_manager.py export --include-secrets --output config-full.yaml
```

## Configuration Migration

### Version Migration

When upgrading configurations:

1. **Backup current config**
2. **Review migration guide**
3. **Update config files**
4. **Validate new config**
5. **Test with new config**
6. **Deploy updated config**

### Migration Scripts

```bash
# Migrate from v0.x to v1.0
python scripts/migrate_config.py --from-version 0.9.0 --to-version 1.0.0
```

## Troubleshooting

### Common Issues

**Issue**: Configuration validation fails
- **Check**: Config file syntax
- **Fix**: Validate YAML syntax, check required fields

**Issue**: Environment variables not loading
- **Check**: Variable names match expected format
- **Fix**: Use `TSD_` prefix for all variables

**Issue**: Secrets not accessible
- **Check**: Secrets file exists and is gitignored
- **Fix**: Create secrets.yaml from template

## Configuration Reference

For complete configuration options, see:
- [API Documentation](../docs/API_DOCUMENTATION.md) - Configuration API
- [Deployment Guide](../docs/DEPLOYMENT_GUIDE.md) - Production configuration

---

**Version**: 1.0.0 | **Last Updated**: 2026-07-27
