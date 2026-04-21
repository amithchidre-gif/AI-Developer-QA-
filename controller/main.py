"""
Main project controller for orchestrating AI agent project execution.

Coordinates the entire project lifecycle from initialization through execution,
monitoring, and completion.
"""

import time
import threading
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from enum import Enum

from .schema import ProjectPlan, Phase, Task
from .state import StateManager
from .types import ProjectState, ProjectStatus, PhaseStatus, TaskStatus
from .executor import TaskExecutor
from .dependencies import DependencyResolver
from .server import DevServerManager
from .logger import get_logger, EventLogger
from .events import (
    ProjectStartedEvent, ProjectCompletedEvent, ProjectFailedEvent,
    PhaseStartedEvent, PhaseCompletedEvent, PhaseFailedEvent,
    ProgressUpdateEvent
)


class ExecutionMode(Enum):
    """Execution modes for the project controller."""
    AUTOMATIC = "automatic"
    MANUAL = "manual"
    PAUSED = "paused"


class ProjectController:
    """
    Main controller for orchestrating project execution with AI agents.

    Manages the complete project lifecycle including initialization, execution,
    monitoring, error handling, and cleanup.
    """

    def __init__(
        self,
        plan_path: str,
        state_path: str = "state",
        log_level: str = "INFO",
        execution_mode: ExecutionMode = ExecutionMode.AUTOMATIC,
        demo_mode: bool = True,
        events: bool = False
    ):
        """
        Initialize the project controller.

        Args:
            plan_path: Path to the project plan YAML file
            state_path: Path to store state files
            log_level: Logging level
            execution_mode: Initial execution mode
            demo_mode: Whether to run in demo/simulation mode
            events: Whether to emit JSON events to stdout
        """
        self.plan_path = Path(plan_path)
        self.state_path = Path(state_path)
        self.execution_mode = execution_mode
        self.demo_mode = demo_mode
        self.events = events

        # Initialize event logger
        self.event_logger = EventLogger(enabled=events)
        self.project_id: Optional[str] = None  # Store project ID for events

        # Initialize logger - redirect to stderr when events are enabled
        if events:
            import sys
            # When events are enabled, regular logs go to stderr to avoid mixing with JSON
            self.logger = get_logger("project-controller", log_level, self.state_path / "logs")
            # Reconfigure to use stderr
            for handler in self.logger.handlers:
                if hasattr(handler, 'stream') and handler.stream == sys.stdout:
                    handler.stream = sys.stderr
        else:
            self.logger = get_logger("project-controller", log_level, self.state_path / "logs")

        # Core components (initialized in initialize())
        self.project_plan: Optional[ProjectPlan] = None
        self.state_manager: Optional[StateManager] = None
        self.task_executor: Optional[TaskExecutor] = None
        self.dependency_resolver: Optional[DependencyResolver] = None
        self.dev_server: Optional[DevServerManager] = None

        # Execution state
        self.current_state: Optional[ProjectState] = None
        self.execution_thread: Optional[threading.Thread] = None
        self.stop_event = threading.Event()
        self.pause_event = threading.Event()
        self.pause_event.set()  # Start unpaused by default

        # Progress tracking
        self.start_time: Optional[datetime] = None
        self.last_save_time = datetime.now()

        self.logger.info("ProjectController initialized")

    def initialize(self) -> bool:
        """
        Initialize the project controller and all components.

        Returns:
            bool: True if initialization successful
        """
        try:
            self.logger.info("Initializing project controller...")

            # Load and validate project plan
            if not self._load_project_plan():
                return False

            # Initialize state manager
            if not self._initialize_state_manager():
                return False

            # Initialize dependency resolver
            self.dependency_resolver = DependencyResolver(self.project_plan)

            # Validate plan dependencies
            if not self._validate_plan():
                return False

            # Initialize task executor
            if not self._initialize_task_executor():
                return False

            # Setup agent directories
            if not self._setup_agent_directories():
                return False

            # Initialize dev server if needed
            if not self._initialize_dev_server():
                return False

            self.logger.info("Project controller initialized successfully")
            return True

        except Exception as e:
            self.logger.error(f"Failed to initialize project controller: {e}")
            return False

    def start_execution(self) -> bool:
        """
        Start project execution in a background thread.

        Returns:
            bool: True if execution started successfully
        """
        if self.execution_thread and self.execution_thread.is_alive():
            self.logger.warning("Execution is already running")
            return True

        if not self.current_state:
            self.logger.error("Controller not initialized")
            return False

        self.logger.info("Starting project execution...")
        self.start_time = datetime.now()
        self.stop_event.clear()
        self.pause_event.set()  # Start unpaused

        self.execution_thread = threading.Thread(
            target=self._execution_loop,
            daemon=True,
            name="project-execution"
        )
        self.execution_thread.start()

        return True

    def execute_project(self) -> bool:
        """
        Execute the entire project synchronously.

        Returns:
            bool: True if project completed successfully
        """
        if not self.initialize():
            self.logger.error("Project initialization failed")
            return False

        # Emit project_started event
        if self.project_plan:
            import uuid
            self.project_id = str(uuid.uuid4())  # Generate and store unique project ID
            total_phases = len(self.project_plan.phases)
            total_tasks = sum(len(phase.tasks) for phase in self.project_plan.phases)
            self.event_logger.emit_event("project_started",
                project_id=self.project_id,
                project_name=self.project_plan.project.name,
                total_phases=total_phases,
                total_tasks=total_tasks
            )

        self.logger.info("Starting project execution...")
        start_time = time.time()
        result = self._execute_all_phases()
        duration = time.time() - start_time
        
        if result:
            self.logger.info("Project execution completed successfully")
            self.current_state.status = ProjectStatus.DONE
            # Emit project_completed event
            total_tasks_completed = sum(1 for phase in self.project_plan.phases for task in phase.tasks)
            self.event_logger.emit_event("project_completed",
                project_id=self.project_id,
                duration=round(duration, 2),
                total_tasks_completed=total_tasks_completed
            )
        else:
            self.logger.error("Project execution failed")
            self.current_state.status = ProjectStatus.ERROR
            # Emit project_failed event
            self.event_logger.emit_event("project_failed",
                project_id=self.project_id,
                error_message="Project execution failed",
                failed_at_phase=getattr(self.current_state, 'current_phase', None) if self.current_state else None
            )

        # Save final state
        self._save_state()
        """Stop project execution."""
        self.logger.info("Stopping project execution")
        self.stop_event.set()

        if self.execution_thread and self.execution_thread.is_alive():
            self.execution_thread.join(timeout=10)

        # Cleanup
        self._cleanup()
        
        return result

    def pause_execution(self) -> bool:
        """
        Pause project execution.

        Returns:
            bool: True if execution was paused successfully
        """
        if not self.current_state:
            self.logger.warning("Controller not initialized")
            return False

        if self.execution_mode == ExecutionMode.PAUSED:
            self.logger.info("Execution is already paused")
            return True

        self.logger.info("Pausing project execution...")
        self.execution_mode = ExecutionMode.PAUSED
        self.pause_event.clear()  # This will pause the execution loop
        return True

    def resume_execution(self) -> bool:
        """
        Resume paused project execution.

        Returns:
            bool: True if execution was resumed successfully
        """
        if not self.current_state:
            self.logger.warning("Controller not initialized")
            return False

        if self.execution_mode != ExecutionMode.PAUSED:
            self.logger.warning("Execution is not paused")
            return False

        self.logger.info("Resuming project execution...")
        self.execution_mode = ExecutionMode.AUTOMATIC
        self.pause_event.set()  # This will resume the execution loop
        return True

    def stop_execution(self) -> bool:
        """
        Stop project execution.

        Returns:
            bool: True if execution was stopped successfully
        """
        if not self.current_state:
            self.logger.warning("Controller not initialized")
            return False

        self.logger.info("Stopping project execution...")
        self.stop_event.set()
        self.execution_mode = ExecutionMode.AUTOMATIC  # Reset mode

        if self.execution_thread and self.execution_thread.is_alive():
            self.execution_thread.join(timeout=10)

        return True

    def cleanup(self):
        """Cleanup all resources including logging handlers."""
        try:
            # Stop execution if running
            self.stop_execution()
            
            # Close logger handlers
            if self.logger:
                for handler in self.logger.handlers[:]:
                    try:
                        handler.close()
                        self.logger.removeHandler(handler)
                    except Exception:
                        pass
        except Exception:
            pass

    def get_status(self) -> Dict[str, Any]:
        """
        Get current project status.

        Returns:
            Dict: Status information
        """
        if not self.current_state:
            return {"status": "not_initialized"}

        # Calculate progress
        total_tasks = sum(len(phase.tasks) for phase in self.project_plan.phases)
        completed_tasks = sum(
            len([t for t in phase.tasks if self.current_state.phases[phase.id].tasks[t.id].status == TaskStatus.DONE])
            for phase in self.project_plan.phases
        )

        total_tests = sum(len(phase.tests) for phase in self.project_plan.phases if hasattr(phase, 'tests') and phase.tests)
        passed_tests = sum(
            len([t for t in phase.tests if t.id in self.current_state.phases[phase.id].tests and self.current_state.phases[phase.id].tests[t.id].status == 'PASSED'])
            for phase in self.project_plan.phases if hasattr(phase, 'tests') and phase.tests and phase.id in self.current_state.phases
        )

        # Estimate completion time
        eta = self._estimate_completion_time()

        return {
            "project_name": self.project_plan.project.name,
            "status": self.current_state.status,
            "current_phase": self.current_state.current_phase,
            "execution_mode": self.execution_mode.value,
            "progress": {
                "tasks_completed": completed_tasks,
                "tasks_total": total_tasks,
                "tests_passed": passed_tests,
                "tests_total": total_tests,
                "percentage": (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
            },
            "timing": {
                "started_at": self.start_time.isoformat() if self.start_time else None,
                "estimated_completion": eta.isoformat() if eta else None,
                "elapsed_seconds": (datetime.now() - self.start_time).total_seconds() if self.start_time else 0
            },
            "server_status": self.dev_server.get_status() if self.dev_server else None
        }

    def _load_project_plan(self) -> bool:
        """Load and validate the project plan."""
        try:
            self.logger.info(f"Loading project plan from {self.plan_path}")
            self.project_plan = ProjectPlan.from_yaml(str(self.plan_path))

            # Basic validation
            if not self.project_plan.phases:
                self.logger.error("Project plan has no phases")
                return False

            if not self.project_plan.validate_plan():
                self.logger.error("Project plan validation failed")
                return False

            self.logger.info(f"Loaded project plan: {self.project_plan.project.name}")
            return True

        except Exception as e:
            self.logger.error(f"Failed to load project plan: {e}")
            return False

    def _initialize_state_manager(self) -> bool:
        """Initialize the state manager."""
        try:
            self.state_manager = StateManager(str(self.state_path))

            # Load or create initial state
            try:
                self.current_state = self.state_manager.load_state("project.json")
                self.logger.info("Loaded existing project state")
            except FileNotFoundError:
                self.current_state = self._create_initial_state()
                self.state_manager.save_state(self.current_state, "project.json")
                self.logger.info("Created new project state")

            return True

        except Exception as e:
            self.logger.error(f"Failed to initialize state manager: {e}")
            return False

    def _initialize_task_executor(self) -> bool:
        """Initialize the task executor."""
        try:
            self.task_executor = TaskExecutor(
                self.project_plan,
                self.state_manager,
                self.dependency_resolver,
                demo_mode=self.demo_mode,
                event_logger=self.event_logger
            )
            # Set project_id on task_executor for event emission
            self.task_executor.project_id = self.project_id
            return True

        except Exception as e:
            self.logger.error(f"Failed to initialize task executor: {e}")
            return False

    def _initialize_dev_server(self) -> bool:
        """Initialize the dev server if the project requires one."""
        try:
            if hasattr(self.project_plan.environment, 'dev_server'):
                server_config = self.project_plan.environment.dev_server

                self.dev_server = DevServerManager(
                    command=server_config.command,
                    port=server_config.port,
                    ready_signal=server_config.ready_signal,
                    working_dir=self.plan_path.parent
                )

                # Set up health check callback
                self.dev_server.on_health_check = self._on_server_health_check

                self.logger.info(f"Dev server configured: {server_config.command} on port {server_config.port}")
            else:
                self.logger.info("No dev server configured for this project")

            return True

        except Exception as e:
            self.logger.error(f"Failed to initialize dev server: {e}")
            return False

    def _setup_agent_directories(self) -> bool:
        """Setup directories for agent task files."""
        try:
            agent_dir = self.plan_path.parent / ".agent-tasks"
            agent_dir.mkdir(exist_ok=True)

            # Create subdirectories for each agent
            for agent in ["copilot", "roo", "manual"]:
                (agent_dir / agent).mkdir(exist_ok=True)

            self.logger.info("Agent directories setup complete")
            return True

        except Exception as e:
            self.logger.error(f"Failed to setup agent directories: {e}")
            return False

    def _validate_plan(self) -> bool:
        """Validate the project plan dependencies."""
        try:
            # Check phase dependencies
            phase_ids = {phase.id for phase in self.project_plan.phases}

            for phase in self.project_plan.phases:
                for dep in phase.depends_on:
                    if dep not in phase_ids:
                        self.logger.error(f"Phase {phase.id} depends on unknown phase {dep}")
                        return False

            # Check task dependencies within phases
            for phase in self.project_plan.phases:
                task_ids = {task.id for task in phase.tasks}

                for task in phase.tasks:
                    for dep in task.depends_on:
                        if dep not in task_ids:
                            self.logger.error(f"Task {task.id} in phase {phase.id} depends on unknown task {dep}")
                            return False

            self.logger.info("Project plan validation passed")
            return True

        except Exception as e:
            self.logger.error(f"Plan validation failed: {e}")
            return False

    def _create_initial_state(self) -> ProjectState:
        """Create initial project state."""
        from .types import TaskState, PhaseState, TestState

        phases = {}
        for phase in self.project_plan.phases:
            tasks = {task.id: TaskState(status=TaskStatus.PENDING) for task in phase.tasks}
            tests = {}

            if hasattr(phase, 'tests') and phase.tests:
                tests = {test.id: TestState(status="PENDING", passed=False) for test in phase.tests}

            phases[phase.id] = PhaseState(
                status=PhaseStatus.PENDING,
                tasks=tasks,
                tests=tests
            )

        return ProjectState(
            project_id=self.project_plan.project.name,
            plan_path=str(self.plan_path) if self.plan_path else None,
            status=ProjectStatus.PENDING,
            started_at=datetime.now(),
            phases=phases
        )

    def _execution_loop(self):
        """Main execution loop running in background thread."""
        try:
            self.logger.info("Starting project execution loop")

            # Execute all phases
            success = self._execute_all_phases()

            if success:
                self.logger.info("Project execution completed successfully")
                self.current_state.status = ProjectStatus.DONE
            else:
                self.logger.error("Project execution failed")
                self.current_state.status = ProjectStatus.ERROR

            # Save final state
            self._save_state()

        except Exception as e:
            self.logger.error(f"Critical error in execution loop: {e}")
            if self.current_state:
                self.current_state.status = ProjectStatus.ERROR
            self._handle_critical_error(str(e))

        finally:
            self._cleanup()

    def _execute_all_phases(self) -> bool:
        """Execute all phases in dependency order."""
        try:
            self.logger.info("Starting phase execution loop...")
            # Get phases in execution order
            phase_order = self._get_phase_execution_order()
            self.logger.info(f"Phase execution order: {phase_order}")

            for phase_index, phase_id in enumerate(phase_order, 1):
                if self.stop_event.is_set():
                    self.logger.info("Execution stopped by user")
                    return False

                # Wait if paused
                while not self.pause_event.is_set() and not self.stop_event.is_set():
                    time.sleep(1)

                if self.stop_event.is_set():
                    break

                phase = next(p for p in self.project_plan.phases if p.id == phase_id)

                # Check phase dependencies
                if not self._check_phase_dependencies(phase):
                    self.logger.error(f"Phase {phase.id} dependencies not satisfied")
                    # Emit phase_failed event
                    self.event_logger.emit_event("phase_failed",
                        project_id=self.project_id,
                        phase_id=phase.id,
                        error_message="Phase dependencies not satisfied"
                    )
                    return False

                # Emit phase_started event
                self.event_logger.emit_event("phase_started",
                    project_id=self.project_id,
                    phase_id=phase.id,
                    phase_name=phase.name,
                    phase_index=phase_index,
                    total_phases=len(phase_order)
                )

                # Execute phase
                self.logger.info(f"Executing phase: {phase.name}")
                phase_start_time = time.time()
                success, self.current_state = self.task_executor.execute_phase(phase, self.current_state, self.event_logger)
                phase_duration = time.time() - phase_start_time

                if not success:
                    self.logger.error(f"Phase {phase.id} execution failed")
                    # Emit phase_failed event
                    self.event_logger.emit_event("phase_failed",
                        project_id=self.project_id,
                        phase_id=phase.id,
                        error_message="Phase execution failed"
                    )
                    return False

                # Emit phase_completed event
                self.event_logger.emit_event("phase_completed",
                    project_id=self.project_id,
                    phase_id=phase.id,
                    duration_seconds=round(phase_duration, 2)
                )

                # Emit progress_update event
                if self.current_state:
                    progress = self._calculate_progress()
                    self.event_logger.emit_event("progress_update",
                        project_id=self.project_id,
                        current_phase=phase.name,
                        tasks_completed=progress['tasks_completed'],
                        tasks_total=progress['tasks_total'],
                        tests_passed=progress['tests_passed'],
                        tests_failed=progress['tests_failed'],
                        percent_complete=progress['percent_complete']
                    )

                # Start dev server after setup phase completes (skip in demo mode)
                if phase.id == "setup" and self.dev_server and not self.task_executor.demo_mode:
                    self.logger.info("Setup phase completed, starting dev server...")
                    if not self.dev_server.start():
                        self.logger.error("Failed to start dev server after setup")
                        self._handle_critical_error("Dev server startup failed")
                        return False
                elif phase.id == "setup" and self.task_executor.demo_mode:
                    self.logger.info("[DEMO MODE] Skipping dev server startup")

                # Save state after each phase
                self._save_state()

            return True

        except Exception as e:
            self.logger.error(f"Error executing phases: {e}")
            return False

    def _get_phase_execution_order(self) -> List[str]:
        """Get phases in execution order based on dependencies."""
        # Simple topological sort for phases
        # In a real implementation, this would be more sophisticated
        executed = set()
        order = []

        def can_execute(phase: Phase) -> bool:
            return all(dep in executed for dep in phase.depends_on)

        while len(order) < len(self.project_plan.phases):
            for phase in self.project_plan.phases:
                if phase.id not in executed and can_execute(phase):
                    order.append(phase.id)
                    executed.add(phase.id)
                    break
            else:
                # Circular dependency or other issue
                remaining = [p.id for p in self.project_plan.phases if p.id not in executed]
                self.logger.warning(f"Could not resolve dependencies for phases: {remaining}")
                order.extend(remaining)
                break

        return order

    def _check_phase_dependencies(self, phase: Phase) -> bool:
        """Check if phase dependencies are satisfied."""
        for dep_id in phase.depends_on:
            if dep_id not in self.current_state.phases:
                return False

            dep_status = self.current_state.phases[dep_id].status
            if dep_status != PhaseStatus.DONE:
                return False

        return True

    def _save_state(self):
        """Save current state to disk."""
        if self.state_manager and self.current_state:
            try:
                self.state_manager.save_state(self.current_state, "project.json")
                self.last_save_time = datetime.now()
            except Exception as e:
                self.logger.error(f"Failed to save state: {e}")

    def _estimate_completion_time(self) -> Optional[datetime]:
        """Estimate project completion time."""
        if not self.start_time:
            return None

        # Simple estimation based on remaining tasks
        total_tasks = sum(len(phase.tasks) for phase in self.project_plan.phases)
        completed_tasks = sum(
            len([t for t in phase.tasks if self.current_state.phases[phase.id].tasks[t.id].status == TaskStatus.DONE])
            for phase in self.project_plan.phases
        )

        if completed_tasks == 0:
            return None

        elapsed = datetime.now() - self.start_time
        avg_time_per_task = elapsed.total_seconds() / completed_tasks
        remaining_tasks = total_tasks - completed_tasks

        estimated_seconds = remaining_tasks * avg_time_per_task
        return datetime.now() + timedelta(seconds=estimated_seconds)

    def _on_server_health_check(self, healthy: bool):
        """Handle dev server health check results."""
        if not healthy:
            self.logger.warning("Dev server health check failed")
            # Could implement auto-restart logic here
        else:
            self.logger.debug("Dev server health check passed")

    def _handle_critical_error(self, error: str):
        """Handle critical errors that stop execution."""
        self.logger.error(f"Critical error: {error}")
        if self.current_state:
            self.current_state.status = ProjectStatus.ERROR
        self._save_state()

    def _calculate_progress(self) -> Dict[str, Any]:
        """Calculate current project progress."""
        if not self.current_state:
            return {
                'tasks_completed': 0,
                'tasks_total': 0,
                'tests_passed': 0,
                'tests_failed': 0,
                'percent_complete': 0.0
            }

        tasks_completed = sum(1 for task in self.current_state.tasks.values() if task.status == TaskStatus.DONE)
        tasks_total = len(self.current_state.tasks)
        
        tests_passed = sum(1 for test in self.current_state.tests.values() if test.get('passed', False))
        tests_failed = sum(1 for test in self.current_state.tests.values() if not test.get('passed', True))
        
        percent_complete = (tasks_completed / tasks_total * 100) if tasks_total > 0 else 0.0
        
        return {
            'tasks_completed': tasks_completed,
            'tasks_total': tasks_total,
            'tests_passed': tests_passed,
            'tests_failed': tests_failed,
            'percent_complete': round(percent_complete, 1)
        }

    def _cleanup(self):
        """Cleanup resources."""
        if self.dev_server:
            self.dev_server.stop()

    def __enter__(self):
        """Context manager entry."""
        if self.initialize():
            return self
        raise RuntimeError("Failed to initialize project controller")

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop_execution()