"""
Unit tests for project controller (phase controller).
"""

import pytest
import time
import threading
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta

from controller.main import ProjectController, ExecutionMode
from controller.types import ProjectStatus, PhaseStatus, TaskStatus


class TestProjectControllerInitialization:
    """Test ProjectController initialization."""

    def test_initialization_success(self, sample_project_plan, temp_dir):
        """Test successful controller initialization."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        success = controller.initialize()
        assert success is True
        assert controller.project_plan is not None
        assert controller.state_manager is not None
        assert controller.task_executor is not None
        assert controller.dependency_resolver is not None

    def test_initialization_invalid_plan(self, temp_dir):
        """Test initialization with invalid plan file."""
        invalid_plan = temp_dir / "invalid.yaml"
        invalid_plan.write_text("invalid: yaml: content: [")

        controller = ProjectController(
            plan_path=str(invalid_plan),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        success = controller.initialize()
        assert success is False

    def test_initialization_nonexistent_plan(self, temp_dir):
        """Test initialization with non-existent plan file."""
        controller = ProjectController(
            plan_path=str(temp_dir / "nonexistent.yaml"),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        success = controller.initialize()
        assert success is False

    def test_initialization_with_existing_state(self, sample_project_plan, temp_dir, state_manager):
        """Test initialization when state already exists."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        # Create existing state
        state = state_manager.initialize_state(sample_project_plan)
        state_manager.save_state(state, "project.json")

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        success = controller.initialize()
        assert success is True
        assert controller.current_state is not None


class TestProjectExecution:
    """Test project execution functionality."""

    def test_execute_project_success(self, sample_project_plan, temp_dir):
        """Test successful project execution."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        success = controller.execute_project()
        assert success is True
        assert controller.current_state.status == ProjectStatus.DONE

    def test_execute_project_initialization_failure(self, temp_dir):
        """Test project execution with initialization failure."""
        controller = ProjectController(
            plan_path=str(temp_dir / "nonexistent.yaml"),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        success = controller.execute_project()
        assert success is False

    def test_start_execution_background(self, sample_project_plan, temp_dir):
        """Test starting execution in background thread."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        controller.initialize()

        success = controller.start_execution()
        assert success is True
        assert controller.execution_thread is not None
        assert controller.execution_thread.is_alive()

        # Wait for completion
        controller.execution_thread.join(timeout=10)
        assert controller.current_state.status == ProjectStatus.DONE

    def test_start_execution_already_running(self, sample_project_plan, temp_dir):
        """Test starting execution when already running."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        controller.initialize()
        controller.start_execution()

        # Try to start again
        success = controller.start_execution()
        assert success is True  # Should not fail, just return True

        controller.execution_thread.join(timeout=10)

    def test_start_execution_not_initialized(self, temp_dir):
        """Test starting execution without initialization."""
        controller = ProjectController(
            plan_path=str(temp_dir / "plan.yaml"),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        success = controller.start_execution()
        assert success is False


class TestExecutionControl:
    """Test execution control (pause/resume/stop)."""

    def test_pause_execution(self, sample_project_plan, temp_dir):
        """Test pausing execution."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        controller.initialize()

        success = controller.pause_execution()
        assert success is True
        assert controller.execution_mode == ExecutionMode.PAUSED

    def test_pause_execution_not_initialized(self, temp_dir):
        """Test pausing execution without initialization."""
        controller = ProjectController(
            plan_path=str(temp_dir / "plan.yaml"),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        success = controller.pause_execution()
        assert success is False

    def test_resume_execution(self, sample_project_plan, temp_dir):
        """Test resuming paused execution."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        controller.initialize()
        controller.pause_execution()

        success = controller.resume_execution()
        assert success is True
        assert controller.execution_mode == ExecutionMode.AUTOMATIC

    def test_resume_execution_not_paused(self, sample_project_plan, temp_dir):
        """Test resuming execution when not paused."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        controller.initialize()

        success = controller.resume_execution()
        assert success is False  # Cannot resume if not paused

    def test_stop_execution(self, sample_project_plan, temp_dir):
        """Test stopping execution."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        controller.initialize()
        controller.start_execution()

        # Wait a bit for execution to start
        time.sleep(0.1)

        success = controller.stop_execution()
        assert success is True

        # Wait for thread to stop
        if controller.execution_thread:
            controller.execution_thread.join(timeout=5)

    def test_stop_execution_not_initialized(self, temp_dir):
        """Test stopping execution without initialization."""
        controller = ProjectController(
            plan_path=str(temp_dir / "plan.yaml"),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        success = controller.stop_execution()
        assert success is False


class TestStatusMonitoring:
    """Test status monitoring and reporting."""

    def test_get_status_not_initialized(self, temp_dir):
        """Test getting status when not initialized."""
        controller = ProjectController(
            plan_path=str(temp_dir / "plan.yaml"),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        status = controller.get_status()
        assert status["status"] == "not_initialized"

    def test_get_status_initialized(self, sample_project_plan, temp_dir):
        """Test getting status when initialized."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        controller.initialize()

        status = controller.get_status()
        assert "project_name" in status
        assert "status" in status
        assert "current_phase" in status
        assert "execution_mode" in status
        assert "progress" in status
        assert "timing" in status

    def test_get_status_with_progress(self, sample_project_plan, temp_dir, state_manager):
        """Test status reporting with execution progress."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        controller.initialize()

        # Simulate some progress
        controller.start_time = datetime.now() - timedelta(minutes=5)
        controller.current_state.status = ProjectStatus.IN_PROGRESS
        controller.current_state.current_phase = "development"

        # Mark some tasks as completed
        for phase in sample_project_plan.phases:
            if phase.id == "setup":
                for task in phase.tasks:
                    controller.current_state = state_manager.update_task_status(
                        phase.id, task.id, TaskStatus.DONE, controller.current_state
                    )

        status = controller.get_status()

        assert status["progress"]["tasks_completed"] > 0
        assert status["progress"]["percentage"] > 0
        assert status["timing"]["elapsed_seconds"] > 0

    def test_estimate_completion_time(self, sample_project_plan, temp_dir):
        """Test completion time estimation."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        controller.initialize()

        # Set start time and some progress
        controller.start_time = datetime.now() - timedelta(minutes=2)

        eta = controller._estimate_completion_time()
        assert eta is None  # No progress yet

        # Simulate progress
        controller.current_state = controller.state_manager.update_task_status(
            "setup", "setup-project", TaskStatus.DONE, controller.current_state
        )

        eta = controller._estimate_completion_time()
        assert eta is not None
        assert eta > datetime.now()


class TestPhaseExecutionOrder:
    """Test phase execution ordering."""

    def test_get_phase_execution_order(self, sample_project_plan, temp_dir):
        """Test getting phase execution order."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        controller.initialize()

        order = controller._get_phase_execution_order()
        assert len(order) == len(sample_project_plan.phases)

        # Setup should come before development
        setup_idx = order.index("setup")
        dev_idx = order.index("development")
        testing_idx = order.index("testing")

        assert setup_idx < dev_idx < testing_idx

    def test_phase_dependency_checks(self, sample_project_plan, temp_dir, state_manager):
        """Test phase dependency validation."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        controller.initialize()

        # Setup phase should be executable
        setup_phase = next(p for p in sample_project_plan.phases if p.id == "setup")
        can_execute = controller._check_phase_dependencies(setup_phase)
        assert can_execute is True

        # Development phase should not be executable initially
        dev_phase = next(p for p in sample_project_plan.phases if p.id == "development")
        can_execute = controller._check_phase_dependencies(dev_phase)
        assert can_execute is False

        # Mark setup as completed
        controller.current_state = state_manager.update_phase_status(
            "setup", PhaseStatus.DONE, controller.current_state
        )

        # Now development should be executable
        can_execute = controller._check_phase_dependencies(dev_phase)
        assert can_execute is True


class TestExecutionLoop:
    """Test the main execution loop."""

    @patch('controller.main.ProjectController._execute_all_phases')
    def test_execution_loop_success(self, mock_execute, sample_project_plan, temp_dir):
        """Test successful execution loop."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        controller.initialize()
        mock_execute.return_value = True

        controller._execution_loop()

        assert controller.current_state.status == ProjectStatus.DONE
        mock_execute.assert_called_once()

    @patch('controller.main.ProjectController._execute_all_phases')
    def test_execution_loop_failure(self, mock_execute, sample_project_plan, temp_dir):
        """Test execution loop with failure."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        controller.initialize()
        mock_execute.return_value = False

        controller._execution_loop()

        assert controller.current_state.status == ProjectStatus.ERROR

    def test_execution_loop_with_exception(self, sample_project_plan, temp_dir):
        """Test execution loop with unhandled exception."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        controller.initialize()

        # Mock _execute_all_phases to raise exception
        with patch.object(controller, '_execute_all_phases', side_effect=Exception("Test error")):
            controller._execution_loop()

            assert controller.current_state.status == ProjectStatus.ERROR


class TestDevServerIntegration:
    """Test dev server integration."""

    def test_dev_server_initialization_with_config(self, sample_project_plan, temp_dir):
        """Test dev server initialization when configured."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        success = controller.initialize()
        assert success is True
        # Dev server should be initialized if environment.dev_server exists
        assert controller.dev_server is not None

    def test_dev_server_initialization_without_config(self, temp_dir):
        """Test dev server initialization when not configured."""
        # Create plan without dev server
        from controller.schema import ProjectPlan, Project, Config, ModelAssignment, Retry, Testing, Notifications, Metadata
        plan = ProjectPlan(
            project=Project(name="test", version="1.0.0", description="test", repository="https://test.com"),
            environment=None,  # No environment
            phases=[],
            config=Config(
                default_agent="copilot",
                model_assignment=ModelAssignment(low="grok-fast", medium="sonnet-4.5", high="opus-4.5"),
                retry=Retry(max_attempts=3, auto_fix_enabled=True, auto_fix_types=["lint"]),
                testing=Testing(playwright_config={}),
                notifications=Notifications()
            ),
            metadata=Metadata(created_at=datetime.now(), created_by="test", last_modified=datetime.now(), schema_version="1.0")
        )

        plan_path = temp_dir / "test_plan.yaml"
        plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        success = controller.initialize()
        assert success is True
        assert controller.dev_server is None


class TestErrorHandling:
    """Test error handling in controller."""

    def test_critical_error_handling(self, sample_project_plan, temp_dir):
        """Test critical error handling."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        controller.initialize()

        controller._handle_critical_error("Test critical error")

        assert controller.current_state.status == ProjectStatus.ERROR

    def test_cleanup_on_exit(self, sample_project_plan, temp_dir):
        """Test cleanup on context manager exit."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        with ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        ) as controller:
            controller.initialize()
            # Controller should be properly initialized

        # After context exit, cleanup should have been called
        # (This is hard to test directly, but ensures no exceptions)


class TestContextManager:
    """Test context manager functionality."""

    def test_context_manager_success(self, sample_project_plan, temp_dir):
        """Test context manager with successful initialization."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        with ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        ) as controller:
            assert controller.project_plan is not None

    def test_context_manager_failure(self, temp_dir):
        """Test context manager with initialization failure."""
        with pytest.raises(RuntimeError):
            with ProjectController(
                plan_path=str(temp_dir / "nonexistent.yaml"),
                state_path=str(temp_dir / "state"),
                demo_mode=True
            ) as controller:
                pass  # Should not reach here


class TestLargeProjectHandling:
    """Test handling of large projects."""

    def test_large_project_execution(self, large_project_plan, temp_dir):
        """Test execution with large project."""
        plan_path = temp_dir / "large_plan.yaml"
        large_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        success = controller.execute_project()
        assert success is True
        assert controller.current_state.status == ProjectStatus.DONE


class TestConcurrency:
    """Test concurrent execution aspects."""

    def test_thread_safety(self, sample_project_plan, temp_dir):
        """Test that controller operations are thread-safe."""
        plan_path = temp_dir / "test_plan.yaml"
        sample_project_plan.to_yaml(str(plan_path))

        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=str(temp_dir / "state"),
            demo_mode=True
        )

        controller.initialize()

        # Start execution
        controller.start_execution()

        # Try to get status while executing
        status = controller.get_status()
        assert "status" in status

        # Wait for completion
        if controller.execution_thread:
            controller.execution_thread.join(timeout=10)

        # Final status should be done
        final_status = controller.get_status()
        assert final_status["status"] == "DONE"
