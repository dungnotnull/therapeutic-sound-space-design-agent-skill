"""
integration_tests.py — Comprehensive integration tests for therapeutic-sound-space-design
Provides integration testing for all system components with real data flows.
Implements end-to-end testing with production-grade assertions and cleanup.
"""

import json
import logging
import os
import sys
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
import unittest
from unittest.mock import Mock, patch, MagicMock


logger = logging.getLogger(__name__)


class TestResult:
    """Test result tracking."""

    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.skipped = 0
        self.errors: List[Dict[str, Any]] = []
        self.start_time = time.time()
        self.test_results: List[Dict[str, Any]] = []

    def record_pass(self, test_name: str, duration: float):
        """Record a passed test."""
        self.passed += 1
        self.test_results.append({
            "name": test_name,
            "status": "PASSED",
            "duration": duration
        })

    def record_fail(self, test_name: str, error: str, duration: float):
        """Record a failed test."""
        self.failed += 1
        self.errors.append({
            "name": test_name,
            "error": error
        })
        self.test_results.append({
            "name": test_name,
            "status": "FAILED",
            "error": error,
            "duration": duration
        })

    def record_skip(self, test_name: str, reason: str):
        """Record a skipped test."""
        self.skipped += 1
        self.test_results.append({
            "name": test_name,
            "status": "SKIPPED",
            "reason": reason
        })

    def summary(self) -> Dict[str, Any]:
        """Get test summary."""
        return {
            "total": self.passed + self.failed + self.skipped,
            "passed": self.passed,
            "failed": self.failed,
            "skipped": self.skipped,
            "duration": time.time() - self.start_time,
            "success_rate": (self.passed / max(self.passed + self.failed, 1)) * 100
        }


class StateManagerIntegrationTests:
    """Integration tests for StateManager."""

    def __init__(self, result: TestResult):
        self.result = result
        self.temp_dir = None

    def setup(self):
        """Setup test environment."""
        self.temp_dir = tempfile.mkdtemp()

    def teardown(self):
        """Cleanup test environment."""
        if self.temp_dir and os.path.exists(self.temp_dir):
            import shutil
            shutil.rmtree(self.temp_dir)

    def test_session_lifecycle(self):
        """Test complete session lifecycle."""
        test_name = "StateManager.session_lifecycle"
        start_time = time.time()

        try:
            from tools.state_manager import StateManager, DegradationLevel

            manager = StateManager(state_dir=Path(self.temp_dir))

            # Create session
            state = manager.create_session(lang="en")
            assert state.session_id is not None
            assert state.lang == "en"
            assert state.degradation_level == 0

            # Update state
            manager.update_state({"requirements": {"goal": "relaxation"}})

            # Record step
            manager.record_step("requirements_gathering", "completed")
            assert "requirements_gathering" in state.steps_completed

            # Persist state
            filepath = manager.persist_state()
            assert filepath.exists()

            # Load state
            loaded = manager.load_state(state.session_id)
            assert loaded is not None
            assert loaded.session_id == state.session_id
            assert loaded.requirements.get("goal") == "relaxation"

            self.result.record_pass(test_name, time.time() - start_time)

        except Exception as e:
            self.result.record_fail(test_name, str(e), time.time() - start_time)

    def test_token_budget_tracking(self):
        """Test token budget tracking."""
        test_name = "StateManager.token_budget_tracking"
        start_time = time.time()

        try:
            from tools.state_manager import StateManager

            manager = StateManager(state_dir=Path(self.temp_dir))
            state = manager.create_session()

            # Track token usage
            initial_budget = state.token_budget["remaining_tokens"]
            manager.track_token_usage(1000)

            assert state.token_budget["used_tokens"] == 1000
            assert state.token_budget["remaining_tokens"] == initial_budget - 1000

            # Test budget exceeded
            within_budget = manager.track_token_usage(1000000)
            assert not within_budget

            self.result.record_pass(test_name, time.time() - start_time)

        except Exception as e:
            self.result.record_fail(test_name, str(e), time.time() - start_time)

    def test_error_recording(self):
        """Test error recording and tracking."""
        test_name = "StateManager.error_recording"
        start_time = time.time()

        try:
            from tools.state_manager import StateManager

            manager = StateManager(state_dir=Path(self.temp_dir))
            state = manager.create_session()

            # Record errors
            manager.record_error("network", "Connection timeout", "error", {"url": "https://example.com"})
            manager.record_error("api", "Rate limit exceeded", "warning")

            assert len(state.errors_encountered) == 2
            assert state.errors_encountered[0]["type"] == "network"
            assert state.errors_encountered[1]["severity"] == "warning"

            self.result.record_pass(test_name, time.time() - start_time)

        except Exception as e:
            self.result.record_fail(test_name, str(e), time.time() - start_time)


class ErrorHandlerIntegrationTests:
    """Integration tests for ErrorHandler."""

    def __init__(self, result: TestResult):
        self.result = result

    def test_error_classification(self):
        """Test error classification system."""
        test_name = "ErrorHandler.error_classification"
        start_time = time.time()

        try:
            from tools.error_handler import (
                ErrorHandler, NetworkError, APIError, ValidationError,
                ErrorSeverity, ErrorCategory
            )

            handler = ErrorHandler()

            # Test custom exceptions
            net_error = NetworkError("Connection failed", severity=ErrorSeverity.HIGH)
            api_err = APIError("API rate limit", status_code=429)
            val_err = ValidationError("Invalid input", field="email")

            # Handle errors
            for error in [net_error, api_err, val_err]:
                result = handler.handle_error(error)
                assert "error" in result
                assert "recovery_action" in result

            self.result.record_pass(test_name, time.time() - start_time)

        except Exception as e:
            self.result.record_fail(test_name, str(e), time.time() - start_time)

    def test_circuit_breaker_functionality(self):
        """Test circuit breaker pattern."""
        test_name = "ErrorHandler.circuit_breaker_functionality"
        start_time = time.time()

        try:
            from tools.error_handler import CircuitBreaker

            breaker = CircuitBreaker(
                failure_threshold=3,
                recovery_timeout=1,
                name="test_service"
            )

            # Initially closed
            assert breaker.can_execute() == True
            assert breaker.get_state()["state"] == "closed"

            # Record failures to open circuit
            for _ in range(3):
                breaker.record_failure()

            assert breaker.get_state()["state"] == "open"
            assert breaker.can_execute() == False

            # Wait for recovery timeout
            time.sleep(1.1)

            # Should transition to half-open
            assert breaker.can_execute() == True
            assert breaker.get_state()["state"] == "half_open"

            # Record success to close
            for _ in range(5):
                breaker.record_success()

            assert breaker.get_state()["state"] == "closed"

            self.result.record_pass(test_name, time.time() - start_time)

        except Exception as e:
            self.result.record_fail(test_name, str(e), time.time() - start_time)

    def test_retry_mechanism(self):
        """Test retry mechanism with exponential backoff."""
        test_name = "ErrorHandler.retry_mechanism"
        start_time = time.time()

        try:
            from tools.error_handler import with_retry, RetryConfig, ExponentialBackoff

            call_count = 0
            max_calls = 3

            @with_retry(RetryConfig(
                max_attempts=max_calls,
                retry_strategy=ExponentialBackoff(base_delay=0.1),
                retry_on=(ValueError,)
            ))
            def flaky_function():
                nonlocal call_count
                call_count += 1
                if call_count < max_calls:
                    raise ValueError("Not yet!")
                return "success"

            result = flaky_function()
            assert result == "success"
            assert call_count == max_calls

            self.result.record_pass(test_name, time.time() - start_time)

        except Exception as e:
            self.result.record_fail(test_name, str(e), time.time() - start_time)


class MonitoringIntegrationTests:
    """Integration tests for monitoring system."""

    def __init__(self, result: TestResult):
        self.result = result

    def test_metrics_collection(self):
        """Test metrics collection and aggregation."""
        test_name = "Monitoring.metrics_collection"
        start_time = time.time()

        try:
            from tools.monitoring import MetricsRegistry, MetricType

            registry = MetricsRegistry()

            # Test counters
            registry.increment_counter("test_requests", labels={"endpoint": "/api/test"})
            registry.increment_counter("test_requests", labels={"endpoint": "/api/test"})
            registry.increment_counter("test_requests", labels={"endpoint": "/api/other"})

            # Test gauges
            registry.set_gauge("active_connections", 42)
            registry.set_gauge("active_connections", 45)

            # Test histograms
            for i in [10, 20, 30, 40, 50]:
                registry.observe_histogram("request_duration_ms", i)

            # Verify metrics
            metric = registry.get_metric("test_requests", labels={"endpoint": "/api/test"})
            assert metric is not None
            assert metric.value == 2
            assert metric.metric_type == MetricType.COUNTER

            gauge = registry.get_metric("active_connections")
            assert gauge.value == 45

            stats = registry.get_histogram_stats("request_duration_ms")
            assert stats["count"] == 5
            assert stats["avg"] == 30.0

            self.result.record_pass(test_name, time.time() - start_time)

        except Exception as e:
            self.result.record_fail(test_name, str(e), time.time() - start_time)

    def test_health_checks(self):
        """Test health check system."""
        test_name = "Monitoring.health_checks"
        start_time = time.time()

        try:
            from tools.monitoring import HealthChecker, HealthStatus

            checker = HealthChecker()

            # Run all checks
            results = checker.run_all_checks()

            assert len(results) > 0
            assert all(isinstance(r, status) for r in results.values() for status in [HealthStatus])

            # Get overall health
            overall = checker.get_overall_health()
            assert isinstance(overall, HealthStatus)

            self.result.record_pass(test_name, time.time() - start_time)

        except Exception as e:
            self.result.record_fail(test_name, str(e), time.time() - start_time)

    def test_performance_monitoring(self):
        """Test performance monitoring decorators."""
        test_name = "Monitoring.performance_monitoring"
        start_time = time.time()

        try:
            from tools.monitoring import PerformanceMonitor

            monitor = PerformanceMonitor()

            @monitor.track_duration()
            def test_function():
                time.sleep(0.01)
                return "result"

            result = test_function()
            assert result == "result"

            # Verify metric was recorded
            stats = monitor.metrics.get_histogram_stats("function_duration_ms")
            assert stats["count"] >= 1

            self.result.record_pass(test_name, time.time() - start_time)

        except Exception as e:
            self.result.record_fail(test_name, str(e), time.time() - start_time)


class ConfigManagerIntegrationTests:
    """Integration tests for ConfigManager."""

    def __init__(self, result: TestResult):
        self.result = result
        self.temp_dir = None

    def setup(self):
        """Setup test environment."""
        self.temp_dir = tempfile.mkdtemp()

    def teardown(self):
        """Cleanup test environment."""
        if self.temp_dir and os.path.exists(self.temp_dir):
            import shutil
            shutil.rmtree(self.temp_dir)

    def test_config_loading(self):
        """Test configuration loading from files."""
        test_name = "ConfigManager.config_loading"
        start_time = time.time()

        try:
            from tools.config_manager import ConfigManager, Environment
            import yaml

            # Create test config file
            config_data = {
                "environment": "development",
                "debug": True,
                "database": {
                    "host": "localhost",
                    "port": 5432,
                    "database": "test_db"
                },
                "api": {
                    "timeout": 30,
                    "max_retries": 3
                }
            }

            config_path = Path(self.temp_dir) / "config.yaml"
            with open(config_path, "w") as f:
                yaml.dump(config_data, f)

            # Load config
            manager = ConfigManager(config_dir=Path(self.temp_dir))
            config = manager.load_config()

            assert config.environment == Environment.DEVELOPMENT
            assert config.debug == True
            assert config.database.host == "localhost"
            assert config.database.port == 5432
            assert config.api.timeout == 30

            self.result.record_pass(test_name, time.time() - start_time)

        except Exception as e:
            self.result.record_fail(test_name, str(e), time.time() - start_time)

    def test_env_overrides(self):
        """Test environment variable overrides."""
        test_name = "ConfigManager.env_overrides"
        start_time = time.time()

        try:
            from tools.config_manager import ConfigManager
            import yaml

            # Create base config
            config_data = {"database": {"host": "localhost", "port": 5432}}
            config_path = Path(self.temp_dir) / "config.yaml"
            with open(config_path, "w") as f:
                yaml.dump(config_data, f)

            # Set environment variables
            old_env = {}
            for key in ["DB_HOST", "DB_PORT"]:
                old_env[key] = os.environ.get(key)

            os.environ["DB_HOST"] = "remotehost"
            os.environ["DB_PORT"] = "3306"

            try:
                manager = ConfigManager(config_dir=Path(self.temp_dir))
                config = manager.load_config()

                assert config.database.host == "remotehost"
                assert config.database.port == 3306

                self.result.record_pass(test_name, time.time() - start_time)

            finally:
                # Restore environment
                for key, value in old_env.items():
                    if value is None:
                        os.environ.pop(key, None)
                    else:
                        os.environ[key] = value

        except Exception as e:
            self.result.record_fail(test_name, str(e), time.time() - start_time)

    def test_config_validation(self):
        """Test configuration validation."""
        test_name = "ConfigManager.config_validation"
        start_time = time.time()

        try:
            from tools.config_manager import ConfigManager, ConfigValidationError
            import yaml

            # Create invalid config
            config_data = {
                "database": {
                    "host": "",  # Invalid: empty host
                    "port": 99999  # Invalid: port out of range
                },
                "security": {
                    "secret_key": "short"  # Invalid: too short
                }
            }

            config_path = Path(self.temp_dir) / "config.yaml"
            with open(config_path, "w") as f:
                yaml.dump(config_data, f)

            manager = ConfigManager(config_dir=Path(self.temp_dir))

            try:
                config = manager.load_config()
                self.result.record_fail(test_name, "Should have raised validation error", time.time() - start_time)
            except ConfigValidationError as e:
                # Expected
                assert "host" in str(e).lower() or "secret_key" in str(e).lower()
                self.result.record_pass(test_name, time.time() - start_time)

        except Exception as e:
            self.result.record_fail(test_name, str(e), time.time() - start_time)


class EndToEndIntegrationTests:
    """End-to-end integration tests."""

    def __init__(self, result: TestResult):
        self.result = result

    def test_complete_workflow(self):
        """Test complete analysis workflow with all components."""
        test_name = "EndToEnd.complete_workflow"
        start_time = time.time()

        try:
            # This would test the full harness execution
            # For now, we'll test component integration

            from tools.state_manager import StateManager
            from tools.error_handler import get_error_handler
            from tools.monitoring import get_metrics_registry

            # Initialize components
            state_manager = StateManager()
            error_handler = get_error_handler()
            metrics = get_metrics_registry()

            # Create session
            state = state_manager.create_session(lang="en")
            metrics.increment_counter("analysis_sessions_total")

            # Simulate workflow steps
            steps = [
                "requirements_gathering",
                "evidence_collection",
                "core_analysis",
                "knowledge_cross_reference",
                "advisory_synthesis"
            ]

            for step in steps:
                state_manager.record_step(step, "completed")
                metrics.increment_counter("steps_completed", labels={"step": step})

                # Simulate some processing time
                time.sleep(0.01)

            # Verify state
            assert len(state.steps_completed) == len(steps)
            assert state.degradation_level == 0

            # Get metrics summary
            all_metrics = metrics.get_all_metrics()
            assert len(all_metrics) > 0

            self.result.record_pass(test_name, time.time() - start_time)

        except Exception as e:
            self.result.record_fail(test_name, str(e), time.time() - start_time)

    def test_error_recovery_workflow(self):
        """Test error recovery in complete workflow."""
        test_name = "EndToEnd.error_recovery_workflow"
        start_time = time.time()

        try:
            from tools.state_manager import StateManager, DegradationLevel
            from tools.error_handler import get_error_handler, NetworkError
            from tools.monitoring import get_metrics_registry

            state_manager = StateManager()
            error_handler = get_error_handler()
            metrics = get_metrics_registry()

            # Create session
            state = state_manager.create_session()

            # Simulate errors at different stages
            errors = [
                NetworkError("API timeout", severity="high"),
                NetworkError("Connection refused", severity="medium"),
            ]

            for error in errors:
                result = error_handler.handle_error(error)
                state_manager.record_error(
                    error_type=error.category.value,
                    message=error.message,
                    severity=error.severity.value
                )

                metrics.increment_counter("errors_total", labels={"type": error.category.value})

            # Verify error handling
            assert len(state.errors_encountered) == len(errors)
            assert state.degradation_level >= 1  # Should be degraded

            # Verify error metrics
            error_metric = metrics.get_metric("errors_total")
            assert error_metric is not None
            assert error_metric.value >= len(errors)

            self.result.record_pass(test_name, time.time() - start_time)

        except Exception as e:
            self.result.record_fail(test_name, str(e), time.time() - start_time)


def run_all_tests() -> TestResult:
    """Run all integration tests."""
    result = TestResult()

    print("=" * 60)
    print("Running Integration Tests")
    print("=" * 60)

    test_classes = [
        ("StateManager", StateManagerIntegrationTests),
        ("ErrorHandler", ErrorHandlerIntegrationTests),
        ("Monitoring", MonitoringIntegrationTests),
        ("ConfigManager", ConfigManagerIntegrationTests),
        ("EndToEnd", EndToEndIntegrationTests)
    ]

    for class_name, test_class in test_classes:
        print(f"\n{class_name} Tests:")
        test_instance = test_class(result)

        # Setup if available
        if hasattr(test_instance, "setup"):
            test_instance.setup()

        # Run all test methods
        for method_name in dir(test_instance):
            if method_name.startswith("test_"):
                print(f"  Running {method_name}...", end=" ")
                try:
                    getattr(test_instance, method_name)()
                finally:
                    # Teardown if available
                    if hasattr(test_instance, "teardown"):
                        test_instance.teardown()

        print()

    # Print summary
    print("=" * 60)
    print("Integration Test Summary")
    print("=" * 60)
    summary = result.summary()
    print(f"Total: {summary['total']}")
    print(f"Passed: {summary['passed']}")
    print(f"Failed: {summary['failed']}")
    print(f"Skipped: {summary['skipped']}")
    print(f"Duration: {summary['duration']:.2f}s")
    print(f"Success Rate: {summary['success_rate']:.1f}%")

    if result.errors:
        print("\nFailed Tests:")
        for error in result.errors:
            print(f"  - {error['name']}: {error['error']}")

    print("=" * 60)

    return result


def main():
    """Main entry point for integration tests."""
    import argparse

    parser = argparse.ArgumentParser(description="Integration tests")
    parser.add_argument("--output", type=str, help="Output JSON file")
    parser.add_argument("--verbose", action="store_true", help="Verbose output")

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format='[%(asctime)s] [%(levelname)-7s] %(message)s'
    )

    result = run_all_tests()

    # Save results if requested
    if args.output:
        output_data = {
            "summary": result.summary(),
            "test_results": result.test_results,
            "errors": result.errors
        }
        with open(args.output, "w") as f:
            json.dump(output_data, f, indent=2)
        print(f"\nResults saved to: {args.output}")

    # Exit with appropriate code
    sys.exit(0 if result.failed == 0 else 1)


if __name__ == "__main__":
    main()
