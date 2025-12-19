"""
Pytest configuration and shared fixtures for controller system tests.
"""

import pytest
import tempfile
import json
from pathlib import Path
from datetime import datetime
from unittest.mock import Mock, MagicMock

from controller.schema import (
    ProjectPlan, Project, Phase, Task, Test, Environment, DevServer, Build,
    Config, ModelAssignment, Retry, Testing, Notifications, Metadata,
    Agent, Model, Complexity, CompletionCriteria
)
from controller.state import StateManager, ProjectState, TaskState, PhaseState, TestState
from controller.types import TaskStatus, PhaseStatus, ProjectStatus
from controller.dependencies import DependencyResolver
from controller.executor import TaskExecutor


@pytest.fixture
def temp_dir():
    """Create a temporary directory for tests."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def sample_project():
    """Create a sample project for testing."""
    return Project(
        name="test-project",
        version="1.0.0",
        description="Test project for unit tests",
        repository="https://github.com/test/test-project"
    )


@pytest.fixture
def sample_environment():
    """Create a sample environment configuration."""
    return Environment(
        dev_server=DevServer(
            command="npm run dev",
            port=3000,
            ready_signal="ready"
        ),
        build=Build(
            command="npm run build",
            required_for_test=True
        )
    )


@pytest.fixture
def sample_config():
    """Create a sample configuration."""
    return Config(
        default_agent=Agent.copilot,
        model_assignment=ModelAssignment(
            low="grok-fast",
            medium="sonnet-4.5",
            high="opus-4.5"
        ),
        retry=Retry(
            max_attempts=3,
            auto_fix_enabled=True,
            auto_fix_types=["lint", "type"]
        ),
        testing=Testing(
            playwright_config={
                "browser_name": "chromium",
                "headless": True,
                "viewport": {"width": 1280, "height": 720}
            }
        ),
        notifications=Notifications()
    )


@pytest.fixture
def sample_tasks():
    """Create sample tasks for testing."""
    return [
        Task(
            id="task-1",
            name="Setup project",
            description="Initialize project structure",
            assigned_agent=Agent.copilot,
            assigned_model=Model.grok_fast,
            depends_on=[],
            acceptance_criteria=["Project structure created"],
            files_to_create=["src/app.js", "package.json"],
            estimated_complexity=Complexity.low,
            outputs={"expected_files": ["src/app.js"]}
        ),
        Task(
            id="task-2",
            name="Implement feature",
            description="Add main feature",
            assigned_agent=Agent.roo,
            assigned_model=Model.sonnet_45,
            depends_on=["task-1"],  # Depends on task-1
            acceptance_criteria=["Feature implemented and tested"],
            files_to_create=["src/feature.js"],
            estimated_complexity=Complexity.medium,
            outputs={"expected_files": ["src/feature.js"]}
        ),
        Task(
            id="task-3",
            name="Add tests",
            description="Write unit tests",
            assigned_agent=Agent.manual,
            assigned_model=Model.grok_fast,
            depends_on=["task-2"],  # Depends on task-2
            acceptance_criteria=["Tests written and passing"],
            files_to_create=["tests/unit.test.js"],
            estimated_complexity=Complexity.low,
            outputs={"expected_files": ["tests/unit.test.js"]}
        )
    ]


@pytest.fixture
def sample_tests():
    """Create sample tests for testing."""
    return [
        Test(
            id="unit-tests",
            name="Unit Tests",
            description="Run unit test suite",
            test_scenarios=["basic-functionality", "edge-cases"],
            test_data=["test-data.json"],
            critical=True
        ),
        Test(
            id="integration-tests",
            name="Integration Tests",
            description="Run integration test suite",
            test_scenarios=["full-workflow"],
            critical=False
        )
    ]


@pytest.fixture
def sample_phases(sample_tests):
    """Create sample phases for testing with tasks that have proper dependencies."""
    return [
        Phase(
            id="setup",
            name="Project Setup",
            description="Initialize project structure",
            depends_on=[],
            completion_criteria=CompletionCriteria.all_tasks_done,
            tasks=[
                Task(
                    id="task-1",
                    name="Setup project",
                    description="Initialize project structure",
                    assigned_agent=Agent.copilot,
                    assigned_model=Model.grok_fast,
                    depends_on=[],
                    acceptance_criteria=["Project structure created"],
                    files_to_create=["src/app.js", "package.json"],
                    estimated_complexity=Complexity.low,
                    outputs={"expected_files": ["src/app.js"]}
                )
            ],
            tests=[]
        ),
        Phase(
            id="development",
            name="Development",
            description="Implement main features",
            depends_on=["setup"],
            completion_criteria=CompletionCriteria.all_tasks_done,
            tasks=[
                Task(
                    id="task-2",
                    name="Implement feature",
                    description="Add main feature",
                    assigned_agent=Agent.roo,
                    assigned_model=Model.sonnet_45,
                    depends_on=[],  # No dependencies within this phase
                    acceptance_criteria=["Feature implemented and tested"],
                    files_to_create=["src/feature.js"],
                    estimated_complexity=Complexity.medium,
                    outputs={"expected_files": ["src/feature.js"]}
                )
            ],
            tests=[]
        ),
        Phase(
            id="testing",
            name="Testing",
            description="Write and run tests",
            depends_on=["development"],
            completion_criteria=CompletionCriteria.tests_pass,
            tasks=[
                Task(
                    id="task-3",
                    name="Add tests",
                    description="Write unit tests",
                    assigned_agent=Agent.manual,
                    assigned_model=Model.grok_fast,
                    depends_on=[],  # No dependencies within this phase
                    acceptance_criteria=["Tests written and passing"],
                    files_to_create=["tests/unit.test.js"],
                    estimated_complexity=Complexity.low,
                    outputs={"expected_files": ["tests/unit.test.js"]}
                )
            ],
            tests=sample_tests
        )
    ]


@pytest.fixture
def sample_project_plan(sample_project, sample_environment, sample_phases, sample_config):
    """Create a complete sample project plan."""
    return ProjectPlan(
        project=sample_project,
        environment=sample_environment,
        phases=sample_phases,
        config=sample_config,
        metadata=Metadata(
            created_at=datetime.now(),
            created_by="test-user",
            last_modified=datetime.now(),
            schema_version="1.0"
        )
    )


@pytest.fixture
def sample_project_state(sample_project_plan):
    """Create a sample project state."""
    return ProjectState(
        project_id=sample_project_plan.project.name,
        plan_path=None,
        current_phase=None,
        status=ProjectStatus.PENDING,
        started_at=datetime.now(),
        phases={
            phase.id: PhaseState(
                status=PhaseStatus.PENDING,
                tasks={
                    task.id: TaskState(status=TaskStatus.PENDING, attempts=0, errors=[])
                    for task in phase.tasks
                },
                tests={
                    test.id: TestState(status="PENDING", passed=False)
                    for test in phase.tests
                }
            )
            for phase in sample_project_plan.phases
        }
    )


@pytest.fixture
def state_manager(temp_dir):
    """Create a state manager instance."""
    return StateManager(str(temp_dir / "state"))


@pytest.fixture
def dependency_resolver(sample_project_plan):
    """Create a dependency resolver instance."""
    return DependencyResolver(sample_project_plan)


@pytest.fixture
def task_executor(sample_project_plan, state_manager, dependency_resolver, temp_dir):
    """Create a task executor instance."""
    return TaskExecutor(
        project_plan=sample_project_plan,
        state_manager=state_manager,
        dependency_resolver=dependency_resolver,
        base_dir=temp_dir,
        demo_mode=True
    )


@pytest.fixture
def mock_logger():
    """Create a mock logger for testing."""
    return Mock()


@pytest.fixture
def mock_file_operations():
    """Mock file operations for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create some test files
        test_files = [
            Path(tmpdir) / "existing_file.txt",
            Path(tmpdir) / "src" / "app.js",
            Path(tmpdir) / "tests" / "unit.test.js"
        ]

        for file_path in test_files:
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text("test content")

        yield tmpdir


@pytest.fixture
def invalid_project_plan():
    """Create an invalid project plan for testing error cases."""
    # Missing required fields
    return {
        "project": {
            "name": "",
            "version": "invalid",
            "description": "Invalid project"
        },
        "phases": []
    }


@pytest.fixture
def corrupted_state_data():
    """Create corrupted state data for testing error handling."""
    return {
        "project_id": "test",
        "status": "INVALID_STATUS",
        "phases": "not_a_dict"
    }


@pytest.fixture
def large_project_plan(sample_project, sample_environment, sample_config):
    """Create a large project plan for performance testing."""
    phases = []
    for i in range(10):
        tasks = []
        tests = []
        for j in range(5):
            task = Task(
                id=f"phase-{i}-task-{j}",
                name=f"Task {j} in Phase {i}",
                description=f"Description for task {j}",
                assigned_agent=Agent.copilot,
                assigned_model=Model.grok_fast,
                depends_on=[f"phase-{i}-task-{j-1}"] if j > 0 else [],
                acceptance_criteria=[f"Task {j} completed"],
                files_to_create=[f"file-{i}-{j}.txt"],
                estimated_complexity=Complexity.low
            )
            tasks.append(task)

        if i % 2 == 0:  # Add tests to even-numbered phases
            test = Test(
                id=f"phase-{i}-test",
                name=f"Test for Phase {i}",
                description=f"Test description {i}",
                test_scenarios=[f"scenario-{i}"],
                critical=True
            )
            tests.append(test)

        phase = Phase(
            id=f"phase-{i}",
            name=f"Phase {i}",
            description=f"Description for phase {i}",
            depends_on=[f"phase-{i-1}"] if i > 0 else [],
            completion_criteria=CompletionCriteria.all_tasks_done,
            tasks=tasks,
            tests=tests
        )
        phases.append(phase)

    return ProjectPlan(
        project=sample_project,
        environment=sample_environment,
        phases=phases,
        config=sample_config,
        metadata=Metadata(
            created_at=datetime.now(),
            created_by="test-user",
            last_modified=datetime.now(),
            schema_version="1.0"
        )
    )