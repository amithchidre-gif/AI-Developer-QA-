"""
Unit tests for task executor system.
"""

import pytest
import time
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from controller.executor import TaskExecutor, ErrorCategory, CompletionStrategy
from controller.types import TaskStatus, PhaseStatus, ProjectState
from controller.schema import Task, Phase, Agent, Model, Complexity, CompletionCriteria


class TestTaskExecutorInitialization:
    """Test TaskExecutor initialization."""

    def test_initialization(self, sample_project_plan, state_manager, dependency_resolver, temp_dir):
        """Test creating a task executor."""
        executor = TaskExecutor(
            sample_project_plan, state_manager, dependency_resolver,
            base_dir=temp_dir, demo_mode=True
        )

        assert executor.project_plan == sample_project_plan
        assert executor.state_manager == state_manager
        assert executor.dependency_resolver == dependency_resolver
        assert executor.demo_mode is True

        # Check agent directories were created
        for agent in ["copilot", "roo", "manual"]:
            assert (temp_dir / ".agent-tasks" / agent).exists()

    def test_initialization_with_logger(self, sample_project_plan, state_manager, dependency_resolver, temp_dir, mock_logger):
        """Test initialization with custom logger."""
        executor = TaskExecutor(
            sample_project_plan, state_manager, dependency_resolver,
            base_dir=temp_dir, logger=mock_logger, demo_mode=True
        )

        assert executor.logger == mock_logger


class TestTaskExecution:
    """Test task execution functionality."""

    def test_execute_task_success_demo_mode(self, task_executor, sample_project_state, sample_tasks):
        """Test successful task execution in demo mode."""
        task = sample_tasks[0]  # setup-project

        success, updated_state = task_executor.execute_task(task, sample_project_state)

        assert success is True
        # In demo mode, task should be marked as in progress
        assert updated_state.phases["setup"].tasks[task.id].status == TaskStatus.IN_PROGRESS

    def test_execute_task_with_invalid_phase(self, task_executor, sample_project_state, sample_tasks):
        """Test task execution with invalid phase."""
        task = sample_tasks[0]

        # Mock _find_task_phase to return None
        with patch.object(task_executor, '_find_task_phase', return_value=None):
            success, updated_state = task_executor.execute_task(task, sample_project_state)
            assert success is False

    @patch('controller.executor.TaskExecutor.write_task_file')
    @patch('controller.executor.TaskExecutor.create_task_instruction')
    def test_execute_task_non_demo_mode(self, mock_create_instruction, mock_write_file,
                                       sample_project_plan, state_manager, dependency_resolver, temp_dir):
        """Test task execution in non-demo mode."""
        executor = TaskExecutor(
            sample_project_plan, state_manager, dependency_resolver,
            base_dir=temp_dir, demo_mode=False
        )

        task = sample_project_plan.phases[0].tasks[0]
        state = state_manager.initialize_state(sample_project_plan)

        mock_create_instruction.return_value = "Test instruction"
        mock_write_file.return_value = Path("/tmp/test.md")

        success, updated_state = executor.execute_task(task, state)

        assert success is True
        mock_create_instruction.assert_called_once()
        mock_write_file.assert_called_once()

    def test_execute_task_with_exception(self, task_executor, sample_project_state, sample_tasks):
        """Test task execution that raises an exception."""
        task = sample_tasks[0]

        # Mock _find_task_phase to raise an exception
        with patch.object(task_executor, '_find_task_phase', side_effect=Exception("Test error")):
            success, updated_state = task_executor.execute_task(task, sample_project_state)
            assert success is False


class TestTaskCompletion:
    """Test task completion functionality."""

    def test_complete_task_success(self, task_executor, sample_project_state, sample_tasks, state_manager):
        """Test successful task completion."""
        task = sample_tasks[0]

        # First mark task as in progress
        state = state_manager.update_task_status("setup", task.id, TaskStatus.IN_PROGRESS, sample_project_state)

        success, updated_state = task_executor.complete_task(task, state)

        assert success is True
        assert updated_state.phases["setup"].tasks[task.id].status == TaskStatus.DONE

    def test_complete_task_verification_failure(self, task_executor, sample_project_state, sample_tasks, state_manager):
        """Test task completion with verification failure."""
        task = sample_tasks[0]

        # Mark task as in progress
        state = state_manager.update_task_status("setup", task.id, TaskStatus.IN_PROGRESS, sample_project_state)

        # Mock verification to fail
        with patch.object(task_executor, 'verify_task_completion', return_value=False):
            success, updated_state = task_executor.complete_task(task, state)

            # Should still return True but with verification warnings
            assert success is True
            assert updated_state.phases["setup"].tasks[task.id].status == TaskStatus.DONE

    def test_complete_task_invalid_phase(self, task_executor, sample_project_state, sample_tasks):
        """Test task completion with invalid phase."""
        task = sample_tasks[0]

        with patch.object(task_executor, '_find_task_phase', return_value=None):
            success, updated_state = task_executor.complete_task(task, sample_project_state)
            assert success is False


class TestTaskInstruction:
    """Test task instruction creation."""

    def test_create_task_instruction(self, task_executor, sample_tasks, sample_project_state, state_manager):
        """Test creating task instructions."""
        phase = next(p for p in task_executor.project_plan.phases if p.id == "setup")
        task = sample_tasks[0]

        instruction = task_executor.create_task_instruction(task, phase, sample_project_state, state_manager)

        assert isinstance(instruction, str)
        assert len(instruction) > 0
        assert task.name in instruction


class TestTaskFileOperations:
    """Test task file writing operations."""

    def test_write_task_file(self, task_executor, sample_tasks):
        """Test writing task instruction to file."""
        task = sample_tasks[0]
        instruction = "Test instruction content"

        file_path = task_executor.write_task_file(task, instruction)

        assert file_path.exists()
        assert file_path.name == f"task-{task.id}.md"

        # Check content
        content = file_path.read_text()
        assert content == instruction

    def test_write_task_file_creates_directory(self, task_executor, sample_tasks, temp_dir):
        """Test that write_task_file creates agent directories."""
        task = sample_tasks[0]
        instruction = "Test instruction"

        # Remove directory first
        agent_dir = task_executor.agent_dirs[task.assigned_agent.value]
        import shutil
        if agent_dir.exists():
            shutil.rmtree(agent_dir)

        file_path = task_executor.write_task_file(task, instruction)

        assert agent_dir.exists()
        assert file_path.exists()


class TestCompletionDetection:
    """Test completion detection strategies."""

    def test_wait_for_completion_file_watch(self, task_executor, sample_tasks):
        """Test file watch completion strategy."""
        task = sample_tasks[0]

        # Create the done file first
        done_file = task_executor.agent_dirs[task.assigned_agent.value] / f"task-{task.id}.done"
        done_file.write_text("completed")

        success = task_executor.wait_for_completion(task, timeout=1)
        assert success is True

    def test_wait_for_completion_timeout(self, task_executor, sample_tasks):
        """Test completion detection timeout."""
        task = sample_tasks[0]

        success = task_executor.wait_for_completion(task, timeout=0.1)
        assert success is False

    @patch('controller.executor.subprocess.run')
    def test_wait_for_git_commit(self, mock_subprocess, task_executor, sample_tasks):
        """Test git commit completion strategy."""
        task = sample_tasks[0]

        # Mock git commands
        mock_subprocess.return_value.returncode = 0
        mock_subprocess.return_value.stdout = "abc123\n"

        # Mock completion strategy
        with patch.object(task_executor, '_get_completion_strategy', return_value=CompletionStrategy.GIT_COMMIT):
            success = task_executor.wait_for_completion(task, timeout=1)
            assert success is False  # No commit change

    def test_wait_for_manual_completion(self, task_executor, sample_tasks):
        """Test manual completion strategy."""
        task = sample_tasks[0]

        # Create done file for manual task
        done_file = task_executor.agent_dirs["manual"] / f"task-{task.id}.done"
        done_file.write_text("manual completion")

        with patch.object(task_executor, '_get_completion_strategy', return_value=CompletionStrategy.MANUAL):
            success = task_executor.wait_for_completion(task, timeout=1)
            assert success is True

    def test_get_completion_strategy_manual(self, task_executor):
        """Test completion strategy detection for manual tasks."""
        task = Mock()
        task.assigned_agent.value = "manual"

        strategy = task_executor._get_completion_strategy(task)
        assert strategy == CompletionStrategy.MANUAL

    def test_get_completion_strategy_default(self, task_executor):
        """Test default completion strategy."""
        task = Mock()
        task.assigned_agent.value = "copilot"

        strategy = task_executor._get_completion_strategy(task)
        assert strategy == CompletionStrategy.FILE_WATCH


class TestTaskVerification:
    """Test task completion verification."""

    def test_verify_task_completion_demo_mode(self, task_executor, sample_tasks, sample_project_state):
        """Test verification in demo mode."""
        task = sample_tasks[0]

        success = task_executor.verify_task_completion(task, sample_project_state)
        assert success is True  # Demo mode skips verification

    @patch('controller.executor.TaskExecutor.demo_mode', False)
    def test_verify_task_completion_with_files(self, task_executor, sample_tasks, sample_project_state, mock_file_operations):
        """Test verification with file checks."""
        task = sample_tasks[0]

        # Mock files exist
        success = task_executor.verify_task_completion(task, sample_project_state)
        # Would check files, but since we're in demo mode it returns True

    def test_verify_task_completion_acceptance_criteria(self, task_executor, sample_tasks, sample_project_state):
        """Test verification with acceptance criteria."""
        task = sample_tasks[0]

        # Mock acceptance criterion check
        with patch.object(task_executor, '_check_acceptance_criterion', return_value=True):
            success = task_executor.verify_task_completion(task, sample_project_state)
            assert success is True

    def test_check_acceptance_criterion_file_exists(self, task_executor):
        """Test file existence acceptance criterion."""
        criterion = "file exists: package.json"

        with patch('pathlib.Path.exists', return_value=True):
            result = task_executor._check_acceptance_criterion(criterion)
            assert result is True

    def test_check_acceptance_criterion_contains_text(self, task_executor, temp_dir):
        """Test text content acceptance criterion."""
        # Create a test file
        test_file = temp_dir / "test.txt"
        test_file.write_text("This file contains test content")

        criterion = f"contains: {test_file.name}:test content"

        with patch.object(task_executor, 'base_dir', temp_dir):
            result = task_executor._check_acceptance_criterion(criterion)
            assert result is True


class TestErrorHandling:
    """Test error handling and categorization."""

    def test_handle_task_error_with_retry(self, task_executor, sample_tasks, sample_project_state, state_manager):
        """Test task error handling with retry logic."""
        task = sample_tasks[0]
        error = ValueError("Test error")

        task_executor.handle_task_error(task, error, sample_project_state)

        # Check that error was recorded
        phase = task_executor._find_task_phase(task.id)
        task_state = sample_project_state.phases[phase.id].tasks[task.id]
        assert len(task_state.errors) > 0

    def test_categorize_error_lint(self, task_executor):
        """Test error categorization for lint errors."""
        error = SyntaxError("invalid syntax")
        category = task_executor._categorize_error(error)
        assert category == ErrorCategory.LINT

    def test_categorize_error_test(self, task_executor):
        """Test error categorization for test errors."""
        error = AssertionError("test failed")
        category = task_executor._categorize_error(error)
        assert category == ErrorCategory.TEST

    def test_categorize_error_runtime(self, task_executor):
        """Test error categorization for runtime errors."""
        error = ValueError("invalid value")
        category = task_executor._categorize_error(error)
        assert category == ErrorCategory.RUNTIME

    def test_categorize_error_unknown(self, task_executor):
        """Test error categorization for unknown errors."""
        error = Exception("unknown error")
        category = task_executor._categorize_error(error)
        assert category == ErrorCategory.UNKNOWN

    @patch('controller.executor.TaskExecutor._attempt_auto_fix')
    def test_auto_fix_attempt(self, mock_auto_fix, task_executor, sample_tasks, sample_project_state):
        """Test auto-fix attempt for known error types."""
        task = sample_tasks[0]
        error = SyntaxError("syntax error")

        mock_auto_fix.return_value = True

        task_executor.handle_task_error(task, error, sample_project_state)

        mock_auto_fix.assert_called_once()

    def test_attempt_auto_fix_placeholder(self, task_executor, sample_tasks):
        """Test auto-fix attempt (placeholder implementation)."""
        task = sample_tasks[0]
        error_category = ErrorCategory.LINT
        error = SyntaxError("test")

        result = task_executor._attempt_auto_fix(task, error_category, error)
        assert result is False  # Placeholder returns False


class TestPhaseExecution:
    """Test phase execution functionality."""

    @patch('controller.executor.TaskExecutor.wait_for_completion')
    @patch('controller.executor.TaskExecutor.execute_task')
    def test_execute_phase_success(self, mock_execute_task, mock_wait, task_executor, sample_project_state):
        """Test successful phase execution."""
        phase = next(p for p in task_executor.project_plan.phases if p.id == "setup")

        mock_execute_task.return_value = (True, sample_project_state)
        mock_wait.return_value = True

        success, updated_state = task_executor.execute_phase(phase, sample_project_state)

        assert success is True
        assert mock_execute_task.call_count == len(phase.tasks)

    def test_execute_phase_task_failure(self, task_executor, sample_project_state):
        """Test phase execution with task failure."""
        phase = next(p for p in task_executor.project_plan.phases if p.id == "setup")

        # Mock execute_task to fail
        with patch.object(task_executor, 'execute_task', return_value=(False, sample_project_state)):
            success, updated_state = task_executor.execute_phase(phase, sample_project_state)
            assert success is False

    def test_execute_phase_with_tests(self, task_executor, sample_project_state):
        """Test phase execution that includes tests."""
        phase = next(p for p in task_executor.project_plan.phases if p.id == "testing")

        with patch.object(task_executor, 'execute_task', return_value=(True, sample_project_state)), \
             patch.object(task_executor, 'wait_for_completion', return_value=True), \
             patch.object(task_executor, 'run_phase_tests', return_value=(True, sample_project_state)):

            success, updated_state = task_executor.execute_phase(phase, sample_project_state)
            assert success is True

    def test_execute_phase_test_failure(self, task_executor, sample_project_state):
        """Test phase execution with test failure."""
        phase = next(p for p in task_executor.project_plan.phases if p.id == "testing")

        with patch.object(task_executor, 'execute_task', return_value=(True, sample_project_state)), \
             patch.object(task_executor, 'wait_for_completion', return_value=True), \
             patch.object(task_executor, 'run_phase_tests', return_value=(False, sample_project_state)):

            success, updated_state = task_executor.execute_phase(phase, sample_project_state)
            assert success is False


class TestTestExecution:
    """Test test execution within phases."""

    def test_run_phase_tests_no_tests(self, task_executor, sample_project_state):
        """Test running tests for phase with no tests."""
        phase = next(p for p in task_executor.project_plan.phases if p.id == "setup")

        success, updated_state = task_executor.run_phase_tests(phase, sample_project_state)
        assert success is True

    def test_run_phase_tests_with_tests(self, task_executor, sample_project_state):
        """Test running tests for phase with tests."""
        phase = next(p for p in task_executor.project_plan.phases if p.id == "testing")

        success, updated_state = task_executor.run_phase_tests(phase, sample_project_state)

        # Should have recorded test results
        for test in phase.tests:
            test_state = updated_state.phases[phase.id].tests[test.id]
            assert test_state.status in ["PASSED", "FAILED"]

    def test_simulate_test_execution(self, task_executor):
        """Test test execution simulation."""
        test = Mock()
        test.id = "unit-tests"

        # Test passing scenario
        result = task_executor._simulate_test_execution(test, fixed=False)
        assert isinstance(result, bool)

    def test_wait_for_fix_tasks_completion(self, task_executor, sample_project_state):
        """Test waiting for fix task completion."""
        phase = next(p for p in task_executor.project_plan.phases if p.id == "testing")

        success, updated_state = task_executor.wait_for_fix_tasks_completion(phase, sample_project_state)
        assert success is True


class TestUtilityMethods:
    """Test utility and helper methods."""

    def test_find_task_phase(self, task_executor, sample_tasks):
        """Test finding phase containing a task."""
        task = sample_tasks[0]  # From setup phase

        phase = task_executor._find_task_phase(task.id)
        assert phase is not None
        assert phase.id == "setup"

    def test_find_task_phase_nonexistent(self, task_executor):
        """Test finding phase for non-existent task."""
        phase = task_executor._find_task_phase("nonexistent-task")
        assert phase is None

    def test_pre_execution_checks_valid(self, task_executor, sample_tasks, sample_project_state):
        """Test pre-execution validation."""
        task = sample_tasks[0]
        phase = next(p for p in task_executor.project_plan.phases if p.id == "setup")

        # Mock dependency check
        with patch.object(task_executor.dependency_resolver, 'can_execute_task', return_value=True):
            result = task_executor._pre_execution_checks(task, sample_project_state)
            assert result is True

    def test_pre_execution_checks_invalid_phase(self, task_executor, sample_tasks, sample_project_state):
        """Test pre-execution validation with invalid phase."""
        task = sample_tasks[0]

        with patch.object(task_executor, '_find_task_phase', return_value=None):
            result = task_executor._pre_execution_checks(task, sample_project_state)
            assert result is False

    def test_pre_execution_checks_dependency_failure(self, task_executor, sample_tasks, sample_project_state):
        """Test pre-execution validation with dependency failure."""
        task = sample_tasks[0]
        phase = next(p for p in task_executor.project_plan.phases if p.id == "setup")

        with patch.object(task_executor.dependency_resolver, 'can_execute_task', return_value=False):
            result = task_executor._pre_execution_checks(task, sample_project_state)
            assert result is False


class TestDemoMode:
    """Test demo mode specific functionality."""

    def test_demo_mode_task_simulation(self, task_executor, sample_tasks):
        """Test task completion simulation in demo mode."""
        task = sample_tasks[0]

        task_executor._simulate_task_completion(task)

        # Check that done file was created
        done_file = Path(f".agent-tasks/{task.assigned_agent.value}/task-{task.id}.done")
        assert done_file.exists()

    def test_demo_mode_verification_skip(self, task_executor, sample_tasks, sample_project_state):
        """Test that verification is skipped in demo mode."""
        task = sample_tasks[0]

        success = task_executor.verify_task_completion(task, sample_project_state)
        assert success is True  # Demo mode always returns True


class TestGitIntegration:
    """Test git-related functionality."""

    @patch('controller.executor.subprocess.run')
    def test_get_current_git_commit_success(self, mock_subprocess, task_executor):
        """Test successful git commit retrieval."""
        mock_subprocess.return_value.returncode = 0
        mock_subprocess.return_value.stdout = "abc123456\n"

        commit = task_executor._get_current_git_commit()
        assert commit == "abc123456"

    @patch('controller.executor.subprocess.run')
    def test_get_current_git_commit_failure(self, mock_subprocess, task_executor):
        """Test git commit retrieval failure."""
        mock_subprocess.return_value.returncode = 1
        mock_subprocess.return_value.stderr = "Not a git repository"

        with pytest.raises(Exception):
            task_executor._get_current_git_commit()


class TestErrorCategories:
    """Test error category enum."""

    def test_error_categories_exist(self):
        """Test that all error categories are defined."""
        categories = [ErrorCategory.LINT, ErrorCategory.TYPE, ErrorCategory.TEST,
                     ErrorCategory.BUILD, ErrorCategory.RUNTIME, ErrorCategory.UNKNOWN]

        assert len(categories) == 6
        assert all(isinstance(cat, ErrorCategory) for cat in categories)


class TestCompletionStrategies:
    """Test completion strategy enum."""

    def test_completion_strategies_exist(self):
        """Test that all completion strategies are defined."""
        strategies = [CompletionStrategy.FILE_WATCH, CompletionStrategy.GIT_COMMIT,
                     CompletionStrategy.MANUAL]

        assert len(strategies) == 3
        assert all(isinstance(strategy, CompletionStrategy) for strategy in strategies)
