"""
State management system for the project controller.

Provides thread-safe, atomic state persistence with backup and error tracking.
"""

import json
import os
import shutil
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from contextlib import contextmanager

from .types import (
    ProjectState, PhaseState, TaskState, TestState, FixTask,
    TaskStatus, PhaseStatus, ProjectStatus, ErrorRecord
)
from .schema import ProjectPlan, Task, Test


class StateManager:
    """
    Manages the persistent state of project execution.

    Provides thread-safe operations with atomic writes, automatic backups,
    and comprehensive error tracking.
    """

    def __init__(self, state_dir: str = "state"):
        """
        Initialize the state manager.

        Args:
            state_dir: Directory to store state files
        """
        self.state_dir = Path(state_dir)
        self.state_dir.mkdir(exist_ok=True)
        print(f"DEBUG: StateManager initialized with state_dir: {self.state_dir}")

    @contextmanager
    def _file_lock(self, file_path: Path):
        """
        Simple file-based locking mechanism for thread safety.

        Note: On Windows, this provides basic protection but not full POSIX locks.
        For production use, consider using a proper locking library.
        """
        lock_file = file_path.with_suffix('.lock')
        try:
            # Try to create lock file
            lock_file.touch(exist_ok=False)
            yield
        finally:
            # Clean up lock file
            lock_file.unlink(missing_ok=True)

    def _atomic_write(self, data: Dict[str, Any], file_path: Path) -> None:
        """
        Write data atomically by writing to temp file first, then renaming.

        Args:
            data: Data to write as JSON
            file_path: Target file path
        """
        # Create backup if file exists
        if file_path.exists():
            backup_path = file_path.with_suffix('.backup')
            shutil.copy2(file_path, backup_path)

        # Write to temporary file first
        with tempfile.NamedTemporaryFile(
            mode='w',
            dir=file_path.parent,
            suffix='.tmp',
            delete=False
        ) as tmp_file:
            json.dump(data, tmp_file, indent=2, default=str)
            tmp_path = Path(tmp_file.name)

        # Atomic rename
        tmp_path.replace(file_path)

    def load_state(self, state_path: str) -> ProjectState:
        """
        Load project state from a JSON file.

        Args:
            state_path: Path to the state file (relative to state_dir or absolute)

        Returns:
            ProjectState: The loaded project state

        Raises:
            FileNotFoundError: If state file doesn't exist
            ValueError: If JSON is invalid or doesn't match schema
        """
        file_path = self._validate_path(state_path)

        with self._file_lock(file_path):
            if not file_path.exists():
                raise FileNotFoundError(f"State file not found: {file_path}")

            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Parse datetime strings back to datetime objects
            data = self._parse_datetimes(data)

            return ProjectState.model_validate(data)

    def save_state(self, state: ProjectState, state_path: str) -> None:
        """
        Save project state to a JSON file atomically.

        Args:
            state: The project state to save
            state_path: Path to save to (relative to state_dir or absolute)
        """
        file_path = self._validate_path(state_path)
        data = state.model_dump()

        with self._file_lock(file_path):
            self._atomic_write(data, file_path)

    def initialize_state(self, project_plan: ProjectPlan) -> ProjectState:
        """
        Initialize a new project state from a project plan.

        Args:
            project_plan: The project plan to initialize from

        Returns:
            ProjectState: Initialized project state
        """
        phases = {}

        for phase in project_plan.phases:
            tasks = {}
            tests = {}

            for task in phase.tasks:
                tasks[task.id] = TaskState(
                    status=TaskStatus.PENDING,
                    attempts=0,
                    errors=[]
                )

            for test in phase.tests:
                tests[test.id] = TestState(
                    status="PENDING",
                    passed=False
                )

            phases[phase.id] = PhaseState(
                status=PhaseStatus.PENDING,
                tasks=tasks,
                tests=tests
            )

        return ProjectState(
            project_id=project_plan.project.name,
            plan_path=None,  # Will be set by caller
            current_phase=None,
            status=ProjectStatus.PENDING,
            started_at=datetime.now(),
            phases=phases
        )

    def get_task_status(self, phase_id: str, task_id: str, state: ProjectState) -> str:
        """
        Get the status of a specific task.

        Args:
            phase_id: ID of the phase
            task_id: ID of the task
            state: Current project state

        Returns:
            str: Task status
        """
        if phase_id not in state.phases or task_id not in state.phases[phase_id].tasks:
            return TaskStatus.PENDING.value

        return state.phases[phase_id].tasks[task_id].status.value

    def update_task_status(
        self,
        phase_id: str,
        task_id: str,
        status: TaskStatus,
        state: ProjectState,
        error: Optional[str] = None
    ) -> ProjectState:
        """
        Update the status of a task and record timestamps/errors.

        Args:
            phase_id: ID of the phase
            task_id: ID of the task
            status: New task status
            state: Current project state
            error: Optional error message if status is ERROR

        Returns:
            ProjectState: Updated project state
        """
        # Create a copy of the state for immutability
        state_dict = state.model_dump()
        phase_dict = state_dict['phases'].setdefault(phase_id, {
            'status': PhaseStatus.IN_PROGRESS.value,
            'tasks': {}
        })
        task_dict = phase_dict['tasks'].setdefault(task_id, {})

        now = datetime.now()

        # Update status
        task_dict['status'] = status.value

        # Handle timestamps
        if status == TaskStatus.IN_PROGRESS and not task_dict.get('started_at'):
            task_dict['started_at'] = now.isoformat()
        elif status in [TaskStatus.DONE, TaskStatus.ERROR] and not task_dict.get('completed_at'):
            task_dict['completed_at'] = now.isoformat()

        # Handle errors
        if error:
            error_record = {
                'timestamp': now.isoformat(),
                'error_message': error,
                'error_details': None
            }
            task_dict.setdefault('errors', []).append(error_record)

        task_dict['attempts'] = task_dict.get('attempts', 0) + 1

        return ProjectState.model_validate(state_dict)

    def get_phase_status(self, phase_id: str, state: ProjectState) -> str:
        """
        Get the status of a specific phase.

        Args:
            phase_id: ID of the phase
            state: Current project state

        Returns:
            str: Phase status
        """
        if phase_id not in state.phases:
            return PhaseStatus.PENDING.value

        return state.phases[phase_id].status.value

    def update_phase_status(
        self,
        phase_id: str,
        status: PhaseStatus,
        state: ProjectState
    ) -> ProjectState:
        """
        Update the status of a phase and record timestamps.

        Args:
            phase_id: ID of the phase
            status: New phase status
            state: Current project state

        Returns:
            ProjectState: Updated project state
        """
        state_dict = state.model_dump()
        phase_dict = state_dict['phases'].setdefault(phase_id, {})

        now = datetime.now()

        phase_dict['status'] = status.value

        if status == PhaseStatus.IN_PROGRESS and not phase_dict.get('started_at'):
            phase_dict['started_at'] = now.isoformat()
            state_dict['current_phase'] = phase_id
        elif status in [PhaseStatus.DONE, PhaseStatus.ERROR] and not phase_dict.get('completed_at'):
            phase_dict['completed_at'] = now.isoformat()

        return ProjectState.model_validate(state_dict)

    def get_next_pending_task(self, phase_id: str, state: ProjectState) -> Optional[Task]:
        """
        Get the next pending task in a phase that can be executed.

        Args:
            phase_id: ID of the phase
            state: Current project state

        Returns:
            Optional[Task]: Next pending task, or None if no pending tasks
        """
        # This would need access to the project plan to get Task objects
        # For now, return None as this requires integration with the plan
        return None

    def is_phase_complete(self, phase_id: str, state: ProjectState) -> bool:
        """
        Check if a phase is complete (all tasks done and tests passed).

        Args:
            phase_id: ID of the phase
            state: Current project state

        Returns:
            bool: True if phase is complete
        """
        if phase_id not in state.phases:
            return False

        phase = state.phases[phase_id]

        # Check if all tasks are done
        for task in phase.tasks.values():
            if task.status != TaskStatus.DONE:
                return False

        # Check if all tests passed (if any tests exist)
        for test in phase.tests.values():
            if not test.passed:
                return False

        return True

    def get_failed_tasks(self, phase_id: str, state: ProjectState) -> List[str]:
        """
        Get list of task IDs that have failed in a phase.

        Args:
            phase_id: ID of the phase
            state: Current project state

        Returns:
            List[str]: List of failed task IDs
        """
        if phase_id not in state.phases:
            return []

        phase = state.phases[phase_id]
        return [
            task_id for task_id, task in phase.tasks.items()
            if task.status == TaskStatus.ERROR
        ]

    def record_test_result(
        self,
        phase_id: str,
        test_id: str,
        passed: bool,
        report_path: Optional[str],
        state: ProjectState
    ) -> ProjectState:
        """
        Record the result of a test execution.

        Args:
            phase_id: ID of the phase
            test_id: ID of the test
            passed: Whether the test passed
            report_path: Path to the test report file
            state: Current project state

        Returns:
            ProjectState: Updated project state
        """
        state_dict = state.model_dump()
        phase_dict = state_dict['phases'].setdefault(phase_id, {'tests': {}})
        test_dict = phase_dict['tests'].setdefault(test_id, {})

        now = datetime.now()

        test_dict['status'] = 'PASSED' if passed else 'FAILED'
        test_dict['last_run'] = now.isoformat()
        test_dict['passed'] = passed
        if report_path:
            test_dict['report_path'] = report_path

        return ProjectState.model_validate(state_dict)

    def create_fix_task(
        self,
        phase_id: str,
        test_id: str,
        error_message: str,
        assigned_agent: str,
        assigned_model: str,
        state: ProjectState
    ) -> tuple[str, ProjectState]:
        """
        Create a fix task for a failed test.

        Args:
            phase_id: ID of the phase where the test failed
            test_id: ID of the failed test
            error_message: Error message from the test failure
            assigned_agent: Agent to assign the fix task to
            assigned_model: Model to assign the fix task to
            state: Current project state

        Returns:
            tuple: (fix_task_id, updated_state)
        """
        fix_task_id = f"fix-{phase_id}-{test_id}-{len(state.fix_tasks)}"

        fix_task = FixTask(
            id=fix_task_id,
            name=f"Fix failed test: {test_id}",
            description=f"Fix the failing test '{test_id}' in phase '{phase_id}'. Error: {error_message}",
            phase_id=phase_id,
            test_id=test_id,
            error_message=error_message,
            assigned_agent=assigned_agent,
            assigned_model=assigned_model,
            created_at=datetime.now()
        )

        state_dict = state.model_dump()
        state_dict['fix_tasks'][fix_task_id] = fix_task.model_dump()
        updated_state = ProjectState.model_validate(state_dict)

        return fix_task_id, updated_state

    def update_fix_task_status(
        self,
        fix_task_id: str,
        status: TaskStatus,
        state: ProjectState
    ) -> ProjectState:
        """
        Update the status of a fix task.

        Args:
            fix_task_id: ID of the fix task
            status: New status for the fix task
            state: Current project state

        Returns:
            ProjectState: Updated project state
        """
        state_dict = state.model_dump()
        if fix_task_id in state_dict['fix_tasks']:
            fix_task_dict = state_dict['fix_tasks'][fix_task_id]
            fix_task_dict['status'] = status.value

            now = datetime.now()
            if status == TaskStatus.IN_PROGRESS and not fix_task_dict.get('started_at'):
                fix_task_dict['started_at'] = now.isoformat()
            elif status in [TaskStatus.DONE, TaskStatus.ERROR] and not fix_task_dict.get('completed_at'):
                fix_task_dict['completed_at'] = now.isoformat()

            return ProjectState.model_validate(state_dict)
        else:
            return state

    def record_fix_task_error(
        self,
        fix_task_id: str,
        error_message: str,
        error_details: Optional[Dict[str, Any]],
        state: ProjectState
    ) -> ProjectState:
        """
        Record an error for a fix task.

        Args:
            fix_task_id: ID of the fix task
            error_message: Error message
            error_details: Additional error details
            state: Current project state

        Returns:
            ProjectState: Updated project state
        """
        state_dict = state.model_dump()
        if fix_task_id in state_dict['fix_tasks']:
            fix_task_dict = state_dict['fix_tasks'][fix_task_id]
            error_record = {
                'timestamp': datetime.now().isoformat(),
                'error_message': error_message,
                'error_details': error_details or {}
            }
            fix_task_dict['errors'].append(error_record)
            fix_task_dict['attempts'] = fix_task_dict.get('attempts', 0) + 1

            return ProjectState.model_validate(state_dict)
        else:
            return state

    def _resolve_path(self, state_path: str) -> Path:
        """
        Resolve a state path to an absolute Path object.

        Args:
            state_path: State file path

        Returns:
            Path: Resolved absolute path
        """
        path = Path(state_path)
        if not path.is_absolute():
            path = self.state_dir / path
        return path

    def _validate_path(self, state_path: str) -> Path:
        """
        Validate and resolve a state path safely.

        Args:
            state_path: State file path

        Returns:
            Path: Validated path within allowed directory

        Raises:
            ValueError: If path is outside allowed directory or contains dangerous elements
        """
        # Reject paths with dangerous characters
        dangerous_chars = ['..', '\\', '/', ':', '*', '?', '"', '<', '>', '|']
        if any(char in state_path for char in dangerous_chars):
            # Allow single dots and forward slashes in relative paths, but not '..'
            if '..' in state_path:
                raise ValueError(f"Path traversal attempt detected: {state_path}")

        path = Path(state_path)

        # Resolve to absolute path
        if not path.is_absolute():
            path = self.state_dir / path

        # Resolve any symlinks and normalize
        resolved_path = path.resolve()

        # Ensure path is within state_dir
        try:
            resolved_path.relative_to(self.state_dir.resolve())
        except ValueError:
            raise ValueError(f"Path outside allowed directory: {state_path}")

        return resolved_path

    def _parse_datetimes(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse ISO datetime strings back to datetime objects in nested data.

        Args:
            data: Data dictionary with potential datetime strings

        Returns:
            Dict[str, Any]: Data with datetime strings parsed
        """
        def parse_value(value: Any) -> Any:
            if isinstance(value, str):
                try:
                    # Try to parse as ISO datetime
                    return datetime.fromisoformat(value.replace('Z', '+00:00'))
                except ValueError:
                    return value
            elif isinstance(value, dict):
                return {k: parse_value(v) for k, v in value.items()}
            elif isinstance(value, list):
                return [parse_value(item) for item in value]
            else:
                return value

        return parse_value(data)