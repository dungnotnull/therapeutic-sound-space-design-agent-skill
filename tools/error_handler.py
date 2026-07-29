"""
error_handler.py — Production-grade error handling for therapeutic-sound-space-design
Provides structured exception classes, circuit breakers, retry mechanisms, and error recovery.
Implements comprehensive error handling with monitoring and graceful degradation.
"""

import logging
import time
import threading
from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta
from enum import Enum
from functools import wraps
from typing import Any, Callable, Dict, List, Optional, Type, Tuple
import traceback


logger = logging.getLogger(__name__)


class ErrorSeverity(Enum):
    """Error severity levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class ErrorCategory(Enum):
    """Error categories for classification."""
    NETWORK = "network"
    API = "api"
    DATA = "data"
    VALIDATION = "validation"
    SYSTEM = "system"
    BUSINESS = "business"
    TIMEOUT = "timeout"
    RATE_LIMIT = "rate_limit"


class TherapeuticSoundError(Exception):
    """Base exception class for therapeutic-sound-space-design."""

    def __init__(
        self,
        message: str,
        category: ErrorCategory = ErrorCategory.SYSTEM,
        severity: ErrorSeverity = ErrorSeverity.MEDIUM,
        context: Optional[Dict[str, Any]] = None,
        recoverable: bool = True
    ):
        self.message = message
        self.category = category
        self.severity = severity
        self.context = context or {}
        self.recoverable = recoverable
        self.timestamp = datetime.now(timezone.utc)

        super().__init__(self.message)

    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to dictionary for logging/serialization."""
        return {
            "message": self.message,
            "category": self.category.value,
            "severity": self.severity.value,
            "context": self.context,
            "recoverable": self.recoverable,
            "timestamp": self.timestamp.isoformat(),
            "type": self.__class__.__name__
        }


class NetworkError(TherapeuticSoundError):
    """Network-related errors."""

    def __init__(self, message: str, **kwargs):
        super().__init__(message, category=ErrorCategory.NETWORK, **kwargs)


class APIError(TherapeuticSoundError):
    """API-related errors."""

    def __init__(self, message: str, status_code: Optional[int] = None, **kwargs):
        super().__init__(message, category=ErrorCategory.API, **kwargs)
        self.status_code = status_code


class DataError(TherapeuticSoundError):
    """Data-related errors."""

    def __init__(self, message: str, **kwargs):
        super().__init__(message, category=ErrorCategory.DATA, **kwargs)


class ValidationError(TherapeuticSoundError):
    """Validation-related errors."""

    def __init__(self, message: str, field: Optional[str] = None, **kwargs):
        super().__init__(message, category=ErrorCategory.VALIDATION, **kwargs)
        self.field = field


class SystemError(TherapeuticSoundError):
    """System-related errors."""

    def __init__(self, message: str, **kwargs):
        super().__init__(message, category=ErrorCategory.SYSTEM, severity=ErrorSeverity.HIGH, **kwargs)


class BusinessRuleError(TherapeuticSoundError):
    """Business rule violation errors."""

    def __init__(self, message: str, **kwargs):
        super().__init__(message, category=ErrorCategory.BUSINESS, **kwargs)


class TimeoutError(TherapeuticSoundError):
    """Timeout-related errors."""

    def __init__(self, message: str, timeout_seconds: Optional[float] = None, **kwargs):
        super().__init__(message, category=ErrorCategory.TIMEOUT, **kwargs)
        self.timeout_seconds = timeout_seconds


class RateLimitError(TherapeuticSoundError):
    """Rate limit-related errors."""

    def __init__(self, message: str, retry_after: Optional[int] = None, **kwargs):
        super().__init__(message, category=ErrorCategory.RATE_LIMIT, **kwargs)
        self.retry_after = retry_after


@dataclass
class CircuitBreakerState:
    """Circuit breaker state tracking."""
    failure_count: int = 0
    last_failure_time: Optional[datetime] = None
    state: str = "closed"  # closed, open, half_open
    success_count: int = 0


class CircuitBreaker:
    """
    Circuit breaker for external service calls.

    Prevents cascading failures by blocking calls to failing services
    after a threshold of failures is reached.
    """

    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: int = 60,
        half_open_max_calls: int = 3,
        name: str = "default"
    ):
        """
        Initialize circuit breaker.

        Args:
            failure_threshold: Number of failures before opening
            recovery_timeout: Seconds to wait before trying again
            half_open_max_calls: Max calls allowed in half-open state
            name: Circuit breaker name for monitoring
        """
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.half_open_max_calls = half_open_max_calls
        self.name = name

        self._state = CircuitBreakerState()
        self._lock = threading.RLock()

        logger.info(f"Circuit breaker '{name}' initialized: threshold={failure_threshold}, timeout={recovery_timeout}s")

    def _should_attempt_reset(self) -> bool:
        """Check if circuit breaker should attempt to reset."""
        if self._state.last_failure_time is None:
            return True

        elapsed = (datetime.now(timezone.utc) - self._state.last_failure_time).total_seconds()
        return elapsed >= self.recovery_timeout

    def _transition_to_open(self) -> None:
        """Transition circuit breaker to open state."""
        logger.warning(f"Circuit breaker '{self.name}' transitioning to OPEN")
        self._state.state = "open"
        self._state.last_failure_time = datetime.now(timezone.utc)

    def _transition_to_half_open(self) -> None:
        """Transition circuit breaker to half-open state."""
        logger.info(f"Circuit breaker '{self.name}' transitioning to HALF-OPEN")
        self._state.state = "half_open"
        self._state.success_count = 0

    def _transition_to_closed(self) -> None:
        """Transition circuit breaker to closed state."""
        logger.info(f"Circuit breaker '{self.name}' transitioning to CLOSED")
        self._state.state = "closed"
        self._state.failure_count = 0
        self._state.last_failure_time = None

    def record_success(self) -> None:
        """Record a successful call."""
        with self._lock:
            if self._state.state == "half_open":
                self._state.success_count += 1
                if self._state.success_count >= self.half_open_max_calls:
                    self._transition_to_closed()
            elif self._state.state == "closed":
                # Reset failure count on success in closed state
                self._state.failure_count = max(0, self._state.failure_count - 1)

    def record_failure(self) -> None:
        """Record a failed call."""
        with self._lock:
            self._state.failure_count += 1
            self._state.last_failure_time = datetime.now(timezone.utc)

            if self._state.state == "half_open":
                # Failure in half-open means go back to open
                self._transition_to_open()
            elif self._state.failure_count >= self.failure_threshold:
                self._transition_to_open()

    def can_execute(self) -> bool:
        """Check if execution is allowed."""
        with self._lock:
            if self._state.state == "closed":
                return True
            elif self._state.state == "open":
                if self._should_attempt_reset():
                    self._transition_to_half_open()
                    return True
                return False
            elif self._state.state == "half_open":
                return True
            return False

    def get_state(self) -> Dict[str, Any]:
        """Get current circuit breaker state."""
        with self._lock:
            return {
                "name": self.name,
                "state": self._state.state,
                "failure_count": self._state.failure_count,
                "success_count": self._state.success_count,
                "last_failure_time": (
                    self._state.last_failure_time.isoformat()
                    if self._state.last_failure_time else None
                ),
                "should_attempt_reset": self._should_attempt_reset()
            }


class RetryStrategy:
    """Base class for retry strategies."""

    def get_delay(self, attempt: int) -> float:
        """Calculate delay for given attempt."""
        raise NotImplementedError


class ExponentialBackoff(RetryStrategy):
    """Exponential backoff retry strategy."""

    def __init__(self, base_delay: float = 1.0, max_delay: float = 60.0, multiplier: float = 2.0):
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.multiplier = multiplier

    def get_delay(self, attempt: int) -> float:
        """Calculate exponential backoff delay."""
        delay = self.base_delay * (self.multiplier ** attempt)
        return min(delay, self.max_delay)


class LinearBackoff(RetryStrategy):
    """Linear backoff retry strategy."""

    def __init__(self, base_delay: float = 1.0, increment: float = 1.0, max_delay: float = 30.0):
        self.base_delay = base_delay
        self.increment = increment
        self.max_delay = max_delay

    def get_delay(self, attempt: int) -> float:
        """Calculate linear backoff delay."""
        delay = self.base_delay + (self.increment * attempt)
        return min(delay, self.max_delay)


class FixedDelay(RetryStrategy):
    """Fixed delay retry strategy."""

    def __init__(self, delay: float = 1.0):
        self.delay = delay

    def get_delay(self, attempt: int) -> float:
        """Return fixed delay."""
        return self.delay


@dataclass
class RetryConfig:
    """Retry configuration."""
    max_attempts: int = 3
    retry_strategy: RetryStrategy = field(default_factory=ExponentialBackoff)
    retry_on: Tuple[Type[Exception], ...] = (Exception,)
    circuit_breaker: Optional[CircuitBreaker] = None


def with_retry(config: RetryConfig):
    """
    Decorator for retry logic with circuit breaker support.

    Args:
        config: Retry configuration

    Returns:
        Decorated function with retry logic
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None

            for attempt in range(config.max_attempts):
                # Check circuit breaker if configured
                if config.circuit_breaker and not config.circuit_breaker.can_execute():
                    raise CircuitBreakerError(
                        f"Circuit breaker '{config.circuit_breaker.name}' is OPEN"
                    )

                try:
                    result = func(*args, **kwargs)

                    # Record success on circuit breaker
                    if config.circuit_breaker:
                        config.circuit_breaker.record_success()

                    return result

                except config.retry_on as e:
                    last_exception = e

                    # Record failure on circuit breaker
                    if config.circuit_breaker:
                        config.circuit_breaker.record_failure()

                    # Don't retry on last attempt
                    if attempt == config.max_attempts - 1:
                        break

                    # Calculate delay
                    delay = config.retry_strategy.get_delay(attempt)
                    logger.warning(
                        f"Attempt {attempt + 1}/{config.max_attempts} failed for {func.__name__}: {e}. "
                        f"Retrying in {delay:.2f}s"
                    )

                    time.sleep(delay)

            # All retries exhausted
            raise last_exception

        return wrapper
    return decorator


class CircuitBreakerError(TherapeuticSoundError):
    """Circuit breaker is open."""

    def __init__(self, message: str, **kwargs):
        super().__init__(
            message,
            category=ErrorCategory.SYSTEM,
            severity=ErrorSeverity.HIGH,
            recoverable=False,
            **kwargs
        )


class ErrorHandler:
    """
    Centralized error handling with logging, recovery, and monitoring.

    Provides comprehensive error management for the therapeutic-sound-space-design system.
    """

    def __init__(self):
        """Initialize error handler."""
        self._error_history: List[Dict[str, Any]] = []
        self._circuit_breakers: Dict[str, CircuitBreaker] = {}
        self._lock = threading.RLock()

        # Initialize circuit breakers for common services
        self._initialize_circuit_breakers()

        logger.info("ErrorHandler initialized with circuit breakers")

    def _initialize_circuit_breakers(self) -> None:
        """Initialize circuit breakers for external services."""
        services = {
            "arxiv": {"failure_threshold": 5, "recovery_timeout": 60},
            "semantic_scholar": {"failure_threshold": 5, "recovery_timeout": 60},
            "rss_feeds": {"failure_threshold": 3, "recovery_timeout": 120},
            "web_search": {"failure_threshold": 5, "recovery_timeout": 30},
            "knowledge_base": {"failure_threshold": 3, "recovery_timeout": 180}
        }

        for service, config in services.items():
            self._circuit_breakers[service] = CircuitBreaker(
                name=service,
                **config
            )

    def get_circuit_breaker(self, service_name: str) -> Optional[CircuitBreaker]:
        """Get circuit breaker for a service."""
        return self._circuit_breakers.get(service_name)

    def handle_error(
        self,
        error: Exception,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Handle an error with logging and recovery logic.

        Args:
            error: The exception to handle
            context: Additional context information

        Returns:
            Error handling result
        """
        error_info = self._classify_error(error, context)

        with self._lock:
            self._error_history.append(error_info)

        # Log error
        self._log_error(error_info)

        # Determine recovery action
        recovery = self._determine_recovery(error_info)

        return {
            "error": error_info,
            "recovery_action": recovery["action"],
            "retryable": recovery["retryable"],
            "degradation_level": recovery["degradation_level"]
        }

    def _classify_error(
        self,
        error: Exception,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Classify error for proper handling."""
        if isinstance(error, TherapeuticSoundError):
            return error.to_dict()

        # Classify standard exceptions
        error_type = type(error).__name__
        category = ErrorCategory.SYSTEM
        severity = ErrorSeverity.MEDIUM
        recoverable = True

        if "timeout" in error_type.lower() or "TimeoutError" in error_type:
            category = ErrorCategory.TIMEOUT
        elif "connection" in error_type.lower() or "NetworkError" in error_type:
            category = ErrorCategory.NETWORK
        elif "rate" in error_type.lower():
            category = ErrorCategory.RATE_LIMIT
        elif "validation" in error_type.lower() or "ValueError" in error_type:
            category = ErrorCategory.VALIDATION
        elif "KeyError" in error_type or "FileNotFoundError" in error_type:
            category = ErrorCategory.DATA

        return {
            "message": str(error),
            "type": error_type,
            "category": category.value,
            "severity": severity.value,
            "recoverable": recoverable,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "context": context or {},
            "traceback": traceback.format_exc()
        }

    def _log_error(self, error_info: Dict[str, Any]) -> None:
        """Log error with appropriate level."""
        severity = error_info.get("severity", ErrorSeverity.MEDIUM.value)
        category = error_info.get("category", "system")

        log_message = f"[{category.upper()}] {error_info['message']}"

        if severity == ErrorSeverity.CRITICAL.value:
            logger.critical(log_message, extra={"error_info": error_info})
        elif severity == ErrorSeverity.HIGH.value:
            logger.error(log_message, extra={"error_info": error_info})
        elif severity == ErrorSeverity.MEDIUM.value:
            logger.warning(log_message, extra={"error_info": error_info})
        else:
            logger.info(log_message, extra={"error_info": error_info})

    def _determine_recovery(self, error_info: Dict[str, Any]) -> Dict[str, Any]:
        """Determine appropriate recovery action."""
        category = error_info.get("category", "system")
        recoverable = error_info.get("recoverable", True)

        recovery_actions = {
            "network": {
                "action": "retry_with_backoff",
                "retryable": True,
                "degradation_level": 1
            },
            "api": {
                "action": "retry_with_backoff",
                "retryable": True,
                "degradation_level": 1
            },
            "timeout": {
                "action": "retry_with_backoff",
                "retryable": True,
                "degradation_level": 1
            },
            "rate_limit": {
                "action": "wait_and_retry",
                "retryable": True,
                "degradation_level": 1
            },
            "data": {
                "action": "use_fallback",
                "retryable": False,
                "degradation_level": 2
            },
            "validation": {
                "action": "request_correction",
                "retryable": False,
                "degradation_level": 3
            },
            "system": {
                "action": "log_and_continue",
                "retryable": False,
                "degradation_level": 4
            },
            "business": {
                "action": "report_and_skip",
                "retryable": False,
                "degradation_level": 2
            }
        }

        return recovery_actions.get(
            category,
            {"action": "log_and_continue", "retryable": False, "degradation_level": 4}
        )

    def get_error_summary(self, hours: int = 24) -> Dict[str, Any]:
        """
        Get error summary for time period.

        Args:
            hours: Number of hours to look back

        Returns:
            Error summary statistics
        """
        cutoff_time = datetime.now(timezone.utc) - timedelta(hours=hours)

        with self._lock:
            recent_errors = [
                e for e in self._error_history
                if datetime.fromisoformat(e["timestamp"]) > cutoff_time
            ]

        # Count by category
        category_counts: Dict[str, int] = {}
        severity_counts: Dict[str, int] = {}

        for error in recent_errors:
            cat = error.get("category", "unknown")
            sev = error.get("severity", "unknown")

            category_counts[cat] = category_counts.get(cat, 0) + 1
            severity_counts[sev] = severity_counts.get(sev, 0) + 1

        return {
            "total_errors": len(recent_errors),
            "period_hours": hours,
            "by_category": category_counts,
            "by_severity": severity_counts,
            "recoverable": sum(1 for e in recent_errors if e.get("recoverable", False)),
            "circuit_breakers": {
                name: cb.get_state()
                for name, cb in self._circuit_breakers.items()
            }
        }


# Singleton instance
_error_handler_instance: Optional[ErrorHandler] = None


def get_error_handler() -> ErrorHandler:
    """Get singleton error handler instance."""
    global _error_handler_instance
    if _error_handler_instance is None:
        _error_handler_instance = ErrorHandler()
    return _error_handler_instance


def safe_execute(
    func: Callable,
    default_value: Any = None,
    error_handler: Optional[ErrorHandler] = None
) -> Any:
    """
    Safely execute a function with error handling.

    Args:
        func: Function to execute
        default_value: Default value on error
        error_handler: Optional error handler instance

    Returns:
        Function result or default value
    """
    handler = error_handler or get_error_handler()

    try:
        return func()
    except Exception as e:
        handler.handle_error(e)
        return default_value


# CLI interface
def main():
    """CLI interface for error handler operations."""
    import argparse

    parser = argparse.ArgumentParser(description="Error handler CLI")
    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # Summary command
    summary_parser = subparsers.add_parser("summary", help="Get error summary")
    summary_parser.add_argument("--hours", type=int, default=24,
                               help="Hours to look back (default: 24)")

    # Circuit breaker status command
    cb_parser = subparsers.add_parser("circuit-breakers", help="Get circuit breaker status")

    args = parser.parse_args()

    handler = get_error_handler()

    if args.command == "summary":
        summary = handler.get_error_summary(args.hours)
        print(json.dumps(summary, indent=2))

    elif args.command == "circuit-breakers":
        import json
        status = {
            name: cb.get_state()
            for name, cb in handler._circuit_breakers.items()
        }
        print(json.dumps(status, indent=2))

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
