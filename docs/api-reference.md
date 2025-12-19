# API Reference

This reference documents the Python API for AI Project Controller, including classes, methods, and integration examples.

## Core Classes

### ProjectController

Main controller class for managing project execution.

```python
from ai_project_controller import ProjectController

class ProjectController:
    """Main controller for AI project execution."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize the project controller.

        Args:
            config: Optional configuration dictionary
        """
```

#### Methods

##### `create_project(plan: ProjectPlan) -> str`

Create a new project from a plan.

```python
project_id = controller.create_project(plan)
```

**Parameters:**
- `plan` (ProjectPlan): The project plan to execute

**Returns:**
- `str`: Unique project ID

**Raises:**
- `ValidationError`: If plan is invalid
- `SystemError`: If system is unable to create project

##### `start_project(project_id: str) -> bool`

Start project execution.

```python
success = controller.start_project("proj-12345")
```

**Parameters:**
- `project_id` (str): ID of the project to start

**Returns:**
- `bool`: True if started successfully

##### `stop_project(project_id: str, force: bool = False) -> bool`

Stop project execution.

```python
success = controller.stop_project("proj-12345", force=True)
```

**Parameters:**
- `project_id` (str): ID of the project to stop
- `force` (bool): Force stop without cleanup

**Returns:**
- `bool`: True if stopped successfully

##### `get_status(project_id: str) -> ProjectStatus`

Get project status.

```python
status = controller.get_status("proj-12345")
print(f"Status: {status.state}")  # 'running', 'completed', etc.
```

**Parameters:**
- `project_id` (str): ID of the project

**Returns:**
- `ProjectStatus`: Current project status

##### `list_projects() -> List[ProjectInfo]`

List all projects.

```python
projects = controller.list_projects()
for project in projects:
    print(f"{project.id}: {project.name} - {project.status}")
```

**Returns:**
- `List[ProjectInfo]`: List of project information

### ProjectPlan

Represents a project plan configuration.

```python
from ai_project_controller import ProjectPlan

@dataclass
class ProjectPlan:
    """Project plan configuration."""

    project: ProjectInfo
    environment: EnvironmentConfig
    phases: List[Phase]
    config: Dict[str, Any]
    metadata: Dict[str, Any]
```

#### Attributes

- `project` (ProjectInfo): Basic project information
- `environment` (EnvironmentConfig): Runtime environment settings
- `phases` (List[Phase]): Execution phases
- `config` (Dict[str, Any]): System configuration
- `metadata` (Dict[str, Any]): Plan metadata

### Phase

Represents an execution phase.

```python
@dataclass
class Phase:
    """Execution phase configuration."""

    id: str
    name: str
    description: Optional[str]
    depends_on: List[str]
    completion_criteria: str
    tasks: List[Task]
    tests: List[Test]
```

### Task

Represents a task to be executed.

```python
@dataclass
class Task:
    """Task configuration."""

    id: str
    name: str
    description: Optional[str]
    assigned_agent: str
    assigned_model: str
    depends_on: List[str]
    acceptance_criteria: List[str]
    files_to_create: List[str]
    estimated_complexity: str
    timeout: Optional[int]
    outputs: Dict[str, Any]
```

### Agent Classes

#### BaseAgent

Abstract base class for all agents.

```python
from abc import ABC, abstractmethod
from ai_project_controller.agents import BaseAgent

class BaseAgent(ABC):
    """Base class for AI agents."""

    @abstractmethod
    async def execute(self, task: Task) -> TaskResult:
        """Execute a task.

        Args:
            task: Task to execute

        Returns:
            Task execution result
        """
        pass

    @abstractmethod
    def get_capabilities(self) -> List[str]:
        """Get agent capabilities.

        Returns:
            List of capability strings
        """
        pass

    @abstractmethod
    def estimate_complexity(self, task: Task) -> float:
        """Estimate task complexity.

        Args:
            task: Task to estimate

        Returns:
            Complexity score (0.0 to 1.0)
        """
        pass
```

#### CopilotAgent

General-purpose coding agent.

```python
from ai_project_controller.agents import CopilotAgent

class CopilotAgent(BaseAgent):
    """Copilot agent for general coding tasks."""

    def __init__(self, model: str = "grok-fast", api_key: Optional[str] = None):
        """Initialize Copilot agent.

        Args:
            model: AI model to use
            api_key: API key (optional, uses environment)
        """

    async def execute(self, task: Task) -> TaskResult:
        """Execute coding task."""
        # Implementation details...

    def get_capabilities(self) -> List[str]:
        return [
            "code_generation",
            "code_review",
            "documentation",
            "testing",
            "debugging"
        ]
```

#### RooAgent

Specialized development agent.

```python
from ai_project_controller.agents import RooAgent

class RooAgent(BaseAgent):
    """Roo agent for specialized development tasks."""

    def get_capabilities(self) -> List[str]:
        return [
            "framework_specialization",
            "architecture_design",
            "performance_optimization",
            "security_implementation",
            "advanced_debugging"
        ]
```

### State Management

#### StateManager

Manages project execution state.

```python
from ai_project_controller.state import StateManager

class StateManager:
    """Manages project execution state."""

    def __init__(self, storage_path: str = ".project-state"):
        """Initialize state manager.

        Args:
            storage_path: Path to store state files
        """

    def save_state(self, state: ProjectState) -> None:
        """Save project state.

        Args:
            state: State to save
        """

    def get_state(self, project_id: str) -> ProjectState:
        """Get project state.

        Args:
            project_id: Project ID

        Returns:
            Current project state
        """

    def list_states(self) -> List[ProjectState]:
        """List all project states.

        Returns:
            List of all project states
        """
```

#### ProjectState

Represents project execution state.

```python
@dataclass
class ProjectState:
    """Project execution state."""

    project_id: str
    status: ProjectStatus
    current_phase: str
    completed_tasks: List[str]
    failed_tasks: List[str]
    metadata: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
```

### Validation

#### PlanValidator

Validates project plans.

```python
from ai_project_controller.validation import PlanValidator

class PlanValidator:
    """Validates project plans."""

    def __init__(self, schema_path: Optional[str] = None):
        """Initialize validator.

        Args:
            schema_path: Path to validation schema
        """

    def validate(self, plan: Dict[str, Any]) -> ValidationResult:
        """Validate project plan.

        Args:
            plan: Plan dictionary to validate

        Returns:
            Validation result
        """

    def validate_file(self, file_path: str) -> ValidationResult:
        """Validate plan from file.

        Args:
            file_path: Path to plan file

        Returns:
            Validation result
        """
```

### Testing Framework

#### TestRunner

Runs project tests.

```python
from ai_project_controller.testing import TestRunner

class TestRunner:
    """Runs project tests."""

    def __init__(self, project_id: str):
        """Initialize test runner.

        Args:
            project_id: Project to test
        """

    async def run_tests(self, test_type: str = "all") -> TestResults:
        """Run tests.

        Args:
            test_type: Type of tests to run ('unit', 'integration', 'e2e', 'all')

        Returns:
            Test results
        """

    async def run_coverage(self) -> CoverageReport:
        """Run coverage analysis.

        Returns:
            Coverage report
        """
```

#### TestResults

Test execution results.

```python
@dataclass
class TestResults:
    """Test execution results."""

    total_tests: int
    passed_tests: int
    failed_tests: int
    skipped_tests: int
    duration: float
    test_cases: List[TestCase]
    errors: List[str]
```

## Integration Examples

### Basic Project Creation

```python
from ai_project_controller import ProjectController, ProjectPlan

# Initialize controller
controller = ProjectController()

# Create project plan
plan = ProjectPlan(
    project={
        "name": "My Web App",
        "version": "1.0.0",
        "description": "A simple web application"
    },
    environment={
        "dev_server": {
            "command": "npm run dev",
            "port": 3000
        }
    },
    phases=[
        {
            "id": "setup",
            "name": "Project Setup",
            "tasks": [
                {
                    "id": "init",
                    "name": "Initialize Project",
                    "assigned_agent": "copilot",
                    "files_to_create": ["package.json", "README.md"]
                }
            ]
        }
    ]
)

# Create and start project
project_id = controller.create_project(plan)
success = controller.start_project(project_id)
```

### Custom Agent Implementation

```python
from ai_project_controller.agents import BaseAgent
from ai_project_controller.core import Task, TaskResult

class CustomAgent(BaseAgent):
    """Custom agent implementation."""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.client = CustomAPIClient(api_key)

    async def execute(self, task: Task) -> TaskResult:
        """Execute custom task."""
        try:
            # Custom logic here
            result = await self.client.process_task(task)

            return TaskResult(
                success=True,
                output=result,
                metadata={"agent": "custom"}
            )
        except Exception as e:
            return TaskResult(
                success=False,
                error=str(e)
            )

    def get_capabilities(self) -> List[str]:
        return ["custom_processing", "specialized_analysis"]

    def estimate_complexity(self, task: Task) -> float:
        # Custom complexity estimation
        if "complex" in task.name.lower():
            return 0.8
        return 0.3

# Register custom agent
controller.register_agent("custom", CustomAgent(api_key="..."))
```

### State Monitoring

```python
import asyncio
from ai_project_controller import ProjectController

async def monitor_project(project_id: str):
    """Monitor project execution."""
    controller = ProjectController()

    while True:
        status = controller.get_status(project_id)

        print(f"Status: {status.state}")
        print(f"Current phase: {status.current_phase}")
        print(f"Completed tasks: {len(status.completed_tasks)}")
        print(f"Failed tasks: {len(status.failed_tasks)}")

        if status.state in ['completed', 'failed']:
            break

        await asyncio.sleep(5)  # Check every 5 seconds

# Usage
asyncio.run(monitor_project("proj-12345"))
```

### Event Handling

```python
from ai_project_controller import ProjectController
from ai_project_controller.events import EventHandler

class CustomEventHandler(EventHandler):
    """Custom event handler."""

    def on_task_started(self, project_id: str, task_id: str):
        """Handle task started event."""
        print(f"Task {task_id} started in project {project_id}")

    def on_task_completed(self, project_id: str, task_id: str, result: TaskResult):
        """Handle task completed event."""
        print(f"Task {task_id} completed: {result.success}")

    def on_phase_completed(self, project_id: str, phase_id: str):
        """Handle phase completed event."""
        print(f"Phase {phase_id} completed in project {project_id}")

    def on_project_completed(self, project_id: str):
        """Handle project completed event."""
        print(f"Project {project_id} completed")

# Register event handler
controller = ProjectController()
controller.add_event_handler(CustomEventHandler())
```

### Configuration Management

```python
from ai_project_controller import ProjectController
from ai_project_controller.config import Config

# Load configuration
config = Config.from_file("config.yaml")

# Or create programmatically
config = Config()
config.set("default_agent", "copilot")
config.set("model_assignment.low", "grok-fast")
config.set("model_assignment.medium", "sonnet-4.5")
config.set("max_workers", 4)
config.set("retry.max_attempts", 3)

# Apply configuration
controller = ProjectController(config)

# Save configuration
config.save("config.yaml")
```

### Error Handling

```python
from ai_project_controller import ProjectController
from ai_project_controller.exceptions import (
    ValidationError,
    ExecutionError,
    AgentError
)

controller = ProjectController()

try:
    project_id = controller.create_project(plan)
    controller.start_project(project_id)

except ValidationError as e:
    print(f"Plan validation failed: {e}")
    # Fix plan and retry

except AgentError as e:
    print(f"Agent error: {e}")
    # Check agent configuration

except ExecutionError as e:
    print(f"Execution error: {e}")
    # Check system resources

except Exception as e:
    print(f"Unexpected error: {e}")
    # Log and report
```

### Plugin Development

```python
from ai_project_controller.plugins import BasePlugin
from ai_project_controller.core import Task

class CodeQualityPlugin(BasePlugin):
    """Plugin for code quality checks."""

    def __init__(self):
        self.name = "code_quality"
        self.hooks = {
            "pre_task_execute": self.check_code_quality,
            "post_task_execute": self.report_quality_metrics
        }

    def check_code_quality(self, task: Task) -> None:
        """Check code quality before task execution."""
        # Quality checks here
        pass

    def report_quality_metrics(self, task: Task, result) -> None:
        """Report quality metrics after task execution."""
        # Generate reports
        pass

# Register plugin
controller.register_plugin(CodeQualityPlugin())
```

### Async Integration

```python
import asyncio
from ai_project_controller import ProjectController

async def run_multiple_projects():
    """Run multiple projects concurrently."""
    controller = ProjectController()

    # Create multiple projects
    project_ids = []
    for plan in plans:
        project_id = await controller.create_project_async(plan)
        project_ids.append(project_id)

    # Start all projects
    tasks = [
        controller.start_project_async(pid)
        for pid in project_ids
    ]

    # Wait for all to complete
    results = await asyncio.gather(*tasks, return_exceptions=True)

    # Process results
    for pid, result in zip(project_ids, results):
        if isinstance(result, Exception):
            print(f"Project {pid} failed: {result}")
        else:
            print(f"Project {pid} started successfully")

asyncio.run(run_multiple_projects())
```

## Exception Hierarchy

```python
class AIProjectControllerError(Exception):
    """Base exception for all controller errors."""
    pass

class ValidationError(AIProjectControllerError):
    """Raised when validation fails."""
    pass

class ExecutionError(AIProjectControllerError):
    """Raised when execution fails."""
    pass

class AgentError(AIProjectControllerError):
    """Raised when agent operations fail."""
    pass

class ConfigurationError(AIProjectControllerError):
    """Raised when configuration is invalid."""
    pass

class StateError(AIProjectControllerError):
    """Raised when state operations fail."""
    pass
```

## Type Definitions

```python
from typing import Dict, List, Optional, Any, Union
from datetime import datetime

# Common types
ProjectId = str
TaskId = str
PhaseId = str
AgentType = str
ModelName = str

# Status types
ProjectStatus = Literal[
    "created", "initializing", "executing",
    "testing", "completed", "failed", "paused"
]

TaskStatus = Literal[
    "pending", "running", "completed", "failed", "skipped"
]

# Configuration types
ConfigValue = Union[str, int, float, bool, List[Any], Dict[str, Any]]

# Result types
TaskResult = Dict[str, Any]
TestResults = Dict[str, Any]
ValidationResult = Dict[str, Any]
```

---

**Need more examples?** Check the [Examples](examples.md) for complete integration patterns, or see the [Architecture Guide](architecture.md) for system internals.