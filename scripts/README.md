# Scripts Directory

This directory contains automation scripts for development, deployment, and maintenance of the therapeutic-sound-space-design skill.

## Available Scripts

### Development Scripts

#### `setup_dev_env.sh`
Sets up a complete development environment with all dependencies.

```bash
bash scripts/setup_dev_env.sh
```

Features:
- Creates Python virtual environment
- Installs all dependencies from requirements.txt
- Sets up pre-commit hooks
- Initializes configuration files
- Creates required directories

#### `run_lint.sh`
Runs code quality checks across the codebase.

```bash
bash scripts/run_lint.sh
```

Checks:
- Python code style (PEP 8)
- Type checking with mypy
- Import sorting
- Unused imports

#### `run_tests.sh`
Executes the complete test suite.

```bash
bash scripts/run_tests.sh [--unit|--integration|--performance|--all]
```

Options:
- `--unit`: Run unit tests only
- `--integration`: Run integration tests only
- `--performance`: Run performance tests only
- `--all`: Run all tests (default)

### Deployment Scripts

#### `build_docker.sh`
Builds a production Docker image.

```bash
bash scripts/build_docker.sh [--tag latest]
```

#### `deploy_k8s.sh`
Deploys to a Kubernetes cluster.

```bash
bash scripts/deploy_k8s.sh [--namespace production|--environment staging]
```

#### `run_health_check.sh`
Runs health checks against a deployed instance.

```bash
bash scripts/run_health_check.sh [--url http://localhost:8080]
```

### Data Management Scripts

#### `seed_knowledge_base.sh`
Seeds the knowledge base with initial reference data.

```bash
bash scripts/seed_knowledge_base.sh [--source data/initial_knowledge.json]
```

#### `backup_state.sh`
Backs up session state data.

```bash
bash scripts/backup_state.sh [--destination backups/]
```

#### `cleanup_old_sessions.sh`
Removes session state older than specified days.

```bash
bash scripts/cleanup_old_sessions.sh [--days 7]
```

### Maintenance Scripts

#### `update_dependencies.sh`
Updates Python dependencies to latest compatible versions.

```bash
bash scripts/update_dependencies.sh [--major|--minor|--patch]
```

#### `run_security_scan.sh`
Scans for security vulnerabilities in dependencies.

```bash
bash scripts/run_security_scan.sh
```

#### `generate_docs.sh`
Generates API documentation from code.

```bash
bash scripts/generate_docs.sh [--output docs/api/]
```

## Script Conventions

All scripts follow these conventions:
1. **Shebang**: Explicit bash shebang (`#!/bin/bash`)
2. **Set options**: `set -euo pipefail` for error handling
3. **Help message**: `--help` flag with usage examples
4. **Error handling**: Exit codes and error messages
5. **Logging**: Output to stdout/stderr with prefixes
6. **Idempotency**: Safe to run multiple times

## Adding New Scripts

When adding new scripts:

1. **Choose descriptive name**: `verb_noun.sh` format
2. **Add help message**: Include usage examples
3. **Handle errors**: Use proper exit codes
4. **Document here**: Add to this README
5. **Make executable**: `chmod +x scripts/your_script.sh`

## Dependencies

Scripts depend on:
- Bash 4.0+
- Python 3.11+
- Docker (for deployment scripts)
- kubectl (for Kubernetes scripts)

## Exit Codes

- `0`: Success
- `1`: General error
- `2`: Configuration error
- `3`: Dependency error
- `4`: Network error
- `5`: Permission error
