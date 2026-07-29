# API Documentation

 therapeutic-sound-space-design API reference for all components and modules.

## Table of Contents

- [State Manager](#state-manager)
- [Error Handler](#error-handler)
- [Monitoring](#monitoring)
- [Config Manager](#config-manager)
- [CLI Tools](#cli-tools)

---

## State Manager

### Overview

The `StateManager` provides production-grade state management with persistence, recovery, and context budget management.

### Classes

#### `SessionState`

```python
@dataclass
class SessionState:
    """Production-grade session state object."""
    session_id: str
    start_time: str
    lang: str = "en"
    degradation_level: int = 0
    last_updated: str
    steps_completed: List[str]
    errors_encountered: List[Dict[str, Any]]
    retry_counts: Dict[str, int]
    gate_results: Dict[str, Dict[str, Any]]
    token_budget: Dict[str, int]
    requirements: Dict[str, Any]
    evidence_bundle: Dict[str, Any]
    core_design: Dict[str, Any]
    knowledge_evidence: Dict[str, Any]
    advisory: Dict[str, Any]
```

**Fields:**
- `session_id`: Unique session identifier
- `start_time`: ISO 8601 timestamp of session creation
- `lang`: Language code (`en` or `vi`)
- `degradation_level`: Current degradation level (0-4)
- `token_budget`: Token usage tracking

#### `StateManager`

```python
class StateManager:
    """Production-grade state management with persistence and recovery."""
```

**Methods:**

##### `create_session(lang: str = "en", session_id: Optional[str] = None) -> SessionState`

Create a new session state.

**Parameters:**
- `lang`: Language code (default: `"en"`)
- `session_id`: Optional custom session ID

**Returns:** New `SessionState` instance

**Example:**
```python
from tools.state_manager import StateManager

manager = StateManager()
state = manager.create_session(lang="vi")
print(f"Created session: {state.session_id}")
```

##### `get_state() -> Optional[SessionState]`

Get current session state.

**Returns:** Current `SessionState` or `None`

##### `update_state(updates: Dict[str, Any]) -> None`

Update current state with new values.

**Parameters:**
- `updates`: Dictionary of fields to update

**Example:**
```python
manager.update_state({
    "requirements": {"goal": "relaxation"},
    "degradation_level": 1
})
```

##### `record_step(step_name: str, status: str = "completed") -> None`

Record a step execution.

**Parameters:**
- `step_name`: Name of the step
- `status`: Status (`completed`/`failed`/`skipped`)

##### `track_token_usage(tokens_used: int) -> bool`

Track token usage against budget.

**Parameters:**
- `tokens_used`: Number of tokens used in operation

**Returns:** `True` if within budget, `False` if exceeded

##### `persist_state(session_id: Optional[str] = None) -> Path`

Persist current state to disk.

**Returns:** Path to persisted state file

##### `load_state(session_id: str) -> Optional[SessionState]`

Load state from disk.

**Parameters:**
- `session_id`: Session ID to load

**Returns:** Loaded `SessionState` or `None` if not found

---

## Error Handler

### Overview

The `ErrorHandler` provides structured exception handling with circuit breakers and retry mechanisms.

### Classes

#### `TherapeuticSoundError`

Base exception class for all custom errors.

**Parameters:**
- `message`: Error message
- `category`: `ErrorCategory` enum
- `severity`: `ErrorSeverity` enum
- `context`: Optional context dictionary
- `recoverable`: Whether error is recoverable

**Example:**
```python
from tools.error_handler import TherapeuticSoundError, ErrorCategory, ErrorSeverity

error = TherapeuticSoundError(
    message="API request failed",
    category=ErrorCategory.API,
    severity=ErrorSeverity.HIGH,
    recoverable=True
)
```

#### `CircuitBreaker`

Circuit breaker for external service calls.

**Methods:**

##### `can_execute() -> bool`

Check if execution is allowed through the circuit breaker.

**Returns:** `True` if execution allowed, `False` if circuit is open

##### `record_success() -> None`

Record a successful service call.

##### `record_failure() -> None`

Record a failed service call.

##### `get_state() -> Dict[str, Any]`

Get current circuit breaker state.

**Returns:** Dictionary with state information

**Example:**
```python
from tools.error_handler import CircuitBreaker

breaker = CircuitBreaker(
    failure_threshold=5,
    recovery_timeout=60,
    name="external_api"
)

if breaker.can_execute():
    try:
        result = call_external_service()
        breaker.record_success()
    except Exception:
        breaker.record_failure()
```

### Decorators

#### `@with_retry(config: RetryConfig)`

Decorator for automatic retry logic with exponential backoff.

**Parameters:**
- `config`: `RetryConfig` instance

**Example:**
```python
from tools.error_handler import with_retry, RetryConfig, ExponentialBackoff

@with_retry(RetryConfig(
    max_attempts=3,
    retry_strategy=ExponentialBackoff(base_delay=1.0)
))
def fetch_data():
    # Function will retry up to 3 times with exponential backoff
    return api_call()
```

---

## Monitoring

### Overview

The monitoring system provides metrics collection, health checks, and performance monitoring.

### Classes

#### `MetricsRegistry`

Thread-safe metrics registry for collecting application metrics.

**Methods:**

##### `increment_counter(name: str, value: float = 1.0, labels: Optional[Dict[str, str]] = None) -> None`

Increment a counter metric.

**Parameters:**
- `name`: Metric name
- `value`: Value to increment by (default: 1.0)
- `labels`: Optional label dimensions

##### `set_gauge(name: str, value: float, labels: Optional[Dict[str, str]] = None) -> None`

Set a gauge metric value.

##### `observe_histogram(name: str, value: float, labels: Optional[Dict[str, str]] = None) -> None`

Observe a value for a histogram metric.

##### `export_prometheus() -> str`

Export metrics in Prometheus text format.

**Returns:** Prometheus-formatted metrics string

**Example:**
```python
from tools.monitoring import MetricsRegistry

metrics = MetricsRegistry()

# Counter for request counting
metrics.increment_counter("requests_total", labels={"endpoint": "/api/analyze"})

# Gauge for current values
metrics.set_gauge("active_sessions", 42)

# Histogram for distributions
metrics.observe_histogram("request_duration_ms", 125.5)

# Export for Prometheus
prometheus_text = metrics.export_prometheus()
```

#### `HealthChecker`

Health check system for monitoring system health.

**Methods:**

##### `run_check(check_name: str) -> HealthCheckResult`

Run a specific health check.

**Available checks:**
- `disk_space`: Disk space availability
- `memory_usage`: Memory usage
- `knowledge_base`: Knowledge base health
- `external_services`: External service connectivity
- `active_sessions`: Active sessions count

**Returns:** `HealthCheckResult` object

##### `run_all_checks() -> Dict[str, HealthCheckResult]`

Run all health checks.

##### `get_overall_health() -> HealthStatus`

Get overall system health status.

**Returns:** `HealthStatus` enum (`HEALTHY`/`DEGRADED`/`UNHEALTHY`/`UNKNOWN`)

**Example:**
```python
from tools.monitoring import HealthChecker, HealthStatus

checker = HealthChecker()

# Run specific check
result = checker.run_check("disk_space")
print(f"Disk space: {result.status.value} - {result.message}")

# Get overall health
overall = checker.get_overall_health()
if overall != HealthStatus.HEALTHY:
    print("System health degraded!")
```

#### `PerformanceMonitor`

Performance monitoring for function execution.

**Decorators:**

##### `@track_duration(metric_name: str = "function_duration_ms")`

Track function execution duration.

##### `@track_errors(metric_name: str = "function_errors_total")`

Track function errors.

##### `@track_requests(metric_name: str = "requests_total")`

Track function requests.

**Example:**
```python
from tools.monitoring import PerformanceMonitor

monitor = PerformanceMonitor()

@monitor.track_duration()
@monitor.track_errors()
def process_analysis():
    # Performance will be automatically tracked
    return complex_calculation()
```

---

## Config Manager

### Overview

The `ConfigManager` provides hierarchical configuration loading with environment variable support and validation.

### Classes

#### `AppConfig`

Main application configuration dataclass.

**Sub-configurations:**
- `database`: `DatabaseConfig`
- `api`: `APIConfig`
- `logging`: `LoggingConfig`
- `security`: `SecurityConfig`
- `knowledge`: `KnowledgeConfig`
- `pipeline`: `PipelineConfig`
- `monitoring`: `MonitoringConfig`

#### `ConfigManager`

Configuration manager with environment variable support.

**Methods:**

##### `load_config(reload: bool = False) -> AppConfig`

Load application configuration.

**Parameters:**
- `reload`: Force reload even if already loaded

**Returns:** `AppConfig` instance

##### `get_config() -> AppConfig`

Get current configuration (loads if necessary).

##### `export_config(include_secrets: bool = False) -> Dict[str, Any]`

Export current configuration as dictionary.

**Parameters:**
- `include_secrets`: Include sensitive fields

**Returns:** Configuration dictionary

**Example:**
```python
from tools.config_manager import ConfigManager, Environment

manager = ConfigManager(environment=Environment.PRODUCTION)
config = manager.load_config()

# Access configuration
db_config = config.database
api_timeout = config.api.timeout

# Export without secrets
safe_config = manager.export_config(include_secrets=False)
```

### Configuration Loading Priority

Configuration is loaded in the following priority order (highest first):

1. Environment variables
2. Environment-specific config file (`config.{environment}.yaml`)
3. Base config file (`config.yaml`)
4. Default values in dataclasses

### Environment Variable Mapping

| Environment Variable | Config Path |
|---------------------|--------------|
| `DB_HOST` | `database.host` |
| `DB_PORT` | `database.port` |
| `DB_NAME` | `database.database` |
| `DB_USER` | `database.username` |
| `DB_PASSWORD` | `database.password` |
| `API_TIMEOUT` | `api.timeout` |
| `LOG_LEVEL` | `logging.level` |
| `SECRET_KEY` | `security.secret_key` |
| `METRICS_PORT` | `monitoring.metrics_port` |

---

## CLI Tools

### State Manager CLI

```bash
python tools/state_manager.py cleanup [--max-age HOURS]
python tools/state_manager.py summary [--session-id ID]
```

### Error Handler CLI

```bash
python tools/error_handler.py summary [--hours HOURS]
python tools/error_handler.py circuit-breakers
```

### Monitoring CLI

```bash
python tools/monitoring.py health [--check NAME] [--export FILE]
python tools/monitoring.py metrics [--format json|prometheus] [--export FILE]
```

### Config Manager CLI

```bash
python tools/config_manager.py validate [--config PATH]
python tools/config_manager.py export [--output FILE] [--include-secrets]
python tools/config_manager.py template [--output FILE]
python tools/config_manager.py set-env {development|testing|staging|production}
```

---

## Integration Examples

### Complete Workflow Example

```python
from tools.state_manager import StateManager, DegradationLevel
from tools.error_handler import get_error_handler, NetworkError
from tools.monitoring import get_metrics_registry, get_performance_monitor
from tools.config_manager import get_config

# Initialize components
state_manager = StateManager()
error_handler = get_error_handler()
metrics = get_metrics_registry()
performance = get_performance_monitor()
config = get_config()

# Create session
state = state_manager.create_session(lang="en")
metrics.increment_counter("analysis_sessions_total")

# Execute workflow with monitoring
@performance.track_duration()
@performance.track_errors()
def execute_workflow():
    try:
        # Workflow steps
        state_manager.record_step("requirements_gathering")
        # ... process
        return True
    except NetworkError as e:
        error_handler.handle_error(e)
        state_manager.set_degradation_level(DegradationLevel.SOME_SECONDARY)
        raise

# Run workflow
result = execute_workflow()

# Persist final state
state_manager.persist_state()

# Export metrics
print(metrics.export_prometheus())
```

### Error Handling with Circuit Breaker

```python
from tools.error_handler import CircuitBreaker, with_retry, RetryConfig, ExponentialBackoff

# Create circuit breaker for external API
api_breaker = CircuitBreaker(
    failure_threshold=5,
    recovery_timeout=60,
    name="external_api"
)

# Use with retry decorator
@with_retry(RetryConfig(
    max_attempts=3,
    retry_strategy=ExponentialBackoff(base_delay=2.0, max_delay=30.0),
    circuit_breaker=api_breaker,
    retry_on=(ConnectionError, TimeoutError)
))
def call_external_api():
    # Will automatically retry with exponential backoff
    # and respect circuit breaker state
    return requests.get("https://api.example.com/data")
```

### Custom Metrics and Monitoring

```python
from tools.monitoring import MetricsRegistry, PerformanceMonitor

# Get instances
metrics = get_metrics_registry()
monitor = get_performance_monitor()

# Track custom business metrics
metrics.increment_counter("user_sessions", labels={"user_type": "premium"})
metrics.set_gauge("queue_size", queue.qsize())
metrics.observe_histogram("processing_time_ms", duration_ms)

# Track function performance
@monitor.track_duration("custom_operation_duration")
def custom_operation():
    # Automatically tracked
    return process_data()
```

---

## Error Handling Best Practices

### 1. Always Use Custom Error Types

```python
# Good
from tools.error_handler import APIError, ErrorSeverity

if response.status_code >= 500:
    raise APIError(
        message="Server error",
        status_code=response.status_code,
        severity=ErrorSeverity.HIGH
    )

# Avoid
raise Exception("Something went wrong")
```

### 2. Use Circuit Breakers for External Services

```python
from tools.error_handler import get_error_handler

handler = get_error_handler()
api_breaker = handler.get_circuit_breaker("external_api")

if api_breaker and api_breaker.can_execute():
    # Make API call
    pass
else:
    # Use fallback
    pass
```

### 3. Track All Errors

```python
from tools.error_handler import get_error_handler

handler = get_error_handler()

try:
    risky_operation()
except Exception as e:
    handler.handle_error(e, context={"operation": "risky_operation"})
```

---

## Performance Considerations

### State Management

- **Batch updates**: Use `update_state()` once with multiple fields rather than multiple calls
- **Token tracking**: Track token usage proactively to avoid exceeding limits
- **State cleanup**: Run periodic cleanup of old state files

### Metrics Collection

- **Label cardinality**: Keep label combinations under 1000
- **Histogram observations**: Use histograms for distributions, gauges for current values
- **Metric cleanup**: Periodically clear old histogram/summary observations

### Error Handling

- **Circuit breaker thresholds**: Configure based on service reliability
- **Retry strategies**: Use exponential backoff for external APIs
- **Error classification**: Always provide appropriate error categories

---

## Testing

### Unit Testing Components

```python
import unittest
from tools.state_manager import StateManager

class TestStateManager(unittest.TestCase):
    def setUp(self):
        self.manager = StateManager()

    def test_session_creation(self):
        state = self.manager.create_session()
        self.assertIsNotNone(state.session_id)
        self.assertEqual(state.lang, "en")
```

### Integration Testing

```python
from tools.state_manager import StateManager
from.tools.error_handler import get_error_handler

def test_error_recovery_workflow():
    manager = StateManager()
    handler = get_error_handler()

    state = manager.create_session()

    # Simulate error
    handler.handle_error(NetworkError("API timeout"))
    assert state.degradation_level > 0
```

---

## Version Information

- **API Version**: 1.0.0
- **Last Updated**: 2026-07-13
- **Compatibility**: Python 3.11+

---

## Support

For issues, questions, or contributions, please refer to the main project documentation.
