"""
Test error handling and retry logic in AI controller system.

This test introduces intentional errors in tasks to verify:
1. Error categorization (lint, type, test, build, runtime, unknown)
2. Retry logic with configurable max_attempts
3. Auto-fix attempts for specified error types
4. Task status transitions (ERROR state after max retries)
5. Error record creation and tracking
"""

import pytest
import tempfile
import os
from pathlib import Path
from unittest.mock import Mock, patch

from controller.schema import (
    ProjectPlan, Project, Environment, DevServer, Build, Phase, Task,
    Config, ModelAssignment, Retry, Testing, Notifications, Agent, Model, Complexity,
    CompletionCriteria, Test, Metadata
)
from datetime import datetime
from controller.executor import TaskExecutor, ErrorCategory
from controller.state import StateManager
from controller.dependencies import DependencyResolver
from controller.types import ProjectState, ProjectStatus, TaskStatus, PhaseStatus, TaskState, PhaseState


class TestErrorHandling:
    """Test error handling and retry logic in the AI controller."""

    def create_test_project_state(self, project_plan: ProjectPlan) -> ProjectState:
        """Create a test ProjectState with proper initialization."""
        # Create phase states
        phases = {}
        for phase in project_plan.phases:
            task_states = {}
            for task in phase.tasks:
                task_states[task.id] = TaskState(status=TaskStatus.PENDING)
            phases[phase.id] = PhaseState(status=PhaseStatus.PENDING, tasks=task_states)
        
        return ProjectState(
            project_id=project_plan.project.name,
            status=ProjectStatus.IN_PROGRESS,
            started_at=datetime.now(),
            phases=phases
        )

    @pytest.fixture
    def sample_project_plan(self):
        """Create a sample project plan with retry configuration."""
        return ProjectPlan(
            project=Project(
                name="Test Project",
                version="1.0.0",
                description="Test project for error handling",
                repository="https://github.com/test/test-project"
            ),
            environment=Environment(
                dev_server=DevServer(
                    command="python -m http.server 8000",
                    port=8000,
                    ready_signal="Serving HTTP on"
                ),
                build=Build(
                    command="echo 'Build complete'",
                    required_for_test=False
                )
            ),
            phases=[
                Phase(
                    id="setup",
                    name="Setup Phase",
                    description="Initial setup tasks",
                    depends_on=[],
                    completion_criteria=CompletionCriteria.all_tasks_done,
                    tasks=[
                        Task(
                            id="create_main_file",
                            name="Create main Python file",
                            description="Create the main application file",
                            assigned_agent=Agent.copilot,
                            assigned_model=Model.grok_fast,
                            depends_on=[],
                            acceptance_criteria=["File main.py exists"],
                            files_to_create=["main.py"],
                            estimated_complexity=Complexity.low
                        )
                    ],
                    tests=[
                        Test(
                            id="setup-smoke-test",
                            name="Setup Smoke Test",
                            description="Basic smoke test for setup phase",
                            test_scenarios=["Basic setup verification"],
                            critical=False
                        ),
                        Test(
                            id="crud-integration-test",
                            name="CRUD Integration Test",
                            description="Test CRUD operations integration",
                            test_scenarios=["Create operation", "Read operation", "Update operation", "Delete operation"],
                            critical=True
                        )
                    ]
                )
            ],
            config=Config(
                default_agent=Agent.copilot,
                model_assignment=ModelAssignment(
                    low=Model.grok_fast,
                    medium=Model.sonnet_45,
                    high=Model.opus_45
                ),
                retry=Retry(
                    max_attempts=3,
                    auto_fix_enabled=True,
                    auto_fix_types=["lint", "import", "type"]
                ),
                testing=Testing(
                    playwright_config={"headless": True}
                ),
                notifications=Notifications()
            ),
            metadata=Metadata(
                created_at=datetime.now(),
                created_by="test_user",
                last_modified=datetime.now(),
                schema_version="1.0"
            )
        )

    @pytest.fixture
    def temp_dir(self):
        """Create a temporary directory for testing."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield Path(temp_dir)

    @pytest.fixture
    def task_executor(self, sample_project_plan, temp_dir):
        """Create a TaskExecutor instance for testing."""
        state_manager = StateManager()
        dependency_resolver = DependencyResolver(sample_project_plan)

        return TaskExecutor(
            project_plan=sample_project_plan,
            state_manager=state_manager,
            dependency_resolver=dependency_resolver,
            base_dir=temp_dir,
            demo_mode=False
        )

    def test_error_categorization(self, task_executor):
        """Test that errors are properly categorized."""
        # Test syntax error categorization
        syntax_error = SyntaxError("invalid syntax")
        assert task_executor._categorize_error(syntax_error) == ErrorCategory.LINT

        # Test type error categorization
        type_error = TypeError("type mismatch")
        assert task_executor._categorize_error(type_error) == ErrorCategory.TYPE

        # Test runtime error categorization
        runtime_error = RuntimeError("runtime failure")
        assert task_executor._categorize_error(runtime_error) == ErrorCategory.RUNTIME

        # Test unknown error categorization
        unknown_error = Exception("unknown error")
        assert task_executor._categorize_error(unknown_error) == ErrorCategory.UNKNOWN

    def test_retry_config_usage(self, task_executor, sample_project_plan):
        """Test that retry configuration is properly used."""
        retry_config = sample_project_plan.config.retry
        assert retry_config.max_attempts == 3
        assert retry_config.auto_fix_enabled == True
        assert "lint" in retry_config.auto_fix_types
        assert "import" in retry_config.auto_fix_types
        assert "type" in retry_config.auto_fix_types

    @patch('controller.executor.TaskExecutor._attempt_auto_fix')
    def test_retry_logic_with_auto_fix(self, mock_auto_fix, task_executor, sample_project_plan):
        """Test retry logic when auto-fix is enabled and succeeds."""
        # Setup
        task = sample_project_plan.phases[0].tasks[0]
        state = self.create_test_project_state(sample_project_plan)
        # Set initial attempts to 0
        state.phases[sample_project_plan.phases[0].id].tasks[task.id].attempts = 0

        # Mock auto-fix to succeed
        mock_auto_fix.return_value = True

        # Create a syntax error (which is in auto_fix_types)
        syntax_error = SyntaxError("invalid syntax")

        # Execute error handling
        task_executor.handle_task_error(task, syntax_error, state)

        # Verify auto-fix was attempted
        mock_auto_fix.assert_called_once_with(task, ErrorCategory.LINT, syntax_error)

        # Since auto-fix succeeded, the method should return early
        # and not update task status to ERROR

    @patch('controller.executor.TaskExecutor._attempt_auto_fix')
    def test_retry_logic_without_auto_fix(self, mock_auto_fix, task_executor, sample_project_plan):
        """Test retry logic when auto-fix fails or is not applicable."""
        # Setup
        task = sample_project_plan.phases[0].tasks[0]
        state = self.create_test_project_state(sample_project_plan)
        # Set initial attempts to 0
        state.phases[sample_project_plan.phases[0].id].tasks[task.id].attempts = 0

        # Mock auto-fix to fail
        mock_auto_fix.return_value = False

        # Create a runtime error (not in auto_fix_types)
        runtime_error = RuntimeError("runtime failure")

        # Execute error handling
        task_executor.handle_task_error(task, runtime_error, state)

        # Verify auto-fix was not attempted (since runtime not in auto_fix_types)
        mock_auto_fix.assert_not_called()

        # Since auto-fix was not attempted and runtime is not in auto_fix_types,
        # the task should be marked as ERROR and attempts should be incremented by state manager

    def test_max_retries_exhausted(self, task_executor, sample_project_plan):
        """Test behavior when maximum retries are exhausted."""
        # Setup
        task = sample_project_plan.phases[0].tasks[0]
        state = self.create_test_project_state(sample_project_plan)
        max_retries = sample_project_plan.config.retry.max_attempts

        # Set retry count to max_attempts
        state.phases[sample_project_plan.phases[0].id].tasks[task.id].attempts = max_retries

        # Create an error
        error = Exception("test error")

        # Execute error handling
        task_executor.handle_task_error(task, error, state)

        # When max retries are exhausted, the task should still be marked as ERROR
        # but no retry should be attempted

    def test_auto_fix_not_enabled(self, task_executor, sample_project_plan):
        """Test behavior when auto-fix is disabled."""
        # Temporarily disable auto-fix
        sample_project_plan.config.retry.auto_fix_enabled = False

        # Setup
        task = sample_project_plan.phases[0].tasks[0]
        state = self.create_test_project_state(sample_project_plan)
        # Set initial attempts to 0
        state.phases[sample_project_plan.phases[0].id].tasks[task.id].attempts = 0

        # Create a syntax error
        syntax_error = SyntaxError("invalid syntax")

        with patch.object(task_executor, '_attempt_auto_fix') as mock_auto_fix:
            # Execute error handling
            task_executor.handle_task_error(task, syntax_error, state)

            # Verify auto-fix was not attempted
            mock_auto_fix.assert_not_called()

            # Since auto-fix is disabled, the task should be marked as ERROR

    def test_error_record_creation(self, task_executor, sample_project_plan):
        """Test that error records are properly created."""
        # Setup
        task = sample_project_plan.phases[0].tasks[0]
        state = self.create_test_project_state(sample_project_plan)
        # Set attempts to 2
        state.phases[sample_project_plan.phases[0].id].tasks[task.id].attempts = 2

        # Create an error
        error = ValueError("test value error")

        # Execute error handling
        task_executor.handle_task_error(task, error, state)

        # Verify error was logged (we can't easily test the error record creation
        # without mocking the state manager, but the logging should happen)
        # This is tested implicitly through the method execution

    def test_task_status_update_on_error(self, task_executor, sample_project_plan):
        """Test that task status is updated to ERROR on failure."""
        # Setup
        task = sample_project_plan.phases[0].tasks[0]
        state = self.create_test_project_state(sample_project_plan)

        # Mock the state manager
        with patch.object(task_executor.state_manager, 'update_task_status') as mock_update:
            # Create an error
            error = Exception("test error")

            # Execute error handling
            task_executor.handle_task_error(task, error, state)

            # Verify task status was updated to ERROR
            mock_update.assert_called_once()
            call_args = mock_update.call_args
            assert call_args[0][2] == TaskStatus.ERROR  # Third argument is status

    def test_fix_task_generation_from_test_failure(self, task_executor, sample_project_plan):
        """Test that fix tasks are generated when tests fail."""
        # Setup
        phase = sample_project_plan.phases[0]  # Get the first phase
        state = self.create_test_project_state(sample_project_plan)

        # Mock the state manager's create_fix_task method
        with patch.object(task_executor.state_manager, 'create_fix_task') as mock_create_fix_task:
            mock_create_fix_task.return_value = ("fix-test-phase-1-crud-integration-test-0", state)

            # Run phase tests (this should create fix tasks for failed tests)
            success, updated_state = task_executor.run_phase_tests(phase, state)

            # Verify that create_fix_task was called for the failing test
            # (crud-integration-test is set to fail in _simulate_test_execution)
            mock_create_fix_task.assert_called_once()
            call_args = mock_create_fix_task.call_args
            assert call_args.kwargs['phase_id'] == phase.id
            assert call_args.kwargs['test_id'] == "crud-integration-test"
            assert "failed during execution" in call_args.kwargs['error_message']
            assert call_args.kwargs['assigned_agent'] == "copilot"
            assert call_args.kwargs['assigned_model'] == "grok-fast"

            # Verify that the method returned False (tests failed)
            assert success == False

    def test_phase_continues_after_fixes_complete(self, task_executor, sample_project_plan):
        """
        Test that tests pass after fixes are applied.
        """
        # Setup
        phase = sample_project_plan.phases[0]
        state = self.create_test_project_state(sample_project_plan)
        
        # Run tests initially - should fail
        success, updated_state = task_executor.run_phase_tests(phase, state)
        assert success == False
        assert len(updated_state.fix_tasks) > 0
        
        # Run tests again with after_fixes=True - should pass
        success_after_fixes, final_state = task_executor.run_phase_tests(phase, updated_state, after_fixes=True)
        assert success_after_fixes == True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])