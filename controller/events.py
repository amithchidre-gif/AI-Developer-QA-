"""
Event schema for AI Project Controller CLI tool.

This module defines the event types and data structures used for
streaming project execution events in JSON Lines format.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Union
from enum import Enum


class EventType(Enum):
    """Enumeration of all possible event types."""
    PROJECT_STARTED = "project_started"
    PROJECT_COMPLETED = "project_completed"
    PROJECT_FAILED = "project_failed"
    PHASE_STARTED = "phase_started"
    PHASE_COMPLETED = "phase_completed"
    PHASE_FAILED = "phase_failed"
    TASK_STARTED = "task_started"
    TASK_COMPLETED = "task_completed"
    TASK_FAILED = "task_failed"
    TASK_FIXING = "task_fixing"
    TEST_STARTED = "test_started"
    TEST_COMPLETED = "test_completed"
    TEST_FAILED = "test_failed"
    PROGRESS_UPDATE = "progress_update"


@dataclass
class BaseEvent:
    """Base event with common fields."""
    event_type: str
    timestamp: str
    project_id: str

    def __post_init__(self):
        """Validate timestamp format."""
        try:
            datetime.fromisoformat(self.timestamp.replace('Z', '+00:00'))
        except ValueError:
            raise ValueError(f"Invalid timestamp format: {self.timestamp}")


@dataclass
class ProjectStartedEvent(BaseEvent):
    """Event emitted when a project execution begins."""
    event_type: str = field(default=EventType.PROJECT_STARTED.value, init=False)
    project_name: str
    total_phases: int
    total_tasks: int


@dataclass
class ProjectCompletedEvent(BaseEvent):
    """Event emitted when a project execution completes successfully."""
    event_type: str = field(default=EventType.PROJECT_COMPLETED.value, init=False)
    duration_seconds: float
    final_status: str = "success"


@dataclass
class ProjectFailedEvent(BaseEvent):
    """Event emitted when a project execution fails."""
    event_type: str = field(default=EventType.PROJECT_FAILED.value, init=False)
    error_message: str
    failed_at_phase: Optional[str] = None
    failed_at_task: Optional[str] = None


@dataclass
class PhaseStartedEvent(BaseEvent):
    """Event emitted when a phase execution begins."""
    event_type: str = field(default=EventType.PHASE_STARTED.value, init=False)
    phase_id: str
    phase_name: str
    phase_index: int  # 1-based
    total_phases: int


@dataclass
class PhaseCompletedEvent(BaseEvent):
    """Event emitted when a phase execution completes successfully."""
    event_type: str = field(default=EventType.PHASE_COMPLETED.value, init=False)
    phase_id: str
    duration_seconds: float


@dataclass
class PhaseFailedEvent(BaseEvent):
    """Event emitted when a phase execution fails."""
    event_type: str = field(default=EventType.PHASE_FAILED.value, init=False)
    phase_id: str
    error_message: str


@dataclass
class TaskStartedEvent(BaseEvent):
    """Event emitted when a task execution begins."""
    event_type: str = field(default=EventType.TASK_STARTED.value, init=False)
    task_id: str
    task_name: str
    phase_id: str
    assigned_agent: str
    complexity: str  # "simple", "medium", "complex"


@dataclass
class TaskCompletedEvent(BaseEvent):
    """Event emitted when a task execution completes successfully."""
    event_type: str = field(default=EventType.TASK_COMPLETED.value, init=False)
    task_id: str
    duration_seconds: float
    files_created: List[str] = field(default_factory=list)


@dataclass
class TaskFailedEvent(BaseEvent):
    """Event emitted when a task execution fails."""
    event_type: str = field(default=EventType.TASK_FAILED.value, init=False)
    task_id: str
    error_message: str
    attempt_number: int
    max_attempts: int


@dataclass
class TaskFixingEvent(BaseEvent):
    """Event emitted when a task is being automatically fixed."""
    event_type: str = field(default=EventType.TASK_FIXING.value, init=False)
    task_id: str
    attempt_number: int
    fix_strategy: str


@dataclass
class TestStartedEvent(BaseEvent):
    """Event emitted when a test execution begins."""
    event_type: str = field(default=EventType.TEST_STARTED.value, init=False)
    test_id: str
    test_name: str
    phase_id: str


@dataclass
class TestCompletedEvent(BaseEvent):
    """Event emitted when a test execution completes."""
    event_type: str = field(default=EventType.TEST_COMPLETED.value, init=False)
    test_id: str
    passed: bool
    duration_seconds: float
    report_path: Optional[str] = None


@dataclass
class TestFailedEvent(BaseEvent):
    """Event emitted when a test execution fails."""
    event_type: str = field(default=EventType.TEST_FAILED.value, init=False)
    test_id: str
    error_message: str


@dataclass
class ProgressUpdateEvent(BaseEvent):
    """Event emitted periodically to show overall progress."""
    event_type: str = field(default=EventType.PROGRESS_UPDATE.value, init=False)
    current_phase: Optional[str] = None
    current_task: Optional[str] = None
    tasks_completed: int = 0
    tasks_total: int = 0
    tests_passed: int = 0
    tests_failed: int = 0
    percent_complete: float = 0.0


# Union type for all event types
Event = Union[
    ProjectStartedEvent,
    ProjectCompletedEvent,
    ProjectFailedEvent,
    PhaseStartedEvent,
    PhaseCompletedEvent,
    PhaseFailedEvent,
    TaskStartedEvent,
    TaskCompletedEvent,
    TaskFailedEvent,
    TaskFixingEvent,
    TestStartedEvent,
    TestCompletedEvent,
    TestFailedEvent,
    ProgressUpdateEvent,
]


class EventEmitter:
    """Helper class for emitting events in JSON Lines format."""

    def __init__(self, project_id: str):
        self.project_id = project_id

    def _get_timestamp(self) -> str:
        """Get current timestamp in ISO 8601 format."""
        return datetime.utcnow().isoformat() + 'Z'

    def emit(self, event: BaseEvent) -> str:
        """Convert event to JSON Lines format string."""
        import json

        # Ensure the event has the correct project_id
        event.project_id = self.project_id
        event.timestamp = self._get_timestamp()

        return json.dumps(event.__dict__, separators=(',', ':')) + '\n'

    def project_started(self, project_name: str, total_phases: int, total_tasks: int) -> str:
        return self.emit(ProjectStartedEvent(
            event_type="", timestamp="", project_id="",  # Will be set by emit()
            project_name=project_name,
            total_phases=total_phases,
            total_tasks=total_tasks
        ))

    def project_completed(self, duration_seconds: float) -> str:
        return self.emit(ProjectCompletedEvent(
            event_type="", timestamp="", project_id="",
            duration_seconds=duration_seconds
        ))

    def project_failed(self, error_message: str, failed_at_phase: Optional[str] = None,
                      failed_at_task: Optional[str] = None) -> str:
        return self.emit(ProjectFailedEvent(
            event_type="", timestamp="", project_id="",
            error_message=error_message,
            failed_at_phase=failed_at_phase,
            failed_at_task=failed_at_task
        ))

    def phase_started(self, phase_id: str, phase_name: str, phase_index: int, total_phases: int) -> str:
        return self.emit(PhaseStartedEvent(
            event_type="", timestamp="", project_id="",
            phase_id=phase_id,
            phase_name=phase_name,
            phase_index=phase_index,
            total_phases=total_phases
        ))

    def phase_completed(self, phase_id: str, duration_seconds: float) -> str:
        return self.emit(PhaseCompletedEvent(
            event_type="", timestamp="", project_id="",
            phase_id=phase_id,
            duration_seconds=duration_seconds
        ))

    def task_started(self, task_id: str, task_name: str, phase_id: str,
                    assigned_agent: str, complexity: str) -> str:
        return self.emit(TaskStartedEvent(
            event_type="", timestamp="", project_id="",
            task_id=task_id,
            task_name=task_name,
            phase_id=phase_id,
            assigned_agent=assigned_agent,
            complexity=complexity
        ))

    def task_completed(self, task_id: str, duration_seconds: float, files_created: List[str] = None) -> str:
        return self.emit(TaskCompletedEvent(
            event_type="", timestamp="", project_id="",
            task_id=task_id,
            duration_seconds=duration_seconds,
            files_created=files_created or []
        ))

    def task_failed(self, task_id: str, error_message: str, attempt_number: int, max_attempts: int) -> str:
        return self.emit(TaskFailedEvent(
            event_type="", timestamp="", project_id="",
            task_id=task_id,
            error_message=error_message,
            attempt_number=attempt_number,
            max_attempts=max_attempts
        ))

    def progress_update(self, tasks_completed: int, tasks_total: int, percent_complete: float,
                       current_phase: Optional[str] = None, current_task: Optional[str] = None,
                       tests_passed: int = 0, tests_failed: int = 0) -> str:
        return self.emit(ProgressUpdateEvent(
            event_type="", timestamp="", project_id="",
            current_phase=current_phase,
            current_task=current_task,
            tasks_completed=tasks_completed,
            tasks_total=tasks_total,
            tests_passed=tests_passed,
            tests_failed=tests_failed,
            percent_complete=percent_complete
        ))