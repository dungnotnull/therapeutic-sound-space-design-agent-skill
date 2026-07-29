"""
state_manager.py — Production-grade state management for therapeutic-sound-space-design
Provides state persistence, recovery, context budget management, and serialization.
Implements session state lifecycle with comprehensive error handling and monitoring.
"""

import json
import logging
import os
import threading
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Optional, Dict, List
import hashlib
import uuid

logger = logging.getLogger(__name__)


class DegradationLevel(Enum):
    """Degradation levels for graceful failure handling."""
    FULL = 0  # All primary sources reachable; all inputs present
    SOME_SECONDARY = 1  # Some primary sources unreachable
    CACHED_ONLY = 2  # Most live sources unreachable
    DATA_MISSING = 3  # Critical input variable missing
    CRITICAL = 4  # All sources AND knowledge base fail


class GateStatus(Enum):
    """Quality gate execution status."""
    PASSED = "passed"
    FAILED_WITH_LIMITATION = "failed_with_limitation"
    FAILED_BLOCKED = "failed_blocked"
    SKIPPED = "skipped"


@dataclass
class SessionState:
    """Production-grade session state object with comprehensive tracking."""
    # Session metadata
    session_id: str
    start_time: str
    lang: str = "en"
    degradation_level: int = 0
    last_updated: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    # Execution tracking
    steps_completed: List[str] = field(default_factory=list)
    errors_encountered: List[Dict[str, Any]] = field(default_factory=list)
    retry_counts: Dict[str, int] = field(default_factory=dict)
    gate_results: Dict[str, Dict[str, Any]] = field(default_factory=dict)

    # Context budget management
    token_budget: Dict[str, int] = field(default_factory=lambda: {
        "total_tokens": 200000,
        "used_tokens": 0,
        "remaining_tokens": 200000
    })

    # Requirements phase
    requirements: Dict[str, Any] = field(default_factory=dict)

    # Evidence collection phase
    evidence_bundle: Dict[str, Any] = field(default_factory=dict)

    # Core analysis phase
    core_design: Dict[str, Any] = field(default_factory=dict)

    # Knowledge evidence phase
    knowledge_evidence: Dict[str, Any] = field(default_factory=dict)

    # Advisory phase
    advisory: Dict[str, Any] = field(default_factory=dict)

    # Output tracking
    output_sections: Dict[str, bool] = field(default_factory=dict)
    final_report: Optional[str] = None


class StateManager:
    """
    Production-grade state management with persistence, recovery, and budget management.
    Thread-safe implementation with comprehensive error handling.
    """

    def __init__(self, state_dir: Optional[Path] = None):
        """
        Initialize state manager.

        Args:
            state_dir: Directory for state persistence (default: project_root/.state)
        """
        if state_dir is None:
            # Default to project_root/.state
            project_root = Path(__file__).resolve().parent.parent
            state_dir = project_root / ".state"

        self.state_dir = Path(state_dir)
        self.state_dir.mkdir(exist_ok=True)

        self._lock = threading.RLock()
        self._current_state: Optional[SessionState] = None
        self._state_history: List[SessionState] = []

        # Configure logging
        self._setup_logging()

        logger.info(f"StateManager initialized with state directory: {self.state_dir}")

    def _setup_logging(self) -> None:
        """Configure structured logging for state operations."""
        log_file = self.state_dir / "state_manager.log"
        handler = logging.FileHandler(log_file, encoding="utf-8")
        handler.setFormatter(logging.Formatter(
            "[%(asctime)s] [%(levelname)-7s] [%(name)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        ))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)

    def create_session(
        self,
        lang: str = "en",
        session_id: Optional[str] = None
    ) -> SessionState:
        """
        Create a new session state.

        Args:
            lang: Language code (en/vi)
            session_id: Optional custom session ID

        Returns:
            New SessionState instance
        """
        if session_id is None:
            session_id = f"tsd-{int(time.time())}-{uuid.uuid4().hex[:8]}"

        state = SessionState(
            session_id=session_id,
            start_time=datetime.now(timezone.utc).isoformat(),
            lang=lang,
            degradation_level=DegradationLevel.FULL.value
        )

        with self._lock:
            self._current_state = state
            self._state_history.append(state)

        logger.info(f"Created new session: {session_id}")
        return state

    def get_state(self) -> Optional[SessionState]:
        """Get current session state."""
        with self._lock:
            return self._current_state

    def update_state(self, updates: Dict[str, Any]) -> None:
        """
        Update current state with new values.

        Args:
            updates: Dictionary of fields to update
        """
        with self._lock:
            if self._current_state is None:
                raise RuntimeError("No active session. Call create_session() first.")

            state = self._current_state

            # Update top-level fields
            for key, value in updates.items():
                if hasattr(state, key):
                    setattr(state, key, value)
                else:
                    logger.warning(f"Unknown state field: {key}")

            # Update timestamp
            state.last_updated = datetime.now(timezone.utc).isoformat()

            logger.debug(f"Updated state with {len(updates)} fields")

    def record_step(self, step_name: str, status: str = "completed") -> None:
        """
        Record a step execution.

        Args:
            step_name: Name of the step
            status: Status (completed/failed/skipped)
        """
        with self._lock:
            if self._current_state is None:
                return

            if status == "completed" and step_name not in self._current_state.steps_completed:
                self._current_state.steps_completed.append(step_name)

            self._current_state.last_updated = datetime.now(timezone.utc).isoformat()

        logger.info(f"Step recorded: {step_name} - {status}")

    def record_error(
        self,
        error_type: str,
        message: str,
        severity: str = "error",
        context: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Record an error encountered during execution.

        Args:
            error_type: Type of error
            message: Error message
            severity: Severity level (error/warning/info)
            context: Additional context information
        """
        with self._lock:
            if self._current_state is None:
                return

            error_record = {
                "type": error_type,
                "message": message,
                "severity": severity,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "context": context or {}
            }

            self._current_state.errors_encountered.append(error_record)
            self._current_state.last_updated = datetime.now(timezone.utc).isoformat()

        logger.error(f"Error recorded: {error_type} - {message}")

    def increment_retry(self, operation: str, max_retries: int = 3) -> int:
        """
        Increment retry counter for an operation.

        Args:
            operation: Operation name
            max_retries: Maximum allowed retries

        Returns:
            Current retry count
        """
        with self._lock:
            if self._current_state is None:
                return 0

            current = self._current_state.retry_counts.get(operation, 0)
            current += 1
            self._current_state.retry_counts[operation] = current

            self._current_state.last_updated = datetime.now(timezone.utc).isoformat()

        logger.info(f"Retry incremented: {operation} - attempt {current}/{max_retries}")

        if current > max_retries:
            logger.error(f"Max retries exceeded for {operation}")

        return current

    def record_gate_result(
        self,
        gate_id: str,
        status: GateStatus,
        notes: str = "",
        retry_count: int = 0
    ) -> None:
        """
        Record quality gate execution result.

        Args:
            gate_id: Gate identifier (U1-U6, G1-G4)
            status: Gate status
            notes: Additional notes
            retry_count: Number of retries attempted
        """
        with self._lock:
            if self._current_state is None:
                return

            self._current_state.gate_results[gate_id] = {
                "status": status.value,
                "notes": notes,
                "retry_count": retry_count,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }

            self._current_state.last_updated = datetime.now(timezone.utc).isoformat()

        logger.info(f"Gate result recorded: {gate_id} - {status.value}")

    def track_token_usage(self, tokens_used: int) -> bool:
        """
        Track token usage against budget.

        Args:
            tokens_used: Number of tokens used in operation

        Returns:
            True if within budget, False if exceeded
        """
        with self._lock:
            if self._current_state is None:
                return True

            state = self._current_state
            state.token_budget["used_tokens"] += tokens_used
            state.token_budget["remaining_tokens"] = (
                state.token_budget["total_tokens"] - state.token_budget["used_tokens"]
            )

            within_budget = state.token_budget["remaining_tokens"] >= 0
            state.last_updated = datetime.now(timezone.utc).isoformat()

        logger.info(f"Token usage: {tokens_used} tokens, remaining: {state.token_budget['remaining_tokens']}")

        if not within_budget:
            logger.warning("Token budget exceeded!")

        return within_budget

    def set_degradation_level(self, level: DegradationLevel) -> None:
        """
        Set degradation level for the session.

        Args:
            level: New degradation level
        """
        with self._lock:
            if self._current_state is None:
                return

            old_level = self._current_state.degradation_level
            self._current_state.degradation_level = level.value
            self._current_state.last_updated = datetime.now(timezone.utc).isoformat()

        logger.info(f"Degradation level: {old_level} -> {level.value}")

    def persist_state(self, session_id: Optional[str] = None) -> Path:
        """
        Persist current state to disk.

        Args:
            session_id: Optional session ID (uses current if not specified)

        Returns:
            Path to persisted state file
        """
        with self._lock:
            if self._current_state is None:
                raise RuntimeError("No active session to persist")

            state = self._current_state
            sid = session_id or state.session_id

            # Create state filename
            state_hash = hashlib.sha256(sid.encode()).hexdigest()[:16]
            filename = f"state_{sid}_{state_hash}.json"
            filepath = self.state_dir / filename

            # Serialize state
            state_data = asdict(state)

            # Write to file
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(state_data, f, indent=2, ensure_ascii=False)

        logger.info(f"State persisted to: {filepath}")
        return filepath

    def load_state(self, session_id: str) -> Optional[SessionState]:
        """
        Load state from disk.

        Args:
            session_id: Session ID to load

        Returns:
            Loaded SessionState or None if not found
        """
        # Find state file
        state_files = list(self.state_dir.glob(f"state_{session_id}_*.json"))

        if not state_files:
            logger.warning(f"No state file found for session: {session_id}")
            return None

        # Use most recent file
        filepath = max(state_files, key=lambda p: p.stat().st_mtime)

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                state_data = json.load(f)

            # Reconstruct SessionState
            state = SessionState(**state_data)

            with self._lock:
                self._current_state = state
                if state not in self._state_history:
                    self._state_history.append(state)

            logger.info(f"State loaded from: {filepath}")
            return state

        except Exception as e:
            logger.error(f"Failed to load state: {e}")
            return None

    def cleanup_old_states(self, max_age_hours: int = 24) -> int:
        """
        Clean up old state files.

        Args:
            max_age_hours: Maximum age in hours to keep

        Returns:
            Number of files cleaned up
        """
        cutoff_time = time.time() - (max_age_hours * 3600)
        cleaned = 0

        for filepath in self.state_dir.glob("state_*.json"):
            if filepath.stat().st_mtime < cutoff_time:
                try:
                    filepath.unlink()
                    cleaned += 1
                    logger.info(f"Cleaned up old state: {filepath}")
                except Exception as e:
                    logger.warning(f"Failed to cleanup {filepath}: {e}")

        logger.info(f"Cleanup complete: {cleaned} files removed")
        return cleaned

    def get_state_summary(self) -> Dict[str, Any]:
        """
        Get summary of current state.

        Returns:
            Dictionary with state summary
        """
        with self._lock:
            if self._current_state is None:
                return {"status": "no_active_session"}

            state = self._current_state
            return {
                "session_id": state.session_id,
                "lang": state.lang,
                "degradation_level": state.degradation_level,
                "steps_completed": len(state.steps_completed),
                "errors_count": len(state.errors_encountered),
                "gates_passed": sum(
                    1 for g in state.gate_results.values()
                    if g["status"] == GateStatus.PASSED.value
                ),
                "token_usage": {
                    "used": state.token_budget["used_tokens"],
                    "remaining": state.token_budget["remaining_tokens"],
                    "percentage": (
                        state.token_budget["used_tokens"] / state.token_budget["total_tokens"] * 100
                        if state.token_budget["total_tokens"] > 0 else 0
                    )
                },
                "uptime_seconds": (
                    datetime.now(timezone.utc).timestamp() -
                    datetime.fromisoformat(state.start_time).timestamp()
                    if state.start_time else 0
                )
            }


def create_state_manager(state_dir: Optional[Path] = None) -> StateManager:
    """
    Factory function to create a StateManager instance.

    Args:
        state_dir: Optional state directory path

    Returns:
        New StateManager instance
    """
    return StateManager(state_dir)


# CLI interface
def main():
    """CLI interface for state management operations."""
    import argparse

    parser = argparse.ArgumentParser(description="State management CLI")
    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # Cleanup command
    cleanup_parser = subparsers.add_parser("cleanup", help="Clean up old state files")
    cleanup_parser.add_argument("--max-age", type=int, default=24,
                              help="Maximum age in hours (default: 24)")

    # Summary command
    summary_parser = subparsers.add_parser("summary", help="Get state summary")
    summary_parser.add_argument("--session-id", type=str,
                               help="Session ID (uses current if not specified)")

    args = parser.parse_args()

    manager = create_state_manager()

    if args.command == "cleanup":
        cleaned = manager.cleanup_old_states(args.max_age)
        print(f"Cleaned up {cleaned} old state files")

    elif args.command == "summary":
        if args.session_id:
            manager.load_state(args.session_id)
        summary = manager.get_state_summary()
        print(json.dumps(summary, indent=2))

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
