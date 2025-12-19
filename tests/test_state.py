"""
Unit tests for state management system.
"""

import pytest
import json
import tempfile
from pathlib import Path
from unittest.mock import patch, mock_open
from datetime import datetime

from controller.state import StateManager
from controller.types import ProjectState, TaskState, PhaseState, TestState, TaskStatus, PhaseStatus, ProjectStatus
from controller.schema import ProjectPlan


class TestStateManagerInitialization:
    """Test StateManager initialization."""

    def test_initialization_with_custom_dir(self, temp_dir):
        """Test initializing with custom state directory."""
        state_dir = temp_dir / "custom_state"
        manager = StateManager(str(state_dir))

        assert manager.state_dir == state_dir
        assert state_dir.exists()

    def test_initialization_creates_directory(self, temp_dir):
        """Test that initialization creates the state directory."""
        state_dir = temp_dir / "new_state_dir"
        assert not state_dir.exists()

        manager = StateManager(str(state_dir))
        assert state_dir.exists()


class TestStatePersistence:
    """Test state loading and saving."""

    def test_save_and_load_state(self, state_manager, sample_project_state):
        """Test saving and loading project state."""
        state_path = "test_project.json"

        # Save state
        state_manager.save_state(sample_project_state, state_path)

        # Load state
        loaded_state = state_manager.load_state(state_path)

        assert loaded_state.project_id == sample_project_state.project_id
        assert loaded_state.status == sample_project_state.status
        assert len(loaded_state.phases) == len(sample_project_state.phases)

    def test_load_nonexistent_state(self, state_manager):
        """Test loading non-existent state file."""
        with pytest.raises(FileNotFoundError):
            state_manager.load_state("nonexistent.json")

    def test_atomic_write_creates_backup(self, state_manager, sample_project_state):
        """Test that atomic writes create backup files."""
        state_path = "test_project.json"

        # Save initial state
        state_manager.save_state(sample_project_state, state_path)
        state_file = state_manager.state_dir / state_path
        backup_file = state_file.with_suffix('.backup')

        assert state_file.exists()
        assert not backup_file.exists()  # No backup yet

        # Modify and save again - should create backup
        sample_project_state.status = ProjectStatus.IN_PROGRESS
        state_manager.save_state(sample_project_state, state_path)

        assert backup_file.exists()

    def test_corrupted_json_handling(self, state_manager, temp_dir):
        """Test handling of corrupted JSON files."""
        state_path = "corrupted.json"
        corrupted_file = state_manager.state_dir / state_path
        corrupted_file.write_text("{ invalid json content")

        with pytest.raises(ValueError):
            state_manager.load_state(state_path)


class TestStateInitialization:
    """Test state initialization from project plans."""

    def test_initialize_state_from_plan(self, state_manager, sample_project_plan):
        """Test initializing state from a project plan."""
        state = state_manager.initialize_state(sample_project_plan)

        assert state.project_id == sample_project_plan.project.name
        assert state.status == ProjectStatus.PENDING
        assert state.current_phase is None
        assert len(state.phases) == len(sample_project_plan.phases)

        # Check that all phases and tasks are initialized
        for phase in sample_project_plan.phases:
            assert phase.id in state.phases
            phase_state = state.phases[phase.id]
            assert phase_state.status == PhaseStatus.PENDING
            assert len(phase_state.tasks) == len(phase.tasks)

            for task in phase.tasks:
                assert task.id in phase_state.tasks
                task_state = phase_state.tasks[task.id]
                assert task_state.status == TaskStatus.PENDING
                assert task_state.attempts == 0
                assert task_state.errors == []

    def test_initialize_state_with_tests(self, state_manager, sample_project_plan):
        """Test initializing state with test definitions."""
        state = state_manager.initialize_state(sample_project_plan)

        # Check phases with tests
        for phase in sample_project_plan.phases:
            if hasattr(phase, 'tests') and phase.tests:
                phase_state = state.phases[phase.id]
                assert len(phase_state.tests) == len(phase.tests)

                for test in phase.tests:
                    assert test.id in phase_state.tests
                    test_state = phase_state.tests[test.id]
                    assert test_state.status == "PENDING"
                    assert test_state.passed is False


class TestTaskStatusManagement:
    """Test task status update operations."""

    def test_update_task_status_to_in_progress(self, state_manager, sample_project_state):
        """Test updating task status to IN_PROGRESS."""
        phase_id = "setup"
        task_id = "setup-project"

        updated_state = state_manager.update_task_status(
            phase_id, task_id, TaskStatus.IN_PROGRESS, sample_project_state
        )

        task_state = updated_state.phases[phase_id].tasks[task_id]
        assert task_state.status == TaskStatus.IN_PROGRESS
        assert task_state.started_at is not None
        assert task_state.attempts == 1

    def test_update_task_status_to_done(self, state_manager, sample_project_state):
        """Test updating task status to DONE."""
        phase_id = "setup"
        task_id = "setup-project"

        updated_state = state_manager.update_task_status(
            phase_id, task_id, TaskStatus.DONE, sample_project_state
        )

        task_state = updated_state.phases[phase_id].tasks[task_id]
        assert task_state.status == TaskStatus.DONE
        assert task_state.completed_at is not None
        assert task_state.attempts == 1

    def test_update_task_status_with_error(self, state_manager, sample_project_state):
        """Test updating task status with error information."""
        phase_id = "setup"
        task_id = "setup-project"
        error_message = "Task failed due to network error"

        updated_state = state_manager.update_task_status(
            phase_id, task_id, TaskStatus.ERROR, sample_project_state, error_message
        )

        task_state = updated_state.phases[phase_id].tasks[task_id]
        assert task_state.status == TaskStatus.ERROR
        assert len(task_state.errors) == 1
        assert task_state.errors[0].error_message == error_message
        assert task_state.errors[0].timestamp is not None

    def test_get_task_status(self, state_manager, sample_project_state):
        """Test getting task status."""
        phase_id = "setup"
        task_id = "setup-project"

        # Initially pending
        status = state_manager.get_task_status(phase_id, task_id, sample_project_state)
        assert status == "PENDING"

        # After update
        updated_state = state_manager.update_task_status(
            phase_id, task_id, TaskStatus.IN_PROGRESS, sample_project_state
        )
        status = state_manager.get_task_status(phase_id, task_id, updated_state)
        assert status == "IN_PROGRESS"

    def test_get_task_status_nonexistent(self, state_manager, sample_project_state):
        """Test getting status for non-existent task."""
        status = state_manager.get_task_status("nonexistent", "task", sample_project_state)
        assert status == "PENDING"


class TestPhaseStatusManagement:
    """Test phase status update operations."""

    def test_update_phase_status_to_in_progress(self, state_manager, sample_project_state):
        """Test updating phase status to IN_PROGRESS."""
        phase_id = "setup"

        updated_state = state_manager.update_phase_status(
            phase_id, PhaseStatus.IN_PROGRESS, sample_project_state
        )

        phase_state = updated_state.phases[phase_id]
        assert phase_state.status == PhaseStatus.IN_PROGRESS
        assert updated_state.current_phase == phase_id
        assert phase_state.started_at is not None

    def test_update_phase_status_to_done(self, state_manager, sample_project_state):
        """Test updating phase status to DONE."""
        phase_id = "setup"

        updated_state = state_manager.update_phase_status(
            phase_id, PhaseStatus.DONE, sample_project_state
        )

        phase_state = updated_state.phases[phase_id]
        assert phase_state.status == PhaseStatus.DONE
        assert phase_state.completed_at is not None

    def test_get_phase_status(self, state_manager, sample_project_state):
        """Test getting phase status."""
        phase_id = "setup"

        # Initially pending
        status = state_manager.get_phase_status(phase_id, sample_project_state)
        assert status == "PENDING"

        # After update
        updated_state = state_manager.update_phase_status(
            phase_id, PhaseStatus.IN_PROGRESS, sample_project_state
        )
        status = state_manager.get_phase_status(phase_id, updated_state)
        assert status == "IN_PROGRESS"

    def test_get_phase_status_nonexistent(self, state_manager, sample_project_state):
        """Test getting status for non-existent phase."""
        status = state_manager.get_phase_status("nonexistent", sample_project_state)
        assert status == "PENDING"


class TestPhaseCompletion:
    """Test phase completion checking."""

    def test_is_phase_complete_all_tasks_done(self, state_manager, sample_project_state):
        """Test phase completion when all tasks are done."""
        phase_id = "setup"

        # Mark all tasks as done
        phase = next(p for p in sample_project_state.phases.keys() if p == phase_id)
        for task_id in sample_project_state.phases[phase].tasks.keys():
            sample_project_state = state_manager.update_task_status(
                phase, task_id, TaskStatus.DONE, sample_project_state
            )

        assert state_manager.is_phase_complete(phase_id, sample_project_state)

    def test_is_phase_complete_with_failed_tasks(self, state_manager, sample_project_state):
        """Test phase completion with failed tasks."""
        phase_id = "setup"

        # Mark one task as failed
        phase = next(p for p in sample_project_state.phases.keys() if p == phase_id)
        task_ids = list(sample_project_state.phases[phase].tasks.keys())
        sample_project_state = state_manager.update_task_status(
            phase, task_ids[0], TaskStatus.ERROR, sample_project_state
        )

        assert not state_manager.is_phase_complete(phase_id, sample_project_state)

    def test_is_phase_complete_with_pending_tasks(self, state_manager, sample_project_state):
        """Test phase completion with pending tasks."""
        phase_id = "setup"

        # Don't change any task status - all remain pending
        assert not state_manager.is_phase_complete(phase_id, sample_project_state)

    def test_get_failed_tasks(self, state_manager, sample_project_state):
        """Test getting list of failed tasks."""
        phase_id = "setup"

        # Initially no failed tasks
        failed = state_manager.get_failed_tasks(phase_id, sample_project_state)
        assert failed == []

        # Mark a task as failed
        phase = next(p for p in sample_project_state.phases.keys() if p == phase_id)
        task_ids = list(sample_project_state.phases[phase].tasks.keys())
        sample_project_state = state_manager.update_task_status(
            phase, task_ids[0], TaskStatus.ERROR, sample_project_state
        )

        failed = state_manager.get_failed_tasks(phase_id, sample_project_state)
        assert task_ids[0] in failed


class TestTestResultRecording:
    """Test test result recording functionality."""

    def test_record_test_result_passed(self, state_manager, sample_project_state):
        """Test recording a passed test result."""
        phase_id = "testing"
        test_id = "unit-tests"
        report_path = "/path/to/report.json"

        updated_state = state_manager.record_test_result(
            phase_id, test_id, True, report_path, sample_project_state
        )

        test_state = updated_state.phases[phase_id].tests[test_id]
        assert test_state.status == "PASSED"
        assert test_state.passed is True
        assert test_state.last_run is not None
        assert test_state.report_path == report_path

    def test_record_test_result_failed(self, state_manager, sample_project_state):
        """Test recording a failed test result."""
        phase_id = "testing"
        test_id = "unit-tests"

        updated_state = state_manager.record_test_result(
            phase_id, test_id, False, None, sample_project_state
        )

        test_state = updated_state.phases[phase_id].tests[test_id]
        assert test_state.status == "FAILED"
        assert test_state.passed is False
        assert test_state.last_run is not None


class TestFixTaskManagement:
    """Test fix task creation and management."""

    def test_create_fix_task(self, state_manager, sample_project_state):
        """Test creating a fix task for failed test."""
        phase_id = "testing"
        test_id = "unit-tests"
        error_message = "Test failed with assertion error"
        assigned_agent = "copilot"
        assigned_model = "grok-fast"

        fix_task_id, updated_state = state_manager.create_fix_task(
            phase_id, test_id, error_message, assigned_agent, assigned_model, sample_project_state
        )

        assert fix_task_id.startswith("fix-testing-unit-tests-")
        assert fix_task_id in updated_state.fix_tasks

        fix_task = updated_state.fix_tasks[fix_task_id]
        assert fix_task.phase_id == phase_id
        assert fix_task.test_id == test_id
        assert fix_task.error_message == error_message
        assert fix_task.assigned_agent == assigned_agent
        assert fix_task.assigned_model == assigned_model
        assert fix_task.created_at is not None

    def test_update_fix_task_status(self, state_manager, sample_project_state):
        """Test updating fix task status."""
        # First create a fix task
        fix_task_id, state_with_fix = state_manager.create_fix_task(
            "testing", "unit-tests", "error", "copilot", "grok-fast", sample_project_state
        )

        # Update status
        updated_state = state_manager.update_fix_task_status(
            fix_task_id, TaskStatus.IN_PROGRESS, state_with_fix
        )

        fix_task = updated_state.fix_tasks[fix_task_id]
        assert fix_task.status == TaskStatus.IN_PROGRESS.value
        assert fix_task.started_at is not None

        # Mark as done
        updated_state = state_manager.update_fix_task_status(
            fix_task_id, TaskStatus.DONE, updated_state
        )

        fix_task = updated_state.fix_tasks[fix_task_id]
        assert fix_task.status == TaskStatus.DONE.value
        assert fix_task.completed_at is not None

    def test_record_fix_task_error(self, state_manager, sample_project_state):
        """Test recording errors for fix tasks."""
        # Create a fix task
        fix_task_id, state_with_fix = state_manager.create_fix_task(
            "testing", "unit-tests", "error", "copilot", "grok-fast", sample_project_state
        )

        # Record an error
        error_message = "Fix attempt failed"
        error_details = {"code": 500, "details": "Server error"}

        updated_state = state_manager.record_fix_task_error(
            fix_task_id, error_message, error_details, state_with_fix
        )

        fix_task = updated_state.fix_tasks[fix_task_id]
        assert len(fix_task.errors) == 1
        assert fix_task.errors[0].error_message == error_message
        assert fix_task.errors[0].error_details == error_details
        assert fix_task.attempts == 1


class TestDatetimeHandling:
    """Test datetime parsing and serialization."""

    def test_parse_datetimes_in_state(self, state_manager):
        """Test parsing datetime strings in loaded state."""
        # Create state data with datetime strings
        state_data = {
            "project_id": "test",
            "status": "PENDING",
            "started_at": "2024-01-01T12:00:00Z",
            "phases": {
                "phase1": {
                    "status": "PENDING",
                    "tasks": {
                        "task1": {
                            "status": "PENDING",
                            "started_at": "2024-01-01T12:00:00Z",
                            "completed_at": "2024-01-01T12:30:00Z",
                            "attempts": 1,
                            "errors": []
                        }
                    },
                    "tests": {}
                }
            },
            "fix_tasks": {}
        }

        # Test the parsing
        parsed_data = state_manager._parse_datetimes(state_data)

        # Should convert datetime strings to datetime objects
        assert isinstance(parsed_data['started_at'], datetime)
        assert isinstance(parsed_data['phases']['phase1']['tasks']['task1']['started_at'], datetime)
        assert isinstance(parsed_data['phases']['phase1']['tasks']['task1']['completed_at'], datetime)


class TestPathResolution:
    """Test path resolution for state files."""

    def test_validate_path_relative(self, state_manager):
        """Test validating relative paths."""
        rel_path = "test.json"
        validated = state_manager._validate_path(rel_path)
        expected = (state_manager.state_dir / rel_path).resolve()
        assert validated == expected

    def test_validate_path_outside_directory(self, state_manager, temp_dir):
        """Test that paths outside state_dir are rejected."""
        abs_path = str(temp_dir / "test.json")
        with pytest.raises(ValueError, match="Path outside allowed directory"):
            state_manager._validate_path(abs_path)

    def test_validate_path_traversal(self, state_manager):
        """Test that path traversal attempts are rejected."""
        traversal_path = "../../../etc/passwd"
        with pytest.raises(ValueError, match="Path traversal attempt detected"):
            state_manager._validate_path(traversal_path)


class TestConcurrency:
    """Test concurrent access and file locking."""

    def test_file_locking(self, state_manager, sample_project_state):
        """Test that file operations are properly locked."""
        # This is hard to test directly, but we can verify the lock context manager exists
        state_path = "test.json"

        with state_manager._file_lock(state_manager.state_dir / state_path):
            # Should not raise any exceptions
            pass

    @patch('controller.state.shutil.copy2')
    def test_atomic_write_backup_creation(self, mock_copy, state_manager, sample_project_state):
        """Test that atomic writes create backups when file exists."""
        state_path = "test.json"

        # Create initial file
        state_manager.save_state(sample_project_state, state_path)

        # Save again - should create backup
        state_manager.save_state(sample_project_state, state_path)

        # Verify backup was created
        mock_copy.assert_called_once()


class TestErrorHandling:
    """Test error handling in state operations."""

    def test_update_task_status_invalid_phase(self, state_manager, sample_project_state):
        """Test updating task in non-existent phase."""
        # Should not raise exception, but create the phase structure
        updated_state = state_manager.update_task_status(
            "nonexistent_phase", "task1", TaskStatus.IN_PROGRESS, sample_project_state
        )

        assert "nonexistent_phase" in updated_state.phases
        assert "task1" in updated_state.phases["nonexistent_phase"].tasks

    def test_update_phase_status_invalid_phase(self, state_manager, sample_project_state):
        """Test updating non-existent phase."""
        # Should not raise exception, but create the phase structure
        updated_state = state_manager.update_phase_status(
            "nonexistent_phase", PhaseStatus.IN_PROGRESS, sample_project_state
        )

        assert "nonexistent_phase" in updated_state.phases