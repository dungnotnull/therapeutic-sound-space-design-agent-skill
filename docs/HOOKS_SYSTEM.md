# Hooks System Documentation

This document describes the hooks system for the therapeutic-sound-space-design skill, providing lifecycle management, state synchronization, and event emission capabilities that agents can dynamically invoke.

## Overview

The hooks system provides a standardized way to inject custom behavior at key points in the skill execution lifecycle. Hooks enable:
- **Lifecycle Management**: Control before/after skill execution
- **State Synchronization**: Keep external systems in sync
- **Event Emission**: Publish events for monitoring and observability
- **Custom Validation**: Add domain-specific validation logic
- **Performance Monitoring**: Track execution metrics

## Hook Types

### 1. Lifecycle Hooks

Invoked at specific points during skill execution.

#### `before_session_start`

Called before a new session begins.

```python
def before_session_start(session_id: str, requirements: dict) -> dict:
    """
    Hook called before session starts.

    Args:
        session_id: Unique session identifier
        requirements: Initial requirements object

    Returns:
        Modified requirements or additional context
    """
    # Example: Validate initial requirements
    if not requirements.get('goal'):
        raise ValueError("Therapeutic goal required")

    # Example: Add session metadata
    return {
        "validated": True,
        "timestamp": datetime.utcnow().isoformat()
    }
```

**Use Cases**:
- Pre-flight validation
- Session initialization
- Resource allocation
- Permission checks

#### `after_session_complete`

Called after session successfully completes.

```python
def after_session_complete(session_id: str, output: dict) -> None:
    """
    Hook called after session completes.

    Args:
        session_id: Unique session identifier
        output: Final output object
    """
    # Example: Log completion metrics
    logger.info(f"Session {session_id} completed", extra={
        "duration_ms": output.get("duration_ms"),
        "degradation_level": output.get("degradation_level")
    })

    # Example: Trigger post-session tasks
    cleanup_temporary_files(session_id)
```

**Use Cases**:
- Cleanup operations
- Metric collection
- Notification sending
- Archiving

#### `on_step_start`

Called before each pipeline step begins.

```python
def on_step_start(step_name: str, context: dict) -> dict:
    """
    Hook called before a step starts.

    Args:
        step_name: Name of the step (e.g., 'evidence_collection')
        context: Current session context

    Returns:
        Modified context or additional data
    """
    # Example: Initialize step-specific tracking
    return {
        f"{step_name}_start_time": datetime.utcnow().isoformat(),
        f"{step_name}_input_tokens": context.get("token_count", 0)
    }
```

**Use Cases**:
- Step initialization
- Token counting
- Context validation

#### `on_step_complete`

Called after each pipeline step completes.

```python
def on_step_complete(step_name: str, result: dict, context: dict) -> dict:
    """
    Hook called after a step completes.

    Args:
        step_name: Name of the completed step
        result: Output from the step
        context: Current session context

    Returns:
        Modified result or context updates
    """
    # Example: Calculate step metrics
    duration = calculate_duration(
        context.get(f"{step_name}_start_time"),
        datetime.utcnow().isoformat()
    )

    # Example: Validate step output
    if not result.get("success"):
        logger.warning(f"Step {step_name} completed with errors")

    return {"step_duration_ms": duration}
```

**Use Cases**:
- Step validation
- Performance tracking
- Error detection

### 2. State Synchronization Hooks

Keep external systems synchronized with session state.

#### `on_state_update`

Called when session state is updated.

```python
def on_state_update(session_id: str, state: dict, changes: dict) -> None:
    """
    Hook called when state is updated.

    Args:
        session_id: Unique session identifier
        state: New complete state
        changes: Diff of what changed
    """
    # Example: Sync to database
    if external_sync_enabled:
        sync_state_to_database(session_id, state)

    # Example: Track specific fields
    if "degradation_level" in changes:
        emit_degradation_event(session_id, changes["degradation_level"])
```

**Use Cases**:
- Database synchronization
- Cache invalidation
- Audit logging
- Real-time updates

#### `on_state_persist`

Called when state is persisted to storage.

```python
def on_state_persist(session_id: str, storage_path: str, size_bytes: int) -> None:
    """
    Hook called when state is persisted.

    Args:
        session_id: Unique session identifier
        storage_path: Path where state was stored
        size_bytes: Size of persisted state
    """
    # Example: Track storage usage
    metrics.gauge("state.size_bytes", size_bytes)

    # Example: Validate storage
    if size_bytes > MAX_STATE_SIZE:
        logger.warning(f"Large state for session {session_id}: {size_bytes}")
```

**Use Cases**:
- Storage monitoring
- Compression triggers
- Backup management

#### `on_state_recover`

Called when state is recovered from storage.

```python
def on_state_recover(session_id: str, state: dict, source: str) -> dict:
    """
    Hook called when state is recovered.

    Args:
        session_id: Unique session identifier
        state: Recovered state object
        source: Source of recovery (file, database, etc.)

    Returns:
        Modified or validated state
    """
    # Example: Validate recovered state
    if not validate_state_schema(state):
        logger.error(f"Invalid recovered state for {session_id}")
        raise StateValidationError("Invalid state schema")

    # Example: Update metadata
    state["recovered"] = True
    state["recovery_source"] = source
    state["recovery_time"] = datetime.utcnow().isoformat()

    return state
```

**Use Cases**:
- State validation
- Recovery tracking
- Migration logic

### 3. Event Emission Hooks

Publish events for monitoring and observability.

#### `emit_metric`

Emit a metric for monitoring.

```python
def emit_metric(name: str, value: float, tags: dict = None) -> None:
    """
    Hook to emit metrics.

    Args:
        name: Metric name
        value: Metric value
        tags: Optional tags/dimensions
    """
    # Example: Send to Prometheus
    if prometheus_enabled:
        prometheus.gauge(name, value, tags)

    # Example: Send to custom monitoring
    if custom_monitoring_enabled:
        send_to_monitoring(name, value, tags)
```

**Use Cases**:
- Performance metrics
- Business metrics
- Custom observability

#### `emit_event`

Emit a domain event.

```python
def emit_event(event_type: str, data: dict) -> None:
    """
    Hook to emit domain events.

    Args:
        event_type: Type of event
        data: Event payload
    """
    # Example: Publish to message queue
    if message_queue_enabled:
        publish_event(event_type, data)

    # Example: Log structured event
    logger.info("Domain event", extra={
        "event_type": event_type,
        "event_data": data
    })
```

**Use Cases**:
- Domain events
- Audit trails
- Integration triggers

#### `emit_alert`

Emit an alert for monitoring.

```python
def emit_alert(severity: str, message: str, context: dict) -> None:
    """
    Hook to emit alerts.

    Args:
        severity: Alert severity (info, warning, critical)
        message: Alert message
        context: Additional context
    """
    # Example: Send to alerting system
    if alerting_enabled:
        send_alert(severity, message, context)

    # Example: Log alert
    log_level = {
        "critical": logging.CRITICAL,
        "warning": logging.WARNING,
        "info": logging.INFO
    }.get(severity, logging.INFO)

    logger.log(log_level, message, extra=context)
```

**Use Cases**:
- Critical failures
- Threshold breaches
- Operational issues

### 4. Validation Hooks

Add custom validation logic.

#### `validate_requirements`

Validate input requirements.

```python
def validate_requirements(requirements: dict) -> ValidationResult:
    """
    Hook to validate requirements.

    Args:
        requirements: Requirements object to validate

    Returns:
        ValidationResult with valid flag and errors
    """
    errors = []

    # Example: Custom validation
    if requirements.get("goal") == "pain_management":
        if not requirements.get("users", {}).get("medical_clearance"):
            errors.append("Medical clearance required for pain management")

    return ValidationResult(
        valid=len(errors) == 0,
        errors=errors
    )
```

**Use Cases**:
- Domain-specific validation
- Regulatory compliance
- Safety checks

#### `validate_evidence`

Validate evidence bundle.

```python
def validate_evidence(evidence: dict) -> ValidationResult:
    """
    Hook to validate evidence bundle.

    Args:
        evidence: Evidence bundle to validate

    Returns:
        ValidationResult with valid flag and errors
    """
    errors = []

    # Example: Evidence quality checks
    if evidence.get("tier_counts", {}).get(1, 0) == 0:
        errors.append("No Tier 1 (peer-reviewed) sources found")

    if evidence.get("sources_collected", 0) < 3:
        errors.append("Insufficient evidence breadth")

    return ValidationResult(
        valid=len(errors) == 0,
        errors=errors
    )
```

**Use Cases**:
- Evidence quality checks
- Source validation
- Tier compliance

#### `validate_output`

Validate final output.

```python
def validate_output(output: dict) -> ValidationResult:
    """
    Hook to validate final output.

    Args:
        output: Output object to validate

    Returns:
        ValidationResult with valid flag and errors
    """
    errors = []

    # Example: Output completeness
    required_sections = [
        "executive_summary", "evidence_base", "sound_space_design",
        "room_acoustics", "recommendation"
    ]

    for section in required_sections:
        if section not in output:
            errors.append(f"Missing required section: {section}")

    # Example: Safety check
    if "safety_limitations" not in output:
        errors.append("Missing safety limitations section")

    return ValidationResult(
        valid=len(errors) == 0,
        errors=errors
    )
```

**Use Cases**:
- Output completeness
- Safety compliance
- Template validation

## Hook Registration

Hooks are registered in the configuration system.

### Configuration-Based Registration

```yaml
# config/hooks.yaml
hooks:
  lifecycle:
    before_session_start:
      enabled: true
      handler: "hooks.lifecycle:before_session_start"
      priority: 10

    after_session_complete:
      enabled: true
      handler: "hooks.lifecycle:after_session_complete"
      priority: 10

  state_sync:
    on_state_update:
      enabled: true
      handler: "hooks.state:on_state_update"
      priority: 10

  events:
    emit_metric:
      enabled: true
      handler: "hooks.events:emit_metric"
      priority: 10
```

### Programmatic Registration

```python
from hooks.registry import register_hook

# Register lifecycle hook
@register_hook("lifecycle", "before_session_start", priority=10)
def my_custom_hook(session_id: str, requirements: dict) -> dict:
    # Custom logic
    return requirements
```

## Hook Execution Order

Hooks with the same type are executed by priority (higher first). If priorities are equal, execution order is undefined.

```yaml
hooks:
  lifecycle:
    before_session_start:
      - handler: "hooks.auth:authenticate"
        priority: 100  # Runs first
      - handler: "hooks.validation:validate_requirements"
        priority: 50   # Runs second
      - handler: "hooks.init:initialize_session"
        priority: 10   # Runs third
```

## Hook Context

Hooks receive context about the current execution:

```python
class HookContext:
    session_id: str
    step_name: str | None
    state: dict
    metadata: dict

    # Methods
    def get_state(self, key: str, default=None):
        """Get value from state"""
        pass

    def set_state(self, key: str, value):
        """Set value in state"""
        pass

    def emit_event(self, event_type: str, data: dict):
        """Emit a domain event"""
        pass

    def emit_metric(self, name: str, value: float):
        """Emit a metric"""
        pass
```

## Error Handling in Hooks

Hooks can raise exceptions that affect execution:

### `HookWarning`

Non-critical issue that doesn't stop execution.

```python
from hooks.exceptions import HookWarning

def my_hook(session_id: str, requirements: dict) -> dict:
    if some_condition:
        raise HookWarning("Non-critical issue detected")
    return requirements
```

### `HookError`

Critical issue that may stop execution.

```python
from hooks.exceptions import HookError

def my_hook(session_id: str, requirements: dict) -> dict:
    if critical_condition:
        raise HookError("Critical issue, stopping execution")
    return requirements
```

## Testing Hooks

Hooks can be tested independently:

```python
def test_before_session_start_hook():
    context = HookContext(session_id="test-123")
    requirements = {"goal": "relaxation"}

    result = before_session_start("test-123", requirements)

    assert result["validated"] is True
    assert "timestamp" in result
```

## Hook Best Practices

### 1. Keep Hooks Focused
- Each hook should do one thing well
- Avoid complex logic in hooks
- Extract business logic to services

### 2. Handle Errors Gracefully
- Use appropriate exception types
- Provide meaningful error messages
- Consider impact on execution flow

### 3. Minimize Performance Impact
- Keep hooks fast
- Avoid blocking operations
- Use async for I/O operations

### 4. Maintain Context Safety
- Don't modify context unexpectedly
- Document expected modifications
- Validate inputs

### 5. Document Thoroughly
- Explain hook purpose
- Document expected inputs/outputs
- Provide examples

## Hook Examples

### Complete Example: Authentication Hook

```python
from hooks.registry import register_hook
from hooks.exceptions import HookError

@register_hook("lifecycle", "before_session_start", priority=100)
def authenticate_user(session_id: str, requirements: dict) -> dict:
    """
    Authenticate user before session starts.

    Raises:
        HookError: If authentication fails
    """
    user_id = requirements.get("user_id")

    if not user_id:
        raise HookError("User ID required for session")

    if not authenticate(user_id):
        raise HookError(f"Authentication failed for user {user_id}")

    # Add user context to requirements
    requirements["authenticated"] = True
    requirements["auth_time"] = datetime.utcnow().isoformat()

    return requirements
```

### Complete Example: Metrics Hook

```python
from hooks.registry import register_hook

@register_hook("events", "emit_metric", priority=10)
def track_session_metrics(session_id: str, context: HookContext) -> None:
    """Track session metrics."""
    duration_ms = context.get_state("duration_ms", 0)
    degradation_level = context.get_state("degradation_level", 0)

    # Emit duration metric
    emit_metric("session.duration_ms", duration_ms, {
        "session_id": session_id
    })

    # Emit degradation metric
    emit_metric("session.degradation_level", degradation_level, {
        "session_id": session_id
    })
```

---

**Version**: 1.0.0 | **Last Updated**: 2026-07-27
