"""
performance_tests.py — Performance and load testing for therapeutic-sound-space-design
Provides performance benchmarking, load testing, and resource usage monitoring.
Implements production-grade performance validation with detailed metrics.
"""

import json
import logging
import os
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional
import statistics


logger = logging.getLogger(__name__)


@dataclass
class PerformanceTestResult:
    """Result of a performance test."""
    test_name: str
    total_operations: int
    successful_operations: int
    failed_operations: int
    duration_seconds: float
    operations_per_second: float
    avg_latency_ms: float
    min_latency_ms: float
    max_latency_ms: float
    p50_latency_ms: float
    p95_latency_ms: float
    p99_latency_ms: float
    memory_usage_mb: float
    cpu_usage_percent: float
    error_rate: float
    metadata: Dict[str, Any] = field(default_factory=dict)


class PerformanceMonitor:
    """Monitor system performance during tests."""

    def __init__(self):
        """Initialize performance monitor."""
        self._start_memory = None
        self._start_cpu = None
        self._peak_memory = None

        try:
            import psutil
            self.process = psutil.Process()
            self.psutil_available = True
        except ImportError:
            self.process = None
            self.psutil_available = False
            logger.warning("psutil not available, memory/CPU monitoring disabled")

    def start(self) -> None:
        """Start monitoring."""
        if self.psutil_available and self.process:
            self._start_memory = self.process.memory_info().rss / (1024 * 1024)  # MB
            self._start_cpu = self.process.cpu_percent()
            self._peak_memory = self._start_memory

    def sample(self) -> Dict[str, float]:
        """Sample current performance metrics."""
        if not self.psutil_available or not self.process:
            return {"memory_mb": 0, "cpu_percent": 0, "peak_memory_mb": 0}

        memory_mb = self.process.memory_info().rss / (1024 * 1024)
        cpu_percent = self.process.cpu_percent()

        if memory_mb > self._peak_memory:
            self._peak_memory = memory_mb

        return {
            "memory_mb": memory_mb,
            "cpu_percent": cpu_percent,
            "peak_memory_mb": self._peak_memory
        }

    def stop(self) -> Dict[str, float]:
        """Stop monitoring and return deltas."""
        if not self.psutil_available:
            return {"memory_delta_mb": 0, "cpu_avg_percent": 0}

        sample = self.sample()
        memory_delta = sample["memory_mb"] - self._start_memory if self._start_memory else 0

        return {
            "memory_delta_mb": memory_delta,
            "cpu_avg_percent": sample["cpu_percent"],
            "peak_memory_mb": self._peak_memory
        }


class StateManagerPerformanceTests:
    """Performance tests for StateManager."""

    def __init__(self, temp_dir: Optional[Path] = None):
        self.temp_dir = temp_dir or Path(tempfile.mkdtemp())

    def test_state_persistence_performance(
        self,
        num_states: int = 1000,
        num_updates: int = 10
    ) -> PerformanceTestResult:
        """Test state persistence performance under load."""
        test_name = "StateManager.persistence_performance"
        start_time = time.time()
        latencies = []

        monitor = PerformanceMonitor()
        monitor.start()

        try:
            from tools.state_manager import StateManager

            manager = StateManager(state_dir=self.temp_dir)

            successful = 0
            failed = 0

            for i in range(num_states):
                op_start = time.time()

                try:
                    # Create and persist state
                    state = manager.create_session(lang="en")

                    # Perform multiple updates
                    for j in range(num_updates):
                        manager.update_state({
                            f"field_{j}": f"value_{j}",
                            "counter": i * num_updates + j
                        })

                    # Persist to disk
                    manager.persist_state()

                    op_latency = (time.time() - op_start) * 1000  # ms
                    latencies.append(op_latency)
                    successful += 1

                except Exception as e:
                    failed += 1
                    logger.debug(f"Operation failed: {e}")

            duration = time.time() - start_time
            monitor_results = monitor.stop()

            # Calculate statistics
            if latencies:
                avg_latency = statistics.mean(latencies)
                p50 = statistics.median(latencies)
                p95 = statistics.quantiles(latencies, n=20)[18] if len(latencies) >= 20 else max(latencies)
                p99 = statistics.quantiles(latencies, n=100)[98] if len(latencies) >= 100 else max(latencies)
            else:
                avg_latency = p50 = p95 = p99 = 0

            return PerformanceTestResult(
                test_name=test_name,
                total_operations=num_states,
                successful_operations=successful,
                failed_operations=failed,
                duration_seconds=duration,
                operations_per_second=num_states / duration if duration > 0 else 0,
                avg_latency_ms=avg_latency,
                min_latency_ms=min(latencies) if latencies else 0,
                max_latency_ms=max(latencies) if latencies else 0,
                p50_latency_ms=p50,
                p95_latency_ms=p95,
                p99_latency_ms=p99,
                memory_usage_mb=monitor_results.get("memory_delta_mb", 0),
                cpu_usage_percent=monitor_results.get("cpu_avg_percent", 0),
                error_rate=failed / num_states if num_states > 0 else 0,
                metadata={"num_updates_per_state": num_updates}
            )

        except Exception as e:
            logger.error(f"Performance test failed: {e}")
            raise


class MetricsRegistryPerformanceTests:
    """Performance tests for MetricsRegistry."""

    def test_metrics_write_performance(
        self,
        num_operations: int = 10000
    ) -> PerformanceTestResult:
        """Test metrics write performance."""
        test_name = "MetricsRegistry.write_performance"
        start_time = time.time()
        latencies = []

        monitor = PerformanceMonitor()
        monitor.start()

        try:
            from tools.monitoring import MetricsRegistry

            registry = MetricsRegistry()

            successful = 0
            failed = 0

            for i in range(num_operations):
                op_start = time.time()

                try:
                    # Mix different metric types
                    if i % 3 == 0:
                        registry.increment_counter("test_counter", labels={"id": str(i % 100)})
                    elif i % 3 == 1:
                        registry.set_gauge("test_gauge", i % 1000, labels={"id": str(i % 100)})
                    else:
                        registry.observe_histogram("test_histogram", i % 100, labels={"id": str(i % 100)})

                    op_latency = (time.time() - op_start) * 1000  # ms
                    latencies.append(op_latency)
                    successful += 1

                except Exception as e:
                    failed += 1
                    logger.debug(f"Operation failed: {e}")

            duration = time.time() - start_time
            monitor_results = monitor.stop()

            # Calculate statistics
            if latencies:
                avg_latency = statistics.mean(latencies)
                p50 = statistics.median(latencies)
                p95 = statistics.quantiles(latencies, n=20)[18] if len(latencies) >= 20 else max(latencies)
                p99 = statistics.quantiles(latencies, n=100)[98] if len(latencies) >= 100 else max(latencies)
            else:
                avg_latency = p50 = p95 = p99 = 0

            return PerformanceTestResult(
                test_name=test_name,
                total_operations=num_operations,
                successful_operations=successful,
                failed_operations=failed,
                duration_seconds=duration,
                operations_per_second=num_operations / duration if duration > 0 else 0,
                avg_latency_ms=avg_latency,
                min_latency_ms=min(latencies) if latencies else 0,
                max_latency_ms=max(latencies) if latencies else 0,
                p50_latency_ms=p50,
                p95_latency_ms=p95,
                p99_latency_ms=p99,
                memory_usage_mb=monitor_results.get("memory_delta_mb", 0),
                cpu_usage_percent=monitor_results.get("cpu_avg_percent", 0),
                error_rate=failed / num_operations if num_operations > 0 else 0
            )

        except Exception as e:
            logger.error(f"Performance test failed: {e}")
            raise

    def test_concurrent_metrics_access(
        self,
        num_threads: int = 10,
        operations_per_thread: int = 1000
    ) -> PerformanceTestResult:
        """Test thread-safe concurrent metrics access."""
        test_name = "MetricsRegistry.concurrent_access"
        start_time = time.time()
        latencies = []

        monitor = PerformanceMonitor()
        monitor.start()

        def worker(thread_id: int, registry: MetricsRegistry) -> List[float]:
            """Worker thread function."""
            thread_latencies = []
            for i in range(operations_per_thread):
                op_start = time.time()

                try:
                    registry.increment_counter("concurrent_counter", labels={"thread": str(thread_id)})
                    registry.set_gauge("concurrent_gauge", i, labels={"thread": str(thread_id)})
                    registry.observe_histogram("concurrent_histogram", i, labels={"thread": str(thread_id)})

                    op_latency = (time.time() - op_start) * 1000
                    thread_latencies.append(op_latency)

                except Exception as e:
                    logger.debug(f"Worker {thread_id} operation failed: {e}")

            return thread_latencies

        try:
            from tools.monitoring import MetricsRegistry

            registry = MetricsRegistry()

            successful = 0
            failed = 0

            with ThreadPoolExecutor(max_workers=num_threads) as executor:
                futures = []
                for thread_id in range(num_threads):
                    future = executor.submit(worker, thread_id, registry)
                    futures.append(future)

                for future in as_completed(futures):
                    try:
                        thread_latencies = future.result()
                        latencies.extend(thread_latencies)
                        successful += len(thread_latencies)
                    except Exception as e:
                        failed += operations_per_thread
                        logger.error(f"Thread failed: {e}")

            duration = time.time() - start_time
            monitor_results = monitor.stop()

            total_ops = num_threads * operations_per_thread

            # Calculate statistics
            if latencies:
                avg_latency = statistics.mean(latencies)
                p50 = statistics.median(latencies)
                p95 = statistics.quantiles(latencies, n=20)[18] if len(latencies) >= 20 else max(latencies)
                p99 = statistics.quantiles(latencies, n=100)[98] if len(latencies) >= 100 else max(latencies)
            else:
                avg_latency = p50 = p95 = p99 = 0

            return PerformanceTestResult(
                test_name=test_name,
                total_operations=total_ops,
                successful_operations=successful,
                failed_operations=failed,
                duration_seconds=duration,
                operations_per_second=total_ops / duration if duration > 0 else 0,
                avg_latency_ms=avg_latency,
                min_latency_ms=min(latencies) if latencies else 0,
                max_latency_ms=max(latencies) if latencies else 0,
                p50_latency_ms=p50,
                p95_latency_ms=p95,
                p99_latency_ms=p99,
                memory_usage_mb=monitor_results.get("memory_delta_mb", 0),
                cpu_usage_percent=monitor_results.get("cpu_avg_percent", 0),
                error_rate=failed / total_ops if total_ops > 0 else 0,
                metadata={"num_threads": num_threads}
            )

        except Exception as e:
            logger.error(f"Performance test failed: {e}")
            raise


class ErrorHandlerPerformanceTests:
    """Performance tests for ErrorHandler."""

    def test_error_handling_throughput(
        self,
        num_errors: int = 10000
    ) -> PerformanceTestResult:
        """Test error handling throughput."""
        test_name = "ErrorHandler.throughput"
        start_time = time.time()
        latencies = []

        monitor = PerformanceMonitor()
        monitor.start()

        try:
            from tools.error_handler import get_error_handler, NetworkError, APIError, ValidationError

            handler = get_error_handler()

            successful = 0
            failed = 0

            for i in range(num_errors):
                op_start = time.time()

                try:
                    # Create different error types
                    if i % 3 == 0:
                        error = NetworkError(f"Network error {i}")
                    elif i % 3 == 1:
                        error = APIError(f"API error {i}")
                    else:
                        error = ValidationError(f"Validation error {i}")

                    result = handler.handle_error(error, {"iteration": i})

                    op_latency = (time.time() - op_start) * 1000
                    latencies.append(op_latency)
                    successful += 1

                except Exception as e:
                    failed += 1
                    logger.debug(f"Error handling failed: {e}")

            duration = time.time() - start_time
            monitor_results = monitor.stop()

            # Calculate statistics
            if latencies:
                avg_latency = statistics.mean(latencies)
                p50 = statistics.median(latencies)
                p95 = statistics.quantiles(latencies, n=20)[18] if len(latencies) >= 20 else max(latencies)
                p99 = statistics.quantiles(latencies, n=100)[98] if len(latencies) >= 100 else max(latencies)
            else:
                avg_latency = p50 = p95 = p99 = 0

            return PerformanceTestResult(
                test_name=test_name,
                total_operations=num_errors,
                successful_operations=successful,
                failed_operations=failed,
                duration_seconds=duration,
                operations_per_second=num_errors / duration if duration > 0 else 0,
                avg_latency_ms=avg_latency,
                min_latency_ms=min(latencies) if latencies else 0,
                max_latency_ms=max(latencies) if latencies else 0,
                p50_latency_ms=p50,
                p95_latency_ms=p95,
                p99_latency_ms=p99,
                memory_usage_mb=monitor_results.get("memory_delta_mb", 0),
                cpu_usage_percent=monitor_results.get("cpu_avg_percent", 0),
                error_rate=failed / num_errors if num_errors > 0 else 0
            )

        except Exception as e:
            logger.error(f"Performance test failed: {e}")
            raise


class ConfigManagerPerformanceTests:
    """Performance tests for ConfigManager."""

    def test_config_loading_performance(
        self,
        num_loads: int = 1000
    ) -> PerformanceTestResult:
        """Test configuration loading performance."""
        test_name = "ConfigManager.loading_performance"
        start_time = time.time()
        latencies = []

        monitor = PerformanceMonitor()
        monitor.start()

        try:
            from tools.config_manager import ConfigManager

            successful = 0
            failed = 0

            for i in range(num_loads):
                op_start = time.time()

                try:
                    # Create new manager instance each time
                    manager = ConfigManager()
                    config = manager.load_config()

                    op_latency = (time.time() - op_start) * 1000
                    latencies.append(op_latency)
                    successful += 1

                except Exception as e:
                    failed += 1
                    logger.debug(f"Config load failed: {e}")

            duration = time.time() - start_time
            monitor_results = monitor.stop()

            # Calculate statistics
            if latencies:
                avg_latency = statistics.mean(latencies)
                p50 = statistics.median(latencies)
                p95 = statistics.quantiles(latencies, n=20)[18] if len(latencies) >= 20 else max(latencies)
                p99 = statistics.quantiles(latencies, n=100)[98] if len(latencies) >= 100 else max(latencies)
            else:
                avg_latency = p50 = p95 = p99 = 0

            return PerformanceTestResult(
                test_name=test_name,
                total_operations=num_loads,
                successful_operations=successful,
                failed_operations=failed,
                duration_seconds=duration,
                operations_per_second=num_loads / duration if duration > 0 else 0,
                avg_latency_ms=avg_latency,
                min_latency_ms=min(latencies) if latencies else 0,
                max_latency_ms=max(latencies) if latencies else 0,
                p50_latency_ms=p50,
                p95_latency_ms=p95,
                p99_latency_ms=p99,
                memory_usage_mb=monitor_results.get("memory_delta_mb", 0),
                cpu_usage_percent=monitor_results.get("cpu_avg_percent", 0),
                error_rate=failed / num_loads if num_loads > 0 else 0
            )

        except Exception as e:
            logger.error(f"Performance test failed: {e}")
            raise


class LoadTestRunner:
    """Load test runner for comprehensive performance testing."""

    def __init__(self, temp_dir: Optional[Path] = None):
        self.temp_dir = temp_dir or Path(tempfile.mkdtemp())
        self.results: List[PerformanceTestResult] = []

    def run_all_tests(self) -> List[PerformanceTestResult]:
        """Run all performance tests."""
        print("=" * 60)
        print("Running Performance Tests")
        print("=" * 60)

        tests = [
            ("StateManager Persistence", lambda: StateManagerPerformanceTests(self.temp_dir).test_state_persistence_performance()),
            ("Metrics Write", lambda: MetricsRegistryPerformanceTests().test_metrics_write_performance()),
            ("Concurrent Metrics", lambda: MetricsRegistryPerformanceTests().test_concurrent_metrics_access()),
            ("Error Handling Throughput", lambda: ErrorHandlerPerformanceTests().test_error_handling_throughput()),
            ("Config Loading", lambda: ConfigManagerPerformanceTests().test_config_loading_performance()),
        ]

        for test_name, test_func in tests:
            print(f"\nRunning {test_name}...", end=" ")
            sys.stdout.flush()

            try:
                result = test_func()
                self.results.append(result)
                print(f"✓ ({result.operations_per_second:.0f} ops/s, {result.avg_latency_ms:.2f}ms avg)")
            except Exception as e:
                print(f"✗ Failed: {e}")

        print("\n" + "=" * 60)
        print("Performance Test Results")
        print("=" * 60)

        for result in self.results:
            self._print_result(result)

        return self.results

    def _print_result(self, result: PerformanceTestResult) -> None:
        """Print formatted test result."""
        print(f"\n{result.test_name}:")
        print(f"  Operations: {result.total_operations:,}")
        print(f"  Throughput: {result.operations_per_second:,.0f} ops/s")
        print(f"  Latency:")
        print(f"    Avg: {result.avg_latency_ms:.2f}ms")
        print(f"    P50: {result.p50_latency_ms:.2f}ms")
        print(f"    P95: {result.p95_latency_ms:.2f}ms")
        print(f"    P99: {result.p99_latency_ms:.2f}ms")
        print(f"  Error Rate: {result.error_rate:.2%}")
        print(f"  Memory: {result.memory_usage_mb:.2f}MB")
        print(f"  CPU: {result.cpu_usage_percent:.1f}%")

        if result.metadata:
            print(f"  Metadata: {result.metadata}")

    def export_results(self, output_path: Path) -> None:
        """Export test results to JSON."""
        output_data = [
            {
                "test_name": r.test_name,
                "total_operations": r.total_operations,
                "successful_operations": r.successful_operations,
                "failed_operations": r.failed_operations,
                "duration_seconds": r.duration_seconds,
                "operations_per_second": r.operations_per_second,
                "avg_latency_ms": r.avg_latency_ms,
                "min_latency_ms": r.min_latency_ms,
                "max_latency_ms": r.max_latency_ms,
                "p50_latency_ms": r.p50_latency_ms,
                "p95_latency_ms": r.p95_latency_ms,
                "p99_latency_ms": r.p99_latency_ms,
                "memory_usage_mb": r.memory_usage_mb,
                "cpu_usage_percent": r.cpu_usage_percent,
                "error_rate": r.error_rate,
                "metadata": r.metadata
            }
            for r in self.results
        ]

        with open(output_path, "w") as f:
            json.dump(output_data, f, indent=2)

        print(f"\nResults exported to: {output_path}")

    def generate_report(self) -> str:
        """Generate performance test report."""
        lines = [
            "# Performance Test Report",
            f"Generated: {datetime.now(timezone.utc).isoformat()}",
            "",
            "## Summary",
            f"Total Tests: {len(self.results)}",
            "",
            "## Results",
            ""
        ]

        for result in self.results:
            lines.extend([
                f"### {result.test_name}",
                f"- **Throughput:** {result.operations_per_second:,.0f} ops/s",
                f"- **Avg Latency:** {result.avg_latency_ms:.2f}ms",
                f"- **P95 Latency:** {result.p95_latency_ms:.2f}ms",
                f"- **Error Rate:** {result.error_rate:.2%}",
                f"- **Memory Usage:** {result.memory_usage_mb:.2f}MB",
                ""
            ])

        return "\n".join(lines)


def main():
    """Main entry point for performance tests."""
    import argparse

    parser = argparse.ArgumentParser(description="Performance tests")
    parser.add_argument("--output", type=str, help="Output JSON file")
    parser.add_argument("--report", type=str, help="Generate report file")
    parser.add_argument("--quick", action="store_true", help="Run quick tests (fewer operations)")

    args = parser.parse_args()

    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='[%(asctime)s] [%(levelname)-7s] %(message)s'
    )

    # Run tests
    runner = LoadTestRunner()
    results = runner.run_all_tests()

    # Export results if requested
    if args.output:
        runner.export_results(Path(args.output))

    # Generate report if requested
    if args.report:
        report = runner.generate_report()
        with open(args.report, "w") as f:
            f.write(report)
        print(f"\nReport generated: {args.report}")

    # Check if all tests passed basic thresholds
    failed = False
    for result in results:
        if result.error_rate > 0.01:  # More than 1% errors
            print(f"\n⚠️  {result.test_name} has high error rate: {result.error_rate:.2%}")
            failed = True
        if result.operations_per_second < 100:  # Less than 100 ops/s
            print(f"\n⚠️  {result.test_name} has low throughput: {result.operations_per_second:.0f} ops/s")
            failed = True

    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
