"""
monitoring.py — Production-grade monitoring and observability for therapeutic-sound-space-design
Provides metrics collection, health checks, performance monitoring, and alerting.
Implements comprehensive observability with Prometheus-style metrics and structured logging.
"""

import json
import logging
import os
import sys
import threading
import time
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple
import functools


logger = logging.getLogger(__name__)


class MetricType(Enum):
    """Metric types for monitoring."""
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    SUMMARY = "summary"


class HealthStatus(Enum):
    """Health check status."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


@dataclass
class MetricValue:
    """Single metric value with metadata."""
    name: str
    value: float
    labels: Dict[str, str] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)
    metric_type: MetricType = MetricType.GAUGE


@dataclass
class HealthCheckResult:
    """Health check result."""
    name: str
    status: HealthStatus
    message: str
    duration_ms: float
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    details: Dict[str, Any] = field(default_factory=dict)


class MetricsRegistry:
    """
    Thread-safe metrics registry for collecting application metrics.

    Implements counter, gauge, histogram, and summary metrics
    with label support and efficient storage.
    """

    def __init__(self):
        """Initialize metrics registry."""
        self._counters: Dict[str, Dict[Tuple[str, ...], float]] = defaultdict(lambda: defaultdict(float))
        self._gauges: Dict[str, Dict[Tuple[str, ...], float]] = defaultdict(lambda: defaultdict(float))
        self._histograms: Dict[str, List[Tuple[float, Tuple[str, ...]]]] = defaultdict(list)
        self._summaries: Dict[str, List[Tuple[float, Tuple[str, ...]]]] = defaultdict(list)
        self._lock = threading.RLock()

        # Predefined metric definitions
        self._metric_definitions: Dict[str, Dict[str, Any]] = {
            # Request metrics
            "requests_total": {"type": MetricType.COUNTER, "help": "Total number of requests"},
            "request_duration_ms": {"type": MetricType.HISTOGRAM, "help": "Request duration in milliseconds"},
            "request_errors_total": {"type": MetricType.COUNTER, "help": "Total number of request errors"},

            # Business metrics
            "analysis_sessions_total": {"type": MetricType.COUNTER, "help": "Total analysis sessions"},
            "analysis_duration_ms": {"type": MetricType.HISTOGRAM, "help": "Analysis duration in milliseconds"},
            "gate_checks_total": {"type": MetricType.COUNTER, "help": "Total quality gate checks"},
            "gate_failures_total": {"type": MetricType.COUNTER, "help": "Total quality gate failures"},

            # Knowledge base metrics
            "knowledge_fetches_total": {"type": MetricType.COUNTER, "help": "Total knowledge fetches"},
            "knowledge_cache_hits_total": {"type": MetricType.COUNTER, "help": "Total cache hits"},
            "knowledge_update_duration_ms": {"type": MetricType.HISTOGRAM, "help": "Knowledge update duration"},

            # External service metrics
            "api_requests_total": {"type": MetricType.COUNTER, "help": "Total API requests"},
            "api_errors_total": {"type": MetricType.COUNTER, "help": "Total API errors"},
            "api_duration_ms": {"type": MetricType.HISTOGRAM, "help": "API call duration in milliseconds"},

            # System metrics
            "active_sessions": {"type": MetricType.GAUGE, "help": "Number of active sessions"},
            "degradation_level": {"type": MetricType.GAUGE, "help": "Current degradation level"},
            "token_usage": {"type": MetricType.GAUGE, "help": "Token usage percentage"}
        }

        logger.info("MetricsRegistry initialized")

    def _normalize_labels(self, labels: Dict[str, str]) -> Tuple[str, ...]:
        """Normalize labels to a sorted tuple."""
        return tuple(sorted(labels.items()))

    def increment_counter(
        self,
        name: str,
        value: float = 1.0,
        labels: Optional[Dict[str, str]] = None
    ) -> None:
        """
        Increment a counter metric.

        Args:
            name: Metric name
            value: Value to increment by
            labels: Optional label dimensions
        """
        with self._lock:
            if name not in self._metric_definitions:
                logger.warning(f"Counter metric '{name}' not defined, creating it")
                self._metric_definitions[name] = {"type": MetricType.COUNTER, "help": ""}

            normalized_labels = self._normalize_labels(labels or {})
            self._counters[name][normalized_labels] += value

    def set_gauge(
        self,
        name: str,
        value: float,
        labels: Optional[Dict[str, str]] = None
    ) -> None:
        """
        Set a gauge metric value.

        Args:
            name: Metric name
            value: Value to set
            labels: Optional label dimensions
        """
        with self._lock:
            if name not in self._metric_definitions:
                logger.warning(f"Gauge metric '{name}' not defined, creating it")
                self._metric_definitions[name] = {"type": MetricType.GAUGE, "help": ""}

            normalized_labels = self._normalize_labels(labels or {})
            self._gauges[name][normalized_labels] = value

    def observe_histogram(
        self,
        name: str,
        value: float,
        labels: Optional[Dict[str, str]] = None
    ) -> None:
        """
        Observe a value for a histogram metric.

        Args:
            name: Metric name
            value: Value to observe
            labels: Optional label dimensions
        """
        with self._lock:
            if name not in self._metric_definitions:
                logger.warning(f"Histogram metric '{name}' not defined, creating it")
                self._metric_definitions[name] = {"type": MetricType.HISTOGRAM, "help": ""}

            normalized_labels = self._normalize_labels(labels or {})
            self._histograms[name].append((value, normalized_labels))

    def observe_summary(
        self,
        name: str,
        value: float,
        labels: Optional[Dict[str, str]] = None
    ) -> None:
        """
        Observe a value for a summary metric.

        Args:
            name: Metric name
            value: Value to observe
            labels: Optional label dimensions
        """
        with self._lock:
            if name not in self._metric_definitions:
                logger.warning(f"Summary metric '{name}' not defined, creating it")
                self._metric_definitions[name] = {"type": MetricType.SUMMARY, "help": ""}

            normalized_labels = self._normalize_labels(labels or {})
            self._summaries[name].append((value, normalized_labels))

    def get_metric(
        self,
        name: str,
        labels: Optional[Dict[str, str]] = None
    ) -> Optional[MetricValue]:
        """
        Get current value of a metric.

        Args:
            name: Metric name
            labels: Optional label dimensions

        Returns:
            MetricValue or None if not found
        """
        normalized_labels = self._normalize_labels(labels or {})

        with self._lock:
            if name in self._counters and normalized_labels in self._counters[name]:
                return MetricValue(
                    name=name,
                    value=self._counters[name][normalized_labels],
                    labels=dict(normalized_labels),
                    metric_type=MetricType.COUNTER
                )

            if name in self._gauges and normalized_labels in self._gauges[name]:
                return MetricValue(
                    name=name,
                    value=self._gauges[name][normalized_labels],
                    labels=dict(normalized_labels),
                    metric_type=MetricType.GAUGE
                )

        return None

    def get_all_metrics(self) -> List[MetricValue]:
        """
        Get all current metric values.

        Returns:
            List of all MetricValues
        """
        metrics = []

        with self._lock:
            # Counters
            for name, label_values in self._counters.items():
                for label_tuple, value in label_values.items():
                    metrics.append(MetricValue(
                        name=name,
                        value=value,
                        labels=dict(label_tuple),
                        metric_type=MetricType.COUNTER
                    ))

            # Gauges
            for name, label_values in self._gauges.items():
                for label_tuple, value in label_values.items():
                    metrics.append(MetricValue(
                        name=name,
                        value=value,
                        labels=dict(label_tuple),
                        metric_type=MetricType.GAUGE
                    ))

        return metrics

    def get_histogram_stats(
        self,
        name: str,
        labels: Optional[Dict[str, str]] = None,
        quantiles: Optional[List[float]] = None
    ) -> Dict[str, float]:
        """
        Get histogram statistics.

        Args:
            name: Metric name
            labels: Optional label dimensions
            quantiles: Quantiles to calculate (default: [0.5, 0.9, 0.95, 0.99])

        Returns:
            Dictionary with histogram stats
        """
        if quantiles is None:
            quantiles = [0.5, 0.9, 0.95, 0.99]

        normalized_labels = self._normalize_labels(labels or {})

        with self._lock:
            values = [
                v for v, lbl in self._histograms.get(name, [])
                if lbl == normalized_labels or not normalized_labels
            ]

        if not values:
            return {}

        sorted_values = sorted(values)
        count = len(sorted_values)
        total = sum(sorted_values)

        stats = {
            "count": count,
            "sum": total,
            "avg": total / count if count > 0 else 0,
            "min": sorted_values[0] if sorted_values else 0,
            "max": sorted_values[-1] if sorted_values else 0
        }

        # Add quantiles
        for q in quantiles:
            idx = int(q * count)
            stats[f"p{int(q * 100)}"] = sorted_values[idx] if idx < count else 0

        return stats

    def export_prometheus(self) -> str:
        """
        Export metrics in Prometheus text format.

        Returns:
            Prometheus-formatted metrics string
        """
        lines = []

        with self._lock:
            # Export counters
            for name, label_values in self._counters.items():
                help_text = self._metric_definitions.get(name, {}).get("help", "")
                if help_text:
                    lines.append(f"# HELP {name} {help_text}")
                lines.append(f"# TYPE {name} counter")

                for label_tuple, value in label_values.items():
                    if label_tuple:
                        labels_str = ", ".join(f'{k}="{v}"' for k, v in label_tuple)
                        lines.append(f'{name}{{{labels_str}}} {value}')
                    else:
                        lines.append(f'{name} {value}')

            # Export gauges
            for name, label_values in self._gauges.items():
                help_text = self._metric_definitions.get(name, {}).get("help", "")
                if help_text:
                    lines.append(f"# HELP {name} {help_text}")
                lines.append(f"# TYPE {name} gauge")

                for label_tuple, value in label_values.items():
                    if label_tuple:
                        labels_str = ", ".join(f'{k}="{v}"' for k, v in label_tuple)
                        lines.append(f'{name}{{{labels_str}}} {value}')
                    else:
                        lines.append(f'{name} {value}')

        return "\n".join(lines)

    def clear_old_metrics(self, max_age_hours: int = 24) -> int:
        """
        Clear old histogram/summary observations.

        Args:
            max_age_hours: Maximum age to keep

        Returns:
            Number of observations removed
        """
        cutoff_time = time.time() - (max_age_hours * 3600)
        removed = 0

        with self._lock:
            for name in list(self._histograms.keys()):
                self._histograms[name] = [
                    (v, lbl) for v, lbl in self._histograms[name]
                    if v >= cutoff_time
                ]
                removed += len(self._histograms[name])

            for name in list(self._summaries.keys()):
                self._summaries[name] = [
                    (v, lbl) for v, lbl in self._summaries[name]
                    if v >= cutoff_time
                ]
                removed += len(self._summaries[name])

        logger.info(f"Cleared {removed} old metric observations")
        return removed


class HealthChecker:
    """
    Health check system for monitoring system health.

    Provides comprehensive health checks for all system components
    with configurable thresholds and alerting.
    """

    def __init__(self, metrics_registry: Optional[MetricsRegistry] = None):
        """
        Initialize health checker.

        Args:
            metrics_registry: Optional metrics registry for integration
        """
        self.metrics = metrics_registry
        self._check_history: List[HealthCheckResult] = []
        self._lock = threading.RLock()

        # Define health checks
        self._health_checks: Dict[str, Callable[[], HealthCheckResult]] = {
            "disk_space": self._check_disk_space,
            "memory_usage": self._check_memory_usage,
            "knowledge_base": self._check_knowledge_base,
            "external_services": self._check_external_services,
            "active_sessions": self._check_active_sessions
        }

        logger.info("HealthChecker initialized")

    def _check_disk_space(self) -> HealthCheckResult:
        """Check disk space availability."""
        start_time = time.time()

        try:
            project_root = Path(__file__).resolve().parent.parent
            usage = os.statvfs(str(project_root)) if hasattr(os, 'statvfs') else None

            if usage:
                total = usage.f_frsize * usage.f_blocks
                free = usage.f_frsize * usage.f_bavail
                usage_percent = ((total - free) / total) * 100

                if usage_percent > 90:
                    return HealthCheckResult(
                        name="disk_space",
                        status=HealthStatus.UNHEALTHY,
                        message=f"Disk usage critical: {usage_percent:.1f}%",
                        duration_ms=(time.time() - start_time) * 1000,
                        details={"usage_percent": usage_percent, "free_gb": free / (1 << 30)}
                    )
                elif usage_percent > 75:
                    return HealthCheckResult(
                        name="disk_space",
                        status=HealthStatus.DEGRADED,
                        message=f"Disk usage high: {usage_percent:.1f}%",
                        duration_ms=(time.time() - start_time) * 1000,
                        details={"usage_percent": usage_percent, "free_gb": free / (1 << 30)}
                    )

                return HealthCheckResult(
                    name="disk_space",
                    status=HealthStatus.HEALTHY,
                    message=f"Disk usage normal: {usage_percent:.1f}%",
                    duration_ms=(time.time() - start_time) * 1000,
                    details={"usage_percent": usage_percent, "free_gb": free / (1 << 30)}
                )

            return HealthCheckResult(
                name="disk_space",
                status=HealthStatus.UNKNOWN,
                message="Disk space check not available on this platform",
                duration_ms=(time.time() - start_time) * 1000
            )

        except Exception as e:
            logger.error(f"Disk space check failed: {e}")
            return HealthCheckResult(
                name="disk_space",
                status=HealthStatus.UNKNOWN,
                message=f"Check failed: {e}",
                duration_ms=(time.time() - start_time) * 1000
            )

    def _check_memory_usage(self) -> HealthCheckResult:
        """Check memory usage."""
        start_time = time.time()

        try:
            import psutil
            process = psutil.Process()
            memory_info = process.memory_info()
            memory_percent = process.memory_percent()

            if memory_percent > 90:
                return HealthCheckResult(
                    name="memory_usage",
                    status=HealthStatus.UNHEALTHY,
                    message=f"Memory usage critical: {memory_percent:.1f}%",
                    duration_ms=(time.time() - start_time) * 1000,
                    details={"memory_percent": memory_percent, "rss_mb": memory_info.rss / (1 << 20)}
                )
            elif memory_percent > 75:
                return HealthCheckResult(
                    name="memory_usage",
                    status=HealthStatus.DEGRADED,
                    message=f"Memory usage high: {memory_percent:.1f}%",
                    duration_ms=(time.time() - start_time) * 1000,
                    details={"memory_percent": memory_percent, "rss_mb": memory_info.rss / (1 << 20)}
                )

            return HealthCheckResult(
                name="memory_usage",
                status=HealthStatus.HEALTHY,
                message=f"Memory usage normal: {memory_percent:.1f}%",
                duration_ms=(time.time() - start_time) * 1000,
                details={"memory_percent": memory_percent, "rss_mb": memory_info.rss / (1 << 20)}
            )

        except ImportError:
            return HealthCheckResult(
                name="memory_usage",
                status=HealthStatus.UNKNOWN,
                message="psutil not available for memory check",
                duration_ms=(time.time() - start_time) * 1000
            )
        except Exception as e:
            logger.error(f"Memory usage check failed: {e}")
            return HealthCheckResult(
                name="memory_usage",
                status=HealthStatus.UNKNOWN,
                message=f"Check failed: {e}",
                duration_ms=(time.time() - start_time) * 1000
            )

    def _check_knowledge_base(self) -> HealthCheckResult:
        """Check knowledge base health."""
        start_time = time.time()

        try:
            project_root = Path(__file__).resolve().parent.parent
            brain_path = project_root / "SECOND-KNOWLEDGE-BRAIN.md"

            if not brain_path.exists():
                return HealthCheckResult(
                    name="knowledge_base",
                    status=HealthStatus.UNHEALTHY,
                    message="Knowledge base file not found",
                    duration_ms=(time.time() - start_time) * 1000
                )

            # Check file size and age
            size = brain_path.stat().st_size
            mtime = datetime.fromtimestamp(brain_path.stat().st_mtime, tz=timezone.utc)
            age_days = (datetime.now(timezone.utc) - mtime).days

            if size < 1000:
                return HealthCheckResult(
                    name="knowledge_base",
                    status=HealthStatus.DEGRADED,
                    message=f"Knowledge base appears empty: {size} bytes",
                    duration_ms=(time.time() - start_time) * 1000,
                    details={"size_bytes": size, "age_days": age_days}
                )

            if age_days > 30:
                return HealthCheckResult(
                    name="knowledge_base",
                    status=HealthStatus.DEGRADED,
                    message=f"Knowledge base outdated: {age_days} days old",
                    duration_ms=(time.time() - start_time) * 1000,
                    details={"size_bytes": size, "age_days": age_days}
                )

            return HealthCheckResult(
                name="knowledge_base",
                status=HealthStatus.HEALTHY,
                message=f"Knowledge base healthy: {size} bytes, {age_days} days old",
                duration_ms=(time.time() - start_time) * 1000,
                details={"size_bytes": size, "age_days": age_days}
            )

        except Exception as e:
            logger.error(f"Knowledge base check failed: {e}")
            return HealthCheckResult(
                name="knowledge_base",
                status=HealthStatus.UNKNOWN,
                message=f"Check failed: {e}",
                duration_ms=(time.time() - start_time) * 1000
            )

    def _check_external_services(self) -> HealthCheckResult:
        """Check external service connectivity."""
        start_time = time.time()

        try:
            from .error_handler import get_error_handler
            handler = get_error_handler()

            # Check circuit breakers
            unhealthy_services = []
            degraded_services = []

            for name, cb in handler._circuit_breakers.items():
                state = cb.get_state()
                if state["state"] == "open":
                    unhealthy_services.append(name)
                elif state["state"] == "half_open":
                    degraded_services.append(name)

            if unhealthy_services:
                return HealthCheckResult(
                    name="external_services",
                    status=HealthStatus.UNHEALTHY,
                    message=f"Services unhealthy: {', '.join(unhealthy_services)}",
                    duration_ms=(time.time() - start_time) * 1000,
                    details={
                        "unhealthy": unhealthy_services,
                        "degraded": degraded_services
                    }
                )

            if degraded_services:
                return HealthCheckResult(
                    name="external_services",
                    status=HealthStatus.DEGRADED,
                    message=f"Services degraded: {', '.join(degraded_services)}",
                    duration_ms=(time.time() - start_time) * 1000,
                    details={
                        "degraded": degraded_services
                    }
                )

            return HealthCheckResult(
                name="external_services",
                status=HealthStatus.HEALTHY,
                message="All external services operational",
                duration_ms=(time.time() - start_time) * 1000
            )

        except Exception as e:
            logger.error(f"External services check failed: {e}")
            return HealthCheckResult(
                name="external_services",
                status=HealthStatus.UNKNOWN,
                message=f"Check failed: {e}",
                duration_ms=(time.time() - start_time) * 1000
            )

    def _check_active_sessions(self) -> HealthCheckResult:
        """Check active sessions."""
        start_time = time.time()

        try:
            from .state_manager import StateManager
            manager = StateManager()
            summary = manager.get_state_summary()

            active_count = summary.get("steps_completed", 0)

            if active_count > 100:
                return HealthCheckResult(
                    name="active_sessions",
                    status=HealthStatus.DEGRADED,
                    message=f"High session count: {active_count}",
                    duration_ms=(time.time() - start_time) * 1000,
                    details={"active_count": active_count}
                )

            return HealthCheckResult(
                name="active_sessions",
                status=HealthStatus.HEALTHY,
                message=f"Session count normal: {active_count}",
                duration_ms=(time.time() - start_time) * 1000,
                details={"active_count": active_count}
            )

        except Exception as e:
            logger.error(f"Active sessions check failed: {e}")
            return HealthCheckResult(
                name="active_sessions",
                status=HealthStatus.UNKNOWN,
                message=f"Check failed: {e}",
                duration_ms=(time.time() - start_time) * 1000
            )

    def run_check(self, check_name: str) -> HealthCheckResult:
        """
        Run a specific health check.

        Args:
            check_name: Name of the check to run

        Returns:
            HealthCheckResult
        """
        if check_name not in self._health_checks:
            return HealthCheckResult(
                name=check_name,
                status=HealthStatus.UNKNOWN,
                message=f"Unknown health check: {check_name}",
                duration_ms=0
            )

        result = self._health_checks[check_name]()

        with self._lock:
            self._check_history.append(result)

        # Update metrics
        if self.metrics:
            status_label = "1" if result.status == HealthStatus.HEALTHY else "0"
            self.metrics.set_gauge(
                f"health_check_status",
                1.0 if result.status == HealthStatus.HEALTHY else 0.0,
                {"check": check_name}
            )

        return result

    def run_all_checks(self) -> Dict[str, HealthCheckResult]:
        """
        Run all health checks.

        Returns:
            Dictionary mapping check names to results
        """
        results = {}
        for check_name in self._health_checks:
            results[check_name] = self.run_check(check_name)
        return results

    def get_overall_health(self) -> HealthStatus:
        """
        Get overall system health status.

        Returns:
            Overall HealthStatus
        """
        results = self.run_all_checks()

        if any(r.status == HealthStatus.UNHEALTHY for r in results.values()):
            return HealthStatus.UNHEALTHY
        elif any(r.status == HealthStatus.DEGRADED for r in results.values()):
            return HealthStatus.DEGRADED
        elif any(r.status == HealthStatus.HEALTHY for r in results.values()):
            return HealthStatus.HEALTHY
        else:
            return HealthStatus.UNKNOWN


class PerformanceMonitor:
    """
    Performance monitoring for function execution.

    Provides decorators and context managers for timing
    and monitoring function performance.
    """

    def __init__(self, metrics_registry: Optional[MetricsRegistry] = None):
        """
        Initialize performance monitor.

        Args:
            metrics_registry: Optional metrics registry for integration
        """
        self.metrics = metrics_registry or MetricsRegistry()

    def track_duration(self, metric_name: str = "function_duration_ms"):
        """
        Decorator to track function execution duration.

        Args:
            metric_name: Name of the histogram metric

        Returns:
            Decorated function
        """
        def decorator(func: Callable) -> Callable:
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                start_time = time.time()
                try:
                    result = func(*args, **kwargs)
                    return result
                finally:
                    duration_ms = (time.time() - start_time) * 1000
                    self.metrics.observe_histogram(
                        metric_name,
                        duration_ms,
                        {"function": func.__name__}
                    )
            return wrapper
        return decorator

    def track_errors(self, metric_name: str = "function_errors_total"):
        """
        Decorator to track function errors.

        Args:
            metric_name: Name of the counter metric

        Returns:
            Decorated function
        """
        def decorator(func: Callable) -> Callable:
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    self.metrics.increment_counter(
                        metric_name,
                        labels={"function": func.__name__, "error_type": type(e).__name__}
                    )
                    raise
            return wrapper
        return decorator

    def track_requests(self, metric_name: str = "requests_total"):
        """
        Decorator to track function requests.

        Args:
            metric_name: Name of the counter metric

        Returns:
            Decorated function
        """
        def decorator(func: Callable) -> Callable:
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                self.metrics.increment_counter(
                    metric_name,
                    labels={"function": func.__name__}
                )
                return func(*args, **kwargs)
            return wrapper
        return decorator


# Singleton instances
_metrics_registry: Optional[MetricsRegistry] = None
_health_checker: Optional[HealthChecker] = None
_performance_monitor: Optional[PerformanceMonitor] = None


def get_metrics_registry() -> MetricsRegistry:
    """Get singleton metrics registry instance."""
    global _metrics_registry
    if _metrics_registry is None:
        _metrics_registry = MetricsRegistry()
    return _metrics_registry


def get_health_checker() -> HealthChecker:
    """Get singleton health checker instance."""
    global _health_checker
    if _health_checker is None:
        _health_checker = HealthChecker(get_metrics_registry())
    return _health_checker


def get_performance_monitor() -> PerformanceMonitor:
    """Get singleton performance monitor instance."""
    global _performance_monitor
    if _performance_monitor is None:
        _performance_monitor = PerformanceMonitor(get_metrics_registry())
    return _performance_monitor


# CLI interface
def main():
    """CLI interface for monitoring operations."""
    import argparse

    parser = argparse.ArgumentParser(description="Monitoring CLI")
    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # Health check command
    health_parser = subparsers.add_parser("health", help="Run health checks")
    health_parser.add_argument("--check", type=str, help="Specific check to run")
    health_parser.add_argument("--export", type=str, help="Export results to file")

    # Metrics command
    metrics_parser = subparsers.add_parser("metrics", help="Get metrics")
    metrics_parser.add_argument("--format", type=str, default="json",
                               choices=["json", "prometheus"], help="Output format")
    metrics_parser.add_argument("--export", type=str, help="Export to file")

    args = parser.parse_args()

    if args.command == "health":
        checker = get_health_checker()

        if args.check:
            result = checker.run_check(args.check)
            output = {
                "name": result.name,
                "status": result.status.value,
                "message": result.message,
                "duration_ms": result.duration_ms,
                "details": result.details
            }
        else:
            results = checker.run_all_checks()
            output = {
                "overall": checker.get_overall_health().value,
                "checks": {
                    name: {
                        "status": r.status.value,
                        "message": r.message,
                        "duration_ms": r.duration_ms,
                        "details": r.details
                    }
                    for name, r in results.items()
                }
            }

        if args.export:
            with open(args.export, "w") as f:
                json.dump(output, f, indent=2)
            print(f"Results exported to {args.export}")
        else:
            print(json.dumps(output, indent=2))

    elif args.command == "metrics":
        registry = get_metrics_registry()

        if args.format == "json":
            metrics = registry.get_all_metrics()
            output = [
                {
                    "name": m.name,
                    "value": m.value,
                    "labels": m.labels,
                    "type": m.metric_type.value,
                    "timestamp": m.timestamp
                }
                for m in metrics
            ]
            print(json.dumps(output, indent=2))
        else:
            print(registry.export_prometheus())

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
