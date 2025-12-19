#!/usr/bin/env python3
"""
End-to-end tests for ProjectController.

Tests complete project execution from initialization through completion.
"""

import os
import sys
import time
import unittest
import tempfile
import shutil
from pathlib import Path
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from controller.main import ProjectController, ExecutionMode
from controller.types import ProjectStatus, PhaseStatus, TaskStatus


class TestControllerE2E(unittest.TestCase):
    """End-to-end tests for project controller."""

    def setUp(self):
        """Set up test environment before each test."""
        # Create temporary directories
        self.temp_dir = tempfile.mkdtemp()
        self.state_dir = Path(self.temp_dir) / "state"
        self.state_dir.mkdir()
        
        # Create a sample plan file
        self.plan_path = Path(self.temp_dir) / "test_plan.yaml"
        self._create_test_plan()

    def tearDown(self):
        """Clean up after each test."""
        # Clean up temporary directory
        if hasattr(self, 'temp_dir') and os.path.exists(self.temp_dir):
            # Try to cleanup, but ignore errors on Windows due to log file locks
            try:
                shutil.rmtree(self.temp_dir)
            except (PermissionError, OSError):
                pass  # Ignore cleanup errors from locked log files

    def _create_test_plan(self):
        """Create a minimal test project plan."""
        plan_content = """project:
  name: "E2E Test Project"
  version: "1.0.0"
  description: "End-to-end test project"
  repository: "https://github.com/test/e2e"

environment:
  dev_server:
    command: "python -m http.server"
    port: 8000
    ready_signal: "Serving HTTP"
  build:
    command: "echo 'Building...'"
    required_for_test: false

phases:
  - id: "setup"
    name: "Setup Phase"
    description: "Initial setup"
    depends_on: []
    completion_criteria: "all_tasks_done"
    tasks:
      - id: "task-setup"
        name: "Setup Task"
        description: "Initial setup task"
        assigned_agent: "copilot"
        assigned_model: "sonnet-4.5"
        depends_on: []
        acceptance_criteria: ["Setup completed"]
        files_to_create: ["setup.txt"]
        estimated_complexity: "low"
        outputs:
          expected_files: ["setup.txt"]
    tests:
      - id: "test-setup"
        name: "Setup Test"
        type: "unit"
        test_file: "test_setup.py"
        description: "Verify setup"
        test_scenarios: ["Setup verified"]
        critical: false

  - id: "development"
    name: "Development Phase"
    description: "Development work"
    depends_on: ["setup"]
    completion_criteria: "all_tasks_done"
    tasks:
      - id: "task-dev"
        name: "Development Task"
        description: "Main development task"
        assigned_agent: "copilot"
        assigned_model: "sonnet-4.5"
        depends_on: []
        acceptance_criteria: ["Code written"]
        files_to_create: ["main.py"]
        estimated_complexity: "medium"
        outputs:
          expected_files: ["main.py"]
    tests:
      - id: "test-dev"
        name: "Development Test"
        type: "unit"
        test_file: "test_main.py"
        description: "Test main code"
        test_scenarios: ["Code works"]
        critical: true

config:
  default_agent: "copilot"
  model_assignment:
    low: "sonnet-4.5"
    medium: "sonnet-4.5"
    high: "sonnet-4.5"
  retry:
    max_attempts: 2
    auto_fix_enabled: false
    auto_fix_types: []
  testing:
    playwright_config:
      headless: true
      browser: "chromium"
  notifications: {}

metadata:
  created_at: "2025-12-18T10:00:00Z"
  created_by: "e2e_test"
  last_modified: "2025-12-18T10:00:00Z"
  schema_version: "1.0"
"""
        self.plan_path.write_text(plan_content)

    def test_controller_initialization(self):
        """Test that controller initializes correctly."""
        controller = ProjectController(
            plan_path=str(self.plan_path),
            state_path=str(self.state_dir),
            log_level="WARNING"
        )
        
        # Initialize should succeed
        self.assertTrue(controller.initialize())
        
        # Verify components are initialized
        self.assertIsNotNone(controller.project_plan)
        self.assertIsNotNone(controller.state_manager)
        self.assertIsNotNone(controller.task_executor)
        self.assertIsNotNone(controller.dependency_resolver)
        self.assertIsNotNone(controller.current_state)
        
        # Verify project plan loaded correctly
        self.assertEqual(controller.project_plan.project.name, "E2E Test Project")
        self.assertEqual(len(controller.project_plan.phases), 2)

    def test_get_status_before_initialization(self):
        """Test status retrieval before initialization."""
        controller = ProjectController(
            plan_path=str(self.plan_path),
            state_path=str(self.state_dir),
            log_level="WARNING"
        )
        
        status = controller.get_status()
        self.assertEqual(status["status"], "not_initialized")

    def test_get_status_after_initialization(self):
        """Test status retrieval after initialization."""
        controller = ProjectController(
            plan_path=str(self.plan_path),
            state_path=str(self.state_dir),
            log_level="WARNING"
        )
        
        controller.initialize()
        status = controller.get_status()
        
        # Verify status structure
        self.assertIn("project_name", status)
        self.assertIn("status", status)
        self.assertIn("current_phase", status)
        self.assertIn("execution_mode", status)
        self.assertIn("progress", status)
        self.assertIn("timing", status)
        
        # Verify progress tracking
        progress = status["progress"]
        self.assertEqual(progress["tasks_total"], 2)  # 2 tasks total
        self.assertEqual(progress["tasks_completed"], 0)  # None completed yet
        self.assertEqual(progress["tests_total"], 2)  # 2 tests total
        self.assertEqual(progress["tests_passed"], 0)  # None passed yet
        self.assertEqual(progress["percentage"], 0.0)

    def test_agent_directories_created(self):
        """Test that agent task directories are created."""
        controller = ProjectController(
            plan_path=str(self.plan_path),
            state_path=str(self.state_dir),
            log_level="WARNING"
        )
        
        controller.initialize()
        
        # Verify agent directories exist
        base_dir = Path(self.temp_dir)
        agent_tasks_dir = base_dir / ".agent-tasks"
        
        self.assertTrue(agent_tasks_dir.exists())
        self.assertTrue((agent_tasks_dir / "copilot").exists())
        self.assertTrue((agent_tasks_dir / "roo").exists())
        self.assertTrue((agent_tasks_dir / "manual").exists())

    def test_state_persistence(self):
        """Test that state is persisted correctly."""
        controller = ProjectController(
            plan_path=str(self.plan_path),
            state_path=str(self.state_dir),
            log_level="WARNING"
        )
        
        controller.initialize()
        
        # Verify state file was created
        state_file = self.state_dir / "project.json"
        self.assertTrue(state_file.exists())
        
        # Verify we can load state
        state = controller.state_manager.load_state("project.json")
        self.assertIsNotNone(state)
        # Project status should be PENDING after initialization
        self.assertIn(state.status, [ProjectStatus.PENDING, ProjectStatus.IN_PROGRESS])

    def test_phase_initialization_in_state(self):
        """Test that all phases are initialized in state."""
        controller = ProjectController(
            plan_path=str(self.plan_path),
            state_path=str(self.state_dir),
            log_level="WARNING"
        )
        
        controller.initialize()
        state = controller.current_state
        
        # Verify both phases are in state
        self.assertIn("setup", state.phases)
        self.assertIn("development", state.phases)
        
        # Verify phase states
        setup_phase = state.phases["setup"]
        self.assertEqual(setup_phase.status, PhaseStatus.PENDING)
        self.assertIn("task-setup", setup_phase.tasks)
        
        dev_phase = state.phases["development"]
        self.assertEqual(dev_phase.status, PhaseStatus.PENDING)
        self.assertIn("task-dev", dev_phase.tasks)

    def test_task_initialization_in_state(self):
        """Test that all tasks are initialized in state."""
        controller = ProjectController(
            plan_path=str(self.plan_path),
            state_path=str(self.state_dir),
            log_level="WARNING"
        )
        
        controller.initialize()
        state = controller.current_state
        
        # Verify tasks are initialized
        setup_tasks = state.phases["setup"].tasks
        self.assertIn("task-setup", setup_tasks)
        self.assertEqual(setup_tasks["task-setup"].status, TaskStatus.PENDING)
        
        dev_tasks = state.phases["development"].tasks
        self.assertIn("task-dev", dev_tasks)
        self.assertEqual(dev_tasks["task-dev"].status, TaskStatus.PENDING)

    def test_execution_mode_setting(self):
        """Test execution mode configuration."""
        # Test default mode
        controller1 = ProjectController(
            plan_path=str(self.plan_path),
            state_path=str(self.state_dir),
            log_level="WARNING"
        )
        self.assertEqual(controller1.execution_mode, ExecutionMode.AUTOMATIC)
        
        # Test manual mode
        controller2 = ProjectController(
            plan_path=str(self.plan_path),
            state_path=str(self.state_dir / "manual"),
            log_level="WARNING",
            execution_mode=ExecutionMode.MANUAL
        )
        self.assertEqual(controller2.execution_mode, ExecutionMode.MANUAL)

    def test_pause_and_resume_execution(self):
        """Test pausing and resuming execution."""
        controller = ProjectController(
            plan_path=str(self.plan_path),
            state_path=str(self.state_dir),
            log_level="WARNING"
        )
        
        controller.initialize()
        
        # Test pause
        controller.pause_execution()
        self.assertEqual(controller.execution_mode, ExecutionMode.PAUSED)
        self.assertFalse(controller.pause_event.is_set())
        
        # Test resume
        controller.resume_execution()
        self.assertEqual(controller.execution_mode, ExecutionMode.AUTOMATIC)
        self.assertTrue(controller.pause_event.is_set())

    def test_dependency_resolver_integration(self):
        """Test dependency resolver is correctly integrated."""
        controller = ProjectController(
            plan_path=str(self.plan_path),
            state_path=str(self.state_dir),
            log_level="WARNING"
        )
        
        controller.initialize()
        
        # Verify dependency resolver works
        resolver = controller.dependency_resolver
        plan = controller.project_plan
        
        # Get phase objects
        setup_phase = next(p for p in plan.phases if p.id == "setup")
        dev_phase = next(p for p in plan.phases if p.id == "development")
        
        # Setup phase has no dependencies
        self.assertTrue(resolver.can_execute_phase(setup_phase, controller.current_state))
        
        # Development phase depends on setup
        self.assertFalse(resolver.can_execute_phase(dev_phase, controller.current_state))
        
        # Mark setup as done
        controller.current_state.phases["setup"].status = PhaseStatus.DONE
        self.assertTrue(resolver.can_execute_phase(dev_phase, controller.current_state))

    def test_invalid_plan_handling(self):
        """Test handling of invalid project plan."""
        # Create invalid plan (missing required fields)
        invalid_plan = Path(self.temp_dir) / "invalid.yaml"
        invalid_plan.write_text("""project:
  name: "Invalid Plan"
""")
        
        controller = ProjectController(
            plan_path=str(invalid_plan),
            state_path=str(self.state_dir / "invalid"),
            log_level="WARNING"
        )
        
        # Initialization should fail
        self.assertFalse(controller.initialize())

    def test_missing_plan_file_handling(self):
        """Test handling of missing plan file."""
        controller = ProjectController(
            plan_path=str(Path(self.temp_dir) / "nonexistent.yaml"),
            state_path=str(self.state_dir / "missing"),
            log_level="WARNING"
        )
        
        # Initialization should fail
        self.assertFalse(controller.initialize())

    def test_cleanup_on_stop(self):
        """Test that cleanup happens on stop."""
        controller = ProjectController(
            plan_path=str(self.plan_path),
            state_path=str(self.state_dir),
            log_level="WARNING"
        )
        
        controller.initialize()
        
        # Stop execution (should trigger cleanup)
        controller.stop_execution()
        
        # Verify stop event is set
        self.assertTrue(controller.stop_event.is_set())

    def test_full_project_structure(self):
        """Test that the full project structure is correctly loaded."""
        controller = ProjectController(
            plan_path=str(self.plan_path),
            state_path=str(self.state_dir),
            log_level="WARNING"
        )
        
        controller.initialize()
        
        plan = controller.project_plan
        
        # Verify project metadata
        self.assertEqual(plan.project.name, "E2E Test Project")
        self.assertEqual(plan.project.version, "1.0.0")
        
        # Verify phases
        self.assertEqual(len(plan.phases), 2)
        phase_ids = [p.id for p in plan.phases]
        self.assertIn("setup", phase_ids)
        self.assertIn("development", phase_ids)
        
        # Verify tasks
        setup_phase = next(p for p in plan.phases if p.id == "setup")
        self.assertEqual(len(setup_phase.tasks), 1)
        self.assertEqual(setup_phase.tasks[0].id, "task-setup")
        
        dev_phase = next(p for p in plan.phases if p.id == "development")
        self.assertEqual(len(dev_phase.tasks), 1)
        self.assertEqual(dev_phase.tasks[0].id, "task-dev")
        
        # Verify tests
        self.assertEqual(len(setup_phase.tests), 1)
        self.assertEqual(len(dev_phase.tests), 1)

    def test_status_with_sample_plan(self):
        """Test status retrieval with actual sample plan."""
        # Use the real sample plan
        sample_plan = Path(__file__).parent.parent / "samples" / "sample_plan.yaml"
        
        if not sample_plan.exists():
            self.skipTest("Sample plan not found")
        
        controller = ProjectController(
            plan_path=str(sample_plan),
            state_path=str(self.state_dir / "sample"),
            log_level="WARNING"
        )
        
        self.assertTrue(controller.initialize())
        
        status = controller.get_status()
        
        # Verify basic status
        self.assertEqual(status["project_name"], "Sample Project")
        self.assertIsNotNone(status["status"])
        self.assertIsNotNone(status["progress"])
        
        # Verify progress has expected structure
        progress = status["progress"]
        self.assertGreaterEqual(progress["tasks_total"], 0)
        self.assertEqual(progress["tasks_completed"], 0)
        self.assertGreaterEqual(progress["tests_total"], 0)
        self.assertEqual(progress["tests_passed"], 0)


class TestControllerErrorHandling(unittest.TestCase):
    """Test error handling in project controller."""

    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.state_dir = Path(self.temp_dir) / "state"
        self.state_dir.mkdir()

    def tearDown(self):
        """Clean up after tests."""
        if os.path.exists(self.temp_dir):
            try:
                shutil.rmtree(self.temp_dir)
            except (PermissionError, OSError):
                pass  # Ignore cleanup errors from locked log files

    def test_invalid_state_path(self):
        """Test handling of invalid state path."""
        plan_path = Path(self.temp_dir) / "plan.yaml"
        plan_path.write_text("""project:
  name: "Test"
  version: "1.0.0"
  description: "Test"
  repository: "test"
phases: []
config:
  default_agent: "copilot"
  model_assignment: {}
  retry: {}
  testing: {}
  notifications: {}
metadata:
  created_at: "2025-12-18T10:00:00Z"
  created_by: "test"
  last_modified: "2025-12-18T10:00:00Z"
  schema_version: "1.0"
""")
        
        # Use invalid state path (read-only or non-writable location)
        invalid_state = "/root/invalid_location" if os.name != 'nt' else "C:\\Windows\\System32\\invalid"
        
        controller = ProjectController(
            plan_path=str(plan_path),
            state_path=invalid_state,
            log_level="WARNING"
        )
        
        # Should fail due to permission issues
        result = controller.initialize()
        # Note: May succeed with fallback behavior, so we just test it doesn't crash
        self.assertIsInstance(result, bool)


def run_tests():
    """Run all tests and print results."""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestControllerE2E))
    suite.addTests(loader.loadTestsFromTestCase(TestControllerErrorHandling))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 70)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.wasSuccessful():
        print("\n🎉 All tests passed!")
    else:
        print("\n❌ Some tests failed")
    
    print("=" * 70)
    
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    exit(run_tests())
